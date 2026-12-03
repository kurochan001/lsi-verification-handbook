# Measuring code coverage and investigating gaps

[日本語](code-coverage.ja.md)

Code coverage measures which RTL statements, branches, expressions, signal transitions, and state transitions tests exercised. Compare it with the requirement conditions selected for [Functional coverage](functional-coverage.md) to identify implementation paths absent from the functional model or stimulus. Use a scoreboard or assertions to judge expected values and behavior.

To try the workflow, start with the [Code coverage example](../../examples/local-code-coverage/README.md). Use Verilator to measure a baseline with coverage gaps, add tests, merge databases from the same configuration, and generate annotated source. The [Existing bus example](../../examples/local-bus-validation/README.md) also combines protocol, performance, and X checks with line and toggle measurements.

<a id="1-指標と計測対象を決める"></a>

## 1. Select metrics and measurement scope

| Metric | Main checks | Interpreting the measurement |
| --- | --- | --- |
| Lines and basic blocks | Execution of statements or consecutive operations | One physical source line can map to more or fewer than one counter |
| Branches | True and false outcomes of an if, alternatives in a case, and similar choices | Executing the line can still leave one branch unvisited |
| Conditions and expressions | Logical condition values and contributions of individual terms | Definitions differ from truth tables, short-circuit evaluation, and MC/DC. Check the tool's metric definition |
| toggle | Signal bit transitions such as 0→1 and 1→0 | Check initialization-only or reset-only transitions, direction, widths, exclusions, and handling of clocks |
| FSM states | Visits to extracted states | Tool extraction can miss FSMs present in the source |
| FSM transitions | Transitions between extracted states | Check handling of conditional transitions, self-loops, reset, and synthesized default paths |

Metric definitions depend on the selected tool and version. In the plan, record the RTL, configurations, hierarchy, source and tool revisions, build options, measurement interval, mandatory points, required hits per metric, and reasons for exclusions. Distinguish an item that was never instrumented from an instrumented item with no hits.

For example, this Verilator 5.052 run uses `--coverage-line` for `line` and `branch`, `--coverage-toggle` for bit transitions by direction, `--coverage-expr` for logic expressions, and `--coverage-fsm` for extractable FSM items. Also inspect the types, counts, and identifiers in the generated database. Expression coverage counts the contribution of individual terms. It does not establish MC/DC. Automatic FSM extraction also recognizes only certain coding patterns. [Official measurement documentation](https://verilator.org/guide/latest/simulating.html#coverage-analysis), [Options](https://verilator.org/guide/latest/exe_verilator.html#cmdoption-coverage-line)

## 2. Measure baseline tests and identify gaps

```mermaid
flowchart TD
  accTitle: From code coverage gaps to additional verification
  accDescr: Fix the scope and metrics, then run functional comparisons and collect coverage. Analyze gaps, adjust stimulus or models, and reassess after merging passing databases for the same configuration.
  P["Fix scope, metrics, and mandatory targets"] --> T["Run tests, expected-value comparisons, and measurements"]
  T --> C["Review hits, misses, and missing measurements by metric"]
  C --> A["Investigate stimulus, requirements, implementation, and the basis for exclusions"]
  A --> N["Run the necessary additional tests or fixes"]
  N --> M["Merge passing databases from the same configuration"]
  M --> R["Reassess gaps, denominators before and after exclusions, and comparison results"]
  R -- "Open items remain" --> A
```

Correct baseline results can still leave alternative operations, error handling, response stalls, and reset interruptions unchecked. Inspect zero-count items by source location, hierarchy, condition, state, and signal bit along with the aggregate percentage. Treat a missing database, missing metric, or incompatible source revision as a measurement failure.

When initialization alone increments counters, define the measurement start and, for example, clear the counts at that point. Retain separate checks for any excluded initialization or reset interval. This example clears counters after preliminary initialization and then measures resets included in the subsequent input sequence.

<a id="3-未達を分析し必要な試験へ戻す"></a>

## 3. Analyze gaps and identify the tests needed

Classify each gap by considering the following.

1. A specified feature is missing from requirements, functional coverage, or tests.
2. Insufficient stimulus, constraints, ordering, load, or configurations prevented a hit.
3. An incorrect condition, dead code, or another issue requires implementation review.
4. The item is inapplicable to this configuration, or evidence establishes it is unreachable.
5. Disabled measurement, lack of extraction, optimization, or a tool limitation prevented generation of the coverage point.

If required behavior is missing, add the corresponding requirements, functional targets, and checkers. Stimulus that raises the percentage without checking the result cannot establish a requirement pass. When classifying an item as unreachable, retain the specification, structural evidence, or [Checking reachability with formal verification](formal-verification.md#8-check-for-missing-proof-obligations-and-assess-defect-detection) that supports the decision.

For every exclusion, record location, revision, metric, configuration, reason, supporting evidence, review, and expiration conditions. Some protection paths unreachable with normal inputs still require fault injection. Retain the original denominator and records of zero counts before exclusions. The example treats two default-related points of a two-bit state with all four encodings enumerated separately from the mandatory verdict. Both remain visible in the raw uncovered list.

The [Proving unreachability for coverage gaps](../../examples/local-coverage-unreachable/README.md) distinguishes gaps reached by additional stimulus from those proved unreachable under stated assumptions. Reconcile the proof result, assumptions, source hash, and tool version before accepting an exclusion.

## 4. Merge only compatible databases

Merge databases from normal tests that passed their functional and completion checks and share RTL, hierarchy, parameters, measurement settings, tool, point definitions, and exclusion rules. Evaluate each configuration separately and exclude failed, incomplete, diagnostic, and mutation runs from the passing numerator. Retain the original run IDs and databases so that every merged counter can be checked against the sum of its inputs.

The [Runnable example](../../examples/local-code-coverage/README.md) evaluates coverage after merging the baseline and additional tests. The [Functional coverage exercise](../../examples/local-functional-coverage/README.md) uses different aggregation criteria and requires all bins in each normal run. Choose the aggregation unit and criteria before execution.

Tools such as [verilator_coverage](https://verilator.org/guide/latest/exe_verilator_coverage.html) can inspect the database and annotate source. Align annotation thresholds with the runner's required hit counts and inspect the uncovered list alongside colors and aggregate percentages.

## 5. Closure and retained evidence

Record input versions and hashes, configurations, options, per-metric denominators, hits and gaps, values before and after exclusions with reasons, merge inputs, original databases and annotated source, and comparison results, unmatched items, and completions from the same run. Map the evidence to the [Verification plan](../templates/verification-scope.md) and [Sign-off record](../templates/signoff-record.md).

100% code coverage establishes that the measured implementation paths were reached. Required behavior may still be missing from the implementation, or a calculation may produce an incorrect value despite executing. The example demonstrates that a circuit with a corrupted arithmetic result fails the expected-value comparison even when it meets mandatory code coverage. Assess verification closure using requirement-pass evidence, functional coverage, and code coverage together.
