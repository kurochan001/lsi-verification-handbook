# Tracking verification metrics and judging closure

[日本語](verification-metrics-and-closure.ja.md)

The verdict from a single regression cannot show whether verification is nearing completion. Review how defects were found, open counts, coverage, and verdict instability **across successive runs**, then examine defects that escaped verification. This guide explains how to construct and interpret these metrics. [Runnable example](../../examples/local-closure-trend/README.md) builds a trend table from 11 fictional runs and checks every figure against an independent implementation and a manual count.

Metrics inform a decision. Even a complete set of figures does not establish pass or sign-off by itself. Record the final decision, evidence, and accountable reviewer in [Sign-off record](../templates/signoff-record.md).

## 1. Count the results of one run correctly

Before examining trends, define how to count each individual run. An incorrect counting rule distorts every trend based on it.

| Result | Counting rule | Common mistake |
| --- | --- | --- |
| Pass | All planned cases completed and their verdicts passed | Accepting a run that finished with fewer cases than planned |
| Failed | The case completed and a checker reported a failure | Counting an environment issue such as a missing tool or full disk as a design failure |
| Incomplete | Timed out, never started, or stopped early | Treating a timeout as a pass. Or counting it as a detected design defect |

For these metrics, count incomplete separately from pass and fail. For repeated timeouts, follow [Failure triage](failure-analysis.md) to distinguish a design hang, runner time limit, and contention on the host. [Unified runner](../../tools/REGRESSION.md) rejects timeouts and missing planned cases. Its `summary.json` result can serve as direct input.

## 2. Track how defects are found

For each defect, record the run that found it, the run that verified its fix, and any run where it recurred.

- **Separate newly found defects from recurrences.** Counting a previously resolved bug as new can make discovery rates appear steady when they are falling.
- **Count a resolution in the run that verified the fix.** Record the run that passed the same input after the fix was applied.
- **Separate design and testbench defects from environment failures.** Exclude environment failures from the design quality metric. Keep a separate count of environment failures. Frequent environment failures also weaken confidence in design results from that period.
- **Record how each defect was found.** Methods include regression, review, formal verification, and subsystem integration. If regression finds nothing while review continues to identify defects, investigate gaps in regression stimulus or checkers.

A falling count of new defects is one indicator of closure. The same decline can also result from unchanging stimulus, weak checkers, or regressions that have stopped running. Cross-check the trend against the following metrics and [Checking detection capability with mutants](mutation-verification.md).

## 3. Count open defects

At the end of each run, count defects found or reopened minus the defects whose fixes have been verified. Break down the count by severity.

- Open defects can remain even after the overall regression passes. They may have been found in review or may still lack a regression case that reproduces them.
- Do not infer that no defects are open from a passing regression. The regression verdict and defect records are separate sources of information.

## 4. Track coverage over time

Plot or tabulate each coverage metric separately.

| Rule | Reason |
| --- | --- |
| Keep functional coverage and code coverage separate | Their denominators have different meanings. A combined percentage cannot establish completion of either metric |
| Count coverage only from passing runs | A target hit during a failed run does not show that correct behavior reached it |
| Report the number of configurations excluded from the count | A percentage can reach 100% simply because fewer configurations were counted |
| Record changes to the denominator | Adding a goal can reduce the percentage, and removing code can shrink the denominator. Neither change alone shows a design regression |

In the example table, one run appears to reach functional coverage of 60/60 (100%). Two of the six configurations were excluded, so verification was incomplete. Read the percentage together with its denominator and the number of omitted configurations. See [Functional coverage](functional-coverage.md) and [Code coverage](code-coverage.md) for planning coverage and addressing unmet targets.

## 5. Measure regression stability

Count a job as flaky when it both passes and fails under the same plan.

- **The same plan** means the same commit, seed, and profile, hence the same stimulus. Different seeds produce different stimuli. Different results across seeds do not by themselves indicate flakiness. Treat a failure on another seed as a lead to a defect.
- **Exclude incomplete runs from the pass/fail stability count.** A pass paired with a timeout calls for timeout diagnosis, not a flaky verdict.
- Flakiness can result from testbench races, uninitialized values, interference between parallel jobs, or time-dependent checks. Until the cause is fixed, a pass from a flaky job cannot support closure.
- A passing retry does not erase the first failure. [Run history report](../../tools/REPORTING.md) retains the initial failure and judges the last attempt without falling back to an earlier success.

A flaky regression is unreliable even if the rate of new defects appears to drop. Track the number of flaky jobs over time as a metric in its own right.

<a id="6-流出した不具合の振り返り"></a>

## 6. Review escaped defects

An escaped defect is one discovered after the final regression, during subsystem integration, prototyping, silicon evaluation, or after shipment. Escaped defects identify gaps in verification plans and methods.

| Questions for the review | Example |
| --- | --- |
| Where was the defect found? | Subsystem integration, an FPGA prototype, or silicon bring-up |
| Why did verification miss it? | Misread specification, missing scenario, stimulus that never reaches the condition, missing checker or coverage goal, or overly strong formal assumptions |
| Which check should have detected it? | Stimulus that keeps a new request asserted during processing, or a waveform valid only in the middle half of a bit |
| What was added? | A fixed regression, checker, coverage target, or review question |
| Could the same kind of gap be present elsewhere? | Testbenches using the same pattern or components using the same handshake |

Record the review in [Escaped defect analysis template](../templates/escape-analysis.md). Add the missed pattern to [Review checklist](../templates/review-checklists.md). The review checklist includes gaps found in this repository, such as no idle cycle, no request while busy, or testing a value exactly at a bound without also testing one past it.

## 7. Decide whether verification has converged

Set closure criteria during planning. Choosing criteria afterward to match observed results defeats their purpose.

| Example criterion | Metric to check |
| --- | --- |
| No failed or incomplete jobs in the last several regressions | Pass, fail, and incomplete counts for each run |
| Zero open defects at or above the specified severity | Open defect counts |
| Every mandatory functional coverage goal reached and every configuration accounted for | Coverage by metric and the number of excluded configurations |
| Root causes of all flaky jobs resolved | List of flaky jobs and associated defect records |
| New defect discovery has slowed and detection capability has been checked | Trend in newly discovered defects and mutant detection results |

Record each unmet criterion as unmet. If proceeding by exception, an authorized reviewer records the rationale and residual risks. The runnable example lists unmet criteria. It does not approve sign-off.

## 8. Runnable example

[Verification closure trend example](../../examples/local-closure-trend/README.md) combines the metrics above in one table using 11 fictional runs. The example introduces nine counting errors into the generator, including treating timeouts as passes, counting recurrences as new defects, including coverage from failed runs, and treating different seeds as flakiness. An independent recount must disagree at the designated point. For an example of collecting history from a real timeout and retry, see [Run history report example](../../examples/local-regression-report/README.md).

## 9. Scope of this guide

- The guide gives no universal defect count or percentage that establishes closure. Suitable thresholds depend on the product, development stage, and risk.
- The guide does not cover specific defect or verification management products. The counting rules in sections 1–6 apply regardless of tool.
- See [Verification reduction](verification-reduction.md) for reducing workload and selecting tests, and [Continuous regression](continuous-regression.md) for operating the regression.
