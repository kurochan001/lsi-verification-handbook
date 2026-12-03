# Reducing verification combinations, configurations and runs

[日本語](verification-reduction.ja.md)

This guide expands Sections 4.4 and 9.14 of the [General verification procedure](spec-to-verification-method.md). When input values, configurations, event sequences, tests, seeds, and mutations increase, reduce parts that redundantly confirm the same objectives. Trace the goals to retain, the scope to omit, and the rationale, distinguishing this from mere execution termination.

The following procedure was developed for this repository. This is not a result demonstrating the validity of reduction in a product. In this document, reducing the scope and execution count of functional verification is called "reduction." ATPG fault collapsing groups equivalent and related faults. Its targets and its coverage denominator differ from those used for verification reduction.

## 1. Distinguish what to reduce

| Method | What to reduce | Basis for application and items to retain |
| --- | --- | --- |
| Equivalence partitioning and boundary values | Enumeration of all input values | Define categories that result in the same processing, and retain each category and its boundaries |
| Pairwise/t-way and variable strength | Cartesian product of all axes | Cover valid combinations of the selected strength. Retain important higher-order dependencies separately |
| Symmetry and representative configurations | Iteration of similar channels and parameters | Basis for preservation of the same properties under substitution and configuration changes, and inspection of connected and asymmetric parts |
| Organization of state and event sequences | Unrestricted order and length | Retain necessary state transitions, races, histories, and iteration boundaries |
| Reduction of the test set | Duplication of tests that verify the same goal | Mapping of requirements, checkers, detection capabilities, and configurations, and re-execution after reduction |
| Regression selection due to change impact | Execution scope for each change | Selection based on dependencies, and the point at which broad regression is performed |
| Seed selection based on coverage | Random execution with high duplication | Mandatory goals, reproduction of known bugs, load conditions, and diversity of exploration |
| Abstraction and partitioning in formal verification | State space handled | Property-preserving mappings, invariants, and proof obligations across partitions |
| Organization of faults and mutations | Iteration of injections with the same purpose | Do not equate based solely on identical detection results; retain evidence of behavioral differences and grounds for equivalence |

Track test prioritization, parallel execution, and migration to faster tools separately from reductions in verification scope. Regardless of the method, requirements are not deleted, nor are unexecuted items moved to pass status Indicates the scope confirmed with representative cases and the scope that remains unconfirmed

## 2. Equivalence partitioning and boundary values

Group inputs that are expected to produce the same processing, response, and state transitions according to the specification, and select representatives. Since processing switches at boundaries, verify the boundary values and the values immediately before and after them. [ASTQB's ISTQB textbook](https://astqb.org/4-2-black-box-test-techniques/) also covers equivalence partitioning and boundary value analysis. Passing with representatives does not mathematically prove that all values within the partition are correct, so review the basis for the partition.

In LSI design, do not partition solely based on the magnitude of numerical values.

- FIFO occupancy at empty, one entry, one short of full, and full. At minimum depth the categories overlap. Count a shared target only once.
- Length and address: minimum and maximum, values outside the allowed range, alignment, burst and page boundaries, wrap.
- Data: all-zeros, all-ones, walking-one/walking-zero, and values that can distinguish the most significant bit, sign, and byte lane.
- Timing differences: immediately before acceptance, simultaneous, immediately after, and the timeout boundary. If the classification changes due to clock ratio, phase, or capture window, expand them separately.

Group intermediate values together only if the grouping preserves relevant differences in bit position, signedness, address decoding, and ECC behavior. If a response to an illegal value is required, retain that category as well. Covering interactions among multiple functions is not achieved by using only boundary values.

## 3. Reduce exhaustive combinations with t-way coverage

[Worked example of selecting cross-coverage conditions](cross-test-selection-walkthrough.md) shows how to choose the interaction strength and which conditions to prioritize. Separate the two-factor normal range, conditional higher-order full combinations, temporal relationships, and stress tests to be retained, and explicitly indicate unselected valid conditions.

Define the categories and validity constraints for each factor and value, and determine the required strength t. Pairwise is a method that covers all combinations of values for any two factors at t=2. Variable-strength plans that apply t=3 or higher or full combinations only to important parts can also be used. [NIST combinatorial testing](https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software) and [ACTS distribution information](https://csrc.nist.gov/Projects/Automated-Combinatorial-Testing-for-Software/Downloadable-Tools) cover constraints and variable-strength combinations. Do not reuse detection results from software as LSI guarantees or reduction rates.

It is also possible to use orthogonal arrays. Verify that the selected array corresponds to the number of factors, levels, and required strength; when handling factors with different levels or forbidden conditions, also consider constrained covering arrays. Do not omit inspection of the required combinations simply because an orthogonal array was used.

In constrained cases, target only those combinations of t-factor values for which values can be assigned to the remaining factors to satisfy the overall constraints. Since simply deleting test cases containing forbidden conditions after generation may result in loss of required combinations, re-inspect for validity and combination coverage. Tests that verify error responses for forbidden operations are kept in a plan separate from the constraints that generate valid combinations.

### Example explanation for 3 factors

Assume that A, B, and C each take values of 0 or 1, and all 8 combinations are valid. The following four rows cover the four value pairs for each of A × B, A × C, and B × C, for a total of 12 two-factor targets.

| Case | A | B | C |
| --- | --- | --- | --- |
| P0 | 0 | 0 | 0 |
| P1 | 0 | 1 | 1 |
| P2 | 1 | 0 | 1 |
| P3 | 1 | 1 | 0 |

The eight lines can be reduced to four, but defects that occur only when `A && B && C` is true cannot be detected. If that condition is important, add a line that directly targets 111. Even with five lines, it does not mean that the remaining three-factor combinations have been verified. If all three-factor interactions are required, retain all eight combinations.

This is an example illustrating combination selection, not the DUT execution results. This is not a proposal to reduce [The 12 cross targets for existing interrupts](feature-interaction-verification.md) and [16 functional targets](functional-coverage.md) to match this example.

<a id="4因子3水準の説明例"></a>

### Example of a 4-factor, 3-level description

If there are 4 unconstrained factors A, B, C, and D, each with 3 levels (0, 1, 2), the total combinations are `3^4 = 81` rows. By varying a and b from 0 to 2, and setting `A=a`, `B=b`, `C=(a+b) mod 3`, and `D=(a+2*b) mod 3`, the following 9 rows can include all level pairs for any 2-factor combination.

| Case | A | B | C | D |
| --- | --- | --- | --- | --- |
| P0 | 0 | 0 | 0 | 0 |
| P1 | 0 | 1 | 1 | 2 |
| P2 | 0 | 2 | 2 | 1 |
| P3 | 1 | 0 | 1 | 1 |
| P4 | 1 | 1 | 2 | 0 |
| P5 | 1 | 2 | 0 | 2 |
| P6 | 2 | 0 | 2 | 2 |
| P7 | 2 | 1 | 0 | 1 |
| P8 | 2 | 2 | 1 | 0 |

The goal for 2 factors is 6 factor pairs × 9 level pairs = 54 items. Even if these are covered by 9 rows, it does not mean that all combinations of three or more factors or dynamic state transitions are covered. If multiple operations or configuration changes are required for success, calculate the number of generated rows, the number of RTL test files, the number of executions, the number of clocks, and the actual cost separately.

For example, if C=0 and D=0 are prohibited and only P0 is removed, the goal for A=0 and B=0 is lost. The target remains feasible, for example with C=1 and D=1, so it must stay in scope. After adding constraints, recalculate the set of feasible targets and coverage by selected cases.

This is a mathematical explanation of the finite model, not an example measuring the RTL reduction effect. The operation of adding only deficiencies from existing tests follows [Section 4.3 of Inter-functional Cross-Verification](feature-interaction-verification.md#43-selecting-additions-from-the-coverage-status-of-existing-tests).

## 4. Symmetry and Representative Configurations

For multiple channels of the same RTL, if properties are preserved under channel number permutation, consider a plan to aggregate detailed tests of individual channels into a representative channel. However, if there are differences in fixed priority, different address/interrupts, mask/permissions, clock/power/placement, those parts are not treated as identical. Retain verification of connections and settings for each instance, and concurrent operation on shared resources.

Parameters are not always sufficient with only minimum, typical, and maximum values. Examine width 1, depth 1, powers of two/non-powers of two, boundary conditions where address width changes, and presence/absence of options. For example, passing only at depth 16 does not confirm that pointer handling at depth 3 has been verified. Generalize from a representative only if there is evidence that the relevant behavior varies monotonically or stays the same across the range from the smallest to the largest configuration.

Record the mapping between the representative and omitted configurations, the specification/structural basis, the properties to be preserved, the inspection of asymmetric parts, and the approval. Retain the requirement rows for mandatory configurations and indicate which representative evidence and analysis support each row. If the basis is undetermined, that configuration remains unverified.

## 5. Organize event sequences and state spaces.

Model the value combinations of events separately from their occurrence order, intervals, and interruptions. Instead of an unrestricted sequence of all events, target the necessary states and transitions, the states before and after transitions, races, error recovery, and paths with specific histories. If necessary, use a t-way approach that includes ordering. [NIST event sequence testing](https://csrc.nist.gov/Projects/automated-combinatorial-testing-for-software/combinatorial-methods-in-testing/event-sequence-testing)

Traversing each state transition once can miss counter overflow, FIFO wraparound, prolonged starvation, or work that accumulates or leaks over time. Determine the required number of iterations, history length, and load intervals from the specification and assumed errors. When aggregating the order of independent operations to one side, verify the basis that there is no impact on shared state, buses, notifications, and timing.

In formal verification, consider cone of influence, abstraction, auxiliary invariants, and assume-guarantee partitioning. Do not generalize the pass of a model with reduced data width or FIFO depth to a larger implementation without justification. See [Formal verification procedure](formal-verification.md#4-models-abstraction-and-proof-partitioning) for the conditions and proof dependencies needed to preserve safety and liveness.

<a id="6-リグレッションテストとseedを縮約する"></a>

## 6. Reduce regression tests and seeds

### 6.1 Select based on test-to-requirement mapping

For each test, map the requirements, configuration, and goals, the checkers executed, the conditions that actually passed comparison, reproduction of known bugs, detected mutations, load, and execution cost. Even tests that achieve the same code coverage are not necessarily redundant if their reference values, order, or checkers differ.

Select a set of tests that covers the set of mandatory goals; organizing them as a set cover is also applicable. For example, suppose T1 checks G1 and G2, T2 checks G2 and G3, and T3 checks all three. Judging by these recorded goals alone, T3 covers the full set. However, verify that there are no checkers, boundaries, loads, or known bug reproductions specific to only T1/T2. If independent verification of the same goal via a different method is required, retain it as a goal for that method.

When using a greedy approach that selects based on the number of additional goals relative to measured time, this does not guarantee a minimal solution or the same bug detection capability. After reducing the test set, cross-check the mandatory targets, configurations, and checkers. Use representative [Mutation](mutation-verification.md) or reproduce known defects to check for a loss of bug-detection capability. Retain original tests in a history-preserving and re-executable form.

Aggregation here refers to selecting a set to execute in short regressions, etc. Do not delete or permanently exclude original tests solely because they passed in the past. For cases that run less or more often, track the next broad regression, the most recent run, and how long each case has gone without running. When a specification change or replacement case justifies consolidating or retiring tests, review preservation of requirements and detection capability, and retain the original ID, replacement, and rationale. See [Operational examples of retention and frequency modification](random-search-management.md#do-not-use-past-pass-results-as-a-reason-for-permanent-exclusion).

### 6.2 Select execution scope based on change impact

Select requirements and tests affected not only by RTL dependencies but also by shared packages, generators, bus domain boundaries, checkers, assumptions, constraints, and tool/software changes. Past dynamic reachability information alone may fail to capture the impact of newly created paths, so use it in conjunction with dependency and specification diffs. Expand execution for changes with insufficient selection rationale.

Determine in advance the targets and activation conditions for short regressions at the time of change, periodic broad regressions, and mandatory regressions before sign-off. Do not treat the pass of a previously executed small set as the pass of the entire broad regression. Record separate justification for why the old evidence to be reused is unaffected by changes.

Link actual startup, distribution, resource control, result cross-checking, and re-execution to the [Continuous regression](continuous-regression.md) procedure. Record the planned reduced set in the manifest and reconcile it with the cases CI actually ran.

In [Entry point for selecting execution targets from Git diffs](../../tools/AFFECTED.md), select affected examples from the reviewed dependency ledger and perform actual execution and auditing. Use all examples for common inputs or unknown dependency changes. Record when a documentation-only change ran no circuits. Maintain the nightly run of all examples.

### 6.3 Select seeds and long-running tests

Retain seeds that detect new goals or mutations, reproduce known bugs, and cover boundary, high-load, and long-duration tests to reduce redundant executions. At the same time, retain the exploration framework for new seeds. Do not assume that values, order, and history are identical based solely on the information that the same bin was reached.

Refer to [Management of random search](random-search-management.md) and [Exercise for classifying inputs](random-search-management-walkthrough.md#1-classify-duplicates-in-fifo-input-generation) for the unit of deduplication, ledger design, reproduction conditions, and methods for retaining failure cases as fixed regressions. Deduplication of inputs alone does not skip verification of the modified DUT or mandatory regression of known bugs.

When the search reaches few new targets, this saturation is a reason to reconsider the search strategy. It neither proves the absence of bugs nor supplies a universal stopping criterion. If the budget is exhausted, report the planned scope and unexecuted items. When reducing the number of seeds and the length of each run, fix the remaining load, observation period, and handling of incomplete items at termination.

## 7. Organize the targets for faults and mutations

Check that the same changes with the same meaning at the same location are not generated redundantly. When representing based on structural and property equivalence, preserve the applied inputs, initial states, observation points, configurations, and their mapping to the original targets. "Detecting both in a single test" alone does not imply equivalence under all conditions.

Treat short checks performed with only representative mutations and evaluations of a broad mutation set as separate campaigns. Report the sample size, representation by type, hierarchy, and requirement, and which items remain unevaluated. A detection rate for the sample cannot be reported as a detection rate for all mutants. Map the classification and denominator to [Mutation testing](mutation-verification.md#5-aggregate-detection-rates-and-incomplete-results).

## 8. Record the rationale and execution results of the reduction.

For each reduction, record the following in the plan.

- Reduction ID, version, target requirements, configurations, and goals; original set, generation rules, and scale.
- Targets to reduce, selection rules, and reasons for the equivalence classes, representatives, interaction strength, and dependencies.
- Correspondence between the retained set and the representatives, proofs, or other tests that support each excluded target.
- Required boundaries, higher-order interactions, error/recovery, connection/asymmetric parts, and long-duration/load tests.
- Original and post-reduction target counts, measured costs, maintenance of required goals, and mutation/known bug detection results.
- Scope not guaranteed by this method, unverified items, residual risks, review, and approval.
- Timing of broad regression execution, changes that invalidate reduction decisions, and responsibility for re-evaluation and re-execution.

Even if the number of tests is reduced, execution time may increase due to setup time or aggregation into a single long test. Measure the number of tests, computational resources, wall-clock time, and burden of failure analysis separately. If the definition of the goal or the denominator is changed, do not directly compare with the rate before the change.

Preserve the rule that all checks in an AND group must pass in the same run. Do not create evidence that the full regression before reduction passed under the same conditions by patching together partial execution passes. Link the results and the basis for reusing evidence to [Sign-off record](../templates/signoff-record.md).

### Map the goals to be maintained before and after reduction.

In addition to the rationale for representative selection, confirm that boundaries, higher-order interactions, and detection power are maintained after reduction.

```mermaid
flowchart TD
  accTitle: Map the goals to be maintained before and after reduction.
  accDescr: In addition to the rationale for representative selection, confirm that boundaries, higher-order interactions, and detection power are maintained after reduction.
  A["Original requirements, configurations, and test sets"] --> P["Rationale for equivalence partitioning, symmetry, t-way, etc."]
  P --> R["Mapping table of representatives and items to be omitted"]
  H["Boundaries, high-risk higher-order combinations, and known defects"] --> K["Mandatory items to retain after reduction"]
  R --> V["Execute and cross-check the reduced set"]
  K --> V
  V --> E["Re-evaluate targets, detection power, and residual risks"]
```

Covering all pairs of factors does not guarantee detection of every defect involving three or more factors. Retain changes that invalidate reduction decisions and re-evaluation conditions.


## 9. Procedure for starting small

```mermaid
flowchart TD
  accTitle: Reduce verification scale while maintaining mandatory goals.
  accDescr: Fix the original targets and mandatory goals, and determine the basis for abstraction and the checks to retain. Verify coverage and detection capability after reduction, if insufficient, review the selection.
  F["Fix the original set, mandatory goals, and known bugs."] --> R["Define equivalence classes, interaction strength, representatives, and dependencies"]
  R --> S["Select tests, configurations, and seeds to retain"]
  S --> V["Reconfirm mandatory goals, checkers, boundaries, and detection capabilities"]
  V --> J{"Verify that the rationale for reduction and confirmation results are aligned"}
  J -- "No" --> R
  J -- "Yes" --> P["Approve and record the scope of omission, residual risks, and expiration conditions"]
  P --> E["Operate targeted regression and the planned broad regression"]
  E -- "Changes to specifications, configurations, and implementations" --> F
```

Retain the goals covered by representative tests and the mappings for omitted targets These checks document the rationale and residual risks. They need not constitute a mathematical proof of unchanged defect-detection capability after reduction.

1. Fix mandatory requirements, configurations, important boundaries, and reproduction of known bugs.
2. Start by partitioning values into equivalence classes and identifying independent Cartesian products.
3. Retain all combinations for small important regions; use constrained t-way for large regions.
4. Select representative configurations, tests, and seeds, and verify maintenance of targets, checkers, and detection capability.
5. Measure execution cost and unverified scope, and link to broad regression and re-evaluation upon changes.

This is not a procedure that demands the same reduction rate for all products. Retain important combinations when their omission cannot be justified and restrict the scope of reduction accordingly.

## 10. Primary sources

- [ASTQB ISTQB Foundation Level textbook](https://astqb.org/4-2-black-box-test-techniques/) covers equivalence partitioning and boundary value analysis.
- References for test selection using strength, constraints, and variable strength. [NIST combinatorial testing](https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software), [Explanation of covering arrays](https://math.nist.gov/coveringarrays/coveringarray.html), [Distribution information for ACTS, etc](https://csrc.nist.gov/Projects/Automated-Combinatorial-Testing-for-Software/Downloadable-Tools).
- Reference for goals handling order. [NIST event sequence testing](https://csrc.nist.gov/Projects/automated-combinatorial-testing-for-software/combinatorial-methods-in-testing/event-sequence-testing).

The applicability conditions for LSI verification, regression procedure, record fields, and worked three-factor example were developed for this repository. This guide records no installation or execution of a combinatorial generator or a regression-selection tool.

## Executable comparison examples

In [Regression reduction comparison](../../examples/local-reduction/README.md), execute full selection, target-only selection, and stress retention for the explanatory IRQ circuit. After all training runs pass, select tests and run the selected set afresh to cross-check 19 targets and mutation detection. Indicates the significance of retaining important stress tests, including configurations that overlook history-dependent bugs even when targets are the same. This is an execution example regarding test set selection, distinct from the t-way example in Section 3 of the main text.

Record the number of candidates, number of check cycles, simulation time, and learning/build burden separately. Since the execution volume of the comparison itself increases, introducing this comparison does not mean that regression costs decrease simply by its introduction.

## An example of selecting additions from APB cross-models and existing tests

The [APB and interrupt comparison example](../../examples/local-apb-irq-coverage/README.md) treats per-source two-factor coverage, all specified priority combinations, and timing relationships as separate target groups. Select cases that fill observed gaps using results from existing cases and additional candidates. Keep existing boundary and random cases and the 44/45 goals, newly execute all candidates and post-selection cases, and compare the goals, detection of six types of misimplementations, and execution volume.

Also save the cost of learning and comparing all candidates. Fewer cases need not mean proportionally fewer cycles or shorter runtime. This comparison does not establish a speedup over the original APB regression. Read as results within the teaching materials with the model and measurement conditions aligned.
