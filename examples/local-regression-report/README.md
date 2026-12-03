# Preserving the original failure and checking rerun results

[日本語](README.ja.md)

Use the official [Unified runner](../../tools/REGRESSION.md) to run six synchronous FIFO configurations combining depths of 1, 3, and 8 with widths of 8 and 16. First, set the job-wide limit extremely short to actually cause a timeout, then execute the same input with the normal limit. Cross-check history and final results using [Report tool](../../tools/REPORTING.md).

Prepare Python 3.10 or later, POSIX, and Icarus Verilog.

```sh
python3 examples/local-regression-report/run.py --out artifacts/report-demo
python3 examples/local-regression-report/run.py --profile nightly --out artifacts/report-nightly
```

Both smoke and nightly have 6 judgments in the parent JUnit. The child FIFO executes all 6 configurations for each profile. Do not double-count the parent judgments and child circuit tests.

| Verdict | Expected result |
| --- | --- |
| First execution | 6 jobs timed out, overall exit code 1 |
| Re-execution | Exit code 0 with the same configuration, seed, and stimulus plan |
| Report of failure to success | Retain all history and adopt the new 6 results |
| Specify only failures | No adoptable results, exit code 1 |
| Success-to-failure report | Exits with code 1 without reverting to the old success |
| Duplicate specification of the same execution | Exits with code 1 as a duplicate in the history |

Opening `report/report.html` in a browser allows reading the first failure and new success of each job. `failed-campaign/` and `repaired-campaign/` store the formal plan, inputs, JUnit, and original results. When the parent detects the intended failure, the parent's diagnostic judgment becomes success.

The rerun shows how the job recovers from an excessively short timeout. It is not a feature that automatically replaces unstable tests with successes. The report itself does not launch jobs, nor does it add human approval.
