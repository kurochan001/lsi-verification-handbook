# Seven UVM, specification generation, counterexample replay, and integration examples

[日本語](README.ja.md)

Run the following seven examples locally together.

This entry aggregates existing examples. A separate [Small image processing SoC](../local-image-soc/README.md) example connects the CPU, ROM, RAM, AHB-Lite, APB, AXI4, and image-processing IP in one circuit.

1. [Constrained randomization and native covergroups in UVM](../local-uvm-random/README.md)
2. [Generate RTL, C header, and RAL from SystemRDL and cross-check](../local-register-spec/README.md)
3. [Reproduce formal counterexample via simulation](../local-formal-replay/README.md)
4. [Interrupt priorities](../local-priority-irq/README.md)
5. [Ring descriptor DMA](../local-descriptor-dma/README.md)
6. [Credit-based flow control](../local-credit-link/README.md)
7. [Small cache and DMA](../local-cache-dma/README.md)

## Breakdown of execution stage and sub-regressions

core, tools, and formal can be selected separately; all verifies completion and success of all seven examples.

```mermaid
flowchart TD
  accTitle: Breakdown of execution stage and sub-regressions
  accDescr: core, tools, and formal can be selected separately, all verifies completion and success of all seven examples.
  P["local-soc-regression"] --> C["core: interrupts, ring DMA, credit, cache"]
  P --> T["tools: UVM random register generation"]
  P --> F["formal: reproduction of counterexamples"]
  C --> E["Each child's JUnit, manifest, and detailed evidence"]
  T --> E
  F --> E
  E --> G["Pass/fail determination for the 7 parent items"]
```

The total is 114/138 items among the children. The child totals exclude the eight BMC jobs already counted within the formal suite and the parent-level aggregate checks.

| Classification of direct children | smoke JUnit | nightly JUnit |
| --- | --- | --- |
| core: 4 circuits, 8 configurations | 56 items | 72 tests |
| Tools: UVM random/generation | 17 + 17 tests | 21 + 21 tests |
| Formal: BMC, reproduction, normal verification | 24 tests | 24 tests |

## Setup and execution

Running the 4 circuits requires Python 3.10 or later and Icarus. UVM/generation RAL requires Verilator 5.052 and a C++20 environment, register generation requires a dedicated SystemRDL environment, and counterexample generation requires fixed versions of SBY, YoWASP, and Z3 environments. Prepare [UVM](../local-uvm/README.md), [SystemRDL](../local-register-spec/README.md), and [Formal verification](../local-formal-common/README.md). The existing environment can be used as is.

```sh
python3 examples/local-soc-regression/run.py \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2 \
  --rdl-python /tmp/lsi-rdl-venv/bin/python \
  --formal-python /tmp/lsi-bus-formal-venv/bin/python \
  --solver /tmp/lsi-bus-formal-venv/bin/z3 --out artifacts/soc-smoke
```

Appending `--profile nightly` and a new `--out` to the same specification makes it nightly. `--stage core` runs the four circuits only, `--stage tools` runs UVM and register generation only, and `--stage formal` runs only the counterexample replay. Unselected portions do not count toward the reported pass. `--child-timeout` is the timeout for each child regression. Its default is 1800 seconds.

For the four core examples, `--simulation-timeout` can specify the upper limit for each build and simulation. When omitted, the child defaults (10 seconds each) are used. If nightly times out in a high-load environment, specify `--simulation-timeout 60`, for example. `--child-timeout` limits the entire run of one child. Adjust it separately from the per-command timeout. The number of inputs and pass criteria remain unchanged; timeouts remain as failures. This specification is not passed to tools or formal children.

## Judgment and count

For each of its seven child regressions, the parent checks the exit code, verifies that completed and planned counts agree, and requires every check to pass. List-format results require non-empty unique check IDs; duplicates or omissions are rejected. The parent JUnit report has seven cases. Its immediate child reports have **114 items** in smoke and **138 items** in nightly.

The breakdown is 56/72 items for 4 circuits with 8 configurations, 17/21 items for UVM random, 17/21 items for register generation, and 24 items for counterexample reproduction. Among the 24 counterexample reproduction items, there are results from 8 child BMCs. Parent, child, and BMC are not double-counted. Formal verification uses the same fixed plan even in nightly runs.

Per configuration, the four circuits have 12 interrupt targets, 13 DMA targets, 10 credit targets, and 15 cache targets. UVM requires 24 bins in each normal run. The artifact cross-checks the independent contract and each view that was executed/compiled. Fix the initialization, input, and comparison points without directly providing the counterexample's internal state.

Each child retains the input version, tool, source hash, log, waveform or native coverage, and detailed verdict. Neither environment errors nor observations from negative tests count toward missing coverage in positive cases. The negative tests include diagnostics other than RTL mutations, so their combined count cannot be used as the RTL mutation detection rate.

## Self-tests

The total is 41 items: 5 for each of the 4 circuits, 5 for UVM counter verdicts, 6 for register contracts and compilers, 4 for witness conversion, and 6 for aggregation. For the 6 register generation items only, execute them using Python for SystemRDL.

```sh
python3 -m unittest discover -s examples/local-soc-regression/tests -v
/tmp/lsi-rdl-venv/bin/python -m unittest discover -s examples/local-register-spec/tests -v
```

Each example's README contains individual commands. Manage the number of self-tests separately from the JUnit files for actual regression and proofs.

## Run results

After the review fixes on 2026-10-27, all 7 smoke/nightly examples succeeded. The parent JUnit has 7 each, and the children have 114/138. All 407 self-tests, including the 38 self-tests for the same 7 examples, also succeeded.

Both profiles were also rerun on the standalone generation example with the final SystemRDL definitions. The 17/21 cases and six checks passed. We detected the UVM model with incorrect volatile attributes using the expected labels. We cross-checked the final run of the generated example against the saved manifests of other children and aggregations, confirming hash matches of the current source.
