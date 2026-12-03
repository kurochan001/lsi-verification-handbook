# Single-axis closed-loop control with fixed-point PI, PWM, and an encoder

[日本語](README.ja.md)

This is a learning material that derives drive commands via PI control from the target position, drives a simple motor model with complementary PWM, and feeds back the position using a quadrature encoder. Connect the actual DUT PWM output to the plant in the testbench, and verify not only calculations but also tracking, timing relationships, stopping, and resuming.

Proceed from [Domain-specific guide](../../docs/method/robotics-verification.md) and [Individual PWM/encoder](../local-motion-io/README.md) to verification combining control periods and multiple circuits.

## Connections and timing relationships

```mermaid
flowchart TD
  accTitle: Single-axis closed loop driving the plant with actual PWM output
  accDescr: Periodically pass the difference between the target position and the encoder to the PI controller, and reflect the command in the PWM. The DUT's PWM drives the TB's simple motor, and A and B are generated from the motor position and returned to the DUT. Another Python model cross-checks all states and tracking. In error cases, drive is inhibited.
  TARGET["Target position"] --> E["Period sample, deviation"] --> PI["Fixed-point PI control<br/>Saturation<br/>Anti-windup"]
  PI --> PWM["Shadow settings applied at period boundaries<br/>Complementary PWM with dead time"] --> PLANT["Simple motor model in the testbench<br/>Updated by the actual DUT’s PWM output"]
  PLANT --> AB["A / B generation"] --> QEI["2-stage sample filter<br/>position, invalid transition"] --> E
  FAULT["Emergency stop, deadline, progress<br/>overspeed, reversal"] --> PWM
  REF["Python independent model<br/>following window conditions"] -. "Full-cycle comparison" .-> PI
  REF -. "Plant state also compared" .-> PLANT
```

| Configuration | PWM period, blank | Filter | Control cycle | PI operation latency | Upper limit of speed difference |
| --- | --- | --- | --- | --- | --- |
| p16-sample64 | 16-clock period, 2 clocks of dead time | 2 samples | 64 clock cycles | 3 clock cycles | 6 counts/control cycle |
| p24-sample96 | 24-clock period, 3 clocks of dead time | 3 samples | 96 clock cycles | 5 clock cycles | 8 counts/control period |

The entire system uses a single clock and synchronous active-low reset. Take the first sample SAMPLE clock cycles after the ARM edge. The deviation is calculated from the encoder position before the update at that edge. On the edge after done asserts, the controller writes the result to the PWM shadow register. The active register takes that value at the carrier period boundary. Samples, calculation completion, setting updates, and pin outputs are checked at separate time points.

## PI Numerical Specifications

Target and position are signed 16-bit, deviation is signed 17-bit, and integral state and intermediate calculations are signed 32-bit. Gain is fixed at Q4 for `Kp=8/16` and `Ki=1/16`. Ki is a coefficient per control update, not a gain expressed per second. Output upper limit U is PERIOD/2.

1. Set integral candidate to `I_candidate = clamp(I + e, −16U, +16U)`.
2. If the candidate output `(8e + I_candidate)/16` exceeds the upper limit and the deviation pushes in the same direction, cancel the integral update.
3. Recalculate the output using the adopted integral value and round to the nearest integer. Round exactly half in the direction away from zero.
4. Saturate the output to `−U〜+U` and set the PWM setting to `PERIOD/2 + output`.

For example, with PERIOD 16, deviation 12, and integral 0, the integral candidate is 12, the output 108/16=6.75 is rounded to 7, and the duty setting becomes 15. Verify separately that the integral does not continue to accumulate while saturated with a large deviation, and that the response when returning from saturation is correct.

`compute_hold` is an input that simulates a state where computational resources cannot advance. During hold, the remaining time is retained. If the operation is still busy at the next control period, it has missed its deadline. Cancel it even if it could have completed on that edge. If done was asserted by the preceding edge, the controller can apply the previous result and accept a new sample on the first edge of the next control period.

<a id="停止と再開"></a>

## Stop and resume

```mermaid
stateDiagram-v2
  accTitle: ARM, stop latch, and explicit resume
  accDescr: Operate with a normal ARM from OFF. Transition to FAULT due to emergency stop, invalid encoder, computation timeout, progress timeout, overspeed, or position wraparound. ack clears only the IRQ. Resume with an explicit ARM after the abnormal source is cleared, initially using a Neutral command. Disarm causes a normal stop.
  [*] --> OFF
  OFF --> RUN: ARM
  OFF --> FAULT: estop
  RUN --> OFF: disarm
  RUN --> FAULT: Abnormal
  FAULT --> FAULT: ack
  FAULT --> RUN: The error source is resolved and ARM is asserted
```

| Cause bit | Condition |
| --- | --- |
| bit 0 | estop. Stop and IRQ set take priority even in case of contention with ARM or ack |
| bit 1 | Invalid encoder transitions during operation |
| bit 2 | PI is still busy in the next control sample |
| bit 3 | The absolute value of the output command is 3 or more, and position step is not observed for 3×SAMPLE clocks |
| bit 4 | The position difference between control periods exceeds SPEED_LIMIT |
| bit 5 | Signed position counter wraparound during operation |

Hold the simultaneous causes using OR and notify the IRQ In error cases, suppress PWM and cancel the result during computation or before update with cancelled. `ack` clears the notification. The stopped operation does not restart. `disarm` is a normal stop, and unprocessed control jobs are similarly cancelled.

ARM is accepted only when stopped and there is no estop, invalid transition, or wrap notification; it releases the cause and IRQ and resumes. Discard the PI integral and the previous command, and return to neutral duty until a new result is available. The origin can be set only while stopped. If the operation coincides with ARM, use the new origin as the baseline for the velocity difference as well. Ignore home writing during operation.

Encoder counting continues even during OFF/FAULT. Upon resumption, the current position is re-established as the reference for the velocity difference. Cause determination follows the circuit's sampling instant and notification latency; it does not indicate a numerical value for the actual machine's stop time.

## Combined verification with the simplified plant

The model's position and speed are normalized integers obtained by multiplying the encoder units by 4096. It is not the motor constant in physical units.

```text
v[n+1] = trunc_zero((15*v[n] + 256*(hi[n]-lo[n]) - load[n]) / 16)
x[n+1] = x[n] + v[n+1]
```

The testbench uses the **Actual DUT hi/lo** and computes the A/B Gray-code states from the count obtained by dividing the pre-update position by 4096 and rounding down. It is not a configuration that applies the expected PWM to the TB's motor. In mechanical constraint, position is held and speed is set to 0; in sensor stop, the Plant continues moving while observations A and B are held, allowing the two to be distinguished.

In the Python reference, the value and rounding of PI are calculated using rational numbers, PWM is represented by time, and the encoder is represented by a Gray ring. The Plant is updated from the discrete equations of the specification. Not only the DUT internal state, but also the Plant position, speed, and A/B of the TB changed by the actual PWM are cross-checked for all cycles.

In the last four control cycles of the tracking case, in addition to model match, absence of anomalies, continued operation, position deviation within ±2 counts, and Plant deviation within ±3 counts are automatically determined. The actual measurement of this observation window is not treated as a stability proof for any actual motor or all inputs.

## Scenario and detection capability

| Scenario | Main confirmation items |
| --- | --- |
| tracking / reversal / load-step | Position following, forward/reverse rotation, and following window after load variation |
| saturation | Cancellation of integral update during saturation, and recovery after returning the target |
| estop-rearm | Concurrent estop and ARM/ack, staying stopped after ack, explicit restart, and a neutral command |
| encoder-invalid / encoder-stuck / mechanical-stall | Invalid transition, sensor stop, mechanical constraint. The latter two are detected as having no progress, without determining the cause |
| deadline / deadline-boundary | Cancellation due to arithmetic stop, and update of results that met the deadline |
| overspeed / overspeed-reverse / position-wrap | Speed exceedance due to external forces in both positive and negative directions, and detection of reversal from near the origin |
| arm-on-notice | Reject ARM on the edge that reports an invalid transition or counter wraparound, then accept it on a later edge. |
| saturation-boundary | Verify saturation with a deviation that causes the rounding result to be exactly U+1 or −U−1 |
| reset-pending / origin-arm | Cancellation by reset during a computation, simultaneous home-position and ARM updates, and suppression of home-position writes while running |
| random | A reproducible sequence of target values and loads, and the tracking window for each section |

[Requirements catalog](requirements.json) lists 5 requirements and 27 observation targets. Cross-check all control jobs against **Sample count = update count + cancellation count + reset cancellation count**, and verify that no arithmetic or PWM output remains at completion. `AXIS_PI` detects missing anti-windup logic. `AXIS_PWM` detects both PWM outputs being asserted together. `AXIS_STATE` detects the two remaining mutations, ignoring a missed deadline and giving ARM priority over estop.

```sh
python3 examples/local-motion-control/run.py --profile smoke --out artifacts/motion-axis-smoke
python3 examples/local-motion-control/run.py --profile nightly --out artifacts/motion-axis-nightly
```

Use Python 3, Icarus Verilog, and vvp. With 2 configurations, JUnit has 48 smoke tests and 52 nightly tests. Nightly increases the number of random seeds from 1 to 3 and the number of target and load intervals per seed from 2 to 6. Check the widths of the inputs and expected values, then sign-extend the signed values to 32 bits for comparison.

Saves source, configuration, seed, `vectors.txt`, `expected.hex` of all states, VCD, logs, comparison line counts, updates, cancellations, reset counts, and observation targets by configuration. See [Full execution](../../tools/REGRESSION.md) and [Additional records](../../PROVENANCE.md#robotics-20261101) for the plan and its evidence.

## Scope

The target is the learning combination of the RTL and the normalized simple Plant. PWM output inhibit and machine stationary are separate, and movement due to external force or inertia remains in the model. This example does not evaluate real motors, power supplies, gate drivers, brakes, sensor electrical characteristics, physical CDC behavior, or conformance to safety standards. Functional coverage uses the observation log method and is distinguished from the native covergroup DB, code coverage, and formal proofs for new circuits.
