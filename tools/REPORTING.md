# Reporting regression results while preserving first failures and retries

[日本語](REPORTING.ja.md)

[`regression_report.py`](regression_report.py) checks the current fixed plan against a run history supplied in chronological order. It does not launch simulations. It saves all attempts, accepted results, missing evidence, and reasons for rejection in JSON, JUnit, and a browser-readable `report.html`.

## 1. Save the plan and run it

`--list` in [`run_regression.py`](REGRESSION.md) saves commands, configurations, options, and source hashes for the registry and runner in the same structure as the runtime manifest. Use the same arguments for planning and execution.

```sh
python3 tools/run_regression.py --example local-fifo --profile nightly \
  --command-timeout 60 --out artifacts/fifo-first --list > artifacts/fifo-plan.json
python3 tools/run_regression.py --example local-fifo --profile nightly \
  --command-timeout 60 --out artifacts/fifo-first
python3 tools/regression_report.py --plan artifacts/fifo-plan.json \
  --campaign artifacts/fifo-first --out artifacts/fifo-report
```

You can also use an existing run's `manifest.json` as the plan. The current registry and options must reproduce the same jobs, and the plan's source hashes must match the current sources. Passing a partial plan establishes results only for the selected jobs.

## 2. Add a rerun

```sh
python3 tools/run_regression.py --example local-fifo --profile nightly \
  --command-timeout 60 --out artifacts/fifo-retry
python3 tools/regression_report.py --plan artifacts/fifo-plan.json \
  --campaign artifacts/fifo-first --campaign artifacts/fifo-retry \
  --out artifacts/fifo-history
```

Supply `--campaign` entries in chronological order, oldest first. The tool does not infer order from file modification times. A partial rerun updates only jobs it declares and retains the histories of all other jobs. Every supplied run must be a subset of the selected plan's jobs.

**Evaluate the last attempt for each job.** If a new attempt failed or is incomplete, the report cannot accept an earlier success in its place. Even if the last attempt succeeds, the first failure's status, reason, and output location remain in the history. Reviewers should also check the ordering of attempts.

```mermaid
flowchart LR
  accTitle: Accepting results while preserving attempt history
  accDescr: Order attempts for the current plan from oldest to newest. Check the final attempt. Accept it on success or mark the job unmet if the result failed or is missing. Retain the initial failure.
  P["Current fixed plan"] --> A["Check the initial run and retries in chronological order"]
  A --> L["Last attempt for each job"]
  L --> V["Check completion, JUnit, configuration, and sources"]
  V --> R["Accepted results, unmet jobs, and full history"]
```

<a id="3-採用条件"></a>

## 3. Acceptance conditions

- Planned IDs, configurations, and command arguments that affect stimulus must match. Keep distinct seeds, modes, widths, depths, and proof bounds in separate attempts. Compare matrix values with the actual configuration recorded in the child manifest.
- A change limited to command timeouts is allowed. Record the effective timeout and the overall job limit in the history. Only `runs/job-id` within each run is an accepted output path.
- The original parent summary must agree with JUnit. An accepted child must have exited normally, completed the fixed plan, and passed JUnit.
- Versions must match the current sources and external UVM library. For UVM, compare the pinned ledger, run record, and all actual source files, LICENSE, and NOTICE. Rewriting hashes alone cannot make an old success acceptable.
- Recheck each accepted result before finishing. Fail if plan or execution metadata changes while the report is being built.

The allowed command timeout options are `--timeout`, `--simulation-timeout`, `--formal-timeout`, `--child-timeout`, and `--build-timeout`. Changing those limits cannot be used to reduce the test count or proof bound. A timeout remains a failure in the original attempt.

The report returns exit code 0 if every job has an acceptable result, or 1 if evidence is missing, failed, or inconsistent. Existing output directories are preserved. Individual child results can be checked even if the original parent run failed overall. An earlier success cannot replace a job whose last attempt failed.

In the report, `complete` means that a result record exists for the last attempt of every planned job. If the original parent stopped early, completed children with saved records can still be checked against the current revision and evidence. The report retains the original parent's `success` and `complete` separately as recorded. A missing final job result makes the report incomplete. A failed final result makes it fail.

## 4. Outputs and limitations

| File | Description |
| --- | --- |
| `summary.json` | Overall plan verdict, every job's full history, accepted attempt and rationale, and original parent status |
| `report.html` | Browser view of the same history and verdicts. Data stays local.  |
| `junit.xml` | Per-job verdicts and report integrity verdict |
| `manifest.json` | Hashes of the plan, run metadata, tools, and registry |

The report also preserves hashes of the original external library and tool records, `uvm-source.json` and `oss-source.json`.

The report saves the results of reconciliation and hashes of the metadata. It does not create a self-contained archive of every waveform, log, and database. Retain the original run directories and sources. The report does not provide signatures or tamper authentication, or replace human review and sign-off. It does not combine coverage metrics with different meanings into a single percentage.

See [Runnable example](../examples/local-regression-report/README.md) for an actual timeout and rerun, [Matching verification items](../docs/method/verification-plan-automation.md) for matching a plan to requirements, and [Capstone exercise](../docs/capstone-apb-irq/README.md) for the completion decision.
