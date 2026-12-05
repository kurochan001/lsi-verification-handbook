"""Self-tests of the kirimasim-ams SAR ADC example: the expectations, the checks and real runs."""
import importlib.util
import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


M = load('ams_sar_model_under_test', HERE / 'model.py')
R = load('ams_sar_runner_under_test', HERE / 'run.py')
LSB = M.LSB_V


def conversion(plan, index):
    """The rows of one conversion found by its sample cycle: the sample edge, the edge that
    starts the first trial, and one edge per bit, the last of which gives done."""
    starts = [i for i, row in enumerate(plan.rows) if row['sample']]
    return plan.rows[starts[index]:starts[index] + 2 + M.BITS]


class Circuit(unittest.TestCase):
    def test_netlist_has_binary_weights_and_the_planned_bridges(self):
        text = M.netlist(100000)
        for bit, ohms in ((5, '2000'), (4, '4000'), (0, '64000')):
            self.assertIn(f'R{bit} n{bit} dac {ohms}\n', text)
        self.assertIn('Rterm dac 0 64000\n', text)
        # Six branches and the termination in parallel: 1 kOhm, with 2 pF a 2 ns time constant.
        parallel = 1 / (sum(1 / M.resistor(b) for b in range(M.BITS)) + 1 / M.resistor(0))
        self.assertAlmostEqual(parallel, M.R_TH_OHM)
        self.assertAlmostEqual(M.TAU_DAC_S, 2e-9)
        self.assertAlmostEqual(M.TAU_HOLD_S, 2e-9)
        self.assertIn('Ediff err 0 hold dac 1\n', text)
        self.assertIn('.tran 1e-10 1e-07\n', text)
        self.assertIn(f'.options itl5={10 * 1000 + 1000}\n', text)
        self.assertIn('rise_delay=5e-10 fall_delay=5e-10', text)
        broken = M.netlist(100000, broken=True)
        self.assertNotIn('Ediff err 0 hold dac 1', broken)
        self.assertEqual(len(broken.splitlines()), len(text.splitlines()))

    def test_ideal_code_and_dac_levels(self):
        self.assertEqual(M.ideal_code(-0.05), 0)
        self.assertEqual(M.ideal_code(LSB - 1e-6), 0)
        self.assertEqual(M.ideal_code(LSB + 1e-6), 1)
        self.assertEqual(M.ideal_code(2.0), M.CODES - 1)
        self.assertAlmostEqual(M.dac_target(32), 0.512)
        # Unknown pins drive the midpoint of each bridge's levels: half of every bit's weight.
        self.assertAlmostEqual(M.UNKNOWN_DAC_V, sum(M.dac_target(1 << b) for b in range(6)) / 2)

    def test_tolerances_follow_from_the_step_and_the_time_constants(self):
        self.assertAlmostEqual(M.STARTUP, 0.00125)
        self.assertAlmostEqual(M.WAVE_TOLERANCE_V, 1.5 * 0.00125 * 1.124 + 20e-6)
        self.assertLess(M.decision_tolerance(M.SLOW_PS), 40e-6)
        self.assertGreater(M.decision_tolerance(M.FAST_PS), 1e-3)
        self.assertLess(M.decision_tolerance(M.FAST_PS), M.MARGIN_V)


class Plans(unittest.TestCase):
    def test_two_conversions_written_out_by_hand(self):
        plan = M.begin(M.SLOW_PS)
        self.assertEqual(plan.convert(0.5 * LSB), 0)
        self.assertEqual(plan.convert(63.5 * LSB), 63)
        low, high = conversion(plan, 0), conversion(plan, 1)
        self.assertEqual([r['dac'] for r in low], [0, 32, 16, 8, 4, 2, 1, 0])
        self.assertEqual([r['dac'] for r in high], [0, 32, 48, 56, 60, 62, 63, 0])
        # The answer to each trial arrives at the edge after its code is driven.
        self.assertEqual([r['cmp'] for r in low if r['compared']], [0] * M.BITS)
        self.assertEqual([r['cmp'] for r in high if r['compared']], [1] * M.BITS)
        self.assertEqual([r['compared'] for r in high], [0, 0] + [1] * M.BITS)
        self.assertEqual((low[0]['sample'], low[0]['busy'], low[0]['ready']), (1, 1, 0))
        self.assertEqual((low[1]['sample'], low[1]['busy']), (0, 1))
        for rows, code in ((low, 0), (high, 63)):
            self.assertEqual((rows[-1]['done'], rows[-1]['result'], rows[-1]['ready'],
                              rows[-1]['busy']), (1, code, 1, 0))
        self.assertEqual(sum(r['compared'] for r in plan.rows), 2 * M.BITS)

    def test_fixed_plan_reaches_every_code_on_both_sides_of_every_threshold(self):
        plan = M.fixed_plan()
        self.assertEqual(len(plan.conversions), 64 + 2 * 63 + 2)
        self.assertEqual({c['code'] for c in plan.conversions}, set(range(M.CODES)))
        self.assertTrue(all(c['code'] == M.ideal_code(c['vin']) for c in plan.conversions))
        self.assertGreaterEqual(plan.least_margin, M.MARGIN_V)
        self.assertEqual(plan.goals, {'sar/keep', 'sar/drop', 'sar/all-zeros', 'sar/all-ones'})

    def test_random_plan_is_reproducible_reaches_the_handshake_goals_and_keeps_the_margin(self):
        first, again, other = M.random_plan(5, 60), M.random_plan(5, 60), M.random_plan(6, 60)
        self.assertEqual(first.text(), again.text())
        self.assertNotEqual(first.text(), other.text())
        self.assertGreaterEqual(first.least_margin, M.MARGIN_V)
        self.assertLessEqual({'start/idle-gap', 'start/back-to-back', 'start/held-while-busy',
                              'reset/mid-conversion', 'input/change-after-sample',
                              'input/track-until-sample-end'}, M.random_plan(17, 60).goals)

    def test_fast_clock_codes_differ_from_ideal_and_from_the_settled_expectation(self):
        plan, kept = M.settling_plan()
        self.assertGreater(len(kept), M.CODES // 2)
        self.assertTrue(any(k['code'] != k['ideal'] for k in kept))
        self.assertGreaterEqual(plan.least_margin, M.MARGIN_V)
        ideal, same = M.settling_plan(settled=True)
        self.assertEqual(same, kept)                # the same inputs, chosen by the settling model
        self.assertNotEqual([r['cmp'] for r in ideal.rows], [r['cmp'] for r in plan.rows])
        slow, _ = M.settling_plan(M.SLOW_PS)
        self.assertEqual(len(_), M.CODES)             # at the settled clock every input is kept
        self.assertTrue(all(k['code'] == k['ideal'] for k in _))
        self.assertGreater(len(slow.rows), len(plan.rows))

    def test_vector_rows_carry_eleven_fields_and_negative_inputs(self):
        plan = M.begin(M.SLOW_PS)
        plan.convert(-0.05)
        rows = plan.text().splitlines()
        self.assertEqual(len(rows), len(plan.rows))
        self.assertTrue(all(len(row.split()) == 11 for row in rows))
        vin = [int(row.split()[2], 16) for row in rows]
        self.assertIn((-50000) & 0xffffffff, vin)
        self.assertEqual(plan.stop_ps(), (len(plan.rows) + 4) * M.SLOW_PS)

    def test_voltages_follow_the_segments_and_relax_to_their_targets(self):
        plan = M.begin(M.SLOW_PS)
        plan.convert(32.5 * LSB)
        ends = [s[1] for s in plan.segments]
        starts = [s[0] for s in plan.segments[1:]]
        self.assertEqual(ends[:-1], starts)
        self.assertEqual(M.voltages(plan, 0.0), (0.0, M.UNKNOWN_DAC_V))
        for begin_s, end_s, *_ in plan.segments[1:]:
            middle = (begin_s + end_s) / 2
            before, after = M.voltages(plan, middle - 1e-15), M.voltages(plan, middle + 1e-15)
            self.assertAlmostEqual(before[1], after[1], places=6)
        hold, dac = M.voltages(plan, plan.time_s)
        # The switch is closed for one cycle, ten time constants, and the input does not move.
        self.assertAlmostEqual(hold, M.relax(0.0, 32.5 * LSB, plan.period_s, M.TAU_HOLD_S),
                               places=12)
        # Codes 32, 48, 40, 36, 34, 33: the last trial drove 33 for a whole cycle after 34.
        self.assertAlmostEqual(dac, M.relax(M.dac_target(34), M.dac_target(33), plan.period_s,
                                            M.TAU_DAC_S), places=9)
        self.assertAlmostEqual(dac, M.dac_target(33), delta=LSB * math.exp(-9))
        times = M.decision_times(plan)
        self.assertEqual(len(times), M.BITS)
        self.assertAlmostEqual(times[0] % plan.period_s, plan.period_s / 2 - M.DELAY_S)


class Checks(unittest.TestCase):
    def probes(self, plan, offset_v=0.0, step_ps=100):
        records = []
        for time_ps in range(0, round(plan.time_s * 1e12), step_ps):
            hold, dac = M.voltages(plan, time_ps * 1e-12)
            records += [('dac', time_ps, dac + offset_v), ('hold', time_ps, hold)]
        return records

    def test_waveform_errors_are_zero_for_the_closed_form_and_see_an_offset(self):
        plan = M.begin(M.SLOW_PS)
        plan.convert(20.5 * LSB)
        exact = R.waveform_errors(plan, self.probes(plan))
        self.assertEqual((exact['dac_v'], exact['hold_v'], exact['decision_v']), (0.0, 0.0, 0.0))
        self.assertEqual(exact['instants'], M.BITS)
        shifted = R.waveform_errors(plan, self.probes(plan, offset_v=1e-3))
        self.assertAlmostEqual(shifted['dac_v'], 1e-3)
        self.assertAlmostEqual(shifted['decision_v'], 1e-3)
        with self.assertRaisesRegex(ValueError, 'no record near'):
            R.waveform_errors(plan, self.probes(plan, step_ps=20000))

    def test_probe_file_and_statistics_are_read_strictly(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'probes.txt'
            bits = struct.pack('>d', 0.25).hex()
            path.write_text(f'dac 100 {bits}\nhold 200 {bits}\n')
            self.assertEqual(R.read_probes(path), [('dac', 100, 0.25), ('hold', 200, 0.25)])
            path.write_text('dac 100\n')
            with self.assertRaises(ValueError):
                R.read_probes(path)
        line = 'ams_stats syncs=10 retakes=2 late=0 op=1 callback_us=3.0\n'
        self.assertEqual(R.stats(line), dict(syncs=10, retakes=2, late=0, op=1))
        for bad in ('', line + line):
            with self.assertRaises(ValueError):
                R.stats(bad)

    def test_plan_has_the_documented_number_of_checks(self):
        smoke, seeds = R.plan_ids('smoke', 17)
        nightly, more = R.plan_ids('nightly', 17)
        self.assertEqual((len(smoke), len(nightly)), (24, 26))
        self.assertEqual((seeds, more), ([17], [17, 18, 19]))
        self.assertEqual(len(set(nightly)), len(nightly))

    def test_both_hosts_run_the_thresholds_where_most_bits_change(self):
        plan = R.codes_plan()
        codes = [c['code'] for c in plan.conversions]
        self.assertEqual(codes, [0, 0, 0, 1, 15, 16, 31, 32, 42, 47, 48, 62, 63, 63, 63])
        self.assertGreaterEqual(plan.least_margin, M.MARGIN_V)
        self.assertLess(len(plan.rows), 130)

    def test_requirements_name_every_goal_the_runner_can_reach(self):
        _, goals = R.E.C.catalog(HERE / 'requirements.json')
        self.assertEqual(len(goals), 26)
        reached = M.random_plan(17, 60).goals | M.fixed_plan().goals
        self.assertLessEqual(reached, goals)


class RealTools(unittest.TestCase):
    """These need Icarus Verilog and the pinned kirimasim-ams installation; they fail without
    them."""

    def test_smoke_passes_and_a_missing_installation_fails(self):
        self.assertIsNotNone(shutil.which('lsi-kirimasim-ams-config'),
                             'run tools/setup_kirimasim_ams.py and add install/bin to PATH')
        self.assertIsNotNone(shutil.which('iverilog'), 'Icarus Verilog is required')
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'out'
            run = subprocess.run([sys.executable, str(HERE / 'run.py'), '--out', str(out)],
                                 capture_output=True, text=True, timeout=900)
            self.assertEqual(run.returncode, 0, run.stdout[-3000:] + run.stderr[-2000:])
            summary = json.loads((out / 'summary.json').read_text())
            self.assertTrue(summary['success'] and summary['complete'])
            self.assertEqual(summary['planned'], 24)
            detail = {r['id']: r['detail'] for r in summary['results']}
            self.assertEqual(detail['coverage']['missing'], [])
            for clock in ('slow', 'fast'):
                self.assertEqual(detail[f'{clock}/hosts-agree']['differences'], [])
                self.assertLess(detail[f'{clock}/waveforms']['decision_v'],
                                M.decision_tolerance(M.SLOW_PS if clock == 'slow' else M.FAST_PS))
            for host in R.HOSTS:
                errors = detail[f'detect-netlist-error-{host}']['bridge_errors']
                self.assertTrue(errors and errors[0].startswith('kirimasim-ams: error'))
            self.assertTrue(math.isfinite(detail['slow/waveforms']['dac_v']))
            self.assertEqual((out / 'junit.xml').read_text().count('<testcase'), 24)
            again = subprocess.run([sys.executable, str(HERE / 'run.py'), '--out', str(out)],
                                   capture_output=True, text=True, timeout=60)
            self.assertNotEqual(again.returncode, 0)            # an existing output is refused
            broken = subprocess.run([sys.executable, str(HERE / 'run.py'),
                                     '--kirimasim-ams-config', 'no-such-config',
                                     '--out', str(Path(tmp) / 'none')],
                                    capture_output=True, text=True, timeout=120)
            self.assertEqual(broken.returncode, 1)
            self.assertIn('RUNNER_ERROR', broken.stderr)


if __name__ == '__main__':
    unittest.main()
