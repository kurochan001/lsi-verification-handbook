from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'local-common'))
from local_test_support import load_example, simulate_vectors
from system_test_support import SystemContract

P = load_example('local-clint')
TB = Path(__file__).resolve().parents[1] / 'tb/clint_tb.sv'


class ClintTests(SystemContract, unittest.TestCase):
    EXAMPLE = 'local-clint'
    GOALS = 19

    def test_testbench_goal_names_follow_the_tag_bits(self):
        names = re.findall(r'"([a-z]+/[a-z-]+)"', TB.read_text())
        self.assertEqual(names, P.GOALS)

    def test_naive_update_raises_a_spurious_interrupt_and_the_safe_one_does_not(self):
        for parameters in P.CONFIGS.values():
            p = P.Plan(parameters['HARTS'])
            p.step(rst_n=0)
            p.set_time(0x1_8000_0000)
            p.set_compare_safe(0, 0x1_9000_0000)
            start = len(p.rows)
            p.set_compare_naive(0, 0x2_0000_0000)
            self.assertEqual([row[10] & 1 for row in p.rows[start:]], [0, 1, 1, 0])
            p.set_compare_safe(0, 0x1_9000_0000)
            start = len(p.rows)
            p.set_compare_safe(0, 0x2_0000_0000)
            self.assertTrue(all(row[10] & 1 == 0 for row in p.rows[start:]))
            result = simulate_vectors(P, p.rows, parameters)
            self.assertEqual(result.returncode, 0, result.stdout)

    def test_retry_returns_a_value_that_existed(self):
        p = P.Plan(1)
        p.step(rst_n=0)
        p.set_time(0xFFFF_FFFF)
        start = len(p.rows)
        value = p.read_time_retry()
        # The carry between the low read and the second high read forces one retry.
        self.assertEqual(len(p.rows) - start, 12)
        self.assertIn(value, {row[9] for row in p.rows[start:]})
        self.assertEqual(value, 0x1_0000_0000)
        result = simulate_vectors(P, p.rows, {'HARTS': 1})
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_write_of_one_half_suppresses_the_same_cycle_tick(self):
        p = P.Plan(1)
        p.step(rst_n=0)
        p.set_time(0xFFFF_FFFF)
        p.write(P.MTIME + 4, 5, tick=1)
        self.assertEqual(p.mtime, 0x5_FFFF_FFFF)
        result = simulate_vectors(P, p.rows, {'HARTS': 1})
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_missing_unsigned_compare_is_caught_after_reset(self):
        rows = P.vectors(17, 0, P.CONFIGS['h1'], boundary=True)
        result = simulate_vectors(P, rows, P.CONFIGS['h1'],
                                  {'clint.sv': [('else mtip[h] = mtime >= mtimecmp[h];',
                                                 'else mtip[h] = $signed(mtime) >= $signed(mtimecmp[h]);')]})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('CHECK_FAIL CLINT_IRQ', result.stdout)


if __name__ == '__main__':
    unittest.main()
