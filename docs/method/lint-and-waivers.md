# RTL lint and warning management

[日本語](lint-and-waivers.ja.md)

Lint can identify potential width and signedness errors, unconnected ports, implicit nets, and unexpected latches before stimulus is applied. Identify the source, top module, and parameters checked by lint independently of which simulations passed. This repository provides [Common entry point](../../tools/run_lint.py) and [Exercise with negative cases](../../examples/local-lint/README.md).

<a id="1-対象を固定する"></a>

## 1. Fix the scope

Register in [Configuration register](../../tools/lint_targets.json) every SystemVerilog and Verilog file in each `rtl` directory under `examples`, along with the declared DUT modules, dependencies, and parameters. The imported upstream MXFP4 RTL is included. Map each example's `run.py` to its scope as well, identifying its own DUT, a shared DUT, or a procedure- or model-focused example. A new file, module, or example missing from the registry fails the check.

Lint elaborates each module's default configuration and the standard parameter configurations listed in the registry. Fixed child parameters within a top module are elaborated when that top is loaded. The results do not cover arbitrary parameter values or every combination of defines. When adding scope, review the functional test configurations alongside the lint registry.

Testbenches, SVA and formal harnesses, generated HDL appearing at runtime, and post-synthesis netlists are outside common DUT lint. Check these using the build and run steps in each example's `run.py`. The connectivity example explicitly registers its authoritative black-box declarations. Substituting a same-named module from another example would cause lint to check a different circuit.

## 2. Run lint and read the findings

```sh
python3 tools/run_lint.py --out artifacts/dut-lint
python3 examples/local-lint/run.py --out artifacts/lint-exercise
```

Run Verilator 5.052 with `--lint-only --Wall -Wno-fatal`. The registry compares `tool_version` with release number `5.052`. Preserve the full identifier, including distributor- or build-specific information, in `tools.json` and the raw log. Other releases and development suffixes count as different versions. `-Wno-fatal` lets the tool continue while still reporting warnings. Read all findings, then assess changes and their rationale. Exit status alone cannot establish a pass.

| Output | What it checks |
| --- | --- |
| `manifest.json` | Planned tops and configurations, input SHA-256 hashes, and verdicts |
| `targets/<configuration>/lint.log` | Raw tool logs for the commands actually run |
| `targets/<configuration>/result.json` | Diagnostics, exit status, and new or resolved findings and version changes |
| `diagnostics.json` | Complete warning list and `clean` verdict |
| `baseline-candidate.json` | Candidate registry before review. Fields required for acceptance are left blank |
| `summary.json` / `junit.xml` | Whether every planned check completed |

Verilator 5.052 in this environment produced a reproducible JSON syntax error in SARIF output. This entry point strictly parses text diagnostics and rejects warnings without rule names or positions as well as unknown diagnostic formats. Malformed SARIF cannot count as zero warnings, and an automatically repaired file cannot serve as the evidence.

<a id="3-修正既知指摘除外を分ける"></a>

## 3. Distinguish fixes, known findings, and waivers

```mermaid
flowchart TD
  accTitle: Resolve lint changes through a fix or a documented registry update
  accDescr: Fix the scope and tool revision, run lint, and review any changes in findings or inputs. Rerun after a fix and functional check, or after a registry update with rationale. Review remaining findings and the meaning of clean.
  P["Fix scope and configurations<br/>Record the tool version"] --> L["Run lint<br/>Read diagnostics"]
  L --> D{"Differences in findings,<br/>inputs, or revision?"}
  D -- "Present" --> R["Review cause, impact,<br/>and disposition"]
  R --> F["Fix RTL or related code<br/>Run functional checks or proofs"]
  R --> W["Record known findings or scoped waivers<br/>Document the rationale and update the registry"]
  F --> N["Rerun in a new output directory<br/>Check differences and inputs"]
  W --> N
  D -- "None" --> C["Confirm no changes<br/>Read remaining findings and clean separately"]
```

In the diagram, “no changes” means a match with the registry, which can contain known warnings. `clean` specifically means zero warnings. If differences remain after the rerun, return them to review. When an input or revision changes, repeat the review even if the warning count is unchanged.

For each new finding, first check its configuration and source location. For example, if a temporary variable in combinational CRC or Top-K logic is missing an assignment, initialize it to remove the unintended latch, then rerun functional tests or proofs with the same configuration. Keep required behavior when fixing a warning.

Alongside the exact location, message, and count for each finding, [Warning registry](../../tools/lint_baseline.json) records the following.

| Item | Information to record |
| --- | --- |
| `known-debt` | Known unresolved finding. This status does not establish safety or specification conformance |
| `waived` | Finding waived for a limited scope with a documented reason. For example, an intentionally undriven free value in a connectivity model |
| `reason` / `impact` | Rationale for the disposition, remaining limitations, and impact |
| `reviewer` / `method` | Who reviewed the finding and by what method. AI processing cannot count as human approval |
| `expires` | Conditions that require a new review, such as changes to the sources, configuration, or tools |

On 2026-11-01, explicit zero extension in counter comparisons, sign extension in signed arithmetic, and explicit index and truncation widths after range checks eliminated width warnings across all 258 configurations. The changes preserved boundary checks, avoiding fixes such as truncating DEPTH to a narrow counter width. The same review addressed time units and name shadowing. Findings including repeated occurrences fell from 957 to 487. Of these, 439 remain unresolved, including unused signals and parameters, blocking temporaries, and mixed synchronous and asynchronous resets. Another 48 have scoped waivers. The remaining findings have not been established as safe. See [Revision record](../../PROVENANCE.md#quality-automation-20261101) for details and functional checks.

The current registry retains unresolved findings. **Passing regression means that no findings are new or different from the recorded baseline. It can pass with known warnings.** When warnings remain, `clean=false`. For product use, the responsible engineer must address the remaining findings and record any necessary approvals separately.

<a id="4-台帳を更新する"></a>

## 4. Update the registry

1. Inspect the failed run's log and the `new` and `resolved` entries.
2. Determine whether the cause is a change in RTL, configuration, or tools, and first fix findings that require correction.
3. Compare the candidate with the original registry. For every finding retained, record its disposition, rationale, impact, and review method.
4. Run related functional tests to verify that the change did more than match the warning count.
5. Update the registry, rerun in a new output directory, and compare differences and input hashes.

The tool rejects a registry that still contains the candidate marker `REVIEW REQUIRED`. A resolved warning also produces a diff for review. An old waiver cannot remain in place and silently return the run to passing. The registry records hashes of the sources and target configuration. Editing the target requires another review even if the line numbers and warning count stay the same.

See also [Review of verification gaps](verification-gap-review.md#2-static-checks-and-elaboration-across-configurations), [Code coverage](code-coverage.md), and [Failure analysis](failure-analysis.md). [Glossary](../glossary.md#12-static-checks-and-warning-management) defines `known-debt`, waiver, and `clean`. [FAQ](../faq.md#13-static-checks-and-warning-management) covers verdicts and registry updates. See [Official Verilator documentation](https://verilator.org/guide/latest/warnings.html) for the tool's warning rules.
