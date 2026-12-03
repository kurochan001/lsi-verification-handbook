# Seven RAL, ordering, DMA, CRC, counter, and MBIST examples

[日本語](README.ja.md)

Run locally developed materials that extend the parts not covered by existing examples.

1. [Generated RTL and UVM RAL frontdoor](../local-generated-ral/README.md)
2. [AXI4 response reordering](../local-axi-reorder/README.md)
3. [DMA ring ownership](../local-dma-ownership/README.md)
4. [Memory-to-stream and stream-to-memory DMA](../local-stream-dma/README.md)
5. [Packet CRC](../local-packet-crc/README.md)
6. [Snapshot of a 64-bit counter](../local-counter-snapshot/README.md)
7. [MBIST and March C−](../local-mbist/README.md)

## Execution scope and count

```mermaid
flowchart TD
  accTitle: Execution and aggregation of the 7 examples
  accDescr: Run the 6 common simulations and the UVM reference implementation example for the generated RAL in a separate environment, and verify the completion of each sub-task.
  P["local-extension-regression"] --> C["core: 6 examples, 12 configurations"]
  P --> U["tools: Frontdoor access for the generated RAL"]
  C --> I["Icarus, independent model, mutation detection"]
  U --> V["SystemRDL, Verilator, UVM reference implementation"]
  I --> E["Child detailed JUnit and evidence"]
  V --> E
  E --> G["Confirm success and completion with pass/fail judgments for 7 parent items"]
```

| Category | smoke JUnit | nightly JUnit |
| --- | --- | --- |
| 6 common simulation examples | 84 | 108 |
| Generated RAL and RTL bus connection | 15 | 19 |
| Total of direct children | 99 | 127 |
| Pass/fail judgment of the aggregate runner | 7 | 7 |

Do not double-count parents and children. Count coverage only from normal cases that completed successfully and satisfied all required comparisons and counts. Each example has four types of negative tests, but one of the generated RAL items is a diagnosis on the model side, and all items are not aggregated into the RTL mutation detection rate.

## Procedure for verifying child success in the parent

For each item, the aggregate runner checks that the individual regression completed and passed. This is not a method of re-incorporating individual child test cases into the parent's count.

```mermaid
flowchart TD
  accTitle: Aggregate judgment that cross-checks the completion and results of child regressions
  accDescr: Only children that satisfy all conditions for execution results, aggregation records, counts, and formats are passed.
  S["Run child regression testing"] --> X["Check the run result<br/>No timeout<br/>Exit code 0"]
  X --> J["Check summary.json<br/>success and complete must both be true"]
  J --> N["Compare expected and actual results<br/>Counts, verdicts, and IDs"]
  N --> C{"Do all conditions pass?"}
  C -->|Yes| P["Pass the individual regression"]
  C -->|No| F["Fail the individual regression"]
```

`planned` requires a positive integer. If `results` is an integer, require a match with the expected count; if it is a list, require a match in the number of items, all items passing, and non-empty unique IDs; fail for other formats or unreadable JSON.

| What to investigate | Artifacts to primarily verify | Content to examine |
| --- | --- | --- |
| Which child failed | Parent `summary.json` and `junit.xml` | Pass/fail status and expected count for each selected child |
| Child startup and timeout | Parent's child-named log `child-name-execution.json` | Command, exit code, execution error |
| Which checks failed | Child's `junit.xml` and per-case logs | Normal, mutation, diagnostic, and coverage judgments |
| What was executed | Child's `manifest.json` and tool-generated records | Seed, configuration, source hash, and environment |
| Are any normal-run coverage targets still unhit? | The core’s `coverage.json`, the generated RAL’s normal run log, and its coverage verdict | Reachability and gaps from the normal run |
| Signal timing relationships | VCDs of the child simulation cases | Handshake, hold, and before/after reset |

In `--stage core`, include only 6 children; in `tools`, include only 1 child; in `all`, include only 7 children in the parent's plan. Unselected children are not treated as inspected, and results from other stages are not mixed into the same output destination.

## Setup and execution

The core uses Python 3.10 or later and Icarus. Prepare Verilator 5.052, C++20, [External UVM library](../local-uvm/README.md), and [Python for SystemRDL](../local-register-spec/README.md) in tools.

```sh
python3 examples/local-extension-regression/run.py --stage core --out artifacts/extension-core
python3 examples/local-extension-regression/run.py \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2 \
  --rdl-python /tmp/lsi-rdl-venv/bin/python --out artifacts/extension-all
```

Specifying `--profile nightly` and a new `--out` to the same arguments makes it nightly. `--stage tools` runs only the generated RAL example. `--child-timeout` is the timeout for each child regression. Its default is 1800 seconds. Examples not selected are not considered passed. Do not perform automatic tool installation, and do not overwrite existing output destinations.

Specifying `--simulation-timeout 60` passes a per-command limit of 60 seconds to the six core examples. If unspecified, each child retains its default values, and time limits for native builds of generated RAL, etc., are not changed. Even if the default limit is reached due to CPU load, the first failure is retained, and the same configuration, number of tests, and seed are used to re-run in a new output destination.

For each child, save the inputs, source hashes, tool versions, results of normal runs and negative tests, logs, and VCDs. In the parent, cross-check the scheduled count, completion, success, and unique non-empty result IDs.

The self-tests total 43 cases: 35 cases across six circuits (AXI response order 6, DMA ownership 6, Stream DMA 7, CRC 5, counter 6, MBIST 5), 2 cases for generated RAL judgment, and 6 cases for the parent. In the parent, also verify the time limit forwarding, retention of default values when unspecified, and rejection of invalid values before startup.

```sh
python3 -m unittest discover -s examples/local-extension-regression/tests -v
python3 -m unittest discover -s examples/local-generated-ral/tests -v
```

Each circuit’s README gives the verification command, the specification used in the exercise, and what the exercise excludes. This is not a plan to uniformly guarantee the correctness of any AXI implementation, CPU, physical memory, or product.

## Run results

On 2026-10-27, smoke and nightly runs for all 7 examples succeeded. The parent JUnit has 7 items each, and the children have 99 and 127 items, respectively. All 41 checks passed, comprising the original 36 and five added during review. We compared the source hashes from each manifest and the hash of the UVM library src tree against the current files. All 448 checks passed in the review, including the existing checks (316 local checks plus 132 across the initial 11 examples).

In the overall re-execution on 2026-11-01, 4 DMA ownership cases timed out at the default 10 seconds. Added `--simulation-timeout` and re-executed all 7 nightly examples with a 60-second limit; 7 parent and 127 child cases succeeded. All core cases, configurations, and saved inputs match the initial run. Refer to [Review records](../../PROVENANCE.md#regression-integrity-review-20261101) for the scope of adoption for initial failures and re-executions.
