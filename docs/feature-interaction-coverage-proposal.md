# Covering feature interactions while limiting test count in LSI logic verification

[日本語](feature-interaction-coverage-proposal.ja.md)

Creation date: 2026-10-29. Status: The operational proposal has been reflected in the existing procedures, and local comparison trials were conducted in the APB training materials. Adoption in the product, the effect of reducing the number of tests in the product, and detection capability in silicon are unevaluated.

## Reflection destination in the existing procedures

The background and trial plan of the proposal are recorded in this document, and daily planning, measurement, and completion judgment have been integrated into the next procedure.

- [Sections 4.1 to 4.3 and 6.1 of inter-feature cross-verification](method/feature-interaction-verification.md#41-model-factors-levels-constraints-and-required-interaction-strength): Modeling, focus areas, additions from existing tests, and three types of coverage status.
- [Example of four factors and three levels for reducing verification scale](method/verification-reduction.md#example-of-a-4-factor-3-level-description): A mathematical example covering 54 two-factor targets in 9 lines.
- [Procedure for separating planned satisfaction and observation in functional coverage](method/functional-coverage.md#distinguish-planned-combinatorial-coverage-from-observed-occurrences): Granularity of measurement and mapping to checkers.
- [Cross-coverage model and results record](templates/interaction-coverage-plan.md): Template for recording model version, target set, existing evidence, unmet items, and comparison cost.

The following is a record of the proposal's background and design/experiment plan. In [APB and interrupt comparison example](../examples/local-apb-irq-coverage/README.md), a collector for a limited-factor model and candidate selection were implemented. Distinguish from implementation of a generic generator, modification of existing mandatory targets, and approval of product sign-off criteria.

## 1. Conclusion and positioning of the proposal

The policy of "the normal range is constrained two-factor coverage, and important interactions are reinforced with three or more factors or all combinations" can also be applied to functional verification of digital LSI. The condition is to include not only setting values but also the DUT's initial state, accepted operations, concurrent actions, order, and interruption/resumption in the model.

This is a proposal to connect the selection of targets and the measurement of reachability and pass/fail to UVM functional coverage, constrained-random stimulus, directed tests, SVA, and scoreboard. Sections 4.10.1 through 4.10.2 of the Accellera UVM 1.2 User's Guide also describe that verification completion cannot be guaranteed by a single metric and the concept of crossing transaction types with FIFO states. [UVM User's Guide](https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf)

This is not a proposal to make pairwise a general sign-off criterion for LSI. The required order, configuration, and timing relationships are determined from the specification and risk. NIST also indicates that one should not assume two factors are sufficient, but should instead examine the order of interactions required. Do not directly reinterpret software fault detection records or reduction rates as LSI guarantees. [NIST guidelines](https://csrc.nist.gov/Projects/automated-combinatorial-testing-for-software/software-testing-methodology/dos-and-don-ts-of-testing)

The following procedures already exist in this repository.

- [Verifying feature interactions with cross coverage](method/feature-interaction-verification.md): Shared resources, concurrency, ordering, preemption, cross-objectives, and pass/fail criteria.
- [Reducing the verification space](method/verification-reduction.md): Equivalence partitioning, t-way, variable order, representative configurations, and rationale for reduction.
- [Functional coverage](method/functional-coverage.md): Sampling from observations, bins and crosses, exclusions, and per-instance aggregation.
- [Constrained-random verification](method/constrained-random-verification.md): Exploration, seeds, adjustment for unmet conditions, reproduction, and reduction.

This proposal connects them into a single operation. The central deliverables to add are a version-controlled cross-model, the coverage status of existing tests, a list of unverified combinations, and a comparison record with measured costs. It does not change existing mandatory goals or pass criteria.

## 2. Decompose from the feature name into the interactions to verify

First, identify feature dependencies from the specification and block configuration. Check shared registers, memory, FIFOs, buses, credits, control dependencies, error propagation, and clock, reset, and power intersections. Even if features A and B are in separate blocks, consider interactions if they share a common arbiter or reset.

For each area with dependencies, define the following factors and levels.

- **Settings and configuration**: Transfer length, data width, channels, modes, enable/disable, product options.
- **Preconditions**: FIFO empty, one element, just before full, full, pending interrupts, presence of incomplete transactions.
- **Operations and contention partners**: Read/write, DMA and CPU, events and W1C, transmit/receive and backpressure.
- **Timing relationships**: A→B, B→A, same acceptance edge, just before/after acceptance, processing interruption, recurrence, consecutive count.
- **Abnormal conditions and recovery**: Error injection, timeout boundaries, reset types, power states, and the first processing after recovery.

Assign a requirement ID, classification rationale, representative values, boundary values, and observation points to each factor. Even if intermediate values are represented, differences in address decoding, signedness, byte lanes, and bit positions are examined separately. When checking data integrity, retain data and IDs that can identify missing, duplicate, or swapped items.

Runtime state is not established merely by writing values to a configuration file. For example, "acceptance of simultaneous read/write when full" and "reset during accepted but incomplete operations" require the operation sequences leading to them and observations of acceptance and state.

### Handling of constraints and exclusions

Define legality constraints based on specifications and environment contracts. Conditions targeting pairs of two-factor values can satisfy the model's overall conditions by supplementing the remaining factors and required operation sequences. Even with methods that remove prohibited combinations after generation, re-measure whether the required combinations remain.

- Map operations prohibited by the standard/specification to other error-case objectives for verifying error responses or state retention.
- For combinations not applicable to the product configuration, record the rationale and review results to exclude them from the scope.
- Keep distinct statuses for unimplemented, unsupported by the tool, not yet reached, and awaiting specification.
- If the DUT does not reach a state that is legal according to the specification, investigate the stimulus, assumptions, or DUT issues. Do not use the fact that the current RTL does not reach a state as the sole basis for exclusion.
- Even if formal verification determines a state to be unreachable, confirm the specification, initial state, assume blocks, and scope of abstraction before deciding how to handle it.

## 3. Select normal ranges, focused ranges, and temporal relationships separately.

| Scope | Target | Selection method | Do not count as achieved |
| --- | --- | --- | --- |
| Normal range | Areas reviewed for applicability targets and higher-order dependencies | Constraint-based 2-factor coverage (e.g., covering arrays) | Apply uniform criteria to all blocks |
| Focus areas | Shared state updates, data loss/duplication, priority, deadlock, privilege escalation, error recovery | Increase the order of the specified factor groups to 3-factor and 4-factor. Small critical areas use full enumeration | Treat the satisfaction of A×B, B×C, and A×C as the achievement of A×B×C |
| Timing relationships | Order, time window, simultaneous occurrence, interruption, repetition | Dedicated scenarios with determined acceptance edges and observation points | Treat simultaneous operation as achieved solely by being at the same simulation time |

The table summarizes the following items. See each item for the rationale and examples.

### Standard scope: constrained 2-factor coverage

For each 2-factor of the approved model, select cases that cover all feasible combinations of levels. Use a covering array, etc., to satisfy multiple 2-factor targets with a single case. This is an initial proposal to be used in areas where applicability and higher-order dependencies have been reviewed; it is not a uniform criterion for applying to all blocks.

### Focused scope: 3-factor, 4-factor, or full combination

In areas such as shared state updates, data loss/duplication, priority, deadlock, privilege escalation, and error recovery, increase the order by specifying the required factor groups. Plan with variable strength, varying the strength per factor group, while preserving full combinations for small, important areas.

Examples include "W1C × event × mask", "incomplete DMA × backpressure × reset", and "permission state × debug operation × lifecycle transition". Specific levels and expected behaviors are determined by the target product specification.

Even if A×B, B×C, and A×C are covered, this is not treated as achieving A×B×C. Existing mandatory crosses, known bug reproduction conditions, and important boundaries are retained and not replaced by the output of the pairwise generator.

### Timing relationships: dedicated scenarios involving acceptance and state transitions.

In addition to value combinations, order, time windows, simultaneous occurrence, interruption, and iteration are targeted. NIST event sequence tests also target order, but order coverage cannot automatically derive adjacency, cycle intervals, simultaneity, or repetition. [Event Sequence Testing](https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software/combinatorial-methods-in-testing/event-sequence-testing)

For a single clock, determine the capture edge and the observation points before and after it. For signals in different clock domains, identify which domain defines request acceptance and which defines completion. Specify the allowed synchronization delay and the causal relationship between events. Do not assume simultaneous operation is achieved solely at the same simulation time.

## 4. Use existing tests and add from unverified cross combinations.

```mermaid
flowchart TD
  accTitle: Select additional tests while retaining required interactions.
  accDescr: Define cross models and key objectives from the specification, map observations and judgments of existing tests, add stimuli for unmet conditions, and review with actual measurements and residual risks.
  S["Specification, requirement, and configuration<br/> dependencies"] --> M["Factors, levels, and constraints<br/>Interaction strength and timing relationships"]
  M --> H["Preserve priority crosses, boundary cases,<br/>and known defects"]
  M --> E["Compare against observations<br/>and checkers in existing tests"]
  H --> P["Select additional tests<br/>for uncovered cases"]
  E --> P
  P --> R["Exercise and check the target on the DUT<br/>and record execution cost"]
  R --> G["Analyze uncovered, failed,<br/>and inconclusive cases"]
  G --> P
```

1. Create models for each requirement, configuration, and interaction, and fix the target set and key objectives.
2. Map existing directed tests, random executions, and SVA/scoreboard records.
3. Verify evidence that the target interactions were reached and expected results were judged, rather than merely containing the same function name.
4. List unverified goals, and design initialization, operation sequences, and environmental responses to satisfy them.
5. Determine the addition order using the new goals satisfied by a single case and the measured or estimated execution cost.
6. Recalculate coverage status from post-execution observations, and feed uncovered items back as the next stimulus.

Weights and greedy selection neither justify removing a required target nor guarantee the smallest possible test set. A decision to group multiple distinct requirements into the same bin requires justification for representativeness.

The idea of applying a combinatorial metric to an existing test set afterwards is also addressed by NIST IR 7878. Do not lead to operations that do not achieve 100% reachability simply because a generator has been introduced. [Combinatorial Coverage Measurement](https://csrc.nist.gov/pubs/ir/7878/final)

## 5. Measure planned generation, reachability, and pass status separately.

Maintain a target set per model, degree, configuration, and instance, and distinguish at least the following.

- **Planned coverage rate**: The proportion of selected cases and operation sequences that are planned to satisfy the target cross.
- **Observed reachability rate**: The proportion of targets actually confirmed to be reached based on DUT acceptance, state, and timing relationships.
- **Fraction of targets with passing checks**: The proportion of targets that have evidence of being reached, with the corresponding checker operating correctly and passing.
- **Breakdown of incomplete items**. List unreached, failed, inconclusive, unexecuted, undecided and out-of-scope items, with the reasons.

Missing logs, abnormal termination, or evidence from stale inputs cannot support a passing verdict. Generation settings and transfers the driver merely plans to send do not count as coverage hits. For each transfer accepted as observed by the monitor, record the preceding state, operation, result, configuration, and transaction ID. Fix the observation points for both before and after NBA updates and for clocking blocks. Connect determinations to independent reference models, scoreboards, and SVAs based on specifications, ensuring the DUT's incorrect results are not fed back as expected values.

For example, if all 100 targets are reached, results are incorrect for 2 targets, and valid checks pass for the remaining 98 targets, the reach rate is 100/100 and the pass rate with determination is 98/100. Do not exclude the 2 failed targets from the denominator. If the target set is undefined or has zero items, show the count and reason, and do not treat it as 100% verified.

The normal reachability sets of different cases can be aggregated without duplication under the same model version and applicability conditions. Conversely, events, preceding/following states, and judgments required to establish one conflict or ordering are linked in the evidence of the same scenario. Do not assume that simultaneous operation was achieved by bringing A and B from different executions. AND sets requiring multiple members maintain existing evidence rules.

Display two-factor, three-factor or more focus, temporal relationships, and composition/instance breakdowns separately. Report gaps for each required configuration and each channel so that an average or a union cannot conceal them. When the model, constraints, requirements, RTL, or checker change, re-evaluate the mappings and distinguish old evidence.

The covergroup is divided into small crosses and explicitly defined bins, and we also consider recording target IDs in observers or software-side collectors. Even if test generation is limited to two factors, if the measurement side automatically generates crosses for all factors, the number of bins increases; therefore, we align the granularity of the generation model and the coverage model.

## 6. Mathematical explanation example for suppressing the number of cases

If there are four factors A, B, C, and D without constraints, each with three levels, the total combinations are 3^4 = 81 rows. By varying a and b from 0 to 2 and using the following 9 rows, all level pairs for any two factors can be included.

```text
A = a
B = b
C = (a + b) mod 3
D = (a + 2*b) mod 3
```

The goal for two factors is 6 factor pairs × 9 level pairs = 54 cases. Even if these are covered by 9 rows, it does not mean that all combinations of three or more factors or dynamic state transitions are covered.

This is an explanation of an independent finite model. When constraints exist, when levels differ, or when multiple operations/configuration changes are required for satisfaction, calculate the line count and execution cost separately. The nine rows are neither nine RTL tests nor nine clock cycles. The example makes no claim about the reduction achievable in a product.

<a id="7-最初の試行apbと割り込みの結合例"></a>

## 7. First attempt: APB and interrupt combination example

The target is the existing [APB and interrupt combination verification example](../examples/local-apb-irq/README.md). Added [Local comparison example](../examples/local-apb-irq-coverage/README.md) that concretizes the following plan. Maintain normal RTL and pass criteria, and map from any observation output to the model. Measure 96 two-factor targets, 32 priority targets, and 48 timing targets across the interrupt sources. Report them separately from the existing 44/45 targets and compare them using replays independent of training.

Per this material's specification, the mask controls interrupt outputs but does not stop event retention. If W1C and a hardware event target the same bit at the same time, the event takes priority. Even during bus wait states or error responses, independent event capture continues. This rule is part of the material's specification; in actual products, priority, acceptance conditions, and reset conditions must be reconfirmed.

### Maintain existing mandatory targets.

- The 12 goals in [Interaction procedure](method/feature-interaction-verification.md) cover two initial PEND values × two IRQ_EN values × three relative timings between the event and the edge that accepts the W1C operation. The premise such as IRQ_EN being constant is also maintained.
- The runnable APB exercise has 32 cross targets: 4 interrupt sources × 2 mask states × 2 clear states × 2 event states. The premise that recording occurs when the pre-PENDING of the target bit is 1 and a valid W1C transfer is completed is also maintained. The policy of independently determining each configuration with wait times of 0, 1, and 3 is maintained.
- Since the two differ in model and scope, they are not aggregated as the same target set.

### Example of linking observation and determination

The following target IDs are examples in the proposal and are not IDs already registered with existing runners.

- **Target ID**: `PROP-IRQ-EVENT-W1C-SAME-EDGE`.
- **Condition**. While reset is inactive, accept an event for source k and a W1C transfer clearing the same source on the same PCLK edge.
- **Observation of acceptance**: Map the actual APB transfer completion, write destination, data, and event input. A write request during SETUP or a wait state does not count as acceptance of a W1C write.
- **Levels to record**. Record source k, PEND before acceptance, mask, wait duration, acceptance edge, and verdict time.
- **Verdict**. After the update, PENDING bit k must be 1, and IRQ must match the value calculated from the pending state and masks of all sources. Compare PENDING as well as IRQ so an interrupt held active by another source cannot hide an error.
- **Expected value generation**: The reference model retains state from resets and accepted operations, applying the specification's update rules. Do not adopt DUT internal update results as expected values.
- **Application**: Verify reachability and valid checker pass for each required wait-time configuration.

Next, map the interactions defined by the existing specification, such as mask updates and events, events during waits and errors, and new events after resets. If new timing relationships or recovery conditions are required, review the targets and pass criteria before adding them.

### Test artifacts and evaluation

1. A model with factors, levels, constraints, focus groups, temporal relationships, and its version.
2. The mapping between existing tests and the goals that were actually observed and judged.
3. Unverified combinations and additional candidates that define their stimuli, observation points, and judgments.
4. A comparison record of executing the existing method and the proposed method with the same RTL, model, required configuration, and judgment conditions.
5. Confirmation of whether it can continue to detect required goals, known bugs, and intentional misimplementations.

Examples of mutations include inversion of set/clear priority, missing hold during masking, and side effects of incomplete writes. Confirm that each mutation is detected by the planned checker, and do not count mere startup or compilation failures as detection success. Distinguish this from a proof that all defects can be detected. Connect to [Mutation testing](method/mutation-verification.md).

During comparison, record the number of tests, execution count, RTL clock count, CPU time, wall-clock time, license usage, memory for coverage collection, and failure analysis cost. Make adoption decisions based on actual measurements under conditions that maintain the required detection capability. At the time of this proposal, reduction rates and target test counts are not set.

## 8. Integration into regression and completion determination

- **Short-time inspection upon change**: select cases affected by the change, required high-priority coverage crosses, and reproducers for known bugs.
- **Nightly**: Broadly execute the target set and mandatory configurations of the selected model, and select additional stimuli from uncovered items and failures.
- **Milestones and pre-sign-off**: Evaluate by including broad configurations, necessary higher-order interactions, long-duration and high-load scenarios, error recovery, and results from other methods.

Set budget and time limits in advance; at timeout, retain unexecuted and undeterminable items. Do not pass broad ranges based on short-duration test passes; map reductions in mandatory targets or exclusion changes to existing plan change procedures. Use [Continuous regression](method/continuous-regression.md) and [Sign-off record](templates/signoff-record.md).

Treat the selection to reduce case counts and the operation to shorten long failure scenarios to find causes separately. For failure reproduction, save not only the seed but also specifications, RTL, models, tools, configurations, stimuli, and execution conditions.

## 9. Applicability limits and items to confirm before adoption

- 100% two-factor coverage in the chosen model does not prove 100% requirement coverage, full state-space exploration, absence of bugs, or tapeout readiness.
- Exclude vacuous SVA passes in which the antecedent never occurs, disabled checkers, and incomplete scoreboard comparisons from the count of checked passes.
- Maintain mandatory higher-order interactions, history, iteration counts, boundaries, and asymmetric channel connections. Select safety, authority, and recovery goals using independent policies commensurate with risk.
- Connect CDC/RDC structure, metastability physical characteristics, STA, power/analog characteristics, DFT/manufacturing test, and software/hardware integration to the necessary verification and analysis.
- Explicitly state formal verification assumptions, abstractions, and time bounds, simulator two-valued/four-valued and X-propagation methods, and disabled measurements alongside results.
- When new features, shared resources, parameters, clock/reset/power, or specification priorities change, re-evaluate the model, constraints, focus areas, and existing evidence.

First, measure model coverage and the sufficiency of existing tests for a single IP, and confirm that mandatory goals and detection capability can be maintained. Subsequently, this proposal extends the scope to interactions among multiple IPs, including a common bus and memory, within an SoC.

## 10. Primary sources and existing procedures

- [Accellera UVM 1.2 User's Guide](https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf), sections 4.10.1–4.10.2: the role of functional coverage and examples of coverage crosses. This is not a citation specifying the latest version of UVM.
- [NIST SP 800-142: Practical Combinatorial Testing](https://csrc.nist.gov/pubs/sp/800/142/final): Background materials for considering methods, applicable conditions, and constraints of combinatorial testing.
- [NIST: DOs and DON'Ts of Testing](https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software/software-testing-methodology/dos-and-don-ts-of-testing): Cautions regarding requirement-based factor selection, boundary and equivalence partitioning, and strength selection.
- [NIST: Event Sequence Testing](https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software/combinatorial-methods-in-testing/event-sequence-testing): Distinction between value combinations and event sequences.
- [NIST IR 7878: Combinatorial Coverage Measurement](https://csrc.nist.gov/pubs/ir/7878/final): Measurement of combinations for existing test sets.

The operational flow, goal classification, integration steps into the APB training materials, and adoption decisions in the document are proposals for this repository. The above document does not mean that it directly provides the product sign-off criteria or the validation results of this proposal.
