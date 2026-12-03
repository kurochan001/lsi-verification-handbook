# Matching verification plan items with run results automatically

[日本語](README.ja.md)

Starting from [Short specification](spec.md) for the interrupt core, enter six source-linked requirements and six verification items in [Plan JSON](plan.json). Map them to the actual results from [SVA example](../local-sva/README.md). In the independent [`verification_plan.py`](../../tools/verification_plan.py), reject unmatched items, missing scheduled test results, insufficient comparison or reachability, and changes or outdated versions of evidence listed.

## From plan to judgment

```mermaid
flowchart LR
  accTitle: Cross-check the mapping from specification to execution results
  accDescr: Register the specification source and verification items in the plan, and normalize the actual SVA results using an adapter. An independent cross-checking tool inspects the versions of items and evidence.
  S["Specification / Source ID"] --> P["6 requirements / 6 items"]
  D["Implementation RTL / native SVA"] --> A["Result adapter"]
  P --> V["Cross-check items against results and version"]
  A --> V
  V --> R["Per-item results / gaps / JUnit"]
```

| Mapping | Definitions for this example |
| --- | --- |
| Specification source | S01 through S06 of `spec.md` |
| Requirement | SET-WINS, SET-ONLY, CLEAR-ONLY, HOLD, RESET, IRQ |
| Verification items | TI01〜TI06. Map each requirement to an assert and two native covers.  |
| Execution unit | `sva-functional` configuration of `irq1`. Combine the child normal-case groups into one.  |
| Pass | All child plans succeed, and the correspondence between the SVA and 12 covers for normal cases and the version/items matches.  |

This plan verifies the six basic assertions. Distinguish this from the plan to automatically determine all combinations and orders required by the eight-item table of [Example of creating items from the specification](../../docs/method/spec-to-test-items-walkthrough.md).

| Items in this example | Condition | Expected result and observation |
| --- | --- | --- |
| TI01: SET-WINS | Accept an event and a clear on the same edge while reset is inactive | Verify that PEND=1 after update in the next SVA sample.  |
| TI02: SET-ONLY | With reset inactive, accept an event alone. | Verify that PEND=1 after update in the next SVA sample.  |
| TI03: CLEAR-ONLY | With reset inactive, accept a clear alone. | Verify that PEND=0 after update in the next SVA sample.  |
| TI04: HOLD | Reset is inactive, and neither an event nor a clear occurs. | Confirm PEND retention in the next SVA sample.  |
| TI05: RESET | Accept synchronous reset while PEND is retained | Check that the updated PEND is 0 and verify both the reset antecedent and its consequence.  |
| TI06: IRQ | Stable observation while reset is inactive | IRQ=PEND AND IRQ_EN in the same sample. Reach the retained state during masking and enabling.  |

The adapter checks the child's fixed plan, build, and source hash, and re-reads the normal-case execution log and native DB. The number of `checkers`s is the count of checks derived from successful SVA executions with their corresponding state update antecedents and results, and native covers during IRQ masking and enabling. It is not the number of internal tool assertion evaluations. Mutations and stimulus insufficiency diagnoses are not added to normal results.

## Run the example

Prepare POSIX, Python 3.10 or later, Verilator 5.052, a C++20 compiler, and make. The UVM library is not required.

```sh
python3 examples/local-plan-traceability/run.py --out artifacts/plan-demo
python3 examples/local-plan-traceability/run.py --profile nightly --out artifacts/plan-nightly

# Normalized traces can be re-verified using only generic tools.
python3 tools/verification_plan.py \
  --root . --plan examples/local-plan-traceability/plan.json \
  --evidence artifacts/plan-demo/evidence.json --out artifacts/plan-check
```

Each parent profile, smoke and nightly, reports 14 JUnit cases covering the child run, the adapter, the normal comparison, and 11 diagnostics. Child SVA JUnit items are 10 for smoke and 12 for nightly, with separate aggregation from the parent runner. The normal cross-checking of general-purpose tools results in 6 items and 7 consistency determinations.

## Reject intended omissions and changes.

Diagnose missing or duplicated planned tests, zero comparison items, zero checker verifications, insufficient required coverage, different plan versions, changes in specifications/RTL versions, results from different configurations, addition of unhandled requirements, changes in original logs/DBs, checker verifications and goal achievement contributions from other tests. Each diagnosis requires the cross-check command to return exit code 1 and record the intended reason.

Save normalized results in `evidence.json`, child evidence in `irq/`, normal cross-checking in `plan/report/`, and save changes and rejection reasons in each diagnosis directory. Retain hashes of the source and execution evidence, and do not overwrite the output destination.

## What the tool verifies and what it does not verify.

| What to check | What it does not verify. |
| --- | --- |
| Match between the plan hash and the actual `sources` | The `results` values in the traceability JSON originate from the actual execution |
| Consistency of mappings among requirements, items, tests, and configurations with the planned `results` | The execution itself The tool does not launch the simulator |
| Comparison counts, checker and goal invocation counts, and states | The checker and goal invocation counts represent the number of requirements inspected |
| Existence and hash of the files listed in the `artifacts` | Files not listed. The list requires at least one entry; its content or mapping to `results` is not required. |

The list of `artifacts` is not linked to execution. Even a single file unrelated to manually entered `results` passes the generic tool's cross-checking. The adapter `run.py` links to execution; it inspects child fixed plans, builds, sources, logs, and databases to produce evidence. Do not treat a pass by the generic tool alone as proof of execution.

For the general-purpose tool’s format and the responsibilities involved in applying it, see [Methodology document](../../docs/method/verification-plan-automation.md). Automation cannot establish that the mappings and adapters have the intended meaning, that every requirement has been captured, or that a reviewer has approved the results.

Refer to [Record from 2026-10-31](../../PROVENANCE.md#verification-workflow-expansion-20261031) for execution at the time of addition and confirmation of final reinforcement.
