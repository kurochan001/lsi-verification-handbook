from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'local-common'))
from local_test_support import load_example, simulate_vectors
from system_test_support import SystemContract

P = load_example('local-lin')
TB = Path(__file__).resolve().parents[1] / 'tb/lin_tb.sv'


class LinTests(SystemContract, unittest.TestCase):
    EXAMPLE = 'local-lin'
    GOALS = 19

    def test_testbench_goal_names_follow_the_tag_bits(self):
        names = re.findall(r'"([a-z0-9]+/[a-z0-9-]+)"', TB.read_text())
        self.assertEqual(names, P.GOALS)

    def test_protected_identifiers_match_published_values(self):
        # Master request and slave response frames, and the first identifiers.
        known = {0x00: 0x80, 0x01: 0xC1, 0x02: 0x42, 0x03: 0x03, 0x3C: 0x3C, 0x3D: 0x7D}
        for identifier, value in known.items():
            self.assertEqual(P.protected(identifier), value, hex(identifier))

    def test_checksum_adds_the_carry_back_and_inverts(self):
        # Worked example with two carries: 4A+55=9F, +93=133->33, +E5=118->19, ~19=E6.
        self.assertEqual(P.summed([0x4A, 0x55, 0x93, 0xE5]), (0xE6, True))
        self.assertEqual(P.summed([0x01, 0x02])[0], 0xFC)
        enhanced, _ = P.summed([0x01, 0x02], P.protected(0x10))
        self.assertNotEqual(enhanced, 0xFC)

    def test_eleven_dominant_bits_are_a_break_and_ten_are_not(self):
        p = P.Plan()
        p.reset()
        p.configure(0x12, [1], 0x23, 1)
        p.send([0] * 10 + [1])
        p.byte(0x55)
        self.assertEqual(p.byte(P.protected(0x23))[-1][3], 0)
        p.idle()
        self.assertEqual(p.header(0x23, brk=11)[3], 1)
        p.response([0x42])
        result = simulate_vectors(P, p.rows, {'OS': 8})
        self.assertEqual(result.returncode, 0, result.stdout)
        result = simulate_vectors(P, p.rows, {'OS': 8},
                                  {'lin_responder.sv': [('BRK = 11 * OS', 'BRK = 10 * OS')]})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('CHECK_FAIL LIN_HDR', result.stdout)

    def test_missing_response_space_shifts_every_published_bit(self):
        p = P.Plan()
        p.reset()
        p.configure(0x12, [0x0f, 0xf0], 0x23, 1)
        p.header(0x12)
        p.listen(p.publish_bits())
        self.assertEqual(p.rows[-1][8], 1)
        result = simulate_vectors(P, p.rows, {'OS': 16},
                                  {'lin_responder.sv': [('space_pending <= 1; in_space <= 1;',
                                                         'space_pending <= 0; in_space <= 0;')]})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('CHECK_FAIL LIN_TX', result.stdout)

    def test_bit_error_releases_the_bus_at_once(self):
        p = P.Plan()
        p.reset()
        p.configure(0x12, [0xff, 0xff], 0x23, 1)
        p.header(0x12)
        rows = p.listen(p.publish_bits(), force=3)
        self.assertEqual(rows[3][5], P.BIT_ERR)
        self.assertTrue(all(row[2] == 1 for row in rows[3:]))
        result = simulate_vectors(P, p.rows, {'OS': 8})
        self.assertEqual(result.returncode, 0, result.stdout)


if __name__ == '__main__':
    unittest.main()
