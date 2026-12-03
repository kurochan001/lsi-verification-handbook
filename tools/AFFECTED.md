# Selecting verification examples affected by a change

[日本語](AFFECTED.ja.md)

[`select_regression.py`](select_regression.py) uses the Git diff and reviewed [Dependency registry](regression_dependencies.json) to select affected examples. It saves the rationale for selection or fallback, planned jobs, and the number actually run. The selector does not reduce the scope of the scheduled [Nightly full regression](CI.md).

## Selection rules

| Change or condition | Selection |
| --- | --- |
| RTL, testbench, runner, or runtime specification data belonging to a known example | Select the owning example and all consumers that depend on it, including transitive consumers |
| Shared DUT | Use the lint registry's sharing relationships to select consumers and common lint |
| Tools, workflows, templates, dependency packages, and unclassified inputs | All examples |
| Added, deleted, or renamed execution inputs, dependency changes, or a mismatch with the registry | All examples. Review and update the registry |
| Base commit unavailable | All examples |
| Changes only to explanatory documentation or READMEs | Zero design jobs. Quality runs document and tool checks |
| No diff | Zero design jobs |

The registry records each example's execution inputs, explicit cross-example references in source, parent–child relationships from the regression registry, and DUTs shared with lint. It does not fully analyze the dependencies of arbitrary Python programs. When adding dynamically built references or external inputs, classify them as shared inputs requiring all examples, or update dependency extraction and its negative tests. Templates that are executed and specification Markdown used by examples are distinguished from explanatory READMEs.

## Plan and run locally

```sh
# Generate only the plan from the diff. No design simulation
python3 tools/select_regression.py --base origin/main --out artifacts/affected-plan

# Explicitly include uncommitted changes
python3 tools/select_regression.py --base HEAD --include-worktree \
  --out artifacts/affected-worktree

# Run the selected examples afresh and audit the saved results
artifacts/toolchains/full/python/bin/python tools/select_regression.py \
  --base HEAD~1 --run --out artifacts/affected-run -- \
  --jobs 2 --command-timeout 60 --formal-timeout 1800 --child-timeout 7200 \
  --build-timeout 600 \
  --python "$PWD/artifacts/toolchains/full/python/bin/python" \
  --formal-python "$PWD/artifacts/toolchains/full/formal/bin/python" \
  --rdl-python "$PWD/artifacts/toolchains/full/python/bin/python" \
  --cocotb-python "$PWD/artifacts/toolchains/full/python/bin/python" \
  --uvm-home "$PWD/artifacts/toolchains/full/uvm/1800.2-2020.3.2" \
  --oss-home "$PWD/artifacts/toolchains/full/oss/oss-cad-suite" \
  --tool-bin "$PWD/artifacts/toolchains/native/install/bin" \
  --tool-bin "$PWD/artifacts/toolchains/ngspice/install/bin"
```

`--head` must be the checked-out HEAD. If the working tree has changes, omitting `--include-worktree` causes an error. Arguments after `--` may set only tool paths, time limits, and parallelism. They cannot override examples, seeds, profiles, or other selection options.

If `--run` receives SIGTERM or SIGINT or reaches `--execution-timeout`, it stops the integrated runner and processes that examples started in separate sessions. The interrupt exit codes are 143 and 130, respectively. Because the integrated runner is forcibly stopped, the campaign's `summary.json` is either incomplete (`complete: false`) or absent. The run cannot pass.

When both a parent and its child are selected, [Regression runner](REGRESSION.md) removes the duplicate while preserving the configuration matrix. The selector checks the actual manifest against job IDs fixed before execution and requires [Run history audit](REPORTING.md) to succeed. Earlier results cannot be reused as a fresh run.

<a id="結果の意味と台帳更新"></a>

## Interpreting results and updating the registry

In `selection.json`, inspect `status`, `changed`, `reasons`, `full_reasons`, `selected_jobs`, `executed_jobs`, and `execution_skipped`. If nothing runs, `summary.json` and `junit.xml` contain no verdicts for `execution` or `audit`. `execution_skipped` records the reason. `executed_jobs` counts root jobs actually launched by the integrated runner. A missing dependency before launch does not count. A job that starts and then fails, times out, or is interrupted counts as started. This count is separate from the number of simulations or child tasks. `hardware_verified` is true only if every selected job runs, passes its audit, and passes the final input check. It is false for plan-only, documentation-only, and no-change runs. Successful selection alone does not establish that all examples passed. If an input changes, appears, or disappears during execution, the run fails and `hardware_verified` becomes false.

| State | `selected_jobs` count | `executed_jobs` | `hardware_verified` |
| --- | --- | --- | --- |
| Documentation only or no changes | 0 | 0 | false |
| Selection plan only | n (at least 1) | 0 | false |
| Missing dependency before launch, execution failure, or audit failure | n (at least 1) | 0〜n | false |
| All selected jobs ran, passed the audit, and passed final input checks | n (at least 1) | n | true |

Even with `executed_jobs=n`, a failed job prevents the selection from counting as verified. In the table, n counts selected root jobs. It excludes other examples and individual child tests.

After adding an example or dependency, generate a candidate registry with the following command and review the diff. Updating the registry alone does not justify skipping affected tests.

```sh
python3 - <<'PY'
import json, sys
sys.path.insert(0, 'tools')
import select_regression as s
entries = s.R.load_registry(s.HERE / 'regressions.json')
s.DEPENDENCIES.write_text(json.dumps(s.dependency_inventory(s.Q.ROOT, entries), ensure_ascii=False, indent=2) + '\n')
PY
```

[Affected CI on changes](../.github/workflows/affected.yml) runs the selection with the smoke profile. Unknown changes trigger a smoke run of all examples. Every night, all examples run with the nightly profile. Quality continues to run its four representative examples.

<a id="ciの比較基準"></a>

## CI comparison base

| Event | Commit supplied to `--base` | New run for the same ref while a run is active |
| --- | --- | --- |
| pull request | `base.sha` | Cancel the older run |
| push | Commit of the last successful Affected push run on the same branch. If absent or not an ancestor of HEAD, use `github.event.before` | Keep the older run active and queue the new one |
| Manual | `HEAD~1` | Keep the older run active and queue the new one |

The first step chooses the base once, and both selection and execution use that same value. A diff covering only the latest push can miss changes from a failed push or from a queued run displaced by a newer push. The next push could then change only documentation and pass with zero design jobs. GitHub's `concurrency` cancels an older pending run. Disabling cancellation of active runs alone is insufficient, so selection starts from a successful run. The workflow uses `actions: read` to find the base.

If `github.event.before` cannot be resolved, such as for the first push to a new branch, run all examples. If successful run history is unavailable, the workflow warns and uses `github.event.before`. This checks only the diff for that push. A manual run checks only the latest commit's diff. For a complete check after a failure, run the full Nightly workflow.
