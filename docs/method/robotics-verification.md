# Verifying robotics and motion control

[日本語](robotics-verification.ja.md)

Robotics verification connects correct sensor input, control computations, and outputs with cycle times, latency, when settings take effect, and the shutdown sequence. This guide takes you from [PWM/encoder standalone](../../examples/local-motion-io/README.md) to [Single-axis closed-loop control](../../examples/local-motion-control/README.md).

## 1. Connect with existing topics

```mermaid
flowchart TD
  accTitle: Verification flow progressing from sensor to control, output, and monitoring
  accDescr: Decode and synchronize sensor input, and perform periodic control using fixed-point arithmetic. Reflect output as PWM and feed back from the plant. Monitor anomalies, deadlines, and progress, verify contracts for output suppression and resumption. Correlate existing communication, DSP, image processing, and FDIR.
  S["SPI, I2C, encoders"] --> SAMPLE["Observation points and timestamps"] --> PI["Fixed-point, control period"]
  PI --> PWM["PWM, setting reflection, blanking"] --> PLANT["Plant, load"] --> S
  VISION["Image processing, feature quantities"] --> SAMPLE
  WATCH["Deadline, error, and progress monitoring"] --> PWM
  PI --> WATCH
  S --> WATCH
  WATCH --> REC["Stop hold, cause, and explicit restart"]
```

| Learning stages | Topic | Verification center |
| --- | --- | --- |
| Sensor communication | [SPI](../../examples/local-spi/README.md) / [I²C](../../examples/local-i2c/README.md) | Mode, response, data and time mapping, communication errors |
| Measurement I/O | [PWM and encoder](../../examples/local-motion-io/README.md) | Complementary output, dead time, atomic update, direction, noise, illegal transitions |
| Arithmetic | [Fixed-point DSP](../../examples/local-dsp/README.md) / closed-loop PI example | Sign, rounding, saturation, state, coefficients, and update timing |
| Visual | [Image processing domain](../../examples/README.md#image-processing) | Pixel position, boundaries, features, and result arrival time |
| Coupling | [Single-axis closed-loop control](../../examples/local-motion-control/README.md) | Tracking and reversal with the plant connected, applied load, period and latency |
| Monitoring and recovery | [Watchdog](../../examples/local-timer-watchdog/README.md) / [FDIR](../../examples/local-fdir/README.md) | Timeouts, cancellation, cause retention, and resumption conditions |

An example where QEI handles position, direction, and speed, and includes input filters is in [Microchip explanation](https://developerhelp.microchip.com/xwiki/bin/view/products/mcu-mpu/dspic/33a/hardware/peripherals/qei/). [ST timer description](https://wiki.st.com/stm32mpu/wiki/TIM_internal_peripheral) is useful for complementary PWM, dead time, break, etc., and [ST AN4277](https://www.st.com/content/st_com/en/technical-documents/an4277-how-to-use-pwm-shutdown-for-motor-control-and-digital-power-conversion-on-stm32-mcus-stmicroelectronics.html) is useful for the use of stop inputs. This material is not an implementation that reproduces the registers and all functions of those products.

## 2. Establish the timing contract first

| Point in time | Items defined separately |
| --- | --- |
| Sensor pins | Phase, polarity, minimum valid hold time, noise, and illegal simultaneous transitions |
| Sampling and decoding | Synchronization stages, filters, position and velocity counting, wrapping, and home position |
| Control samples | Update period, which position and target values to use, and simultaneous home position changes |
| Control operations | Sign, width, rounding, saturation, latency, stall, and cancel |
| Output settings | Acceptance to shadow, reflection of carry boundaries, and simultaneous writes at boundaries |
| Output pins | Actual pulses, dead time, and suppression by stop inputs |
| Plant | Which output time is used to update the state, model units, and limits |

Computation finishes before the result takes effect at the PWM pin. Input sampling and filtering also introduce delays. Verify within a closed loop including delays, and do not judge the correctness of the entire control based solely on the comparison of calculation results.

The example in this case uses a single clock. In systems with multiple clocks, timestamps, and potentially stale sensor data, specify the data value and capture time, when it becomes visible after synchronization, and how to handle missing, reordered, or expired data.

<a id="3-独立した演算期待値とプラント"></a>

## 3. Independent calculation expected values and plant

In numerical verification of controllers, explicitly specify the order of deviation, integration, gain, intermediate products, rounding, and saturation. Distinguish between merely being close to a floating-point value and matching the specified fixed-point bit sequence.

| Item | Handling in this example |
| --- | --- |
| Expected value of PI | Represent the Q4 gain as an exact rational, apply symmetric rounding to nearest, and clamp the output. |
| Anti-windup | Cancel the integral update that pushes further beyond the upper limit. Verify during saturation and after saturation release |
| Expected value of PWM | Create from the switching permission time and carrier boundary. Do not directly copy the blank counter |
| Expected value of the encoder | Determine direction from the adjacency relationship on the Gray ring |
| Plant | Normalized discrete model with fixed specifications Update the testbench state with the actual DUT PWM |
| Closed-loop determination | In addition to comparing all states, verify the deviation within the specified tracking window, continued operation, and absence of anomalies |

When the expected PWM is input to the testbench motor, errors in the DUT output do not propagate to the feedback Operate the plant with actual outputs and compare its state against other expected values.

The plant is an environment model for verification. Do not extend the tracking with simplified equations to a proof of stability including actual machine friction, resonance, backlash, current limits, delays, etc. Extend the model and tests to match physical characteristics and requirements.

## 4. Key coverage crosses and error conditions

Ensure combinations causing false actuation, timeout, and false restart are fixed cases according to [Selecting coverage crosses](cross-test-selection-walkthrough.md).

| Key cross | Conditions to verify |
| --- | --- |
| duty × reflection timing × dead time | 0 / middle / 100%, mid-cycle, boundary simultaneous, polarity change, narrow pulse |
| encoder × input interval × home position | forward/reverse direction, short transition, 2-bit transition, wraparound, simultaneous home and ARM, write during operation |
| deviation × integration × saturation | positive/negative, rounding tie, near upper limit, return target after saturation, reversal |
| calculation × control cycle | normal latency, hold, completion just before deadline, incomplete at deadline edge, cancellation of stale result |
| Stop × ARM × ack × update | Stop takes priority. Clearing the notification alone does not restart operation. An explicit resume discards the previous command. |
| Command × position change | No change during a stop command is normal. Lack of progress during a large command is detected by timeout |
| Target × load × closed loop | Step, forward/reverse, external force, load variation, and tracking window |
| reset × operation × output | Cancel pending jobs and reset the integrator, command, and output. |

There are multiple reasons why the encoder does not change: the machine is stationary, constrained, or there is an anomaly in the sensor or wiring. This example detects "no progress" at or above a certain command level, but does not uniquely determine the cause based on that alone. Diagnosis spanning terminals, mechanisms, and software will be planned separately.

<a id="5-停止の契約を具体化する"></a>

## 5. Specify the stop contract

In this example, both PWM outputs at 0 represent the logical state “do not drive.” It does not mean instantaneous machine stop; movement due to inertia or external forces remains in the plant. Select operations that meet the actual machine requirements, such as braking, torque cutoff, and position holding.

Observe each step separately, including stop detection, output-pin inhibition, calculation cancellation, the recorded cause and IRQ, acknowledgment, permission to resume, and the first command after restart. In this example, the controller remains stopped until an explicit ARM command and issues a neutral command until a fresh calculation result is available. The checker also rejects states where only the previous shadow setting is output again.

## 6. Automatic judgment and evidence

During normal execution, compare settings, states, pins, and plant across all cycles, and separately verify simultaneous output prohibition, dead time, tracking window, and acceptance, update, cancellation, and reset of control jobs. Check the widths of the inputs and expected values. Sign-extend signed values before comparing them.

The tests detect mutations that allow simultaneous outputs, break atomic updates, mishandle direction or invalid transitions, omit anti-windup, ignore a deadline or prioritize ARM over stop. Compilation failures, timeouts, and failures with an unrelated label do not count as detections. Mutation runs do not fill gaps in normal coverage.

Save hashes of source, input, and expected values; configuration and seed; all stimuli and all expected states; VCD; logs; number of control jobs; and follow-window judgments. Distinguish between functional coverage from observation logs, native covergroup DB, code coverage, and formal proofs. Link to [Overall regression](../../tools/REGRESSION.md), [Functional coverage](functional-coverage.md), and [Additional records](../../PROVENANCE.md#robotics-20261101).
