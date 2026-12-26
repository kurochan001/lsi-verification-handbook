from pathlib import Path
import random
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'local-common'))
from local_test_support import load_example, simulate_vectors
from system_test_support import SystemContract

P = load_example('local-dram-burst')
ACT, READ, WRITE, PRE, PREA, REF, MRS, ZQCAL = range(1, 9)
NEVER = -10**6


def commands(output):
    """The commands of a run with TRACE=1 as (clock, command, bank with the group in bit 0, address)."""
    return [tuple(map(int, m)) for m in re.findall(r'^TRACE (\d+) (\d+) (\d+) (\d+)$', output, re.M)]


def distances(trace, p):
    """The smallest distance seen for each limit: a second reading of the rules, apart from the testbench's."""
    least, act, col, wrote, pre, opened, acts = {}, {}, {}, {}, {}, {}, []
    refresh = NEVER
    data = p['CWL'] + 4

    def seen(name, now, since):
        if since > NEVER: least[name] = min(least.get(name, 10**6), now - since)

    def newest(table, group): return max([t for b, t in table.items() if b % 2 == group], default=NEVER)

    for now, cmd, bank, _ in trace:
        group = bank % 2
        if cmd in (MRS, ZQCAL): continue
        seen('TRFC', now, refresh)
        if cmd == ACT:
            seen('TRP', now, pre.get(bank, NEVER))
            seen('TRRD_L', now, newest(act, group)); seen('TRRD_S', now, newest(act, 1 - group))
            if len(acts) >= 4: seen('TFAW', now, acts[-4])
            acts.append(now); act[bank] = now; opened[bank] = {'read': NEVER, 'write': NEVER}
        elif cmd in (READ, WRITE):
            seen('TRCD', now, act[bank])
            seen('TCCD_L', now, max(newest(col, group), newest(wrote, group)))
            seen('TCCD_S', now, max(newest(col, 1 - group), newest(wrote, 1 - group)))
            if cmd == READ:
                for name, g in (('TWTR_L', group), ('TWTR_S', 1 - group)):
                    if newest(wrote, g) > NEVER: seen(name, now, newest(wrote, g) + data)
                col[bank] = opened[bank]['read'] = now
            else:
                last = max(col.values(), default=NEVER)
                if last > NEVER: seen('TURN', now + p['CWL'], last + p['CL'] + 4)
                wrote[bank] = opened[bank]['write'] = now
        elif cmd in (PRE, PREA):
            for b in ([bank] if cmd == PRE else list(opened)):
                seen('TRAS', now, act[b]); seen('TRTP', now, opened[b]['read'])
                if opened[b]['write'] > NEVER: seen('TWR', now, opened[b]['write'] + data)
                pre[b] = now; del opened[b]
        elif cmd == REF:
            assert not opened
            refresh = now
    return least


class DramBurstTests(SystemContract, unittest.TestCase):
    EXAMPLE = 'local-dram-burst'
    GOALS = 37

    def test_masks_keep_the_old_bytes(self):
        plan = P.Plan()
        plan.write(5, 0x44332211)
        plan.write(5, 0xddccbbaa, mask=0b0110)
        plan.read(5)
        self.assertEqual(plan.rows[-1][-1], 0xdd3322aa)
        plan.write(5, 0, mask=0b1111)
        plan.read(5)
        self.assertEqual(plan.rows[-1][-1], 0xdd3322aa)

    def test_a_limit_missed_by_one_clock_is_reported_by_its_name(self):
        """The controller gets one value that is a clock too small. The testbench keeps the right one."""
        labels = dict(TRCD='LIMIT_RCD', TRP='LIMIT_RP', TRAS='LIMIT_RAS', TWR='LIMIT_WR', TRTP='LIMIT_RTP', TRRD_S='LIMIT_RRD',
                      TRRD_L='LIMIT_RRD', TFAW='LIMIT_FAW', TCCD_S='LIMIT_CCD', TCCD_L='LIMIT_CCD', TWTR_S='LIMIT_WTR',
                      TWTR_L='LIMIT_WTR', TURN='LIMIT_RTW', TRFC='LIMIT_RFC', TPWR='DRAM_INIT', TXPR='DRAM_INIT',
                      TMRD='DRAM_INIT', TMOD='DRAM_INIT', TZQ='DRAM_INIT')
        parameters = P.CONFIGS['fast']
        rows = P.vectors(17, 0, parameters).rows
        for name, label in labels.items():
            with self.subTest(limit=name):
                result = simulate_vectors(P, rows, dict(parameters, **{'D_' + name: parameters[name] - 1}))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(re.findall(r'^CHECK_FAIL (\w+)$', result.stdout, re.M), [label])

    def test_a_second_checker_finds_every_limit_kept_and_reached(self):
        for configuration, parameters in P.CONFIGS.items():
            with self.subTest(configuration=configuration):
                rows = P.vectors(17, 0, parameters).rows
                result = simulate_vectors(P, rows, dict(parameters, TRACE=1))
                self.assertEqual(result.returncode, 0, result.stdout[-400:])
                trace, whole = commands(result.stdout), {}
                starts = [i for i, c in enumerate(trace) if c[1:3] == (MRS, 4)] + [len(trace)]
                for first, last in zip(starts, starts[1:]):       # a new book after each reset
                    self.assertEqual([c[1:] for c in trace[first:first + 3]],
                                     [(MRS, 4, parameters['CWL']), (MRS, 0, parameters['CL']), (ZQCAL, 0, 0)])
                    for name, value in distances(trace[first:last], parameters).items():
                        whole[name] = min(whole.get(name, value), value)
                kept = {k: v for k, v in parameters.items() if k not in ('TREFI', 'TPWR', 'TXPR', 'TMRD', 'TMOD', 'TZQ', 'CL', 'CWL')}
                self.assertEqual(whole, kept)

    def test_a_wrong_map_is_invisible_in_the_data(self):
        """Writes and reads use the same wrong map. Only the comparison of the place shows it."""
        parameters = P.CONFIGS['fast']
        rows = P.vectors(17, 0, parameters).rows
        swap = {'dram_burst_controller.sv': [('MUTATION == 8 ?', "1'b1 ?")]}
        blind = simulate_vectors(P, rows, dict(parameters, CHECK_PLACE=0), swap)
        self.assertEqual(blind.returncode, 0, blind.stdout[-400:])
        self.assertIn('RESULT PASS', blind.stdout)
        seeing = simulate_vectors(P, rows, parameters, swap)
        self.assertIn('CHECK_FAIL DRAM_PLACE', seeing.stdout)

    def test_a_drift_of_the_refresh_is_invisible_in_the_distance(self):
        """Each refresh follows the one before in time, and still the n-th one is late."""
        parameters = P.CONFIGS['fast']
        late = parameters['TRAS'] + parameters['CWL'] + 4 + parameters['TWR'] + parameters['TRP'] + 2
        plan = P.Plan()
        for k in range(600): plan.read(P.address(k // 5 % 4, k % 4, k % 2, 0))
        plan.drain()
        drift = {'dram_burst_controller.sv': [('if (MUTATION == 9) begin', "if (1'b1) begin")]}
        result = simulate_vectors(P, plan.rows, dict(parameters, TRACE=1), drift)
        self.assertIn('CHECK_FAIL DRAM_REFRESH', result.stdout)
        trace = commands(result.stdout)
        start = next(c[0] for c in trace if c[1] == ZQCAL) + parameters['TZQ']
        times = [start] + [c[0] for c in trace if c[1] == REF]
        self.assertGreater(len(times), 2)
        self.assertLessEqual(max(b - a for a, b in zip(times, times[1:])), parameters['TREFI'] + late)

    def test_random_traffic_with_other_seeds(self):
        for configuration, parameters in P.CONFIGS.items():
            for seed in (1, 2, 3):
                with self.subTest(configuration=configuration, seed=seed):
                    result = simulate_vectors(P, P.vectors(seed, 300, parameters).rows, parameters)
                    self.assertEqual(result.returncode, 0, result.stdout[-400:])


if __name__ == '__main__':
    unittest.main()
