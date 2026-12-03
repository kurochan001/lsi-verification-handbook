# Organizing functional coverage with covergroups

[日本語](functional-coverage.ja.md)

This guide expands Section 9.11 of the [General verification procedure](spec-to-verification-method.md). Turn the requirements and feature inventory into observable goals for operations, states, transitions, results, and combinations. Measure their occurrence with SystemVerilog covergroups. Review what belongs in the coverage model. Assess coverage of its explicit targets separately from verification of the entire specification.

This guide presents the repository's procedure, a teaching collector, and examples measuring actual RTL. A covergroup records whether the bins it defines have been hit. Use a scoreboard, SVA, or another checker to establish whether the result meets the requirement, and link its evidence to the hit.

## Reading order and runnable examples

Functional coverage measures whether selected conditions derived from the requirements occurred. Use it alongside code coverage of the implementation's lines and branches and scoreboards or assertions that check results. The [Glossary](../glossary.md#3-coverage-and-closure) distinguishes the terms, and the [FAQ](../faq.md#10-measuring-functional-coverage) explains environments and measurement methods.

1. In Sections 1–5, define requirements and targets, observation times, configurations, exclusions, and their relationship to comparison results.
2. Use the [DRAM, SHA-256, and switch examples](../../examples/local-functional-coverage/README.md) to collect coverpoints and crosses at actual interface pins and reconcile the bin set and hit counts in the database. The [UVM example](../../examples/local-uvm-random/README.md) connects a monitor to a subscriber.
3. Use [Section 7](#7-aggregation-merging-and-closure-criteria) to examine gaps and per-configuration totals, then record them in the [Verification plan](../templates/verification-scope.md) and [Sign-off record](../templates/signoff-record.md).

The native measurement examples require Verilator 5.052, Python 3.10 or later, a C++20 compiler, and make. The linked examples provide prerequisites, commands, mandatory bins, and diagnostics for disabled collection or insufficient stimulus. The interrupt collector in Section 6 and the temporary harness check in Section 9 are separate from these RTL regressions.

## 1. Build a coverage model from the feature inventory

Cross-check specification sections, register tables, state transitions, and use cases to identify targets from the following viewpoints.

| Aspect | Examples of items to turn into bins or targets |
| --- | --- |
| Features and operations | Read, write, transfer, stop, notify, clear, and other operations |
| States and modes | Before and after initialization, idle and busy, enabled and disabled, power state, and privileges |
| Values and boundaries | Zero, maximum and minimum, width and signedness, and FIFO empty, full, and neighboring values |
| Transitions and scenarios | Start to completion, interruption to resumption, error to recovery, and before and after configuration changes |
| Result | Normal responses, specified errors, timeouts, interrupts, and data retention |
| Interactions between features | Operation × state, mode × response, contention for shared resources, concurrent events, and priority |
| Configurations and instances | Required parameters, product variants, channels, ports, and IP instances |

For each target, record the requirement ID and revision, applicable configurations, observation point, covergroup/coverpoint/bin/cross identifiers, sampling conditions, and checker that determines pass or fail. If several bins cover one requirement, identify which bins are mandatory. A bin name alone does not establish traceability to a requirement.

Review traceability in both directions, from each model item to the specification and from each requirement to the targets observing it. Check for missing exceptions, recovery behavior, and interactions as well as the number of generated bins. Further references include Section 4.10 of the UVM [Functional coverage guidance](https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf) and OpenTitan's [Verification planning and coverage practice](https://opentitan.org/book/doc/contributing/dv/methodology/index.html).

## 2. Choose the granularity of coverpoints, bins, and crosses

- **Value bins** should identify the specification's equivalence classes and boundaries. If a single bin spans a broad range, one value can fill the bin. The other values remain unchecked.
- For **Bin arrays and automatic bins**, review how many value partitions are created and what each means. Define mandatory boundaries and exceptions explicitly alongside the automatic partitioning from `auto_bin_max`.
- **Transition bins** count transitions between samples. When sampling selected events, distinguish successive clock cycles from successive completed operations. Look for apparent transitions that cross a case boundary or reset.
- A **cross** defines the required combinations of axes. Two coverpoints A and B can each reach 100% while combinations in A × B remain uncovered. Compare the automatically generated combinations with the approved mandatory set.

Choose granularity that reflects the function being verified. For example, grouping nearly full and midrange occupancy in one bin can hide a missing boundary test. A Cartesian product of unrelated bit values can create many bins without a useful target. See [Cross coverage](feature-interaction-verification.md) for selecting feature interactions.

## 3. Sample observations from the same case

Count acceptances, completions, and states observed by the monitor. Planned transactions and the start of a driver attempt alone provide no hit. Associate the case and transaction IDs with the pre-acceptance state and resulting behavior before sampling.

Choose between sampling on a clock event and explicit sampling with `sample()`. Align the monitor, clocking block, and DUT NBA updates so that a sample does not mix pre-update and post-update values from the same edge. Review sampling conditions expressed with `iff`. `iff` determines whether to accept a sample. Bin definitions still need to match the requirements.

In UVM, an analysis port can deliver observations to a subscriber for coverage collection. If information arrives from several monitors, use a collector to correlate observations from the same transaction. Preserve retained transactions, for example by copying them before handles are reused. Count each occurrence for a given case once.

For long scenarios, an SVA sequence, cover property, or observation history can establish completion, which a covergroup can then count as an attribute. Relate covergroups for values and combinations to [SVA cover](sva-verification.md) for timing relationships.

<a id="組合せモデルの計画上の充足と観測を分ける"></a>

### Distinguish planned combinatorial coverage from observed occurrences

Keep the [Three metrics for feature interaction coverage](feature-interaction-verification.md#61-distinguish-planned-coverage-observed-hits-and-passes-with-checked-results) separate even when using pairwise or variable-strength generation. Keep separate records for planned factor-level pairs covered by generated cases, acceptances/states/timing actually observed by the monitor, and completed, passing checks for those same cases.

Assign a target set and IDs to each two-factor combination, selected higher-order cross, and timing relationship. Even with pairwise generation, automatically crossing all factors when measuring can produce a large number of bins. Use targeted small crosses, explicit bins, or an observer or software collector keyed by target ID. Match the granularity of generation and measurement.

Document why one target can represent several requirements if they share an ID. Credit the result only after verifying that the collector exists, is enabled, and that the relevant checker has completed. The [Cross-coverage model and results record](../templates/interaction-coverage-plan.md) is a template for recording results. It adds no automatic aggregation to the current runner.

## 4. Manage exclusions and measurement options

| Setting or decision | Treatment in this procedure |
| --- | --- |
| `ignore_bins` and inapplicable combinations | Record the specification or configuration basis for each exclusion and its approval. An unhit item alone is not grounds for exclusion |
| `illegal_bins` | Link each declaration of a prohibited condition to a checker or diagnostic that can affect the verdict. A declaration alone does not establish adequate checking |
| `option.at_least` | Set the required hit count for each bin in advance. More hits do not automatically exercise more distinct values or paths |
| `goal` and `weight` | Keep aggregate displays and weighting separate from the acceptance criteria for mandatory goals. A lower target does not resolve an uncovered item |
| `per_instance` and aggregation | Retain per-instance details and distinguish them from a type-wide average or union |

Calibrate values reported by the coverage API with known samples. The [Cross-check of an 11-bin model](uvm-practical-design.md#62-distinguish-the-overall-bin-fraction-from-the-average-across-coverage-items) records the differences among the overall bin fraction, the average by coverage item, and Verilator 5.052 results from `get_inst_coverage()` and `get_coverage()`. Independently check the mandatory bin list, actual counters, and completion of the corresponding checks.

Changing exclusions changes the denominator. Retain the model, denominator, and number and justification of exclusions before and after each change to give the percentages context. Distinguish prohibited behavior, inapplicability in a configuration, unimplemented behavior, proven unreachability, and an unhit target.

If channel A hits half the targets and channel B hits the other half, a 100% union still leaves each channel partially covered. Even when using `option.per_instance = 1`, check the API queried, type-level aggregation, and database merge settings, then evaluate the targets for each required instance.

## 5. Track coverage observations separately from checker verdicts

Link the following two records for the same case.

1. **Observed coverage** asks whether the required inputs, operations, and prior state actually coincided and the result was observed.
2. **Coverage of cases with passing checkers** asks whether the comparisons and assertions required for that case actually completed and passed.

Retain observations from failed cases for diagnosis of gaps. A bin hit by an operation with an incorrect result cannot establish a passing requirement. Exclude cases with missing or incomplete checks from coverage of passing cases. Retain whole-test failures and execution errors separately.

Collect coverage of passing cases only when the checker for the target requirement completes and passes. Identify the corresponding checker explicitly. The observed value alone cannot decide whether a case qualifies. Wait for case completion. An early successful comparison cannot qualify a case if a required later response is lost. Use case and run IDs to trace back to the original comparisons, waveforms, and assertion results.

## 6. Example: interrupt functions with a covergroup

Use the same illustrative specification as [Interrupt IP from the feature interaction guide](feature-interaction-verification.md#7-example-conflict-between-event-occurrence-and-w1c-clear). Treat one state update as a case and group the event/clear combinations into hold, clear, set, and simultaneous set and clear. Require every combination with prior PEND 0/1 and IRQ_EN 0/1 for `4 × 2 × 2 = 16` targets.

Also classify the observed PEND updates into four pairs: 00, 01, 10, and 11. Each pair contains the before and after values from the same case. Values from distinct cases must remain separate. Plan reset, interruption, and recovery scenarios separately.

The following example collector accepts observations and checker results. Call `record_case()` once when acceptance and post-update observations are available for the same case and all required checker results are final.

```systemverilog
module irq_function_coverage;
  covergroup irq_cg with function sample (
    input bit [1:0] operation,
    input bit pending_before,
    input bit pending_after,
    input bit irq_enable
  );
    option.per_instance = 1;
    option.at_least = 1;
    type_option.merge_instances = 0;

    cp_operation: coverpoint operation {
      bins hold_state = {2'b00};
      bins clear_only = {2'b01};
      bins set_only = {2'b10};
      bins set_and_clear = {2'b11};
    }
    cp_before: coverpoint pending_before {
      bins zero = {0}; bins one = {1};
    }
    cp_enable: coverpoint irq_enable {
      bins masked = {0}; bins enabled = {1};
    }
    cp_update: coverpoint {pending_before, pending_after} {
      bins stay_zero = {2'b00};
      bins rise = {2'b01};
      bins fall = {2'b10};
      bins stay_one = {2'b11};
    }
    x_atomic: cross cp_operation, cp_before, cp_enable;
  endgroup

  irq_cg observed = new();
  irq_cg checked = new();
  int unsigned incomplete_cases = 0;
  int unsigned unknown_cases = 0;

  function automatic void record_case (
    input bit complete,
    input bit checker_executed,
    input bit checker_passed,
    input logic event_seen,
    input logic clear_seen,
    input logic pending_before,
    input logic pending_after,
    input logic irq_enable,
    input logic irq_after
  );
    if (!complete) begin
      incomplete_cases++;
    end else if ($isunknown({event_seen, clear_seen, pending_before,
                            pending_after, irq_enable, irq_after})) begin
      unknown_cases++;
      $error("IRQ_COVERAGE_UNKNOWN");
    end else begin
      observed.sample({event_seen, clear_seen}, pending_before,
                      pending_after, irq_enable);
      if (checker_executed && checker_passed)
        checked.sample({event_seen, clear_seen}, pending_before,
                       pending_after, irq_enable);
    end
  endfunction
endmodule
```

`observed` and `checked` are separate instances of the same type. Inspect each instance's `x_atomic`, coverpoints, and bins instead of relying on one percentage for the entire type. The collector checks that values are known before passing them to a bit type so a conversion of X/Z to 0/1 cannot create a false hit.

**Recording observed cases and cases with passing checks separately**

```mermaid
flowchart TD
  accTitle: Observed coverage and coverage of cases with passing checkers
  accDescr: Separate incomplete or unknown-valued cases. Record completed cases with known values in observed. Also record the case in checked only when its checker ran and passed.
  M["Match observations and checker results using the same case ID"] --> C{"Is the case complete?"}
  C -- "No" --> I["Record as incomplete"]
  C -- "Yes" --> K{"Are all observed values known?"}
  K -- "No" --> X["Record the unknown value and report an error"]
  K -- "Yes" --> O["Sample into observed"]
  O --> J{"Did the checker run and pass?"}
  J -- "Yes" --> P["Also sample into checked"]
  J -- "No" --> F["Keep the verdict and outstanding issues outside the passing-case count"]
```

The diagram shows how `record_case()` in Section 6 classifies cases. The underlying verdict record sent to the collector also identifies checkers that did not run or failed and records the final status of the entire test.

The collector generates no expected values. The [SVA checker](sva-verification.md#5-example-of-event-and-w1c-priority) or a scoreboard checks the PEND update and IRQ value and supplies the corresponding verdict. Do not fix `checker_passed` to a constant or credit an assertion solely because it reported no violation when its antecedent never occurred.

These 16 targets classify basic state updates. The existing 12 cross targets cover timing before and after an interaction. Include both the basic function and the timing of interactions in the verification plan. Adding coverpoint and cross bins produces a bin count. It does not count distinct requirements.

<a id="7-集計mergeと完了条件"></a>

## 7. Aggregation, merging, and closure criteria

Define the mandatory bin and cross targets and required hit counts. For each requirement, feature, configuration, and instance, report numerator, denominator, gaps, and the reasons for exclusions or pending decisions. Check whether an aggregate covergroup percentage hides mandatory bins or entirely missing functionality.

When combining databases across seeds, check the coverage model, requirement revision, DUT and checker inputs, configuration, and instances. Check compatibility before merging different models or configurations and retain the original run IDs and databases. Label observations from failed runs used for diagnosis separately from evidence for passing requirements.

Closure requires evidence that each mandatory feature, state, transition, and cross target was reached and that the necessary checks for that case passed. Review the specification, requirements, and interaction matrix for targets omitted from the model. A 100% covergroup cannot establish coverage of omitted features, all values, or all paths.

Investigate insufficient stimulus, overly restrictive sampling or generation constraints, sampling errors, unresolved applicability, and behavior made unreachable by the specification. Possible actions include adjusting weights or scenarios in the [Random regression](constrained-random-verification.md), adding a directed test, or using [Formal reachability analysis](formal-verification.md#8-check-for-missing-proof-obligations-and-assess-defect-detection). An unreached cover at finite depth alone does not justify excluding a bin.

When the specification, features, or configurations change, review the bins, crosses, exclusions, required hit counts, and checker mappings again. Update the [Sign-off record](../templates/signoff-record.md) with results and outstanding items.

See the [Dedicated procedure](code-coverage.md) for code coverage metrics, collection, and database merging, and the [Runnable example](../../examples/local-code-coverage/README.md) for using additional tests to close gaps.

Also use [Investigating code coverage gaps](verification-gap-review.md#10-analyze-and-resolve-code-coverage-gaps) to identify omissions in the functional model. Treat line, branch, toggle, and FSM coverage as distinct metrics. Review implementation paths absent from the functional goals and protection paths unreachable during a normal regression.

### Align configurations and verdicts before aggregation

Check whether observations from each run are eligible, then aggregate results from the same model revision and configuration.

```mermaid
flowchart TD
  accTitle: Align configurations and verdicts before aggregation
  accDescr: Check whether observations from each run are eligible, then aggregate results from the same model revision and configuration.
  R["Record of targets reached by the case"] --> C{"Are comparison, collection, and execution valid?"}
  C -- "Yes" --> V["Reconcile model revision, configuration, and instance"]
  C -- "No" --> N["Record diagnostics, failures, and missing data separately"]
  V --> M["Aggregate databases and observations at the approved granularity"] --> G["Check for gaps per configuration"]
```

The figure shows a general aggregation procedure. The local-uvm-random example additionally requires all 24 bins in each normal run. A union across runs cannot fill a gap in one run.


## 8. Example record

This is a functional verification plan that has not been executed. The current matching kit uses a different input format.

```json
{
  "plan_id": "IRQ-FUNCTION-COVERAGE-EXAMPLE",
  "plan_revision": 1,
  "related_requirements": [
    "IRQ-PEND-EVENT-SET", "IRQ-PEND-W1C-CLEAR",
    "IRQ-PEND-EVENT-W1C-PRIORITY", "IRQ-PEND-HOLD", "IRQ-OUTPUT-ENABLE"
  ],
  "configurations": ["irq-base"],
  "collector": "irq_function_coverage",
  "checker": "irq_sva_checker",
  "covergroup_type": "irq_cg",
  "observed_instance": "observed",
  "checked_instance": "checked",
  "mandatory_cross": "x_atomic",
  "required_cross_bin_count": 16,
  "state_update_coverpoint": "cp_update",
  "required_state_update_bin_count": 4,
  "minimum_hits_per_bin": 1,
  "run_ids": [],
  "status": "not_run"
}
```

## 9. Scope of the collector check

On 2026-10-25, the collector from Section 6 was connected to a temporary harness and run with Verilator 5.052 and `--binary --coverage`. Known observation records and checker results were supplied, and an independently enumerated bin set was compared with the database bins and instance-query results.

| Cases supplied | Observed result |
| --- | --- |
| All 16 valid combinations | Mandatory cross coverage is 16/16 both for observed cases and for cases with passing checks |
| Omit the one hold case with prior PEND=0 and IRQ_EN=0 | Each coverpoint still hits all its bins, but the mandatory cross reaches only 15/16 |
| Supply results in which clear takes priority during simultaneous events | Observed coverage reaches 16/16, but four checker failures leave passing-case coverage at 12/16 |
| Checker did not run | Observed coverage is 16/16 and passing-case coverage is 0/16 |
| Incomplete cases | Observed and passing-case coverage are both 0/16, with 16 incomplete cases recorded |
| Supply the same combination 16 times | Only 1/16 mandatory cross targets is reached, despite 16 observations |
| Distribute cases with prior PEND=0 and PEND=1 across two instances | Each instance reaches 8/16. A database union of 16/16 cannot establish closure for either instance |

This environment lacked direct coverpoint and cross query APIs, and an instance query with omitted arguments caused a code-generation issue. The database also combined the bins of instances sharing a type. From that database alone, observed coverage, passing-case coverage, and individual instances could not be evaluated separately. The check used instance queries together with known inputs and the bin breakdown. Confirm that both the original data and reports from the chosen tool retain the breakdowns required.

The test exercised the collector with synthetic two-state observation records. It did not evaluate a product DUT, X/Z, all coverage options, or the tool's support for transition bins. The temporary harness was solely for this check.

## 10. Primary sources

- Section 4.10 of the [Accellera UVM 1.2 User's Guide](https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf) informed the coverage model and the relationship between collection and verification targets.
- [OpenTitan verification methodology](https://opentitan.org/book/doc/contributing/dv/methodology/index.html) provides an example linking a verification plan, functional and code coverage, and review.
- [Verilator coverage documentation](https://verilator.org/guide/latest/simulating.html#covergroup-coverage), [Supported languages](https://verilator.org/guide/latest/languages.html), and the [Coverage aggregation tool](https://verilator.org/guide/latest/exe_verilator_coverage.html) document covergroup support, enablement, and database aggregation. Check the chosen tool revision for unsupported or ignored constructs.

The model, collector, and sample records were developed for this repository. The code examples were written independently of the standard.

## Additional examples to run locally

The [Example of adjusting stimulus from observed coverage](../../examples/local-coverage-feedback/README.md) selects the next operation from coverage logs observed on real RTL. Compare against a fixed distribution with the same cycle budget and exclude observations from failed runs. This teaching example uses procedural target counts. The native covergroup database example provides a separate measurement.

The [Native covergroup example](../../examples/local-uvm-random/README.md) samples actual APB completions for address, read/write direction, errors and their crosses, and simultaneous events and W1C. For each configuration and each normal run, check the list of 24 bins and their hit counts in the Verilator `coverage.dat`. Combine fixed boundary operations with random stimulus. Keep databases from failed runs or runs with disabled collection out of the normal regression.

## Example of combinatorial coverage from observed behavior

The [APB and interrupt comparison example](../../examples/local-apb-irq-coverage/README.md) records actual signals before and after updates and per-cycle verdicts. A Python collector measures 96 two-factor targets, 32 priority targets, and 48 timing-relationship targets. Track planned coverage, actual observations, and observations in normal cases where all checks passed separately. Identify gaps for each configuration. The example also retains the existing catalog's 44/45 targets. It uses a separate measurement method from a native covergroup database.

## Measure native covergroups with open-source tools

Added [DRAM, SHA-256, and packet-switch measurements](../../examples/local-functional-coverage/README.md). Run `covergroup`, `coverpoint`, and `cross` with the installed Verilator 5.052 and check the database's bin set, all hits, and expected count per bin. The [Official support documentation](https://verilator.org/guide/latest/languages.html#coverage) describes partial support. Exercise the selected constructs with the actual tool version.

The configurations require 18, 17, and 14 bins respectively. Runs from another configuration or seed cannot fill missing bins. Normal runs must also pass the original expected-value comparisons and completion checks. The examples include diagnostics for insufficient stimulus and disabled sampling. This provides evidence separate from the existing procedural coverage targets aggregated from `COVER` logs.

Functional coverage can be implemented with more than one sampling mechanism. Procedural observations can support the plan when their requirement mapping, observation point, denominator, sampling conditions, and gap criteria are explicit. Moving to a covergroup alone cannot recover omitted targets or correct faulty sampling. Check the measurement environment's own detection capability and hit counts.
