# Tools

[日本語](README.ja.md)

## Tools that run in this repository

| Tools | Purpose and procedure |
| --- | --- |
| [`check_docs.py`](check_docs.py) | [Checking documents, figures, the glossary, and the FAQ](QUALITY.md). Checks internal links and heading targets, tables, fenced blocks, and Mermaid syntax with the actual parser.  |
| [`setup_environment.py`](setup_environment.py) / [`check_environment.py`](check_environment.py) | [Environment setup and diagnostics](ENVIRONMENT.md). Select docs, smoke, or full to check versions, imports, compilation, and UVM.  |
| [`build_native.py`](build_native.py) | [Building native tools from pinned commits](ENVIRONMENT.md#2-prepare-operating-system-dependencies). CI uses the same source revisions.  |
| [`setup_oss_cad.py`](setup_oss_cad.py) / [`setup_ngspice.py`](setup_ngspice.py) | Fetch and verify [Pinned OSS CAD Suite](ENVIRONMENT.md#pinned-oss-cad-suite), and build and verify [ngspice shared library](ENVIRONMENT.md#ngspice-and-the-spice-co-simulation-example). Both installers support `--check` to check an existing installation.  |
| [`setup_kirimasim_ams.py`](setup_kirimasim_ams.py) | Build and verify [kirimasim, the kirimasim-ams bridge and kirimaspice](ENVIRONMENT.md#kirimasim-ams-and-the-mixed-signal-example) at pinned commits for the mixed-signal example. `--check` checks an existing installation. |
| [`run_selftests.py`](run_selftests.py) | [Self-tests by group](QUALITY.md#self-tests). Rejects groups that did not run, empty groups, skips, and failures, and saves JSON and JUnit results.  |
| [`verification_plan.py`](verification_plan.py) | [Matching the verification plan to execution evidence](../docs/method/verification-plan-automation.md). Checks sources, requirements, verification items, configurations, actual results, and revisions.  |
| [`check_tb_races.py`](check_tb_races.py) | Finds potential execution-order races in testbenches. Searches for a clocked block that updates a signal with a blocking assignment while another block reads it on the same edge. The search is not exhaustive. Runs as part of `tools/tests` on every invocation.  |
| [`run_fpga.py`](run_fpga.py) | [FPGA regression](../examples/manual-fpga-icebreaker/README.md). Uses the pinned OSS CAD Suite to check RTL, post-mapping functionality, negative cases, synthesis, place and route, and bitstream generation.  |
| [`run_regression.py`](run_regression.py) | [Integrated regression for all examples](REGRESSION.md). Manages the configuration matrix, dependencies, parallelism, time limits, JUnit results, and source identity checks.  |
| [`select_regression.py`](select_regression.py) | [Selecting examples affected by a change](AFFECTED.md). Uses the Git diff and [`regression_dependencies.json`](regression_dependencies.json) to select examples conservatively. An input missing from the registry triggers a run of all examples.  |
| [`run_kirimasim_examples.py`](run_kirimasim_examples.py) | [Running and recording measurements with kirimasim](../docs/case-study-kirimasim/README.md). Reuses the existing Icarus plans and verdicts to select and run examples that depend only on Icarus. `--list` displays the selected examples and configuration counts without executing them. Records the actual commands, versions, hashes, and abnormal exits.  |
| [`kirimasim_results.py`](kirimasim_results.py) | Builds the tables in [kirimasim run results](../docs/case-study-kirimasim/results.md). Reports PASS only for a completed run in which every configuration passed. Use `--language en` for English tables. The default is Japanese. |
| [`kirimasim_uvm_check.py`](kirimasim_uvm_check.py) | Checks and reports [Can kirimasim run UVM](../docs/case-study-kirimasim/README.md#when-kirimasim-supports-uvm). This diagnostic does not determine the CI verdict.  |
| [`kirimasim_uvm_report.py`](kirimasim_uvm_report.py) | Compares a run of the [UVM examples](../docs/case-study-kirimasim/results.md#uvm-examples) with the recorded result and reports the differences. This report does not determine the CI verdict.  |
| [`regression_report.py`](regression_report.py) | [Reconciling run history with accepted results](REPORTING.md). Preserves the initial failure and evaluates the final attempt against the current plan.  |
| [`regressions.json`](regressions.json) | Registry of top-level entry points, configurations, dependencies, and parent–child relationships. An unregistered example cannot be silently omitted.  |
| [`run_lint.py`](run_lint.py) | [Common DUT lint](../docs/method/lint-and-waivers.md). Loads the configurations in [`lint_targets.json`](lint_targets.json) and rejects new or resolved findings and version changes relative to [`lint_baseline.json`](lint_baseline.json). Distinguishes known unresolved findings from a run with zero warnings.  |

To run the self-tests, first set up [Documentation environment](ENVIRONMENT.md). Use `artifacts/toolchains/docs/python/bin/python -m unittest discover -s tools/tests -v` for a standalone run or `run_selftests.py --scope tools` to save evidence. See also [CI triggers and retained artifacts](CI.md).

<a id="case-study-reference-tools"></a>

## Reference tools from the case study

The following three directories contain copies of tools used in the case study ([kirimasim-tests](https://github.com/kurochan001/kirimasim-tests)).
On 2026-10-26 the matching kit gained snapshots at approval and a stop when the inputs change. [Provenance and revision history](../PROVENANCE.md) records the upstream source and subsequent local changes.
All three assume the kirimasim-tests directory layout, including the ledgers in `coverage/`, tests in `tests/`, and `tools/suite_results.py`.
They cannot run in this repository alone. To run them, restore them to the corresponding paths in kirimasim-tests.
[Planned work](../README.md#planned-work) includes plans to generalize the tools by decoupling them from the ledger format and test layout.

| Directory | Location in kirimasim-tests | Description |
| --- | --- | --- |
| `matching_kit/` | `tools/matching_kit/` (tests in `tools/test_matching_kit.py`) | Assigning scope, submitting and immediately checking proposed matches, verifier decisions, integration, dual-simulator runs, and the Claude Code Workflow script ([README](matching_kit/README.md)) |
| `generators/` | `generators/` | Generated-test framework (`common.py`, `generate.py`) and an example of tabulated requirements (`keywords.py`, negative tests for each reserved word) |
| `reference/` | `tools/` | Requirement ledger validation, metrics, baselines, and history (`behavior_coverage.py`), source audits (`requirement_audit.py`), retrieving specification paragraphs (`requirement_source.py`), the matching ledger (`requirement_matching.py`), and test metadata and input hashes (`suite_results.py`) |

[Appendix B of the general methodology](../docs/method/spec-to-verification-method.md#appendix-b--tools-from-the-original-procedure) maps each tool to its role in the general procedure.

## Where to run the reference tools

Use the provenance record to restore the copies from this repository to their original layout before running them.

```mermaid
flowchart TD
  accTitle: Where to run the reference tools
  accDescr: Use the provenance record to restore the copies from this repository to their original layout before running them.
  C["This repository's tool copies"] --> P["Check the upstream path and revision"]
  P --> R["Restore the corresponding kirimasim-tests paths"]
  D["Original ledgers, tests, and runner dependencies"] --> R
  R --> T["Unit tests, ledger checks, and metrics"]
```

The files map to different upstream directories. This repository alone does not contain the required ledgers and tests.

<a id="動作確認する場所と依存ファイル"></a>

## Working directory and dependencies

Prepare a checkout of kirimasim-tests with the original layout. Restore each entry to the destination shown in the table. Copying the entire `tools/` directory over the upstream tree would use the wrong layout. Place `reference/*.py` directly under the upstream `tools/`, put `test_matching_kit.py` at the upstream `tools/test_matching_kit.py`, and place `generators/` at the upstream repository root. See [Provenance and revision history](../PROVENANCE.md) for the upstream paths and revision. `test_matching_kit.py` is a test for the restored upstream tree. This repository's self-tests do not include or run it.

The following dependencies are absent from this repository.

- The requirements, clauses, source audit, matching and decision ledgers in `coverage/`, and their evidence.
- Tests, expected results, and supporting files in `tests/`.
- Simulator runners such as `tools/run_icarus.py` and `tools/run_verilator.py`, and the modules they require.
- Generators other than the reserved-word generator loaded by `generators/generate.py`. `generate.py` requires the complete original generator set. The three files here cannot run it on their own.
- The standard's PDF and the extracted text. To read the source, use `IEEE1800_SOURCE` or `requirement_source.py --source` to specify its location outside the repository.

After restoring the layout at `3faf239`, the revision used to synchronize the reference tools, run the tool unit tests from the original repository root as follows. The case study documents were imported at `0da4f2fc`. The README statistics also have their own reference revision. This command checks the tools separately from the full simulator test suites.

```sh
python3 -m unittest discover -s tools -p 'test_*.py'
```

Run ledger checks and measurements with the reference tools from the original repository root as well. Adjusting paths in this repository cannot validate the tools while their ledgers and tests are absent. The standalone [`verification_plan.py`](verification_plan.py) can match actual results by configuration. It uses a different input format from the reference tool ledgers. Planned generalization includes requirement extraction, approval and integration of proposed matches, and automated checks of sign-off records.
