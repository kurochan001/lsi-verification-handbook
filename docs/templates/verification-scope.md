# Verification domains and scope record

[日本語](verification-scope.ja.md)

Use this template with the [verification plan gap review](../method/verification-gap-review.md). Copy it for each product, IP and development stage. Use separate rows for configurations or modes with different scope. The blank fields await review and approval.

## Turning scope decisions into verification items

Decide whether each domain applies to the product, configuration and stage. For each applicable item, assign a method, owner, pass criterion and evidence.

```mermaid
flowchart TD
  accTitle: Turning scope decisions into verification items
  accDescr: For each product, configuration and stage, decide which domains apply and assign a method, owner, pass criterion and evidence to each applicable item.
  I["Target, configuration, mode and stage"] --> A["Decide applicability for each domain"]
  A --> Y["Applicable. Create test or analysis items"] --> P["Method, owner, pass criteria and required targets"]
  A --> N["Out of scope. Record justification and approval"]
  A --> U["Undecided. Assign an owner and deadline"]
  P --> E["Link each item to runs, evidence and sign-off"]
```

Applicable items still awaiting execution stay in scope. The diagram shows how to fill in the template. Applicability and pass decisions require their own records.

## Target and inputs

- Record ID and revision
- Product, IP and stage under review
- Specification, requirements register and block diagram revisions
- RTL, IP and software revisions
- Required configurations, parameters and modes, with revisions
- Clock, reset and power domains and their relationships
- Interfaces, memories, error paths and assets
- Owner, reviewer and authority approving applicability

## Applicability by domain

Mark each domain “applicable,” “out of scope” or “undecided.” For an exclusion, record the supporting configuration or specification and its approval. Keep applicable items that have yet to run in scope. Record verification results in a separate field.

| Domain ID | Domain | Configuration and mode | Applicability | Justification and related requirements | Stage and owner | Plan, evidence and sign-off item IDs |
| --- | --- | --- | --- | --- | --- | --- |
| SCOPE-STATIC | Lint and elaboration for each configuration | To complete | Undecided | To complete | Unassigned | Unregistered |
| SCOPE-RESET-X | Reset, initialization and X propagation | To complete | Undecided | To complete | Unassigned | Unregistered |
| SCOPE-CDC-RDC | [Asynchronous verification and clock/reset domain crossings](../method/asynchronous-verification.md) | To complete | Undecided | To complete | Unassigned | Unregistered |
| SCOPE-PROTOCOL-DATA | Protocol and data integrity | To complete | Undecided | To complete | Unassigned | Unregistered |
| SCOPE-FAULT-RECOVERY | Errors, faults and recovery | To complete | Undecided | To complete | Unassigned | Unregistered |
| SCOPE-PERFORMANCE | Performance, load and forward progress | To complete | Undecided | To complete | Unassigned | Unregistered |
| SCOPE-POWER | Low-power behavior and power transitions | To complete | Undecided | To complete | Unassigned | Unregistered |
| SCOPE-SECURITY | Privileges, security and safety mechanisms | To complete | Undecided | To complete | Unassigned | Unregistered |
| SCOPE-CODE-COVERAGE | Code coverage and analysis of missed targets | To complete | Undecided | To complete | Unassigned | Unregistered |
| SCOPE-EQUIVALENCE | Equivalence and implementation changes | To complete | Undecided | To complete | Unassigned | Unregistered |
| SCOPE-SYSTEM-SW | System and software integration | To complete | Undecided | To complete | Unassigned | Unregistered |
| SCOPE-PHYSICAL | Timing, physical design, manufacturing and measurements | To complete | Undecided | To complete | Unassigned | Unregistered |

Split the final row by actual owner and decision stage for STA, DFT, physical design, power and reliability, analog/mixed-signal verification, silicon evaluation and other applicable activities. Add rows for further domains. Check the scope against the specification as well as this list.

## Defining tests and analyses

Record the following for each required item. Link the record to requirements, cross-coverage targets and coverage results.

When deriving items from specification text, use the [worked interrupt example](../method/spec-to-test-items-walkthrough.md) and [worksheet](spec-to-test-items.md). Trace the sources, specification issues, requirements and expanded conditions before building the execution plan below.

- Item ID, domain ID, related requirement IDs and revisions
- Target configuration, mode and state during operation
- Defect or violation the check should detect
- Method, tools, required models, constraints and versions
- Initialization and preconditions, stimulus and load, and fault injection location, time and duration
- CDC delay model revision, affected instances, nominal and allowed delay, choice per run or transition, injection condition, window and probability, seed and correlation, and targets for observing actual delay and reconvergence. [Procedure](../method/verification-gap-review.md#42-randomizing-synchronization-latency-and-injecting-metastability-effects)
- Definitions of acceptance, completion, cancellation and recovery, with observation points and checkers
- Pass criteria, deadlines and performance thresholds, with their basis in the specification
- Mandatory boundary, state, ordering, cross and coverage targets
- Functional coverage mapping to requirements and model revision, mandatory bins and crosses by configuration and instance, required hit counts and reasons for exclusions
- Measurement method (COVER log, native database, etc.), observation points and sampling conditions, reconciliation of database or counters with expected counts, and control cases to detect disabled collection or insufficient stimulus. [Method and runnable example](../method/functional-coverage.md)
- Cross-coverage factors, levels, constraints, interaction strength, high-priority groups and temporal relationships. Link existing evidence to covered targets and identify remaining gaps. [Cross-coverage model and results record](interaction-coverage-plan.md)
- Reduction ID, method and justification, mapping from the original set to representative cases, boundaries, higher-order combinations and loads to keep, preservation of goals and detection capability, and when to reevaluate. [Reduction procedure](../method/verification-reduction.md)
- Checks moving from waveform inspection to assertions, original conditions, waveforms and reproducing cases. Record assertion binding, enable settings and detection capability, and identify remaining manual checks or analyses and their owners. [Migration record](assertion-migration.md)
- Control cases and evidence that the checker detects an error
- End conditions and counts for accepted, completed, canceled and unresolved operations
- Owner, planned run date and reviewer
- Regression stage and triggers, manifest case IDs, resources and licenses, rerun policy, and how to collect and retain results. [Continuous regression](../method/continuous-regression.md)
- Status (unevaluated, not run, pass, fail or inconclusive), run ID and evidence
- Missed targets, exclusions, issue and exception approval IDs, residual risks, actions and deadlines

A pass requires evidence that the run reached the required conditions and that the active checker completed its evaluation. For simulation, formal verification, static analysis, physical analysis and measurements, record the scope of each result and what it establishes.

## Open items and change impact

- Domains and configurations whose applicability is undecided, with decision owner and deadline
- Requirements, connections and configurations with no verification domain assigned
- Applicable items missing a plan, checker, run or verdict
- Assumptions that external IP, adjacent blocks and software must meet, and how to check them
- RTL, configuration, metrics, tool and collection settings for code coverage, generated coverage points, collection interval and treatment of initialization. [Procedure and runnable example](../method/code-coverage.md)
- Code coverage points that were never generated or never hit, denominators before and after exclusions with justification, passing run IDs and databases used for merging, and annotated source
- Requirements and tests added after analysis of missed or excluded code coverage points
- Change IDs and effects on configurations, domains, assumptions, fault models and software
- Items to reevaluate or rerun and earlier evidence to invalidate
- Link to the [sign-off record](signoff-record.md)
