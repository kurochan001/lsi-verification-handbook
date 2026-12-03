# Finding faults missed by STA using gate-level timing simulation

[日本語](README.ja.md)

Static timing analysis (STA) assumes that the given constraints are correct. If the specification of multi-cycle paths or false paths does not match the actual behavior of the circuit, STA will not report violations. An ideal clock model also omits clock propagation delay. In this material, the same testbench is executed with three targets: RTL, a netlist without delays, and a netlist with SDF delays. Exercise three kinds of faults for which STA and both zero-delay runs pass, but the run with SDF fails.

An example of detecting a logic mismatch without delays is [Post-synthesis netlist simulation](../local-gate-sim/README.md). The pronunciation of STA is handled in [OpenSTA example](../local-sta/README.md).

## The three perspectives and the files connecting them

```mermaid
flowchart LR
  accTitle: Run the same testbench with the RTL, the netlist without delays, and the netlist with SDF.
  accDescr: Synthesize the RTL into textbook cells using Yosys. OpenSTA reads the netlist and constraints, measures the parameters that determine the period, performs timing analysis, and outputs the SDF file. Icarus Verilog runs the same testbench with the RTL, the netlist without delays, and the netlist with SDF delays and check limits.
  R["mc_scale.sv"] --> Y["Synthesize with Yosys<br/>Map to the example’s cells"]
  L["teaching.lib"] --> Y
  Y --> N["netlist.v"]
  N --> S["OpenSTA<br/>Analyze timing under the specified constraints"]
  C["constraints.tcl"] --> S
  S --> D["design.sdf<br/>Delays and timing-check limits"]
  R --> A["RTL execution"]
  N --> G["Execution without delay"]
  N --> T["Execution with SDF"]
  D --> T
  A --> J["Judgment with the same test label"]
  G --> J
  T --> J
```

| Viewpoint | Configuration name | Visibility |
| --- | --- | --- |
| RTL | `rtl` | Logic as specified |
| Delay-free netlist | `gate` | Post-synthesis logic. No delay and no timing check |
| Netlist with SDF | `sdf` | Cell delay, setup and hold checks |

There is one testbench [`mc_tb.sv`](tb/mc_tb.sv), switched by the `GATE` parameter. Cycle count is not tracked. Start the operation and cross-check the result when `done` arrives. Without delay, the test cannot detect an error that changes how many cycles elapse before the result is available.

## Circuit under test

[`mc_scale.sv`](rtl/mc_scale.sv) multiplies two 6-bit values, and if `cfg` is 1, doubles the product. Since the multiplication logic does not fit in one cycle, the result register captures on the edge two cycles after the input register. This is a multi-cycle path.

| Edge | 0 | 1 | 2 | 3 |
| --- | --- | --- | --- | --- |
| Behavior | Accepts `start` and captures `a`, `b`, and `cfg` | Wait | Capture the result | Assert `done` for one cycle |

The control register resets to 0 with a synchronous reset. The data register is not reset and remains X until the first capture.

## Synthesis and Cell Library

[`teaching.lib`](cells/teaching.lib) is a fictional library for teaching purposes. Delay is a single constant per cell and does not depend on input slew or load. These are not values from an actual manufacturing process.

| Cell | Delay, etc. (ns) |
| --- | --- |
| `INV`, `NAND2`, `NOR2`, `XOR2`, `BUF` | 0.08, 0.10, 0.12, 0.18, 0.10 |
| `DFF` and `DFFE` (with enable) | Clock-to-output delay 0.30, setup time 0.20, hold time 0.10 |
| `CKDLY` | 0.25. Not used in synthesis; mutation 3 drives the clock |

[`run.py`](run.py) is synthesized using the following Yosys scripts for each mutation.

```text
read_liberty -lib cells.lib
read_verilog -sv mc_scale.sv
chparam -set MUTATION <number> mc_scale
synth -top mc_scale -flatten
dfflegalize -cell $_DFF_P_ x -cell $_DFFE_PP_ x
dfflibmap -liberty cells.lib
abc -liberty cells.lib
opt_clean
stat
write_verilog -noattr -noexpr mapped.v
```

The netlist for mutation 0 has 325 cells, including 30 flip-flops (26 of which have enables). The runner renames each flip-flop by its output net name (`a_q[3]` outputs as `a_q_3_reg`). This allows registers to be referenced by name in constraints and SDF.

The result register uses flip-flops with enables because the multiplier output can change on either side of edge 1. While the enable is 0, changes at the data input are not captured.

## How to Determine STA and Period

The delay in synthesis results may vary depending on the Yosys version. Therefore, the period is not fixed but determined from OpenSTA measurements. [`probe.tcl`](sta/probe.tcl) measures "delay + setup time" for each path type.

| Type | Local values (ns) | Conditions for the period |
| --- | --- | --- |
| From input register to result register (multi-cycle) | 3.28 | Fits within 2 cycles |
| Other inter-register and output | 0.90 | Fits within one cycle |
| From the input port | 0.52 | Fits within half a cycle (input changes on the falling edge) |

The runner selects the shortest period that satisfies the three conditions with a 0.1 ns margin, in 0.05 ns increments. It is 1.75 ns here. If the multiplication fits within one cycle, the premise of this material is violated, so it becomes an error.

[`constraints.tcl`](sta/constraints.tcl) is a constraint. Specify a multi-cycle path from the input register to the result register with setup 2 and hold 1. Treat the clock as ideal. [`check.tcl`](sta/check.tcl) outputs the worst-case setup and hold slack and writes the SDF file.

## Timing check with Icarus Verilog

Icarus Verilog 14 reflects the SDF path delay (`IOPATH`) to the `specify` path. Compilation requires `-gspecify -ginterconnect -Tmax`. Without `-Tmax`, Icarus applies no delays from an SDF that specifies only minimum and maximum values.

On the other hand, it does not support timing checks such as `$setup` and `$hold`. It skips SDF `TIMINGCHECK` entries and issues a warning. The flip-flops in [Cell model](cells/cells.v) therefore check their own data inputs.

- If the data transition is closer than `TSETUP` before the clock edge, or closer than `THOLD` after it, the output is set to X and a `TIMING` row is displayed. This follows the same concept as library model notifys.
- The `TSETUP` and `THOLD` values are read by the runner from the SDF `TIMINGCHECK` and set for each flip-flop via the `defparam` of the `mc_timing` module. If the SDF does not cover all flip-flops, it is treated as an error.
- Flip-flops with an enable check their data input only when the enable is 1. Performs conditional checks against actual library conditions.

`mc_timing` has both a period and a time at which `cfg` changes. `rtl` and `gate` have a period of 10 ns, with no delay and no limits.

## Three errors that pass STA but fail only with SDF

| ID | Fault | Reasons why STA passes | Detection with SDF | STA with correct constraints | Prior clues |
| --- | --- | --- | --- | --- | --- |
| 1 | RTL was changed to capture results at edge 1, but the multi-cycle path specification was left in place | Analyze over two cycles as specified | `MC_DATA` (result register violation, incorrect product) | Setup violation (slack -1.55 ns) | Match exception specification with RTL enable |
| 2 | Declared a false path by treating `cfg` as a static configuration input despite its late arrival | Do not analyze the path from `cfg` | `MC_DATA` (`cfg_q_reg` setup violation, result is X) | Setup violation (-0.10 ns) | One endpoint without constraints in `check_setup` |
| 3 | The clock of the flip-flop in `done` had a delay cell inserted, but the clock was analyzed as ideal | Ignoring the delay of the clock path | `MC_X` (hold violation of `done_reg`) | Hold violation (-0.05 ns) | Analysis in `set_propagated_clock` |

- **Mutation 1** is an RTL mutation. In testbenches that do not count cycles, the test passes even if the result appears one cycle early. With SDF, the result is incorrect or X for most operations because the value is captured before the multiplication completes.
- **Mutation 2** does not modify the RTL. What changes are the arrival time and constraints of `cfg`. The testbench changes `cfg` to arrive at the flip-flop 0.1 ns before the start cycle edge. Without delay, it arrives before the edge and is captured correctly.
- **Mutation 3** is a clock delay cell. The change in `fire` arrives 0.05 ns after the delayed clock edge. The path delay alone does not change the result; the hold check is required to detect it. The self-test verifies that mutation 3 passes if the limit value is not set.

The runner executes STA twice for each mutation. It requires both passing under the given constraints and detecting table violations under constraints that correctly represent the mutation.

## Directed scenarios and goals

The fixed scenario starts 13 operations after reset (one is aborted by reset). It includes values containing 0 or 1, maximum values, changes to `cfg` in the start cycle, changes to `cfg` during wait, consecutive starts, and resets during operations. The random stimulus varies values, `cfg`, and intervals, and occasionally applies reset.

[Requirements catalog](requirements.json) lists 4 requirements and 10 targets. Any of the three configurations reaches 10 goals with fixed scenarios alone. In a normal run with SDF, having zero timing violations is also counted (`COUNT timing_violations=0`).

## Run the example

Yosys and OpenSTA are required. Yosys is the fixed version of [Shared formal verification procedure](../local-formal-common/README.md), and OpenSTA is the same as [STA example](../local-sta/README.md). `--yosys` and `--sta` can specify locations.

```sh
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-gate-timing/run.py --out artifacts/gate-timing
python3 examples/local-gate-timing/run.py --profile nightly --out artifacts/gate-timing-nightly
python3 -m unittest discover -s examples/local-gate-timing/tests -v
```

Use [Shared procedure](../local-common/README.md), with configurations `rtl`, `gate`, and `sdf`. The `build_sources` hook generates the netlist, SDF, and `mc_timing`. The `iverilog_options` hook passes delay options only to `sdf`. For each `sdf-m<number>`, leave the synthesis log, netlist, STA script and log, `design.sdf`, and `timing.json` recording measurements and periods. Record the same measurements in `builds.json` as well. JUnit reports 18 smoke cases and 24 nightly cases. There are 18 self-tests.

## Verification scope

On 2026-11-20, with Python 3.14 on macOS arm64, Icarus Verilog 14.0 development version, YoWASP version Yosys 0.70, and OpenSTA 3.1.0, 3 configurations of smoke/nightly, 10 targets, passing 3 mutations without delays, detecting 3 mutations with SDF, and 18 self-tests succeeded. This example has not been run on Linux.

The following items are outside the scope of this exercise.

- Delays are constants of a fictional library. Wire delays are 0, and neither placement and routing results nor actual cell libraries are used.
- There is one corner. Hold checks separating minimum and maximum delays are not performed.
- Timing checks are performed by the cell models in this example. Actual library models use simulator timing checks such as `$setup` and `$hold`, or timing notifiers. This example uses a different implementation. Values after violations are either 0 or 1 in actual hardware; X indicates 'unknown'.
- Delay-aware simulation only observes paths through which the given stimulus passed. It does not replace STA. To thoroughly verify exception specifications, one can use assertions or formal verification to check specification prerequisites (such as enable intervals).
- It does not handle scan-inserted netlists, power control, or multiple clocks.
