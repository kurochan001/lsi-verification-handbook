# Tabulating closure trends from regression history

[日本語](README.ja.md)

This is an example of creating a single table that shows the trends in pass/fail status, unresolved defects, coverage, flaky results, and defect leakage, based on the results of multiple regression runs and defect records. All numbers in the table are cross-checked against a separately written counting script and manually counted expected values. The method for creating and interpreting metrics is described in [Verification metrics and convergence criteria](../../docs/method/verification-metrics-and-closure.md).

The history in `data/` is **Fictional data** created for this example. The results of 11 regression runs are written in the same format as `summary.json` in [Unified runner](../../tools/REGRESSION.md) (`id`, `success`, `started`, `message`), and the job names are also set to fictional values such as `ip-fifo`. These figures are illustrative. They are not measured results from this repository.

```sh
python3 examples/local-closure-trend/run.py --out artifacts/closure-trend
python3 examples/local-closure-trend/run.py --profile nightly --out artifacts/closure-trend-nightly
```

It runs only on Python 3.10 or later. Simulators are not used.

## Input

| File | Description |
| --- | --- |
| `data/index.json` | Regression execution order. The table is created in this order. |
| `data/campaigns/c01.json`〜`c11.json` | Results for one run. Date, commit, seed, profile, per-job results, and functional coverage and code coverage (hit count and denominator) for passed jobs. |
| `data/issues.json` | Defect records with the runs that first revealed the defect, confirmed a fix, or showed recurrence, plus escaped defects discovered after the final run |
| `data/criteria.json` | Convergence criteria (number of recent stable runs, allowed unresolved count, functional coverage completion, resolution of fluctuations). |

## Counting conventions.

| Column | Counting rule |
| --- | --- |
| Pass, Fail, Incomplete | `job timeout` and `command timeout`, and jobs that did not start are **Incomplete**. Do not count as pass or fail |
| New, Recurrence, Resolved, Unresolved | Only defects in the circuit and testbench. Do not count recurrences as new. Resolved is counted in the execution that verified the fix. |
| Environment | Runner or environment failures. Separate from the number of circuit defects |
| Functional coverage, code coverage | Separate by metric; do not sum them up. Count only the jobs that passed |
| Uncounted | Number of jobs for which coverage was not counted (failed, incomplete, no record) |
| Fluctuation | Number of jobs that produced both pass and fail results under the same plan (commit, seed, profile). Different seeds produce different plans; incomplete items are not counted in the assessment. |

Executions with changed denominators (e.g., adding targets or removing code) are listed separately below the table. Even if the coverage percentage appears to decrease, a change in the denominator does not indicate a regression in the circuit.

## Execution results (smoke, seed 17)

This is the table for `trend.md` created by this example.

| Run the example | Date | Commit | seed | Schedule | Pass | Failed | Incomplete | New | Reproduction | Resolution | Unresolved | Environment | Functional coverage | Code coverage | Uncounted | Fluctuation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| c01 | 2026-10-01 | 1a00001 | 17 | 6 | 4 | 2 | 0 | 2 | 0 | 0 | 2 | 0 | 55/64 | 1035/1160 | 2 | 0 |
| c02 | 2026-10-02 | 1a00002 | 18 | 6 | 3 | 2 | 1 | 0 | 0 | 0 | 2 | 0 | 42/46 | 680/740 | 3 | 0 |
| c03 | 2026-10-03 | 1a00003 | 19 | 6 | 4 | 1 | 1 | 0 | 0 | 1 | 1 | 1 | 59/62 | 1010/1080 | 2 | 0 |
| c04 | 2026-10-04 | 1a00004 | 20 | 6 | 5 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 72/74 | 1629/1760 | 1 | 0 |
| c05 | 2026-10-05 | 1a00005 | 21 | 6 | 4 | 1 | 1 | 1 | 0 | 0 | 1 | 0 | 60/60 | 1433/1530 | 2 | 0 |
| c06 | 2026-10-05 | 1a00005 | 21 | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 90/90 | 1977/2100 | 0 | 1 |
| c07 | 2026-10-06 | 1a00006 | 22 | 6 | 6 | 0 | 0 | 0 | 1 | 1 | 1 | 0 | 91/94 | 1983/2100 | 0 | 1 |
| c08 | 2026-10-07 | 1a00007 | 23 | 6 | 5 | 1 | 0 | 1 | 0 | 0 | 2 | 0 | 79/80 | 1626/1720 | 1 | 1 |
| c09 | 2026-10-07 | 1a00007 | 25 | 6 | 6 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 94/94 | 2003/2100 | 0 | 1 |
| c10 | 2026-10-08 | 1a00008 | 26 | 6 | 6 | 0 | 0 | 1 | 0 | 1 | 1 | 0 | 94/94 | 2001/2092 | 0 | 1 |
| c11 | 2026-10-09 | 1a00008 | 26 | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 94/94 | 2001/2092 | 0 | 1 |

Below the table, the report lists flaky jobs (`ip-apb`, first seen at c06), changes to the coverage denominators (`ip-fifo` functional coverage from 20 to 24 at c07 and `soc-dma` code coverage from 380 to 372 at c10), two escaped defects and unmet closure criteria (`open-defects`).

Example of reading.

- **The functional coverage for c05 appears to be 60/60 (100%).** counted only the four passed jobs; two are uncounted. Looking only at the ratio leads to the mistaken reading that the whole is complete.
- **c05 and c06 use the same plan.** `ip-apb` changed from failure to pass, so it is counted as a flake. The cause is a testbench race condition (BUG-003), which is resolved in c07.
- **c08 and c09 are the same commit, but the seeds differ.** `soc-dma` changed from failure to pass, but this is not a flake; the results differ only because the stimuli are different. The failure in c08 is treated as a defect (BUG-004).
- **c10 and c11 have all jobs passing.** However, the defect (BUG-005) found during review remains unresolved, so the convergence criteria are not met.

## Things being verified

| Checks | Description |
| --- | --- |
| `inventory` | The fixed history passes all the rejection rules below |
| `trend-table` | Create a table and save `trend.json` and `trend.md` |
| `recount` | `recount.py` recounts the same input in a different way, and all cells and aggregate counts match |
| `markdown-roundtrip` | Re-reading the table from `trend.md` matches `trend.json` |
| `hand-counts` | Matches `expected.json` (values counted manually when creating this example) |
| `reject-*` (7 items) | Reject result gaps, job duplicates, date reversals, references to non-existent executions, impossible bug histories, hits exceeding the denominator, and coverage for jobs not in the schedule, each with a designated label |
| `mutation1`〜`9` | Find the 9 types of counting errors injected into the generator at the locations determined by the recount. |
| `random-01`〜 | Even with randomly generated histories (3 smoke, 12 nightly), the generator and the recount match. |
| `requirements` | All 8 requirement targets passed. |

The `recount.py` of the recount is written without reading `trend.py`. The unresolved count is calculated as a cumulative sum, adding +1 for found and reoccurred items and subtracting 1 for resolved items (the generator maintains a set of unresolved items). Fluctuation is the set of judgments viewed per plan, and changes in the denominator are determined by comparing adjacent elements in the denominator sequence.

### Counting errors (mutations)

| Mutation | Fault | The first location of disagreement |
| --- | --- | --- |
| 1 | Count timeouts as passing | `passed@c02` |
| 2 | Count reoccurrences as new | `new_defects@c07` |
| 3 | Count resolutions in the next execution | `open@c03` |
| 4 | Count environment defects as bugs | `new_defects@c03` |
| 5 | Also count coverage of failed jobs | `functional@c01` |
| 6 | Omits a change to the denominator from the report | `denominator_changes` |
| 7 | Treat seed differences as the same plan | `flaky@c09` |
| 8 | Exclude leaks from reports | `escapes` |
| 9 | Do not overlook unresolved defects in convergence judgment | `verdict` |

These are all errors that frequently occur in actual reports. Fail if any mismatch occurs in a place other than the expected one, or if an expected mismatch does not occur.

JUnit has 25 smoke tests and 34 nightly tests. Nightly adds 9 random number history entries.

## Self-tests

There are 12 entries. The tests reproduce hand counts, check mutation and rejection labels, timeout classification, seed variation, Markdown readback and detection of a single changed cell, and verdicts under relaxed criteria. They compare results across 150 randomized histories and check that the histories include intermittent failures, recurrences, denominator changes, incomplete runs, and environment failures. They also exercise smoke and nightly runs and verify that an existing output directory is rejected.

```sh
python3 -m unittest discover -s examples/local-closure-trend/tests
```

## Verification scope and limitations

- The input is a fictional history. These numbers illustrate the metrics. They are neither measurements from an actual project nor thresholds for judging a result good or bad.
- The history report ([`regression_report.py`](../../tools/REPORTING.md)) is a tool that cross-checks re-executions of the same plan to determine the accepted result. This example serves as instructional material for reading trends by arranging **Multiple regression runs with changing plans** side by side. Instead of reading the report output directly, it uses results in the same format as `summary.json` as input.
- The bug records were created manually. There is no connection to an issue tracker.
- Coverage uses the sum of the job hit counts as its numerator and the sum of the job denominators as its denominator. It does not handle cases where goals overlap between jobs (when two jobs count the same goal).
- Convergence determination simply lists unmet criteria. It does not replace human approval or sign-off. Used together with [Sign-off record template](../../docs/templates/signoff-record.md).

## Verification record

On 2026-11-21, smoke (seed 17, 3, 100) and nightly were executed with Python 3.13, and all passed. All 12 self-tests also passed.

11 errors different from the planned mutations were injected into a copy of the generator (`trend.py`) to verify whether the fixed checks detected them. Initially, the fixed checks missed the following 3 cases.

- Error of making the incomplete determination rely solely on `job timeout`: other forms of incompleteness were absent in the fixed history.
- Mistake of counting fluctuations between incomplete and passed for the same plan: there were no incomplete items in the same plan.
- Mistake of reporting only the first instance of leakage: there was only one instance of leakage.

We added a job that never started (c02), a command timeout (c04), a timeout within the same plan (c05), and a second escaped defect to the fixed history. The denominator-reduction case (c10) is included in both directed and random histories before fault injection. Upon re-examination, all 11 items were found by the fixed checks (recounting, manual counting, Markdown re-reading, and rejection).
