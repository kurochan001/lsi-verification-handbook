# kirimasim verification results

[日本語](results.ja.md)

This page records the [kirimasim](https://github.com/kurochan001/kirimasim) smoke runs for [80 Icarus examples across 107 configurations](README.md#80-cases-where-smoke-was-executed). The [case study](README.md) explains the selection, pass criteria, and steps to reproduce the runs.

## Latest results

[![Kirimasim latest](https://github.com/kurochan001/lsi-verification-handbook/actions/workflows/kirimasim.yml/badge.svg)](https://github.com/kurochan001/lsi-verification-handbook/actions/workflows/kirimasim.yml)

[Kirimasim latest](https://github.com/kurochan001/lsi-verification-handbook/actions/workflows/kirimasim.yml) tests the latest commit on kirimasim’s `main` branch daily. Open a run in the [workflow history](https://github.com/kurochan001/lsi-verification-handbook/actions/workflows/kirimasim.yml) to see a summary in the same format as the [per-example results](#results-by-example). Failed configurations appear first. The top of the summary also reports [whether kirimasim can process UVM](README.md#when-kirimasim-supports-uvm).

The tables below record specific revisions. The `main` branch can change several times a day. The badge and workflow history show the current status.

## Results by version and environment

The most recent runs appear first. Each smoke run used 80 examples, 107 configurations, and seed 17.

| Date | kirimasim | Environment | Result | Lowering invocations | Simulator invocations | Exit codes 0/1 | Abnormal terminations | Record |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| 2026-11-07 | [`97d5b0001e7c`](https://github.com/kurochan001/kirimasim/commit/97d5b0001e7ca759ae8f928c6217690a119d1700) | macOS arm64, AppleClang 21, [after closing verification gaps](../../PROVENANCE.md#verification-gaps-20261107) | 107/107 PASS | 938 | 2,371 | 1,561/810 | 0 | [provenance](../../PROVENANCE.md#verification-gaps-20261107) |
| 2026-11-07 | [`97d5b0001e7c`](https://github.com/kurochan001/kirimasim/commit/97d5b0001e7ca759ae8f928c6217690a119d1700) | GitHub Actions, Ubuntu 24.04, GCC 13.3.0, after the testbench fixes | 107/107 PASS | 936 | 2,367 | 1,559/808 | 0 | [push](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/42344642005) |
| 2026-11-07 | [`4bb954f2b205`](https://github.com/kurochan001/kirimasim/commit/4bb954f2b205eba7797db6849cc1ccf5f12f3726) | GitHub Actions, Ubuntu 24.04, GCC 13.3.0, after the testbench fixes | 107/107 PASS | 936 | 2,367 | 1,559/808 | 0 | [push](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/42330580132) |
| 2026-11-07 | [`416cca52d085`](https://github.com/kurochan001/kirimasim/commit/416cca52d085665c3fe83d952f61ba66790c03e7) | macOS arm64, AppleClang 21, after the testbench fixes | 107/107 PASS | 936 | 2,367 | 1,559/808 | 0 | [provenance](../../PROVENANCE.md#testbench-race-fix-20261107) |
| 2026-11-07 | [`b279f56275cd`](https://github.com/kurochan001/kirimasim/commit/b279f56275cd344b4f76cc60bd70eea708341a0c) | GitHub Actions, Ubuntu 24.04, GCC 13.3.0 | 107/107 PASS | 936 | 2,367 | 1,559/808 | 0 | [push](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/42308647137), [manual](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/42312231158), [JSON](results-20261107.json) |
| 2026-11-07 | [`416cca52d085`](https://github.com/kurochan001/kirimasim/commit/416cca52d085665c3fe83d952f61ba66790c03e7) | macOS arm64, AppleClang 21 | 107/107 PASS | 936 | 2,367 | 1,559/808 | 0 | [provenance](../../PROVENANCE.md#kirimasim-latest-ci-20261107) |
| 2026-11-07 | [`d73d8922dfa2`](https://github.com/kurochan001/kirimasim/commit/d73d8922dfa20e19ccb9411adbe42a6d258bb49d) | WSL2, Ubuntu 24.04.1, GCC 13.3.0 | 107/107 PASS | 936 | 2,367 | 1,559/808 | 0 | [provenance](../../PROVENANCE.md#wsl-linux-check-20261107) |
| 2026-11-07 | [`d73d8922dfa2`](https://github.com/kurochan001/kirimasim/commit/d73d8922dfa20e19ccb9411adbe42a6d258bb49d) | macOS arm64, AppleClang 21 | 107/107 PASS | 936 | 2,367 | 1,559/808 | 0 | [provenance](../../PROVENANCE.md#repository-review-20261107) |
| 2026-11-03 | [`d73d8922dfa2`](https://github.com/kurochan001/kirimasim/commit/d73d8922dfa20e19ccb9411adbe42a6d258bb49d) | macOS arm64, AppleClang 21 | 107/107 PASS | 936 | 2,314 | 1,509/805 | 0 | [JSON](results-20261103.json) |

On 2026-11-07, the full nightly suite ran twice on the macOS arm64 build of [`97d5b0001e7c`](https://github.com/kurochan001/kirimasim/commit/97d5b0001e7ca759ae8f928c6217690a119d1700), built with AppleClang 21. Both runs passed all 107 configurations with zero abnormal terminations. The second run used the updated tests after the verification gaps were closed. It recorded 938 lowering invocations and 2,719 simulator invocations, with 1,903 exits at code 0 and 816 at code 1. The daily workflow runs the smoke profile only.

- **Simulator invocations.** The count rose from 2,314 to 2,367 when the [repository review](../../PROVENANCE.md#repository-review-20261107) added stimulus and testbench cases. The change was on the test suite side.
- **Exit code 1.** These runs detected an intentional design fault or other expected failure. Unsupported functionality, crashes, and timeouts are counted as abnormal terminations and excluded from successful detections.
- **WSL and the 2026-11-07 macOS build of `d73d8922dfa2`.** The records contain exit codes for all invocations combined. Subtracting the 936 lowering invocations from the 2,495 exits with code 0 gives the count for successful simulator invocations. Every lowering invocation exited with code 0 because any other exit would have counted as an abnormal termination, and there were none.
- **After the testbench fixes.** These rows record runs after races were fixed in two DMA testbenches. The rows below them predate those fixes.
- **Before the fixes.** [Section 2 of the case study](README.md#2-measured-results) records the earlier runs on 2026-11-03, when 46/107 and then 105/107 configurations passed.

## Recorded configuration results for `b279f56275cd`

GitHub Actions ran `b279f56275cd` against this repository at `0dd92f8`. A [manual run](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/42312231158) reused the same cached binary and produced identical counts. The [JSON record](results-20261107.json) preserves the results for each configuration beyond the 14-day artifact retention period.

| Item | Value |
| --- | --- |
| kirimasim | [`b279f56275cd`](https://github.com/kurochan001/kirimasim/commit/b279f56275cd344b4f76cc60bd70eea708341a0c) |
| Plan | smoke, seed 17, 80 examples across 107 configurations |
| Result | **107/107 PASS** |
| Lowering invocations | 936 |
| Simulator invocations | 2,367 (code 0 × 1,559, code 1 × 808) |
| Abnormal terminations | 0 |
| Inputs changed during execution | none |

<a id="例ごとの結果"></a>

### Results by example

| Example | Configurations | Result | Lowering invocations | Simulator invocations | Abnormal terminations |
| --- | ---: | --- | ---: | ---: | ---: |
| [local-access-control](../../examples/local-access-control/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-activation](../../examples/local-activation/README.md) | 1 | PASS | 10 | 16 | 0 |
| [local-address-map](../../examples/local-address-map/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-ahb](../../examples/local-ahb/README.md) | 1 | PASS | 15 | 18 | 0 |
| [local-apb](../../examples/local-apb/README.md) | 3 | PASS | 12 | 15 | 0 |
| [local-apb-irq](../../examples/local-apb-irq/README.md) | 3 | PASS | 12 | 15 | 0 |
| [local-apb-irq-coverage](../../examples/local-apb-irq-coverage/README.md) | 1 | PASS | 21 | 822 | 0 |
| [local-apb-timer](../../examples/local-apb-timer/README.md) | 1 | PASS | 20 | 24 | 0 |
| [local-apb-uart](../../examples/local-apb-uart/README.md) | 9 | PASS | 54 | 63 | 0 |
| [local-arbiter](../../examples/local-arbiter/README.md) | 3 | PASS | 12 | 18 | 0 |
| [local-async-fifo](../../examples/local-async-fifo/README.md) | 1 | PASS | 20 | 24 | 0 |
| [local-automotive-ecu](../../examples/local-automotive-ecu/README.md) | 1 | PASS | 12 | 26 | 0 |
| [local-axi](../../examples/local-axi/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-axi-reorder](../../examples/local-axi-reorder/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-axi4](../../examples/local-axi4/README.md) | 1 | PASS | 5 | 6 | 0 |
| [local-axis](../../examples/local-axis/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-branch-predictor](../../examples/local-branch-predictor/README.md) | 1 | PASS | 15 | 19 | 0 |
| [local-bus-bridge](../../examples/local-bus-bridge/README.md) | 1 | PASS | 20 | 24 | 0 |
| [local-cache-coherence](../../examples/local-cache-coherence/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-cache-dma](../../examples/local-cache-dma/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-cdc-bridge](../../examples/local-cdc-bridge/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-cdc-handshake](../../examples/local-cdc-handshake/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-clock-reset](../../examples/local-clock-reset/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-conv-window](../../examples/local-conv-window/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-counter-snapshot](../../examples/local-counter-snapshot/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-coverage-feedback](../../examples/local-coverage-feedback/README.md) | 1 | PASS | 5 | 10 | 0 |
| [local-credit-link](../../examples/local-credit-link/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-descriptor-dma](../../examples/local-descriptor-dma/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-divider](../../examples/local-divider/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-dma](../../examples/local-dma/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-dma-ownership](../../examples/local-dma-ownership/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-dram](../../examples/local-dram/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-dsp](../../examples/local-dsp/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-e2e-guard](../../examples/local-e2e-guard/README.md) | 1 | PASS | 12 | 20 | 0 |
| [local-ecc](../../examples/local-ecc/README.md) | 1 | PASS | 5 | 8 | 0 |
| [local-ecc-memory](../../examples/local-ecc-memory/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-failure-reduction](../../examples/local-failure-reduction/README.md) | 1 | PASS | 2 | 9 | 0 |
| [local-fdir](../../examples/local-fdir/README.md) | 1 | PASS | 10 | 52 | 0 |
| [local-fifo](../../examples/local-fifo/README.md) | 6 | PASS | 24 | 30 | 0 |
| [local-i2c](../../examples/local-i2c/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-image-sobel](../../examples/local-image-sobel/README.md) | 1 | PASS | 10 | 14 | 0 |
| [local-image-soc](../../examples/local-image-soc/README.md) | 1 | PASS | 10 | 36 | 0 |
| [local-interconnect](../../examples/local-interconnect/README.md) | 1 | PASS | 5 | 6 | 0 |
| [local-irq-cdc](../../examples/local-irq-cdc/README.md) | 1 | PASS | 5 | 37 | 0 |
| [local-jtag-tap](../../examples/local-jtag-tap/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-load-store](../../examples/local-load-store/README.md) | 1 | PASS | 5 | 6 | 0 |
| [local-lockstep-monitor](../../examples/local-lockstep-monitor/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-mbist](../../examples/local-mbist/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-memory-order](../../examples/local-memory-order/README.md) | 1 | PASS | 5 | 6 | 0 |
| [local-motion-control](../../examples/local-motion-control/README.md) | 1 | PASS | 10 | 44 | 0 |
| [local-motion-io](../../examples/local-motion-io/README.md) | 1 | PASS | 12 | 24 | 0 |
| [local-network-echo](../../examples/local-network-echo/README.md) | 1 | PASS | 10 | 26 | 0 |
| [local-network-soc](../../examples/local-network-soc/README.md) | 1 | PASS | 10 | 44 | 0 |
| [local-packet-crc](../../examples/local-packet-crc/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-packet-switch](../../examples/local-packet-switch/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-performance-monitor](../../examples/local-performance-monitor/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-power](../../examples/local-power/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-priority-irq](../../examples/local-priority-irq/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-recovery](../../examples/local-recovery/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-reduction](../../examples/local-reduction/README.md) | 1 | PASS | 5 | 229 | 0 |
| [local-regression-report](../../examples/local-regression-report/README.md) | 1 | PASS | 24 | 30 | 0 |
| [local-requantize](../../examples/local-requantize/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-retry-link](../../examples/local-retry-link/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-riscv-iss](../../examples/local-riscv-iss/README.md) | 1 | PASS | 5 | 6 | 0 |
| [local-riscv-pmp](../../examples/local-riscv-pmp/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-riscv-traps](../../examples/local-riscv-traps/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-scan-atpg](../../examples/local-scan-atpg/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-secure-lifecycle](../../examples/local-secure-lifecycle/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-sha256](../../examples/local-sha256/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-spi](../../examples/local-spi/README.md) | 1 | PASS | 40 | 48 | 0 |
| [local-store-buffer](../../examples/local-store-buffer/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-stream](../../examples/local-stream/README.md) | 4 | PASS | 16 | 20 | 0 |
| [local-stream-dma](../../examples/local-stream-dma/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-sv32](../../examples/local-sv32/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-systolic-array](../../examples/local-systolic-array/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-timer-watchdog](../../examples/local-timer-watchdog/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-tlb](../../examples/local-tlb/README.md) | 1 | PASS | 10 | 12 | 0 |
| [local-tmr](../../examples/local-tmr/README.md) | 1 | PASS | 10 | 10 | 0 |
| [local-uart](../../examples/local-uart/README.md) | 6 | PASS | 28 | 34 | 0 |
| [local-width-converter](../../examples/local-width-converter/README.md) | 1 | PASS | 10 | 12 | 0 |
| Total | 107 | 107/107 | 936 | 2,367 | 0 |

A configuration is one job expanded by the integrated runner. The invocation counts measure tool executions. They are separate from the number of requirements or verification items.

## UVM examples

On 2026-12-27, the `uvm` suite ran on Linux x86-64 with the pinned UVM 1800.2-2020.3.2 and kirimasim commit [`f00035ac2970`](https://github.com/kurochan001/kirimasim/commit/f00035ac29703ea40c67773a59f5b98418d974e1), built with GCC 13.3.0 and the `dev` preset ([Actions run](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/52090055658)). It used the smoke plan and seed 17. **All 13 jobs passed.** There were no abnormal terminations, and no input changed during the run.

| Job | Result | Checks passed | Lowering invocations | Simulator invocations | Abnormal terminations |
| --- | --- | ---: | ---: | ---: | ---: |
| [local-generated-ral](../../examples/local-generated-ral/README.md) | PASS | 15/15 | 1 | 10 | 0 |
| [local-register-spec](../../examples/local-register-spec/README.md) | PASS | 17/17 | 9 | 11 | 0 |
| [local-uvm](../../examples/local-uvm/README.md) | PASS | 13/13 | 1 | 10 | 0 |
| [local-uvm-coordination](../../examples/local-uvm-coordination/README.md) | PASS | 19/19 | 1 | 16 | 0 |
| [local-uvm-hierarchy](../../examples/local-uvm-hierarchy/README.md) | PASS | 16/16 | 1 | 14 | 0 |
| [local-uvm-layering](../../examples/local-uvm-layering/README.md) | PASS | 11/11 | 1 | 9 | 0 |
| [local-uvm-migration](../../examples/local-uvm-migration/README.md) (active) | PASS | 27/27 | 5 | 18 | 0 |
| [local-uvm-migration](../../examples/local-uvm-migration/README.md) (passive) | PASS | 25/25 | 5 | 16 | 0 |
| [local-uvm-multiclock](../../examples/local-uvm-multiclock/README.md) | PASS | 73/73 | 1 | 68 | 0 |
| [local-uvm-outstanding](../../examples/local-uvm-outstanding/README.md) | PASS | 14/14 | 1 | 11 | 0 |
| [local-uvm-random](../../examples/local-uvm-random/README.md) | PASS | 17/17 | 1 | 14 | 0 |
| [local-uvm-reactive](../../examples/local-uvm-reactive/README.md) | PASS | 20/20 | 1 | 16 | 0 |
| [local-uvm-reg-sequences](../../examples/local-uvm-reg-sequences/README.md) | PASS | 26/26 | 1 | 23 | 0 |
| Total | 13/13 | | 29 | 236 | 0 |

On 2027-01-01, the release 0.7.5 for macOS arm64 ([`632a8c0b9fe9`](https://github.com/kurochan001/kirimasim/commit/632a8c0b9fe960bc36048a108d19cf69697161c0)) ran the same plan and seed. All 13 jobs passed, with the same numbers of checks and invocations for each job as in the table. There were no abnormal terminations, and no input changed during the run ([provenance](../../PROVENANCE.md#kirimasim-uvm-075-20270101)).

The release 0.7.4 ([`52b90da9e71d`](https://github.com/kurochan001/kirimasim/commit/52b90da9e71d), macOS arm64, 2026-12-27) passed 10 of the 13 jobs. Its coverage file identifies covergroup bins by ordinal only ([#205](https://github.com/kurochan001/kirimasim/issues/205)), so the runners that read bins by name failed: `local-uvm-coordination` passed 15 of 19 checks, `local-uvm-random` 11 of 17 and `local-uvm-reg-sequences` 15 of 26. kirimasim commits since `160be534c875`, and releases since 0.7.5, name the bins, and the adapter reads the names. The [case study](README.md#when-kirimasim-supports-uvm) explains the details, and [Running the UVM examples](README.md#running-the-uvm-examples) gives the command. The daily [Kirimasim latest](../../tools/CI.md#latest-kirimasim) run executes this suite on Linux with the newest kirimasim. It reports differences from this table and does not use them for its verdict.

## Scope and limitations

- These runs check simulator compatibility with the circuits and checkers in this handbook. The [scope discussion](README.md#6-outside-the-verification-scope) explains which parts of SystemVerilog conformance they leave open.
- We compared outputs with Icarus twice, on 2026-11-03 and 2026-11-07. In the latter comparison with `416cca52d085`, all 4,030 generated files matched. Across 2,367 logs, checker output matched in content and count. In 17 logs, only the order of `COVER` entries differed. Matching output alone cannot rule out [execution-order races](README.md#dma-and-descriptor-dma-the-remaining-same-race-condition).
- The two macOS runs above are the only nightly runs covering all 80 examples. They have no corresponding Actions runs or Icarus output comparisons. The results apply to the recorded versions.
- The record of the [UVM examples](#uvm-examples) covers one run on Linux and one run each of 0.7.5 and 0.7.4 on macOS, all with the same seed. The runs in the other tables exclude them.
