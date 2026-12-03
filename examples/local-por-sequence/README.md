# Co-simulating power-up and power-on reset with SPICE and RTL

[日本語](README.ja.md)

Example to verify that reset is correctly asserted and deasserted when the power supply rises, dips momentarily, or is interrupted and restored. [Fixed-version ngspice](../../tools/ENVIRONMENT.md#ngspice-and-the-spice-co-simulation-example) simulates the power supply and detector. The RTL simulation takes the times at which the detector output changes. The RTL consists of a reset synchronizer and a small control circuit that manages the initialization sequence after reset deassertion.

The circuit element values, thresholds, and timings are fictional values determined for this tutorial. The detection circuit is an operational model expressed by equations for a resistive divider, RC network, and comparator; it does not use actual process transistors or a PDK. This does not represent the characteristics of actual reset ICs or power-supply monitoring circuits.

## Overall flow

```mermaid
flowchart LR
  P["Power supply waveform <br/> (piecewise linear + ripple)"] --> S["ngspice <br/> resistive divider, RC, comparator"]
  S --> E["Detector output transition times<br/>(event sequence)"]
  E --> A["Analog checks<br/>Thresholds, delay, and voltage dips"]
  E --> M["Python reference<br/>Expected values for each clock"]
  E --> R["RTL simulation<br/>Synchronizer and initialization control"]
  M --> R
  R --> D["Per-clock comparison and<br/>monitoring independent of the reference"]
```

Solve SPICE first, then pass the results to RTL. Unlike [RC voltage control example](../local-spice-cosim/README.md), this circuit has no feedback signal from the digital side to the analog side, so the two simulations do not need to advance in lockstep. Since the detection output is determined solely by the power supply waveform, solving it first yields the same result, and the RTL side can run with Icarus alone. This method cannot be used for digital circuits that control power (such as power switch control).

## Analog side: power supply and detection circuit

[`por.cir.in`](por.cir.in) is the circuit template.

- The power supply `vdd` is a piecewise-linear voltage source; only in the slow ramp scenario, a sinusoidal ripple (amplitude 30 mV, 20 kHz) is added in series.
- The resistor divider (`R1`, `R2`) halves the power supply, and the RC with `C1` delays the change at the divider node `vdiv`.
- The comparator is a smooth function with a gain of 2000 (1/V); it feeds its own output `det` back to the input to shift the threshold (hysteresis). The output passes through an RC of 1 kΩ and 1 nF (1 µs). It is assumed that the comparator's reference voltage is always correct, regardless of the power supply.
- Extract the time at which `det` crosses 0.5 as a change in the detection output `pwr_ok`. This assumes that an ideal buffer converts the signal to one of two logic values.

There are two configurations, pairing analog and digital values.

| Configuration | Time constant of the breakpoint | Threshold (`vdiv`, rising/falling edge) | Threshold at the power supply | Number of synchronizer stages | Number of wait clocks | Calibration timeout |
| --- | --- | --- | --- | --- | --- | --- |
| `tau10-sync2` | 10 µs | 0.80 / 0.70 V | 1.60 / 1.40 V | 2 | 4 | 8 clock cycles |
| `tau20-sync3` | 20 µs | 0.83 / 0.67 V | 1.66 / 1.34 V | 3 | 2 | 5 clock cycles |

The nominal power supply voltage is 1.8 V, and the clock frequency is 250 kHz (period 4 µs).

### Values determined by the analysis

[`model.py`](model.py) calculates the following quantities from the component values using equations and compares them with ngspice results. Let the division ratio be `k`, the time constant at the tap point be `τ`, the output time constant be `τo`, the rise/fall thresholds of `vdiv` be `Vr` and `Vf`, and the nominal power supply voltage be `V`.

| Quantity | Expression | `tau10-sync2` | `tau20-sync3` |
| --- | --- | --- | --- |
| Delay from a sharp rise to detection | At least `τ·ln(kV/(kV−Vr))` and at most that value plus `τo·ln2` | 21.97〜22.67 µs | 51.08〜51.77 µs |
| The boundary of the pulse width for a instantaneous drop of `Vd` to become a reset | `τ·ln((kV−kVd)/(Vf−kVd))` (if `kVd` is greater than or equal to `Vf`, it will not become a reset no matter how long) | 6.93 µs at 1.0 V | 17.11 µs at 1.0 V |
| The shortest reset pulse width | `τ·ln((kV−Vf)/(kV−Vr))` | 6.93 µs | 23.79 µs |

The lower bound of the delay is the time at which the divider point reaches the rising threshold. The comparator output passes through `τo` of RC, but when the output starts to rise, hysteresis lowers the threshold, making it faster than the simple RC delay of `τo·ln2`. The check therefore requires the measured value to lie between these two values.

The minimum reset pulse width is a critical property of this circuit. Once the detector output falls, it stays low until the voltage at the divider node rises from the falling threshold to the rising threshold. Therefore, even if the instantaneous drop is right at the boundary, the reset pulse will not become shorter than this width. Both configurations exceed one clock cycle (4 µs), so the pulse generated by the analog side always spans across a clock edge. Setting the hysteresis to zero removes this guarantee.

### Judgment and tolerance

| Verdict | Label | Allowable values and their rationale |
| --- | --- | --- |
| All required measurements are present and finite, and events start low and alternate. | `ANALOG_MEASURE` | No allowance |
| With slow ramp-up and ramp-down, exactly two events occur. | `ANALOG_CHATTER` | No tolerance. Do not switch repeatedly due to ripple. |
| The power supply must reach the rising threshold before the detection becomes "good". | `CROSS_EARLY` | 10 mV plus the ripple amplitude. Use the maximum supply voltage over the preceding `5τ` interval |
| At each event time, `vdiv` and the supply voltage match the applicable thresholds | `ANALOG_THRESHOLD` | The tolerance for `vdiv` is 5 mV: 1 mV for twice the reciprocal of comparator gain, up to 1 mV for slope times output delay, and the rest as margin. The power supply is 10 mV plus the ripple amplitude. |
| Hysteresis width (difference between rising and falling `vdiv`) | `ANALOG_HYSTERESIS` | 5 mV. The two threshold shifts occur in the same direction, so the width error is smaller than individual errors |
| The delay from a sharp rising edge falls within the range given above. | `ANALOG_DELAY` | 0.2 µs (twice the solver step) on both sides of the range, and 0.1 µs for the power supply rise |
| Reset pulse width is at least the minimum width | `ANALOG_PULSE` | 0.2 µs |
| Results for each instantaneous drop (reset or no reset) match the analysis classification | `ANALOG_BROWNOUT` | Widths within 0.5 µs from the boundary (add `τo·ln2` for the reset side) are not classified |
| Event times do not shift even when solver settings are changed | `ANALOG_SETTINGS` | 0.2 µs (twice the step size) |

The following measurements were taken locally on macOS. The last digit may vary by operating system. The verdict uses the tolerances given above.

| Quantity | `tau10-sync2` | `tau20-sync3` |
| --- | --- | --- |
| Delay from a sharp rising edge | 22.66 µs | 51.55 µs |
| `vdiv` (rising/falling) with a slow ramp | 0.7996 / 0.7003 V | 0.8293 / 0.6708 V |
| The power supply at that time (including ripple) | 1.619 / 1.379 V | 1.691 / 1.307 V |
| Reset pulse width during a transient sag event | 11.4, 73.8, 73.8 µs | 27.8, 153.0, 153.7 µs |
| Event timestamp variation when settings are changed (maximum) | 7 ns | 65 ns |

Solver settings are fixed at a maximum step of 0.1 µs, `reltol=1e-5`, and the Gear method (second order). To verify the settings, the instantaneous drop scenario is re-solved with the step halved and `reltol=1e-6` set with the trapezoidal method.

## Digital side: Synchronizer and initialization control

The RTL consists of three modules.

- [`por_reset_sync.sv`](rtl/por_reset_sync.sv): When `pwr_ok` goes low, it issues reset `rst_n` without waiting for the clock. After `pwr_ok` goes high, it counts `STAGES` clocks and then releases `rst_n` on the clock rising edge.
- [`por_init_ctrl.sv`](rtl/por_init_ctrl.sv): When the reset is released, it waits for `WAIT` clocks, captures the strap input `strap` once into `cfg` (`cfg_load`), and requests calibration (`cal_start`). If `cal_done` arrives within `CAL_TIMEOUT` clocks, enter `ready`. Otherwise enter `init_fail`. The selected state persists until the next reset. `por_flag` becomes 1 on every reset and becomes 0 only in `flag_clr` while the reset is deasserted.
- [`por_sequence.sv`](rtl/por_sequence.sv): Connect the above two.

The seven requirements to comply with are as follows.

| Requirement | Description |
| --- | --- |
| `POR-DETECT` | The detection circuit switches based on the designed power supply value, hysteresis, and delay, and does not switch repeatedly with a rippled slow ramp. |
| `POR-BROWNOUT` | An instantaneous drop either issues one reset with a width of at least the minimum or issues none, with the boundary determined by the RC at the split point. |
| `POR-RELEASE` | The reset is deasserted after the power supply reaches the rising threshold, at the clock rising edge, after a specified number of clocks. |
| `POR-REINIT` | When the detection output goes low, regardless of the state or pulse width, all registers immediately return to their reset values. |
| `POR-SEQUENCE` | It proceeds in the order of wait, strap capture, and timed calibration, and only then does `ready` become asserted. |
| `POR-FLAG` | `por_flag` rises on each reset and clears only on an erase request while reset is deasserted. |
| `POR-SOLVER` | The detection event must not depend on the solver's step size or integration method by more than two steps. |

"Avoiding an incomplete state during a momentary drop" is verified in two places. On the analog side, these are the pulse's minimum width and the classification of "resetting or not resetting" for each momentary drop. On the digital side, the testbench directly observes that 1 ns after the detection output falls, the output and internal registers (synchronizer stages, state, and counter) are all at their reset values.

### How to derive expected results

The per-clock expected values are generated by [`model.py`](model.py)'s `expect`. Instead of writing it as a circuit-like flip-flop or state transition, determine the interval using a time expression each time the detection output rises.

- The clock on which `rst_n` rises is the `STAGES`-th clock after the detection output rises. If the detection output has gone low by that clock, the reset is not released.
- The control circuit begins operating from the next clock. After `WAIT` clocks, `cfg_load` is visible, `cfg` is determined at the next clock, and `ready` becomes active at the first clock among the subsequent `CAL_TIMEOUT` clocks where `cal_done` was 1.
- All comparison points after the time the detection output went low are reset values.

The self-test includes a third implementation that models the same behavior clock by clock using flip-flops. It checks agreement with `expect` on every clock for manually specified pulse scenarios and 60 random event sequences.

### Testbench

[`por_tb.sv`](tb/por_tb.sv) inserts detection output events at their times (in ns), provides digital inputs clock by clock, and compares all outputs with the expected values 1900 ns after each clock rising edge. Events are not placed within 50 ns of a clock rising edge or a comparison point (closer ones are shifted 50 ns later). This is to ensure that the execution order of events at the same time does not affect the result. The clock phase varies by scenario.

It also includes monitoring without references.

| Label | Checks |
| --- | --- |
| `POR_STATE` | All outputs (`rst_n`, `cfg_load`, `cal_start`, `ready`, `init_fail`, `por_flag`, `cfg`) match the expected values every clock cycle. |
| `POR_UNKNOWN` | No X values are present in the outputs at the comparison points. |
| `POR_RELEASE` | `rst_n` rises at the clock rising edge, `STAGES` or more clocks after the detection output rises. |
| `POR_PARTIAL` | One nanosecond after the detection output falls, all outputs and internal registers are in their reset values. |
| `POR_ORDER` | `cfg_load` precedes `cal_start`, and `cal_start` and `cal_done` are established in the same clock cycle before `ready`. |

The testbench has no wait timeouts. Because it only reads the input lines per clock cycle and does not wait for the circuit response.

## Scenario

| Scenario | Power supply waveform | What to check |
| --- | --- | --- |
| `powerup` | Ramp up from 0 V to 1.8 V in 0.1 µs | Delay range, initial initialization, and clearing of `por_flag` |
| `slow-ramp` | Ramp up in 5 ms, hold for 1 ms, and ramp down in 5 ms. With ripple | Rise and fall thresholds, hysteresis width, and only two events |
| `brownout` | After ramping up, five instantaneous dips | The table below |
| `repower` | Drop to 0 V in 50 µs, hold for 200 µs, return in 50 µs, 3 times | Re-initialization on each re-entry, timeout, and recovery of `por_flag` |
| `dipmap` | Sag depths of 3 patterns (5 patterns for nightly) At sag depths reaching the falling threshold, 4 widths before and after the boundary 9 items in total (17 items for nightly) SPICE only | Consistent with analysis classification |
| `random-<seed>` | 6 sags with randomly selected depth and width, and random phase and input | Same judgment as above |
| `async-pulses` | Detection output written by hand without using SPICE | The table below, which includes short pulses not generated by the analog side |

The five instantaneous drops of `brownout` are as follows (widths are `tau10-sync2`/`tau20-sync3`).

| Instantaneous drop | Depth and width | Result |
| --- | --- | --- |
| Shallow | 1.5 V, 100 µs | Does not reach the falling-edge threshold, and nothing happens |
| Short | 1.0 V, 1.5 µs shorter than the boundary (5.43/15.61 µs) | Nothing happens |
| Shortest reset | 1.0 V, 2.5 µs longer than the boundary (9.43/19.61 µs) | One reset. Width is at least the minimum width |
| Long | 0.6 V, `6τ` | Reset once |
| During initialization | 0.6 V, `6τ`. Calculate the time so that the drop occurs during the calibration wait in recovery from the fourth event | Reset during calibration and restart from the beginning |

If the timing of the fifth event shifts outside calibration, the runner reports a broken scenario as an error rather than passing the case.

Digital inputs each time reset is deasserted are determined by the plan for each scenario Place `cal_done` at the first clock, the last clock of timeout (exactly), the next clock (timeout exceeded by one), during wait (ignored), and after timeout (ignored) Change the strap after capture (`cfg` does not change) `flag_clr` is placed on the clock cycle immediately before reset deassertion (ignored) and on the first clock cycle after deassertion.

`async-pulses` is a manually written scenario for the detection output. The analog side does not generate pulses shorter than one clock cycle due to hysteresis, but since the synchronizer requirement is "any width," verification is performed solely on the digital side. It includes 2 ns pulses, pulses crossing clock boundaries and those not crossing, two pulses within one period, pulses in each state of wait, capture, calibration, `ready`, and `init_fail`, and scenarios where the signal goes low again before reset deassertion.

### Goals

The target is 34, and both configurations reach all of them without random scenarios. The digital target is generated by the testbench from the circuit output. The analog target is assigned only to scenarios that pass the judgment.

| Requirement | Goals |
| --- | --- |
| `POR-DETECT` | `analog/step-delay`, `analog/rise-threshold`, `analog/fall-threshold`, `analog/hysteresis-width`, `analog/no-chatter` |
| `POR-BROWNOUT` | `brownout/ignored-shallow`, `brownout/ignored-short`, `brownout/reset-shortest`, `brownout/reset-long`, `brownout/reset-in-cal`, `analog/min-pulse`, `analog/boundary-map` |
| `POR-RELEASE` | `cross/good-after-supply`, `release/synchronous`, `release/aborted` |
| `POR-REINIT` | `reset/in-wait`, `reset/in-load`, `reset/in-cal`, `reset/in-ready`, `reset/in-fail`, `pulse/between-clocks`, `pulse/across-clock`, `repower/full-off` |
| `POR-SEQUENCE` | `init/ready`, `init/timeout`, `init/done-first-clock`, `init/done-last-clock`, `init/late-done-ignored`, `init/early-done-ignored`, `cfg/held` |
| `POR-FLAG` | `flag/cleared`, `flag/clear-in-reset-ignored`, `flag/set-again` |
| `POR-SOLVER` | `analog/solver-settings` |

## Errors and the checks that find them

### RTL mutations (9 types)

| ID | Fault | Scenario | Label |
| --- | --- | --- | --- |
| 1 | The synchronizer releases reset one cycle early | `powerup` | `POR_RELEASE` |
| 2 | `rst_n` passes the detection output directly (not synchronized to the clock) | `powerup` | `POR_RELEASE` |
| 3 | Clear the synchronizer stage only on a rising clock edge, preventing asynchronous reset | `brownout` | `POR_PARTIAL` |
| 4 | `por_flag` becomes 0 upon reset | `powerup` | `POR_STATE` |
| 5 | The wait is one cycle shorter | `powerup` | `POR_STATE` |
| 6 | Remember `cal_done` that arrives during the wait and skip calibration | `brownout` | `POR_ORDER` |
| 7 | The timeout is one cycle longer | `repower` | `POR_STATE` |
| 8 | Continue capturing straps during calibration | `brownout` | `POR_STATE` |
| 9 | No reset in `cfg` | `powerup` | `POR_UNKNOWN` |

For mutant 3, the analog pulse is always longer than a clock period. A rising clock edge therefore always samples the reset as asserted. Nevertheless, since no reset is asserted immediately after the detection output goes low, the check at 1 ns finds it. Per-clock comparison alone may not reveal issues depending on the comparison point location.

### Negative cases on the analog side (4 types)

Simulate the netlist with changed component values and check that the run fails with the expected label.

| Negative case | Values to modify | Scenario | Label |
| --- | --- | --- | --- |
| `no-hysteresis` | Set hysteresis to 0 | `slow-ramp` | `ANALOG_CHATTER` (8 events / 6 events) |
| `divider-early` | Multiply `R2` by 1.2 (becomes "good" at low supply voltage) | `slow-ramp` | `CROSS_EARLY` |
| `divider-late` | Multiply `R2` by 0.9 | `slow-ramp` | `ANALOG_THRESHOLD` |
| `slow-rc` | Multiply `C1` by 2 | `powerup` | `ANALOG_DELAY` |

### Handling when it fails to resolve

Run ngspice in a separate process for each scenario ([`solve.py`](solve.py)). If any of the following applies, the check fails. This outcome does not count as detecting a negative case either.

- Cannot load the circuit, analysis does not proceed to the final time, no solution, or the matrix is singular.
- Waveforms for required nodes (`vdd`, `vdiv`, `det`) are missing, lengths do not match, values are NaN or infinity, or time does not increase.
- No solver sample falls inside the measurement window.
- The time limit (`--timeout`) was exceeded.

It verifies that self-tests produce errors and leave no measurement result files for circuits with no solution (expressions requiring the output to be the negation of itself), circuits with two voltage sources connected in parallel, circuits with no detection nodes, circuits with syntax errors, windows with no points, zero step size, and a time limit of 0.01 seconds.

## Run the example

[Shared library of the fixed ngspice version](../../tools/ENVIRONMENT.md#ngspice-and-the-spice-co-simulation-example) and Icarus Verilog are used. Verilator is not used.

```sh
python3 examples/local-por-sequence/run.py \
  --ngspice-config artifacts/toolchains/ngspice/install/bin/lsi-ngspice-config \
  --out artifacts/por-smoke
python3 examples/local-por-sequence/run.py --profile nightly \
  --ngspice-config artifacts/toolchains/ngspice/install/bin/lsi-ngspice-config \
  --out artifacts/por-nightly
python3 -m unittest discover -s examples/local-por-sequence/tests
```

If `lsi-ngspice-config` is in the PATH, `--ngspice-config` can be omitted. Self-tests fail if this command and Icarus are not in the PATH (they are not skipped).

JUnit reports 57 smoke cases and 65 nightly cases. The breakdown per configuration is: 6 SPICE scenarios (8 nightly), 6 RTL scenarios (8), 1 solver setting, 4 analog negative cases, 9 RTL mutations, 1 target judgment, plus 2 tool verifications and 1 input change verification. For nightly, increase random scenarios to 3 seeds and set `dipmap` depth to 5 variations.

### Evidence

- `<configuration>/spice-<scenario>/`: solved netlist (`detector.cir`), measurement specification (`request.json`), measurement results (`measured.json`: event timestamps and power supply/divider node voltages at those timestamps), thinned waveforms (`waveform.csv`).
- `<configuration>/rtl-<scenario>/`: inputs and expected values (`vectors.txt`), detection output events (`events.txt`, in ns), logs, waveforms (`wave.vcd`).
- `coverage.json`, `summary.json`, `junit.xml`, `manifest.json` (input hash), `ngspice-source.json` (record of libraries used).

## Verification scope

- The detector is a behavioral model defined by equations. It assumes that the comparator reference voltage remains correct even during the power supply rise. Real circuits must keep both the voltage reference and the comparator operating at low supply voltage. This example does not model that behavior. Temperature, device variations, power supply output resistance, and load current are also not handled.
- Converting `det` to a two-state value at a threshold of 0.5 is an idealization. The width of the input buffer threshold and the shoot-through current in slowly changing inputs are not handled.
- In RTL simulation, the minimum pulse width of flip-flops, reset deassertion and clock timing relationships (recovery/removal), and metastability do not appear. The clearing of all registers by a 2 ns pulse of `async-pulses` is a verification of RTL behavior. The issue in actual cells where short pulses clear only some registers is within the scope of guaranteeing the minimum pulse width on the analog side and verifying it through timing analysis.
- There is no path from the digital side back to the analog side.
- The processing that separates events from the clock rising edge comparison point by 50 ns is to ensure that results do not depend on the simulator's execution order, and it does not verify what occurs within that 50 ns.
- The instantaneous drop is only a trapezoid that drops in 0.1 µs and returns in 0.1 µs. Widths within 0.5 µs from the boundary are not classified.
- The analysis formula is the one derived in this textbook. It has not been cross-checked with literature or the standard.
- The detection and miss results are for the scenes in this example.

## Verification record

On 2026-11-21, it was verified on macOS arm64 with Python 3.13, Icarus Verilog 14.0 development version, and the fixed version of ngspice 47 (shared library). This example has not been run on Linux or with kirimasim.

- smoke (seeds 17, 3, 99) and nightly (`--timeout 60`, seed 17) passed. JUnit has 57 and 65 tests. Execution time is approximately 7 seconds for smoke and approximately 8 seconds for nightly.
- All 26 self-tests passed in about 14 seconds. including one smoke execution).
- The 3 RTL modules produced 0 warnings with Verilator 5.052 `--lint-only --Wall` for 2 configurations and mutations 0 through 9. There are zero candidates for `tools/check_tb_races.py`.
- Separately from existing mutations, 14 small errors were introduced into a working copy of the RTL and subjected to smoke. The directed scenarios caught 12 faults in both configurations. The three synchronizer faults failed at `POR_RELEASE`, and the nine control-logic faults failed at `POR_STATE` or `POR_ORDER`. The 2 that remained passing had only one of the two counter-reset-to-zero operations removed when transitioning states, so no behavioral difference occurred because the other transition also resets the counter to zero.
- I introduced seven errors into the netlist values (increasing the threshold by 30 mV, increasing `R1` by 10%, setting the comparator gain to 1/40, multiplying the output RC by 20, halving the hysteresis, inverting the hysteresis sign, and decreasing `C1` by 10%). For each of the seven faults, at least one scenario failed in both configurations. In `tau10-sync2`, only the `powerup` delay check detects the fault that reduces `C1` by 10%.
