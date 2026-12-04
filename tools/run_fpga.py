#!/usr/bin/env python3
"""Verify the iCEBreaker exercise with pinned tools; never program hardware."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import oss_cad as O
import quality_common as Q

ROOT = Q.ROOT
EX = ROOT / 'examples/manual-fpga-icebreaker'
CORE = ROOT / 'examples/local-synth-testbench/rtl'
INPUTS = [CORE / 'alu_unit.sv', CORE / 'selftest_harness.sv',
          EX / 'icebreaker_selftest.sv', EX / 'board_tb.sv', EX / 'icebreaker.pcf']
TOOLS = ('iverilog', 'vvp', 'yosys', 'nextpnr-ice40', 'icepack')
MUTATIONS = (0, 7)
SEEDS = (1, 17)
FREQUENCY = 12.0


def good(execution):
    return execution['error'] is None and execution['returncode'] == 0


def verdict(execution, log, expected, negative=False):
    """Reject crashes, timeouts, missing results and unexpected failures."""
    if execution['error'] is not None:
        return False
    lines = log.splitlines()
    markers = [line for line in lines if line.startswith('PASS FPGA_BOARD')]
    if negative:
        return (execution['returncode'] == 1 and not markers
                and sum(bool(re.search(r'FPGA_LED expected=10 actual=01\s*$', line))
                        for line in lines) == 1
                and 'FPGA_TIMEOUT' not in log)
    return (execution['returncode'] == 0
            and markers == [f'PASS FPGA_BOARD expected_pass={expected}']
            and 'FPGA_LED' not in log and 'FPGA_TIMEOUT' not in log)


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def constraint_matches(constraint):
    """nextpnr keeps the clock constraint as a whole number of picoseconds and reports it back as a
    frequency: 12 MHz (83333.33 ps) is stored as 83333 ps and reported as 12.00004768 MHz. Compare
    the periods, and accept a difference below one picosecond."""
    return number(constraint) and constraint > 0 and abs(1e6 / constraint - 1e6 / FREQUENCY) < 1.0


def implementation_ok(data):
    """Do not accept missing clocks or missing resource data as timing success."""
    if not isinstance(data, dict):
        return False
    clocks, utilization = data.get('fmax'), data.get('utilization')
    if not isinstance(clocks, dict) or len(clocks) != 1:
        return False
    for clock, values in clocks.items():
        if 'CLK' not in clock or not isinstance(values, dict):
            return False
        achieved, constraint = values.get('achieved'), values.get('constraint')
        if not (number(achieved) and number(constraint)
                and constraint_matches(constraint)
                and achieved >= constraint):
            return False
    if not isinstance(utilization, dict) or not utilization:
        return False
    for values in utilization.values():
        if not isinstance(values, dict):
            return False
        used, available = values.get('used'), values.get('available')
        if not (number(used) and number(available) and 0 <= used <= available):
            return False
    return utilization.get('ICESTORM_LC', {}).get('used', 0) > 0


def nonempty(path):
    return path.is_file() and path.stat().st_size > 0


def plan():
    checks = ['toolchain', 'versions']
    for m in MUTATIONS:
        prefix = f'mutation-{m}/'
        checks += [prefix + n for n in ('rtl-build', 'rtl-test')]
        if m == 7:
            checks += [prefix + n for n in ('rtl-negative-build', 'rtl-negative-test')]
        checks += [prefix + n for n in ('synthesis', 'mapped-build', 'mapped-test')]
        if m == 7:
            checks += [prefix + n for n in ('mapped-negative-build', 'mapped-negative-test')]
        for seed in SEEDS:
            checks += [prefix + f'seed-{seed}/' + n for n in ('route', 'bitstream')]
    return checks + ['toolchain-freshness', 'source-freshness']


def run(args):
    O.prepare_environment()
    home = args.oss_home.resolve()
    os.environ['PATH'] = str(home / 'bin') + os.pathsep + os.environ.get('PATH', '')
    report = Q.Report('fpga-icebreaker', args.out,
                      [Path(__file__), Path(O.__file__), O.CONFIG, *INPUTS],
                      plan(), dict(device='iCE40UP5K', package='sg48', frequency_mhz=FREQUENCY,
                                   seeds=SEEDS, mutations=MUTATIONS, hardware_programming=False,
                                   commit=subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'],
                                                                  text=True, timeout=30).strip()))

    def execute(tool, flags, directory, log):
        return Q.P.execute([bins[tool], *map(str, flags)], directory / log, args.timeout, directory)

    try:
        snapshot = O.verify(home)
        bins = {name: O.bin_path(home, name) for name in TOOLS}
        cells = home / 'share/yosys/ice40/cells_sim.v'
        if not nonempty(cells):
            raise ValueError('iCE40 simulation cell library missing: ' + str(cells))
        Q.write(report.out / 'oss-source.json', snapshot)
        report.check('toolchain', True, snapshot)
    except (OSError, ValueError, RuntimeError) as exc:
        report.check('toolchain', False, str(exc))
        return report.finish()

    try:
        versions = {name: execute(name, flags, report.out, name + '-version.log')
                    for name, flags in (('iverilog', ['-V']), ('vvp', ['-V']),
                                        ('yosys', ['-V']), ('nextpnr-ice40', ['--version']))}
        # icepack has no portable version flag; the whole distribution is pinned.
        versions['icepack'] = dict(path=bins['icepack'], sha256=O.digest(bins['icepack']))
        Q.write(report.out / 'tools.json', versions)
        if not report.check('versions', all(good(versions[n]) for n in TOOLS if n != 'icepack'), versions):
            return report.finish()

        def simulate(d, m, mapped, expected, negative=False):
            stage = ('mapped' if mapped else 'rtl') + ('-negative' if negative else '')
            prefix = d.name + '/' + stage
            binary = stage + '.vvp'
            flags = ['-g2012', '-s', 'board_tb', f'-Pboard_tb.EXPECT_PASS={expected}', '-o', binary]
            if mapped:
                flags += ['-DMAPPED_NETLIST', str(cells), 'mapped.v']
            else:
                flags += [f'-Pboard_tb.MUTATION={m}', 'alu_unit.sv',
                          'selftest_harness.sv', 'icebreaker_selftest.sv']
            build = execute('iverilog', flags + ['board_tb.sv'], d, stage + '-build.log')
            if report.check(prefix + '-build', good(build) and nonempty(d / binary), build):
                result = execute('vvp', [binary], d, stage + '.log')
                report.check(prefix + '-test',
                             verdict(result, (d / (stage + '.log')).read_text(errors='replace'),
                                     expected, negative), result)

        for m in MUTATIONS:
            d = report.out / f'mutation-{m}'
            d.mkdir()
            for source in INPUTS:
                target = d / source.name
                shutil.copyfile(source, target)
                if Q.digest(target) != report.sources[str(source.absolute())]:
                    raise ValueError('copied input differs from manifest: ' + str(source))
            simulate(d, m, False, int(m == 0))
            if m == 7:
                simulate(d, m, False, 1, negative=True)

            script = ('read_verilog -sv alu_unit.sv selftest_harness.sv icebreaker_selftest.sv; '
                      f'chparam -set MUTATION {m} icebreaker_selftest; '
                      'synth_ice40 -top icebreaker_selftest -json design.json; '
                      'check -assert; stat; write_verilog -noattr mapped.v')
            synthesis = execute('yosys', ['-l', 'synthesis.log', '-p', script], d, 'yosys-console.log')
            if not report.check(d.name + '/synthesis', good(synthesis)
                                and nonempty(d / 'design.json') and nonempty(d / 'mapped.v'), synthesis):
                continue
            simulate(d, m, True, int(m == 0))
            if m == 7:
                simulate(d, m, True, 1, negative=True)

            for seed in SEEDS:
                stem = f'seed-{seed}'
                p = d / stem
                p.mkdir()
                route = execute('nextpnr-ice40',
                                ['--up5k', '--package', 'sg48', '--freq', '12', '--seed', seed,
                                 '--json', '../design.json', '--pcf', '../icebreaker.pcf',
                                 '--asc', 'design.asc', '--report', 'implementation.json'],
                                p, 'implementation.log')
                try:
                    timing = json.loads((p / 'implementation.json').read_text())
                except (OSError, ValueError):
                    timing = None
                prefix = d.name + '/' + stem
                if not report.check(prefix + '/route', good(route) and nonempty(p / 'design.asc')
                                    and implementation_ok(timing), dict(execution=route, report=timing)):
                    continue
                packed = execute('icepack', ['design.asc', 'design.bin'], p, 'icepack.log')
                binary = p / 'design.bin'
                exists = nonempty(binary)
                report.check(prefix + '/bitstream', good(packed) and exists,
                             dict(execution=packed, bytes=binary.stat().st_size if exists else 0,
                                  sha256=Q.digest(binary) if exists else None))
    except (OSError, ValueError, RuntimeError) as exc:
        Q.write(report.out / 'runner-error.json', dict(error=str(exc)))

    try:
        final = O.verify(home)
        report.check('toolchain-freshness', final == snapshot, final)
    except (OSError, ValueError, RuntimeError) as exc:
        report.check('toolchain-freshness', False, str(exc))
    changed = report.fresh()
    report.check('source-freshness', not changed, changed)
    return report.finish()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--oss-home', required=True, type=Path)
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--timeout', type=float, default=180)
    a = p.parse_args()
    if not math.isfinite(a.timeout) or a.timeout <= 0:
        p.error('finite positive command timeout required')
    try:
        return run(a)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print('FPGA_RUNNER_ERROR', exc, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
