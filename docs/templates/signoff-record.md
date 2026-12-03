# Sign-off record template

[日本語](signoff-record.ja.md)

Use this record with [section 4.4 of the verification procedure](../method/spec-to-verification-method.md#44-verification-plan-and-completion-criteria) and [section 14.10](../method/spec-to-verification-method.md#1410-sign-off-and-change-control). Make a copy for each product and decision stage. Expand each item into the required configurations, modes and corners. The fields below are blank pending assessment and approval.

## Technical status and approval

Check the status and evidence for each mandatory item. If an item is outstanding, retain its technical status and record the decision and who owns it.

```mermaid
flowchart TD
  accTitle: Technical status and approval
  accDescr: Compare the required evidence with the criteria. Keep outstanding items visible and record who decided to defer the decision or grant a waiver.
  P["Fix the stage, target revision and required items"] --> E["Compare valid evidence with the criteria"] --> C{"Do the mandatory items meet their criteria?"}
  C -- "Yes" --> R["Record the review and final decision"]
  C -- "No" --> U["Retain outstanding, unexecuted and inconclusive statuses"]
  U --> H["Defer the decision and plan the work"]
  U --> X["An authorized approver grants an explicit waiver"]
  X --> R
```

A waiver leaves a failed or unexecuted item's technical status intact. The diagram and fields below describe the decision process without recording an approval.

## Scope of the decision

- Record ID
- Product or IP and revision
- Decision stage (tape-out, completion of first-silicon evaluation, or production and shipment)
- Decision date and meeting
- Specification and requirements ledger revisions
- Applicable standards, contracts and internal processes with their versions
- List and version of mandatory configurations, operating modes and corners
- Record ID and revision for verification scope, exclusions, unresolved applicability and owners. [Scope template](verification-scope.md)
- Reduction plan and revision, mapping of omitted items to representatives, justification, approval and expiration conditions. [Verification reduction](../method/verification-reduction.md)
- Design data manifest and hash
- Silicon unit, lot and evaluation environment, if applicable
- Author, verifier and final decision approver

Include the versions of the RTL, netlist, constraints, layout, IP, PDK, libraries, tools and scripts needed for this stage in the design data manifest.

## Decision items

| Item ID | Check and requirement ID | Required stage | Configuration, mode and corner | Predefined pass criteria | Status | Evidence, issue or waiver ID | Owner and approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CHECK-001 | To fill in | To fill in | To fill in | To fill in | Pending assessment | No record yet | To be assigned |

Use the statuses below. If an item is pending assessment, unexecuted, inconclusive or failed, defer the stage decision or obtain an explicit waiver from an authorized approver.

- **Pass** — The criteria for the required scope are met and supported by valid evidence and a review record.
- **Fail** — The check ran and its result did not meet the criteria.
- **Not run** — A required execution is missing.
- **Inconclusive** — A timeout, execution error, formal `unknown` or similar outcome prevented a verdict. Record the run ID and termination reason.
- **Pending assessment** — The criteria, applicability or review are unresolved. Use this status if only stale evidence is available.
- **Waiver approved** — An authorized approver explicitly permits proceeding to this stage with the outstanding technical status recorded.
- **Not applicable** — The rationale for excluding this product or configuration has been approved.
- **Assess at a later stage** — Record the stage, owner and deadline for an item such as a physical measurement. This status is only for items scheduled beyond the current stage.

## Evidence for each item

Complete these fields for each decision item. Give a reason wherever a field does not apply.

- Item ID, requirement ID and revisions
- Target configuration and conditions
- Input manifest and hashes
- Run ID, date and time, command and tool versions
- Continuous regression plan and manifest versions, campaign, pipeline or external session ID, mapping among cases, builds and attempts, and the aggregate verdict. [Regression procedure](../method/continuous-regression.md)
- Reconciliation of the plan and results, history of jobs that never started, missing results, cancellations, retries and quarantine, and the location and retention period for logs, coverage and long-term evidence
- Simulation seeds, termination reasons and resource limits
- Scope of static analysis and CDC/RDC checks, rules, constraints, configurations, finding-to-exclusion mapping and related functional results
- Dynamic CDC model and injection sites, nominal and allowed delays, capture conditions, selection of synchronizer depth and delay, seeds and correlations, and observations and verdicts for actual delays and relative arrival order. [Injection procedure](../method/verification-gap-review.md#42-randomizing-synchronization-latency-and-injecting-metastability-effects)
- Reset, X-propagation and power-transition models and their active windows, fault injection sites, types, times and durations, and verdicts for cancellation, containment and recovery. [Verification by domain](../method/verification-gap-review.md)
- Performance configuration, clocks, load, measurement interval, thresholds and measured values, plus wait, completion and unresolved counts for each requester
- Privileges, protected assets, lifecycle states, control and denial cases, integration and software revisions, and verdicts for side effects and notification
- For UVM, library and VIP versions, test, configuration and factory overrides, checker and coverage settings, number of comparisons and unmatched items. [UVM records](../method/uvm-verification.md)
- Formal method (bounded counterexample search, unbounded proof, liveness, reachability or equivalence), engine and solver, depth, initial state, clocks, resets and proof boundary. [Formal planning and closure](../method/formal-verification.md)
- Assumption ledger revision and sources, who satisfies each assumption and how it was checked at integration, rationale for abstraction or decomposition, auxiliary invariants and IDs and results of dependent proofs
- Formal properties and where they apply, cover of antecedents and required paths, checks for vacuity and overconstraint, counterexample classification and reachability traces
- Scope migrated from visual inspection to automated verdicts, mapping to original conditions, control results for normal behavior, violations, disabled checks and unreached cases, ongoing execution and remaining visual inspections. [Migration template](assertion-migration.md)
- SVA labels, requirement IDs, bound instances, clock, disable and history conditions, and enable settings. [Assertion and cover records](../method/sva-verification.md)
- SVA failures, cover results for antecedents and completion paths, active evaluation windows, reset-aborted and still-pending evaluations at end of run, counterexamples and witness traces
- Original results, logs and hashes
- Evidence that the stimulus reached the required events
- Functional coverage model, requirement mapping and revision of required bins and crosses, per-configuration and per-instance denominators, hit thresholds and reasons for exclusion. [Functional coverage procedure](../method/functional-coverage.md)
- Collection method, sampling conditions, original database and run IDs, hit counts and gaps by bin, diagnostics for disabled collection or insufficient stimulus, and runs accepted as normal cases
- Checkers or properties that establish correctness, with results
- Unanswered and unmatched items and evidence that checking was enabled
- Required scope exercised and required scope still unexecuted
- Reviewer, review method, date and verdict
- Approver, approval date and approval record

A coverage hit needs a corresponding correctness verdict before the requirement can pass. If AI assisted the review, record how it was used. Product sign-off requires its own approval.

## Totals and outstanding work

- Revisions of the fixed requirements ledger and applicability matrix
- Registered, applicable, excluded and applicability-undecided counts per configuration
- Numerators and denominators for mapping and pass rates, broken down by configuration, importance and type
- Mandatory requirements still open
- Target counts and measured costs before and after reduction, preservation of mandatory targets, configurations, checkers and mutation detection, unverified items, residual risk and status of the broader regression
- Per requirement and configuration, formal results classified as unbounded proof, bounded check only, counterexample, not run or inconclusive. List missing assumptions, dependent proofs and required covers, alternative verification and residual risk
- Counts of unmapped, failed, unexecuted and inconclusive items, stale evidence and outstanding interpretation decisions
- Code and functional coverage targets and results, exclusions and their reasons
- Code coverage metrics, hierarchy, configurations, tool and measurement settings, enabled interval, generated points, denominators before and after exclusions, hit and unhit points, and any expected points the tool failed to generate. [Measurement and gap analysis](../method/code-coverage.md)
- Tests and RTL fixes prompted by code coverage gaps, exclusion reasons, approvals and expiration conditions, source run IDs and counter reconciliation for merged passing databases, original and annotated sources, and functional comparison results from those runs
- Covergroup model revision and mapping to requirements and features, mandatory bins and crosses, hit thresholds, collection conditions and the associated checkers. [Functional coverage procedure](../method/functional-coverage.md)
- Covergroup hits per configuration and instance, coverage from checker-passing cases, outstanding targets, conditions for type aggregation or database merges, and the source run IDs
- Feature interaction matrix and revision, mandatory cross axes, categories, timing relationships and applicable configurations. [Defining coverage targets](../method/feature-interaction-verification.md)
- Cross model revision, factors, levels, legality constraints, base strength, priority factor groups, temporal relationships and target set by category. [Cross-coverage record](interaction-coverage-plan.md)
- For cross targets, planned/required, observed/required and checked passes/required, broken down by strength, factor group, configuration and instance
- Mapping of existing tests to targets, additional candidates for gaps, unreached, failed, inconclusive, unexecuted and undecided items, and the grounds for inapplicability or unreachability
- Mandatory targets under the original and revised selections, detection of known defects and mutants, run and cycle counts, CPU and wall-clock time, license use, measured memory use, and preparation and analysis costs
- Case and run IDs linking an observed interaction to its verdict, observation points and sampling conditions
- Random regression plan and revision, scenarios, configurations, seeds, constraints, weights and stopping conditions. [Constrained-random procedure](../method/constrained-random-verification.md)
- Planned, passing, failing, unexecuted and inconclusive random runs, generation failures, acceptances, comparisons and unmatched items
- Continuous regression launch, completion and result collection, unexecuted and flaky tests per configuration, resource and license waits, execution cost, and confirmation that the broader regression used the final revision
- Actions on random regression gaps, failure reproduction details, minimized cases and post-fix checks
- For ATPG or fault injection, measurement formulas, classifications and excluded counts
- Mutation plan revision and mutant list, pass status of the original, counts and reasons for detected, missed, equivalent, inapplicable, invalid and incomplete cases, the denominator, and results before and after improvement. [Measuring detection capability](../method/mutation-verification.md)
- Open specification, design, manufacturing and evaluation issue IDs, with residual risk

Report waiver counts separately from technical passes. To accept a product-wide requirement, verify that every applicable mandatory configuration satisfies it.

## Waivers

- Waiver ID and related requirement or item IDs
- Unmet technical status and supporting evidence
- Stage, product, configurations, corners and revisions covered by the waiver
- Impact, residual risk and mitigation
- Owner and deadline for resolution, or conditions under which approval expires
- Authorized approver, date and approval record

Record the waiver as unapproved until approval is obtained. If the target revision or assumptions change, reassess the scope and obtain renewed approval.

## Impact of changes since the last baseline

- Change ID, before and after revisions, and reason
- Affected requirements, checks, constraints, configurations and physical data
- Reassessment of verification scope, domains, connections, fault models, software, code coverage exclusions and integration tests
- Added or changed features and reassessment of the interaction matrix, higher-order cross targets and exclusions
- Effects of changed formal assumptions, initial state, abstractions, decomposition or tools, and reassessment of dependent proofs and integration assumptions
- Invalidated evidence and waivers
- Checks rerun and run IDs
- Results retained, justification for finding them unaffected and approval
- Reconciliation of the final deliverables

## Final decision

- Decision: **Unapproved**. The approver records approved, conditionally approved or deferred.
- Conditions, residual risks and mandatory items for later stages
- Final decision approver, date and approval record
