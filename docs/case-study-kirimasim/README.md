# Running the local verification examples with kirimasim

[日本語](README.ja.md)

As of 2026-12-27, the registry has 230 entries and the automatic selection covers 140 examples across 167 configurations. The `uvm` suite selects another 12 UVM examples (13 jobs). With the pinned UVM library, the release 0.7.5 passes all 13 jobs and 0.7.4 passes 10 ([status](#when-kirimasim-supports-uvm)). `python3 tools/run_kirimasim_examples.py --list` displays the selected examples and the number of configurations. The following 80 examples and 107 jobs are actual measurement records from 2026-11-03 and do not include execution results in kirimasim for examples added afterward (such as LBIST, RAM, PLL, ADC, PWM, etc.). Results of added examples are verified daily with [Kirimasim latest](../../tools/CI.md#latest-kirimasim). For verification with Icarus, refer to the README of each example and [Provenance and revision history](../../PROVENANCE.md).

On 2026-11-03, [kirimasim](https://github.com/kurochan001/kirimasim) executed the Icarus verification examples in this repository; after correcting two testbenches, all 80 examples and 107 configurations of smoke passed. Records the target, execution method, issues found during porting, and the scope that cannot be verified. This exercise checks compatibility with the teaching circuit and its checker. It does not establish conformance to the entire SystemVerilog standard. Subsequent versions, including [List of run results](results.md), are consolidated on a separate page.

## 1. Target and determination method

From the 130 registered rows of [`tools/regressions.json`](../../tools/regressions.json), 80 cases were selected that are `kind=simulation` and whose required tools are only `iverilog` and `vvp`. Expanding the configuration matrix yields 107 jobs. The existing smoke plan for each case is used as-is; boundary conditions, fixed cases, random input with seed 17, detection of misimplementation, required functional coverage, completion count, JUnit, and source hash are evaluated. The items included vary by case.

The unmodified circuit must do more than return exit code 0 to pass. Intentional misimplementations and invalid inputs must be detected using failure labels anticipated by the existing runner. An unimplemented feature, compilation error, crash or timeout earns no detection credit. Functional coverage is derived from the `COVER` logs and requirement catalog for each example, and is distinguished from native `covergroup` or measured code coverage.

### Version used

| Item | Condition |
| --- | --- |
| Starting point of the material | Add the two testbench modifications and execution tools described later to [`aabb243ffcc5ae33b3bd06cc387a39840b5c3056`](https://github.com/kurochan001/lsi-verification-handbook/commit/aabb243ffcc5ae33b3bd06cc387a39840b5c3056) |
| kirimasim | [`d73d8922dfa20e19ccb9411adbe42a6d258bb49d`](https://github.com/kurochan001/kirimasim/commit/d73d8922dfa20e19ccb9411adbe42a6d258bb49d), `0.0.0 (commit d73d8922dfa2)` |
| Build | Local dev build, CMake `Debug`, AppleClang `21.0.0.21000334`. Not measurements from the distributed release version |
| Host Python | macOS 27.2, arm64, Python 3.13.15 |
| Comparison target | Icarus Verilog 14.0 development version. Execute the same example, configuration, smoke, and seed to a different output destination than kirimasim |
| Settings | Parallel 2, 1 command 60 seconds, 1 job 900 seconds, kirimasim built-in random seed 0, `--stop=error`, `--timescale=1ns/1ps` |

The kirimasim commit also matched the public `main` at the time of verification. During execution, replicate the binary to the output destination to prevent version changes, and verify SHA-256 before and after. These observations neither establish that future versions will yield the same results nor rank the tools by performance.

<a id="2-実測結果"></a>

## 2. Measured Results

After modifying two testbenches, **Both kirimasim and Icarus passed all 80 cases across 107 configurations for smoke**. The added FIFO, AXI4, and width conversion nightly tests also passed all 8 configurations in both environments. We did not run the full nightly suite of 80 examples for this report. See [Results Page](results.md) for subsequent runs.

| Checks | kirimasim | Icarus | Scope |
| --- | --- | --- | --- |
| Pre-modification smoke with unspecified time units | 46 / 107 PASS | 107 / 107 PASS | Initial results including failures due to configuration differences |
| Time unit specified, before testbench modification | 105 / 107 PASS | 107 / 107 PASS | AXI4 and width conversion failed |
| All targeted smoke tests after modification | **107 / 107 PASS** | **107 / 107 PASS** | 80 cases, all registered configurations, and existing individual smoke plans |
| Additional nightly tests after modification | **8 / 8 PASS** | **8 / 8 PASS** | 6 FIFO configurations plus AXI4 plus width conversion Use 3 seeds for each nightly |

In the full smoke, we recorded 936 lowering operations (conversion to the internal representation SIR) and 2,314 actual simulations. Actual simulations resulted in exit code 0 for 1,509 runs, exit code 1 for 805 runs as planned failures determined by the existing runner, and zero abnormal terminations due to unimplemented features, crashes, or timeouts. These are tool launch counts and are not aggregated into requirement counts or verification item counts.

We cross-checked the smoke output destinations of both simulators and confirmed that a total of 3,609 generated input, expected value, and execution trace files (`.txt`, `.hex`, `.mem`) are identical. In the 2,314 simulation logs, the contents and occurrence counts of `COVER`, `COUNT`, `RESULT`, and `CHECK_FAIL` match. In 16 logs, the output order of `COVER` differs, while the order of inspection markers other than `COVER` matches. This is not a comparison demonstrating complete log match or waveform equivalence for all signals and all time points.

[Machine-readable actual measurement records](results-20261103.json) records results by configuration, launch counts, SHA-256 hashes of 760 source files and the binary, pre-fix attempts, exit codes for the additional checks, and evidence hashes. Raw logs, inputs, and waveforms are stored in `artifacts/kirimasim-20261103/` outside of Git management. `final-smoke/` and `icarus-final/` are final smoke tests, `selected-nightly/` and `icarus-nightly/` are additional nightly tests, and they do not overwrite the pre-fix `full-smoke/` and `full-smoke-timescale/`.

The hashes of `adapter_sha256` and `tools/run_kirimasim_examples.py` within the records are the adapter values at the time of measurement. Due to the adapter fix on 2026-11-06, the hashes do not match those of the current files. After the fix, we re-executed the smoke test for all 107 configurations once using the same binary and the procedure below, confirming that PASS, launch counts, and the breakdown of exit codes match those above. This re-execution was performed in parallel with 4 processes using Python 3.14; output matching with Icarus and additional nightly tests were not re-executed. A subsequent [Overall review](../../PROVENANCE.md#repository-review-20261107) added stimulus and testbenches, changing the number of launches. After the review, re-executing all 107 smoke configurations in parallel with 6 using the same binary resulted in 107/107 PASS, 936 lowering instances, 2,367 actual simulations, where the simulation exit code was 0 in 1,559 cases and 1 in 808 cases (in total launches including the 936 lowering instances, the exit code was 0 in 2,495 cases).

<a id="smokeを実行した80例"></a>

### 80 cases where smoke was executed

The number of configurations in the table below is the number of jobs deployed by the integrated runner. Within each job, additional configurations, normal cases, mutation detection, etc., possessed by the original example are also executed. For example, width conversion handles two configurations of 0/2 within a single job.

| Example | Number of jobs | kirimasim and Icarus |
| --- | --- | --- |
| [local-access-control](../../examples/local-access-control/README.md) | 1 | PASS |
| [local-activation](../../examples/local-activation/README.md) | 1 | PASS |
| [local-address-map](../../examples/local-address-map/README.md) | 1 | PASS |
| [local-ahb](../../examples/local-ahb/README.md) | 1 | PASS |
| [local-apb](../../examples/local-apb/README.md) | 3 | PASS |
| [local-apb-irq](../../examples/local-apb-irq/README.md) | 3 | PASS |
| [local-apb-irq-coverage](../../examples/local-apb-irq-coverage/README.md) | 1 | PASS |
| [local-apb-timer](../../examples/local-apb-timer/README.md) | 1 | PASS |
| [local-apb-uart](../../examples/local-apb-uart/README.md) | 9 | PASS |
| [local-arbiter](../../examples/local-arbiter/README.md) | 3 | PASS |
| [local-async-fifo](../../examples/local-async-fifo/README.md) | 1 | PASS |
| [local-automotive-ecu](../../examples/local-automotive-ecu/README.md) | 1 | PASS |
| [local-axi](../../examples/local-axi/README.md) | 1 | PASS |
| [local-axi-reorder](../../examples/local-axi-reorder/README.md) | 1 | PASS |
| [local-axi4](../../examples/local-axi4/README.md) | 1 | PASS |
| [local-axis](../../examples/local-axis/README.md) | 1 | PASS |
| [local-branch-predictor](../../examples/local-branch-predictor/README.md) | 1 | PASS |
| [local-bus-bridge](../../examples/local-bus-bridge/README.md) | 1 | PASS |
| [local-cache-coherence](../../examples/local-cache-coherence/README.md) | 1 | PASS |
| [local-cache-dma](../../examples/local-cache-dma/README.md) | 1 | PASS |
| [local-cdc-bridge](../../examples/local-cdc-bridge/README.md) | 1 | PASS |
| [local-cdc-handshake](../../examples/local-cdc-handshake/README.md) | 1 | PASS |
| [local-clock-reset](../../examples/local-clock-reset/README.md) | 1 | PASS |
| [local-conv-window](../../examples/local-conv-window/README.md) | 1 | PASS |
| [local-counter-snapshot](../../examples/local-counter-snapshot/README.md) | 1 | PASS |
| [local-coverage-feedback](../../examples/local-coverage-feedback/README.md) | 1 | PASS |
| [local-credit-link](../../examples/local-credit-link/README.md) | 1 | PASS |
| [local-descriptor-dma](../../examples/local-descriptor-dma/README.md) | 1 | PASS |
| [local-divider](../../examples/local-divider/README.md) | 1 | PASS |
| [local-dma](../../examples/local-dma/README.md) | 1 | PASS |
| [local-dma-ownership](../../examples/local-dma-ownership/README.md) | 1 | PASS |
| [local-dram](../../examples/local-dram/README.md) | 1 | PASS |
| [local-dsp](../../examples/local-dsp/README.md) | 1 | PASS |
| [local-e2e-guard](../../examples/local-e2e-guard/README.md) | 1 | PASS |
| [local-ecc](../../examples/local-ecc/README.md) | 1 | PASS |
| [local-ecc-memory](../../examples/local-ecc-memory/README.md) | 1 | PASS |
| [local-failure-reduction](../../examples/local-failure-reduction/README.md) | 1 | PASS |
| [local-fdir](../../examples/local-fdir/README.md) | 1 | PASS |
| [local-fifo](../../examples/local-fifo/README.md) | 6 | PASS |
| [local-i2c](../../examples/local-i2c/README.md) | 1 | PASS |
| [local-image-sobel](../../examples/local-image-sobel/README.md) | 1 | PASS |
| [local-image-soc](../../examples/local-image-soc/README.md) | 1 | PASS |
| [local-interconnect](../../examples/local-interconnect/README.md) | 1 | PASS |
| [local-irq-cdc](../../examples/local-irq-cdc/README.md) | 1 | PASS |
| [local-jtag-tap](../../examples/local-jtag-tap/README.md) | 1 | PASS |
| [local-load-store](../../examples/local-load-store/README.md) | 1 | PASS |
| [local-lockstep-monitor](../../examples/local-lockstep-monitor/README.md) | 1 | PASS |
| [local-mbist](../../examples/local-mbist/README.md) | 1 | PASS |
| [local-memory-order](../../examples/local-memory-order/README.md) | 1 | PASS |
| [local-motion-control](../../examples/local-motion-control/README.md) | 1 | PASS |
| [local-motion-io](../../examples/local-motion-io/README.md) | 1 | PASS |
| [local-network-echo](../../examples/local-network-echo/README.md) | 1 | PASS |
| [local-network-soc](../../examples/local-network-soc/README.md) | 1 | PASS |
| [local-packet-crc](../../examples/local-packet-crc/README.md) | 1 | PASS |
| [local-packet-switch](../../examples/local-packet-switch/README.md) | 1 | PASS |
| [local-performance-monitor](../../examples/local-performance-monitor/README.md) | 1 | PASS |
| [local-power](../../examples/local-power/README.md) | 1 | PASS |
| [local-priority-irq](../../examples/local-priority-irq/README.md) | 1 | PASS |
| [local-recovery](../../examples/local-recovery/README.md) | 1 | PASS |
| [local-reduction](../../examples/local-reduction/README.md) | 1 | PASS |
| [local-regression-report](../../examples/local-regression-report/README.md) | 1 | PASS |
| [local-requantize](../../examples/local-requantize/README.md) | 1 | PASS |
| [local-retry-link](../../examples/local-retry-link/README.md) | 1 | PASS |
| [local-riscv-iss](../../examples/local-riscv-iss/README.md) | 1 | PASS |
| [local-riscv-pmp](../../examples/local-riscv-pmp/README.md) | 1 | PASS |
| [local-riscv-traps](../../examples/local-riscv-traps/README.md) | 1 | PASS |
| [local-scan-atpg](../../examples/local-scan-atpg/README.md) | 1 | PASS |
| [local-secure-lifecycle](../../examples/local-secure-lifecycle/README.md) | 1 | PASS |
| [local-sha256](../../examples/local-sha256/README.md) | 1 | PASS |
| [local-spi](../../examples/local-spi/README.md) | 1 | PASS |
| [local-store-buffer](../../examples/local-store-buffer/README.md) | 1 | PASS |
| [local-stream](../../examples/local-stream/README.md) | 4 | PASS |
| [local-stream-dma](../../examples/local-stream-dma/README.md) | 1 | PASS |
| [local-sv32](../../examples/local-sv32/README.md) | 1 | PASS |
| [local-systolic-array](../../examples/local-systolic-array/README.md) | 1 | PASS |
| [local-timer-watchdog](../../examples/local-timer-watchdog/README.md) | 1 | PASS |
| [local-tlb](../../examples/local-tlb/README.md) | 1 | PASS |
| [local-tmr](../../examples/local-tmr/README.md) | 1 | PASS |
| [local-uart](../../examples/local-uart/README.md) | 6 | PASS |
| [local-width-converter](../../examples/local-width-converter/README.md) | 1 | PASS |

## 3. Connection with existing runners

Added [`run_kirimasim_examples.py`](../../tools/run_kirimasim_examples.py). Icarus's compile and execute interface is accepted, and kirimasim is launched as the entity. The pass criteria for DUT, stimulus generation, expected values, checker, and coverage are common. Since 2026-12-06, its `uvm` suite also takes the Verilator builds of the UVM examples ([Running the UVM examples](#running-the-uvm-examples)).

```mermaid
flowchart TD
  accTitle: Path to execute kirimasim from the Icarus runner
  accDescr: Compile requests are replaced with lowering verification and saving of source execution procedures, and execute requests reload the source to actually simulate. Finally, existing judgments and abnormal termination records are cross-checked.
  R["Existing runner: fixed plan and stimulus generation"] --> C["Adapter receiving compilation requirements"]
  C --> L["kirimasim --dump-sir: lowering only"]
  L --> D["Save source, configuration, and hash to JSON"]
  D --> E["Execution requirement: pass the same source and inputs to kirimasim"]
  E --> J["Existing checker, coverage, and JUnit verdicts"]
  E --> A["Audit of actual exit code, unimplemented, and abnormal termination"]
  J --> F["Only jobs satisfying both conditions PASS"]
  A --> F
```

kirimasim processes and executes the source in a single stage, so it explicitly specifies the following differences. See also [Fixed version user manual](https://github.com/kurochan001/kirimasim/blob/d73d8922dfa20e19ccb9411adbe42a6d258bb49d/docs/USER_MANUAL.md).

| Operations for Icarus | What to do with this adapter |
| --- | --- |
| `iverilog -g2012 -s TOP -P... -o ...` | Verify up to lowering with `--dump-sir` and save the execution procedure and hash to JSON |
| Specification of top parameters | Convert to an independent `kirimasim_parameters` module `defparam` and explicitly select both the original top and this module |
| `vvp ... +VECTORS=... +WAVE=...` | Reload the saved source and configuration and execute kirimasim with the same plusarg and working directory |
| `iverilog -V` and `vvp -V` | Returns the "kirimasim adapter" and the actual version of kirimasim. Does not display that it was executed with Icarus. |

The saved `.vvp` is **Execution procedure in JSON format**, not Icarus bytecode. `.sir` is also not an executable model, and `--dump-sir` does not execute simulation. Since it is reprocessed from the original source at runtime, it cannot be used directly for speed comparison with Icarus. Keys such as `tools.json`, `iverilog`, and `vvp` remain as entry points for existing runners.

Parameters are limited only to top-level integer parameters, and unknown options or duplicate specifications are rejected. We do not perform source rewriting, SVA invalidation, expectation changes, or permanent exclusion of failure cases. Testbench modifications are explicitly stated in the next section.

<a id="4-実行で見つかった問題と修正"></a>

## 4. Issues found during execution and their fixes

### Omission of time units

Initially, a combination of RTL with omitted time units and a testbench with `timescale` resulted in `design element does not have a time scale defined`. The adapter passes `--timescale=1ns/1ps` and specifies the default value for elements with omitted time units. Explicitly specified `timescale` remains unchanged. We did not uniformly add time specifications to RTL files.

### AXI4: File name type

[`axi4_tb.sv`](../../examples/local-axi4/tb/axi4_tb.sv) deferred the file name to `reg [2047:0]` and passed it to `$dumpfile` and `$fopen`. It worked with Icarus, but the current kirimasim rejected the implicit conversion from packed array to `string`.

Changed the file name declaration to `string vectors,wave;`. The input file, waveform output destination, stimulus to the circuit, and comparison content are the same.

This rejection was a known limitation of the kirimasim frontend slang ([#74](https://github.com/kurochan001/kirimasim/issues/74)). According to #74, the original writing style is also permitted by the standard, so this was a change to avoid this limitation, not a correction of a testbench error. #74 was fixed on 2026-11-28. On 2026-12-06, kirimasim 0.5.0 (`88ce928ca991`) accepted a `reg [2047:0]` file name in `$dumpfile`, `$fopen` and `$value$plusargs`. The testbench keeps `string`, which every simulator here accepts. There are no other examples with file names in packed arrays.

### Width conversion: race condition on the same edge within the testbench

[`width_tb.sv`](../../examples/local-width-converter/tb/width_tb.sv) executed `ticks=ticks+1` on clock rising edge and constructed a combinatorial `ready` from that counter. Since both the DUT and the lower slave read `ready` on the same edge, it depends on process execution order.

In the pre-fix normal circuit, kirimasim reported `WIDTH_SUBDATA` while in the middle of the first 64-bit write. In the saved waveform, the lower W data was accepted twice, and the lower 32 bits remained at the point where the upper 32 bits were expected. Running Icarus with the same input passed, and the difference between simulators revealed the testbench race condition.

Changed the counter to `ticks<=ticks+1` and stabilized the counter-derived `ready` during sampling on the same edge. The DUT state machine, data path, expected values, 15 goals, 4 types of mutations, and failure labels remain unchanged. Pre-failure results are also saved separately from the post-fix re-execution.

<a id="dmaとディスクリプターdma残っていた同じ競合"></a>

### DMA and Descriptor DMA: the remaining same race condition

On 2026-11-07, upon reviewing the above fix, two race conditions of the same form as the width conversion remained in two testbenches. [`dma_tb.sv`](../../examples/local-dma/tb/dma_tb.sv)'s `cycles` and [`descriptor_tb.sv`](../../examples/local-descriptor-dma/tb/descriptor_tb.sv)'s `tick_count`, `fetches`. The testbench used values updated by blocking assignments on the rising clock edge to generate combinational signals that the DUT and RAM sampled on that same edge.

It passed on both kirimasim and Icarus, and their outputs matched, so it was not found in previous executions. In a temporary copy, we delayed only the DUT and RAM clocks slightly using continuous assignments. This produced an execution order permitted by the standard and exposed the following failures in kirimasim.

| Condition | Pre-fix | Post-fix |
| --- | --- | --- |
| `dma_tb.sv` | `DMA_PROTOCOL`, `DMA_TIMEOUT` | Pass |
| `descriptor_tb.sv`'s `tick_count` | `SG_TIMEOUT`, `SG_COPY_ADDRESS` | Pass |
| `descriptor_tb.sv`'s `fetches` (nightly only) | `SG_FETCH`, `SG_TIMEOUT` | Pass |

Changed three variables to non-blocking assignments. This is a problem on the testbench side, not a bug in kirimasim. Icarus passed every case in this experiment, but inserting the delays may have left the execution order unchanged. The result does not establish that the code is free of this race. Even if the outputs match, it cannot be said that there is no execution order race. [Details of verification](../../PROVENANCE.md#testbench-race-fix-20261107) has its origin.

To prevent duplicate instances, [`check_tb_races.py`](../../tools/check_tb_races.py) performs a full-text search across all testbenches and verifies this in the tool's self-test on every run. The text search does not guarantee detection of every testbench race.

<a id="cordicgenerateの中の定数の分岐kirimasimの144"></a>

### CORDIC: constant branching within generate (kirimasim #144)

The [CORDIC example](../../examples/local-cordic/README.md) added on 2026-11-21 caused the build to halt at the Kirimasim latest (`cd1bdfafc49e`) stage. The iterative stage is `always_ff` that writes to elements of an array selected by genvar within the generate loop. When the process contains an `if` branch with a constant-false condition that selects a deliberate fault, kirimasim reports an internal error about a write outside the write set. It works when the condition is a variable or when the same process is written sequentially without using generate. In a manner permitted by the standard, Icarus Verilog 14.0 and Verilator 5.052 operate correctly; therefore, a minimal example was created to reproduce the issue with the latest `main` and reported as [#144](https://github.com/kurochan001/kirimasim/issues/144). The RTL of this example has not been rewritten. The other 11 examples that run with Icarus alone, added on the same day, passed 11/11 on kirimasim built from the same commit locally. On 2026-12-06, kirimasim 0.5.0 (`88ce928ca991`) still stopped with the same error, and this was the only failure in the Kirimasim latest run of 2026-12-05. #144 was closed on 2026-12-15. On 2026-12-26 the example passed with the release 0.7.3, without a change of its RTL.

## 5. Re-run

Prepare a POSIX environment, Python 3.12 or later, and an executable kirimasim separately. The common [Environment setup](../../tools/ENVIRONMENT.md) for all examples does not install or build kirimasim. If a build used in this measurement is required, please check the above commit and [Build Procedure for kirimasim](https://github.com/kurochan001/kirimasim/blob/d73d8922dfa20e19ccb9411adbe42a6d258bb49d/README.md).

Specify a new output destination from the repository root.

```sh
# Execute all 6 FIFO configurations.
python3 tools/run_kirimasim_examples.py \
  --kirimasim /path/to/kirimasim --example local-fifo \
  --out artifacts/kirimasim-fifo

# Execute all registration examples matching the conditions in the existing smoke plan (80 examples and 107 configurations in the measurement on 2026-11-03).
python3 tools/run_kirimasim_examples.py \
  --kirimasim /path/to/kirimasim --profile smoke --seed 17 --jobs 2 \
  --command-timeout 60 --job-timeout 900 \
  --out artifacts/kirimasim-smoke

# Example when comparing the same scope with Icarus: first, the two corrected examples.
python3 tools/run_regression.py \
  --example local-axi4 --example local-width-converter \
  --profile smoke --seed 17 --jobs 2 --out artifacts/icarus-comparison
```

`--command-timeout` is the upper limit passed to `--max-wall-time` of kirimasim, rounded up to integer seconds. To allow recording of timeouts to `events/`, the adapter's process monitoring is set 5 seconds longer, and the existing runner's limit is set 10 seconds longer.

`--example` can be specified repeatedly; if omitted, all registration examples matching the conditions are selected. You can also pass `--profile nightly`. Check the scope and results of a nightly run separately. We do not silently discard unsupported simulator options or automatically switch to Icarus to pass.

| Output | What it checks |
| --- | --- |
| Top-level `summary.json` | Pass/fail status, target count, and presence of source changes, combining existing runner and kirimasim execution audits. |
| `manifest.json` and `adapter.json` | Execution command, selected example, SHA-256 of source and binary, and actual version. |
| `events/*.json` | Lowering/execution command and working directory, exit code, and unimplemented or abnormal termination. |
| `campaign/` | Planning, judgment, JUnit, and source matching for existing integrated runners. |
| `campaign/runs/` | Configuration-specific logs, input sequences, waveforms, required goals, misimplementation detection results, JSON execution procedure, and SIR. |

Even if an existing runner passes, do not mark as top-level PASS if there is no execution record for the corresponding kirimasim, or if it is unimplemented, crashed, or timed out. [Tool self-test](../../tools/tests/test_kirimasim_examples.py) verifies rejection of abnormal termination, parameter conversion, rejection of unknown options, and detection of source/binary changes after saving.

### Run the latest version via GitHub Actions

[Kirimasim latest](../../.github/workflows/kirimasim.yml) builds the latest commit of kirimasim `main` and runs smoke tests daily for all examples selected under the same conditions from the registered table at that time (the plan at the beginning). [Separate startup conditions from failure](../../tools/CI.md#latest-kirimasim) is described in the CI documentation. The records above this section remain as measured by `d73d8922dfa2` and are not updated by Actions results. Inspect each run in the Summary table and its artifacts, which are retained for 14 days. The recorded results are located at [List of run results](results.md).

<a id="6-確認範囲の外側"></a>

## 6. Outside the verification scope.

The remaining 50 registered rows consist of 27 simulation rows using Verilator or external models, 13 `formal`-tagged rows, 9 aggregation rows, and 1 STA row. These require different tools and were excluded from the run of 80 examples reported here. Although the same circuit may be used as a child of an aggregation, it is not treated as having executed all parent processes. [13 reference examples of the public DV environment](../method/open-source-dv-environments.md) is also separate from this local execution scope.

For representative SVA examples and UVM examples, we additionally tried up to `--dump-sir`. The following is **This does not report a passing simulation**.

| Additional verification | The results actually verified |
| --- | --- |
| Three SystemVerilog sources of [`local-sva`](../../examples/local-sva/README.md) | Exit code 2. Concurrent assertions of `irq_checker.sv` with `unsupported: statement 'ConcurrentAssertion'`. Assertions were not disabled and executed. |
| [`local-uvm`](../../examples/local-uvm/README.md)＋UVM 2020.3.2, `UVM_NO_DPI` | macOS build terminated with exit code 2. `uvm_globals.svh:139` to `expected subroutine port declaration`. Under this condition, the UVM example cannot be executed, and the feasibility of the entire UVM is not inferred. |

Additional verification of SVA can be reproduced as follows. Even the success of `--dump-sir` does not constitute verification of assertion execution, detection capability, or coverage.

```sh
/path/to/kirimasim --dump-sir --top=sva_tb --timescale=1ns/1ps \
  examples/local-irq-cdc/rtl/irq_pending.sv \
  examples/local-sva/irq_checker.sv examples/local-sva/sva_tb.sv
```

UVM verification was performed by preparing [Fixed version library](../../tools/uvm-source-sha256.json) under the same conditions.

```sh
UVM_HOME=/path/to/1800.2-2020.3.2
/path/to/kirimasim --dump-sir --top=top --timescale=1ns/1ps \
  -I"$UVM_HOME/src" -Iexamples/local-uvm/tb +define+UVM_NO_DPI \
  "$UVM_HOME/src/uvm_pkg.sv" examples/local-uvm/tb/apb_if.sv \
  examples/local-uvm/tb/uvm_apb_pkg.sv examples/local-apb/rtl/apb_regs.sv \
  examples/local-uvm/tb/top.sv
```

<a id="kirimasimがuvmに対応したら"></a>

### When kirimasim supports UVM

kirimasim can now execute UVM, so we also run the UVM examples of this repository with it. The status as of 2026-12-27 is as follows. Results can vary with the build environment.

| Build | kirimasim | Analysis of the UVM library | `local-uvm` lowering |
| --- | --- | --- | --- |
| Linux, GCC 13.3.0, `dev` preset ([Kirimasim latest of 2026-12-27](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/52090055658)) | [`f00035ac2970`](https://github.com/kurochan001/kirimasim/commit/f00035ac29703ea40c67773a59f5b98418d974e1) (after 0.7.4) | Pass | Pass; the examples also run |
| macOS arm64, release archive of 0.7.5 (2027-01-01) | [`632a8c0b9fe9`](https://github.com/kurochan001/kirimasim/commit/632a8c0b9fe960bc36048a108d19cf69697161c0) (0.7.5) | Pass | Pass; the examples also run |
| macOS arm64, release archive of 0.7.4 (2026-12-27) | [`52b90da9e71d`](https://github.com/kurochan001/kirimasim/commit/52b90da9e71d) (0.7.4) | Pass | Pass; the examples also run |
| macOS, AppleClang 21, `release` preset (2026-12-06) | [`88ce928ca991`](https://github.com/kurochan001/kirimasim/commit/88ce928ca991c9c0e82a066a012fa4c34df3cf8c) (0.5.0) | Pass | Stop at UVM's `src/reg/uvm_reg_map.svh:2058` (a queue of structures with member defaults is unsupported) |

kirimasim's own UVM results use Accellera UVM 2020.3.1, while this repository pins 1800.2-2020.3.2. In 2020.3.2, the register-layer structure `uvm_reg_bus_op` gives its `data` member a default value (`data=0` in `src/reg/uvm_reg_item.svh`), and `uvm_reg_map` keeps a queue of these structures (`uvm_reg_bus_op accesses[$];`). 2020.3.1 has no default there. kirimasim 0.5.0 did not support containers of structures with member defaults, so every design that imports `uvm_pkg` from 2020.3.2 stopped at this line, even a top with only `import uvm_pkg::*;` and `run_test()`. We asked for the construct in [#203](https://github.com/kurochan001/kirimasim/issues/203), which was closed on 2026-12-12. Lowering now gets through the pinned library. On 2026-12-27 the examples were run with this library for the first time after that ([result](#running-the-uvm-examples)). [Issue 5](https://github.com/kurochan001/lsi-verification-handbook/issues/5) has the history.

The Linux build initially stopped at `uvm_apb_pkg.sv:69`. This was an issue with the testbench in this repository: the argument name of `bus2reg` was `item`, which differed from `bus_item` in the original UVM declaration. An overriding virtual method must use the same argument names (IEEE 1800, 8.20). kirimasim's diagnostic is correct. Verilator does not reject this difference, so it was not noticed until then. The argument name was corrected on 2026-11-07.

The stop point has moved as kirimasim gained features. On 2026-11-07 it was UVM's `local uvm_object m_extensions[uvm_object_wrapper];` (`src/base/uvm_policy.svh:51`), because associative arrays were not implemented yet. On 2026-12-05, 0.4.1 stopped at a class property of a virtual interface type (`src/base/uvm_resource.svh:60`). Version 0.5.0 stopped at the register-layer queue above. Proceed in the following order.

1. **Start determination:** Met on Linux, as the table shows. In the Linux build, verify that the UVM check command above terminates with exit code 0. The Summary of each [Kirimasim latest](../../tools/CI.md#latest-kirimasim) execution starts with the UVM library analysis and the lowering result of `local-uvm`. This does not affect the pass/fail of the selected configuration. The macOS build stopped at [#110](https://github.com/kurochan001/kirimasim/issues/110) until it was fixed on 2026-11-28, and on 2026-12-06 it reached the same point as Linux.
2. **Execution preparation:** Done on 2026-12-06. The `uvm` suite of the [adapter](../../tools/run_kirimasim_examples.py) stands in for Verilator. See [Running the UVM examples](#running-the-uvm-examples).
3. **First example:** Done on 2026-12-27 with the pinned library. `local-uvm`, which uses no concurrent assertions, `covergroup` or DPI, passes every check.
4. **Scope expansion:** The same run covered all 12 examples, and nine passed with 0.7.4. The three others need the names of covergroup bins (#205), which kirimasim writes in commits after 0.7.4. All 12 examples pass with `f00035ac2970` on Linux and with the release 0.7.5 on macOS. [#111](https://github.com/kurochan001/kirimasim/issues/111), closed on 2026-12-04, added a first subset of clocked `assert property` and `cover property`.
5. **Judgment:** Use the existing plan and pass criteria without relaxing them.

The first two columns show results of searching the source files in each example's directory. The two trial columns used UVM 2020.3.1 in place of the pinned library, as explained below. **They are not a record of passing.** The last column covers the runs with the pinned library: 0.7.4 on macOS and `f00035ac2970` on Linux, both on 2026-12-27, and 0.7.5 on macOS on 2027-01-01. The results are the same unless noted.

| Example | Concurrent assertions | `covergroup` or DPI | Trial with 0.5.0 (2026-12-06) | Trial with 0.7.3 (2026-12-26) | Pinned library with 0.7.4, `f00035ac2970` and 0.7.5 |
| --- | --- | --- | --- | --- | --- |
| [`local-uvm`](../../examples/local-uvm/README.md) | None | None | All 13 checks passed | All 13 checks passed | **All 13 checks passed** |
| [`local-generated-ral`](../../examples/local-generated-ral/README.md) | None | None | All 15 checks passed | All 15 checks passed | **All 15 checks passed** |
| [`local-register-spec`](../../examples/local-register-spec/README.md) | None | None | All 17 checks passed | All 17 checks passed | **All 17 checks passed** |
| [`local-uvm-layering`](../../examples/local-uvm-layering/README.md) | None | None | Lowering stops: `container receiver in an array class property` is unsupported | All 11 checks passed | **All 11 checks passed** |
| [`local-uvm-random`](../../examples/local-uvm-random/README.md) | None | Present | Stops at the check of covergroup bins, which the coverage file does not name ([#205](https://github.com/kurochan001/kirimasim/issues/205)) | The same (#205) | **All 17 checks passed** with `f00035ac2970` and 0.7.5. With 0.7.4, 11 passed; the rest need the names of covergroup bins (#205) |
| [`local-uvm-reg-sequences`](../../examples/local-uvm-reg-sequences/README.md) | None | Present | Lowering stops: `dependency observation or pattern formatting with class objects` is unsupported | Stops at the check of covergroup bins, as `local-uvm-random` does | **All 26 checks passed** with `f00035ac2970` and 0.7.5. With 0.7.4, 15 passed; the rest need the names of covergroup bins (#205) |
| [`local-uvm-hierarchy`](../../examples/local-uvm-hierarchy/README.md) | Present | None | All 16 checks passed | All 16 checks passed | **All 16 checks passed** |
| [`local-uvm-multiclock`](../../examples/local-uvm-multiclock/README.md) | Present | None | Lowering ends in an internal error ([#202](https://github.com/kurochan001/kirimasim/issues/202)) | All 73 checks passed (#202 was closed on 2026-12-15) | **All 73 checks passed** |
| [`local-uvm-outstanding`](../../examples/local-uvm-outstanding/README.md) | Present | None | Lowering stops: `runtime selection in a sampled operand` is unsupported | All 14 checks passed | **All 14 checks passed** |
| [`local-uvm-reactive`](../../examples/local-uvm-reactive/README.md) | Present | None | All 20 checks passed | All 20 checks passed | **All 20 checks passed** |
| [`local-uvm-coordination`](../../examples/local-uvm-coordination/README.md) | Present | Present | Stops at the check of covergroup bins, as `local-uvm-random` does | The same | **All 19 checks passed** with `f00035ac2970` and 0.7.5. With 0.7.4, 15 passed; the rest need the names of covergroup bins (#205) |
| [`local-uvm-migration`](../../examples/local-uvm-migration/README.md) | Present | Present | All 25 checks passed | All 25 checks passed, after the change of `top.sv` below | **All 27 checks (active) and 25 checks (passive) passed** |

Until 2026-12-06 this table listed [`local-mxfp4`](../../examples/local-mxfp4/README.md) and lacked `local-uvm-layering`, `local-uvm-reactive` and `local-uvm-reg-sequences`. `local-mxfp4` does not use the UVM library, because the UVM environment of its source was not imported. The table now lists the registered examples that take the UVM library.

Both trials took UVM 2020.3.1 from [kirimasim-uvm-tests](https://github.com/kurochan001/kirimasim-uvm-tests) and changed only its version string to 2020.3.2 in a scratch copy, because the runners check that string. For `local-uvm-reactive`, the copy also took the rule of 2020.3.2 that a sequence whose parent process ends while the test is ending is killed without the `SEQPRTZMB` warning. 2020.3.1 warns there, and the runner rejects unexpected warnings. The runners were started directly with the adapter's commands, because `run_regression.py` accepts only the pinned library. The trial of 2026-12-06 found two things in kirimasim's coverage file, [#204](https://github.com/kurochan001/kirimasim/issues/204) (embedded covergroups are not named, closed on 2026-12-15) and #205. It also found that the runner of `local-uvm-migration` accepted only Icarus's spelling of the VCD timescale, `1ps`. IEEE 1800-2023 21.7.2.1 writes the number and the unit as two tokens, as kirimasim does (`1 ps`). The runner now accepts both and still requires 1 ps.

The trial of 2026-12-26 used the release archive of 0.7.3 for Linux x86-64 (`3776daf69ea6`). Nine of the 12 examples pass every check, and the other three stop only where the runner reads covergroup bins. The trial found two places in this repository that Verilator accepts and a stricter four-state simulator does not:

- `top.sv` of `local-uvm-migration` gave a variable of an `initial` block its value in the declaration. Such a variable is static, and IEEE 1800-2023 6.21 asks for the keyword `static` there. kirimasim 0.7.3 reports an error. The value is now assigned in a statement of its own.
- The reference model of `local-uvm-reg-sequences` refused the log when read data had unknown bits. All bits of a memory word are unknown until its first write, and the bus shows them during that write. The model now ignores them on a write and still refuses them on a read. A self-test covers both.

The runs of 2026-12-27 used the unmodified pinned library through `run_regression.py`, so their passes count. With 0.7.4, the nine examples that passed in the trial pass here too. In the three others, every failing check either reads covergroup bins or depends on a run that failed for that reason. The simulations behind them end with `RESULT PASS` and no UVM error, and every case that expects a detection passes. The runners still count these jobs as failed, because the plan requires each named bin to be hit and the coverage file of 0.7.4 cannot show that. Later kirimasim commits name the bins. The adapter reads these names, and all 13 jobs [passed](results.md#uvm-examples) with `f00035ac2970`. On 2027-01-01, 0.7.5, the first release that names the bins, gave the same result.

#### Running the UVM examples

`run_kirimasim_examples.py --suite uvm` selects the registered UVM examples built with Verilator: 12 examples and 13 jobs in the smoke plan. It puts a `verilator` command in front of them that runs kirimasim, next to the `iverilog` and `vvp` commands of the icarus suite. `run_regression.py` checks the library against the [pinned source inventory](../../tools/uvm-source-sha256.json), as it does for Verilator. `--rdl-python` is passed on for `local-generated-ral`, which generates its register model with PeakRDL.

```sh
python3 tools/run_kirimasim_examples.py --suite uvm \
  --kirimasim /path/to/kirimasim --uvm-home /path/to/1800.2-2020.3.2 \
  --rdl-python /path/to/python-with-peakrdl --out artifacts/kirimasim-uvm
```

| Operation for Verilator | What the adapter does |
| --- | --- |
| `verilator --binary`, or `--cc --exe --build` with a C++ main | Saves the SIR with `--dump-sir=1` and leaves `V<top>`. This script checks the binary, the sources, the C++ main and the SIR by SHA-256, then runs the SIR with `--load-sir` and the same plusargs and working directory |
| `--timing`, `--trace`, `--assert`, `--coverage-user`, `-Wno-fatal`, `-j` | Passes nothing on. kirimasim always runs delays, `$dumpvars`, assertions and cover statements, and warnings do not stop it. `--coverage-user` only decides whether `coverage.dat` is written |
| `-I`, `+define+`, `--top-module`, `--timescale` | Passes them on. Without `--timescale`, files without `` `timescale `` get 1ps/1ps, as in Verilator |
| End of the run | Like the harnesses of `local-uvm-random` and `local-generated-ral`, the only C++ mains accepted, `V<top>` exits with 2 if the events run out before `$finish`. Without a harness it exits with 0 either way, as Verilator's `--binary` main does. If kirimasim exits with 0 but its result file does not say that the run ended by `$finish` or because the events ran out, `V<top>` records an error and exits with 2 |
| `coverage.dat`, which the harness of `local-uvm-random` writes after `$finish` and a `--binary` build with `--coverage-user` writes at either end | Writes it from kirimasim's coverage file. Each `cover property` gets its label, file, line and nonvacuous successes. A single bin of a covergroup in a class, and an automatic bin of a cross of such bins, gets the name that the pinned Verilator writes and the hits of all instances together. This needs a kirimasim that names bins in its file (`160be534c875` or later; among the releases, 0.7.5 or later). Its line is that of the coverpoint or cross. Other bins, such as array elements and default bins, are left out and counted in a comment line. A vacuous success or a `cover sequence` ends the run with an error |
| `verilator --version` | Returns "kirimasim adapter (verilator interface; not Verilator)" and the version of kirimasim |
| Other options and other C++ files | Rejects them |

On 2026-12-06 the uvm suite with the pinned library and kirimasim `88ce928ca991` on macOS passed 0 of 13 jobs. All 13 builds stopped at lowering at the register-layer queue above. The parts of `local-register-spec` and `local-uvm-migration` that use Icarus ran through the icarus suite's commands. On 2026-12-27, after #203 was closed, the release archive of 0.7.4 for macOS arm64 ([`52b90da9e71d`](https://github.com/kurochan001/kirimasim/commit/52b90da9e71d)) passed 10 of 13 jobs with seed 17: 29 lowering invocations, 236 simulator invocations and no abnormal terminations. The jobs of `local-uvm-random`, `local-uvm-reg-sequences` and `local-uvm-coordination` failed because of [#205](https://github.com/kurochan001/kirimasim/issues/205). On the same day, commit [`f00035ac2970`](https://github.com/kurochan001/kirimasim/commit/f00035ac29703ea40c67773a59f5b98418d974e1), which names the bins, passed all 13 jobs on Linux, with the same numbers of invocations and no abnormal terminations. On 2027-01-01, the release archive of 0.7.5 for macOS arm64 ([`632a8c0b9fe9`](https://github.com/kurochan001/kirimasim/commit/632a8c0b9fe960bc36048a108d19cf69697161c0)) also passed all 13 jobs with the same numbers of invocations. The [results page](results.md#uvm-examples) lists the jobs. Commits from `cdbb7a160bc7` up to the one before `f00035ac2970` can crash while lowering the UVM library if they are built with GCC 13.3, as on the CI runner ([record](../../PROVENANCE.md#kirimasim-uvm-linux-20261227)). The release 0.7.5 contains the correction. On Linux, the daily [Kirimasim latest](../../tools/CI.md#latest-kirimasim) run executes the suite with the latest kirimasim and reports the result without using it for the verdict. The adapter's own checks are in the [tool self-test](../../tools/tests/test_kirimasim_examples.py).

### Interpretation of this result

This result is not remapped to native covergroup/code coverage, formal re-verification, cocotb/VPI, C++/DPI, SystemC, SPICE coordination, or upstream DV environment execution success. The default tools for normal CI and environment diagnosis remain Icarus/Verilator.
