#!/usr/bin/env python3
"""Close the SAR logic of local-rnm-sar-adc through a kirimaspice circuit with the kirimasim-ams
VPI bridge, on kirimasim and on Icarus Verilog, and check the pins, the comparator answers and the
recorded voltages against closed forms, including a clock too fast for the DAC to settle."""
import bisect
import importlib.util
import json
from pathlib import Path
import re
import shutil
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


M = load('ams_sar_model', HERE / 'model.py')
E = load('ams_sar_evidence', HERE.parent / 'local-exploration-common/evidence.py')
K = load('kirimasim_ams_installation', ROOT / 'tools/kirimasim_ams.py')
NAME = 'local-ams-sar-adc'
TOP = 'ams_sar_tb'
SOURCES = [ROOT / 'examples/local-rnm-sar-adc/rtl/sar_logic.sv', HERE / 'tb/ams_sar_tb.sv']
HOSTS = ('kirimasim', 'icarus')
MUTANTS = {1: 'SAR_DAC', 2: 'SAR_READY', 3: 'SAR_DAC', 4: 'SAR_DAC', 5: 'SAR_READY',
           6: 'SAR_RESULT', 7: 'SAR_UNKNOWN'}
PROBES = ('+ams_probe=dac:dac_v', '+ams_probe=hold:hold_v')


def codes_plan():
    """The cases that both hosts run: the ends, the outside of the range and the thresholds
    where most bits change, kept short because kirimasim's run time grows with the square of
    the synchronizations (see the README)."""
    lsb, off = M.LSB_V, M.EDGE_OFFSET_V
    plan = M.begin(M.SLOW_PS)
    for vin in (M.OUTSIDE_V[0], 0.5 * lsb, lsb - off, lsb + off, 16 * lsb - off, 16 * lsb + off,
                32 * lsb - off, 32 * lsb + off, 42.5 * lsb, 48 * lsb - off, 48 * lsb + off,
                63 * lsb - off, 63 * lsb + off, 63.5 * lsb, M.OUTSIDE_V[1]):
        plan.convert(vin)
    plan.idle(2)
    return plan


def read_probes(path):
    records = []
    for line in path.read_text().splitlines():
        name, time_ps, bits = line.split()
        records.append((name, int(time_ps), struct.unpack('>d', bytes.fromhex(bits))[0]))
    return records


def stats(log):
    found = re.findall(r'^ams_stats syncs=(\d+) retakes=(\d+) late=(\d+) op=(\d+)', log, re.M)
    if len(found) != 1:
        raise ValueError('missing or repeated bridge statistics')
    return dict(zip(('syncs', 'retakes', 'late', 'op'), map(int, found[0])))


class Runner:
    def __init__(self, args, evidence, home):
        self.args, self.e = args, evidence
        self.kirimasim = str(K.paths(home)['kirimasim'])
        self.plugin = K.paths(home)['plugin']
        self.builds = {}

    def command(self, host, defines, directory):
        if host == 'kirimasim':
            return [self.kirimasim, '--timescale=1ps/1ps', '--top=' + TOP, f'--vpi={self.plugin}',
                    *defines, *map(str, SOURCES)]
        key = ' '.join(defines)
        if key not in self.builds:
            binary = self.e.out / f'icarus-{len(self.builds)}.vvp'
            self.builds[key] = binary, E.P.execute(
                [self.args.iverilog, '-g2012', '-s', TOP, *defines, '-o', str(binary),
                 *map(str, SOURCES)], binary.with_suffix('.log'), self.args.timeout, self.e.out)
        binary, build = self.builds[key]
        if build['error'] or build['returncode'] != 0:
            raise ValueError('Icarus build failed; see ' + str(binary.with_suffix('.log')))
        return [self.args.vvp, f'-M{self.plugin.parent}', '-m' + self.plugin.stem, str(binary)]

    def simulate(self, host, key, plan, mutation=0, expected=None, broken=False):
        """One host run. Returns the classified status and what it recorded."""
        directory = self.e.out / key
        directory.mkdir(parents=True)
        (directory / 'vectors.txt').write_text(plan.text())
        (directory / 'circuit.cir').write_text(M.netlist(plan.stop_ps(), broken))
        defines = [f'-DAMS_PERIOD_PS={plan.period_ps}', f'-DAMS_MUTATION={mutation}']
        plus = [f'+ams_netlist={directory / "circuit.cir"}', '+ams_scope=' + TOP,
                '+ams_drive=Vin:vin_v', *PROBES, '+ams_stats',
                f'+VECTORS={directory / "vectors.txt"}', f'+CSV={directory / "trace.csv"}',
                f'+PROBES={directory / "probes.txt"}', f'+CHECKS={len(plan.rows)}']
        if self.args.waves:
            plus.append(f'+WAVE={directory / "wave.vcd"}')
        execution = E.P.execute([*self.command(host, defines, directory), *plus],
                                directory / 'simulation.log', self.args.timeout, directory)
        log = (directory / 'simulation.log').read_text(errors='replace')
        bridge = [line for line in log.splitlines() if line.startswith('kirimasim-ams: error')]
        detail = dict(host=host, returncode=execution['returncode'], seconds=execution['seconds'],
                      rows=len(plan.rows), bridge_errors=bridge[:3])
        if expected == 'AMS_ERROR':
            # The host may exit with 0 after the bridge asks it to finish; only the diagnostic
            # and the missing completion tell the error apart.
            ok = bool(bridge) and 'RESULT PASS' not in log and not execution['error']
            return dict(status='detected' if ok else 'error', detail=detail, log=log)
        status, message = E.P.classify(dict(checks=len(plan.rows), expected_failure=expected),
                                       execution, log)
        detail['message'] = message
        if status == 'pass':
            try:
                if bridge:
                    raise ValueError('bridge error in a passing run: ' + bridge[0])
                if re.findall(r'^COUNT steps=(\d+)$', log, re.M) != [str(len(plan.rows))]:
                    raise ValueError('missing or repeated completion count')
                detail['stats'] = stats(log)
                if detail['stats']['late']:
                    raise ValueError('late A/D deposits')
            except ValueError as exc:
                status, detail['message'] = 'error', str(exc)
        return dict(status=status, detail=detail, log=log, directory=directory)


def waveform_errors(plan, records):
    """Largest difference between each recorded voltage and the closed form at the record's own
    tick, over the whole run and over the records within one analog step of an instant that forms
    a compared answer. The bridge commits an analog point at the tick it rounds up to, so the
    record for an instant may carry the next tick."""
    worst = dict(dac=0.0, hold=0.0)
    error = []
    for name, time_ps, value in records:
        hold, dac = M.voltages(plan, time_ps * 1e-12)
        error.append((time_ps, abs(value - (dac if name == 'dac' else hold))))
        worst[name] = max(worst[name], error[-1][1])
    error.sort()
    times = [time_ps for time_ps, _ in error]
    window = round(M.STEP_S * 1e12)
    decision = 0.0
    instants = M.decision_times(plan)
    for time_s in instants:
        instant = round(time_s * 1e12)
        near = error[bisect.bisect_left(times, instant - window):
                     bisect.bisect_right(times, instant + window)]
        if not near:
            raise ValueError(f'no record near the decision at {instant} ps')
        decision = max(decision, *(value for _, value in near))
    return dict(points=len(records), instants=len(instants), dac_v=worst['dac'],
                hold_v=worst['hold'], decision_v=decision)


def plan_ids(profile, seed):
    seeds = list(range(seed, seed + (3 if profile == 'nightly' else 1)))
    ids = ['toolchain', 'ams-installation']
    for clock in ('slow', 'fast'):
        ids += [f'{clock}/{"codes" if clock == "slow" else "settling"}-{h}' for h in HOSTS]
        ids.append(f'{clock}/hosts-agree')
    ids += ['slow/fixed', 'slow/waveforms', *[f'slow/random-seed{s}' for s in seeds],
            *[f'slow/detect-mutation{m}' for m in MUTANTS], 'fast/waveforms',
            'fast/detect-ideal-model', *[f'detect-netlist-error-{h}' for h in HOSTS],
            'coverage', 'source-freshness']
    return ids, seeds


def run(args):
    requirements = HERE / 'requirements.json'
    _, goals = E.C.catalog(requirements)
    ids, seeds = plan_ids(args.profile, args.seed)
    sources = [Path(__file__), Path(M.__file__), Path(K.__file__), K.CONFIG, *SOURCES, requirements]
    plan = dict(hosts=HOSTS, mutants=MUTANTS, seeds=seeds, bits=M.BITS, vref_v=M.VREF_V,
                tau_dac_s=M.TAU_DAC_S, tau_hold_s=M.TAU_HOLD_S, delay_s=M.DELAY_S,
                step_s=M.STEP_S, slow_ps=M.SLOW_PS, fast_ps=M.FAST_PS, margin_v=M.MARGIN_V,
                wave_tolerance_v=M.WAVE_TOLERANCE_V,
                decision_tolerance_v={c: M.decision_tolerance(p)
                                      for c, p in (('slow', M.SLOW_PS), ('fast', M.FAST_PS))})
    e = E.Evidence(NAME, args, sources, plan, ids)
    tools = {n: E.P.execute([getattr(args, n), '-V'], e.out / (n + '-version.log'), args.timeout,
                            e.out) for n in ('iverilog', 'vvp')}
    e.check('toolchain', all(not r['error'] and r['returncode'] == 0 for r in tools.values()),
            tools)
    prefix_log = e.out / 'kirimasim-ams-prefix.log'
    probe = E.P.execute([args.kirimasim_ams_config, '--prefix'], prefix_log, args.timeout, e.out)
    if probe['error'] or probe['returncode'] != 0:
        raise ValueError('kirimasim-ams configuration unavailable; run tools/setup_kirimasim_ams.py')
    home = Path(prefix_log.read_text().strip()).resolve()
    snapshot = K.snapshot(home)
    E.P.write_json(e.out / 'kirimasim-ams-source.json', snapshot)
    probe = K.probe(home, args.timeout)
    e.check('ams-installation', probe['success'], probe)
    runner = Runner(args, e, home)
    hits = set()
    late_free = []

    def passing(key, host, plan):
        result = runner.simulate(host, key, plan)
        ok = result['status'] == 'pass'
        e.check(key, ok, result['detail'])
        if ok:
            late_free.append(key)
        return result if ok else None

    def same(key, results, goal):
        a, b = results
        if a is None or b is None:
            return e.check(key, False, 'a host run failed')
        differences = []
        if (a['directory'] / 'trace.csv').read_bytes() != (b['directory'] / 'trace.csv').read_bytes():
            differences.append('trace.csv')
        # Both probes can change in one time step, and the order in which their
        # always blocks run is not defined, so the records are compared sorted.
        if sorted(read_probes(a['directory'] / 'probes.txt')) != sorted(read_probes(b['directory'] / 'probes.txt')):
            differences.append('probes.txt')
        sa, sb = a['detail']['stats'], b['detail']['stats']
        if (sa['syncs'], sa['retakes']) != (sb['syncs'], sb['retakes']):
            differences.append('synchronizations')
        if e.check(key, not differences, dict(differences=differences, stats=dict(zip(HOSTS, (sa, sb))))):
            hits.add(goal)

    def waves(key, plan, result, goals_hit):
        if result is None:
            return e.check(key, False, 'the run it reads failed')
        errors = waveform_errors(plan, read_probes(result['directory'] / 'probes.txt'))
        limit = M.decision_tolerance(plan.period_ps)
        ok = (errors['points'] > 0 and max(errors['dac_v'], errors['hold_v']) <= M.WAVE_TOLERANCE_V
              and errors['decision_v'] <= limit)
        if e.check(key, ok, dict(errors, wave_tolerance_v=M.WAVE_TOLERANCE_V,
                                 decision_tolerance_v=limit)):
            hits.update(goals_hit)

    # 1. Both hosts: the settled clock on the cases where most bits change, then the fast clock.
    codes = codes_plan()
    same('slow/hosts-agree', [passing(f'slow/codes-{h}', h, codes) for h in HOSTS], 'hosts/slow')
    fast, kept = M.settling_plan()
    fast_runs = [passing(f'fast/settling-{h}', h, fast) for h in HOSTS]
    same('fast/hosts-agree', fast_runs, 'hosts/fast')
    if all(fast_runs):
        hits.add('settling/predicted-codes')
        if any(item['code'] != item['ideal'] for item in kept):
            hits.add('settling/differs-from-ideal')

    # 2. Icarus: every code and threshold, voltages, random operation and the SAR mutations.
    fixed = M.fixed_plan()
    result = passing('slow/fixed', 'icarus', fixed)
    if result is not None:
        hits.update(fixed.goals)
        codes_seen = {c['code'] for c in fixed.conversions}
        inputs = [c['vin'] for c in fixed.conversions]
        if codes_seen == set(range(M.CODES)):
            hits.add('loop/every-code')
        if all(c['code'] == M.ideal_code(c['vin']) for c in fixed.conversions):
            hits.update({'loop/threshold-below', 'loop/threshold-above'})
        if min(inputs) < 0 and max(inputs) > M.VREF_V:
            hits.update({'loop/clamp-low', 'loop/clamp-high'})
    waves('slow/waveforms', fixed, result, {'wave/dac', 'wave/hold', 'wave/decisions'})
    for seed in seeds:
        line = M.random_plan(seed, 60 if args.profile == 'smoke' else 400)
        if passing(f'slow/random-seed{seed}', 'icarus', line) is not None:
            hits.update(line.goals)
    for mutation, label in MUTANTS.items():
        key = f'slow/detect-mutation{mutation}'
        result = runner.simulate('icarus', key, fixed, mutation=mutation, expected=label)
        e.check(key, result['status'] == 'detected', result['detail'])
    waves('fast/waveforms', fast, fast_runs[1], set())
    ideal, _ = M.settling_plan(settled=True)
    result = runner.simulate('icarus', 'fast/detect-ideal-model', ideal, expected='AMS_CMP')
    if e.check('fast/detect-ideal-model', result['status'] == 'detected', result['detail']):
        hits.add('settling/ideal-model-detected')
    for host in HOSTS:
        key = f'detect-netlist-error-{host}'
        result = runner.simulate(host, key, codes, expected='AMS_ERROR', broken=True)
        if e.check(key, result['status'] == 'detected', result['detail']):
            hits.add('bridge/error-' + host)
    if late_free:
        hits.add('bridge/no-late-deposits')
    e.check('coverage', goals <= hits, dict(hit=sorted(hits), missing=sorted(goals - hits)))
    frozen = json.loads((e.out / 'manifest.json').read_text())['source_sha256']
    changed = [name for name, sha in frozen.items() if K.digest(ROOT / name) != sha]
    K.verify(snapshot)
    e.check('source-freshness', not changed, changed)
    return e.finish()


def main():
    parser = E.parser(__doc__, NAME)
    parser.set_defaults(timeout=600)
    parser.add_argument('--waves', action='store_true')
    parser.add_argument('--kirimasim-ams-config', default='lsi-kirimasim-ams-config')
    args = parser.parse_args()
    E.validate(parser, args)
    command = shutil.which(args.kirimasim_ams_config)
    if command:
        args.kirimasim_ams_config = str(Path(command).absolute())
    try:
        return run(args)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print('RUNNER_ERROR', exc, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
