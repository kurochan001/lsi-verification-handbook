# Running all verification examples with a shared regression plan

[日本語](REGRESSION.ja.md)

[`run_regression.py`](run_regression.py) is the top-level regression entry point for this repository. It fixes the plan from the configuration matrix in [Registry](regressions.json), checks dependencies, runs the jobs, and verifies child verdicts, JUnit, and source hashes. Individual runners retain their test counts and mandatory targets.

[13 external DV environment reference examples](../examples/README.md#external-open-source-dv-environments-reference-examples) provide upstream source walkthroughs and manual exercises. The integrated runner excludes them. A successful `--suite all` run does not establish success for any upstream project's full DV environment.

[FPGA implementation and board verification](../examples/manual-fpga-icebreaker/README.md) runs outside the integrated runner. [`run_fpga.py`](run_fpga.py) and [Dedicated CI workflow](../.github/workflows/fpga.yml) automatically check the flow from RTL to bitstream. Keep target-device implementation evidence separate from board evaluation evidence.

Use the separate [`run_kirimasim_examples.py`](run_kirimasim_examples.py) entry point to run Icarus examples with kirimasim. [Measured results for 80 examples and 107 configurations](../docs/case-study-kirimasim/README.md) records the versions, conversion method, results before and after fixes, and stages outside the scope of those runs. The standard integrated regression keeps its default tools and registry.

<a id="1-実行範囲を選ぶ"></a>

## 1. Select which jobs to run

Run from the repository root with Python 3.10 or later in a POSIX environment.

```sh
# Display the plan. No tool checks or simulation
python3 tools/run_regression.py --profile nightly --list

# Run all six documented FIFO configurations with the smoke profile
python3 tools/run_regression.py --example local-fifo --out artifacts/fifo-campaign

# Select the individual simulation and STA examples
python3 tools/run_regression.py --suite simulation --profile nightly --list

# Select all formal examples and configurations
python3 tools/run_regression.py --suite formal --list
```

| Option | Scope selected |
| --- | --- |
| `--suite all` (default) | Every registered example. Runs aggregate jobs without launching their children a second time.  |
| `--suite simulation` | Individual simulation and STA examples. Excludes aggregate runners and proof-only entry points.  |
| `--suite formal` | The 27 proof examples. Uses `formal.py` for the divider and includes both FIFO depths. The compositional proof runs its internal tasks and dependency checks once through its parent.  |
| `--example NAME` | Restricts the selection to named examples. May be specified more than once. When both a parent and its child are selected, runs the child once through the parent.  |
| `--profile smoke\|nightly` | Passes the profile to examples that support it. Formal and STA examples without a dedicated profile run their default full set of tasks and configurations.  |

If an example named with `--example` does not belong to the selected suite, the runner stops with an error.

`--suite simulation` includes examples that replay a counterexample in simulation. Those examples also run a fresh BMC internally. `--suite formal` selects proof-only entry points. A successful subset establishes results only for the selection.

`--suite all` includes [Common lint and warning management](../examples/local-lint/README.md). `--example local-lint` runs lint by configuration for all DUTs and executes the negative cases. The parent launches the child `local-lint-targets` once. Lint uses a fixed plan, including for nightly runs. A run that matches its baseline can pass with known findings remaining. Report this separately from zero warnings. [Failure analysis](../examples/local-failure-triage/README.md), [AI review](../examples/local-ai-review/README.md), and [Multiclock UVM](../examples/local-uvm-multiclock/README.md) are registered as simulation examples in both profiles.

## 2. Prepare the execution environment

Use Python 3.13 or later for the full set of examples. The `full` profile in [Environment setup and diagnostics](ENVIRONMENT.md) prepares a dedicated venv, pinned packages, and official UVM. For an existing environment, `check_environment.py` can diagnose versions and run checks. Use the following steps for an individual installation.

Provide Icarus Verilog, Verilator 5.052, a C++20 compiler, a C compiler, make, OpenSTA, and [SystemC 2.3.4](ENVIRONMENT.md#systemc-and-soclib-example) in the relevant environments. For formal verification, see [Pinned environment](../examples/local-formal-common/README.md). For UVM, see [Library preparation](../examples/local-uvm/README.md#library-preparation). For OpenSTA, see [Build instructions](../examples/local-sta/README.md). MCY and the unbounded progress proof also require [Pinned OSS CAD Suite](ENVIRONMENT.md#pinned-oss-cad-suite). The runner does not install tools.

Use the following commands to prepare the Python simulation dependencies in a dedicated environment. The three listed packages are version-pinned. The OS, compiler, and transitive dependencies may vary between installations.

```sh
python3 -m venv artifacts/toolchains/sim-venv
artifacts/toolchains/sim-venv/bin/python -m pip install -r tools/simulation-requirements.txt
python3 examples/local-uvm/setup_uvm.py --out /tmp/lsi-uvm-library
```

The following command runs the complete regression. For a preflight check, add `--check-tools` and a separate `--out` to the same arguments.

```sh
python3 tools/run_regression.py --profile nightly --jobs 2 \
  --python artifacts/toolchains/sim-venv/bin/python \
  --formal-python artifacts/toolchains/formal-venv/bin/python \
  --rdl-python artifacts/toolchains/sim-venv/bin/python \
  --cocotb-python artifacts/toolchains/sim-venv/bin/python \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2 \
  --oss-home artifacts/toolchains/oss/oss-cad-suite \
  --tool-bin artifacts/toolchains/opensta-build \
  --command-timeout 60 --formal-timeout 1800 --child-timeout 7200 \
  --build-timeout 600 --out artifacts/repository-nightly
```

If SystemC was built elsewhere, also add its `install/bin` through `--tool-bin`. For a full run, also add the `install/bin` directory from [ngspice shared library](ENVIRONMENT.md#ngspice-and-the-spice-co-simulation-example). Download [Public RISC-V test programs](ENVIRONMENT.md#public-risc-v-test-programs) before running all examples.

`--tool-bin` adds a directory to PATH and may be repeated. The example above assumes OpenSTA was built at the location in its build guide. If `sta` is already on PATH, you can omit that directory. The runner also adds the selected Python bin directory to PATH while preserving virtual environment symlinks. Child processes receive an explicit Python path for cocotb.

Preflight checks the executables, Python packages, and UVM library required by the selected parents and children. If a dependency is missing, the runner records every job as failed without starting it and returns exit code 1. A successful preflight checks the environment only. `--check-tools` executes no examples. Each example's evidence also records actual tool versions and build results.

## 3. Parallelism and time limits

`--jobs` defaults to 1. When increasing parallelism, allow for child processes that start additional parallel C++ build jobs.

| Option | Limits and their scope |
| --- | --- |
| `--job-timeout` | Each complete top-level job. Default 10,800 seconds.  |
| `--command-timeout` | `--timeout` for individual simulations. The system verification and SoC verification aggregates and [Seven examples, including RAL integration](../examples/local-extension-regression/README.md) pass this limit to children as `--simulation-timeout`.  |
| `--formal-timeout` | Task timeout for proof-only runners, or the option of the same name on supported aggregate runners.  |
| `--child-timeout` | One complete child run in a supported aggregate.  |
| `--build-timeout` | Native builds in individual examples that expose the same option.  |

A child's default time limit is overridden only when the corresponding option is specified. Options internal to a child can be overridden only if its aggregate runner exposes them. The fixed plan retains its test counts, seeds, configurations, and search depths. A timeout is a failure. The runner does not automatically retry and replace it with a successful exit.

On interruption or timeout at the root, cleanup also finds and terminates processes that child runners started in separate sessions. If an intermediate runner times out, for example at an aggregate's `--child-timeout` limit, cleanup also stops that runner's descendants. Interrupted jobs are saved as incomplete, with a record of whether each job started. The runner returns 130 for SIGINT and 143 for SIGTERM.

On macOS, signaling a terminated process group can produce a permission error. Before continuing, the runner verifies that the group has no live members. If any member remains alive or the state cannot be determined, the runner records a cleanup failure.

<a id="4-証跡と合格条件"></a>

## 4. Evidence and acceptance criteria

```mermaid
flowchart TD
  accTitle: Reconciling the overall plan and run evidence
  accDescr: Fix the launch plan per configuration from the registry, check dependencies, and run the jobs. Verify planned counts, JUnit results, and source revisions, then save the results.
  R["Registry and configuration matrix"] --> P["Fix the overall plan"] --> D["Check tool dependencies"]
  D --> E["Run within parallelism and time limits"]
  E --> C["Check the plan, completion, JUnit, and source hashes"]
  C --> O["Save individual results and the parent verdict"]
```

- `manifest.json` records commands, configurations, selected scope, and registry and top-level runner hashes for all jobs.
- `preflight.json` records where required executables resolve on PATH, packages, and missing dependencies. Consult each child's record for the actual versions used.
- `progress.json` records completed and planned counts and the jobs currently running.
- `summary.json` and `junit.xml` record per-job verdicts and the overall integrity result. In each result row, `started` is true if the root child process started, and false if it never launched, for example because a dependency was missing. Once a job starts, that fact is retained even if it fails or times out.
- `runs/` holds each example's original manifest, inputs, comparisons, waveforms, databases, counterexamples, and JUnit.

Exit code zero alone does not establish success. Acceptance requires a successful summary, matching planned and completed counts, unique listed IDs, JUnit with no failures, skips, duplicates, or omissions, and matching hashes for current sources and external UVM. For examples that record a numeric completion count, the runner also checks that JUnit includes every ID in the manifest's `cases`. For examples with `check_ids`, the set of result IDs must match that fixed plan. Removing entries from both the summary and JUnit cannot produce a pass. Matrix values are checked against the child manifest fields named by `matrix_evidence` in the registry. A job cannot pass with results from a different configuration. At the end, the runner rechecks jobs that finished earlier. The test-reduction comparison uses checks that understand that example's own aggregate result format.

JUnit must have `testsuite` or `testsuites` as its root, with each `testcase` belonging to a `testsuite`. A planned ID repeated under a different `classname` is also rejected as ambiguous evidence. Coverage checks added by individual runners are also validated. Each aggregate child stores evidence at a distinct relative path beneath its parent's output directory. Absolute paths, `..`, references to the parent itself, and symlinks pointing outside or back to the parent cannot be used to pass off results from another run.

While a run is in progress, the summary records `complete: false`. The parent JUnit also records incompleteness as a failure in `campaign-integrity`. Even if every finished job passed, the overall run cannot pass while jobs remain. The final verdict checks that planned and actual job IDs match in membership, count, and uniqueness. Examples that use UVM must also record source hashes for the external library. The runner checks the pinned [`uvm-source-sha256.json`](uvm-source-sha256.json), execution record, and all 186 source files on disk, as well as LICENSE and NOTICE. It rejects modified, missing, or extra sources and partial hash records. Preflight, final checks, and history audits use the same pinned ledger. A plan that uses UVM also includes the ledger's own hash.

The parent JUnit job verdicts and individual checks under `runs/` have separate totals. Do not add the two totals as independent requirements. Use a new output directory for each run. Existing output is preserved.

`--list` output includes the same options and input source hashes as the runtime manifest. [Run history report](REPORTING.md) reconciles this plan with multiple attempts and records the initial failure and whether each job's last attempt can be accepted.

## 5. Add a verification example

Also register the new example's execution inputs and dependencies in [Change-impact registry](AFFECTED.md#interpreting-results-and-updating-the-registry) and maintain the fallback to all examples.

For a new `examples/*/run.py`, register its entry point, method, required tools, arguments, and configuration matrix in `regressions.json`. For each matrix value, identify the manifest field that records it in `matrix_evidence`. For example, `{"wait": "configuration.wait_cycles"}`. For an aggregate, also record the mapping from each child to its output directory. Missing registrations, nonexistent entry points, cycles in the parent–child graph, duplicate configurations, and matrix values without an evidence mapping are errors.

```sh
artifacts/toolchains/docs/python/bin/python -m unittest discover -s tools/tests -v
```

Some tests use Markdown, PyYAML, and Mermaid. Run them with the Python interpreter from [Documentation environment](ENVIRONMENT.md).

These self-tests check missing tools, incomplete plans or JUnit, stale sources, configuration selection, and child cleanup on interruption, among other cases. The upstream tests for the case study's reference tools run separately from this command.

See [Record from 2026-10-31](../PROVENANCE.md#verification-workflow-expansion-20261031) for the initial full run, the scope rerun after final hardening, hash checks, and environment installation results.

[Review record from 2026-11-01](../PROVENANCE.md#regression-integrity-review-20261101) covers stronger fixed-plan, JUnit, and external UVM checks, forwarding time limits to the seven added examples, and the full rerun.

## 6. Change-triggered and scheduled runs

See [Quality, Affected, and Nightly CI](CI.md). Documentation checks and self-tests run in separate steps and are excluded from the EDA example registry and requirement count. Scheduled full runs use the same nightly plan described above.

Use [Change-based test selection](AFFECTED.md) to run the examples affected by a change. Changes to shared inputs or unknown dependencies trigger a full run. For examples that require external OSS CAD Suite, final checks and history audits also compare `oss-source.json` with the pinned installation contents.
