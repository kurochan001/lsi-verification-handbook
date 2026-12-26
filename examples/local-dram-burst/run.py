#!/usr/bin/env python3
"""DRAM start-up, mode registers, bursts and bank groups, judged by rules, data and progress."""
import importlib.util
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
NAME = 'local-dram-burst'
TOP = 'dram_burst_tb'
CONFIGS = {
    'fast': dict(TRCD=4, TRP=3, TRAS=10, TWR=4, TRTP=3, TRRD_S=2, TRRD_L=4, TFAW=14, TCCD_S=4, TCCD_L=6,
                 TWTR_S=2, TWTR_L=4, TURN=1, TRFC=12, TREFI=160, TPWR=12, TXPR=6, TMRD=3, TMOD=6, TZQ=8, CL=4, CWL=3),
    'slow': dict(TRCD=6, TRP=6, TRAS=15, TWR=7, TRTP=4, TRRD_S=3, TRRD_L=5, TFAW=20, TCCD_S=4, TCCD_L=7,
                 TWTR_S=3, TWTR_L=6, TURN=2, TRFC=20, TREFI=240, TPWR=20, TXPR=10, TMRD=4, TMOD=9, TZQ=12, CL=6, CWL=5)}
ITERATIONS = {'smoke': 200, 'nightly': 1000}
MUTANTS = 10
SOURCES = [HERE / 'rtl/dram_burst_controller.sv', HERE / 'tb/dram_burst_tb.sv']
REQUEST, WAIT, RESET, DRAIN = range(4)
EXPECTED = ((1, 'LIMIT_RCD'), (2, 'LIMIT_FAW'), (3, 'LIMIT_CCD'), (4, 'LIMIT_WTR'), (5, 'LIMIT_WR'),
            (6, 'DRAM_DATA'), (7, 'DRAM_DATA'), (8, 'DRAM_PLACE'), (9, 'DRAM_REFRESH'), (10, 'DRAM_DATA'))


def address(row, bank, column, group):
    """The map of the README. The group is the lowest bit, so that neighbours change it."""
    return row << 4 | bank << 2 | column << 1 | group


class Plan:
    """The requests, and what each read has to return. It knows nothing of commands or clocks."""

    def __init__(self):
        self.rows, self.memory = [], {}
        self.reset()

    def reset(self):
        self.rows.append([RESET, 0, 0, 0, 0, 0, 0, 0])
        self.memory = {}                # the device of this testbench starts with zeros

    def wait(self, clocks): self.rows.append([WAIT, 0, 0, 0, 0, clocks, 0, 0])
    def drain(self): self.rows.append([DRAIN, 0, 0, 0, 0, 0, 0, 0])

    def write(self, where, data, mask=0, gap=0):
        old = self.memory.get(where, 0)
        keep = sum(0xff << 8 * beat for beat in range(4) if mask >> beat & 1)
        self.memory[where] = old & keep | data & ~keep & 0xffffffff
        self.rows.append([REQUEST, 1, where, data, mask, gap, 0, 0])

    def read(self, where, gap=0, hold=0):
        self.rows.append([REQUEST, 0, where, 0, 0, gap, hold, self.memory.get(where, 0)])

    def requests(self): return sum(row[0] == REQUEST for row in self.rows)


def directed(plan, params):
    """Each block aims at one rule. The order matters: a wrong read latency has to show before a later rule."""
    word = 0x01020304
    plan.write(address(0, 0, 0, 0), word); plan.read(address(0, 0, 0, 0)); plan.drain()
    # Every byte of the device gets a value of its own, then all are read.
    for where in range(64): plan.write(where, sum((where * 4 + beat) << 8 * beat for beat in range(4)))
    plan.drain()
    for where in range(64): plan.read(where)
    plan.drain()
    # New rows in many banks: the limits between activations
    for row in (1, 2, 3, 0):
        for bank in range(4):
            for group in range(2): plan.read(address(row, bank, 0, group))
        for bank in range(4): plan.read(address(row ^ 1, bank, 0, 0))
        plan.drain()
    # Writes that follow each other and turn into reads, in the same group and in the other one
    for group in (0, 1):
        for other in (group, 1 - group):
            plan.write(address(1, 0, 0, group), word * 3); plan.write(address(1, 0, 1, group), word * 5)
            plan.drain(); plan.wait(params['TRAS'])
            plan.write(address(1, 0, 0, group), word * 7); plan.read(address(1, 0, 1, other)); plan.drain()
            plan.read(address(1, 0, 1, group)); plan.write(address(1, 0, 0, other), word * 9); plan.drain()
    # Another row of the same bank: after a write, after a late read, and soon after the row was opened
    for bank in range(4):
        plan.write(address(2, bank, 0, 1), word + bank); plan.read(address(3, bank, 0, 1)); plan.drain()
        plan.wait(params['TRAS']); plan.read(address(3, bank, 1, 1)); plan.read(address(1, bank, 1, 1)); plan.drain()
    # Masks. The bytes behind a mask keep what they had.
    for mask in (0b0000, 0b1000, 0b0110, 0b1111, 0b0001):
        where = address(2, 1, 1, 0)
        plan.write(where, word * 11 + mask); plan.write(where, ~(word * 13) & 0xffffffff, mask); plan.read(where)
    plan.drain()
    # Answers that nobody takes: more reads than places for them, over a refresh
    for k in range(8): plan.read(address(k % 4, 3, k % 2, k // 4), hold=2 * params['TREFI'] if k == 0 else 3)
    plan.drain()
    # No request for two intervals, then traffic without a gap over eight of them
    plan.wait(2 * params['TREFI'] + params['TRFC']); plan.drain()
    plan.reset()
    k = 0
    for _ in range(9 * params['TREFI'] // 6):
        k += 1
        if k % 3: plan.write(address(k // 5 % 4, k % 4, k % 2, k // 2 % 2), k * word & 0xffffffff)
        else: plan.read(address(k // 7 % 4, k // 3 % 4, k % 2, 0))
    plan.drain()


def random_traffic(plan, rng, count):
    """Few rows and banks at a time, so that hits, conflicts and pairs in one group are frequent."""
    favourite = [rng.randrange(64) for _ in range(4)]
    for k in range(count):
        if k % 40 == 0: favourite = [rng.randrange(64) for _ in range(4)]
        where = rng.choice(favourite) ^ rng.choice((0, 0, 1, 2, 4, 16)) if rng.random() < .8 else rng.randrange(64)
        gap = 0 if rng.random() < .8 else rng.randrange(1, 12)
        if rng.random() < .5: plan.write(where, rng.getrandbits(32), rng.choice((0, 0, 0, rng.randrange(16))), gap)
        else: plan.read(where, gap, 0 if rng.random() < .8 else rng.randrange(1, 40))


def vectors(seed, iterations, params):
    """All the rows of one case. Without random requests it is the directed plan."""
    plan = Plan()
    plan.wait(params['TPWR'] + 2); plan.reset()             # a reset in the middle of the start-up
    if iterations == 0:
        directed(plan, params)
        for k in range(6): plan.read(address(k % 4, k % 4, 0, k % 2))
        plan.reset()                                        # and one that takes requests with it
        plan.write(address(1, 1, 1, 1), 0x55aa33cc); plan.read(address(1, 1, 1, 1)); plan.read(address(0, 0, 0, 0))
    else:
        random_traffic(plan, random.Random(seed), iterations)
    plan.drain()
    return plan


def make_cases(args, params):
    base = vectors(args.seed, 0, params)

    def case(name, plan, mutation, expected=None, category='functional'):
        return dict(id=name, vectors=plan.rows, counts={'steps': len(plan.rows), 'requests': plan.requests()},
                    mutation=mutation, expected_failure=expected, category=category)

    cases = [case('boundaries', base, args.demo_bug)]
    for seed in range(args.seed, args.seed + (3 if args.profile == 'nightly' else 1)):
        cases.append(case(f'random-seed{seed}', vectors(seed, args.iterations, params), args.demo_bug))
    for mutation, label in EXPECTED:
        cases.append(case(f'detect-mutation{mutation}', base, mutation, label, 'mutation'))
    return cases


if __name__ == '__main__':
    spec = importlib.util.spec_from_file_location('runner', HERE.parent / 'local-common/runner.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    sys.exit(module.main(sys.modules[__name__]))
