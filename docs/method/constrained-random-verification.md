# Planning, running and closing constrained-random verification

[日本語](constrained-random-verification.ja.md)

This guide expands Section 9.9 of the [General verification procedure](spec-to-verification-method.md). Define the legal inputs and operations permitted by the requirements, then vary values, order, timing and load within that range to explore conditions that directed tests might miss. For the generated inputs, determine correctness using a reference model, scoreboard, and assertions, and record observed states and interactions into coverage.

Try the procedure with the following runnable examples.

- **Generation of operation sequences in Python**. The [FIFO](../../examples/local-fifo/README.md) and [IRQ and CDC](../../examples/local-irq-cdc/README.md) compare the results of seeded input sequences against independent expected values.
- **Constrained randomization in SystemVerilog and UVM**: In [UVM randomization example](../../examples/local-uvm-random/README.md), check `rand`, `constraint`, `randomize()`, generation failure, input reproduction, independent scoreboard, and native covergroup.
- **Tuning exploration and analyzing failures**. Use [Stimulus tuning by observation coverage](../../examples/local-coverage-feedback/README.md) to add stimulus for missed targets and [Reducing failing operation sequences](../../examples/local-failure-reduction/README.md) to shorten a sequence while preserving the same violation.

Management of duplicates when continuing exploration, identification of seeds, actual inputs, and trials, and procedures for moving saved failures to fixed regression tests are consolidated in [Explanation of exploration management](random-search-management.md) and [Exercises for FIFO/AXI4-Stream](random-search-management-walkthrough.md).

The planning and completion criteria in this document are procedures applied according to the specifications of the target product. **The three scenarios and nine executions in Section 9 are examples of plans and are not implemented.** Keep this plan separate from the runnable examples above. Do not consider requirement verification complete based solely on the number of random runs or the number of seeds that did not fail.

[FIFO execution example](../../examples/local-fifo/README.md) combines fixed boundary tests with Python-generated random sequences of writes, reads, and resets. It compares the results against an independent reference queue. You can try saving seeds and all input sequences, regression with multiple configurations, failures due to unmet conditions, and detection of intentional defects.

[ready/valid communication](../../examples/local-stream/README.md), [Arbiter](../../examples/local-arbiter/README.md), [UART](../../examples/local-uart/README.md), and [APB, UART, and interrupt integration](../../examples/local-apb-uart/README.md) also have execution examples combining fixed cases with operation sequences with seeds. Check the mandatory targets per configuration and mutation detection, and retain the complete input sequences and completion counts. These are teaching materials that generate inputs in Python, and are not implementations in UVM or SystemVerilog using `randomize()`.

## 1. Roles of directed tests, interaction testing, and constrained random verification

| Method | Primary purpose |
| --- | --- |
| Directed tests | Ensure that mandatory conditions such as reset, boundaries, known races, and error recovery occur |
| Constrained random | Widely vary values, order, timing, and concurrent actions to explore combinations that are difficult to anticipate. |
| Targeted random verification | Target states and crosses not yet reached while varying surrounding conditions. |
| Formal verification | Verify property satisfaction and reachability within the scope of explicit assumptions and models. |

[Feature interaction coverage targets](feature-interaction-verification.md) defines what to verify. Random verification is one of the methods to trigger them. For important simultaneous occurrences and recovery conditions, also prepare directed tests so as not to rely solely on low-probability chance.

## 2. Design and review constraints

Divide constraints into the following layers, retaining requirement and specification sources and change history.

1. **Input conditions in the specification**: Address ranges, transfer alignment, protocol rules, and enabled functions due to configuration, etc.
2. **State-dependent operation conditions**: Initialization, access rights, states in which operations are permitted, and relationships with ongoing processing, etc.
3. **Test objectives**: Distribution, weight, and scenario settings to select boundary values, conflicts, high load, long waits, and specific sequences frequently.
4. **Conditions for abnormal inputs**: Conditions for intentionally generating inputs that the specification defines error responses or recovery actions for.

Do not confuse the stimulus generation policy in 3 with conditions prohibited by the specification in 1. For example, do not exclude required concurrent operations from the verification targets with constraints such as 'set outstanding to 1 or less because there is a problem during congestion'. Manage normal cases and error cases separately, specifying which constraints to change and what to expect.

Update state-dependent constraints from observed acceptances and completions or from a specification-derived model. Do not structure the system to narrow down stimuli to match errors when the DUT outputs an incorrect state, thereby avoiding detection. Retain rejections, waits, and errors defined by the specification at boundaries as verification targets.

Define how to handle initialization or operations that never complete. If you assume a bound on the environment's response time or fairness, record its source. Establish DUT progress separately. This approach also draws on the constraint layering and control parameters in [Section 3.1 of the UVM User's Guide](https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf).

## 3. Axes and granularity for randomization

- **Data**: Width, signedness, 0, all-1s, boundary values, bit patterns, and general values.
- **Operation**: Read/write, transfer length, burst, multiple requests, issuance order, and response ordering.
- **Time**: Request interval, response wait, backpressure, concurrent acceptance, phase relationship between clocks.
- **State transitions** includes start, stop, reconfiguration, interrupts, errors, reset, interruption, and recovery.
- **Load and environment**: Competing initiators, FIFO occupancy, processing overlap, mode and permissions.

Separate parameters and product configurations fixed at elaboration from control values that can be changed during execution. Prepare regressions for each mandatory configuration; do not treat a random test of one configuration as verifying another configuration.

Even if values are selected uniformly, states and scenarios do not necessarily occur uniformly. Alongside the distribution of generated values, inspect the actual number of accepted requests, the states reached and the distributions of boundary cases, transitions and crosses. Fix the rationale and version for weights such as mixing boundary values with typical values or selecting specific scenarios more frequently.

Do not unconditionally change signals every cycle; drive them according to protocol rules such as holding data during transfers. Define the timing for value selection, signal driving, and monitor sampling to avoid introducing races in the testbench.

Distinguish randomization of RTL initial values or tests where X is replaced with 0/1 from random verification of operation sequences. Continue checking reset requirements and four-state behavior.

## 4. Detect generation failures and missing checks

Always check the return value of `randomize()`. If it fails, do not transmit with old field values or skip the operation without reporting an error; record the constraints, state, and target object, and fail or render the test inconclusive. The relationship between direct `start()` and item generation, randomization, and transmission can be confirmed in [UVM sequence API](https://github.com/accellera-official/uvm-core/blob/main/src/seq/uvm_sequence_base.svh).

This procedure explicitly calls and handles failures like `if (!item.randomize())`, and does not make the generation process depend on assertion enable/disable settings. Even if error display is suppressed, ensure the runner does not treat the execution as successful.

Verify that the randomized request was driven to the DUT and accepted, and that its required result was compared. Count the following separately.

- The number of attempts to generate, the number of successful generations, and the number of failed generations.
- Count operations driven, accepted, and rejected or aborted as permitted by the specification.
- Count completions, comparisons, mismatches, outstanding responses, and unmatched items.

Even when using generated data as expected values, track the accepted operations and their specification-defined effects in the reference model. Do not treat the values scheduled for transmission directly as "values processed by the DUT"; instead, cross-check them with observations from an independent monitor. Even if random, review the comparison mask, handling of X, ID mapping, order, and allowable delay.

<a id="5-seedと実行を再現できるようにする"></a>

## 5. Ensure that the seed and execution can be reproduced.

The seed is part of the execution conditions for selecting a random number sequence. Retain the seed with the test, RTL, generator and constraints, reference model, UVM, VIP, simulator and solver versions, configuration, compile settings, and parallel execution settings. When external Python or C also uses random numbers, record each seed and random number generator.

Even with the same numeric seed, do not treat it as producing the same stimulus across different tools, versions, or environments. Since UVM per-object seeds involve type names and instance names, replacements and name changes are also subject to reproducibility verification. [Official UVM seeding implementation](https://github.com/accellera-official/uvm-core/blob/main/src/base/uvm_object.svh)

Even when selecting seeds automatically, save the actually selected value at execution start. Startup arguments of "random" or "automatic" alone do not constitute a reproducibility record. For example, Verilator provides a mechanism to specify a seed and to obtain an automatically selected value, but verify the arguments and meanings for each tool. [Verilator runtime arguments](https://verilator.org/guide/latest/exe_sim.html)

On failure, save the generation request, the actual external inputs driven, observations of acceptance and completion, clock, reset, and interrupts, and the history and waveform immediately before the failure. Saving only accepted transactions may fail to reproduce the waits and unaccepted inputs that caused the issue.

Re-run with the same seed in the original environment to verify whether the same stimulus and failure are reproduced. If not reproduced, investigate unrecorded random sources, dependencies on time, files, or external models, race conditions between threads, and uninitialized values. Replacing the original failure with a successful result obtained by changing the seed is not valid.

### Save the seed as part of the reproduction conditions.

In addition to the same seed, align the versions, configurations, and tools for input generation and judgment, and save the actual input sequence.

```mermaid
flowchart TD
  accTitle: Save the seed as part of the reproduction conditions.
  accDescr: In addition to the same seed, align the versions, configurations, and tools for input generation and judgment, and save the actual input sequence.
  S["seed and random number source"] --> G["input generation"]
  C["version of tests, constraints, and configuration"] --> G
  T["version of tools, solvers, and libraries"] --> G
  G --> I["Save generated values, actual acceptances, clocks, and resets"]
  I --> R["re-execute under original conditions"]
  D["version of RTL, checker, and reference model"] --> R
```

If the dependencies shown in the diagram change, the same seed may produce different stimulus or a different verdict.


## 6. Manage regression plans and results

Separate short fixed-seed regressions, broad-scope regressions, and targeted regressions. For each required scenario-configuration pair, predefine the seed list, operation count, simulation time, wall-clock and memory limits, and termination conditions. Separate the budget cap from the verification completion criteria.

If the execution count increases, consider [Regression seed reduction](verification-reduction.md#6-reduce-regression-tests-and-seeds). In addition to bin duplication, verify comparison and judgment, order and history, load, known bugs, and mutation detection, and retain new seeds for exploration and broad regressions in the plan.

The run ID should identify the plan revision, test, scenario, configuration, seed and other inputs. Using the same seed in different scenarios still constitutes separate executions, but does not automatically count as having obtained independent input sequences or independent evidence.

Maintain a ledger of planned, not started, in progress, passed, failed, and inconclusive items, and verify that started, completed, and failed executions are not missing. Assign a new execution ID for re-executions and retain the initial results.

Connect startup triggers such as changes or nighttime schedules, per-case distribution, licenses and resources, result reporting to CI, and retention of re-executions and evidence to [Continuous regression](continuous-regression.md). Link the CI pipeline ID with the regression plan and execution IDs to detect missing planned seeds or configurations.

Report generation failures, solver errors, and insufficient resources separately from DUT specification violations. Conversely, results from checking for exceedances of response times defined by the specification are considered DUT failure candidates. Do not classify the runner's real-time timeout and violations of time constraints in the specification under the same category.

## 7. Determining the next test from coverage

```mermaid
flowchart TD
  accTitle: Loop of random regression execution and improvement
  accDescr: Fix the plan, generate stimuli, and observe actual acceptance and results. Reproduce and minimize failures. For missed targets, analyze the stimulus and model.
  P["Fix plan, configuration, constraints, and seed"] --> G["Generate and drive stimuli"]
  G --> O["Observe acceptance, completion, and comparison"]
  O --> J{"Check whether generation, execution, and comparison are normal"}
  J -- "No" --> F["Save evidence and isolate the cause"]
  F --> R["Reproduce and minimize the failure, then fix it"]
  R --> P
  J -- "Yes" --> C{"Were all mandatory targets observed and their results checked?"}
  C -- "No" --> H["Analyze constraints, stimuli, collection, and reachability"]
  H --> P
  C -- "Yes" --> E["Cross-check other mandatory verification items and outstanding issues to make a completion decision"]
```

When changing weights or scenarios, keep records of failed executions and update the plan and constraint versions A normal run in the diagram requires the planned observations and comparisons as well as completion of the seed.

1. For each requirement and cross-coverage target, record which conditions were never reached and which goals remain unmet. Count runs, comparisons and failures.
2. For each uncovered target, distinguish tests that never ran, rare events, missing setup steps, overconstrained stimulus, inadequate observation or sampling, and states that the specification makes unreachable.
3. Adjust weights, scenarios, lengths, and initial states, or switch to directed tests or formal verification.
4. When changing constraints or coverage models, increment the version and re-verify the comparison conditions for affected requirements, mandatory goals, and aggregations.

The fact that coverage has stopped increasing serves as an opportunity for investigation and method changes. Do not treat this as verification completion or proof of unreachability. Keep unhit bins, difficult legal inputs, and failing seeds visible when assessing progress against coverage targets.

When using SVA, also link [Antecedent and completion path coverage and assertion judgments](sva-verification.md) to the goals. Even if assertions do not fail in random regression, conditions such as the antecedent never occurring or being interrupted by reset each time are not considered to have been checked.

Map the definitions of functions, states, transitions, and cross-coverage seen in covergroups, along with coverage collection for observed cases and checker-passing cases, and database aggregation, to [Functional coverage procedure](functional-coverage.md). Do not overlook unmet functions or combinations based solely on the rate or weighted total value of individual coverpoints.

[Native measurement examples for DRAM, SHA-256, and switches](../../examples/local-functional-coverage/README.md) ensures boundaries and mandatory cross-coverage with fixed stimuli, then adds random history with seeds. Each normal case checks per-bin counts against an independent count. The example does not measure how quickly random stimulus alone converges.

Save the modification details for regressions with changed constraints or weights. If adapting during the test, also save the sequence of change decisions, timestamps, and applied values so that the same exploration process can be replayed.

<a id="8-失敗を再現し縮小してリグレッションへ残す"></a>

## 8. Reproduce the failure, shrink it, and retain it in regression.

1. Preserve the log, environment, seed, and stimulus of the initial failure, and isolate whether the cause lies in the DUT, expected values, generator, monitor, or checker.
2. Reproduce in the same environment, and record the failure requirement ID, checker ID, preceding observations, and failure classification.
3. Reduce the operation sequence, values, concurrent actions, and wait times to shrink to a smaller case that preserves the same rule violation.
4. Verify that the shrunk stimulus is valid per specification and is not failing for other reasons. If the failure occurs solely due to testbench races, also fix those races.
5. After the fix, execute the original reproduction case, the shrunk directed test, and the related random regression tests.

Associate reduced cases with the original failures and retain known defects as tests to prevent recurrence. When grouping failures with the same message, retain the trace for each execution to verify that different causes are not missed.

Initialization, input, expected result, termination condition, cross-checking before and after fixes, and CI registration for fixed cases are described in [Regression procedure](random-search-management.md#5-retain-failed-cases-in-fixed-regression-tests). Verify replay of inputs that do not pass through the generator, without relying solely on saved seeds.

## 9. Example: Exploring interrupt interactions

Use the 12 goals of [Feature-interaction cross-coverage example](feature-interaction-verification.md#7-example-conflict-between-event-occurrence-and-w1c-clear). Keep the expected event priority defined by the dummy specification unchanged, but change the method for selecting initial PEND, the time difference between events and W1C, and IRQ_EN.

| Scenario | Test objectives |
| --- | --- |
| broad | Broadly select initial PEND 0/1, acceptance edge difference -1/0/+1, and IRQ_EN 0/1 |
| collision | Target an edge difference of 0, vary other axes, and check the priority of simultaneous acceptance |
| masked | Target IRQ_EN=0, and check that PEND is saved and IRQs are suppressed |

Record the time difference not as the sequence start time, but as the actual acceptance edge difference confirmed by the monitor. If the targeted simultaneous acceptance does not occur, it is not counted as reaching the simultaneous target.

The following is an example of a plan that has not yet been executed. The numbers are for illustration and do not represent recommended seed counts or completion guarantees. Plan `3 scenarios × 1 configuration × 3 seeds = 9 runs` and generate up to 200 cases per execution.

```json
{
  "plan_id": "IRQ-INTERACTION-RANDOM-EXAMPLE",
  "plan_revision": 1,
  "requirement_id": "IRQ-PEND-EVENT-W1C-PRIORITY",
  "requirement_revision": 1,
  "configurations": ["irq-base"],
  "seed_list": [17, 73, 109],
  "scenarios": [
    {"id": "broad", "constraint_profile": "legal-interactions-v1"},
    {"id": "collision", "constraint_profile": "same-edge-v1", "focus": {"event_edge_relative_to_clear": [0]}},
    {"id": "masked", "constraint_profile": "irq-disabled-v1", "focus": {"irq_enable": [0]}}
  ],
  "planned_run_count": 9,
  "case_limit_per_run": 200,
  "required_cross_goal_count": 12,
  "checker": "check_irq_pending_priority_and_output",
  "run_ids": [],
  "status": "not_run"
}
```

Perform setup for initial PEND configuration and reset for each case to prevent extra events or writes from entering the observation period. Record setup failure separately from successful execution of the selected target.

Even if all 9 executions pass, it does not necessarily mean that all 12 mandatory targets were inspected. For missed targets, use the 12 directed cases or run additional focused regressions. Check both target reachability and the verdict. The recording format is an operational proposal and is not a format that can be applied to the current matching kit.

## 10. Completion conditions

Confirm that the mandatory requirements, configurations, and cross targets in the plan are satisfied, that observations and comparisons have evidence, and that the disposition of unresolved failures, unexecuted cases, and inconclusive results has been approved. Also verify that the generators and checkers are not disabled.

List the seed count, number of generated operations, total execution time, and coverage increase side by side as indicators of search volume and bias. Do not directly calculate the probability of undiscovered bugs or correctness over all inputs from these numbers. Even with exception approval, do not change unmet requirements to passed status.

Map the plan, seed list, constraint version, execution breakdown, and handling of unmet items to [Sign-off record](../templates/signoff-record.md).

## 11. Primary sources

- [Accellera UVM 1.2 User's Guide](https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf): Referenced data generation and constraint layering in Section 3.1, and scenarios and coverage in Sections 4.7 and 4.10.
- [UVM sequence API](https://github.com/accellera-official/uvm-core/blob/main/src/seq/uvm_sequence_base.svh) and [Object seeding](https://github.com/accellera-official/uvm-core/blob/main/src/base/uvm_object.svh): Confirmed the randomization and transmission flow, and the handling of seeds by type name and instance name.
- [Verilator runtime arguments](https://verilator.org/guide/latest/exe_sim.html): Confirmed examples of seed and solver log settings. In the adopted environment, confirm the specification of that version of the tool.

The plan, closure criteria, and nine proposed interrupt runs were developed for this repository.

## Additional examples to run locally

[Example of shrinking a failed operation sequence](../../examples/local-failure-reduction/README.md) and [Example of adjusting stimulus from observed coverage](../../examples/local-coverage-feedback/README.md) can be executed locally. The first removes operations while reproducing the same violation. The second changes the search while preserving the comparison and acceptance criteria.

We also provide [Example of executing SV constrained-randomization](../../examples/local-uvm-random/README.md). Check the return value of `randomize()`, legality of generated values, comparisons with an independent scoreboard, 24 native bins, and reproducibility of inputs from the same seed. Separate negative tests detect unsatisfiable constraints and disabled coverage collection. Their observations do not count toward normal-case coverage.
