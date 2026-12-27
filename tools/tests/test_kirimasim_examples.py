"""Keep the simulator bridge strict about parameters, provenance and failures."""
from collections import Counter
import contextlib
import importlib.util
import io
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

PATH = Path(__file__).resolve().parents[1] / 'run_kirimasim_examples.py'
SPEC = importlib.util.spec_from_file_location('kirimasim_examples', PATH)
K = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(K)
RESULTS_PATH = PATH.with_name('kirimasim_results.py')
RESULTS_SPEC = importlib.util.spec_from_file_location('kirimasim_results', RESULTS_PATH)
R = importlib.util.module_from_spec(RESULTS_SPEC)
RESULTS_SPEC.loader.exec_module(R)
UVM_PATH = PATH.with_name('kirimasim_uvm_check.py')
UVM_SPEC = importlib.util.spec_from_file_location('kirimasim_uvm_check', UVM_PATH)
U = importlib.util.module_from_spec(UVM_SPEC)
UVM_SPEC.loader.exec_module(U)
REPORT_PATH = PATH.with_name('kirimasim_uvm_report.py')
REPORT_SPEC = importlib.util.spec_from_file_location('kirimasim_uvm_report', REPORT_PATH)
V = importlib.util.module_from_spec(REPORT_SPEC)
REPORT_SPEC.loader.exec_module(V)


class KirimasimExamplesTests(unittest.TestCase):
    def test_parameters_preserve_top_hierarchy_and_reject_ambiguous_flags(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / 'tb.sv'
            source.write_text('module tb; parameter DEPTH=3; endmodule\n')
            argv = ['-g2012', '-s', 'tb', '-o', str(Path(temp) / 'sim.vvp'),
                    '-Ptb.DEPTH=1', str(source)]
            top, _, parameters, _ = K.parse_compile(argv)
            self.assertEqual(top, 'tb')
            self.assertIn('defparam tb.DEPTH = 1;', K.parameter_source(parameters))
            for extra in (['-Pother.DEPTH=2'], ['-Ptb.DEPTH=2'], ['-s', 'other'],
                          ['-DIGNORE_CHECKS'], ['-Ptb.X=1; $finish;'], [str(source)]):
                with self.subTest(extra=extra), self.assertRaises(ValueError):
                    K.parse_compile(argv + extra)
            with self.assertRaises(ValueError):
                K.parse_compile(argv[1:])

    def test_wall_time_limit_is_whole_seconds_and_never_shortened(self):
        for timeout, expected in ((60, '60'), (60.0, '60'), (0.5, '1'), (1.5, '2')):
            with self.subTest(timeout=timeout):
                command = K.source_command('engine', 'tb', [Path('tb.sv')], Path('p.sv'), timeout)
                self.assertIn('--max-wall-time=' + expected, command)

    def test_shim_runs_with_spaces_in_the_interpreter_path(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp) / 'a b'
            base.mkdir()
            python = base / 'python3'
            python.symlink_to(sys.executable)
            config = base / 'adapter.json'
            config.write_text(json.dumps(dict(version='engine-v1')))
            K.write_shim(base / 'vvp', 'run', str(python))
            result = subprocess.run([base / 'vvp', '-V'], capture_output=True, text=True, timeout=30,
                                    env=dict(os.environ, KIRIMASIM_ADAPTER_CONFIG=str(config)))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('engine-v1', result.stdout)

    def test_source_snapshot_is_relative_to_the_resolved_root_and_covers_the_adapter(self):
        inputs = K.snapshot_inputs()
        self.assertIn(PATH, inputs)
        self.assertTrue(all(p.is_relative_to(K.ROOT) for p in inputs))

    def test_stale_source_or_binary_cannot_be_replayed(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            binary, source, recipe = [base / name for name in ('engine', 'tb.sv', 'sim.vvp')]
            binary.write_bytes(b'engine-v1')
            source.write_text('module tb; endmodule\n')
            config = K.binary_config(binary)
            self.assertEqual(binary.stat().st_mode & 0o777, 0o555)
            data = dict(format='kirimasim-source-recipe-v1', binary_sha256=K.digest(binary),
                        source_sha256={str(source): K.digest(source)})
            recipe.write_text(json.dumps(data))
            self.assertEqual(K.verify_recipe(recipe, config), data)
            source.write_text('module changed; endmodule\n')
            with self.assertRaisesRegex(ValueError, 'source changed'):
                K.verify_recipe(recipe, config)
            source.write_text('module tb; endmodule\n')
            self.assertEqual(K.verify_recipe(recipe, config), data)
            binary.chmod(0o755)
            binary.write_bytes(b'engine-v2-rebuilt')
            with self.assertRaisesRegex(ValueError, 'binary changed'):
                K.verify_recipe(recipe, config)
            self.assertTrue(K.binary_changed(config))

    def test_a_rewrite_that_keeps_the_identity_is_caught_when_the_campaign_ends(self):
        with tempfile.TemporaryDirectory() as temp:
            binary = Path(temp) / 'engine'
            binary.write_bytes(b'engine-v1')
            config = K.binary_config(binary)
            self.assertFalse(K.binary_changed(config))
            K.check_binary(config)
            # Same size, same inode and the modification time put back: only the full hash differs.
            mtime = binary.stat().st_mtime_ns
            binary.chmod(0o755)
            binary.write_bytes(b'engine-v2')
            os.utime(binary, ns=(mtime, mtime))
            K.check_binary(config)
            self.assertTrue(K.binary_changed(config))
            # Replacing the file gives it a new inode, which each tool start notices.
            replacement = Path(temp) / 'replacement'
            replacement.write_bytes(b'engine-v1')
            os.utime(replacement, ns=(mtime, mtime))
            os.replace(replacement, binary)
            with self.assertRaisesRegex(ValueError, 'binary changed'):
                K.check_binary(config)

    def test_crash_timeout_and_unsupported_never_count_as_detection(self):
        lower = dict(phase='lower', returncode=0)
        run = dict(phase='run', returncode=1)  # Expected $fatal is checked by original runner.
        self.assertTrue(K.audit_events([lower, run])['success'])
        for bad in (dict(run, returncode=-11), dict(run, returncode=124),
                    dict(run, unsupported=['feature']), dict(run, error='host timeout'),
                    dict(lower, returncode=2)):
            with self.subTest(bad=bad):
                self.assertFalse(K.audit_events([lower, run, bad])['success'])
        self.assertFalse(K.audit_events([lower])['success'])
        self.assertFalse(K.audit_events([])['success'])

    def test_formal_and_other_engines_are_excluded_from_selection(self):
        registry = dict(examples=[dict(id='fifo', kind='simulation', tools=['iverilog', 'vvp']),
                                  dict(id='proof', kind='formal', tools=['sby']),
                                  dict(id='cpp', kind='simulation', tools=['verilator'])])
        self.assertEqual(K.selected_entries(registry, None), ['fifo'])
        with self.assertRaises(ValueError):
            K.selected_entries(registry, ['cpp'])

    def test_exit_codes_can_be_counted_for_the_simulations_alone(self):
        events = [dict(phase='lower', returncode=0), dict(phase='run', returncode=0),
                  dict(phase='run', returncode=1)]
        self.assertEqual(K.returncode_counts(events), {'0': 2, '1': 1})
        self.assertEqual(K.returncode_counts(events, 'run'), {'0': 1, '1': 1})


HARNESS = K.ROOT / 'examples/local-uvm-random/sim_main.cpp'
# A stand-in for kirimasim: it saves a one-line SIR, and a run writes the result
# and coverage files it is asked for. +HANG=1 ends quiescent, +FAIL=1 exits 1.
FAKE_ENGINE = r'''#!/usr/bin/env python3
import json, sys
args = sys.argv[1:]
if "--dump-sir=1" in args:
    json.dump(args, open("lowered.json", "w"))
    print('sir 1 design{timePrecision=-12;sources=["tb.sv"];}')
    sys.exit(0)
options = dict(a.split("=", 1) for a in args if a.startswith("--") and "=" in a)
plus = [a for a in args if a.startswith("+")]
if "--load-sir" not in options or any(a.endswith(".sv") for a in args):
    sys.exit(3)
if "+NORESULT=1" not in plus:
    json.dump({"end": {"reason": "quiescent" if "+HANG=1" in plus else "finish"}}, open(options["--result"], "w"))
if "--coverage" in options:
    json.dump({"schema": "kirimasim.coverage/1", "points": [{}], "directives": [
        {"kind": "cover-property", "name": "top.cp_hit", "source": [0, 5, 3],
         "attempts": 9, "successes": 2, "vacuous": 0}]}, open(options["--coverage"], "w"))
print("RAN", " ".join(plus))
sys.exit(1 if "+FAIL=1" in plus else 0)
'''


def records(text):
    """Read coverage records the way the UVM runners do."""
    found = []
    for line in text.splitlines():
        if not line or line.startswith('#'):
            continue
        match = re.fullmatch(r"C '([^']*)' (\d+)", line)
        found.append((dict(p.split('\x02', 1) for p in match[1].split('\x01') if p), int(match[2])))
    return found


class KirimasimVerilatorTests(unittest.TestCase):
    """The uvm suite stands in for Verilator without loosening what the runners check."""

    def build_argv(self, base, *extra):
        (base / 'inc').mkdir(exist_ok=True)
        (base / 'tb.sv').write_text('module top; endmodule\n')
        return ['--top-module', 'top', '--Mdir', str(base / 'build'), '-I' + str(base / 'inc'),
                '+define+UVM_NO_DPI', '--timing', '--trace', '--assert', '-Wno-fatal', '-j', '4',
                str(base / 'tb.sv'), *extra]

    def test_only_the_builds_of_the_uvm_runners_are_accepted(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            binary = self.build_argv(base, '--binary')
            spec = K.parse_verilator(binary)
            # Verilator's default timescale is 1ps/1ps.
            self.assertEqual((spec['top'], spec['harness'], spec['timescale'], spec['coverage']),
                             ('top', None, '1ps/1ps', False))
            self.assertTrue(K.parse_verilator(binary + ['--coverage-user'])['coverage'])
            harnessed = self.build_argv(base, '--cc', '--exe', '--build', '--coverage-user', str(HARNESS))
            self.assertEqual(K.parse_verilator(harnessed)['harness'], 'examples/local-uvm-random/sim_main.cpp')
            self.assertTrue(K.parse_verilator(harnessed)['coverage'])
            self.assertEqual(K.parse_verilator(binary + ['--timescale', '1ns/1ps'])['timescale'], '1ns/1ps')
            (base / 'main.cpp').write_text('int main(){return 0;}\n')
            for argv in (binary + ['--lint-only'], binary + ['-GDEPTH=2'], binary + ['--x-assign', 'fast'],
                         binary + ['+incdir+' + temp], binary + ['+define+A;B'], binary + [str(base / 'tb.sv')],
                         binary + ['--top-module', 'other'], binary + ['--timescale', '2ns/1ps'],
                         binary + [str(HARNESS)], binary + ['--cc'],
                         self.build_argv(base, '--cc', '--exe', '--build'),
                         self.build_argv(base, '--cc', '--exe', '--build', str(base / 'main.cpp')),
                         self.build_argv(base, '--cc', '--build', str(HARNESS)),
                         [a for a in binary if not a.startswith('--Mdir') and a != str(base / 'build')]):
                with self.subTest(argv=argv[-2:]), self.assertRaises(ValueError):
                    K.parse_verilator(argv)

    def test_the_uvm_suite_takes_only_uvm_examples_built_with_verilator(self):
        registry = dict(examples=[
            dict(id='uvm', kind='simulation', options=['uvm-home'], tools=['c++', 'make', 'verilator']),
            dict(id='uvm-icarus', kind='simulation', options=['uvm-home'], tools=['verilator', 'iverilog', 'vvp', 'z3']),
            dict(id='plain', kind='simulation', options=[], tools=['verilator', 'make', 'c++']),
            dict(id='formal', kind='simulation', options=['uvm-home'], tools=['verilator', 'sby']),
            dict(id='all', kind='aggregate', options=['uvm-home'], tools=[]),
            dict(id='fifo', kind='simulation', tools=['iverilog', 'vvp'])])
        self.assertEqual(K.selected_entries(registry, None, 'uvm'), ['uvm', 'uvm-icarus'])
        self.assertEqual(K.selected_entries(registry, None), ['fifo'])
        with self.assertRaises(ValueError):
            K.selected_entries(registry, ['plain'], 'uvm')
        real = K.selected_entries(json.loads((K.ROOT / 'tools/regressions.json').read_text()), None, 'uvm')
        self.assertIn('local-uvm', real)
        self.assertNotIn('local-mxfp4', real)

    def test_the_sir_source_table_is_read_across_escapes_and_chunks(self):
        with tempfile.TemporaryDirectory() as temp:
            sir = Path(temp) / 'design.sir'
            long_name = 'd/' + 'x' * (1 << 20) + '.sv'
            sir.write_bytes(b'sir 1 design{timePrecision=-12;sources=["a.sv","q\\"\\\\b.sv","t\\09c.sv","' +
                            long_name.encode() + b'"];x=1;}\n')
            self.assertEqual(K.sir_sources(sir), ['a.sv', 'q"\\b.sv', 't\tc.sv', long_name])
            sir.write_bytes(b'sir 1 design{timePrecision=-12;sources=[];}\n')
            self.assertEqual(K.sir_sources(sir), [])
            for bad in (b'; sir format 0\n', b'sir 1 design{timePrecision=-12;sources=["a.sv"',
                        b'sir 1 design{timePrecision=-12;sources=["a\\zz"];}'):
                with self.subTest(bad=bad):
                    sir.write_bytes(bad)
                    with self.assertRaises(ValueError):
                        K.sir_sources(sir)

    def test_coverage_records_carry_cover_properties_and_count_unnamed_bins(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            sir, coverage = base / 'd.sir', base / 'c.json'
            sir.write_bytes(b'sir 1 design{timePrecision=-12;sources=["x.sv","tb/top.sv"];}\n')
            row = dict(kind='cover-property', name='top.cp_a', source=[1, 10, 3], attempts=7, successes=4, vacuous=0)
            document = dict(schema='kirimasim.coverage/1', points=[{}, {}], directives=[row])
            coverage.write_text(json.dumps(document))
            text, summary = K.verilator_coverage(coverage, sir, base / 'build')
            self.assertEqual(summary, dict(cover_properties=1, bins=0, bins_left_out=2))
            self.assertIn('2 bins are left out', text)
            [(meta, count)] = records(text)
            self.assertEqual((meta['t'], meta['o'], meta['h'], count), ('user', 'cp_a', 'TOP.top.cp_a', 4))
            self.assertEqual(Path(meta['f']), (base / 'build/tb/top.sv').resolve())
            for changed in (dict(schema='other'), dict(directives=[dict(row, vacuous=1)]),
                            dict(directives=[dict(row, kind='cover-sequence', matches=1)]),
                            dict(directives=[dict(row, name="top.it's")]), dict(directives=[dict(row, name=7)]),
                            dict(directives=[dict(row, source=[-1, 10, 3])]),
                            dict(directives=[dict(row, source=[2, 10, 3])]),
                            dict(directives=[dict(row, source=[True, 10, 3])]),
                            dict(directives=[dict(row, successes='4')]), dict(directives=[dict(row, successes=4.0)]),
                            dict(directives=[dict(row, successes=-1)]), dict(directives=[dict(row, vacuous=False)])):
                with self.subTest(changed=changed):
                    coverage.write_text(json.dumps(dict(document, **changed)))
                    with self.assertRaises((ValueError, KeyError)):
                        K.verilator_coverage(coverage, sir, base)
            coverage.write_text('[]')
            with self.assertRaises(ValueError):
                K.verilator_coverage(coverage, sir, base)

    def test_covergroup_bins_are_written_as_the_pinned_verilator_writes_them(self):
        def bin_row(name, hits, label='a', kind='coverpoint-bin', instance=0, line=15):
            return dict(instance=[1, 7, 0, 9, instance], kind=kind, label=label, name=name, source=[1, line, 4], hits=hits)
        rows = [bin_row('cfg', 2), bin_row('idreg', 0), bin_row('<cfg,read>', 1, 'aw', 'cross-bin', line=18),
                bin_row('cfg', 3, instance=1), bin_row('idreg', 0, instance=1)]
        types = {0: 'p::c::bus_cg', 1: 'p::c::bus_cg', 2: 'top.mg'}
        # What Verilator names in another way, or what has no name, is counted and not translated.
        other = [bin_row('b[1]', 1), bin_row('auto[0:3]', 1), bin_row('1=>2', 1), bin_row('rest', 1, kind='coverpoint-default-bin'),
                 bin_row('declared', 1, 'aw', 'cross-bin'), bin_row('<cfg>', 1, 'aw', 'cross-bin'),
                 bin_row('<b[1],read>', 1, 'aw', 'cross-bin'), bin_row('<cfg,>', 1, 'aw', 'cross-bin'),
                 bin_row('cfg', 1, label=''), bin_row('off', 1, 'm', instance=2), {}]
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            sir, coverage = base / 'd.sir', base / 'c.json'
            sir.write_bytes(b'sir 1 design{timePrecision=-12;sources=["x.sv","tb/pkg.sv"];}\n')
            document = dict(schema='kirimasim.coverage/1', directives=[], points=rows + other,
                            instances=[dict(id=[1, 7, 0, 9, n], type=name) for n, name in types.items()])
            coverage.write_text(json.dumps(document))
            text, summary = K.verilator_coverage(coverage, sir, base)
            self.assertEqual(summary, dict(cover_properties=0, bins=3, bins_left_out=len(other)))
            self.assertIn(f'{len(other)} bins are left out', text)
            source = str((base / 'tb/pkg.sv').resolve())
            # The fields and their order are those in a coverage.dat of Verilator 5.052; hits of all instances are summed.
            common = [('t', 'covergroup'), ('page', 'v_covergroup/__vlAnonCG_bus_cg'), ('f', source)]
            expected = [
                (common + [('l', '15'), ('n', '4'), ('bin', 'cfg'), ('h', '__vlAnonCG_bus_cg.a.cfg')], 5),
                (common + [('l', '15'), ('n', '4'), ('bin', 'idreg'), ('h', '__vlAnonCG_bus_cg.a.idreg')], 0),
                (common + [('l', '18'), ('n', '4'), ('bin', 'cfg_x_read'), ('cross', '1'), ('Cb', 'cfg,read'),
                           ('h', '__vlAnonCG_bus_cg.aw.cfg_x_read')], 1)]
            self.assertEqual([(list(meta.items()), count) for meta, count in records(text)], expected)
            for changed in (dict(hits=-1), dict(hits='1'), dict(hits=True), dict(source=[2, 15, 4]),
                            dict(source=[1, -1, 4]), dict(instance=[9, 9, 9, 9, 9]), dict(label=None), dict(name=7)):
                with self.subTest(changed=changed):
                    coverage.write_text(json.dumps(dict(document, points=[dict(rows[0], **changed)])))
                    with self.assertRaises((ValueError, KeyError, TypeError)):
                        K.verilator_coverage(coverage, sir, base)

    def test_a_known_harness_returns_2_when_the_events_run_out(self):
        self.assertEqual(K.verilated_code(True, 0, 'quiescent'), 2)
        self.assertEqual(K.verilated_code(True, 0, 'finish'), 0)
        self.assertEqual(K.verilated_code(True, 1, 'quiescent'), 1)
        self.assertEqual(K.verilated_code(True, 1, None), 1)
        self.assertEqual(K.verilated_code(False, 0, 'quiescent'), 0)

    def test_exit_0_without_a_known_end_is_an_error(self):
        for harnessed in (True, False):
            for reason in (None, 'time-limit', 'stop'):
                with self.subTest(harnessed=harnessed, reason=reason), self.assertRaises(ValueError):
                    K.verilated_code(harnessed, 0, reason)

    def test_build_and_run_through_the_left_binary(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            engine = base / 'engine'
            engine.write_text(FAKE_ENGINE)
            (base / 'events').mkdir()
            config = dict(K.binary_config(engine), version='engine-v1', events=str(base / 'events'), timeout=30)
            (base / 'adapter.json').write_text(json.dumps(config))
            env = dict(os.environ, KIRIMASIM_ADAPTER_CONFIG=str(base / 'adapter.json'))
            previous = os.getcwd()
            os.chdir(base)
            try:
                builds = (('harness', '--cc', '--exe', '--build', '--coverage-user', str(HARNESS)),
                          ('binary-coverage', '--binary', '--coverage-user'), ('binary', '--binary'))
                for name, *extra in builds:
                    argv = self.build_argv(base, *extra)
                    with contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(K.build_verilated(argv, config), 0)
                    lowered = json.loads((base / 'lowered.json').read_text())
                    for part in ('--top=top', '--timescale=1ps/1ps', '-I' + str(base / 'inc'),
                                 '+define+UVM_NO_DPI', str(base / 'tb.sv')):
                        self.assertIn(part, lowered)
                    harnessed, covered = name == 'harness', name != 'binary'
                    case = base / ('case-' + name)
                    case.mkdir()

                    def run(*plusargs):
                        return subprocess.run([base / 'build/Vtop', *plusargs], cwd=case, env=env,
                                              capture_output=True, text=True, timeout=60)

                    def check_records():
                        [(meta, count)] = records((case / 'coverage.dat').read_text())
                        self.assertEqual((meta['h'], count, Path(meta['f'])), ('TOP.top.cp_hit', 2, (base / 'tb.sv').resolve()))
                    done = run('+SEED=3')
                    self.assertEqual(done.returncode, 0, done.stderr)
                    self.assertIn('RAN +SEED=3', done.stdout)
                    if covered:
                        check_records()
                    else:
                        self.assertFalse((case / 'coverage.dat').exists())
                    self.assertEqual(run('+FAIL=1').returncode, 1)
                    self.assertFalse((case / 'coverage.dat').exists())
                    # The harness returns 2 without coverage; the --binary main returns 0 and writes it.
                    self.assertEqual(run('+HANG=1').returncode, 2 if harnessed else 0)
                    if covered and not harnessed:
                        check_records()
                    else:
                        self.assertFalse((case / 'coverage.dat').exists())
                    missing = run('+NORESULT=1')
                    self.assertEqual(missing.returncode, 2)
                    self.assertIn('without a result', missing.stderr)
                    self.assertFalse((case / 'coverage.dat').exists())
                    self.assertEqual(run('-x').returncode, 2)
                events = [json.loads(p.read_text()) for p in (base / 'events').glob('*.json')]
                self.assertEqual(K.returncode_counts(events), {'0': 8, '1': 3, '2': 4})
                runs = [e for e in events if e['phase'] == 'run']
                self.assertEqual(Counter(e.get('end_reason') for e in runs),
                                 Counter({'finish': 6, 'quiescent': 3, None: 3}))
                # A run without a result is recorded as abnormal, with kirimasim's own 0 kept.
                self.assertEqual([(e['returncode'], e['kirimasim_returncode']) for e in runs if e['error']],
                                 [(2, 0)] * 3)
                self.assertFalse(K.audit_events(runs)['success'])
                (base / 'tb.sv').write_text('module top; initial $finish; endmodule\n')
                changed = run('+SEED=3')
                self.assertEqual(changed.returncode, 2)
                self.assertIn('source changed', changed.stderr)
            finally:
                os.chdir(previous)


def native(lowering, simulations, abnormal=0):
    return dict(success=not abnormal, lowering=lowering, simulations=simulations, abnormal=abnormal)


def campaign(**changes):
    results = [dict(id='fifo-w0', example='fifo', success=True, native=native(2, 3), message='ok'),
               dict(id='fifo-w1', example='fifo', success=True, native=native(2, 4), message='ok'),
               dict(id='uart', example='uart', success=True, native=native(1, 1), message='ok')]
    return dict(success=True, complete=True, profile='smoke', seed=17, selected_examples=2,
                planned=3, passed=3, source_changes=[], native=native(5, 8),
                simulation_returncodes={'0': 6, '1': 2}, results=results) | changes


class KirimasimResultsTests(unittest.TestCase):
    COMMIT = 'a' * 40

    def test_table_counts_every_example_with_its_configurations(self):
        text = R.render(campaign(), self.COMMIT, 'base/')
        self.assertIn('**3／3 PASS**', text)
        self.assertIn(f'[`aaaaaaaaaaaa`](https://github.com/kurochan001/kirimasim/commit/{self.COMMIT})', text)
        self.assertIn('終了コード0が6回、1が2回', text)
        self.assertIn('| [fifo](base/fifo/README.ja.md) | 2 | PASS | 4 | 7 | 0 |', text)
        self.assertIn('| [uart](base/uart/README.ja.md) | 1 | PASS | 1 | 1 | 0 |', text)
        self.assertIn('| 合計 | 3 | 3／3 | 5 | 8 | 0 |', text)
        self.assertNotIn('不合格の構成', text)

    def test_failed_or_incomplete_campaign_is_never_shown_as_pass(self):
        rows = campaign()['results']
        broken = dict(rows[1], success=False, native=native(2, 4, 1), message='bad | value\nnext <x>')
        text = R.render(campaign(success=False, passed=2, results=[rows[0], broken, rows[2]]), self.COMMIT, 'x')
        self.assertIn('**2／3 FAIL**', text)
        self.assertIn('**FAIL**（1／2）', text)
        self.assertIn('| `fifo-w1` | bad \\| value next &lt;x>（異常終了1回） |', text)
        for label, changes, expected in (
                ('jobs missing', dict(complete=False, success=False, passed=2, results=rows[:2]), '**未完了**（結果は2件）'),
                ('complete flag alone', dict(complete=False), '**未完了**（結果は3件）'),
                ('inputs changed', dict(success=False, source_changes=['tools/x.py']), '| 実行中の入力変更 | tools/x.py |'),
                ('audit failed', dict(success=False), '**3／3 FAIL**')):
            with self.subTest(label):
                text = R.render(campaign(**changes), self.COMMIT, 'x')
                self.assertIn(expected, text)
                self.assertIn(' FAIL**', text)
                self.assertNotIn(' PASS**', text)

    def test_english_summary_records_failed_or_incomplete_runs(self):
        rows = campaign()['results']
        bad = dict(rows[0], success=False, native=native(2, 3, 1), message='crashed')
        text = R.render(campaign(complete=False, success=False, passed=1, results=[bad, rows[1]]), self.COMMIT, 'base', 'en')
        for expected in ('**1/3 FAIL**', '**Incomplete** (2 results)', '### Failed configurations',
                         'crashed (1 abnormal termination)', '[fifo](base/fifo/README.md)', '**FAIL** (1/2)'):
            self.assertIn(expected, text)

    def test_commit_must_be_full_and_bad_input_is_an_error(self):
        for commit in ('b279f56', 'main', self.COMMIT + '; x', ''):
            with self.subTest(commit), self.assertRaises(ValueError):
                R.render(campaign(), commit, 'x')
        with tempfile.TemporaryDirectory() as temp:
            summary = Path(temp) / 'summary.json'
            out = Path(temp) / 'results.md'
            command = [sys.executable, str(RESULTS_PATH), '--summary', str(summary),
                       '--commit', self.COMMIT, '--out', str(out)]
            for label, body in (('missing file', None), ('not JSON', '{'), ('missing key', '{}')):
                with self.subTest(label):
                    if body is not None:
                        summary.write_text(body)
                    done = subprocess.run(command, capture_output=True, text=True)
                    self.assertEqual(done.returncode, 2)
                    self.assertIn('KIRIMASIM_RESULTS_ERROR', done.stderr)
                    self.assertFalse(out.exists())
            summary.write_text(json.dumps(campaign()))
            done = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn('**3／3 PASS**', out.read_text())

    def test_page_shows_the_recorded_run_and_is_reachable_from_the_readme(self):
        root = Path(__file__).resolve().parents[2]
        study = root / 'docs/case-study-kirimasim'
        record = json.loads((study / 'results-20261107.json').read_text())
        commit = record['kirimasim']['source_commit']
        self.assertIn(f'(commit {commit[:12]})', record['kirimasim']['version'])

        rows = record['results']
        self.assertTrue(record['success'] and record['complete'])
        self.assertEqual((len(rows), record['passed']), (record['planned'], record['planned']))
        self.assertEqual(len({row['example'] for row in rows}), record['selected_examples'])
        for key in ('lowering', 'simulations', 'abnormal'):
            self.assertEqual(sum(row['native'][key] for row in rows), record['native'][key])
        codes = record['simulation_returncodes']
        self.assertEqual(sum(codes.values()), record['native']['simulations'])
        # The table of versions states the same values as the record.
        for language, suffix, slash in [('en', '.md', '/'), ('ja', '.ja.md', '／')]:
            with self.subTest(language=language):
                page = (study / ('results' + suffix)).read_text()
                # The handbook retains old incoming links across editions.
                without_anchors = re.sub(r'^<a (?:id|name)="[^"]+"></a>\n(?:\n)?', '', page, flags=re.M)
                self.assertIn(R.render(record, commit, '../../examples', language), without_anchors)
                row = next(line for line in page.splitlines() if line.startswith(f'| 2026-11-07 | [`{commit[:12]}`]'))
                self.assertIn(f"| {record['passed']}{slash}{record['planned']} PASS | {record['native']['lowering']} | "
                              f"{record['native']['simulations']:,} | {codes['0']:,}{slash}{codes['1']:,} | "
                              f"{record['native']['abnormal']} |", row)
                self.assertIn(f'(docs/case-study-kirimasim/results{suffix})', (root / ('README' + suffix)).read_text())


class KirimasimUvmReportTests(unittest.TestCase):
    COMMIT = 'a' * 40
    RECORD = dict(V.KNOWN_FAILURES)  # What the script compares with when it runs on its own.

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        # A record with failures, whatever the real one holds now.
        known = mock.patch.object(V, 'KNOWN_FAILURES', {
            'local-uvm-coordination': (15, 19), 'local-uvm-random': (11, 17), 'local-uvm-reg-sequences': (15, 26)})
        known.start()
        self.addCleanup(known.stop)

    def write(self, out, passed_jobs=('local-uvm',), checks=None, abnormal=0, **changes):
        """Write a suite result; without changes it is the recorded one, cut to local-uvm and the known failures."""
        checks = {**V.KNOWN_FAILURES, **(checks or {})}
        rows = [dict(id=job, example=job, success=job in passed_jobs, message='runner exit 1',
                     native=native(1, 2, abnormal if job == 'local-uvm' else 0))
                for job in ('local-uvm', *V.KNOWN_FAILURES)]
        for job in V.KNOWN_FAILURES:
            if checks[job] is None:
                continue
            passed, planned = checks[job]
            run = out / 'campaign/runs' / job
            run.mkdir(parents=True)
            results = [dict(id=str(n), status='pass' if n < passed else 'fail') for n in range(planned)]
            (run / 'summary.json').write_text(json.dumps(dict(planned=planned, results=results)))
        out.mkdir(exist_ok=True)
        (out / 'summary.json').write_text(json.dumps(campaign(**{**dict(
            suite='uvm', success=len(passed_jobs) == len(rows), planned=len(rows), passed=len(passed_jobs),
            results=rows), **changes})))

    def report(self, name, **options):
        self.write(self.root / name, **options)
        summary, reason = V.load(self.root / name)
        self.assertIsNone(reason)
        better, worse = V.differences(summary, self.root / name)
        return better, worse, V.render(summary, reason, better, worse, self.COMMIT, 'base')

    def test_the_recorded_result_has_no_difference(self):
        better, worse, text = self.report('same')
        self.assertEqual((better, worse), ([], []))
        self.assertIn('と同じです。不合格の3ジョブの理由も、そこにあります', text)
        self.assertIn('このワークフローの合否には影響しません', text)
        self.assertIn('**1／4 FAIL**', text)

    def test_a_record_without_failures_names_a_new_one(self):
        with mock.patch.object(V, 'KNOWN_FAILURES', {}):
            better, worse, text = self.report('clean')
            self.assertEqual((better, worse), ([], []))
            self.assertIn('と同じです。すべてのジョブが合格しています', text)
            self.assertIn('**1／1 PASS**', text)
            better, worse, text = self.report('broken-job', passed_jobs=())
            self.assertEqual((better, len(worse)), ([], 1))
            self.assertIn('`local-uvm`：合格の記録がありましたが、不合格です', text)

    def test_every_difference_from_the_record_is_named(self):
        job = 'local-uvm-random'
        passed, planned = V.KNOWN_FAILURES[job]
        for label, options, side, expected in (
                ('new failure', dict(passed_jobs=()), 'worse', '`local-uvm`：合格の記録がありましたが、不合格です'),
                ('fewer checks', dict(checks={job: (passed - 1, planned)}), 'worse', f'通過した判定が{passed - 1}／{planned}件'),
                ('other plan', dict(checks={job: (passed + 1, planned + 1)}), 'worse', f'通過した判定が{passed + 1}／{planned + 1}件'),
                ('no record', dict(checks={job: None}), 'worse', f'`{job}`：判定の記録がありません'),
                ('abnormal', dict(abnormal=2), 'worse', '`local-uvm`：異常終了が2回'),
                ('incomplete', dict(complete=False), 'worse', '実行が完了していません'),
                ('inputs changed', dict(source_changes=['x']), 'worse', '実行中に入力が変わりました'),
                ('more checks', dict(checks={job: (passed + 1, planned)}), 'better', f'通過した判定が{passed + 1}／{planned}件'),
                ('fixed', dict(passed_jobs=('local-uvm', job)), 'better', f'`{job}`：不合格の記録がありましたが、合格しました')):
            with self.subTest(label):
                better, worse, text = self.report(label.replace(' ', '-'), **options)
                found, other = (worse, better) if side == 'worse' else (better, worse)
                self.assertEqual((len(found), other), (1, []))
                self.assertIn(expected, found[0])
                self.assertIn(expected, text)
                self.assertIn('と違います', text)
                self.assertNotIn('と同じです', text)

    def test_missing_known_jobs_are_reported(self):
        out = self.root / 'short'
        self.write(out, results=[], passed=0)
        better, worse = V.differences(V.load(out)[0], out)
        self.assertEqual(better, [])
        self.assertIn('結果のないジョブ', worse[0])

    def test_a_failed_preflight_is_one_line_with_its_reason(self):
        out = self.root / 'preflight'
        self.write(out, passed_jobs=(), complete=False)
        record = out / 'campaign/preflight.json'
        record.write_text(json.dumps(dict(success=False, errors=['missing executable: z3'])))
        page = self.root / 'preflight.md'
        done = subprocess.run([sys.executable, str(REPORT_PATH), '--run', str(out), '--commit', self.COMMIT,
                               '--out', str(page)], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.count('::warning'), 1)
        for text in (done.stdout, page.read_text()):
            self.assertIn('1つも実行していません（`missing executable: z3`）', text)
        self.assertIn('**0／4 FAIL**', page.read_text())
        self.assertNotIn('例ごとの結果', page.read_text())
        # A passed or unreadable preflight leaves the comparison of the jobs as it is.
        for content in (json.dumps(dict(success=True, errors=[])), '{', '[]'):
            record.write_text(content)
            self.assertIn('`local-uvm`：合格の記録がありましたが、不合格です', V.differences(V.load(out)[0], out)[1][0])

    def test_command_line_reports_every_outcome_with_exit_zero(self):
        V.KNOWN_FAILURES = self.RECORD  # The script runs in a process of its own; the patch is undone as usual.
        self.write(self.root / 'same')
        self.write(self.root / 'worse', passed_jobs=())
        self.write(self.root / 'icarus', suite='icarus')
        (self.root / 'broken').mkdir()
        (self.root / 'broken/summary.json').write_text('{')
        for name, annotation, expected in (
                ('same', None, 'と同じです'), ('worse', '::warning', 'と違います'),
                ('absent', '::warning', '途中で止まりました'), ('broken', '::warning', '読めません'),
                ('icarus', '::warning', 'uvmスイートの結果ではありません')):
            with self.subTest(name):
                page = self.root / f'{name}.md'
                done = subprocess.run([sys.executable, str(REPORT_PATH), '--run', str(self.root / name),
                                       '--commit', self.COMMIT, '--out', str(page)], capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertIn(expected, page.read_text())
                self.assertEqual('::' in done.stdout, annotation is not None)
                if annotation:
                    self.assertIn(annotation, done.stdout)

    def test_known_failures_are_registered_uvm_jobs_and_match_the_results_page(self):
        examples = {row['id'] for row in json.loads((PATH.parent / 'regressions.json').read_text())['examples']}
        pages = []
        for name in ('results.md', 'results.ja.md'):
            text = (PATH.parents[1] / 'docs/case-study-kirimasim' / name).read_text()
            pages.append([(m[1], m[2], int(m[3]), int(m[4])) for m in re.finditer(
                r'^\| \[(local-[^]]+)\]\([^)]*\)[^|]*\| (PASS|FAIL)[^|]*\| (\d+)/(\d+) \|', text, re.M)])
            self.assertEqual({job: (passed, planned) for job, result, passed, planned in pages[-1] if result == 'FAIL'},
                             self.RECORD)
            for job, result, passed, planned in pages[-1]:
                self.assertEqual(result == 'PASS', passed == planned, job)
        self.assertEqual(pages[0], pages[1])
        # Without a failure in the record, only the number of rows shows that the pages were read.
        self.assertEqual((len(pages[0]), len({row[0] for row in pages[0]})), (13, 12))
        self.assertLessEqual({row[0] for row in pages[0]}, examples)


class KirimasimUvmCheckTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.uvm = self.root / 'uvm/1800.2-2020.3.2'
        (self.uvm / 'src').mkdir(parents=True)
        (self.uvm / 'src/uvm_pkg.sv').write_text('package uvm_pkg; endpackage\n')
        self.calls = self.root / 'calls'
        self.count = 0

    def check(self, body, timeout=30, uvm_home=None):
        self.count += 1
        binary = self.root / f'kirimasim{self.count}'
        binary.write_text('#!/bin/sh\nif [ "$1" = --version ]; then echo "kirimasim 0.0.0 (commit abc)"; exit 0; fi\n'
                          f'echo "$@" >> "{self.calls}"\n{body}\n')
        binary.chmod(0o755)
        return U.check(binary, uvm_home or self.uvm, self.root / f'out{self.count}', timeout)

    def statuses(self, report):
        return {row['id']: row['status'] for row in report['checks']}

    def test_both_checks_use_the_documented_commands(self):
        self.check('exit 0')
        parse, lower = self.calls.read_text().splitlines()
        src = self.uvm / 'src'
        for line in (parse, lower):
            for part in (f'-I{src}', '+define+UVM_NO_DPI', '--timescale=1ns/1ps', str(src / 'uvm_pkg.sv')):
                self.assertIn(part, line)
        self.assertTrue(parse.startswith('parse --top=uvm_parse_probe'))
        self.assertTrue(lower.startswith('--dump-sir --top=top'))
        self.assertIn('examples/local-uvm/tb/top.sv', lower)

    def test_pass_requires_exit_zero_without_any_error(self):
        report = self.check('exit 0')
        self.assertEqual(self.statuses(report), dict(parse='pass', lower='pass'))
        text = U.render(report)
        self.assertIn('**通過**', text)
        self.assertIn('UVM例の実行の進め方', text)
        self.assertIn('UVMのテストを実行したことを意味しません', text)
        report = self.check('echo "a.sv:1:2: error: late" >&2; exit 0')
        self.assertEqual(self.statuses(report), dict(parse='unsupported', lower='unsupported'))
        self.assertNotIn('**通過**', U.render(report))

    def test_only_the_lowering_passing_asks_for_attention(self):
        script = 'case " $* " in *" parse "*) exit 0;; *) echo "a.sv:1:2: error: not yet" >&2; exit 2;; esac'
        report = self.check(script)
        self.assertEqual(self.statuses(report), dict(parse='pass', lower='unsupported'))
        text = U.render(report)
        self.assertIn('**通過**', text)
        self.assertNotIn('loweringが通りました', text)
        self.assertNotIn('UVM例の実行の進め方', text)

    def test_unsupported_groups_errors_without_leaking_paths(self):
        report = self.check(f'for n in 1 2 3; do echo "{self.uvm}/src/base/g.svh:13$n:19: error: expected port | x" >&2; done\n'
                            'echo "fatal error: too many errors emitted" >&2\nexit 2')
        row = report['checks'][0]
        self.assertEqual((row['status'], row['returncode']), ('unsupported', 2))
        self.assertEqual(row['messages'], {'expected port | x': 3})
        self.assertEqual(row['first_error'], 'src/base/g.svh:131')
        text = U.render(report)
        self.assertIn('`expected port \\| x`が3件。最初は`src/base/g.svh:131`', text)
        self.assertNotIn(str(self.root), text)
        self.assertNotIn('loweringが通りました', text)
        # kirimasim really prints paths relative to its working directory.
        relative = '../uvm/1800.2-2020.3.2/src/base/g.svh'
        report = self.check(f'echo "{relative}:139:19: error: expected port" >&2\nexit 2')
        self.assertEqual(report['checks'][0]['first_error'], 'src/base/g.svh:139')
        report = self.check('echo "../outside/x.sv:7:1: error: expected port" >&2\nexit 2')
        self.assertEqual(report['checks'][0]['first_error'], 'x.sv:7')

    def test_crash_and_timeout_are_not_reported_as_unsupported(self):
        report = self.check('kill -SEGV $$')
        self.assertEqual(self.statuses(report), dict(parse='crash', lower='crash'))
        self.assertIn('kirimasimのバグかどうか', U.render(report))
        report = self.check('exit 139')
        self.assertEqual(self.statuses(report), dict(parse='crash', lower='crash'))
        report = self.check('exec sleep 30', timeout=0.2)
        self.assertEqual(self.statuses(report), dict(parse='timeout', lower='timeout'))
        self.assertIn('**時間切れ**', U.render(report))

    def test_missing_inputs_are_reported_and_nothing_runs(self):
        report = self.check('exit 0', uvm_home=self.root / 'missing/1800.2-2020.3.2')
        self.assertEqual(report['checks'], [])
        self.assertIn('固定版のUVMを用意できませんでした', U.render(report))
        self.assertFalse(self.calls.exists())
        out = self.root / 'no-binary'
        report = U.check(self.root / 'absent', self.uvm, out, 30)
        self.assertEqual(report['checks'], [])
        self.assertIn('kirimasimを実行できませんでした', (out / 'uvm-check.md').read_text())
        self.assertEqual(json.loads((out / 'uvm-check.json').read_text())['checks'], [])

    def test_command_line_exits_zero_whatever_the_outcome(self):
        binary = self.root / 'kirimasim'
        binary.write_text('#!/bin/sh\nif [ "$1" = --version ]; then echo v; exit 0; fi\nexit 2\n')
        binary.chmod(0o755)
        for name, uvm in (('unsupported', self.uvm), ('no-uvm', self.root / 'missing')):
            with self.subTest(name):
                done = subprocess.run([sys.executable, str(UVM_PATH), '--kirimasim', str(binary),
                                       '--uvm-home', str(uvm), '--out', str(self.root / name)],
                                      capture_output=True, text=True, cwd=self.root)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertTrue((self.root / name / 'uvm-check.md').is_file())


if __name__ == '__main__':
    unittest.main()
