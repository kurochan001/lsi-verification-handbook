"""Independent expectations for the SAR ADC closed through kirimaspice by the kirimasim-ams bridge.

The circuit is linear between clock edges, so its node voltages have closed forms: the held input
and the DAC output each relax exponentially towards a known target. This module writes the
netlist, plans the pins of every clock cycle from the specification of the SAR logic and those
closed forms, and gives the voltages that the bridge should record. It shares no code with the
testbench, the RTL or the solver.

Time base (the testbench clock starts low): rising edges at (n + 1/2) T and falling edges at
(n + 1) T. Row i of a plan applies its inputs at the falling edge (i + 1) T and gives the outputs
expected just after the rising edge (i + 3/2) T. Before the first rising edge the SAR logic has
not been reset and its pins are unknown (X); a D/A bridge drives X as the midpoint of its levels.
"""
import bisect
import math
import random

BITS = 6
CODES = 1 << BITS
VREF_V = 1.024
LSB_V = VREF_V / CODES
R_TH_OHM = 1000.0            # Thevenin resistance of the binary-weighted DAC
C_DAC_F = 2e-12              # load on the DAC output
G_SAMPLE_S = 1e-3            # conductance of the closed sampling switch
C_HOLD_F = 2e-12             # hold capacitor
R_LEAK_OHM = 1e12            # keeps the held node defined in the operating point
TAU_DAC_S = R_TH_OHM * C_DAC_F
TAU_HOLD_S = C_HOLD_F / G_SAMPLE_S
DELAY_S = 0.5e-9             # comparator transport delay (rise and fall)
STEP_S = 0.1e-9              # fixed transient step of the analog session
SLOW_PS = 20000              # ten time constants per clock cycle
FAST_PS = 4000               # two time constants: the DAC does not settle
MARGIN_V = LSB_V / 8         # least comparator margin of a compared decision
EDGE_OFFSET_V = 1.5 * MARGIN_V  # threshold inputs sit this far on either side
OUTSIDE_V = (-0.05, VREF_V + 0.05)
UNKNOWN_DAC_V = VREF_V / 2 * (CODES - 1) / CODES  # all DAC pins X before the first edge
# Bounds for the recorded voltages (README, "Voltage tolerances"). After a corner (a pin or the
# input changes) the solver takes one backward Euler step, which is off by about (h/tau)^2/2 of
# the jump; trapezoidal steps follow, and the error decays with the circuit's time constant.
STARTUP = (STEP_S / min(TAU_DAC_S, TAU_HOLD_S)) ** 2 / 2
FULL_SCALE_V = OUTSIDE_V[1] - OUTSIDE_V[0]
FLOOR_V = 20e-6
WAVE_TOLERANCE_V = 1.5 * STARTUP * FULL_SCALE_V + FLOOR_V


def decision_tolerance(period_ps):
    """At a compared edge the last corner is at least half a cycle minus the comparator delay
    old (the falling edge, where the input may change)."""
    age = period_ps * 1e-12 / 2 - DELAY_S
    return 1.5 * STARTUP * FULL_SCALE_V * math.exp(-age / TAU_DAC_S) + FLOOR_V


def resistor(bit):
    """Bit k drives the output through R_TH * 2^(BITS-k); the termination is the LSB value."""
    return R_TH_OHM * (1 << (BITS - bit))


def netlist(stop_ps, broken=False):
    comparator = 'Ediff err 0 hold dac 1'
    lines = ['Six-bit SAR ADC: sample-and-hold, binary-weighted DAC with a load, comparator',
             'Vin vin 0 DC 0',
             'Asmp [sample] [smp] ctl',
             f'Bsw vin hold I=V(smp)*{G_SAMPLE_S:g}*(V(vin)-V(hold))',
             f'Chold hold 0 {C_HOLD_F:g}',
             f'Rleak hold 0 {R_LEAK_OHM:g}',
             'Adac [' + ' '.join(f'd{k}' for k in reversed(range(BITS))) + '] [' +
             ' '.join(f'n{k}' for k in reversed(range(BITS))) + '] ref']
    lines += [f'R{k} n{k} dac {resistor(k):g}' for k in reversed(range(BITS))]
    lines += [f'Rterm dac 0 {resistor(0):g}', f'Cdac dac 0 {C_DAC_F:g}',
              'Ediff err 0 missing 1' if broken else comparator, 'Acmp [err] [above] cmp',
              '.model ctl dac_bridge(out_low=0 out_high=1 t_rise=0 t_fall=0)',
              f'.model ref dac_bridge(out_low=0 out_high={VREF_V:g} t_rise=0 t_fall=0)',
              f'.model cmp adc_bridge(in_low=0 in_high=0 rise_delay={DELAY_S:g} '
              f'fall_delay={DELAY_S:g} cross_tol=0.1p)']
    # ITL5 limits the analog steps. The pinned bridge adds a short step for about a third of
    # the points (kirimasim-ams issue 1), so the limit is set well above the point count.
    steps = 10 * math.ceil(stop_ps * 1e-12 / STEP_S) + 1000
    lines += [f'.options itl5={steps}', f'.tran {STEP_S:g} {stop_ps * 1e-12:g}', '.end']
    return '\n'.join(lines) + '\n'


def dac_target(code):
    return VREF_V * code / CODES


def relax(value, target, seconds, tau):
    return target + (value - target) * math.exp(-seconds / tau)


def ideal_code(vin):
    """What a converter with no settling error gives for a held input."""
    return min(max(math.floor(vin / LSB_V), 0), CODES - 1)


class Plan:
    """Pins of every clock cycle, the analog state behind them and the comparator margins.

    The SAR logic is written here from its specification, one conversion at a time: a sample
    cycle, one trial per bit from the most significant, then one done cycle. Each half cycle is
    kept as a segment with its starting voltages, so that a recorded voltage can be checked at
    any time.
    """

    def __init__(self, period_ps, settled=False):
        self.period_ps = period_ps
        self.period_s = period_ps * 1e-12
        self.settled = settled      # the expectation of a converter that has no settling at all
        self.rows, self.margins, self.conversions = [], [], []
        self.goals = set()
        # The interval before the first rising edge: pins unknown, input 0.
        self.segments = [(0.0, self.period_s / 2, 0.0, UNKNOWN_DAC_V, 0, None, 0.0)]
        self.hold, self.dac, self.vin = 0.0, UNKNOWN_DAC_V, 0.0
        self.ideal_hold = 0.0       # the held input of the converter without settling
        self.out = dict(ready=1, sample=0, dac=0, busy=0, done=0, result=0)
        self.time_s = self.period_s / 2

    def segment(self, seconds, vin):
        sample, code = self.out['sample'], self.out['dac']
        self.segments.append((self.time_s, self.time_s + seconds, self.hold, self.dac, sample,
                              code, vin))
        if sample:
            self.hold = relax(self.hold, vin, seconds, TAU_HOLD_S)
        self.dac = relax(self.dac, dac_target(code), seconds, TAU_DAC_S)
        self.time_s += seconds

    def edge(self, rst_n, start, vin, compared, **out):
        """Advance one cycle, apply the inputs at its falling edge and record the outputs that
        the logic gives at its rising edge. Returns the comparator answer at that edge."""
        vin = round(vin * 1e6) * 1e-6  # the testbench drives whole microvolts
        half = self.period_s / 2
        self.segment(half, self.vin)
        self.vin = vin
        self.segment(half - DELAY_S, vin)
        hold, dac = self.hold, self.dac
        if self.out['sample']:
            self.ideal_hold = vin
        if self.settled:
            hold, dac = self.ideal_hold, dac_target(self.out['dac'])
        difference = hold - dac
        self.segment(DELAY_S, vin)
        above = int(difference >= 0)
        if compared:
            self.margins.append(abs(difference))
        self.out.update(out)
        self.rows.append(dict(rst_n=rst_n, start=start, vin_uv=round(vin * 1e6), cmp=above,
                              compared=int(compared), **self.out))
        return above

    def idle(self, cycles=1, rst_n=1, start=0, vin=None):
        vin = self.vin if vin is None else vin
        for _ in range(cycles):
            if rst_n:
                self.edge(1, start, vin, False, done=0, sample=0, dac=0)
            else:
                self.edge(0, start, vin, False, ready=1, sample=0, dac=0, busy=0, done=0,
                          result=0)

    def convert(self, vin, sample_vin=None, late_vin=None, held_start=False, reset_at=None):
        """One conversion. sample_vin changes the input in the middle of the sample cycle and
        late_vin during the trials; held_start keeps start high while busy; reset_at ends the
        conversion with a reset in place of that trial."""
        self.edge(1, 1, vin, False, ready=0, sample=1, dac=0, busy=1, done=0)
        sampled = vin if sample_vin is None else sample_vin
        hold = int(held_start)
        self.edge(1, hold, sampled, False, sample=0, dac=1 << (BITS - 1))
        held = self.hold
        later = sampled if late_vin is None else late_vin
        kept = 0
        for index in range(BITS):
            bit = BITS - 1 - index
            if reset_at == index:
                self.idle(rst_n=0, vin=later)
                self.goals.add('reset/mid-conversion')
                return None
            # The outputs depend on the answer at this edge: find it, then record the edge.
            kept |= self.peek(hold, later) << bit
            if bit:
                self.edge(1, hold, later, True, dac=kept | 1 << (bit - 1))
            else:
                self.edge(1, hold, later, True, ready=1, dac=0, busy=0, done=1, result=kept)
        self.goals.add('sar/keep' if kept else 'sar/all-zeros')
        if kept == CODES - 1:
            self.goals.add('sar/all-ones')
        if kept != CODES - 1:
            self.goals.add('sar/drop')
        if held_start:
            self.goals.add('start/held-while-busy')
        if late_vin is not None and abs(late_vin - sampled) >= LSB_V:
            self.goals.add('input/change-after-sample')
        if sample_vin is not None and abs(sample_vin - vin) >= LSB_V:
            self.goals.add('input/track-until-sample-end')
        self.conversions.append(dict(vin=sampled, held=held, code=kept))
        return kept

    def peek(self, start, vin):
        """The comparator answer at the next edge, without advancing."""
        other = copy_plan(self)
        return other.edge(1, start, vin, True)

    def text(self):
        fields = ('rst_n', 'start', 'vin_uv', 'ready', 'sample', 'dac', 'busy', 'done', 'result',
                  'cmp', 'compared')
        return ''.join(' '.join(format(row[k] & 0xffffffff, 'x') for k in fields) + '\n'
                       for row in self.rows)

    def stop_ps(self):
        """Analog stop time: after the last row, so that the testbench finishes first."""
        return round((len(self.rows) + 4) * self.period_ps)

    @property
    def least_margin(self):
        return min(self.margins, default=math.inf)


def copy_plan(plan):
    other = Plan.__new__(Plan)
    other.__dict__ = {k: (list(v) if isinstance(v, list) else set(v) if isinstance(v, set)
                          else dict(v) if isinstance(v, dict) else v)
                      for k, v in plan.__dict__.items()}
    return other


def begin(period_ps, settled=False):
    plan = Plan(period_ps, settled)
    plan.idle(2, rst_n=0, vin=0.0)
    plan.idle(1)
    return plan


def fixed_inputs():
    """Every code at mid-step, both sides of every threshold, and both sides of the range."""
    values = [(k + 0.5) * LSB_V for k in range(CODES)]
    for k in range(1, CODES):
        values += [k * LSB_V - EDGE_OFFSET_V, k * LSB_V + EDGE_OFFSET_V]
    return values + list(OUTSIDE_V)


def fixed_plan(period_ps=SLOW_PS):
    plan = begin(period_ps)
    for vin in fixed_inputs():
        plan.convert(vin)
    plan.idle(2)
    return plan


def random_plan(seed, conversions, period_ps=SLOW_PS):
    """Random inputs, gaps, starts held while busy, input changes during and after sampling,
    and resets in the middle of a conversion. A conversion whose decisions would fall within
    the margin is drawn again, so every compared edge is predictable."""
    rng = random.Random(seed)
    plan = begin(period_ps)
    made = 0
    while made < conversions:
        trial = copy_plan(plan)
        before = len(trial.margins)
        gap = rng.choice((0, 0, 1, 2, 3))
        if gap:
            trial.idle(gap)
            trial.goals.add('start/idle-gap')
        elif trial.rows[-1]['done']:
            trial.goals.add('start/back-to-back')
        trial.convert(rng.uniform(*OUTSIDE_V),
                      sample_vin=rng.uniform(0, VREF_V) if rng.random() < 0.2 else None,
                      late_vin=rng.uniform(0, VREF_V) if rng.random() < 0.3 else None,
                      held_start=rng.random() < 0.2,
                      reset_at=rng.randrange(BITS) if rng.random() < 0.05 else None)
        if min(trial.margins[before:], default=math.inf) >= MARGIN_V:
            plan = trial
            made += 1
    plan.idle(2)
    return plan


def settling_plan(period_ps=FAST_PS, settled=False):
    """The mid-step input of every code at a clock too fast for the DAC to settle. A conversion
    is kept only when all its decisions are outside the margin in the settling solution, so the
    prediction is exact for what is compared. settled=True gives the expectation of a model that
    ignores settling, for the same inputs."""
    plan, reference = begin(period_ps, settled), begin(period_ps)
    kept = []
    for k in range(CODES):
        vin = (k + 0.5) * LSB_V
        trial, check = copy_plan(plan), copy_plan(reference)
        before = len(check.margins)
        code = check.convert(vin)
        if min(check.margins[before:]) >= MARGIN_V:
            trial.convert(vin)
            plan, reference = trial, check
            kept.append(dict(vin=vin, code=code, ideal=ideal_code(vin)))
    plan.idle(2)
    reference.idle(2)
    return plan, kept


def voltages(plan, time_s):
    """Held input and DAC output at time_s, from the planned segments (the first segment that
    ends at or after time_s, or the last one)."""
    ends = getattr(plan, '_ends', None)
    if ends is None or len(ends) != len(plan.segments):
        ends = plan._ends = [segment[1] for segment in plan.segments]
    if not ends:
        raise ValueError('no segment')
    begin_s, _, hold, dac, sample, code, vin = plan.segments[
        min(bisect.bisect_left(ends, time_s), len(ends) - 1)]
    span = time_s - begin_s
    if code is None:  # before the first edge: X pins hold the operating point
        return hold, dac
    if sample:
        hold = relax(hold, vin, span, TAU_HOLD_S)
    return hold, relax(dac, dac_target(code), span, TAU_DAC_S)


def decision_times(plan):
    """Times at which each compared answer was formed (rising edge minus the comparator delay)."""
    return [(index + 1.5) * plan.period_s - DELAY_S
            for index, row in enumerate(plan.rows) if row['compared']]
