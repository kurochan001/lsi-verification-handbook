# Checking clock gating, switching, and odd-ratio division from output edge times

[日本語](README.ja.md)

Circuitry that stops, switches, or divides the clock consists of only a few lines of logic equations. Errors manifest as waveforms, not values. Simply ANDing the clock with its enable can produce a short pulse when the enable changes while the clock is high. It is undetermined whether the flip-flops using the output will erroneously operate or not operate due to those pulses. For three small circuits, the exercise measures the times at which output edges rise and fall. It uses pulse widths and edge counts to determine the verdict.

| Circuit | File | Misimplementation (mutation) |
| --- | --- | --- |
| Latch-type clock gating | [`clock_gate.sv`](rtl/clock_gate.sv) | Direct AND connection, latch polarity difference |
| Glitch-free clock switching | [`clock_switch.sv`](rtl/clock_switch.sv) | Simple multiplexer, switching without waiting for the other party to stop |
| Odd division with 50% duty cycle | [`odd_divider.sv`](rtl/odd_divider.sv) | Division using only the rising edge |

Positioning in low-power design is [Low-power design verification procedure](../../docs/method/low-power-verification.md), control combining clock stop and reset is [Example of clock stop and restart with reset](../local-clock-reset/README.md), the basis for the method measured from edge time is [PLL output measurement exercise](../local-pll-clock-quality/README.md).

## Measurement method

```mermaid
flowchart LR
  accTitle: From the input timing table to judgment by output edge times
  accDescr: The Python model creates a timing table for input changes at times not overlapping with clock edges, and an expected edge count counted from specification rules. The testbench drives the scheduled inputs and records the times of the rising and falling edges at the outputs of all three circuits. The testbench determines pulse widths from the outputs alone and cross-checks the number of edges against the expected values.
  M["model.py<br/>Input transition times<br/>Expected edge count"] --> V["vectors.txt<br/>Wait time, signal, value"]
  V --> T["Test bench<br/>Change input according to the schedule"]
  T --> D["Three circuits"]
  D --> E["Record output edges with $time<br/>wave.vcd.edges.csv"]
  E --> W["Width check<br/>Determine from output only"]
  E --> N["Edge count check<br/>Cross-check with expected value"]
  M --> N
```

- All clock edges occur at times that are multiples of 1000 ps. Inputs (enable, select, clock stop and resume, reset) always change at times at least 100 ps away from the grid. Since inputs and clocks do not change at the same time, results do not depend on simulator execution order. The model raises an error if it attempts to create a timing table for changing inputs on the grid.
- Width checks are performed by `always @(output)` recording `$time` triggered by output changes. Timing table values are not used.
- The number of edges is counted from the original clock edge times and [Specification rules](#specification), without tracing RTL registers.

There is one testbench [`clock_gating_tb.sv`](tb/clock_gating_tb.sv), which runs three circuits simultaneously. The gate and divider use a non-stop clock (period `PERIOD_A`), and the switching circuit uses two stoppable clocks (periods `PERIOD_A` and `PERIOD_B`).

<a id="仕様"></a>

## Specification

### Clock gating

- It consists of a latch that captures the enable only while the clock is Low, and an AND gate.
- The clock pulse is **If enable is high at that rising edge, the entire clock pulse passes through. If it is low, no pulse appears**. Even if the enable changes midway through the High period, the output pulse does not break, nor does it start midway.
- Therefore, the High width and Low width of the output are at least half a clock period.

| Time to change the enable | Correct circuit | Direct AND connection |
| --- | --- | --- |
| Set to 1 during the Low period | Passes from the next pulse | Same |
| Set to 0 during the High period | The output pulse passes through to the end | The pulse is cut off there. |
| Set to 1 immediately after the rising edge (100 ps later). | That pulse does not appear. It passes from the next one. | A pulse with a 100 ps gap appears. |
| Set to 1 immediately before the rising edge, and set to 0 immediately after the falling edge. | Only one pulse passes. | Same |

### Clock switching

- The inputs are two clocks `clk_a` and `clk_b`, selection `sel` (0 selects `clk_a`), and asynchronous reset `arst_n`. The outputs are `clk_out`, `active_a`, and `active_b`, which indicate which path is currently active.
- Each clock has an enable. The enable request is issued after the other enable goes to 0 (turn off first, then turn on). The request is captured on the rising edge of its own clock and reflected on the next falling edge. The gate opens and closes only while its own clock is Low.
- `active_a` and `active_b` never become 1 simultaneously.
- Both high and low output pulse widths must be at least the shorter of the two input-clock half-periods.
- If both clocks are running, the switch completes within a total of 1.5 cycles of the original clock plus 1.5 cycles of the new clock after changing `sel`. During switching, the output is Low.
- While the selected clock remains stable, the number of rising output edges equals the number of rising edges on that clock.

The handling of the stopped clock is determined as follows. It has no timeout or force paths.

| Scenario | Behavior |
| --- | --- |
| The switching destination is stopped. | The original clock is disconnected, and the output remains Low. Both `active_a` and `active_b` are 0. Once the target clock starts running, switchover finishes within 1.5 periods of that clock. |
| The current clock is stopped. | The original clock enable cannot be deasserted without a clock edge. The switch is not completed, `active` remains as is, and no edge is output. |
| Recovery from the above state. | Setting `arst_n` to 0 causes both enables to become 0. Upon release, the clock selected by `sel` becomes valid within 1.5 cycles. |

If the clock is stopped at High, the output remains High. The output returns to 0 upon reset. Exclude this reset edge from the width check. If a reset is asserted while the clock is running, the pulse is cut off. This textbook does not use that method.

### Odd division

- Divide by `DIV` (an odd number of 3 or greater). A rising-edge counter generates a signal that stays high for `DIV/2` clock periods, rounded down. OR that signal with a copy delayed by half a clock period.
- The output period spans `DIV` input periods. Its high and low phases each last `DIV/2` input periods. It is assumed that the input duty cycle is 50%.
- After releasing the reset, the output rises on the first rising edge, and then rises every `DIV` cycles.

## What to verify

[Requirements catalog](requirements.json) lists 4 requirements and 13 targets.

| Requirement | Description | Goals |
| --- | --- | --- |
| `CG-GATE` | The pulse either passes completely or does not appear at all. | No edges during pass or stop, no change in the High period, no change in the Low period. |
| `CG-SWITCH` | No short pulses are generated during bidirectional switching, and the two signals do not become active simultaneously. | a→b, b→a, and selection changes while the output is High. |
| `CG-STOPPED` | Handling of the stopped clock and recovery by reset. | Stopping the clock the circuit is switching to, stopping the currently selected clock, recovery after reset, and releasing reset with `clk_b` still selected |
| `CG-DIVIDER` | Period and duty cycle | Duty cycle measurement, resumption from reset during a pulse |

The test labels are as follows:

| Label | Checks | Source of expected values |
| --- | --- | --- |
| `CG_SHORT_HIGH` and `CG_SHORT_LOW` | Gate output width is at least half a period | Output edge times only |
| `CG_OFF_EDGE` | When the gate output rises, the enable is 1 | Output edges and input |
| `CG_EDGES` | Cumulative count of rising edges at the gate output | Value counted from the enable at the rising edge |
| `CS_SHORT_HIGH` and `CS_SHORT_LOW` | The width of the switching output is at least half the shorter period | Output edge times only |
| `CS_OVERLAP` | `active_a` and `active_b` do not become 1 simultaneously | Output only |
| `CS_ACTIVE` | At the deadline time, the scheduled clock is active (in a stopped state, it has not switched as scheduled) | Specification deadline |
| `CS_EDGES` | Number of rising edges in the settled interval | Number of rising edges of the selected clock within the interval |
| `DIV_PERIOD` and `DIV_DUTY` | Period of `DIV` cycles, with High width and Low width of `DIV/2` cycles | Output edge times only |
| `DIV_EDGES` | Number of rising edges from reset deassertion | Value obtained by dividing the number of input rising edges by `DIV` and rounding up |
| `CK_X` | Output is not X at the time of the check and at each edge | － |

The fixed scenario consists of 83 lines and achieves 13 targets on its own. The gate includes cases where the enable is changed 100 ps before and after the rising edge, and 100 ps before and after the falling edge. Switching is performed in both cases where the clock stops at Low and where it stops at High, including bidirectional switching, stopping at the switching destination, stopping the current clock, and recovery by reset. Finally, with both clocks running and `clk_b` still selected, assert and then release reset. Apply reset while `clk_b` is Low, release it while `clk_a` is High, and verify that `clk_a` is not valid 300 ps after the falling edge of `clk_a`. Add random stimulus to scenarios involving enable changes, switching, and stopping, as well as divider inspection and reset, at times chosen by random numbers.

At the end, cross-check the number of lines, the number of pulses in the gate output, the number of closed measurement intervals, and the number of pulses in the divided output against the model values (`COUNT`).

### Intentional misimplementation

| ID | Faulty implementation | Detection label | The time and content detected in the first configuration |
| --- | --- | --- | --- |
| 1 | Simply ANDing the enable with the clock | `CG_SHORT_HIGH` | 96.5 ns. Set the enable to 0 1.5 ns after the rising edge, producing a 1.5 ns pulse |
| 2 | The latch is transparent while the clock is High | `CG_SHORT_HIGH` | Same time. Changes in the enable signal during High are passed directly to the output |
| 3 | Multiplexer of `sel ? clk_b : clk_a` | `CS_SHORT_HIGH` | 116.5 ns. Change `sel` 1.5 ns after the rising edge of `clk_a`, switching to `clk_b` at Low |
| 4 | Issue a request without waiting for the other party's enable to go low | `CS_OVERLAP` | 126 ns. `clk_b` becomes valid before `clk_a` is removed |
| 5 | Use only the rising edge for frequency division | `DIV_DUTY` | 45 ns. The High width is one cycle, not 1.5 cycles |

To reliably detect mutations 3 and 4, the model determines the first transition of the fixed scenario by searching for the time Sample 1.5 ns after the rising edge of `clk_a`, while `clk_b` is low. A circuit that did not wait for its peer would already have asserted `clk_b`. This condition is verified in the self-test. Mutation 4 passes because overlap does not occur depending on the phase of the two clocks. The sequence of turning off first and then on cannot be checked without selecting a specific time.

Mutations 1 and 2 are detected with the same label. Even if the latch polarity is inverted, changes in the enable signal during the High period appear at the output, just like with direct AND connection.

## Run the example

Python 3 and Icarus Verilog (`iverilog`, `vvp`) are required. Run from the repository root.

```sh
python3 examples/local-clock-gating/run.py --out artifacts/clock-gating
python3 examples/local-clock-gating/run.py --profile nightly --out artifacts/clock-gating-nightly
python3 examples/local-clock-gating/run.py --configuration a10-b14-div3 --seed 42 --iterations 100 --out artifacts/clock-gating-seed42
python3 -m unittest discover -s examples/local-clock-gating/tests -v
```

Use [Shared procedure](../local-common/README.md). There are two configurations.

| Configuration | `PERIOD_A` | `PERIOD_B` | `DIV` |
| --- | --- | --- | --- |
| `a10-b14-div3` | 10 ns | 14 ns | 3 |
| `a16-b10-div5` | 16 ns | 10 ns | 5 |

smoke consists of a fixed scenario and 24 random operations × 1 seed. nightly consists of 160 operations × 3 seeds. There are 5 types of mutations, so `--demo-bug` takes values from 1 to 5. JUnit reports 16 smoke cases and 20 nightly cases. There are 12 self-tests.

## Evidence

In addition to the evidence of common procedures (`manifest.json`, `builds.json`, per-case `vectors.txt`, `simulation.log`, `wave.vcd`, `result.json`, `coverage.json`, `summary.json`, `junit.xml`), `wave.vcd.edges.csv` is left in each case's directory. For all edges of the three outputs, it records time (ps), signal name, and value. Each row of `vectors.txt` gives the delay from the preceding row (ps), the signal number, and the value, all in hexadecimal. The signal numbers are in `SIGNALS` of [`model.py`](model.py).

## Scope and exclusions

On 2026-11-20, with Python 3.14 on macOS arm64 and the Icarus Verilog 14.0 development version, 2 configurations passed: 16 smoke tests, 20 nightly tests, 12 targets, 5 detected mutations, and 12 self-tests. Five executions of 400 operations with different seeds also passed. Verilator 5.052 `--lint-only -Wall` produces zero warnings for the default configurations of the three circuits. We also confirmed that Yosys 0.70 in the YoWASP version can load the three circuits. We ran the same vectors with Verilator (`--timing`) and verified in one case that the count of normal cases and the mutation detection labels for 5 mutations matched Icarus, but this is not included in regression. This example has not been run on Linux.

Gaps in tests identified during a review of the entire repository on 2026-11-21 were filled. Reset release was exercised only when recovering from a stopped clock. A mutant that changed the reset value of the `clk_a` request to 1 passed the fixed scenarios and smoke tests, although the nightly random tests detected it. Adding reset deassertion with `clk_b` selected, the subsequent observation (`CHECK_RELEASE`), and target `switch/release-on-b` resulted in the fixed scenario having 83 lines and 13 targets. Injecting this error into the copied RTL causes the 2-configuration fixed scenario to fail with `CS_ACTIVE`. The number of JUnit and self-test cases remains unchanged.

The following items are outside the scope of this exercise.

- This is RTL operation with no delay. The model omits the delay from the latch to the AND gate and differences in routing delay between clock and enable. In actual circuits, use dedicated clock gate cells (ICG) from the cell library and verify with STA clock gating checks (enable setup and hold).
- It does not have a test enable that opens the gate during scan testing. It does not cover automatic clock gate insertion by synthesis tools.
- The two-stage capture (rising and falling edges) of the switching circuit is not evaluated as a synchronizer to contain metastability of asynchronous signals. Inputs must be changed at least 100 ps away from the clock edge. The number of synchronizer stages, mean time between failures, and reset deassertion recovery and removal are out of scope.
- Use a reset to switch from a stopped clock. [Example of PLL recovery](../local-pll-recovery/README.md) covers circuitry that detects a stopped clock and switches clocks automatically.
- Odd division assumes a 50% input duty cycle. Does not handle input duty cycle deviation, jitter, dynamic changes in division ratio, or even division.
- Does not handle definitions in static timing analysis (STA) for clocks created by gating, switching, or division (generated clocks), clock trees, or power consumption measurements.
- Width checks examine only scenarios where the given timing table was passed. Not a proof for all phases.

## Primary sources

- IEEE Std 1800-2023: `always_latch` (9.2.2.3) and the fact that the execution order of events at the same time is unspecified (Chapter 4). The text of the standard is not reproduced here. Designs that skew inputs relative to the clock edge do not rely on this execution order.
- [OpenTitan basic components](https://opentitan.org/book/hw/ip/prim/index.html): Public examples that extract clock gates and clock multiplexers as technology-specific dedicated components. The RTL in this material was newly written and is not reprinted.
- [Section 8 of the verification gap review](../../docs/method/verification-gap-review.md#8-low-power-and-power-state-transitions): The planned position of clock-stop verification.
