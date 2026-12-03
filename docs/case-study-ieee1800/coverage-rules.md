# Tracking coverage of the behaviors specified by the standard

[日本語](coverage-rules.ja.md)

This case study records work performed in kirimasim-tests. Numeric values, tool versions, and work status reflect the verification point documented in the main text; paths, commands, and CI assume the source configuration unless otherwise specified. See also [Required files and restoration layout](../../tools/README.md#working-directory-and-dependencies).

The metrics in [Summary of the reference version](https://github.com/kurochan001/kirimasim-tests/blob/5fb3c45d73e4946d99690389752b82c86eecaa50/docs/behavior-coverage-summary.md) and [Details of all items](https://github.com/kurochan001/kirimasim-tests/blob/5fb3c45d73e4946d99690389752b82c86eecaa50/docs/behavior-coverage.md) are independent of how often each clause is cited. Perform **Provisional values and confirmed values are listed together** against the requirement ledger for all standards.
The extraction ledger lists 1,740 headings across Clauses 1–41 and Annexes A–Q of IEEE 1800-2023.
**We finished reviewing the source material and extracting requirements for all 1,740 sections. The denominator for confirmed values is unapproved.** See [Extraction results](requirement-extraction.md) for the scope reviewed and the remaining work on interpretations and the denominator.
The 105 items in the initial registration are not the denominator for all standard operations. When checked on 2026-10-26, [Upstream `5fb3c45d` aggregation](https://github.com/kurochan001/kirimasim-tests/blob/5fb3c45d73e4946d99690389752b82c86eecaa50/docs/behavior-coverage-summary.md) reported 7,144 tests in total. Of these, 4,730 had a registered requirement mapping and 2,414 had none.
This figure does not establish that every test has been checked against the required behavior or that each registered test has been reviewed in full. The count in this paragraph is an updated value from the document source `0da4f2fc`.

[Verification results of compiler directives](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/existing-test-matching-preprocessor-20261023.md) records recent mappings, collective evidence, gaps in observation, and places where requirements still need to be separated or consolidated.

## Denominators and bases of summary metrics

Documentation verification, design mapping to requirements, and successful execution of the current version are counted using different targets and evidence.

```mermaid
flowchart TD
  accTitle: Denominators and bases of summary metrics
  accDescr: Documentation verification, design mapping to requirements, and successful execution of the current version are counted using different targets and evidence.
  S["Classify source blocks and map to requirements"] --> R["Requirement ledger and interpretation deferral"]
  R --> D["Review observation points and register test mappings"]
  D --> X["Success evidence with matching input hashes"]
  S --> A["Source review coverage"]
  D --> B["Design coverage"]
  X --> C["Execution coverage"]
```

The arrows in the diagram represent evidence dependencies. From 100% documentation verification, 100% implementation and execution success of all operations cannot be derived.

| Metric | Counted Items | Items Not to be Reinterpreted |
| --- | --- | --- |
| Source review coverage | Sections with Completed Verification / Target Sections | Not the Ratio of Interpretation Finalization or Successful Operation |
| Provisional design coverage | Mapped Requirement Rows / Registered Requirement Rows | Preserve Semantic-Level Duplicates and Deferrals |
| Provisional execution coverage | Requirement rows with evidence of current input success / Registered requirement rows | Distinguish between tool-specific and union sets |
| Confirmed values | Approved denominators and aggregation rules | Do not output confirmed values while denominators are unapproved |

## Aggregation for main and Nightly

`main`'s `docs/behavior-coverage-summary.md` uses evidence stored in `coverage/results/`.
Includes full runs of fixed Icarus 13.0 and Verilator 5.052, followed by partial re-runs.
Each run is kept separately, and only successes matching the current input hash are adopted.

The nightly suite runs development builds of each simulator. The `publish` job uses **Only the results of that run** to write `behavior-coverage-summary.md` at the root of the `results` branch and update the related JSON and history.
This publication is running upstream. The scheduled Nightly results for 2026-10-25 are used in [Review of discrepancies with Lyra](lyra-disagreement-review-20261025.md).
The nightly `Match` percentage measures agreement between test outputs. Design coverage and execution coverage use the requirement register as their denominator.
Please compare results after confirming the target commit, version, and execution scope.

The scheduled start time for Nightly is 04:23 JST daily. Publication occurs after all jobs complete, and the result report time is in UTC.
See [Conversion to Japan Standard Time and method to check update status](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/nightly-results.md).

<a id="計測の意味"></a>

## Meaning of measurement

- Provisional estimates based on the requirement register for the whole standard are reported only after all source material has been reviewed. Use all registered rows as the denominator and show separate percentages for rows with approved mappings and rows with verified executions.
  The denominator includes requirements with unresolved interpretations, requirements without a mapped test, and unimplemented requirements. The same behavior can occur in several requirement statements, conditions, or early observation cases. The percentage is therefore not a measure of semantically distinct requirements.
- A final percentage for the entire standard requires a completed source review, resolution of deferred interpretations and duplicate requirement units, and documented approval of `denominator_review` in `behaviors.json`.
  The introductory text, figures, tables, syntax constraints, exceptions, errors, and cross-references under parent headings are also investigation targets.
  A tool dependency, an unimplemented feature, or an expected result derived solely from the standard cannot justify an exclusion or establish a pass.
- Design coverage for registered behaviors is the number of behaviors mapped to tests with reviewed observation points divided by the number of registered behaviors.
  We do not infer coverage from test name, description, or `:lrm:` citation only.
- Execution coverage is the number of behaviors with passing evidence for the current inputs and runner divided by the number of registered behaviors.
  Values per environment and the union across multiple environments are displayed separately. The union is not the compliance rate of a single tool.
- Source review coverage is the number of sections in which all source blocks have been classified and mapped to requirements divided by the number of sections in scope.
  Requirements with interpretation deferred are also extracted and recorded. Currently, both the specified and reference sections are at 100%.
- Ratio of sections with no deferred interpretation: `complete` / `no_behavior` specified clauses ÷ total specified clauses.
  Even after confirming all documentation, sections with deferred interpretation remain `in_progress`.
  Both are distinct from test behavior coverage.

Design coverage of 100% means that every registered requirement row maps to a test whose observation points have been reviewed. Source review coverage and execution coverage have their own criteria for reaching 100%.
This is not proof that infinite values, widths, and all program combinations have been tested.
Register normal cases, boundaries, errors, conditional branches, and exceptions separately.

## Ledger and evidence

- `standard-sections.json` lists every heading number and title, the physical PDF page number (starting at 1), its normative or informative status, and its review status. `unreviewed` → `in_progress` → `complete` progression.
  `complete` is only when all requirements within the heading's own text are decomposed.
  Text that does not define behavior is marked `no_behavior`, leaving evidence and date.
  The ledger also lists the informative annexes. They are excluded from the count of normative requirements.
- `behaviors.json` records the stable ID, source clause, observable behavior, condition type, acceptance criterion, evidence notes, linked tests, points where stimulus and expected results are observed, reviewer, date, and SHA-256 of the inputs.
  One is an individual observation unit for a requirement/condition. Multiple requirements observed in a single test are assigned separate IDs.
  `checks: []` is a requirement with unconfirmed mapping. Existing tests may not necessarily lack the corresponding case.
  Before adding a new test, cross-check the stimulus and expected results of existing tests and register the mapping.
  The 'Summary of Existing Test Status' in the summary displays the count of registered mappings and the count of unregistered items.
  The mapped-test count includes each test with at least one verified requirement mapping. It measures neither how many tests have been reviewed in full nor coverage of the entire test suite.
  For a requirement shared by multiple tests, record the group ID, complete membership, conditions the group jointly covers, reviewer, and date in `check_groups`. If groups are specified, every check must belong to at least one group. Within a group is AND; between groups is OR.
- `requirement-source-index.json` identifies the span of each of the 1,740 sections’ own text, along with the location and SHA-256 digest of each of the 15,846 blocks. Do not duplicate the parent section text and child sections; retain text and footnotes that cross page boundaries.
  Record the hash of the PDF and the extracted text as well. The standard text itself is not included.
- For every source block in a reviewed section, `requirement-audit.json` records either its requirement mapping or its classification as a heading, explanation, example, or reference, together with the rationale. Record the verification method and scope for figures and tables as well.
  Cross-check `behaviors.json` and `source_spans` bidirectionally. Sections with unresolved interpretations are `in_progress`.
- `behavior-baseline.json` stores the baseline heading set, normative status, source standard, requirement IDs and acceptance criteria, mapped IDs, headings with resolved interpretations, and headings whose sources have been checked. CI detects deleted requirements, removed mappings, relaxed requirements, reviews reverted to an earlier state, and reductions in scope.
  Freeze the definition of composite evidence and the input hashes. Detect any change that removes a required group and substitutes success on just part of the set.
- `test-matching.json` is the mapping register for all existing tests. It records input hashes, cited clauses, registered IDs, unapproved candidates, deferred interpretations, valid/illegal classification discrepancies, and citations to parent clauses.
  [Matching status](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/test-requirement-matching.md) displays the registered/unregistered counts per chapter.
  Listing every candidate still leaves its meaning to be checked. A candidate alone earns no behavioral coverage credit.
- For each deferred mapping, `test-matching-reviews.json` records the scope reviewed, requirement ID, reason, evidence for the stimulus and expected result, reviewer, date, and input hash. Distinguish partial observation, incorrect expected output or diagnostics, citations that need a more specific clause, and compound requirements that need restructuring. `requirement_matching.py` imports mappings into the register and rejects stale inputs or references to nonexistent evidence. This decision record neither approves a mapping nor closes review of the whole file. It contributes nothing to the behavior coverage numerator.
- `results/icarus.json` and `results/verilator.json`: Actual results for the full suite of 3,912 tests.
  In addition to comparison with the expected result, each runner’s `--json` output records whether the inputs remained identical before and after the run, the runner hash, execution time, simulator version, and settings.
  `results/citation-refinement-*.json` refers to seven re-executions that modified the cited metadata.
  Do not overwrite or synthesize the results of all suites with partial executions; instead, retain them as separate execution instances.
  Evidence for an older input hash is stale. Accept combined evidence only when every contributing check passed in the same run.
- `results/expression-gaps-20261023-*.json`: 11 execution results added after expression review.
  Save Icarus 13.0 and Verilator 5.052 with seeds 1/73 as separate execution instances respectively.
  Retain all previous 3,912 results and do not treat partial executions as full executions.
- `results/associative-matching-20261023-*.json`: Re-run of 7 associative array reference fixes and 40 runs including set members.
  Verilator 5.052 has 37 pass and 3 known; Icarus 13.0 has 40 known. Results marked known do not count as successful executions.
  [Matching results](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/existing-test-matching-associative-arrays-20261023.md) records which requirements the tests cover and which still lack evidence for the full set of cases.
- `results/associative-gaps-20261023-*.json`: 15 execution results added after the associative array review.
  The wildcard and count tests were subsequently revised, one of each. Their separate runs are recorded in `associative-wildcard-refinement-20261023-*.json` and `associative-count-refinement-20261023-*.json`.
  With the current input, Verilator 5.052 with seed 1/73 yields 8 pass and 7 known, while Icarus 13.0 yields 15 known.
  See [Added content and remaining items](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/associative-gap-tests-20261023.md).
- `results/header-vpi-tests-20261023-*.json` records the 24 C-header tests for Annexes I/K/L/M and the 24 VPI tests for Clause 37.
  Icarus 13.0 (v13_0-dirty) recorded one pass and 47 known differences. Verilator 5.052 recorded 17 passes and 31 known differences with each of seeds 1 and 73.
  See [Added content and matching results](header-vpi-tests-and-matching-20261023.md).
- `results/keyword-tests-20261024-*.json`: Execution results for 496 invalid tests of reserved words generated by `generators/keywords.py`.
  Icarus 13.0 yields 496 pass, while Verilator 5.052 with seed 1/73 yields 493 pass and 3 known.
  See [Generated content and mapping](keyword-tests-20261024.md).
- `results/gap-tests-20261024-*.json` contains the run results for 594 new tests written for previously unmapped requirements. The tests underwent independent verification.
  Icarus 13.0 shows 239 pass and 355 known; Verilator 5.052 shows 203 pass and 391 known for both seed 1/73.
  After ingestion, three items (one port declaration and two `:lrm:` citations) were corrected, and their re-execution was saved separately to `gap-refinement-20261024-*.json` (3 known each).
  See [Added content and matching results](gap-tests-20261024.md).
- `results/gap-tests-2-20261024-*.json`: Execution results of 933 new tests that completed independent verification in the second run of the same task, and 4 existing tests with changed input hashes `tests/ch22`.
  Icarus 13.0 recorded 529 pass and 408 known results. Verilator 5.052 recorded 504 pass and 433 known results with each of seeds 1 and 73.
  See [Added content and matching results](gap-tests-2-20261024.md).
- `results/gap4-20261025-*.json` contains the run results for 256 tests. The reviewers independently verified four previously deferred batches of proposed mappings (p01, p05, p07, and p12) before including them.
  Icarus 13.0 shows 132 pass and 124 known; Verilator 5.052 shows 129 pass and 127 known for both seed 1/73.
- `results/gap5-20261026-*.json` reports the results for 188 tests verified and added for p09, p10, p13, and p15 in the second round of this comparison.
  Icarus 13.0 shows 62 pass and 126 known; Verilator 5.052 shows 49 pass and 139 known for both seed 1/73.
- `results/ch22-rehash-20261026-*.json` and `results/p10-refinement-20261026-*.json`: re-execution of 10 existing tests whose input hash changed during ch22 include fixture restoration, and one re-execution of `:lrm:` with the background section removed.
- `results/gap6-20261026-*.json`: execution results of 176 tests verified and imported for wave4 a01 through a05, g05, g08, g09, h01, and h02.
  Icarus 13.0 has 49 pass and 127 known; Verilator 5.052 has 82 pass and 94 known for both seed 1/73.
- `results/ch37-depth-20261026-*.json` records the rerun of an existing VPI test after a citation to 37.4.2 was added for the depth check, providing a second test for that subsection.
- `results/gap7-20261026-*.json` records the 18 tests written for 31 requirements in the K.2 headers, 55 in I.3 DPI, and 7 concerning distributions in N.2.
  Icarus 13.0 has 3 pass and 15 known; Verilator 5.052 has 14 pass and 4 known for both seed 1/73.
- `results/gap8-20261026-*.json` records the results of 30 tests written for 42 assertion-control requirements in 20.11, 20 coverage requirements in Clause 40, 29 checker requirements in Clause 17, and 8 compatibility requirements in 36.12.1.
  All are `:oracle: spec`; Icarus 13.0 has 0 pass and 30 known, and Verilator 5.052 has 4 pass and 26 known for both seed 1/73.
- `results/gap9-20261026-*.json` gives the run results for 93 independently verified tests written for the syntax requirements in Annex A.
  Icarus 13.0 has 17 pass and 76 known; Verilator 5.052 has 44 pass and 49 known for both seed 1/73.
- `results/ch5-rehash-20261026-*.json` and `results/ch19-depth-20261026-*.json`: re-execution without the background clause for input changes in the include directory and for depth inspection.
- `results/audit-full-20261026-icarus13.json` and `results/audit-spec-20261026-verilator-*.json`: all 6799 Icarus executions and 1645 spec-only Verilator executions (seed 1/73).
- `results/audit-oracle-20261026-icarus13.json`: re-execution after adding `iverilog@13.0` to the 277 matching spec-only cases from Icarus 13.0 (277/277 pass).
- `results/regex-refinement-20261025-*.json`: two re-executions of `ch16` with the decision regular expressions rewritten to be independent of message format.
  Icarus 13.0 has 2 known; Verilator 5.052 has 1 pass and 1 known for both seed 1/73.
  See [Review records](lyra-disagreement-review-20261025.md).
- `results/oracle-refinement-20261025-*.json` records the rerun after correcting `:oracle:` from `iverilog@13.0` to `spec` in three imported tests (`tests/imported/`).
  Both Icarus 13.0 and Verilator 5.052 (seed 1/73) report 3 known.
- `behavior-summary.json` records current provisional and finalized figures, breakdowns by clause, the SHA-256 digest of the denominator, and failures, known discrepancies, unsupported cases, tests not run, and stale evidence by simulator.
  Run `--update` to regenerate it together with the Markdown summary, then use `--check` to check that both are up to date.
- `behavior-history.json`: Measurement history. Save with the denominator and measurement rule version attached.
  Do not compare ratios before and after the denominator changed as direct improvement or degradation.

The input hash covers the test source, expected results, `:files:`, DPI/VPI C sources, includes named by string literals, and files in the include search directories. Declare includes selected by macros and any external data in `:files:`. The digest alone cannot establish that the full compiler installation or operating system is reproducible. Include search directories conservatively target all files.

Only `pass` is counted as successful execution. Exclude `known`, `unsupported`, and `fail` results, results from obsolete runners or superseded inputs, and results in older formats with no provenance from the pass count. For illegal designs, rejection of unsupported syntax can mimic a diagnostic for the intended violation. Only results from Icarus 13.0 or Verilator 5.052 that have been reviewed and marked in the test metadata qualify.
Nevertheless, review of the diagnostic meaning and error location is required. Rejection of unsupported syntax alone does not count as successful detection.

Mapping and requirement extraction are AI-based reviews. It is not treated as confirmed by an independent person.
Although all materials have been reviewed, interpretation of requirements with remaining inconsistencies within the materials is deferred.
The count includes each recorded occurrence of a requirement and observations for individual conditions. It does not give a final count of semantically distinct requirements.
See also [Unresolved items and extraction cautions](requirement-extraction-notes.md).

## Daily updates

First, read the text of the target clause along with related figures, tables, syntax, and references, then decompose the requirements into your own words.
Do not copy the standard text or sample code verbatim.
Use the following to verify the source's own text. By default, materials reference provided materials in the sibling directory.

```sh
python3 tools/requirement_source.py --show 10.9.1 10.9.2
```

Extraction based on keywords alone will miss definitions, table cells, syntax, and exceptions.
Classify all source blocks; register the clause and block ID for requirements using `source_spans`.
To set `complete` or `no_behavior`, audit records for all blocks are required.
Assign `interpretation_issue` to requirements with unresolved interpretations and leave the clause as `in_progress`.
In this state, no test mapping may be approved. Record recommendations as `modality: recommendation` so they can be distinguished from requirements and permissions. Mechanical inspection checks audit record consistency and does not automatically approve semantic correctness.

The following command lists candidate tests. Each candidate still needs a review before its requirement mapping can be accepted.

```sh
python3 tools/behavior_coverage.py --candidates 11.3.5
```

Verify stimulus and observation results for each requirement and register test and evidence strings as `checks`.
Check that the test directly cites its source clause and compares the expected output for a valid design or the intended diagnostic for an illegal design. After test changes, re-review the mapping before updating the hash and date.

```sh
python3 tools/behavior_coverage.py --test-digest tests/ch11/test_short_circuit_side_effects.sv
python3 tools/run_icarus.py --json /tmp/icarus.json tests/ch11/test_short_circuit_side_effects.sv
python3 tools/behavior_coverage.py --results /tmp/icarus.json \
  --output /tmp/behavior-coverage.md --json /tmp/behavior-coverage.json
```

`--results` replaces the saved initial snapshot and measures only its arguments.
Do not combine passes from different versions or separate runs of one simulator into a conformance rate for a single environment.
Adding `--history /tmp/behavior-history.json` allows appending denominator identification information and counts.
Compare the ratios before and after changes to the requirement ledger, also verifying the denominators.
The SHA-256 digest for the denominator uses the text and scope of the requirements. Changing only their associated tests or run results leaves the digest unchanged.
From the JSON of all items, extract remaining issue IDs from `requirements[].status` and `outcomes` of each execution result.
If multiple reviewed tests independently verify the same requirement, adopt at least one valid success.
When several cases share a requirement, `check_groups` contributes to execution coverage only if every test in at least one group passes on the same simulator in the same run. Do not synthesize partial successes from different versions or runs.
This extension is recorded in version 3 of the measurement rules. When comparing numerically with version 2, also verify changes to the rules.
When no run passes, choose a representative status for each environment in this order: failure, known discrepancy, unsupported, unapproved diagnostic oracle for an illegal construct, stale evidence, then not run. Each registered row counts as one state per environment.

```sh
python3 tools/behavior_coverage.py --update
python3 tools/requirement_matching.py --update
python3 tools/behavior_coverage.py --check --require-source-reviewed
python3 tools/requirement_matching.py --check
python3 -m unittest discover -s tools -p 'test_*.py'
```

When recording measured states in history:

```sh
python3 tools/behavior_coverage.py --update --json /tmp/behavior-coverage.json \
  --history coverage/behavior-history.json
```

`--summary-output` and `--summary-json` allow specifying the summary output destination.
When updating/inspecting the default detailed report, both the summary Markdown and `coverage/behavior-summary.json` are in scope.
Re-measurement without `--results` uses saved evidence. This does not constitute executing a new simulation.

Checks do not fail merely because there are uncovered requirements. The check fails on invalid or stale records, regressions in mappings, or an outdated generated report. Use the following command to require both 100% design coverage and 100% execution coverage for the whole standard.
An unresolved denominator also causes a failure, so the command currently exits with a nonzero status as intended.
`--require-source-reviewed` requires review of all source materials. It does not approve deferred interpretations or test mappings.

```sh
python3 tools/behavior_coverage.py --check --require-complete
```

When changing criteria based on evidence-based requirement corrections or target modifications, review the differences and record the rationale.
Simple additions of requirement/mapping/investigation completion automatically raise the criteria via `--update`.
`--check` fails even if added content is not saved to the criteria, and does not overlook deletions in subsequent runs.
Backtracking or correction of requirement statements requires an explicit update with justification. Keep the standards of evidence intact when a check fails.

```sh
python3 tools/behavior_coverage.py --write-baseline --reason 'specific clause and reason for the change' --update
```

## Re-verification of standard documentation

Documentation is not duplicated in the repository. The hash of the provided documentation PDF can be verified.
`--verify-source` also verifies the hash of the extracted text. During the initial check, text freshly extracted from the PDF with `pdftotext -layout` matched the supplied text extraction.

The document directory is set to the repository's adjacent `IEEE_1800-2023_SystemVerilog` in the following.
The default value for `tools/requirement_source.py` is the same and can be changed with the environment variable `IEEE1800_SOURCE`.

```sh
python3 tools/behavior_coverage.py --check \
  --verify-source ../IEEE_1800-2023_SystemVerilog
python3 tools/import_standard_sections.py ../IEEE_1800-2023_SystemVerilog --check
python3 tools/requirement_source.py --index /tmp/requirement-source-index.json
```

When regenerating the source index, verify that the JSON content matches the saved index.
Use `--cache /tmp/requirement-source.json` if the text cache is required.
The tool rejects caching the text repository output inside the repository.
The set of source blocks is fixed by the baseline hash to prevent changes that artificially inflate completion rates by stripping text from the index.

The main text and table of contents were used to correct five index misidentifications and restore missing section 8.23. The review included Clause 41 and annexes without subheadings. The overview and table of contents mark Annex C as informative, while its heading in the main text marks it as normative. The review conservatively follows the normative designation in the main text. The text of Clause 41 states that it has been withdrawn. The register records `no_behavior` with that evidence. Even the 227 sections outside the scope of conventional citation coverage are not automatically excluded.

## CI and nightly

Check verifies consistency across the register, baseline, hashes, observation points and reports, and runs regression tests for the aggregator.
Nightly re-measures from the JSON of all runners in that run and saves the following to the `results` branch.

- `behavior-coverage.md`: Results per behavior and per environment for that run. Links to tests refer to the commit at execution time.
- `behavior-coverage.json`: Aggregated values, denominator identification information, and mapping and execution confirmation status per behavior ID.
- `behavior-coverage-summary.md` / `behavior-summary.json`: Provisional and final values, and aggregated results per chapter and per environment.
- `behavior-history.json`: History of counts, denominators, and execution environments per run.

History stores the aggregation, and the status of all registered rows is saved in the detailed JSON for that run.
GitHub Actions execution summary also displays provisional values, confirmed values, and remaining counts.

This Nightly runs on the upstream kirimasim-tests. This repository does not include that workflow.
