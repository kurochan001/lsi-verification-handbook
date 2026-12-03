# Cross-coverage model and verification results

[日本語](interaction-coverage-plan.ja.md)

Use this template with the [feature interaction verification guide](../method/feature-interaction-verification.md). Copy it for each product, IP and group of interacting features. Version the model, existing tests, additions for missed targets and comparison results. The fields below await review, results and approval. Use the measurement tool's own input format for automated runs.

For selection criteria and a worked example, see the [cross-coverage test selection walkthrough](../method/cross-test-selection-walkthrough.md).

## 1. Scope and input revisions

- Record ID and revision, creation date, author and reviewer
- Product, IP, development stage, related requirement IDs and revisions
- Revisions of the specification, block structure and interaction matrix
- RTL, checker, monitor and coverage model revisions and hashes
- Required configurations, parameters, modes and applicable instances
- Clock, reset and power domains, and definitions of acceptance, completion and cancellation
- References to the original verification plan, mandatory targets, known bugs and mutation campaign

## 2. Factors, levels and constraints

Select factors from areas that interact. Include initial state, operation, competing activity, temporal relationships, exceptions and recovery, as well as configuration settings.

| Factor ID and type | Levels, representative values and boundaries | Reason for grouping and related requirements | Operation sequence to establish the condition | Observation point and sampling conditions |
| --- | --- | --- | --- | --- |
| To complete | To complete | To complete | To complete | To complete |

- Versioned constraints on legal behavior from the specification or environment contract
- How to confirm that values for the remaining factors and an operation sequence can realize each combination
- Separate negative targets for checking prohibited operations
- Treatment of unimplemented behavior, missing tool support, unreachable targets and unresolved specifications
- Evidence for exclusions or unreachability, applicable configurations, assumptions, initial state, abstractions, review and approval

The current RTL failing to reach a condition is insufficient justification for excluding it. If you remove prohibited rows after generation, remeasure coverage against the set of combinations permitted by the specification.

## 3. Interaction strength, priority groups, timing and target sets

Choose the scope from the specification and the risks. Pairwise coverage alone is insufficient as a universal completion criterion. Retain existing mandatory targets, critical boundaries and reproductions of known defects.

| Target group ID | Factors, interaction strength and timing | Selection rationale | Configuration and instance | Target count and required hits | Target set location and revision |
| --- | --- | --- | --- | --- | --- |
| General scope — to complete | Undecided | To complete | To complete | Undecided | Unregistered |
| Priority scope — to complete | Undecided | To complete | To complete | Undecided | Unregistered |
| Temporal relationships — to complete | Undecided | To complete | To complete | Undecided | Unregistered |

Report groups with different interaction strengths separately. Keep distinct denominators for targets with different meanings. Direct comparison of coverage rates requires equivalent target sets and constraints, even when two models have the same target count.

### 3.1 Choosing which conditions to retain or represent

Fix mandatory conditions first. State which other conditions a representative case can cover and where the evidence for doing so is insufficient. Keep unselected legal combinations visible as unverified.

| Condition or target group ID | Decision (mandatory, representative, separate item or undecided) | Requirements, dependencies and fault impact | Combinations, strength and operation sequence retained, with rationale | Unselected scope, residual risk and reevaluation criteria |
| --- | --- | --- | --- | --- |
| To complete | Undecided | To complete | To complete | To complete |

- How existing mandatory requirements, configurations and crosses are preserved
- Reasons for retaining higher-order combinations, simultaneous operations, boundaries, interruption and recovery
- Test IDs retained for repetition count, concentrated load or known defects even if they add no new target
- Combinations excluded by specification or environmental constraints, and illegal cases to verify separately
- Decisions that still lack evidence, owner, deadline and review record

## 4. Mapping existing tests and proposing additions

| Target ID and model revision | Configuration and instance | Existing test, case ID and run ID | Evidence of actual acceptance, preconditions and timing | Associated checker, completion and verdict | Reason for the gap and additional stimulus |
| --- | --- | --- | --- | --- | --- |
| To complete | To complete | Unregistered | Unchecked | Unevaluated | To complete |

- Initialization, operation sequence, environmental responses, conditions and seed for each additional case
- Newly checked targets, estimated or measured costs and the reason for the proposed order
- Execution priority, tie-breaking criteria, and how to recalculate new and overlapping targets
- End condition that permits the last required comparison and response to complete
- Review record for the requirement-to-test mapping

A shared feature name alone does not establish a mapping. For a particular conflict or ordering, link the necessary events and verdict in the same scenario. Represent targets with different preconditions, such as PENDING=0 and PENDING=1, as distinct targets.

## 5. Planned, reached and passed targets

For a given model revision, target group, configuration and instance, use the number of applicable targets as the denominator. Count distinct target IDs in each numerator.

| Aggregation unit and revision | Applicable targets | Planned / applicable | Observed as reached / applicable | Passed with a completed check / applicable | Missed targets and original evidence |
| --- | --- | --- | --- | --- | --- |
| To complete | Undecided | Not counted | Not counted | Not counted | Unregistered |

- Target IDs and runs for unreached, failed, inconclusive, unexecuted and undecided items
- Excluded target IDs, justifications and approvals, and target sets before and after the change
- Checker enable state, antecedent and comparison counts, outstanding responses and unmatched items
- Run IDs included in the aggregate and evidence that model, inputs and applicability match
- Failures on the same target in other runs, unresolved defects and recheck results

When targets are undefined or the set is empty, report the count and reason. An empty set cannot establish 100% verification. Status categories can overlap, so their sum may differ from the target count. Retain failed targets in the denominator and record failures even when another run passes. Confirm that the checker completed for every required hit.

## 6. Comparing the original and proposed methods

Hold RTL, model, required configurations, goals, checkers and load conditions fixed. Record any differences in inputs or conditions.

| Measure | Original method | After additions or selection | Differences, rationale and measurement method |
| --- | --- | --- | --- |
| Generated rows, test count, run count and RTL clock cycles | Unmeasured | Unmeasured | To complete |
| CPU time and wall-clock time | Unmeasured | Unmeasured | To complete |
| License use and measured peak memory | Unmeasured | Unmeasured | To complete |
| Effort for modeling, generation, build, collection and failure analysis | Unmeasured | Unmeasured | To complete |
| Mandatory goals, configurations and effective checks retained | Unchecked | Unchecked | To complete |
| Detection of known bugs and representative mutations by the expected checkers | Unchecked | Unchecked | To complete |

Measure runtime and cost directly. Reducing the number of rows does not establish a proportional saving. Record the cost of the comparison runs separately. A launch or compilation failure supplies no evidence that a checker detected a design fault.

## 7. Regression, adoption and reevaluation

- Target sets, manifest and mandatory configurations for change-triggered, nightly and pre-sign-off runs
- Budget, time limits and how to record unexecuted or inconclusive items when the run is cut short
- Timing and results of broader regressions
- When evidence expires or can be reused after specification, RTL, model, constraint or checker changes
- Missed targets and residual risks, responsible owner, deadline and reevaluation criteria
- Adoption decision — **unevaluated**. Record adoption, conditional adoption or deferral and the rationale.
- Reviewer, method, date and decision record from the person authorized to approve
- Corresponding item ID in the [sign-off record](signoff-record.md)

For an APB plus interrupt design, see the [pilot plan](../feature-interaction-coverage-proposal.md#7-first-attempt-apb-and-interrupt-combination-example). The [local comparison example](../../examples/local-apb-irq-coverage/README.md) implements that plan. Record the model description, evidence from actual runs and product adoption decision separately.
