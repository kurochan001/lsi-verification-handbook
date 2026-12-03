# Escaped defect analysis template

[日本語](escape-analysis.ja.md)

Use this record for a defect discovered after verification, during higher-level integration, prototyping, silicon evaluation or field use. The review identifies gaps in the verification plan or its execution and actions that can prevent similar escapes. Keep the discussion focused on the evidence and contributing conditions. See [Verification metrics and closure](../method/verification-metrics-and-closure.md#6-review-escaped-defects). The following fields are blank.

## Defect

| Field | Entry |
| --- | --- |
| ID, title and owner |  |
| Stage of discovery (higher-level integration, FPGA, silicon bring-up or field use) |  |
| Date of discovery and revision under test |  |
| Symptoms and impact on functionality, performance or safety, and any workaround |  |
| Link to the defect record ([template](verification-issue.md)) |  |
| Last passing regression run and its revision |  |

## Why did verification miss it?

Select all contributing factors and record the supporting evidence.

| Stage | Applies? | Evidence |
| --- | --- | --- |
| Specification — the requirement was missing, ambiguous or misinterpreted |  |  |
| Plan — a scenario or combination was absent |  |  |
| Stimulus — the plan included the case but the stimulus missed it (idle cycles, requests while busy, or exercising only one side of a boundary) |  |  |
| Checker — the stimulus reached the case, but checking was absent, too weak or insensitive to X |  |  |
| Expected value — the DUT and reference model shared the same mistake |  |  |
| Coverage — the target was missing or aggregation with another metric hid the gap |  |  |
| Formal — assumptions were too strong, the depth was insufficient, or the proof covered only a reduced configuration |  |  |
| Environment — the configuration, parameters or tool version differed from the system in which the defect was found |  |  |
| Review — the checklist omitted the issue, or the affected material fell outside the review |  |  |
| Regression operation — the test was excluded, its failures were dismissed as flaky, or a timeout went unresolved |  |  |

## Where should verification have detected it?

| Field | Entry |
| --- | --- |
| Check that should have caught the defect (block, test, property) |  |
| What the check was missing |  |
| Did the revised test fail on the original circuit when the missing element was added? |  |
| Run IDs before and after the fix on the same baseline |  |

To demonstrate that the regression test can detect the defect, retain a failing run on the circuit before the fix.

## Preventing recurrence

| Action | Details | Record location |
| --- | --- | --- |
| Add a test to the fixed regression suite |  |  |
| Add a checker or property |  |  |
| Add a coverage target |  |  |
| Add an item to the verification plan |  |  |
| Add a review question ([checklist template](review-checklists.md)) |  |  |

## Checking for similar gaps elsewhere

| Field | Entry |
| --- | --- |
| Other blocks or testbenches that could have the same gap |  |
| Scope examined and findings |  |
| Scope still unexamined and reason |  |

## Completed example (excerpt)

The [closure trend example](../../examples/local-closure-trend/README.md) includes the fictitious escaped defect ESC-001.

| Field | Example entry |
| --- | --- |
| Stage of discovery | Higher-level integration |
| Symptom | The DMA accepts the next request while waiting for the response to the previous one. |
| Why verification missed it | The block-level tests never issued a second request while waiting for the response. |
| Missing check | Keep the request asserted during a transfer and check that the DUT does not accept it. |
| Checking other blocks | Inspect stimulus for other master-side blocks that implement the handshake the same way. |
