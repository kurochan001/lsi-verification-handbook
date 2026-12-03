# Verifying feature interactions with cross coverage

[日本語](feature-interaction-verification.ja.md)

This guide expands on section 9.8 of [General verification procedure](spec-to-verification-method.md). Even if features are verified individually, their behavior when handling the same state or resources must be verified separately. Derive interaction requirements from dependencies between features, then define stimulus, observation points, verdict criteria, and cross-coverage targets. This is an operational plan to be applied in the future, not a track record already applied to semiconductor IPs.

## 1. What counts as a feature interaction?

For Feature A and Feature B, separate the individual validity conditions from the additional rules required when combined.

| Aspect | Examples of relationships to verify |
| --- | --- |
| Simultaneous operation | Arbitration and data consistency when CPU and DMA share the same memory or bus |
| State conflicts | Priority between hardware event sets and software state clearing |
| Order | Which settings apply to transfers accepted before and after configuration changes |
| Interruption and resumption | What is discarded, retained, or re-executed during a reset or power loss in the middle of processing |
| Boundaries and load | Cases where transmission, reception, and backpressure overlap near FIFO empty/full conditions |
| Propagation | Ensure that notifications are not lost among errors, interrupts, DMA completions, and low-power states |
| Access rights | Verify that debug, test, and normal accesses are consistent with permissions and lifecycle states |

Combinations of feature on/off, parameter values, states, and input values are also required, but merely having the same value combinations appear does not constitute verification of conflicts, ordering, or interruptions. Define accepted events, preceding and succeeding states, temporal relationships, and expected responses.

## 2. Identify dependencies between functions

1. Enumerate the function list and the states, registers, memories, queues, and resources that each function reads and writes.
2. Add interfaces with clocks, resets, power, modes, permissions, interrupts, and software operations.
3. Create an interaction matrix with functions as rows and columns, and write relationships such as 'shared state', 'resource contention', 'control dependency', 'data dependency', and 'interruption and recovery' for each pair.
4. For each pair with a relationship, consider cases where only A occurs, only B occurs, A followed by B, B followed by A, simultaneous occurrence, and interruption during processing. Make necessary items verification objectives.
5. Add pairs where a third function or mode changes priority or observation results as interactions involving three or more functions.

Retain the configuration and rationale for justification for pairs considered to have 'no relationship'. For example, even if separate memories are used, if they share a bus or reset, that interface is a verification target. Verify connections including software and external IPs, and do not stop the extraction at IP boundaries.

## 3. Register interaction requirements

If an existing requirement specifies combination rules, add a cross-goal to that requirement. If new priorities or recovery conditions need to be verified, assign an ID to the interaction requirement and link the relevant unit requirements and specification sources. Do not duplicate requirements with the same meaning for each feature set.

Record at least the following:

- Relevant features, requirement IDs, and shared states and resources.
- Applicable configurations and modes, and preconditions.
- Acceptance conditions for A and B, occurrence order, criteria for considering them simultaneous, and the observation time window.
- Priority, resulting data, state and notifications, allowed latency, and conditions after completion or interruption.
- Mandatory cross-coverage targets, stimulus methods, observation points, checkers, and reachability records.
- Rationale for excluded and unreachable combinations, unresolved specification issues, and review records.

If the specification does not define priority for simultaneous occurrences, do not determine expected values from the current RTL status; instead, treat them as specification issues. Agree on externally observable rules before approving requirements and checks.

## 4. Manage the number of combinations

If the verification target is the Cartesian product of all signal values, important relationships become buried among numerous items. Determine the necessary combinations and granularity in the following order.

1. Divide each axis into categories where the specified behavior changes. For FIFO, use empty, near-boundary, middle, and full; for time differences, use just before, simultaneous, and just after.
2. Make combinations related to shared state, priority, data loss, deadlock, and recovery failure mandatory. Target important boundaries with directed tests.
3. For small important areas, verify all combinations of the defined categories. For large areas, use representative values or t-way combination tests with justification.
4. Verify locations with higher-order dependencies at that order. Do not mark A×B×C as verified based solely on the achievement of A×B, B×C, and A×C.

Pairwise covers two-axis combinations and does not automatically guarantee interactions of three or more axes, or the order and timing differences of events. Record the selected axes, partitions, constraints, interaction strength, and residual risks. Refer to NIST [Combination testing](https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software) and [Testing event sequences](https://csrc.nist.gov/Projects/automated-combinatorial-testing-for-software/combinatorial-methods-in-testing/event-sequence-testing). Do not directly translate software detection achievements into LSI completion guarantees.

Follow [Reducing the verification space](verification-reduction.md) when combining equivalence partitioning, orthogonal arrays, variable strength, representative configurations, and regression selection. After excluding cases that violate legality constraints, verify that no necessary legal combinations have been lost. When reducing existing mandatory targets, revise the plan with mappings to representatives and supporting evidence.

Constraint, weight, and seed design for selecting random combinations, adjustment from unmet conditions, and failure reproduction are handled in [Constrained-random verification](constrained-random-verification.md). Even when changing the method for selecting combinations, mandatory goals and expected values must not be changed without approval.

<a id="41-因子水準制約と必要な次数をモデルにする"></a>

### 4.1 Model factors, levels, constraints, and required interaction strength

For each area with dependencies, decompose settings, DUT preconditions, accepted operations, competing parties, timing relationships, anomalies, and recovery into factors. A factor's categories are called levels. Map each level to its requirement ID, rationale, representative and boundary values, and observation points. For states such as FIFO full or incomplete DMA, define not only the setting values but also the operation sequences leading to those states and actual observations.

| Types of factors | Examples of levels | Observation and classification precautions |
| --- | --- | --- |
| Settings and configuration | Mode, enable/disable, width, transfer length | Do not supplement mandatory configurations with results from representative configurations |
| Preconditions | FIFO empty, one element, pre-full, full, pending interrupt | Do not double-count overlapping classifications in the minimal configuration |
| Operation and contention target | Read/write, CPU and DMA, event and W1C | Separate request issuance from actual acceptance |
| Timing relationships | A→B, B→A, same acceptance edge, interruption and iteration | Do not consider interval, concurrency, and iteration as verified based solely on order |
| Error and recovery | Timeout boundary, reset, and first processing after resumption | Also judge the subsequent state and notification along with the error response |

A valid two-factor combination is one that can satisfy the specification and environment contract conditions by supplementing the remaining factors and the required operation sequence. Map prohibited operations in the specification to other error-case objectives for checking error responses, etc. Distinguish unimplemented, unsupported, not yet reached, and awaiting specification from genuinely inapplicable items. Do not exclude legally valid targets in the specification solely because they are unreachable in the current RTL. Formal verification unreachability is handled by confirming the initial state, assumptions, and scope of abstraction.

### 4.2 Select normal range, focused range, and timing relationships separately.

Next is the operational plan to use in areas reviewed for models and risks. Do not make two-factor coverage a uniform sign-off criterion for the entire LSI.

| Scope | Selection method | Conditions to retain |
| --- | --- | --- |
| Normal range | Use constrained two-factor coverage as the initial proposal, and verify multiple level pairs within the same test case. | Review the rationale for selecting the scope and order. |
| Focus areas | Increase the specified factor groups to three-factor and four-factor or more, and use all combinations if necessary | Data loss, priority, permissions, deadlock, recovery, known bugs, mandatory boundaries |
| Timing relationships | In scenarios involving state transitions, verify acceptance, order, intervals, interruptions, and iterations | Correspondence between events and determinations within the same scenario |

A method that varies the strength by factor group is called variable strength. For priority groups such as W1C × event × mask and outstanding DMA × backpressure × reset, derive the required levels and expected behavior from the specification. Do not replace existing mandatory crosses and bug reproductions solely with the output of a pairwise generator. NIST also indicates [Policy of not assuming that two factors are sufficient](https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software/software-testing-methodology/dos-and-don-ts-of-testing).

If you are unsure what to make mandatory and where to use representative cases, refer to [Examples of cross-condition selection](cross-test-selection-walkthrough.md). The walkthrough provides review questions, a five-row pairwise set that misses an important four-factor case, legal conditions still uncovered after adding priority cases, and a procedure for choosing additions by coverage gaps and cost.

<a id="43-既存テストの充足状況から追加を選ぶ"></a>

### 4.3 Selecting additions from the coverage status of existing tests

```mermaid
flowchart TD
  accTitle: Supplementing unmet interactions from existing evidence
  accDescr: Fix the model and mandatory goals, map existing test observations and judgments, add stimuli to unmet cases, and remeasure results and costs.
  S["Specifications, requirements, and dependencies"] --> M["Factors, levels, and constraints<br/>Interaction strength and timing relationships"]
  M --> H["Preserve mandatory crosses, boundary cases,<br/>and known bugs"]
  M --> E["Compare what existing tests reach<br/>with what they observe and check"]
  H --> P["Select additional cases for uncovered items"]
  E --> P
  P --> R["Observe and check the DUT<br/>and record execution cost"]
  R --> G["Analyze uncovered, failed,<br/>and inconclusive cases"]
  G --> P
```

1. Fix the model, target set, key objectives, and their versions.
2. Map evidence from existing directed tests, random executions, monitors, SVA, and scoreboards to objectives. Inclusion of the same function name alone does not constitute satisfaction.
3. Enumerate uncovered pairs and create additional candidates with defined initialization, operation sequences, environment responses, observation points, and judgments.
4. Select the addition order from newly verifiable goals and execution costs, and re-measure based on post-execution observations and pass/fail results.

Weighting and greedy selection determine which case to add next. All mandatory goals remain in scope, and the chosen suite is not guaranteed to have the smallest possible number of cases. [NIST IR 7878](https://csrc.nist.gov/pubs/ir/7878/final) also discusses how to measure the combinatorial coverage of an existing test suite. Use [Record template](../templates/interaction-coverage-plan.md) to record model-to-evidence mappings, gaps, and cost comparisons.

## 5. Exercise concurrency, ordering, and interruption

- **Simultaneous**: Establish criteria such as the same DUT clock acceptance edge and the same transaction processing period. Do not judge based solely on the time when parallel tests were started.
- **Order**: Separate A→B and B→A. If necessary, also separate intervals, and verify cases where events intervene and boundaries where settings become effective.
- **Interruption**: Insert resets or power transitions at each stage such as unaccepted, accepted but incomplete, and immediately after completion. Verify cancellation, hold, and resume, and subsequent normal operation.
- **Load and contention**: Continuously drive the competing counterpart, and verify data loss, duplication, order, and specified progression conditions. When assuming fairness or response time, also record the basis for those assumptions.

For interactions between multiple clocks, determine which domain defines acceptance and how much delay due to synchronization is permitted. Events at the same simulation time are not treated as satisfying the same acceptance condition.

## 6. Record coverage and correctness together

For each cross-coverage target, retain evidence that the required interaction occurred and evidence of the judgment of its result. Summing an execution where test A succeeded and a separate execution where test B succeeded does not constitute verification of a conflict between A and B.

From observations of the same scenario and configuration, associate the following information.

- Case ID, execution ID, related transaction ID, and clock cycle number.
- The state prior to the interaction, the actual acceptance of A and B, and the order, time difference, and overlapping period.
- Data, state, and notifications after state updates, along with the required results for recovery and progression.
- Reached cross-coverage targets, and the execution counts and pass/fail results of corresponding comparisons and assertions.

In UVM, coordinate agents with virtual sequences or equivalent mechanisms. Use a collector and scoreboard to correlate monitor observations. Instantaneous attributes are covered using covergroup cross; order and time differences are verified using observation history, SVA sequences, and cover properties. Sampling occurs when information for the same case is complete, to prevent forming crosses by aggregating stale values from different monitors. Implementation connections are shown in [Section 8 of the UVM documentation](uvm-verification.md#8-implement-cross-coverage-between-functions-in-uvm).

The granularity, collection, per-instance breakdown, and aggregation of covergroup bins and crosses follow [Functional coverage procedure](functional-coverage.md).

<a id="61-計画上の充足観測した到達判定付きの合格を分ける"></a>

### 6.1 Distinguish planned coverage, observed hits, and passes with checked results

For each model revision, define the target set by interaction strength, factor group, configuration, and instance. Track the following three metrics separately. Count each target ID once in the numerator. The denominator is the number of applicable targets in that category. If a target requires several hits, check the threshold for both observed hits and hits with passing checks.

| Metric | Conditions counted toward the numerator |
| --- | --- |
| Planned coverage rate | The selected case and operation sequence are planned to satisfy the target |
| Observed reachability rate | Reachability was actually confirmed from the DUT acceptance, preconditions, and timing relationships |
| Fraction of targets with passing checks | With the same case that achieved reachability, the corresponding checker operated correctly, completed the required verdicts, and passed |

For example, if all 100 targets are reached, results are incorrect for 2 targets, and valid checks pass for the remaining 98 targets, the reach rate is 100/100 and the pass rate with judgment is 98/100. Do not exclude the 2 failed targets from the denominator. Do not report 100% at the planning stage as reached in the DUT or verification completion. If the target set is undefined or contains zero items, show the count and reason, and do not mark it as 100% verified.

Do not count log loss, abnormal termination, checker disablement, SVA where the antecedent does not hold, incomplete cross-checking, or evidence for stale inputs as passes. If there are failures in other executions of the same target, retain the failure and do not offset it with success. Record unreached, failed, inconclusive, unexecuted, and undecided items separately, together with inapplicable items and their rationale.

Reach sets for multiple normal cases can be aggregated under the same model version and applicable conditions. However, events and judgments required for a single race condition or ordering must be linked within the same scenario; do not bring A and B from different executions. Display two-factor, high-order cross, timing, mandatory components, and instances separately; do not hide unmet items with averages or unions.

<a id="7-例イベント発生とw1cクリアの競合"></a>

## 7. Example: Conflict between event occurrence and W1C clear

The following is a hypothetical plan for an interrupt IP. This priority rule is specific to the example. Other W1C registers may use a different rule. The example specification assumes the following.

- Upon accepting an event, set the `PEND` to 1.
- Upon accepting a software W1C write, set the `PEND` to 0.
- If an event and W1C are accepted on the same clock edge, prioritize the event set.
- `IRQ_EN` does not affect PEND updates; `IRQ` after state updates is `PEND && IRQ_EN`.

Even if standalone "set by event" and "clear by W1C" pass, implementations that misprioritize simultaneous occurrences may remain. Register the interaction requirement `IRQ-PEND-EVENT-W1C-PRIORITY` and its cross-coverage target.

**Rules to verify in a single state update**

```mermaid
stateDiagram-v2
  accTitle: Interrupt pending state with set taking priority over clear
  accDescr: Events set PEND, clears without events clear PEND. A single update rule excluding reset.
  state "PEND = 0" as P0
  state "PEND = 1" as P1
  P0 --> P1: event = 1 (regardless of clear presence)
  P0 --> P0: event = 0
  P1 --> P0: event = 0 and clear = 1
  P1 --> P1: event = 1 or clear = 0
```

The figure shows the update rules for the period without reset. IRQ_EN does not enter the transition condition for PEND, and the output `IRQ = PEND && IRQ_EN` is evaluated separately. The following 12 targets verify this rule across multiple edges.

Take the W1C acceptance edge as edge 0. Place the single event at edge −1, 0, or +1 in separate cases, and require the following combinations. The initial PEND value is the value immediately before edge -1. IRQ_EN is kept constant during the observation period; no reset, other events, or other writes are included.

| Axis | Category |
| --- | --- |
| Initial PEND | 0, 1 |
| Event acceptance edge | -1 (immediately before), 0 (simultaneous), +1 (immediately after) |
| IRQ_EN | 0, 1 |

In this example, assuming all combinations are applicable, `2 × 3 × 2 = 12` is the goal. Unit and control tests such as W1C without events and events without W1C are also retained separately.

The expected values are as follows. Verify the state update at each edge using bound assertions, etc., and also verify the final state upon reading. IRQ is determined from the expected PEND and IRQ_EN at each observation point. Even if IRQ remains 0 with IRQ_EN=0, the check of PEND is not omitted.

When confirming NBA updates at the same edge with clocked SVA, align the observation timing, such as checking the update result at the next sampling point. Specific assert and cover statements that record reaching and completing a race condition are shown in [SVA checker example](sva-verification.md#5-example-of-event-and-w1c-priority).

| Event acceptance edge | PEND after the update at edge 0 | PEND after the update at edge +1 |
| --- | --- | --- |
| -1 | 0 | 0 |
| 0 | 1 | 1 |
| +1 | 0 | 1 |

Example of a plan record. The current matching kit does not have automatic measurement functionality for this format.

```json
{
  "requirement_id": "IRQ-PEND-EVENT-W1C-PRIORITY",
  "requirement_revision": 1,
  "related_requirements": ["IRQ-PEND-EVENT-SET", "IRQ-PEND-W1C-CLEAR", "IRQ-OUTPUT-ENABLE"],
  "source": {"spec": "Example IRQ IP Spec", "version": "example-1", "section": "4.2"},
  "configurations": ["irq-base"],
  "axes": {
    "pending_initial": [0, 1],
    "event_edge_relative_to_clear": [-1, 0, 1],
    "irq_enable": [0, 1]
  },
  "required_goal_count": 12,
  "checker": "check_irq_pending_priority_and_output",
  "coverage": "pending_x_event_offset_x_irq_enable",
  "run_ids": [],
  "status": "not_run"
}
```

Introduce mutations that give clear priority during a conflict or suppress event capture when IRQ_EN is disabled. Verify that the intended check detects each one.

### Correlate operations on the same state

In examples where events and W1C update the same PENDING, observe the acceptance of both operations as the same case and then compare the results.

```mermaid
flowchart TD
  accTitle: Correlate operations on the same state
  accDescr: In examples where events and W1C update the same PENDING, observe the acceptance of both operations as the same case and then compare the results.
  E["Accepted events"] --> C["Identify the same case and the same update edge."]
  W["Accepted W1C clear"] --> C
  C --> M["Calculate the expected result using the conflict priority in the specification"]
  C --> B["Record reachability of event and clear"]
  M --> S["Compare both PENDING and the notification against their expected values"]
  B --> R["Map reachability and comparison results"]
  S --> R
```

Seeing event and clear once each in separate tests does not count as having verified cross-combination coverage.


## 8. Completion criteria and review

Version-control the interaction table and the set of approved cross-combination targets. For each mandatory target, verify that both reachability to the interaction and result determination are complete, and that it has passed for all mandatory configurations to be applied. Aggregate pass status of requirements, reachability of cross-combination targets, and pass status of cross-combination targets separately.

Do not pass based on intermediate reachability alone; trace the judgment to the end of the case, and if a required response is lost later, or the observation period is not completed due to a timeout or execution error, do not pass.

For example, even if 12 out of 12 targets are reached, if the priority judgment fails for one item, the reach rate is 12/12, the target pass rate is 11/12, and the interaction requirement is unmet. A passing unit test cannot offset that failed interaction.

Verify the basis from the specification or configuration and approve exclusions and unreachable items. Keep targets that random tests have yet to reach, or overly restrictive constraints have prevented, visible in the totals. Do not discard them through `ignore_bins` or similar mechanisms. Associate prohibited combinations with checks that detect those prohibitions; do not use only the `illegal_bins` declaration as a substitute for pass/fail judgment.

When aggregating multiple executions, maintain consistency among the original execution IDs per target, requirements, inputs, and configurations. Do not call that aggregation a single full regression. When using the AND set of multiple checks, also follow the rules in Section 11 of the generalized procedure.

When functions, configurations, shared resources, priorities, or reset conditions change, review not only individual requirements but also the interaction table and exclusion judgments. When adding new features, re-evaluate combinations with existing features and targets involving three or more related features. Reflect results and outstanding items in [Sign-off record](../templates/signoff-record.md).

### Comparison plan and run for APB and interrupt integration

Prepared [Local comparison example](../../examples/local-apb-irq-coverage/README.md) by applying [Trial plan in the proposal](../feature-interaction-coverage-proposal.md#7-first-attempt-apb-and-interrupt-combination-example) to existing [APB and interrupts](../../examples/local-apb-irq/README.md). Maintain normal RTL, pass criteria, and mandatory configurations, and map models to evidence. Measure the two-factor 96, focused 32, and timing 48 targets separately from the original catalog, retain existing cases, select additions, and re-run to compare targets, detection of six types of misimplementations, and cost. Distinguish between verification in training materials and adoption decisions for the product.

The existing 32 crosses comprise 4 interrupt sources × 2 mask states × 2 clear states × 2 event states. Record when the pre-PENDING of the target bit is 1 and a valid W1C transfer has completed. Maintain this premise and the per-configuration judgment for wait 0/1/3. Do not plan to reduce the 44 targets for wait=0 and the 45 targets for wait=1/3, nor aggregate them with the 12 targets in Section 7 of the main text.

For simultaneous acceptance of W1C and events, map PCLK APB completion, write destination, data, and events, and determine the updated PENDING and IRQ using an independent model. Count only accepted transfers. A request merely presented in SETUP or during a wait is insufficient. Compare PENDING as well as IRQ so another interrupt source cannot hide an error. New targets such as pre-PENDING=0 are reviewed separately from the 32 existing cross-registered targets.

Record the model, its mapping to existing tests, unhit targets and candidate additions, measurements for the original and proposed methods, and which known bugs and representative mutants each method detected. Execution count, RTL clock count, CPU time, wall-clock time, license usage, measured memory, and the burden of preparation and analysis are separated, and adoption is decided under conditions that maintain mandatory targets and detection capability. The reduction rate is not guaranteed in advance.

## 9. Primary sources

- [Accellera UVM 1.2 User's Guide](https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf): Referenced the virtual sequence in Section 4.7 and the explicit functional coverage in Section 4.10.
- [NIST combinatorial testing](https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software) and [Testing event sequences](https://csrc.nist.gov/Projects/automated-combinatorial-testing-for-software/combinatorial-methods-in-testing/event-sequence-testing): Referenced the selection of value combinations and targets including order. The interaction table, completion conditions, and interrupt IP examples in this document are operational plans established in this repository.

## Executable combined verification examples

The [APB and interrupt integration verification](../../examples/local-apb-irq/README.md) uses the existing APB register circuit to exercise pending events while masked, W1C/event contention, concurrent mask updates, clearing multiple sources, waits, errors, and resets. For each wait configuration (0/1/3), evaluate the targets independently, including the 32 crosses of 4 interrupt sources × mask × clear × event. These are goals defined according to the specifications of this circuit, separate from the 12 goals in the example plan in the main text.


In [APB, UART, and interrupt integration verification](../../examples/local-apb-uart/README.md), use actual UART transmission/reception completion and parity/framing errors instead of event inputs. Cross-check APB transmission data, reception data readout, mask, W1C, and IRQ in a single execution. Cause contention between W1C and actual events, MASK updates and actual events, and RXDATA readout and new reception, and evaluate 9 configurations of 3 wait states × 3 frame formats. The exercise uses a teaching register specification independent of the plan above. No CPU or actual firmware runs in this example.

In [DMA ring ownership](../../examples/local-dma-ownership/README.md), the ordering of host publication, processing, completion return, and collection is checked. In [Memory-to-stream and stream-to-memory DMA](../../examples/local-stream-dma/README.md), length, valid bytes, packet termination, and combinations of memory errors and reception waits are cross-checked. A passing integrated path requires evidence beyond the individual unit-test passes.
