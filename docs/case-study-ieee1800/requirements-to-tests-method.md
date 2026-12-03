# Extracting requirements from the IEEE 1800-2023 PDF and verifying them with tests

[日本語](requirements-to-tests-method.ja.md)

This case study records work performed in kirimasim-tests. Numeric values, tool versions, and work status reflect the verification point documented in the main text; paths, commands, and CI assume the source configuration unless otherwise specified. See also [Required files and restoration layout](../../tools/README.md#working-directory-and-dependencies).

This document summarizes the procedure starting from the standard's PDF to create a requirements register, accumulate verification through cross-checking with existing tests and creating new tests, and measuring coverage.
This document describes the work performed on 2026-10-22 through 2026-10-24 so that another reviewer can reproduce it: extracting all requirements, mapping and adding tests to raise coverage from 20% to 52.2%, and reviewing the ledger.
The work is still in progress; the unfinished parts are written in 'Known Limitations'.

Related materials: [Results of requirement extraction](requirement-extraction.md) / [Open interpretation issues](requirement-extraction-notes.md) / [Measurement rules and update procedures](coverage-rules.md) / [Test format](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/README.md#test-format) / [Generalization to semiconductor specifications](../method/spec-to-verification-method.md)

## 1. Prerequisites and principles

- 3. **Do not reproduce the text of the standard.** Place the PDF and extracted text outside the repository. 4. In ledgers, tests, and comments, write requirements in your own words and cite section numbers and source block IDs. 5. Facts such as header constant names and values, and reserved words, which are part of the interface itself, can be handled.
- **6. Determine expected values from the standard first.** Do not copy simulator output into the expected results. The simulator is used only to check the expected results and record `:oracle:`.
- **Separate the creator from the verifier.** The matching proposal and new test are cross-checked by a verifier different from the creator, and only those that pass are entered into the ledger. Reject uncertain mappings.
- **AI review is not human approval.** The `reviewer` column of the ledger and the documentation must always state this.
- **Prioritize accurate counts, even if a previously reported figure must change.** When an error is discovered, withdraw the response and rewrite the baseline value with justification.

## 2. Overall flow

```text
PDF ─┬─> A. Source index and clause ledger (locations and hashes only)
     └─> B. Requirement extraction and source audit (behaviors.json / requirement-audit.json)
              │
              ├─> C. Review the ledger; express requirements as observable results and resolve open interpretations
              │
              ├─> D. Match requirements to existing tests ────────┐
              ├─> E. Write new tests ────────────────────────────┼─> F. Independent verification ─> G. Merge, measure and record
              └─> E'. Generate tests for tabular requirements ───┘
```

The deliverables for each stage are the `coverage/` ledger and the `docs/` documentation, which are inspected together during G integration.

| Stage | Main deliverables | Condition to proceed | Details |
| --- | --- | --- | --- |
| A. Source Index and Section Ledger | `requirement-source-index.json` (page and line location, block SHA-256), `standard-sections.json` | Record the location and block boundaries of all sections. Do not include the main text | [Chapter 4](#4-stages-a-and-b-requirement-extraction-and-source-audit) |
| B. Requirement Extraction and Source Audit | `behaviors.json`, `requirement-audit.json` | Classify all blocks and cross-check bidirectionally with requirements `source_spans` | [Chapter 4](#4-stages-a-and-b-requirement-extraction-and-source-audit) |
| C. Review of the ledger | Rewritten requirement rows, rationale for `source_note`, and criteria values with reasons | Resolve a deferred interpretation using evidence within the standard or record exactly what evidence is missing. | [Chapter 5](#5-stage-c-review-the-ledger) |
| D. Cross-checking with existing tests | Cross-check proposal (`checks`, `evidence`), `test-matching-reviews.json` | Register only if an incorrect implementation changes the expected output and can be explained with specific values | [Chapter 6](#6-step-d-cross-checking-with-existing-tests) |
| E/E'. Creation and generation of new tests | `tests/` tests, `generators/` generators, `:oracle:` | Determine expected values from the standard first, then verify with the simulator | [Chapter 7](#7-stage-e-creation-of-new-tests) |
| F. Independent verification | Test verdict (`testverdict`), verdict of matching proposals (`verdict`) | A verifier different from the creator attempts to refute, retaining only those that pass | [Chapter 8](#8-stage-f-independent-verification) |
| G. Integration, Measurement, and Recording | `coverage/results/` results, integrated ledger, artifacts, and documents | Full inspection passes, and the input immediately prior to integration matches the input at approval time | [Chapter 9](#9-stage-g-integration-measurement-and-recording) |

```mermaid
flowchart TD
  accTitle: From requirements in the case study to integration and measurement
  accDescr: For requirements with pinned sources, propose a mapping to existing tests or write new tests. Integrate after independent review and cross-checking of the input at approval time, and separately measure design coverage and execution verification Return revisions or input changes to review.
  R["Organize requirements, sources, and interpretations."] --> T["Cross-check existing tests<br/>or create new tests"]
  T --> V["Conduct independent review<br/>by a verifier other than the author"]
  V -- "Review." --> T
  V -- "All required checks pass" --> S["Cross-check input at approval time<br/>with current input"]
  S -- "Input changes." --> V
  S -- "Match" --> G["Integrate and inspect the accepted proposal separately<br/>"]
  G --> M["Measure design coverage and execution confirmation<br/>separately"]
```

The diagram shows handoffs between stages. Evaluate the test’s validity separately from the decision to accept its proposed requirement mapping. Even for reviewed proposals, integration does not proceed if the input changes. The establishment of mapping and the pass of execution for the current version are recorded as separate information in the next ledger.

## 3. Preparation

### 3.1 Resource

- Place the standard PDF and the text extracted with `pdftotext -layout` (`out/lrm_pdftotext_layout.txt`) in a single documentation directory. The tool's default location is `tools/requirement_source.py`'s `DEFAULT_SOURCE`.
- The SHA-256 of the PDF and the extracted text are fixed in `coverage/standard-sections.json` and `coverage/requirement-source-index.json`.
  With `python3 tools/behavior_coverage.py --check --verify-source <source-dir>`, verify that the local documentation is the same version.

### 3.2 Simulator

Use the same version as the saved execution evidence. Results with different versions are treated as separate execution runs.

| Simulator | Version | Purpose |
| --- | --- | --- |
| Icarus Verilog | 13.0 (`Icarus Verilog version 13.0 (stable) (v13_0-dirty)`) | First verification target. `iverilog@13.0` |
| Verilator | 5.052 | When Icarus does not comply with the standard or fails to compile. If both seed 1 and seed 73 match `verilator@5.052` |

Icarus 13.0 builds from the `v13_0` tag. macOS requires the following two items.

- Use bison from Homebrew (`PATH=/opt/homebrew/opt/bison/bin:$PATH`).
- After `driver/main.c`, add `#include "ivl_alloc.h"`, `#if defined(__APPLE__)`, `#include <mach-o/dyld.h>`, and `#endif`.

The built artifact searches for libraries from the executable's location, so it works even after moving the location.
`run_icarus.py --iverilog-bin <dir>/bin` specifies the path. Verilator builds faster when `OBJCACHE=ccache` is set.

### 3.3 Repository Tools

| Tools | Role |
| --- | --- |
| `tools/requirement_source.py --show <clause>` | Display the section body with block IDs (do not output the body to the repository). |
| `tools/import_standard_sections.py` | Ingestion and inspection of the section ledger. |
| `tools/behavior_coverage.py` | Ledger inspection, measurement, baseline values, history, and report generation. |
| `tools/requirement_audit.py` | Source audit and bidirectional matching of the ledger (called from `behavior_coverage`). |
| `tools/requirement_matching.py` | Ledger for all test citations, mappings, and deferral decisions (`coverage/test-matching.json`) |
| `tools/run_icarus.py`, `tools/run_verilator.py` | Execution and verdicts. Write results with input hash and runner hash as specified in `--json` |
| `tools/new_test.py` | Template for new tests |
| `tools/lint_metadata.py` | Metadata and format validation |
| `tools/suite_stats.py`, `suite_catalog.py`, `coverage_depth.py` | README tables, catalog, and depth aggregation |
| `generators/` | Generated tests covering tabular requirements |

### 3.4 Matching kit (`tools/matching_kit/`)

An auxiliary script that automates the acceptance of matching proposals, determination of verifiers, and integration. Usage is described in [README of the kit](../../tools/matching_kit/README.md).
Matching proposals, determinations, and notes are stored as append-only JSONL files in a working directory outside the repository. Only `merge.py` changes the repository.

| Script | Role |
| --- | --- |
| `partition.py` | Split the unmapped requirements into files for the assigned work ranges, keeping each section intact. Requirements with existing reference tests use `p..` (matching first); requirements without them use `g..`/`a..`/`h..` (new test required).  |
| `propose.py` | `req` (requirements, sources, candidate tests and existing deferrals), `test` (test headers, inputs and links), `scope` (progress within each assignment), `add`/`group`/`hold` (append proposed mappings), and `verdict`/`testverdict` (reviewer verdicts). At the time of addition, verify the same conditions as `behavior_coverage.validate()`. Checks cover clause citations, agreement on the valid/illegal classification, the existence of each anchor, the input files, previous deferrals, withdrawn pairs (`withdrawn-20261023.json`), and tests barred from use.  |
| `merge.py` | Integrate only the `accept` proposal into `behaviors.json` and `test-matching-reviews.json` after rechecking against the ledger immediately prior to integration. In this repository revision, cross-check the snapshot at approval time against the current input and record matching input digests. Skip already integrated proposals. Pass the responsible person's name and date as arguments.  |
| `runsim.py` | Execute with Icarus 13.0 and Verilator 5.052 (seed 1/73) and display which one matches.  |
| `workflows/*.js` | In the Claude Code workflow, a script (Chapter 10) assigns creation and verification responsibilities by interval. The instruction contains the criteria for judgment.  |

`tools/test_matching_kit.py` verifies the main conditions of inspection in CI.

The matching of the approval snapshot is a revision added to this repository on 2026-10-26. If the matching proposal, test input, or related requirement changes after approval, or if the approval is in the old format without a snapshot, new integration is stopped. Re-approve after independently reviewing the content after the change. The differences between the upstream tools at the time of the case study are recorded in [Description of the matching kit](../../tools/matching_kit/README.md#workflows) and [Provenance and revision history](../../PROVENANCE.md).

<a id="4-段階ab要求の抽出と出典監査"></a>

## 4. Stages A and B: Requirement Extraction and Source Audit

Detailed rules exist for [Results of requirement extraction](requirement-extraction.md) and [Coverage measurement rules](coverage-rules.md). The key points are as follows.

1. **Source Index** records PDF page and line positions, source-block boundaries, and each block's SHA-256 for all 1,740 sections (`requirement-source-index.json`). It does not include the standard's text.
2. **Section Ledger**: Record the distinction between mandatory and reference provisions for each section, the state (`unreviewed`→`in_progress`→`complete`/`no_behavior`), and confirmation notes (`standard-sections.json`).
3. **Requirement lines** (`behaviors.json`): One line represents a single condition or observation unit.
   - Assign `id`, `clause`, `kind` (`normal`/`error`/`boundary`), `modality`, `behavior`, `acceptance`, `source_note`, `source_spans` (section and block ID), and `checks`.
   - `checks: []` means that no test is mapped to this requirement.
4. **Source Audit** (`requirement-audit.json`): Classify all blocks into one of `requirements`, `heading`, `informative`, `example`, or `reference`. For `requirements`, identify the requirement or requirements to which the test maps. `source_spans` is cross-checked bidirectionally.
5. **Interpretation pending**. Keep conflicting statements from the standard in the relevant row with `interpretation_issue` and mark the section `in_progress`. This row cannot be mapped to a test.
6. **Denominator**. The provisional denominator includes all registered rows. `denominator_review.state` remains `pending` until approved, after semantic deduplication and resolution of pending items.

Things to observe during extraction (learned during review):

- **Express the requirement in observable terms.** "Reserved" can only be observed by being rejected when used as an identifier. Write such rows as `kind: error` from the start.
- **Put valid and illegal behavior in separate rows.** "X is accepted, Y is rejected" must be split into two rows. The matching tool rejects an attempt to link a test of an illegal construct to a row that specifies valid behavior.
- **Fix implementation-dependent assumptions in acceptance criteria.** For example, the keyword set used when `begin_keywords` is omitted is implementation-dependent. State the version to which the acceptance criterion applies.
- **Separate lines describing usage rules (application-side obligations) or value semantics from lines stating header declarations.** Examples include which member applies to each value format and the rule that users must not include the header directly. Place declarations on declaration lines and usage on usage lines.
- **Do not add lines that overlap in meaning with existing lines.** This inflates the denominator and makes it harder to approve a final figure.

<a id="5-段階c台帳の見直し"></a>

## 5. Stage C: Review the ledger.

### 5.1 Reorganize into observable forms

Retain the requirement ID and `source_spans`. Revise `kind`, `behavior`, and `acceptance`, then append the date and reason for the change to `source_note`.
Rewrite the baseline with reasons because the requirement content has changed.

```sh
python3 tools/behavior_coverage.py --write-baseline --update --require-source-reviewed \
  --history coverage/behavior-history.json --reason 'specific reason'
```

The denominator SHA-256 will change. When comparing ratios before and after changes, explicitly state the denominator.

### 5.2 Resolving deferred interpretations

Judge based on the following criteria, assuming there is no official errata list from the standard.

- **Resolve**: When there is a definitive basis within the standard.
  - Use this rule when the spelling in the main text conflicts with a normative header in Annex I, K, or M, or with an API, syntax, or table definition, and the definitions themselves agree.
  - When an error in an expression can be uniquely reconstructed from the text defining the same concept or from other expressions.
- **Continue deferring**: When normative provisions substantially conflict, and adopting either one requires discarding the other. When the basis remains speculative.

Procedure:

1. For each issue, the analyst records the decision, the supporting clause and block ID, revised requirement text, and notes from the clause review.
2. A different verification assignee attempts to refute it.
3. Remove `interpretation_issue` from the row of the adopted issue and append `source_note` with the adopted interpretation.
4. If no other deferred items remain in the section, set both `standard-sections.json` and `requirement-audit.json` to `complete`.
5. For each issue that remains open, record the evidence still needed for a decision in [Open interpretation issues](requirement-extraction-notes.md).

Verify that the rewritten requirement statement does not newly create a mix of normal and error cases (Chapter 4).

<a id="6-段階d既存テストとの照合"></a>

## 6. Step D: Cross-checking with existing tests

### 6.1 Candidates and constraints

- Only tests citing the requirement’s section in `:lrm:` are candidates, as required by `behavior_coverage.validate()`.
- Requirements for illegal constructs (`kind: error`) can be linked only to negative tests marked with `:should_fail_because:`.
- Exclude rows with deferred interpretations, previously deferred pairs, withdrawn pairs, and tests barred from use.

### 6.2 Criteria for registering a test mapping

1. Read the requirement's `behavior`, `acceptance`, and `source_spans`, along with the main text and figures/tables of the relevant section.
2. Read the test's `.sv`, C helper (`:vpi_c:`/`:dpi_c:`), includes, and expected outputs.
3. Register only when the impact on expected output can be answered with specific values, times, types, and targets for 'if this behavior were incorrectly implemented'.
4. The following are not used as evidence for the entire requirement.
   - Citation section, test name, description, and the fact that an API was called only
   - Checks that establish only that a result is non-NULL, checks that pass even if the result is always 0, and comparisons exercised only on inputs that yield true
   - Verification where the original type becomes invisible after assignment to a different type
   - Inspections that do not verify object identity based solely on count and type
   - An observation that depends on evaluation order where the standard leaves that order unspecified, such as the order of function calls in the same expression
5. Registration does not occur if only a subset of independent multiple conditions is observed If all conditions can be shared across multiple tests, use `check_groups` (AND within groups, OR between groups)
6. `checks` retains tests, Japanese observation content and distinction from misimplementation, date, assignee, input digest, and `evidence` (string anchors for stimulus rows and expected output rows)

### 6.3 Deciding whether to defer a mapping

If the reason for deferring a mapping will be useful for later work, record it in `test-matching-reviews.json`.

- The categories are `partial_observation`, `oracle_issue`, `citation_refinement`, and `compound_requirement`.
- Prefix the explanatory text with a running number (M01, M02, ...).
- Tests whose expected values contradict the standard, or tests that are normal cases but contain invalid syntax, are `oracle_issue`. The test itself is not corrected in this work.

### 6.4 Run results

Matching existing tests alone yielded approved mappings for only 8–35 requirements per range, about 6–15% of the unmapped requirements.
The main reason is that no existing test exercises the required conditions. Matching is done cheaply first, and the remainder is filled with new tests.

<a id="7-段階e新規テストの作成"></a>

## 7. Stage E: Creation of new tests

### 7.1 Common rules

Follow these sections of the README: “Test format,” “Metadata,” “How a test is judged,” “Tests with C code,” “Where the expected outputs come from,” and “Contributing.” The key points are as follows.

- Create a template using `tools/new_test.py chNN test_<description> --lrm "clause ..."`. The location is the directory of the chapter containing the leading quoted section. The section of requirements to be mapped must always be included in `:lrm:`.
- Verify one or a few closely related requirements completely with a single test. Add control cases that would produce different output for a faulty implementation. Exercise true and false outcomes, both sides of a boundary, and both x and z for requirements that concern those values. Print the observed values, restricting the output to values the standard determines.
- Write the expected value first and confirm it with `runsim`. If they do not match, first reconfirm your expected value against the standard. If the difference is a simulator defect, record it in `docs/simulator-differences.md` and in a test comment. Exclude unsupported syntax from that record.
- How to attach `:oracle:`:
  - Attach `iverilog@13.0` if Icarus 13.0 matches.
  - Attach `verilator@5.052` if both Verilator seeds 1 and 73 match.
  - Use only `spec` if neither matches.
  - Do not record kirimasim and Lyra results in `:oracle:`. These are for comparison to increase evidence for expected values (run nightly).
  - Align `:fourstate:` and `` `timescale `` with the actual implementation.
- Use illegal-design tests only for requirements marked `kind: error`. Create only one error, and specify its file and line in `:expected_stderr_regex:`. Distinguish errors due to unsupported syntax from diagnostics that actually detect the intended violation of the standard.
- Do not start comment lines with the word "Verilator" (BADVLTPRAGMA). Avoid tests that take more than a few seconds to execute or use huge amounts of memory.

### 7.2 Testing VPI and DPI

- Write code that can be compiled in both C and C++, and wrap it with `extern "C"` (Verilator compiles as C++).
- Verilator cannot call system tasks registered with `vpi_register_systf`. Outputs that should also run on Verilator are emitted via callbacks such as `cbStartOfSimulation` or from `vlog_startup_routines`.
- Include only standard headers (`vpi_user.h`, `sv_vpi_user.h`, `svdpi.h`, C library).
- For `:oracle: spec` tests that neither simulator can execute, the reviewers verify that the code compiles in both C and C++ against the 1800-2023 standard header, `vltstd` as supplied with Verilator.

### 7.3 Techniques to verify the specification of headers

Techniques used for requirements on header constants and declarations, such as those in Annexes I/K/L/M.

- **Constants**. Guard the output with `#ifdef` so an undefined constant produces no line. Use the value as the initializer for `enum`; stop compilation if it is not an integer constant expression. Furthermore, stop with `1 / (INT_MIN <= c && c <= INT_MAX)` for values outside the int range, then output the numeric value.
- **Types and Declarations**: With `SAME_TYPE(e, T)`, compare the type of unevaluated expressions with exact match. In C, use `_Generic`; in C++, use `decltype` and the custom `same<A,B>` template (`<type_traits>` is not usable). The functions are not linked, so these tests can check declarations even for functions the simulator does not implement.
- **Struct**: Field order is verified using `offsetof` size comparisons. Check that the object is a union by verifying that `offsetof` gives the same offset for every member. typedef names are verified by pointer type matching.
- **Guard**: The application side defines the guard macro and a separate type first, and the header is verified to omit the type definition (if omitted, double definition stops compilation). We also verify by reading two headers sequentially. In the double-inclusion check, we redefine the macro to another value before reading and verify that the value is preserved.
- **Macro value**. Because `#if` treats an undefined name as zero, also check `defined()`, or capture the value in a C constant expression before comparing it. If the expression itself is specified, we stringify the expansion result and compare.
- **Self-check**: For the reference header restored from the standard source text, we compile and execute the test natively and verify that the output matches the expected result.

### 7.4 Generator-based creation for tabular requirements

For requirements that correspond to a single row, such as reserved words or constants, write a generator at `generators/`.

- The reference model is constructed from the tables in the standard. The generator checks that the tables agree. For example, the union of the keywords added by each version must match Annex B.
- Use `Case(should_fail_because=...)` for a negative test and end the source line that should trigger the diagnostic with `// illegal`. `common.render` generates `:expected_stderr_regex:` starting from that line number.
- `:oracle:` is recorded from the execution results into `generators/oracles.txt`, and then rewritten using `generate.py`. Since `record_oracles.py` returns to `spec` even for out-of-scope generation tests when `--verilator` is added, only new cases are appended following the same rules.
- Changing comments in the generator may alter the line numbers of errors. Also adjust the anchor of the matching proposal.

<a id="8-段階f独立した検証"></a>

## 8. Stage F: Independent Verification

The verifier does not take the author's explanation at face value but reads the standard text and the test independently to attempt refutation.

- **Test Verdict** (`testverdict`): Derive all rows of the expected output from the standard independently and match them. Also verify the legality, determinism, metadata, lint, and that the recording of `:oracle:` matches the actual value. A test from which the expected value cannot be derived from the standard is `defective`.
- **Verdict of the matching proposal** (`verdict`): Only accept (`accept`) when the stimulus triggers all conditions of the requirement and the expected output can be distinguished from an incorrect implementation. If the test is `defective`, verdict (`reject`) is reject; if uncertain, verdict (`reject`) is reject.
- **Checking detection capability with mutants**: Confirm that output changes or the build halts by introducing errors one at a time in headers or inputs compliant with the standard (mutation testing).
- **Large batches of generated proposals**: It is acceptable to batch-determine via script based on cross-check results against independently extracted values (e.g., a list extracted from a PDF table by a different method).
- **Check for the same issue across accepted items**. When a reviewer finds a class of defect, inspect all previously accepted items for the same problem.
  On 2026-10-24, based on the three defects identified by `input int`, an inspection revealed the same pattern in one adopted test and seven existing tests.
- **Run results**. In the 13 ranges reviewed on 2026-10-24, 30 of the 624 new tests were defective (about 5%) and reviewers rejected 166 of the 2,215 proposed mappings (about 7%).
  Among the 30 defects, 4 were errors in the expected value itself. The remaining issues involved output of unspecified values (7 tests), design legality (7), the reported line of an illegal construct (6), metadata (5), and unfinished work (1).

Gaps identified in previous verification (checklists to avoid the same type of error from the start):

| Pointers | Corrective action |
| --- | --- |
| A `(int)` cast can hide a floating-point definition | Use `enum` in the initializer |
| Values outside the int range are truncated and match | Cause division by zero in range checking |
| Fail to verify that it is a union | Check that all members have equal `offsetof` |
| The guard only checks for the presence or absence of a definition | Define the guard first and verify that the header omits it |
| `#if` treats an undefined name as zero | Use `defined()` together or fall back to C constant expressions |
| A check that relies on undefined behavior, such as a 32-bit shift | Defer the mapping |
| Observed only a part of the compound requirement (z side only, no shrinking, only one direction) | Add a control case or require every member of an AND set to pass |
| Check only the count, not identity | Cross-check by target name and value |
| Evaluation order within the same `$display` | Avoid observations that depend on an order left unspecified by the standard |
| A negative test’s `:expected_stderr_regex:` points to a valid line immediately before or after the violation. | Cross-check the line with `// illegal` to confirm that the correct implementation reports on that line |
| In an error case, an unintended violation overlaps with another violation (e.g., hierarchical reference to an automatic task item) | Ensure there is only one violation and no errors in the design except for that violation |
| Use a type that cannot be used on nets (such as two-state types like `input int` or virtual interfaces) with an input port that omits the type in ANSI form | Add `var` like `input var int` (23.2.2.3, 6.7.1) |
| An explanatory comment on the line of the intended violation creates a separate violation: 22.12 prohibits a comment on the same line as `` `line `` | Do not place comments on directive lines |
| The test prints drive strength or tri-state values but is marked `:fourstate: no` | Mark tests that use drive-strength syntax as `:fourstate: yes` |
| The test prints values the standard leaves unspecified, such as `$bits` for an unsized value, ordering among simultaneous events, VPI iteration order, or element names | Omit the output or change it to a form defined by the standard |

<a id="9-段階g統合計測記録"></a>

## 9. Stage G: Integration, Measurement, and Recording

1. Remove tests marked as `defective` and tests without assertions (or archive them outside the repository) Do not regenerate without leaving unverified tests in the work tree, since the product scans all `tests/`.
2. Lint the remaining tests, then run them to check that their actual results agree with the `:oracle:` annotations.
   Here, `coverage_depth.py --check --minimum-tests 2` also verifies whether a new test cites only a single section that is not cited by any other tests. Cited sections require two or more tests. If a section is cited only as background, remove it from `:lrm:`.
3. Execute this run for recording and save as `coverage/results/<name>-<date>-icarus13.json`, `-verilator-seed1.json`, and `-verilator-seed73.json`. Do not overwrite all results. Do not merge partial execution results.
4. Integrate the adopted proposal. The integration step accepts mappings only for requirements that currently have none. In this reference implementation, finalize the tests and proposed mappings, obtain an independent review and record the approved snapshot before integration. If the input immediately before integration does not match the input at approval, stop integration and re-review.

   ```sh
   python3 tools/matching_kit/merge.py <work>/proposals/<wave> \
     --reviewer '<model-name> (AI); not an independent human review' --date YYYY-MM-DD
   ```

5. Update the artifacts.

   ```sh
   python3 tools/behavior_coverage.py --update --require-source-reviewed --history coverage/behavior-history.json
   python3 tools/requirement_matching.py --update
   python3 tools/suite_stats.py --update
   python3 tools/suite_catalog.py --update
   python3 tools/coverage_depth.py --update
   ```

   If tests are corrected after integration, proceed as follows.
   - Re-run the corrected tests and save them with an alias such as `coverage/results/<name>-refinement-<date>-*.json`.
   - Independently review the stimulus, expected result, and requirement mapping again. After approval, recompute the register’s `inputs_sha256` using the new inputs.
   - Since this differs from the baseline, document the reason in `behavior_coverage.py --update --require-source-reviewed --write-baseline --reason '<reason>'`.
   - Attach `--history` only once at the end of the work. Each attachment increments the history by one entry.

6. Update the documents: results report (new), README, the `coverage/README.md` results file list, the `docs/nightly-results.md` main summary, cumulative issue documentation, and `docs/simulator-differences.md`.
7. Commit only after passing all inspections.

   ```sh
   python3 -m unittest discover -s tools -p 'test_*.py'
   python3 tools/behavior_coverage.py --check --require-source-reviewed --verify-source <source-dir>
   python3 tools/requirement_matching.py --check
   python3 tools/suite_stats.py --check
   python3 tools/suite_catalog.py --check
   python3 tools/coverage_depth.py --check --minimum-tests 2
   python3 generators/generate.py --check
   python3 tools/lint_metadata.py
   git diff --check
   ```

8. After pushing, verify that all simulator jobs have completed by the first nightly run (or manual execution).
   New tests can cause the simulator to hang. On 2026-10-24, an illegal sequence loop prevented Verilator from stopping recursion, exhausting the runner's memory and halting the job. Currently, per-process memory is limited in Verilator jobs.

### Interpretation of measurements

- **Provisional value**: All register rows are counted with the same weight. Constants and reserved words in the annex are counted as one per row. Consequently, the values in those rows vary significantly. Compare the total value with the values in the main text (Chapters 1–40) and always include the chapter-wise breakdown.
- **Run results**: Count only `pass` where the evidence input and runner hash match the current version. Do not count `known`, `unsupported`, `fail`, or results from stale inputs.
  For a requirement concerning an illegal construct, count only simulator results with a version-pinned token in `:oracle:`.
  Count an AND set only when every member passes in the same run on the same simulator.
- **Confirmed values** are withheld until the denominator is approved. Approval requires identifying semantic duplicates and resolving outstanding interpretations.

## 10. Parallelization and cost

Large-scale matching and test creation were performed in parallel by dividing requirements into responsibility ranges of approximately 220 requirements per section, in order of the sections.

| Configuration | Description | Run results |
| --- | --- | --- |
| Verification owner + verification owner | Cross-check requirements that have referenced tests | Each pair used approximately 500,000 to 650,000 tokens. Adoption is 8 to 35 requirements |
| Test creation owner + verification owner | Write new tests for requirements not covered by cross-checking | Each authoring agent produced 10–76 tests and from several dozen to more than 200 proposed mappings. |
| Perform cross-checking and test creation in one unit | Use existing tests if sufficient; otherwise write new ones | Where no test cites the clause, this effectively means writing new tests. |
| Verification only | Verify existing proposals and tests | Approximately 150,000 to 400,000 tokens per agent |

- Choose how many workers to run concurrently based on the load that simulator builds place on the machine. This time, 18 cores, with a load average of approximately 6 to 9
- **Interruption and resumption**: Lists of matching proposals, verdicts, and tests are all appended to append-only files. During interruption, unverified tests are archived outside the repository During resumption, verification only is performed first, and creation is resumed if coverage is insufficient
- **Cost estimate**. Checking the annex headers took about 1.3 million tokens over three runs. Reviewing 46 deferred interpretations took about 1.1 million tokens, and checking the generated reserved-keyword tests took about 150,000.
  Verifying the 13 ranges alone (2,215 proposed mappings and 624 new tests on 2026-10-24) took about 5.6 million tokens, or about 430,000 per range.

## 11. Items to fix for reproducibility

- Materials: SHA-256 of PDF and extracted text, SHA-256 of the source index.
- Ledger: SHA-256 of the denominator (`behavior-summary.json`), baseline value (reason for `behavior-baseline.json`), history (`behavior-history.json`), and version of the measurement rule (`metric_policy_version`).
- Tests: input digest (test body, expected value, C, include, `:files:`), runner SHA-256, simulator version and seed.
- For every decision, retain the proposed mappings and verdicts in JSONL, the verifier ID, date, assigned reviewer, and the instructions used in the workflow script.
- Generated tests: generator `VERSION` and `oracles.txt`.

## 12. Known limits and incomplete items

- Provisional design coverage reached 77.81% (9,585/12,319) at upstream revision `0da4f2fc` on 2026-10-26, exceeding the 75% target. On the same day, the subsequent upstream `5fb3c45d` was 82.87% (10,209/12,319) ([Index](README.md#scope-and-verification-record)). The status as of 2026-10-25 was 60.39% ([Mapping unregistered tests](existing-test-matching-unregistered-20261025.md)). The status as of 2026-10-24, immediately prior, was 59.59% ([Second results report](gap-tests-2-20261024.md)). On the same day, the reviewers wrote 6 tests for the 13 requirements deferred for lack of stimulus and incorporated 23 tests from the simulator’s CTest suite. Since new tests and matching proposals during work were also placed outside the repository, the entire set cannot be reproduced using only this repository.
- Items excluded:
  - Annex F defines formal assertion semantics through rewrite rules that are difficult to observe in simulator output.
  - Chapter 34 (Protection Envelope) has encryption that differs by tool.
  - VERSION-SET lines in 22.14.3 through 22.14.8 require tests that try all reserved words from the previous version within that version.
- Conflicts between normative provisions leave 19 interpretation issues affecting 21 rows open.
- The unmapped rows still include provisions that a test cannot observe directly, such as implementation discretion, application obligations, and ordering left unspecified by the standard. Line-by-line inspection (classification and splitting of observable/mixed/unobservable/duplicate) has not been performed.
- Tests relying solely on `:oracle: spec` (those that do not run on any simulator) depend exclusively on AI verification. Manual confirmation is pending.
- Lyra, added for comparison on 2026-10-24, provides limited independent corroboration. Since Lyra and kirimasim share slang in the frontend, their agreement on parsing and elaboration does not constitute independent evidence. The nvc simulator, introduced at the same time, passed only 1,611 of 6,009 SystemVerilog tests and could not run the DPI or VPI tests. It was removed on 2026-10-25.
- Tests identified in comparison where expected values appear inconsistent with the standard (derived from Icarus or Verilator) are recorded in [Differences between simulator behavior and the standard](simulator-differences.md#expected-outputs-that-may-follow-both-releases-rather-than-the-standard) as candidates for exclusion. It has not yet been excluded.
- The matching kit’s Workflow script assumes the Claude Code Workflow tool is available. In other environments, instructions must be used according to the same criteria.
- The script that generated the 24 tests for the annex headers was used once and is not included in the repository. Committed tests and the techniques in Section 7.3 are the criteria.
