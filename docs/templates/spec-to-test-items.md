# Worksheet for deriving verification items from a specification

[日本語](spec-to-test-items.ja.md)

Use this worksheet alongside the [worked interrupt example](../method/spec-to-test-items-walkthrough.md). Copy it for each target IP. The placeholder rows await completion and review.

If you also need to write the source specification, start with the [specification writing guide](../method/lsi-specification-writing.md) and the [specification template](lsi-specification.md). Use this worksheet to turn that specification into verification items.

## Scope and assumptions

- Target IP, configuration and operating mode
- Specification title, revision, hash and applicable errata
- Source paragraphs, tables, figures and their IDs
- Clocks, input acceptance criteria, state update and output observation times
- Reset scheme, initialization and valid checking interval
- Environment assumptions, exclusions and justification
- Author, reviewer, person responsible for specification answers and revision date

## Specification issues

| Issue ID | Source and candidate requirement | Open condition or question | Answer, applicable revision and decision record | Status |
| --- | --- | --- | --- | --- |
| Q-001 | To complete | To complete | Awaiting answer | Awaiting specification clarification |

Record open questions about simultaneous operations, timing tolerances and error responses. Resolve the issue after the answer has been incorporated into both the requirement and the specification.

## Requirements register

| Requirement ID and revision | Source ID | Preconditions and accepted event | Observable pass criterion | Related issues and status |
| --- | --- | --- | --- | --- |
| REQ-001 r1 | To complete | To complete | To complete | Unevaluated |

Give independently checkable requirements separate rows. Consolidate references when several sources state the same requirement. See [Section 6 of the general procedure](../method/spec-to-verification-method.md#6-stage-b--extract-requirements) for how to write requirements.

## Expanding the conditions

| Aspect | Values, states or order | How to reach it and applicable constraints | All combinations or selected combinations and rationale |
| --- | --- | --- | --- |
| Normal operation and state retention | To complete | To complete | Undecided |
| Value and state boundaries | To complete | To complete | Undecided |
| Invalid inputs, rejection and recovery | To complete | To complete | Undecided |
| Simultaneous operations and priority | To complete | To complete | Undecided |
| Event order and consecutive operations | To complete | To complete | Undecided |
| Reset, behavior immediately after release, interruption and resumption | To complete | To complete | Undecided |

Mark each field applicable, out of scope or undecided. Justify exclusions and record the [reason for reducing combinations](../method/verification-reduction.md).

## Verification items

| Item and requirement IDs | Configuration, preconditions and stimulus | Expected value, observation point and sampling time | Checker and reachability target |
| --- | --- | --- | --- |
| TI-001 / REQ-001 | To complete | To complete | To complete |

Expand descriptions such as “0/1” or “each mode” into IDs for the combinations that will actually run. Record value and timing tolerances, and an end condition that allows the last response or consequent to be checked. Assign an owner and deadline to each item.

## Mapping to implementation and execution

| Item ID and expanded combination ID | Case, checker and coverage IDs | Run ID, source revision and evidence | Status, gaps and issue IDs |
| --- | --- | --- | --- |
| TI-001 / awaiting expansion | Awaiting implementation | Awaiting execution | Unevaluated |

Track item creation, stimulus generation, reaching the condition and completion of the checker verdict as separate milestones. Count requirements, items, expanded combinations and cover targets separately. Keep an item open when it lacks any mandatory condition.

During review, trace the specification through the requirements to the items to find omissions. Trace each item back through its requirement to its source to verify its justification. Link the closure decision to the [scope record](verification-scope.md) and the [sign-off record](signoff-record.md).
