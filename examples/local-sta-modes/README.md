# Running STA separately for each mode and corner

[日本語](README.ja.md)

Static timing analysis (STA) examines only one operating mode and one delay condition (corner) per analysis. Functional mode and scan mode have different active paths and clock periods. The checks that become stricter are reversed between slow and fast conditions. This tutorial runs a small netlist with scan chains through OpenSTA across four combinations of two modes and two corners. It then verifies what occurs when constraints mix modes, a mode is fixed incorrectly, only one corner is checked, or false paths are applied in only one direction.

How to read STA results is in [OpenSTA example](../local-sta/README.md); examples of finding errors missed by STA using delay-annotated simulation are in [Gate-level simulation with delays](../local-gate-timing/README.md). The division of responsibilities among methods is summarized in [Gate-level and timing verification](../../docs/method/gate-level-and-timing-verification.md).

## The four analyses and the comparisons between them

```mermaid
flowchart LR
  accTitle: Perform STA with two modes and two SPICE corners
  accDescr: Run OpenSTA on one netlist and one constraint file using four combinations of functional mode and scan mode, and slow library and fast library. For each of 13 paths, each analysis reports its slack or indicates that the path is absent in that configuration. The Python runner independently calculates the expected values from the cell delays, checks the reported values against them, and compares the two timing corners for each mode.
  N["scan_core.v<br/>Netlist with scan"] --> A["OpenSTA"]
  C["constraints.tcl<br/>mode, period, and mutation"] --> A
  L["slow.lib / fast.lib<br/>Two synthetic corners"] --> A
  A --> F1["func-slow"]
  A --> F2["func-fast"]
  A --> S1["scan-slow"]
  A --> S2["scan-fast"]
  F1 --> J["Evaluate the measured values<br/>Compare with the specified values"]
  F2 --> J
  S1 --> J
  S2 --> J
  K["contract.json<br/>Values calculated from cell delays"] --> J
  J --> X["For each mode,<br/>compare the corners"]
```

| Configuration | scan_enable | Period of `core` (ns) | Library |
| --- | --- | --- | --- |
| `func-slow` | Fixed to 0 | 2.0 | `slow.lib` |
| `func-fast` | Fixed to 0 | 2.0 | `fast.lib` |
| `scan-slow` | Fixed to 1 | 10.0 | `slow.lib` |
| `scan-fast` | Fixed to 1 | 10.0 | `fast.lib` |

## Circuit under test

[`scan_core.v`](design/scan_core.v) is a hand-written cell-level netlist. Not an output of the scan insertion tool.

- There are four flip-flops for clock `clk` (named `core`): `f0` through `f3`. A two-input multiplexer `MUX2` precedes each data input; when `scan_enable` is 0, it selects functional data (`A`), and when 1, it selects scan data (`B`).
- The functional path is `din → f0 → 3 buffers → f1 → 1 buffer → f2 → dout`.
- The scan chain is `scan_in → f0 → f1 → f2 → f3 → scan_out`. One buffer is inserted between each flip-flop to satisfy hold time.
- There is one flip-flop `ga` on a different clock `aclk` (named `aux`, with a period of 3.1 ns). There are paths crossing clocks in two directions: `f2 → ga` and `ga → f3` (functional data of `f3`). `ga` is not included in the scan chain.

[`slow.lib`](design/slow.lib) and [`fast.lib`](design/fast.lib) are fictional libraries created for this material. Delay is a single constant per cell and does not depend on input slew or load. These are not values from an actual manufacturing process.

| Value (ns) | `BUF` | `MUX2` | Clock to output | Setup | Hold |
| --- | --- | --- | --- | --- | --- |
| slow | 0.4 | 0.3 | 0.2 | 0.2 | 0.3 |
| fast | 0.1 | 0.1 | 0.1 | 0.1 | 0.2 |

## Constraints

[`constraints.tcl`](constraints.tcl) is one, and `mode` and `period` create two modes.

- There are two clocks, `core` and `aux`, both ideal clocks. Uncertainty is 0.05 ns for setup and 0.01 ns for hold.
- `set_case_analysis` fixes `scan_enable` to the mode value. Given the fixed select value, OpenSTA disables the unselected input arc of `MUX2` and excludes its path from analysis.
- `set_clock_groups -asynchronous` excludes the path between `core` and `aux` from analysis in both directions.
- Apply input/output delays to all ports. `scan_enable` is a signal arriving late from the tester and has a maximum input delay of 1.9 ns. Since the value does not change within the mode, this delay is not used in the correct constraint.

## Contract and judgment

[`contract.json`](contract.json) describes 13 paths and handling per mode.

| Path | Start point → Passing point → End point | `func` | `scan` |
| --- | --- | --- | --- |
| `in` | `din`  →  `m0/A`  →  `f0/D` | Analyze | No |
| `logic` | `f0`  →  `m1/A`  →  `f1/D` | Analyze | No |
| `stage` | `f1`  →  `m2/A`  →  `f2/D` | Analyze | No |
| `sin` | `scan_in`  →  `m0/B`  →  `f0/D` | No | Analyze |
| `link01`, `link12`, and `link23` | Previous flip-flop → `MUX2`'s `B` → Next `D` | No | Analyze |
| `enable` | `scan_enable`  →  `m0/S`  →  `f0/D` | No | No |
| `out`, `sout`, and `aout` | `f2`, `f3`, and `ga` → Output port | Analyze | Analyze |
| `cross_out` | `f2`  →  `ga/D` | Do not analyze | Do not analyze |
| `cross_in` | `ga`  →  `m3/A`  →  `f3/D` | Do not analyze | No |

For each of the four configurations on the paths to be analyzed, there are expected setup and hold slack values. The expected values are calculated from the cell delays in the table above. Two examples are shown.

- Setup for `func-slow`'s `logic`: Period 2.0 − Uncertainty 0.05 − Clock-to-output 0.2 − `BUF` 0.4×3 − `MUX2` 0.3 − Setup 0.2 = **0.05 ns**
- Hold for `scan-fast`'s `link01`: Clock-to-output 0.1 + `BUF` 0.1 + `MUX2` 0.1 − Hold 0.2 − Uncertainty 0.01 = **0.09 ns**

[`check.tcl`](check.tcl) outputs only the worst-case slack for each path, or "no path," and does not determine pass/fail. The check is performed by [`run.py`](run.py) from the measured values.

| Order | Condition | Label |
| --- | --- | --- |
| 1 | `check_setup` reported a constraint omission. | `STA_CONSTRAINT` |
| 2 | No paths that should be analyzed in this mode were found. | `STA_PATH` |
| 3 | A path that should not be in this mode was analyzed. | `STA_MODE` |
| 4 | A path crossing clock domains was analyzed. | `STA_ASYNC` |
| 5 | Setup slack is negative. | `STA_SETUP` |
| 6 | Hold slack is negative. | `STA_HOLD` |
| 7 | None of the above. | `PASS` |

In addition to being `PASS`, normal analysis requires that all slacks match the contract value within 0.00005 ns. Even if slack is positive, a different value results in a failure.

Paths excluded in the clock group do not appear in the STA report. Therefore, `get_fanin` traces the connection from the endpoint to the source, and separately records that a path crossing clocks exists in the netlist (`CROSSING`). Both exist in `func`, but in `scan`, `cross_in` disappears with `scan_enable` fixed. This record is also cross-checked against the contract.

## Six types of errors and the analysis that reveals them

| ID | Fault | `func-slow` | `func-fast` | `scan-slow` | `scan-fast` |
| --- | --- | --- | --- | --- | --- |
| 1 | Shorten the period (`func` 1.2 ns, `scan` 0.9 ns) | `STA_SETUP` | Invisible | `STA_SETUP` | Invisible |
| 2 | Bypass the hold buffer in the first scan interval | Invisible | Invisible | Invisible | `STA_HOLD` |
| 3 | Do not write `set_case_analysis` (mix modes) | `STA_MODE` | `STA_MODE` | `STA_MODE` | `STA_MODE` |
| 4 | Invert the value of `set_case_analysis` | `STA_PATH` | `STA_PATH` | `STA_PATH` | `STA_PATH` |
| 5 | Write a one-way false path from `core` to `aux` instead of a clock group | `STA_ASYNC` | `STA_ASYNC` | Invisible | Invisible |
| 6 | Specify nothing for paths crossing clocks | `STA_ASYNC` | `STA_ASYNC` | `STA_ASYNC` | `STA_ASYNC` |

Detection: 17 items; Undetected: 7 items Analysis of the undetected items confirms as a diagnosis that `PASS` becomes PASS with no violations Not counted in the number of detections

- **Error 1**: All paths meet timing at fast SPICE corners. The slack of `logic` in `func-fast` is 0.55 ns. It becomes −0.75 ns at slow SPICE corners. Checking setup only at fast SPICE corners causes it to be missed.
- **Error 2**: Only at fast SPICE corners in scan mode, the hold time of `link01` becomes −0.01 ns. At the slow corner, the hold check passes with 0.19 ns of slack. Functional mode does not analyze this path. Checking hold only at slow SPICE corners or only in functional mode causes misses.
- **Error 3** creates violations that do not actually occur. Removing the fixed value of `scan_enable` from the functional mode constraints results in the path from `scan_enable` to `f0` being analyzed with a 2.0 ns period, yielding a slack of −0.45 ns at slow corners and −0.15 ns at fast corners. Scan paths are also analyzed with the functional period. When excluded from scan mode constraints, no violations are reported, but results from analyzing functional paths with a 10 ns period are mixed in.
- **Error 4** causes the paths that should be analyzed to disappear. Fixing `scan_enable` to 1 in functional mode prevents `in`, `logic`, and `stage` from being analyzed, and no violations are reported. Looking only at the absence of violations makes it appear to pass.
- **Error 5** indicates that the false path has directionality. The false path from `core` to `aux` misses only `f2 → ga`, while the reverse `ga → f3` remains analyzed (−0.65 ns at the slow corner). In scan mode, fixing the mode select removes the `ga → f3` path from the analysis, so the difference is unobservable.
- In **Error 6**, OpenSTA searches for the nearest pair of edges between two unrelated clocks and performs analysis. The reported slack on `f2 → ga` is −0.35 ns for setup and −0.11 ns for hold. These are values for a synchronous path and do not represent the safety of asynchronous handoffs.

Detection does not count based solely on label matching. Check that the designated paths actually explain each diagnostic label. Error 1 must affect setup on `logic` (`link01` in scan mode), error 2 must affect only hold on `link01`, and error 4 must remove every path specific to that mode. Tool errors, timeouts, and incomplete outputs are not counted as detections.

## Corner comparison

When all four configurations are executed, compare the measurements of two corners for each mode (`func-corners`, `scan-corners`). For all paths analyzed at both corners, require that the setup slack is smaller at the slow corner and the hold slack is smaller at the fast corner.

| Mode | Worst-case setup (slow/fast) | Worst-case hold (fast/slow) |
| --- | --- | --- |
| `func` | 0.05 / 1.15 ns | 0.09 / 0.39 ns |
| `scan` | 1.95 / 2.35 ns | 0.09 / 0.29 ns |

The worst-case setup of `scan` is the output `aout` of `aux`, which has an unchanged period.

## Run the example

OpenSTA is required. Preparation is the same as [OpenSTA example](../local-sta/README.md#preparation-of-the-open-source-environment). Use Python 3.10 or later and run from the repository root.

```sh
python3 examples/local-sta-modes/run.py --out artifacts/sta-modes
python3 examples/local-sta-modes/run.py --sta /path/to/sta --configuration scan-fast
python3 -m unittest discover -s examples/local-sta-modes/tests -v
```

- `--sta`: By default, use the executable built in this repository; if not available, use `sta` from PATH. If specified, use only that executable.
- `--configuration`: `all` (default) or one of four configurations. When only one is run, corner comparison is not included in the plan.
- `--demo-bug 1..6`: Inject errors into normal analysis as well. In configurations where the error is visible, the exit code is 1. In configurations where the affected path is hidden, only fault 1, which changes the slack, fails the check.
- `--timeout`: Time limit in seconds for a single OpenSTA invocation. The default is 30 seconds. There is no distinction between smoke and nightly.

## Evidence

Save the following to the output destination.

- `manifest.json`: Plans for all cases, presence or absence of corner comparisons, SHA-256 of input sources, and the location, SHA-256, and version of the OpenSTA executable.
- Per-case directories: used Liberty files, netlists, constraints, `paths.tcl` listing paths, startup scripts, OpenSTA logs `console.log`, and `result.json` recording slack, missing paths, missed paths, violated paths, and `CROSSING`.
- `summary.json`: Counts of planned and completed items, number of detections, number of "invisible" cases, and all results.
- `junit.xml`: 28 analyses, 2 corner comparisons, and **31 items** for 1 evidence check.

If the planned 30 items of order and name do not match the results, mark as failed.

## Verification scope

On 2026-11-20, with Python 3.14 on macOS arm64 and OpenSTA 3.1.0, 4 configurations of normal analysis, 17 detections of 6 types of errors and 7 'invisible' cases, 2 corner comparisons, and 14 self-tests succeeded. This example has not been run on Linux.

The self-tests run all cases with OpenSTA, check that an injected error fails normal analysis, and exercise the missing-tool case. They recalculate the contract values from cell delays and compare the library values with the contract. They cover missing, duplicate, and NaN records and positive but incorrect slack. A tool error or the expected label on the wrong path does not count as a detection.

The following items are outside the scope of this exercise.

- Delays are constants of a fictional library. It does not include actual PDKs, wiring parasitics (SPEF), post-placement-and-routing STA, or handling of variations such as OCV, AOCV, and POCV.
- Modes and corners are analyzed by launching OpenSTA for each configuration. It does not handle functions that process multiple modes and corners in a single execution (MCMM) or procedures that integrate constraints per mode into one.
- The netlist and scan chain were written by hand. Actual scan insertion, scan flip-flop cells, lockup latches, and compression circuits are not used. Logic consistency before and after scan insertion is verified by equivalence checking.
- The scan mode supports only slow-cycle shifting. Capture timing, clock control (OCC) for at-speed testing, and transition fault testing are not handled. Transition faults and at-speed captures are handled in [Transition fault example](../local-transition-fault/README.md).
- The clock is an ideal clock. Clock tree delay, generated clocks, clock gating, and recovery and removal are not handled.
- Clock groups and false paths only exclude paths from analysis. Whether the handoff of excluded paths is safe (synchronizers, reconvergence, multi-bit) is verified separately using [Asynchronous verification](../../docs/method/asynchronous-verification.md). The `CROSSING` record only indicates that a path exists.
- The justification for exception specifications (that the path is truly unused) is limited in this material to cases that are obvious from the circuit structure.

## Primary sources

- [OpenSTA command description](https://opensta.readthedocs.io/en/latest/Commands/): `set_case_analysis`, `set_clock_groups`, `set_false_path`, `find_timing_paths`, `check_setup`, `get_fanin`.
- [OpenSTA repository](https://github.com/parallaxsw/OpenSTA): Build procedure and license (GPL v3 or later). [STA example `toolchain.json`](../local-sta/toolchain.json) records the pinned commit.
- The constraint format follows the publicly available command names of SDC (Synopsys Design Constraints). The specification body was not copied.
