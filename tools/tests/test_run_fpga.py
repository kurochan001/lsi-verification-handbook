"""Test the FPGA gate decisions without substituting for EDA execution."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_fpga as F


class FPGAReportTests(unittest.TestCase):
    def test_positive_and_negative_simulation(self):
        ok = dict(error=None, returncode=0)
        mismatch = dict(error=None, returncode=1)
        fatal = 'FATAL: board_tb.sv:23: FPGA_LED expected=10 actual=01\n'
        self.assertTrue(F.verdict(ok, 'PASS FPGA_BOARD expected_pass=1\n', 1))
        self.assertTrue(F.verdict(ok, 'PASS FPGA_BOARD expected_pass=0\n', 0))
        self.assertTrue(F.verdict(mismatch, fatal, 1, True))
        for status, log in [(ok, fatal), (mismatch, 'FPGA_TIMEOUT'),
                            (mismatch, 'FPGA_LED expected=10 actual=11'),
                            (dict(error='command timeout', returncode=1), fatal),
                            (dict(error=None, returncode=-11), fatal),
                            (mismatch, fatal + 'PASS FPGA_BOARD expected_pass=1\n')]:
            self.assertFalse(F.verdict(status, log, 1, True))
        for log in ('', 'PASS FPGA_BOARD expected_pass=0',
                    'PASS FPGA_BOARD expected_pass=1\nPASS FPGA_BOARD expected_pass=1',
                    'PASS FPGA_BOARD expected_pass=1\nFPGA_TIMEOUT'):
            self.assertFalse(F.verdict(ok, log, 1))

    def test_timing_requires_real_clock_constraint_and_utilization(self):
        valid = dict(fmax={'CLK$glb': dict(achieved=35.0, constraint=12.0)},
                     utilization={'ICESTORM_LC': dict(used=51, available=5280)})
        self.assertTrue(F.implementation_ok(valid))
        for bad in (None, {}, dict(fmax={}, utilization=valid['utilization']),
                    dict(fmax=valid['fmax'], utilization={}),
                    dict(fmax={'other': dict(achieved=35, constraint=12)}, utilization=valid['utilization'])):
            self.assertFalse(F.implementation_ok(bad))
        for field, value in [('achieved', 11.9), ('achieved', float('nan')),
                             ('constraint', 1), ('constraint', 0), ('constraint', True)]:
            bad = copy.deepcopy(valid)
            bad['fmax']['CLK$glb'][field] = value
            self.assertFalse(F.implementation_ok(bad))
        for used in (0, -1, 5281, float('inf'), True):
            bad = copy.deepcopy(valid)
            bad['utilization']['ICESTORM_LC']['used'] = used
            self.assertFalse(F.implementation_ok(bad))

    def test_constraint_is_compared_at_the_picosecond_that_the_tool_keeps(self):
        # The constraint that nextpnr reported in CI: 12 MHz rounded to 83333 ps.
        reported = dict(fmax={'CLK$SB_IO_IN_$glb_clk': dict(achieved=64.80461883544922, constraint=12.00004768371582)},
                        utilization={'ICESTORM_LC': dict(used=51, available=5280)})
        self.assertTrue(F.implementation_ok(reported))
        for constraint in (12.0, 12.00004768371582, 1e6 / 83334):
            self.assertTrue(F.constraint_matches(constraint), constraint)
        # A period two picoseconds or more away is another constraint, not rounding.
        for constraint in (1e6 / 83331, 1e6 / 83336, 12.1, 11.9, 24.0, 0, -12.0, float('nan'), True):
            self.assertFalse(F.constraint_matches(constraint), constraint)

    def test_plan_has_both_variants_and_two_seeds_without_hardware(self):
        checks = F.plan()
        self.assertEqual(len(checks), 26)
        self.assertEqual(len(checks), len(set(checks)))
        for mutation in (0, 7):
            for seed in (1, 17):
                self.assertIn(f'mutation-{mutation}/seed-{seed}/bitstream', checks)
        for stage in ('rtl', 'mapped'):
            self.assertIn(f'mutation-7/{stage}-negative-test', checks)
            self.assertNotIn(f'mutation-0/{stage}-negative-test', checks)
        self.assertNotIn('program', checks)


if __name__ == '__main__':
    unittest.main()
