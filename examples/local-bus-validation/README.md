# Combined AHB and AXI verification

[日本語](README.ja.md)

Alongside random and formal verification, this local tutorial runs independent protocol checks, explicit coverage crosses, integration with APB, X and reset checks, performance and extended-stall tests, lint, and code coverage. [Another AXI4 example](../local-axi4/README.md) handling bursts and IDs can also be run together.

## Roles by inspection method

Combine different inspections for the same bus, and save pass/fail, reachability, performance, and code metrics as separate results.

```mermaid
flowchart TD
  accTitle: Roles by inspection method
  accDescr: Combine different inspections for the same bus, and save pass/fail, reachability, performance, and code metrics as separate results.
  B["AHB-Lite and AXI4-Lite"] --> P["Protocol checker and native SVA"]
  B --> X["Icarus: X and short-pulse reset"]
  B --> C["Cross, performance, line/toggle"]
  S["Child regression: APB bridge, AXI4"] --> G["Check child completion and summary"]
  P --> E["Parent JUnit and detailed report"]
  X --> E
  C --> E
  G --> E
```

Functional cross and code coverage by configuration are separate metrics. Report the parent runner's verdict on each child regression separately from the child's own tests to avoid double counting.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Icarus 4-value check | Detect valid X, allow unused X | Verilator execution and division of labor |
| Native SVA | Measure violations and coverage for hold, response, etc. | Confirm sensitivity with scheduled violations |
| Code measurement and performance | Retain all counts, including zeros, and the specified performance results | Do not make 100% code coverage a pass condition |

## Setup and execution

Use POSIX, Python 3.10 or later, Icarus Verilog, Verilator, C++ compiler, and make. No additional Python packages are required. Run from the repository root.

```sh
python3 examples/local-bus-validation/run.py --out artifacts/bus-validation-smoke
python3 examples/local-bus-validation/run.py --profile nightly --out artifacts/bus-validation-nightly
python3 -m unittest discover -s examples/local-bus-validation/tests -v
```

`--stage bus|fixtures|bridges|axi4` allows running only a subset, while the default `all` runs all items. `bus` runs the three existing [AHB-Lite](../local-ahb/README.md) configurations and two [AXI4-Lite](../local-axi/README.md) configurations. `fixtures` covers the checker and short reset pulses. The remaining two stages launch each example's runner. This does not replace the original simulation and formal regression.

`--seed` defaults to 17; `--transfers` is the performance case **Number of writes and number of reads, respectively**. Defaults are smoke 512 and nightly 4096; values from 2 to 50000 can be specified. `--timeout` is the number of seconds per simulation/version acquisition (default 30); `--build-timeout` is the number of seconds per build/lint (default 180). Apply four times the build-timeout to the entire child regression. Specify the tool with `--iverilog`, `--vvp`, and `--verilator`, and do not overwrite existing output destinations.

## 1. Independent checks and SVA

`checkers/` does not reference the DUT's internal state and checks only the interface.

- AHB: pending next address/control, retention of write data, two-cycle ERROR response, and X in required intervals.
- AXI-Lite: retention of VALID and payload for five channels, B/R responses corresponding to acceptance, upper limits on the outstanding transaction count in each direction, and X in VALID intervals.

In Icarus, use procedural checks; in Verilator, define `NATIVE_SVA` and use **Actual assert property/cover property**. Credit management on the native side is also procedural. It does not verify full protocol compliance such as alignment, size, and protection attributes, as the VIP does not cover all AMBA rules. It handles intentional illegal requests and correct transfers separately.

It generates each checker violation with fixed stimulus and verifies the expected label and non-zero exit code. It also detects single-cycle AHB ERRORs. When X is placed only into invalid payloads, or when the hold obligation is canceled by reset, normal termination is required. Observations from these diagnostics do not contribute to normal regression coverage.

In addition to `disable iff`, the SVA reset cancellation uses a generation counter updated with an asynchronous reset. With the version of Verilator used here, this test shows that even a short reset pulse entirely between clock edges cancels the previous hold obligation. This is an implementation for this simulation, not an assumption to describe the behavior of a generic SVA engine.

## 2. Cross targets

Collect the following from observations of completed transfers and require all targets in **Per configuration**.

- AHB: 2 directions × 3 sizes × OKAY/ERROR = 12 targets. Use undefined regions for ERROR.
- AXI-Lite: AW-first/W-first/concurrent × WSTRB zero/partial/all bytes × presence/absence of B-wait = 18 targets. Four targets: read OKAY/SLVERR × presence or absence of R-wait. Total of 22 targets.

Functional cross uses a simple implementation using the `CROSS` log, not the covergroup database. In contrast, AHB wait/ERROR/pipeline and AXI-Lite five-channel waits are cross-checked against Verilator's native cover records. At AHB wait 0, one normal wait cover is excluded structurally, and the reason is also saved.

## 3. Coupling with APB

[AHB-Lite → APB3 / AXI4-Lite → APB3](../local-bus-bridge/README.md) connects the existing APB registers to the timer and watchdog. Address translation, waits, error returns, read/write overlaps, interrupts, and resets during transfer are verified in four configurations. Bridge-specific specifications, such as the policy of not handling partial writes, are documented in the linked page.

## 4. X values and asynchronous reset

Use four-state simulation in Icarus to check that X in an active payload is detected and X in an unused payload produces no false positive. Two-state simulation in Verilator does not establish X behavior.

In `reset_tb.sv`, write a non-zero value to the original AHB/AXI-Lite DUT, and prepare an incomplete AHB write and a pending AXI read response. In separate cases, apply a 1 ns reset pulse 1, 2, or 6 ns after a falling clock edge. Each pulse does not cross a clock rising edge. Verify the subsequent initialization, prevention of re-appearance of canceled transfers, and resumption. This example checks digital RTL behavior. Reset-release recovery and removal, metastability, and static RDC analysis require separate verification. The reset in the APB binding example is a test observed with the clock.

## 5. Performance and recovery from stalls

For each configuration, run N writes plus N reads, and record the acceptance and completion clocks, latency distribution, maximum value, number of completions within the observation period per clock, and completion intervals during steady state. The recorded count is also cross-checked against the number of responses.

For AHB, both latency and the interval between completions are `WAIT_CYCLES+1`. For AXI-Lite, latency is `RESP_DELAY+2` from the last AW/W handshake or the AR handshake, and consecutive completions are `RESP_DELAY+3` apart. In the performance case without backpressure, verify the values for this material's implementation. This is not the fixed performance required by the AXI standard. This AXI example issues reads and writes sequentially. It does not measure peak bandwidth with both active concurrently.

AXI-Lite also executes cases where B/R are stalled for 64 clocks each before returning to normal transfers. Nightly increases performance transfers by 8x and random operations to AHB 500 / AXI-Lite 300. Sub-regressions follow each example's nightly (3 seeds). This is a finite stress test, distinct from arbitrary-duration halts or fairness proofs.

## 6. Lint, code coverage, and evidence

Apply Verilator `--lint-only --Wall` to the original two register RTLs. Known width conversion, unused signal/parameter, and filename warnings are retained with reasons and all messages in `lint-*.json`. Unknown warning categories, tool anomalies, and errors are failures. This does not mean the result has zero warnings. The verdict does not include lint results for the new bridge or the AXI4 RTL.

Analyze the `coverage.dat` for each case generated by `--coverage-user --coverage-line --coverage-toggle` and require that the original RTL's line/toggle and the checker's user coverage exist. Sum only the passed normal runs within the configuration and save to **Including counters with zero hits**`bus-report.json`. A pass does not require 100% code coverage. The example reports no branch, condition, FSM or commercial-tool coverage measurements.

Save the parent `manifest.json`, `tools.json`, build/lint/execution logs, VCD, per-case results, `bus-report.json`, `summary.json`, and `junit.xml`. The child directories `bridges/` and `axi4/` also contain [Common-format evidence](../local-common/README.md). Both child runner exit code 0 and summary success are required. After changing the source, re-run in a new output directory.

The parent JUnit for all stages contains 64 items (bus 29, fixtures 33, child regression determination 2). Child JUnit is in separate files: bridges 28/36 items, AXI4 7/9 items (smoke/nightly). Do not confuse the parent's child regression determination with the child's individual tests. Formal regression (45 items) and initial regression (11 examples) are aggregated separately.

On 2026-10-27, all stages of smoke/nightly were verified with Python 3.14.7, Icarus Verilog 14.0 development version, and Verilator 5.052. There are 8 self-tests for the runner and checker.

## Reference

- [Arm AHB-Lite IHI 0033A](https://documentation-service.arm.com/static/5f914801f86e16515cdc2a27): Address/data phase, wait, ERROR response.
- [Arm AXI IHI 0022E](https://documentation-service.arm.com/static/5f915b62f86e16515cdc3b1c): Channel independence, hold, response and ordering.
- [Verilator options](https://verilator.org/guide/latest/exe_verilator.html) and [Coverage documentation](https://verilator.org/guide/latest/simulating.html#coverage-analysis): Measurement of assert and user/line/toggle.

Check items, cross denominators, fixed performance values, and handling of warnings are part of the course's own plan.
