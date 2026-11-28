#!/usr/bin/env python3
"""LIN commander stimulus at bit granularity and an independent responder protocol model."""
import importlib.util
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
NAME = 'local-lin'
TOP = 'lin_tb'
CONFIGS = {'os8': {'OS': 8}, 'os16': {'OS': 16}}
ITERATIONS = {'smoke': 12, 'nightly': 40}
SOURCES = [HERE / 'rtl/lin_responder.sv', HERE / 'tb/lin_tb.sv']
# Bit positions in the last vector column; the testbench prints the same names.
GOALS = ['break/min', 'break/short-ignored', 'break/restart', 'hdr/valid', 'hdr/sync',
         'hdr/parity', 'hdr/other', 'csum/enhanced', 'csum/classic-diag', 'csum/classic-lin13',
         'csum/carry', 'csum/error', 'resp/publish', 'resp/subscribe', 'resp/len8',
         'resp/interbyte', 'resp/framing', 'resp/bit-error', 'reset/recovery']
TAG = {name: 1 << index for index, name in enumerate(GOALS)}
SYNC_ERR, PARITY_ERR, CSUM_ERR, FRAME_ERR, BIT_ERR = 1, 2, 3, 4, 5
BREAK_MIN = 11  # receiver threshold; a commander sends at least 13 dominant bits


def protected(identifier):
    """LIN protected identifier: P0 = ID0^ID1^ID2^ID4, P1 = NOT(ID1^ID3^ID4^ID5)."""
    bit = [(identifier >> k) & 1 for k in range(6)]
    p0 = bit[0] ^ bit[1] ^ bit[2] ^ bit[4]
    p1 = 1 - (bit[1] ^ bit[3] ^ bit[4] ^ bit[5])
    return identifier | (p0 << 6) | (p1 << 7)


def summed(data, initial=0):
    """Return (checksum byte, whether any addition produced a carry)."""
    total, carry = initial, False
    for byte in data:
        total += byte
        if total > 255:
            total, carry = total - 255, True
    return (~total) & 0xFF, carry


def frame_bits(value, stop=1):
    return [0] + [(value >> k) & 1 for k in range(8)] + [stop]


class Responder:
    """Protocol model at bit-time granularity; it does not imitate the clocked RTL."""

    def __init__(self):
        self.pub_id, self.pub_len, self.pub_data = 0x3f, 0, bytes(1)
        self.sub_id, self.sub_len, self.lin13 = 0x3e, 0, 0
        self.reset()

    def reset(self):
        self.state, self.run, self.queue = 'idle', 0, []
        self.field, self.bits, self.received, self.initial = 'sync', [], [], 0
        self.done_tags = 0

    def classic(self, identifier):
        return bool(self.lin13) or identifier in (0x3c, 0x3d)

    def checksum_tags(self, identifier, data, initial):
        _, carry = summed(data, initial)
        tags = TAG['csum/carry'] if carry else 0
        if identifier in (0x3c, 0x3d):
            tags |= TAG['csum/classic-diag']
        elif self.lin13:
            tags |= TAG['csum/classic-lin13']
        else:
            tags |= TAG['csum/enhanced']
        return tags | (TAG['resp/len8'] if len(data) == 8 else 0)

    def row(self, m):
        """Return (tx, header id or None, error code, received bytes or None, done, tags)."""
        header, error, data, done, tags = None, 0, None, 0, 0
        brk = self.run == BREAK_MIN
        tx, monitored = (self.queue[0] if self.state == 'pub' and not brk else (1, False))
        bus = m & tx
        self.run = self.run + 1 if bus == 0 else 0
        if brk:
            self.state, self.queue = 'delim', []
        if self.state == 'delim':
            if bus:
                self.state, self.field = 'start', 'sync'
        elif self.state == 'start':
            if not bus:
                self.state, self.bits = 'byte', []
        elif self.state == 'byte':
            if len(self.bits) < 8:
                self.bits.append(bus)
            else:
                value = sum(b << k for k, b in enumerate(self.bits))
                header, error, data, tags = self.end_of_byte(value, bus)
        elif self.state == 'pub':
            self.queue.pop(0)
            if monitored and bus != tx:
                error, self.state, self.queue = BIT_ERR, 'idle', []
                tags = TAG['resp/bit-error']
            elif not self.queue:
                done, self.state, tags = 1, 'idle', TAG['resp/publish'] | self.done_tags
        return tx, header, error, data, done, tags

    def end_of_byte(self, value, stop):
        self.state = 'idle'
        if not stop:
            return None, FRAME_ERR, None, TAG['resp/framing']
        if self.field == 'sync':
            if value != 0x55:
                return None, SYNC_ERR, None, TAG['hdr/sync']
            self.field, self.state = 'pid', 'start'
            return None, 0, None, 0
        if self.field == 'pid':
            identifier = value & 0x3f
            if value != protected(identifier):
                return None, PARITY_ERR, None, TAG['hdr/parity']
            self.initial = 0 if self.classic(identifier) else value
            self.identifier = identifier
            tags = TAG['hdr/valid']
            if identifier == self.pub_id:
                data = list(self.pub_data[:self.pub_len + 1])
                check, _ = summed(data, self.initial)
                self.queue = [(1, False)] + [(b, True) for byte in data + [check]
                                             for b in frame_bits(byte)]
                self.done_tags = self.checksum_tags(identifier, data, self.initial)
                self.state = 'pub'
            elif identifier == self.sub_id:
                self.field, self.received, self.state = 'data', [], 'start'
            else:
                tags |= TAG['hdr/other']
            return identifier, 0, None, tags
        if self.field == 'data':
            self.received.append(value)
            if len(self.received) == self.sub_len + 1:
                self.field = 'csum'
            self.state = 'start'
            return None, 0, None, 0
        check, _ = summed(self.received, self.initial)
        if value != check:
            return None, CSUM_ERR, None, TAG['csum/error']
        tags = TAG['resp/subscribe'] | self.checksum_tags(self.identifier, self.received, self.initial)
        return None, 0, bytes(self.received), tags


class Plan:
    """Commander stimulus builder.  Rows are bit times except config and reset rows."""

    def __init__(self):
        self.node = Responder()
        self.rows = []

    def configure(self, pub_id, pub_data, sub_id, sub_len, lin13=0):
        node = self.node
        node.pub_id, node.pub_len, node.pub_data = pub_id, len(pub_data) - 1, bytes(pub_data)
        node.sub_id, node.sub_len, node.lin13 = sub_id, sub_len - 1, lin13
        payload = int.from_bytes(bytes(pub_data).ljust(8, b'\0'), 'little')
        self.rows.append([2, pub_id, len(pub_data) - 1, payload, sub_id, sub_len - 1, lin13, 0, 0, 0])

    def reset(self, tags=0):
        self.node.reset()
        self.rows.append([0, 1, 1, 0, 0, 0, 0, 0, 0, tags])

    def bit(self, m, tags=0):
        tx, header, error, data, done, event_tags = self.node.row(m)
        payload = int.from_bytes(data, 'little') if data else 0
        self.rows.append([1, m, tx, int(header is not None), header or 0, error,
                          int(data is not None), payload, done, tags | event_tags])
        return self.rows[-1]

    def send(self, levels):
        return [self.bit(m) for m in levels]

    def byte(self, value, stop=1):
        return self.send(frame_bits(value, stop))

    def header(self, identifier, brk=13, delimiter=1, sync=0x55, pid=None):
        self.send([0] * brk + [1] * delimiter)
        self.byte(sync)
        return self.byte(protected(identifier) if pid is None else pid)[-1]

    def response(self, data, check=None, spaces=(), lead=1, stop_errors=()):
        """Commander (or another node) sends the response bytes with optional gaps."""
        self.send([1] * lead)
        values = list(data) + [summed(data, self.node.initial)[0] if check is None else check]
        last = None
        for index, value in enumerate(values):
            if index and index - 1 < len(spaces):
                self.send([1] * spaces[index - 1])
            last = self.byte(value, 0 if index in stop_errors else 1)[-1]
        return last

    def listen(self, count, force=None):
        """Commander stays recessive while the responder publishes; force=k drives bit k dominant."""
        return [self.bit(0 if k == force else 1) for k in range(count)]

    def idle(self, count=2):
        self.send([1] * count)

    def publish_bits(self):
        return 1 + 10 * (self.node.pub_len + 2)

    def fixed(self):
        self.reset()
        self.idle(3)
        # Enhanced subscribe with a carry, then the same identifier with a bad checksum.
        self.configure(0x12, [0x81, 0x7e, 0xff], 0x23, 4)
        self.header(0x23, brk=BREAK_MIN)[-1] |= TAG['break/min']
        self.response([0xf0, 0x80, 0x01, 0x7f])
        self.idle()
        self.header(0x23)
        self.response([0x10, 0x20, 0x30, 0x40], check=0x00)
        self.idle()
        # A ten-bit dominant pulse is not a break, so the header after it is ignored.
        self.send([0] * (BREAK_MIN - 1) + [1])
        self.byte(0x55)
        self.byte(protected(0x23))[-1][-1] |= TAG['break/short-ignored']
        self.response([1, 2, 3, 4])
        self.idle()
        # Publish three bytes with the enhanced checksum, then eight with inter-byte gaps.
        self.header(0x12)
        self.listen(self.publish_bits())
        self.idle()
        self.configure(0x31, list(range(0xf8, 0x100)), 0x05, 8)
        self.header(0x31)
        self.listen(self.publish_bits())
        self.idle()
        self.header(0x05)
        self.response([0xff] * 8, spaces=(2, 0, 1, 0, 3, 0, 1, 0))[-1] |= TAG['resp/interbyte']
        self.idle()
        # Diagnostic frames always use the classic checksum, in both directions.
        self.configure(0x3d, [0x55, 0xaa, 0x01, 0x02, 0x03, 0x04, 0x05, 0xf0], 0x3c, 8)
        self.header(0x3c)
        self.response([0x80, 0x90, 0xa0, 0xb0, 0xc0, 0xd0, 0xe0, 0xf0])
        self.idle()
        self.header(0x3d)
        self.listen(self.publish_bits())
        self.idle()
        # LIN 1.3 compatible mode: classic checksum for an ordinary identifier.
        self.configure(0x01, [0x99], 0x02, 2, lin13=1)
        self.header(0x02)
        self.response([0xc3, 0x5a])
        self.idle()
        self.header(0x01)
        self.listen(self.publish_bits())
        self.idle()
        # Header errors and a header for some other node.
        self.configure(0x12, [0x81, 0x7e, 0xff], 0x23, 4)
        self.header(0x23, sync=0x54)
        self.idle()
        self.header(0x23, pid=protected(0x23) ^ 0x80)
        self.idle()
        self.header(0x2a)
        self.response([0x11, 0x22])
        self.idle()
        # Framing error in the response, then a break inside the next response restarts.
        self.header(0x23)
        self.response([0x01, 0x02, 0x03, 0x04], stop_errors=(2,))
        self.idle()
        self.header(0x23)
        self.response([0x00, 0x00])
        self.send([0] * 13 + [1])
        self.byte(0x55)
        self.byte(protected(0x23))[-1][-1] |= TAG['break/restart']
        self.response([0x10, 0x20, 0x30, 0x40])
        self.idle()
        # A commander drives a recessive response bit dominant: bit error, bus released.
        self.header(0x12)
        self.listen(self.publish_bits(), force=1 + 10 + 5)
        self.idle(14)
        # Reset in the middle of a response, then a normal frame.
        self.header(0x23)
        self.response([0x01, 0x02])
        self.reset()
        self.idle()
        self.header(0x23)[-1] |= TAG['reset/recovery']
        self.response([0x0a, 0x0b, 0x0c, 0x0d])
        self.idle()


def random_frames(plan, rng, count):
    for _ in range(count):
        pub_len = rng.randrange(1, 9)
        sub_len = rng.randrange(1, 9)
        pub_id, sub_id = rng.sample([i for i in range(0x3e)], 2)
        plan.configure(pub_id, [rng.randrange(256) for _ in range(pub_len)], sub_id, sub_len,
                       int(rng.randrange(6) == 0))
        kind = rng.randrange(8)
        brk = rng.choice((BREAK_MIN, 13, 13, 16))
        if kind < 3:
            plan.header(sub_id, brk=brk)
            data = [rng.randrange(256) for _ in range(sub_len)]
            spaces = [rng.choice((0, 0, 1, 2)) for _ in range(sub_len)]
            bad = rng.randrange(8) == 0
            plan.response(data, check=rng.randrange(256) if bad else None, spaces=spaces,
                          lead=rng.randrange(1, 3))
        elif kind < 6:
            plan.header(pub_id, brk=brk)
            force = rng.randrange(plan.publish_bits()) if rng.randrange(6) == 0 else None
            plan.listen(plan.publish_bits(), force=force)
        elif kind == 6:
            other = rng.choice([i for i in range(0x3e) if i not in (pub_id, sub_id)])
            plan.header(other, brk=brk)
            plan.response([rng.randrange(256) for _ in range(rng.randrange(1, 9))])
        else:
            plan.header(sub_id, brk=brk, pid=protected(sub_id) ^ (0x40 << rng.randrange(2)))
        plan.idle(rng.randrange(2, 14))


def vectors(seed, iterations, parameters, boundary=False):
    plan = Plan()
    plan.fixed()
    if not boundary:
        random_frames(plan, random.Random(seed), iterations)
    return plan.rows


def make_cases(args, parameters):
    base = vectors(args.seed, 0, parameters, True)
    cases = [dict(id='boundaries', vectors=base, mutation=args.demo_bug,
                  category='functional', expected_failure=None)]
    for seed in range(args.seed, args.seed + (3 if args.profile == 'nightly' else 1)):
        cases.append(dict(id=f'random-seed{seed}', vectors=vectors(seed, args.iterations, parameters),
                          mutation=args.demo_bug, category='functional', expected_failure=None))
    for mutation, label in ((1, 'LIN_HDR'), (2, 'LIN_CSUM'), (3, 'LIN_CSUM'), (4, 'LIN_BIT')):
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
