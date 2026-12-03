# Six security, performance, CDC, JTAG, address map, and monitoring examples

[日本語](README.ja.md)

Executes six examples collectively to cover verification areas insufficiently addressed by existing local execution examples.

| Example | Areas primarily covered |
| --- | --- |
| [Security lifecycle](../local-secure-lifecycle/README.md) | Permissions, lifecycle, debug authentication, key erasure |
| [Performance monitor](../local-performance-monitor/README.md) | Outstanding transaction count, latency, maximum value, measurement interval, bandwidth |
| [CDC handshake](../local-cdc-handshake/README.md) | Multi-bit data transfer via req/ack, pulse synchronization, and reset synchronization |
| [JTAG TAP](../local-jtag-tap/README.md) | DFT access, IR/DR, IDCODE, BYPASS, boundary scan |
| [Address map](../local-address-map/README.md) | Decoding, aliasing, unassigned, byte strobe, IRQ aggregation |
| [Lockstep monitoring](../local-lockstep-monitor/README.md) | Comparison, fault injection, safe state, recovery, illegal instruction |

## Execution scope and aggregation

```mermaid
flowchart TD
  accTitle: Pass/fail determination for the execution and aggregation of 6 examples
  accDescr: Run each example with Icarus, and verify child completion and success against the parent's 6 pass/fail determinations.
  P["local-gap-regression"] --> S["Security"]
  P --> F["Performance"]
  P --> C["CDC"]
  P --> J["JTAG"]
  P --> A["Address map"]
  P --> L["Lockstep"]
  S --> E["Child JUnit, manifest, and VCD"]
  F --> E
  C --> E
  J --> E
  A --> E
  L --> E
  E --> G["Parent six pass/fail results"]
```

| Category | smoke JUnit | nightly JUnit |
| --- | --- | --- |
| 6 examples, 12 child configurations | 84 | 108 |
| Pass/fail judgment of the aggregate runner | 6 | 6 |

Each example has 2 configurations; for each configuration, execute 1 fixed scenario, 1 random scenario (3 for nightly), 4 types of mutations, and pass/fail determination for mandatory coverage targets. The child JUnit report has seven cases per configuration, or nine in nightly. Do not double-count the parent and child.

## Verify the child's success in the parent.

The parent verifies the child's exit code, `summary.json`'s `success` and `complete`, the scheduled count and result count, and the `pass` and unique ID of each result. This is not a method that folds individual child tests back into the parent's count. Missing entries, duplicates, and format violations are treated as failures.

```sh
python3 examples/local-gap-regression/run.py --stage core --out artifacts/gap-smoke
python3 examples/local-gap-regression/run.py --stage core --profile nightly --out artifacts/gap-nightly
python3 -m unittest discover -s examples/local-gap-regression/tests -v
```

`--child-timeout` is the timeout for each child regression. Its default is 1800 seconds. Do not perform automatic tool installation, and do not overwrite existing output destinations.

## Correspondence between the target and the self-test

Coverage targets for normal runs must be met for each configuration, and detection results for the four types of mutations are recorded separately. Self-tests include reproducibility of the generation plan, normal regression testing, determination of negative tests, and prevention of recurrence of defects found during review.

```mermaid
flowchart TD
  accTitle: Cross-check child executions and records to determine the parent's status.
  accDescr: Check the exit code and the success, completion, and count fields in the summary. Missing or malformed evidence fails the run.
  R["Execute children and save logs."] --> X["Check the run result<br/>No timeout<br/>Exit code 0"]
  X --> S["Check summary.json<br/>success and complete<br/>Expected and actual result counts"]
  S --> C{"Are all conditions met?"}
  C -->|Yes| P["Judge one child as passed"]
  C -->|No| F["Judge one child as failed"]
```

| Example | Coverage targets for normal runs per configuration | Self-tests | Main checks after review |
| --- | --- | --- | --- |
| Security | 15 | 6 | Tamper and key write conflicts, state after erase |
| Performance | 13 | 7 | Tag range, saturation at 255, measurement interval boundaries |
| CDC | 15 | 8 | Real clock edge, independent data cross-checking, final drain |
| JTAG | 14 | 9 | PRELOAD, falling-edge update, unimplemented IR, TMS reset |
| Address map | 13 | 8 | GPIO pins, all RAM, event and W1C contention |
| Lockstep | 12 | 7 | All error_code values, observations after recovery, final operation |

The six examples contribute 45 checks. Four format checks in the parent bring the total to 49. Execution details can be confirmed from the child's `manifest.json`, case logs, and VCD; for the parent, retain per-child logs, execution results, and aggregated JUnit.

## Verification scope

The 6 examples of self-tests comprise 45 cases (6 security, 7 performance, 8 CDC, 9 JTAG, 8 address map, 7 lockstep); adding the 4 parent cases results in 49 cases. Separate normal run coverage from negative tests, and do not add negative test observations to the normal run coverage targets.

These teaching examples do not establish product security certification, CPU lockstep behavior, physical JTAG/DFT operation, CDC timing closure on hardware or measured performance. The scope and primary sources are described in each README.
