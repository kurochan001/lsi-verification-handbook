# Worked example: selecting cross-coverage combinations and turning them into test cases

[日本語](cross-test-selection-walkthrough.ja.md)

Combining all functions, states, settings, and timings increases the item count, making it difficult to judge what should be retained. This document demonstrates the **Determine mandatory conditions from requirements and dependencies, represent the normal range, and select tests to cover unmet areas** procedure. The objective is to create a verification item table that explains the reasons for selecting conditions and the ranges that were not selected.

Read this guide after [Worked example: deriving verification items from a specification](spec-to-test-items-walkthrough.md). The walkthrough applies [Interaction verification procedure](feature-interaction-verification.md) and [Reducing the verification space](verification-reduction.md) to selection decisions and numerical examples. Use [Cross-model template](../templates/interaction-coverage-plan.md) for records.

## 1. Select the conditions to verify and the tests to execute separately

First decide the conditions that must be verified, then select the tests that verify them. If you trim the tests before defining mandatory conditions, deriving those conditions from what remains can hide omissions.

| Items to select | Items to decide | Basis for judgment |
| --- | --- | --- |
| Cross-target areas | Which functions, states, and settings have dependencies | Shared states and resources, control and data dependencies, priority, interruption, and recovery |
| Mandatory verification objectives | Which combinations to verify: all combinations, two-factor, targeted higher-order combinations, sequences, and time windows | Specifications, critical failures, important boundaries, known defects, and configuration differences |
| Test suites to execute | Which cases, operation sequences, and seeds satisfy the mandatory objectives | Actual reachability, valid judgments, newly satisfied objectives, and execution costs |

A single test can verify multiple targets, and verifying a single target may require multiple operations. Distinguish between the number of targets, the number of generated configuration lines, the number of tests, and the number of execution clocks.

```mermaid
flowchart TD
  accTitle: Flow for selecting cross-targets and tests
  accDescr: Build a model from dependencies and fix mandatory higher-order conditions and timing relationships. Use representative cases for normal operation. Select additional cases for missed targets using the results of existing checks. Review deficiencies after execution.
  D["Define <br/> factors, levels, and constraints from dependencies and requirements"] --> K["Fix mandatory conditions<br/>Higher-order interactions, boundaries, and timing<br/>Identify tests to retain"]
  K --> N["Representative coverage within normal ranges<br/>Mapping existing evidence to uncovered items"]
  N --> A["Select and execute additions<br/>Verify reachability, correctness, and cost"]
  A -- "Insufficient" --> N
  A -- "Verification of mandatory conditions completed" --> R["Record selection rationale, scope of omission, and<br/>remaining risks"]
```

## 2. Narrow the interaction scope before adding factors

Even for arithmetic examples without constraints, dividing 8 factors into 4 levels each results in a full Cartesian product of 4^8 = 65,536 rows. The 2-factor objective for the same model becomes 28 factor pairs × 16 level pairs = 448 objectives. Because a single row can cover multiple targets, 448 targets are not counted as 448 tests. On the other hand, merely lowering the order does not justify omitting important higher-order conditions.

First, instead of generating the full Cartesian product from the list of function names, identify regions that act on the same state and resources. For example, organize "interrupt hold/clear/enable", "FIFO push/pop/full", and "DMA ownership/complete/reset" respectively. Shared buses and notification paths spanning regions are linked separately.

Next, divide each factor into levels where the expected result changes. For FIFO occupancy, use empty, one entry, nearly full, and full. For timing, consider just before acceptance, coincident with acceptance, and just after. If there is no basis for grouping intermediate values, and if behavior changes at counter width or transfer boundaries, add divisions.

| Determine | Retain evidence | Evidence required for omission or representative sampling |
| --- | --- | --- |
| State and value categories | Boundaries where expected results change, state transitions, overflows, and capacity limits | Items to confirm the range of identical behavior and its boundaries |
| Third or higher-order factors | Modes and permissions that alter conflict priority, results, or observations | Explanation that properties are preserved despite changing the factor, and separate checks |
| Instance configuration | Differences in wiring, width, priority, wait, domain, etc. | Basis for symmetry/equivalence and checks of asymmetric parts |
| Timing | Concurrent acceptance, adjacent operations, just before/during/just after deadline, interruption/resumption | Operation sequences that maintain required intervals, iterations, and state transitions |

### Keep difficult cases visible when defining constraints

A valid partial combination is a combination that, when supplemented with the remaining factors and operation sequences, satisfies the specification and environment contract. Do not exclude based solely on the current stimulus generator's inability to produce them or the current RTL's inability to reach them.

- Assuming that no event occurs when IRQ is masked removes an important specified case: events must still be retained while the interrupt is masked.
- The constraint 'do not reset during processing' cannot be used if there is a requirement to interrupt and resume processing.
- Divide operations prohibited by the specification into normal-range constraints and error-case items that verify rejection, errors, and recovery.
- Make conditions not specified by the specification into specification issues. Do not classify as unreachable or verified.

When prohibited rows are deleted after generation, re-measure whether the remaining rows cover all necessary valid combinations. Review whether hidden boundaries or higher-order conditions exist when adding constraints.

## 3. Select mandatory conditions and where to use pairwise coverage

### 3.1 Preserve mandatory conditions first

Answer the following questions in concrete terms to choose the interaction strength. Do not stop at explanations like "A, B, and C are important"; write **What is lost in which state and which factors change the result**.

| Questions and indicators | Examples of items to select |
| --- | --- |
| Whether the specification specifies priorities, concurrent operations, and recovery results | Directed items that combine relevant states, operations, and modes |
| Whether it leads to data loss, double processing, privilege escalation, or deadlock | Higher-order conditions that cause critical failures, and all combinations of small critical areas |
| Whether expectations or observability change due to a third factor | Crosses of three or more factors including that factor, and observation of internal states during masking |
| Whether states switch at boundaries, resets, cancellations, and retries | Immediately before switching, simultaneously, immediately after switching, and the first operation after recovery |
| Whether it relies on known defects, immediately after fixes, long history, or load concentration | Reproduction tests, boundaries of repetition counts, and retention of long stress tests |
| Whether there is no basis for generalizing to other functions and configurations | Keep the target, or add items to verify the basis |

### 3.2 Choose the interaction strength for the normal range

For each pair of selected factors, pairwise coverage places every legal pair of levels in the test set while using fewer rows for the normal operating range. However, low-order coverage alone cannot verify high-order interactions. [NIST combinatorial testing](https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software) uses a specified interaction strength. It gives no basis for choosing strength two throughout an LSI.

| Scope | Adopted approach | Record the decision |
| --- | --- | --- |
| Small, critical areas | Retain all combinations of the defined categories | Mapping of requirements, critical faults, and boundaries |
| Normal, broad areas | Use a justified interaction strength, such as constrained pairwise coverage | Factors, levels, target sets, excluded higher-order conditions, and residual risks |
| Areas with higher-order dependencies | Raise the strength for selected factor groups and keep all combinations under specified conditions | Explicitly state the premise to be fixed, the target factor groups, and the required combinations |
| Order, interruption, and long iterations | Make operation sequences, time windows, and iteration boundaries separate objectives | Criteria for acceptance, state, intervals, and observations until completion |

Even if the occurrence frequency is low, conditions that are mandatory per specification or lead to critical failures are retained. Even when severity and detection difficulty are scored, mandatory conditions are not removed based solely on those scores. Areas without evidence are left with an owner and deadline as undetermined.

## 4. Numerical example: Important 4-factor conditions are missed even when 2 factors are covered

From here, we use the same 4 factors as [APB + interrupt selection example](../../examples/local-apb-irq-coverage/README.md). Start with one interrupt source and one wait configuration. Observe a W1C transfer that completes normally while reset is deasserted. Clear pending and enable bits for all other interrupt sources, then check the selected source and IRQ.

| Factor | Levels and observation points |
| --- | --- |
| P | Pre-update PENDING for W1C acceptance edge: 0 or 1 |
| M | Pre-update IRQ enable: 0 = masked, 1 = enabled Factor name in the execution example is `mask` Do not change during observation in this example  |
| E | Events accepted on the same edge: 0 or 1 |
| C | Target bit for W1C write that completed normally: 0 = do not clear, 1 = clear |

The specification gives the event priority. After the update, the state is `P_next = E OR (P AND NOT C)` and the IRQ for the selected source alone is `P_next AND M`. M does not suppress state updates The full combination of 4 factors is 2^4 = 16 combinations; the 2-factor target is 6 factor pairs × 4 level pairs = 24 targets.

### 4.1 Consolidate normal-range candidates into 5 rows

The following is a set of rows created for explanatory purposes. This figure does not count complete tests that include initialization, bus transfers, and observation.

| Row ID | P | M | E | C | Expected P_next | Expected IRQ |
| --- | --- | --- | --- | --- | --- | --- |
| C01 | 0 | 0 | 0 | 0 | 0 | 0 |
| C02 | 0 | 1 | 1 | 1 | 1 | 1 |
| C03 | 1 | 0 | 1 | 1 | 1 | 0 |
| C04 | 1 | 1 | 0 | 1 | 0 | 0 |
| C05 | 1 | 1 | 1 | 0 | 1 | 1 |

These 5 lines cover all 24 two-factor targets. However, there is no **P=1, M=1, E=1, C=1**. For example, a bug that incorrectly prioritizes clear only when these four conditions are met cannot be detected in these 5 lines. Since P=0 in C02 and M=0 in C03, the same conditions are not met.

### 4.2 Add Focus Areas

Suppose loss of pending state, confusion between masking and retention, and event/clear contention are important. As in the existing APB example, select **Assuming P=1, all 8 combinations of M×E×C** as the priority target. Since the focus target satisfied by C01 through C05 is 3/8, add the following 5 lines.

| Row ID | P | M | E | C | Expected P_next | Expected IRQ |
| --- | --- | --- | --- | --- | --- | --- |
| C06 | 1 | 0 | 0 | 0 | 1 | 0 |
| C07 | 1 | 0 | 0 | 1 | 0 | 0 |
| C08 | 1 | 0 | 1 | 0 | 1 | 0 |
| C09 | 1 | 1 | 0 | 0 | 1 | 1 |
| C10 | 1 | 1 | 1 | 1 | 1 | 1 |

Record P=1 fixed in the focus area without omission. This policy is a conditional three-factor full combination, differing from specifications that cover every three-factor subset of four factors or all 16 combinations of four factors.

| Planned coverage | Five normal candidate rows | Ten rows with added focus |
| --- | --- | --- |
| Two-factor target | 24/24 | 24/24 |
| M×E×C at P=1 | 3/8 | 8/8 |
| All combinations of four factors | 5/16 | 10/16 |

### 4.3 Explicitly state the remaining conditions to make a judgment

The six remaining combinations, written in P, M, E, C order, are `0001`, `0010`, `0011`, `0100`, `0101`, and `0110`. In this example, all are legal and cannot be excluded as unreachable. Some operations at P=0 are not selected as 4-factor combinations.

If the plan already requires all 16 normal-operation combinations, these six must also run. The [Previous item creation example](spec-to-test-items-walkthrough.md) requires all 16 combinations. It cannot be replaced by the 10-line proposal in this book. For small ranges of about 16 groups, considering the burden of initialization and selection management, a decision can be made to retain all groups.

When the scope is large and typically a two-factor approach plus condition-focused key ranges is adopted, record the retained unit tests, assertions, and proofs, as well as the handling and gaps for omitted higher-order conditions. An assertion that checks a status bit is set by an event does not by itself establish that the particular omitted four-factor combination occurred. Review the definition of objectives and the confirmation of detection power separately.

The judgment in this explanatory example can be retained as follows. When reusing for a product, review each row based on the target specifications, existing plans, and fault impacts.

| Objective groups | Selection judgment | Reason and verification method | Remaining scope |
| --- | --- | --- | --- |
| G-PAIR | Normal range of 24 two-factor targets | Verify broadly based on each factor pair. Verify whether the selected rows cover all 24 targets.  | Does not specify verification of all combinations of 3 or more factors.  |
| G-PRIORITY | All 8 combinations of M×E×C at P=1 are mandatory | Emphasizes loss of pending state and confusion over contention or masking. Determine the pre-update state and post-update result.  | Evaluate the high-order condition for P=0 separately.  |
| G-TIME | The 12 targets of I×M×event position are mandatory. | Results change depending on simultaneous, immediately before, and immediately after. Observe acceptance and the states at all three edges.  | Long intervals, iterations, and mask changes are separate items.  |
| G-KEEP | Retain existing mandatory items for reset, error, known defects, and stress. | Preserve checks for faults and histories outside the basic cross targets. Map to the original item ID.  | Verify with a different target group and execution results.  |
| G-OPEN | Explicitly list the 6 unselected legal combinations. | If the existing plan requires all 16 combinations, add them. Leave as undetermined if there is no basis for representativeness.  | Do not process as excluded or passed.  |

### 4.4 Cross-check the row set locally

You can verify the above values and gaps using only the Python 3 standard library. This is **Verify the planned combinations**, not an RTL observation or formal proof.

```sh
python3 - <<'PY'
from itertools import combinations, product

base = ['0000', '0111', '1011', '1101', '1110']
extra = ['1000', '1001', '1010', '1100', '1111']
universe = set(product((0, 1), repeat=4))

def rows(values):
    return {tuple(map(int, value)) for value in values}

def pairs(values):
    return {(a, b, r[a], r[b]) for r in values
            for a, b in combinations(range(4), 2)}

def priority(values):
    return {r[1:] for r in values if r[0] == 1}

for label, values in [('base selection', base), ('with priority cases', base + extra)]:
    selected = rows(values)
    print(f'{label}: {len(selected)} rows, pairs {len(pairs(selected))}/24, '
          f'P=1 priority {len(priority(selected))}/8, all combinations {len(selected)}/16')

assert pairs(rows(base)) == pairs(universe)
assert priority(rows(base + extra)) == priority(universe)
missing = universe - rows(base + extra)
assert len(missing) == 6
print('Not selected:', ', '.join(''.join(map(str, r)) for r in sorted(missing)))
PY
```

If constraints exclude conditions, enumerate the legal combinations in place of the full set of 16, then regenerate each target group from that set. Do not judge coverage based solely on a reduction in the number of lines.

## 5. Develop separate verification items for timing relationships

After selecting value combinations, add concurrency and ordering. Define the W1C acceptance edge as 0 and place the single event at −1, 0, or +1 in separate cases. The initial state I for a timing case is the PENDING value **before the update at edge −1**. P in the previous section is sampled before the update at edge 0. Keep it distinct from I in the coverage model.

Check the 12 targets for each individual interrupt source and wait configuration: I=0/1 × M=0/1 × three event positions. Keep the mask constant across three edges, and fix conditions that do not mix additional W1C at preceding/following edges or multiple events. Do not count the order of arrival by bringing together events and clears from different executions.

| Form of verification items | Stimulus and preconditions | Expected values, observations, and completion |
| --- | --- | --- |
| X-STATE: state cross | Prepare the selected P, M, E, and C, and observe normal W1C acceptance. | Save the pre-update P and M, and the accepted E and C. Compare the post-update PENDING and IRQ against the specification, and complete the determination for the corresponding pairs.  |
| X-TIME: Timing relationships | Set up I and M. In separate cases, place the event at edge −1, 0, or +1 relative to W1C acceptance | Compare the state updates at the 3 edges. Verify up to the result of the last event, and record the target within the same time window.  |
| X-RESET: Interruption and resumption | Use separate requirements to specify where an operation is reset and what is discarded or retained | Verify the state before, during, and after reset, and the first operation Do not substitute with state cross coverage achievement  |
| X-STRESS: iterations and load | Specify the number and boundaries of consecutive events, waits, and backpressure | Verify the result of each operation, the retained history, and the number of incomplete items at termination Retain separately from the basic cross  |

Checking aggregate IRQ alone can hide an error in the target source if another source holds IRQ asserted. Observe the PENDING, enabled, accepted, and update results of the target bits. Do not treat a bus request as accepted merely by being presented; distinguish waiting and error conditions.

## 6. Select additional cases from existing verification results.

Fix the target set and tests to retain, map existing observations with passing checks to the targets, and use additional candidates only for the remaining gaps. [NIST IR 7878](https://csrc.nist.gov/pubs/ir/7878/final) also explains how to measure the combinatorial coverage of an existing test suite.

1. For each target group, configuration, and instance, record the reachability and completion of judgment for existing cases.
2. Enumerate the unmet target IDs. Distinguish between insufficient stimulus, insufficient observation, insufficient checking, execution failures, and specification issues.
3. Retain tests with mandatory boundaries, known defects, and long histories first.
4. For remaining uncovered candidates, select the addition order based on newly covered targets and cost.
5. Re-run the selected set and verify that targets, judgments, retained tests, and detection power are maintained.

### 6.1 Small example using 'new target count / cost'

Assume there are uncovered targets U1 to U4 with the same priority. This is an explanatory example where reachability for each candidate has been confirmed via learning runs with valid checkers. Costs are in provisional relative units and are not measured values from the APB textbook.

| Candidate | Uncovered targets that can be confirmed | Additional cost | Initial number of new targets / cost |
| --- | --- | --- | --- |
| K1 | U1, U2 | 8 | 2/8=0.25 |
| K2 | U2, U3, U4 | 9 | 3/9≒0.33 |
| K3 | U3, U4 | 4 | 2/4=0.50 |

If K3 is selected first, the remaining items are U1 and U2. Recalculating, K1 is 2/8 and K2 is 1/9, so K1 is added. The additional cost is 4 + 8 = 12. Add the costs of retained tests, building, and training separately.

When execution priorities differ, determine the order first based on critical failures or mandatory deadlines, and use ratios as a guide within the same priority level. Keep all mandatory targets in scope, including those with a low ratio. The greedy method does not guarantee an optimal set, and estimated costs are reviewed after actual measurement. Items cut off due to budget are recorded as unexecuted and unmet.

### 6.2 Tests retained even when coverage targets are the same

Long histories or reproductions of known issues may be retained even if the new coverage count is 0. [Example of reduction comparison](../../examples/local-reduction/README.md) demonstrates that a selection meeting all 19 targets can miss a defect that requires a long run of consecutive events. Keeping the stress cases detects it. If the target model itself has deficiencies, optimizing only for targets cannot maintain detection capability.

## 7. Connect to existing APB examples

Evaluate each of the four interrupt sources separately, also keeping wait=0/1/3 configurations independent. Each wait configuration has 96 ordinary two-factor targets (4 sources × 24), 32 priority targets for P=1 (4 × 8), and 48 timing targets (4 × 12). Existing targets 44/45 are also retained. Report coverage separately for groups with different denominators.

Prepare Python 3.10 or later and Icarus Verilog's `iverilog` and `vvp`, and execute from the repository root.

```sh
python3 examples/local-apb-irq-coverage/run.py --seed 73
python3 examples/local-apb-irq-coverage/run.py --profile nightly --seed 73
python3 examples/local-reduction/run.py --seed 73
```

The APB example retains every existing boundary and random case, selects additions from measured results for the candidate cases, and reruns both the full candidate set and the selected set. You can check the selection rationale in `selection.json`, the plan, achievement, and pass status by target group in `coverage.json`, and the costs including learning and re-execution in `costs.json`. For detailed placement, refer to [README of the execution example](../../examples/local-apb-irq-coverage/README.md).

The 5-line and 10-line sections in this book are sets used to explain the selection policy and do not represent the actual number of tests selected by the APB runner. This four-factor model leaves simultaneous events from different interrupt sources, mask-update races, reset, abnormal responses, and additional higher-order conditions to other checks. Map existing targets to other interaction items.

The combinatorial verification at the time of this document's addition and the re-execution results for the APB and reduction examples are summarized in [Verification record from 2026-10-31](../../PROVENANCE.md#concretization-of-cross-verification-condition-selection-2026-10-31).

## 8. Records to retain in the selection review

At a minimum, the following are retained in [Record template](../templates/interaction-coverage-plan.md).

- Versions of factors, levels, and constraints, and the mapping to requirements, shared states, and significant faults.
- All combinations, higher-order combinations, boundaries, temporal relationships that were made mandatory, and the reasons for retaining them.
- Interaction strength and rationale for representative cases in the normal range, unselected legal conditions, and residual risks.
- Evidence from existing tests, uncovered goal IDs, candidate additions, tests to retain, the order of selection, and costs.
- Results separating planned satisfaction, actual observation reachability, and pass status with judgment.
- Unexecuted, failed, undeterminable, specification issues, responsible parties, deadlines, and changes requiring re-evaluation.

AI assists in enumerating candidates and organizing the reasons for selection. For example, request: "Propose essential higher-order conditions from shared states and fault impacts, enumerate remaining unselected legal conditions typically left by two factors, and formulate questions for those lacking justification for constraints, representation, or omission." Another reviewer verifies sources and omissions, and inspects proposals through combinatorial cross-checking and execution results.

## 9. Primary sources

- [NIST combinatorial testing](https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software): Reference for the concept of defining input/configuration combinations to verify with t-way.
- [NIST IR 7878: Combinatorial Coverage Measurement](https://csrc.nist.gov/pubs/ir/7878/final): Reference for measuring combinatorial coverage of existing test sets.
- [NIST event sequence testing](https://csrc.nist.gov/Projects/automated-combinatorial-testing-for-software/combinatorial-methods-in-testing/event-sequence-testing): Reference for handling event sequences in addition to value combinations.

We created the selection method for mandatory conditions in LSI design, numerical examples for 5 and 10 lines, and provisional cost examples in this repository. This document is not intended to directly apply detection achievements from the software field to the required order or completion guarantees of the target LSI.
