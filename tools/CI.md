# What CI runs and how to read the results

[日本語](CI.ja.md)

GitHub Actions provides [Quality](../.github/workflows/quality.yml) for changes, [Affected verification](../.github/workflows/affected.yml) for change-impact selection, [Nightly verification](../.github/workflows/nightly.yml) for scheduled runs, and [Kirimasim latest](../.github/workflows/kirimasim.yml) for checks with the latest kirimasim. CI uses the same Python entry points and registry as local runs. Checking dependency presence alone cannot pass.

| Workflow | Triggers | Checks run |
| --- | --- | --- |
| Quality | Push, pull request, or manual dispatch | All documentation and Mermaid diagrams, tools self-tests, and the FIFO, APB, stream, and native SVA smoke configuration matrices |
| Affected verification | Push, pull request, or manual dispatch | Runs smoke tests for examples selected by [Change-based selection](AFFECTED.md#ci-comparison-base) and audits the run history. For a push, compare against the last successful run on the same branch. Unknown dependencies or changes to shared inputs trigger all examples. When at least one design example is selected, run all example self-tests with no skips. For documentation-only changes, record zero design examples |
| Nightly verification | Daily at 18:23 UTC (03:23 JST the following day), or manual dispatch | All documents, all self-tests with no skips, nightly runs for every example, all formal, STA, and lint checks, and a history audit of the saved results |
| Kirimasim latest | Daily at 19:07 UTC (04:07 JST the following day), pushes to main that change examples or execution tools, or manual dispatch | Runs the smoke profile for [140 examples across 167 configurations for Icarus](../docs/case-study-kirimasim/README.md) with the latest commit on `main` of [kirimasim](https://github.com/kurochan001/kirimasim). Also reports the 12 UVM examples (13 jobs), which do not decide the verdict |
| FPGA verification | Push to main, pull request, daily at 18:43 UTC (03:43 JST the following day), or manual dispatch | [Dedicated iCEBreaker regression](../examples/manual-fpga-icebreaker/README.md). Pinned OSS CAD Suite, two designs × two place-and-route seeds, and 26 checks. Does not program hardware |

Scheduled runs use the workflows on main. GitHub load can delay a start. Scheduled times are not guaranteed start times. From 2026-11-01 through 2026-11-06, Nightly runs were created approximately 3 hours 50 minutes to 6 hours 40 minutes after the scheduled time. The runner argument `--profile nightly` selects a workload. It cannot schedule a run.


## Execution environment

CI uses Ubuntu 24.04, Python 3.13, and Node.js 24. [Environment setup and diagnostics](ENVIRONMENT.md) installs the Python, Mermaid, UVM, and formal dependencies. CI builds Icarus, Verilator, OpenSTA, CUDD, and SystemC from the commits in [`environment.json`](environment.json). For MCY, native Yosys, SBY, and ABC, CI prepares [Pinned OSS CAD Suite](ENVIRONMENT.md#pinned-oss-cad-suite) in a separate cache and verifies the hashes of the archive and extracted contents. GitHub Actions references are pinned to full commit SHAs. The native tool cache key includes the OS, CPU, and hashes of the build scripts and version registry. Every run performs environment diagnostics and actual verification even when a cache is available.

Affected and Nightly also fetch the pinned [Public RISC-V test programs](ENVIRONMENT.md#public-risc-v-test-programs) and verify the SHA-256. Each download is approximately 600 KB.

Tool downloads require network access. The OS image and all transitive dependencies are not pinned. If diagnostics fail following an update, inspect the logged versions and distribution sources. Cache availability does not establish a verification result.

After a connection stalled on Ubuntu's default mirror, CI switched to Ubuntu's official HTTPS distribution source whenever its amd64 runner has a mirror list file. The network timeout is 30 seconds with up to two retries. Installing OS dependencies has a 10-minute limit. Index updates use `--error-on=any` so that even a partial download failure returns an error. See Ubuntu's official documentation on [APT mirror list](https://manpages.ubuntu.com/manpages/noble/en/man1/apt-transport-mirror.1.html) and [Handling download failures](https://manpages.ubuntu.com/manpages/noble/en/man8/apt-get.8.html).

The Accellera site sometimes answers the UVM download with an HTML page instead of the archive. Affected, Nightly and Kirimasim latest therefore download the archive once, keep it in a cache only after its pinned SHA-256 matches, and pass it to the setup with `--archive`, which checks the SHA-256 again. Native tools enter the cache once the build and environment diagnostics pass. Even if a later self-test or design check fails, a subsequent run can reuse the diagnosed build. Each run determines its own verification verdict.

When environment setup succeeds, Nightly runs documentation checks, all self-tests, and all examples even if a preceding check failed. Quality follows the same rule for documentation checks and tools self-tests. Any failed check fails the job. A single broken documentation link therefore does not prevent that night's design checks from producing results.

<a id="kirimasimの最新版"></a>

## Latest kirimasim

Other tools are pinned by commit or hash. Kirimasim latest follows the current upstream revision. This provides early notice when a kirimasim change affects the examples in this repository.

At the start of each run, the workflow resolves the head of `main` once and builds that commit with GCC on Ubuntu 24.04 using the `dev` preset. The `dev` preset combines `-O1 -g` with library assertions. It is the same preset used for [Measurements from 2026-11-03](../docs/case-study-kirimasim/README.md). Verification proceeds only if the commit reported by `kirimasim --version` matches. Binaries are cached by commit, so the same commit can reuse its build. In [First run](../PROVENANCE.md#kirimasim-latest-ci-20261107), the build took about eight minutes and smoke took about 20 minutes. Run verdicts use the audit in [Adapter](run_kirimasim_examples.py). An unimplemented feature, crash, or timeout fails the run.

Each run summary displays a per-example table generated by [`kirimasim_results.py`](kirimasim_results.py). See [List of run results](../docs/case-study-kirimasim/results.md) for the recorded results.

The run summary begins with a check of kirimasim's ability to process UVM. [`kirimasim_uvm_check.py`](kirimasim_uvm_check.py) tries to analyze the pinned UVM library and lower `local-uvm`. This diagnostic does not affect verdicts for the selected configurations. If UVM cannot be fetched, it reports that the check did not run. Successful lowering of `local-uvm` produces a notice prompting a review of [When kirimasim supports UVM](../docs/case-study-kirimasim/README.md#when-kirimasim-supports-uvm). Analysis succeeds on every tested Linux build, so it is not used as the condition for that notice. The notice appears only in the summary and run annotations. No email is sent.

After the verdict, the same run executes the [UVM examples](../docs/case-study-kirimasim/README.md#running-the-uvm-examples) with the pinned library and the adapter's `uvm` suite. This part is a report only: a failure, a timeout or a missing library does not fail the run. [`kirimasim_uvm_report.py`](kirimasim_uvm_report.py) compares the run with the [recorded result](../docs/case-study-kirimasim/results.md#uvm-examples), in which all 13 jobs pass. The end of the summary shows the differences. A change for the worse is also a warning annotation, and a job that newly passes is a notice. When the recorded result changes, update the results page in both languages and `KNOWN_FAILURES` in the script, which holds the jobs that fail in the record and how many of their checks pass. A self-test checks that they agree.

A commit in the kirimasim repository itself does not trigger this workflow. Running after each kirimasim push would require adding a workflow and token on the kirimasim side.

Failure of this workflow does not affect the verdicts of other workflows. It can fail on a commit that also fails kirimasim's own CI. Investigate in the following order.

1. Use the run summary to identify the kirimasim commit tested and the job that failed. Follow the commit link to check kirimasim's own CI result.
2. Check Affected and Nightly for the same commit of this repository. If they passed, the example ran successfully with Icarus.
3. Rerun with a kirimasim commit that previously passed. If that commit also fails, investigate changes to this repository or its environment. If it passes, investigate changes to kirimasim.

```sh
gh workflow run kirimasim.yml --ref main -f commit=<40-digit-kirimasim-commit>
```

## Failures and evidence

Each runner checks planned counts, mandatory targets, completion, JUnit, and input hashes. A nonzero exit fails the job. Nightly finishes by auditing the saved results with [`regression_report.py`](REPORTING.md). Uploading JUnit alone does not determine a verdict. Both jobs and child commands have time limits.

Uploads use `always()`, retaining evidence created before a failed step for 14 days. The Quality documentation job preserves document and tool evidence. RTL jobs and Nightly retain selected manifests, summaries, JUnit records, logs, input sequences, coverage databases, and counterexample waveforms. To limit storage, uploads exclude the complete build outputs, ordinary waveforms, and external libraries themselves. See the workflow YAML for the exact upload patterns.

Retained files also include input and expected images, ROM, and RAM readback from the image IP and SoC, plus `.hex` files containing input and expected frames and lengths from the network IP and SoC. Together with the retired instruction trace in `retirement.log`, these files identify the image and software execution conditions. To retain evidence beyond the retention period, archive the commit and its associated evidence within the project.

The uploaded subset differs from the complete local `runs/` tree. If failure analysis requires an omitted waveform or intermediate netlist, replay the commit, configuration, and seed from Actions in the same environment and inspect the complete local evidence. Manifests and diagnostics retain the source locations, versions, and hashes of external UVM and native tools.

## Manual runs and checks

In GitHub Actions, select the workflow and main branch, then choose Run workflow. To use the GitHub CLI, run the following commands.

```sh
gh workflow run fpga.yml --ref main
gh workflow run quality.yml --ref main
gh workflow run nightly.yml --ref main
gh workflow run affected.yml --ref main
gh workflow run kirimasim.yml --ref main
gh run list --workflow nightly.yml --limit 5
```

For all examples, wait for Nightly to finish. Quality alone does not establish that all examples and formal checks passed. Required merge checks, PR approvals, draft status, and branch protection are GitHub repository settings. Adding the workflow alone does not configure them. [Provenance and revision history](../PROVENANCE.md#quality-automation-20261101) records initial workflow results and local checks.

The SoCLib example also saves `systemc-source.json`. During aggregation it rechecks the hashes of the actual linked static library, headers used, and configuration command. Report SoCLib CABA model verification separately from SystemVerilog RTL lint and code coverage.

The full plan also includes the C++ reference model and SPICE co-simulation. CI builds ngspice from pinned source with a compatibility patch in a separate cache and diagnoses it by running an RC analysis through the real API. It also saves `ngspice-source.json`, the circuit used at run time, CSV data, numerical errors, and build commands. A documentation-only update does not count as a new execution of these design checks.

For the mixed-signal example, CI builds kirimasim, the kirimasim-ams bridge and kirimaspice from pinned commits into a separate cache, whose key includes the SuiteSparse version. Whether restored or built, the installation is diagnosed by checking the SHA-256 of every file and by running an RC circuit through the bridge before any example uses it. The example saves `kirimasim-ams-source.json`, and aggregation checks the installation again.
