#!/usr/bin/env python3
"""Machine timer and software interrupt registers read and written over 32-bit APB."""
import importlib.util
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
NAME = 'local-clint'
TOP = 'clint_tb'
CONFIGS = {'h1': {'HARTS': 1}, 'h2': {'HARTS': 2}}
ITERATIONS = {'smoke': 200, 'nightly': 1000}
SOURCES = [HERE / 'rtl/clint.sv', HERE / 'tb/clint_tb.sv']
M32, M64 = (1 << 32) - 1, (1 << 64) - 1
# Bit positions in the last vector column; the testbench prints the same names.
GOALS = ['time/tick', 'time/carry', 'time/write', 'time/write-wins', 'time/wrap',
         'cmp/equal', 'cmp/unsigned', 'cmp/immediate', 'cmp/clear',
         'seq/naive-spurious', 'seq/safe', 'read/torn', 'read/retry',
         'swi/set-clear', 'swi/upper-zero', 'bus/unmapped', 'bus/misaligned',
         'bus/hart-range', 'reset/values']
TAG = {name: 1 << index for index, name in enumerate(GOALS)}
MSIP, MTIMECMP, MTIME = 0x0000, 0x4000, 0xBFF8


class Plan:
    """Register-level model: one row is one clock, an APB transfer is two rows."""

    def __init__(self, harts):
        self.harts = harts
        self.rows = []
        self.reset()

    def reset(self):
        self.mtime = 0
        self.cmp = [M64, M64]  # Teaching choice; ACLINT leaves MTIMECMP unknown.
        self.msip = [0, 0]

    def decode(self, address):
        if address & 3:
            return None
        if address >> 3 == MSIP >> 3 and (address >> 2) & 1 < self.harts:
            return 'msip', (address >> 2) & 1, 0
        if address >> 4 == MTIMECMP >> 4 and (address >> 3) & 1 < self.harts:
            return 'cmp', (address >> 3) & 1, (address >> 2) & 1
        if address >> 3 == MTIME >> 3:
            return 'time', 0, (address >> 2) & 1
        return None

    @staticmethod
    def half(value, high, data=None):
        shift = 32 if high else 0
        if data is None:
            return (value >> shift) & M32
        return (value & ~(M32 << shift) & M64) | ((data & M32) << shift)

    def mtip(self):
        return sum(int(self.mtime >= self.cmp[h]) << h for h in range(self.harts))

    def step(self, rst_n=1, psel=0, penable=0, pwrite=0, address=0, data=0, tick=0, tags=0):
        rdata = error = 0
        if not rst_n:
            self.reset()
        else:
            access = psel and penable
            target = self.decode(address)
            if access and target is None:
                error = 1
            kind, hart, high = target or (None, 0, 0)
            if access and not pwrite and target:
                rdata = (self.msip[hart] if kind == 'msip' else
                         self.half(self.cmp[hart] if kind == 'cmp' else self.mtime, high))
            write = access and pwrite and target is not None
            if write and kind == 'time':
                self.mtime = self.half(self.mtime, high, data)
            elif tick:
                self.mtime = (self.mtime + 1) & M64
            if write and kind == 'cmp':
                self.cmp[hart] = self.half(self.cmp[hart], high, data)
            if write and kind == 'msip':
                self.msip[hart] = data & 1
        msip = sum(self.msip[h] << h for h in range(self.harts))
        self.rows.append([rst_n, psel, penable, pwrite, address, data & M32, tick, rdata,
                          error, self.mtime, self.mtip(), msip, tags])
        return rdata

    # Software-visible operations.
    def write(self, address, data, tick=0, tags=0):
        self.step(psel=1, address=address, pwrite=1, data=data)
        self.step(psel=1, penable=1, pwrite=1, address=address, data=data, tick=tick, tags=tags)

    def read(self, address, tick=0, tags=0):
        self.step(psel=1, address=address)
        return self.step(psel=1, penable=1, address=address, tick=tick, tags=tags)

    def idle(self, count=1, tick=0, tags=0):
        for _ in range(count):
            self.step(tick=tick, tags=tags)

    def set_time(self, value):
        self.write(MTIME, 0)
        self.write(MTIME + 4, value >> 32)
        self.write(MTIME, value & M32)

    def set_compare_naive(self, hart, value):
        self.write(MTIMECMP + 8 * hart, value & M32)
        self.write(MTIMECMP + 8 * hart + 4, value >> 32)

    def set_compare_safe(self, hart, value):
        base = MTIMECMP + 8 * hart
        self.write(base, M32)
        self.write(base + 4, value >> 32)
        self.write(base, value & M32)

    def read_time_retry(self):
        """Unprivileged-spec style: read high, low, high; retry when high changed."""
        while True:
            high = self.read(MTIME + 4)
            low = self.read(MTIME, tick=1)
            again = self.read(MTIME + 4)
            if again == high:
                return (high << 32) | low

    def fixed(self):
        self.step(rst_n=0, tags=0)
        self.idle(tags=TAG['reset/values'])
        # MSIP: only bit 0 is stored; the other bits read as zero.
        self.write(MSIP, M32)
        self.read(MSIP, tags=TAG['swi/upper-zero'])
        self.write(MSIP, 0, tags=TAG['swi/set-clear'])
        # Unmapped, misaligned and out-of-range hart accesses report an error.
        self.write(0x8000, 1, tags=TAG['bus/unmapped'])
        self.read(0x2000, tags=TAG['bus/unmapped'])
        self.write(MTIMECMP + 2, 0, tags=TAG['bus/misaligned'])
        self.read(MTIME + 1, tags=TAG['bus/misaligned'])
        self.write(MSIP + 4 * self.harts, 1, tags=TAG['bus/hart-range'])
        self.read(MTIMECMP + 8 * self.harts, tags=TAG['bus/hart-range'])
        if self.harts > 1:
            self.write(MSIP + 4, 1)
            self.read(MSIP)
            self.write(MSIP + 4, 0)
        # Ticks, the low-to-high carry and a write that wins over a tick.
        self.idle(3, tick=1, tags=TAG['time/tick'])
        self.set_time(0xFFFF_FFFE)
        self.idle(tick=1)
        self.idle(tick=1, tags=TAG['time/carry'])
        self.write(MTIME, 0x10, tick=1, tags=TAG['time/write-wins'])
        self.read(MTIME, tags=TAG['time/write'])
        # A torn 64-bit read: low and high come from either side of a carry.
        self.set_time(0xFFFF_FFFE)
        low = self.read(MTIME, tick=1)
        before = self.mtime
        self.idle(tick=1)
        high = self.read(MTIME + 4)
        torn = (high << 32) | low
        assert torn not in (before, self.mtime) and torn > self.mtime
        self.rows[-1][-1] |= TAG['read/torn']
        self.set_time(0x1_FFFF_FFFF)
        value = self.read_time_retry()
        assert value >> 32 == self.mtime >> 32
        self.rows[-1][-1] |= TAG['read/retry']
        # Equality counts as reached (>=), and the comparison is unsigned.
        for hart in range(self.harts):
            self.set_time(0x40)
            self.set_compare_safe(hart, 0x42)
            self.idle(tick=1)
            self.idle(tick=1, tags=TAG['cmp/equal'])
            self.set_compare_safe(hart, 0x8000_0000_0000_0000)
            self.idle(tags=TAG['cmp/unsigned'])
            self.set_compare_safe(hart, 0x30)
            self.idle(tags=TAG['cmp/immediate'])
            self.set_compare_safe(hart, 0x100)
            self.idle(tags=TAG['cmp/clear'])
        # Updating MTIMECMP while both old and new values lie in the future.
        self.set_time(0x1_8000_0000)
        self.set_compare_safe(0, 0x1_9000_0000)
        self.set_compare_naive(0, 0x2_0000_0000)
        # The intermediate {old high, new low} lies in the past: a spurious MTIP.
        assert self.rows[-3][10] & 1 and not self.rows[-1][10] & 1
        self.rows[-3][-1] |= TAG['seq/naive-spurious']
        self.set_compare_safe(0, 0x1_9000_0000)
        start = len(self.rows)
        self.set_compare_safe(0, 0x2_0000_0000)
        assert all(row[10] & 1 == 0 for row in self.rows[start:])
        self.rows[-1][-1] |= TAG['seq/safe']
        # MTIME wraps to zero after all ones.
        self.set_time(M64 - 1)
        self.idle(tick=1)
        self.idle(tick=1, tags=TAG['time/wrap'])
        # Reset in the middle of a transfer restores every register.
        self.step(psel=1, pwrite=1, address=MSIP, data=1)
        self.step(rst_n=0)
        self.idle(tags=TAG['reset/values'])


def random_value(rng, now):
    pick = rng.randrange(5)
    if pick == 0:
        return rng.getrandbits(64)
    if pick == 1:
        return rng.choice((0, M32, 1 << 32, M64, 1 << 63, M64 - 1))
    return (now + rng.randrange(-4, 6)) & M64


def vectors(seed, iterations, parameters, boundary=False):
    plan = Plan(parameters['HARTS'])
    plan.fixed()
    if not boundary:
        rng = random.Random(seed)
        registers = [MTIME, MTIME + 4, MSIP, MSIP + 4, MTIMECMP, MTIMECMP + 4,
                     MTIMECMP + 8, MTIMECMP + 12, 0x1000, MTIME + 2]
        for _ in range(iterations):
            op = rng.randrange(12)
            tick = int(rng.randrange(3) == 0)
            address = rng.choice(registers)
            if op < 4:
                plan.write(address, random_value(rng, plan.mtime) >> (32 * rng.randrange(2)), tick)
            elif op < 7:
                plan.read(address, tick)
            elif op == 7:
                plan.set_compare_safe(rng.randrange(plan.harts), random_value(rng, plan.mtime))
            elif op == 8:
                plan.set_compare_naive(rng.randrange(plan.harts), random_value(rng, plan.mtime))
            elif op == 9:
                plan.set_time(random_value(rng, plan.cmp[0]))
            elif op == 10:
                plan.idle(rng.randrange(1, 4), tick=1)
            elif rng.randrange(20) == 0:
                plan.step(rst_n=0)
            else:
                plan.read_time_retry()
    for row in plan.rows:
        row[5] &= M32
    return plan.rows


def make_cases(args, parameters):
    base = vectors(args.seed, 0, parameters, True)
    cases = [dict(id='boundaries', vectors=base, mutation=args.demo_bug,
                  category='functional', expected_failure=None)]
    for seed in range(args.seed, args.seed + (3 if args.profile == 'nightly' else 1)):
        cases.append(dict(id=f'random-seed{seed}', vectors=vectors(seed, args.iterations, parameters),
                          mutation=args.demo_bug, category='functional', expected_failure=None))
    for mutation, label in ((1, 'CLINT_IRQ'), (2, 'CLINT_TIME'), (3, 'CLINT_IRQ'), (4, 'CLINT_BUS')):
        cases.append(dict(id=f'detect-mutation{mutation}', vectors=base, mutation=mutation,
                          category='mutation', expected_failure=label))
    for case in cases:
        case['counts'] = {'steps': len(case['vectors'])}
    return cases


if __name__ == '__main__':
    spec = importlib.util.spec_from_file_location('local_runner', HERE.parent / 'local-common/runner.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    sys.exit(module.main(sys.modules[__name__]))
