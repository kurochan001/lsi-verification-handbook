# Motion control I/O with complementary PWM and a quadrature encoder

[日本語](README.ja.md)

This is a unit test that verifies the complementary PWM period boundary and dead time, and the quadrature encoder count with filtering. Proceed from [Robotics motion control procedure](../../docs/method/robotics-verification.md) to [Fixed-point PI closed-loop example](../local-motion-control/README.md).

## Configuration and boundary to verify

```mermaid
flowchart LR
  accTitle: Unit verification of PWM output timing and encoder input
  accDescr: The PWM saves settings to the shadow register and reflects them at the period boundary. Insert dead time when switching complementary outputs, and suppress both with stop. The encoder samples A and B through two stages, filters them for stability, and uses the sequence to determine direction and update the position count.
  W["Duty configuration"] --> S["Shadow configuration"] --> B["Takes effect at the period boundary"] --> D["Dead time"] --> PWM["hi / lo"]
  STOP["stop"] --> PWM
  AB["A / B"] --> SYNC["Two-stage sampling"] --> FILTER["Stability filter"] --> GRAY["Decoding of Gray-code transitions"]
  GRAY --> POS["Position, step, wrap"]
  GRAY --> ERR["Notification and counting of invalid transitions"]
```

| Configuration | PWM period | Dead time | Number of consecutive filter samples |
| --- | --- | --- | --- |
| p16-dead2-filter2 | 16 clock cycles | 2 clock cycles | 2 |
| p24-dead3-filter3 | 24 clock cycles | 3 clock cycles | 3 |

This example is interpreted as bipolar PWM, with 50% as the Neutral command and both 0 as invalid output. The two RTLs are verified in the same testbench as independent components. The motor is coupled via [Closed-loop example](../local-motion-control/README.md). All registers are initialized with a synchronous active-low reset.

## PWM specifications

| Item | Contract |
| --- | --- |
| 32-bit duty input | 0 to PERIOD are valid. 0 is the low side, PERIOD is the high side, and PERIOD/2 is a command for equal positive and negative times. |
| Shadow update | Accepted by `load`. Out-of-range values notify `config_error` and maintain the original value. |
| Update active. | Only at the start and period boundaries. A valid load simultaneous with a boundary reflects the new value at that boundary. |
| Complementary output. | Do not set hi and lo to 1 simultaneously. Represents an abstract bridge control state of forward drive and reverse drive here. |
| Dead time | At startup and whenever the polarity changes, keep both outputs low for at least DEAD clock cycles. |
| Short pulses | If the scheduled polarity changes during a blank period, re-blank. Narrow pulses may disappear. |
| stop / disable | Both signals 0. Resumption after stop release also inserts a blank period. Not a signal that guarantees physical braking or stopping. |

Since `stop` and reset are also connected to the output logic gate, they suppress the terminal logic value without waiting for a clock edge. Internal states are initialized and stopped at edges. Do not treat this as verified from RTL logic checks through to actual circuit propagation delays, gate drivers, and simultaneous conduction of MOSFETs.

Dead time affects output pulse width and average drive. Consider nominal duty and actual hi/lo active times separately.

## Encoder specifications

Forward follows `00 → 01 → 11 → 10 → 00` and reverse follows the opposite sequence. Each valid transition changes the count by one in the corresponding direction. Fix the direction definition to the target specification along with wiring and polarity.

| Item | Contract |
| --- | --- |
| Input | Sample `{a,b}` in two stages and adopt it after the same value continues for FILTER cycles. |
| Short change | Changes that do not meet the adoption conditions are not reflected in the position |
| Normal transition | Adjacent state where only 1 bit changes Change the signed 16-bit position by ±1 and notify the step |
| Invalid transition | Simultaneous 2-bit change Keep the position unchanged and notify invalid and the cumulative count Use the observed state as the new reference |
| Wraparound | After +32767 comes −32768; before −32768 is +32767. Notify wrapped |
| Origin setting | Set the position to origin using origin_en, prioritizing over the count of that edge. Use the updated filter state as the reference |
| reset | Reset pipeline, position, notification, and count to 0 |

Two-stage sampling and stability filters are models of digital operation. They do not substitute for metastability or CDC physical evaluation. If the input is too fast, transitions may be missed; therefore, the corresponding input interval and clock requirements are defined separately.

## Verification and execution

The Python PWM model generates expected values based on the switching-allowed time, and the encoder model generates expected values based on the distance on the Gray state ring. Do not directly copy the RTL blank counter or case table. Compare outputs, configuration, internal state, counts, and notifications on every cycle. An independent checker verifies mutual exclusion at the pins and the dead time between polarity changes.

[Requirements catalog](requirements.json) lists 4 requirements and 16 observation targets. Fixed cases cover 0%, 100%, and intermediate duty cycles, delayed application of settings and updates coinciding with a boundary, invalid settings, stop, forward and reverse rotation, short noise pulses, invalid transitions, homing, setting the origin on an accepted edge, wraparound in both directions, and reset. Random sequences supplement them.

Of the five mutations, `IO_OVERLAP` detects simultaneous outputs, `IO_ENCODER` catches wrong direction or invalid-transition reporting, and `IO_PWM` catches configuration taking effect midperiod or missing dead time. Observation of mutation cases does not fill gaps in normal case coverage.

```sh
python3 examples/local-motion-io/run.py --profile smoke --out artifacts/motion-io-smoke
python3 examples/local-motion-io/run.py --profile nightly --out artifacts/motion-io-nightly
```

Use Python 3, Icarus Verilog, and vvp. With two configurations, JUnit has 28 smoke tests and 32 nightly tests. Nightly increases the number of random seeds from 1 to 3 and the number of additional intervals per seed from 32 to 96.

Save hashes of generated inputs and expected values, `vectors.txt`, `expected.hex`, VCD, logs, line counts, transitions, invalid transitions, wraps, rejected settings, and reset counts. Sign-extend signed values to 32 bits for comparison to prevent apparent matches due to truncation of expected values. Distinguish functional coverage from the observation log from native covergroup DB, code coverage, and formal proofs. See also [Additional records](../../PROVENANCE.md#robotics-20261101).
