# Inventory of requirements extracted from IEEE 1800-2023

[日本語](requirement-extraction.ja.md)

This case study records work performed in kirimasim-tests. Numeric values, tool versions, and work status reflect the verification point documented in the main text; paths, commands, and CI assume the source configuration unless otherwise specified. See also [Required files and restoration layout](../../tools/README.md#working-directory-and-dependencies).

On 2026-10-22, the team finished reading every section of the supplied standard and registering its requirements.
The extraction also includes inconsistent provisions, with their interpretation marked as deferred.
Work remains to consolidate overlapping requirements, resolve deferred items, and map all tests.

## Progress on document verification and requirement interpretation.

After every section has been read and its requirements recorded, resolving deferred interpretations, reconciling duplicates, and mapping tests remain separate tasks.

```mermaid
flowchart TD
  accTitle: Progress on document verification and requirement interpretation.
  accDescr: After every section has been read and its requirements recorded, resolving deferred interpretations, reconciling duplicates, and mapping tests remain separate tasks.
  S["Verify all sections and source blocks."] --> R["Register the requirement rows"]
  R --> C["Organize interpretations."]
  C --> H["Leave interpretation deferrals in the ledger"]
  C --> D["Review duplicate entries, requirement granularity and the denominator"]
  D --> T["Verify the mapping to the tests"]
```

This table summarizes the recording time of the main text These figures are historical. They do not come from a fresh count of the current upstream repository.

| Task | Recording of this document | Meaning of status |
| --- | --- | --- |
| Confirmation of materials | Verify Section 1,740 and Block 15,846 | Scope of confirmed items |
| Requirement registration | 12,319 rows | Not the count of unique requirements after deduplication |
| Interpretation pending | After review on 2026-10-24: 19 issues, 21 rows | Interpretation confirmation and denominator approval are incomplete |

## Confirmation scope and results

- For Clauses 1–41 and Annexes A–Q, see **Sections 1,740/1,740 (100%)**.
- Prescribed sections: **Sections 1,703/1,703 (100%)** Reference section 37 also confirmed
- Source block: **15,846/15,846 (100%)** Categorize into requirement, heading, description, example, and other section references.
- Register: **12,319 rows**. Add 12,214 rows to the initial registration of 105 rows.
- Interpretations still open: **19 topics, 20 sections, 21 rows**. The initial review recorded 46 issues across 42 clauses and 49 rows. The reviewers resolved 27 issues on 2026-10-24. [Basis and full ledger ID](requirement-extraction-notes.md).
- Normative clauses with no unresolved interpretation: **Sections 1,683/1,703 (98.83%)**.

The scope also includes a parent heading’s own introductory text, footnotes, grammar alternatives and omission rules, table values, relationships and multiplicities in VPI diagrams, API types and return values, formula boundaries, C headers, and algorithms.
For sections that could be misread from text alone, such as formulas and figures, cross-checking was performed against PDF images, and the verification method was recorded in the audit ledger.
Chapter 41 was reviewed for obsolescence explanations and is treated as having no current behavior.
Informative Annexes D, E, O, P and Q are excluded from the normative requirements denominator.
The Annex C overview and main text disagree on whether the annex is normative or informative. This review follows the normative designation in the main text.

## Ledger review on 2026-10-24

The affected rows were rewritten in terms a test can observe, while preserving the original requirements.
The requirement IDs and source blocks are unchanged, so the register still contains 12,319 rows.
Because the requirement text and type changed, the denominator identifier (SHA-256) was updated. The baseline values have been rewritten with reasons.

- **503 lines of reserved words** comprise 248 rows in Annex B, 248 version-specific reserved-keyword rows in 22.14.x, and seven rows for the keyword sets (six VERSION-SET rows and NOCONFIG-BASE).
  - The fact that something is 'reserved' can only be observed by rejection when used as an identifier without escaping its spelling.
    Therefore, the type was changed from normal case to invalid case (5.6).
  - The keyword set when not writing `begin_keywords` is implementation-dependent (22.14), so it is written as a rejection within the scope where the version is explicitly specified.
  - The second part of the Annex B row describes version selection and escaped identifiers. Existing rows for 5.6.1 and 22.14 cover these rules, so each is handled there.
  - The row in 22.14.9 stating '1800-2017 and 1800-2023 do not add new reserved words' has not been changed because it includes conditions that are difficult to observe.
- **46 open interpretation issues**:
  - The reviewers resolved 27 issues on the strength of decisive evidence within the standard itself. The evidence includes normative headers (Annexes I, K, and M), API and syntax definitions, tables, and formulas that can be reconstructed consistently from other equations or text defining the same concept.
  - The requirement text for the resolved issues was revised to reflect the adopted interpretations, and 22 clauses were marked complete.
  - An analysis agent made the judgments, and a separate verification agent checked them for errors and omitted coverage. This is not an official IEEE correction or interpretation.
  - Nineteen issues remain open because the normative provisions conflict in substance. Conclusions for each issue are recorded in [Open interpretation issues](requirement-extraction-notes.md).


The 100% above represents the completion ratio of verification and classification for each section and block of the document.
This does not indicate 100% test coverage of all standard operations.

The register includes repeated occurrences of the same requirement in different sections, verification items for different conditions, and concrete observations recorded during the initial extraction.
The figure 12,319 is provisional. It does not establish how many distinct requirements remain after semantic deduplication.
All 12,214 rows of additional extraction are bidirectionally mapped to source blocks.
Of the initial 105 rows, 92 retain the older section-level evidence. The concrete examples and the extracted requirements still need to be reconciled.

`coverage/behaviors.json` is `denominator_review.state`, which is `pending`.
We do not have a mechanism where reading all sections automatically approves the denominator of the full standard's behavior coverage.
Reviewers cannot approve a test mapping while the row’s interpretation is unresolved. The associated clause also remains `in_progress`.
Report this status separately from the fact that every section of the source material has been reviewed.

At the end of requirement extraction, before the additional review of existing tests, 94 rows had test mappings and 85 had evidence of a successful run with the current inputs.
An unverified mapping leaves open whether an existing test already contains that case.
No tests were added in this work.
See [Provisional values and confirmed values, aggregated by behavior and by environment](https://github.com/kurochan001/kirimasim-tests/blob/0ccbd37/docs/behavior-coverage-summary.md).

## Destination and Update

- [Requirement Ledger](https://github.com/kurochan001/kirimasim-tests/blob/0ccbd37/coverage/behaviors.json): Stable ID, behavior, pass criteria, nature, source, test mapping.
- [Source Audit](https://github.com/kurochan001/kirimasim-tests/blob/0ccbd37/coverage/requirement-audit.json): Classification of all sections and all blocks and their mapping to requirements, verification of diagrams and tables.
- [Source Index](https://github.com/kurochan001/kirimasim-tests/blob/0ccbd37/coverage/requirement-source-index.json): Hashes of the original, each section, and each block, along with physical page and line positions.
- [Section Ledger](https://github.com/kurochan001/kirimasim-tests/blob/0ccbd37/coverage/standard-sections.json): standard/reference, section state, and verification evidence.
- [Open interpretation issues](requirement-extraction-notes.md): Source and impact of 46 issues, with re-examination results as of 2026-10-24.
- [Management procedure](coverage-rules.md): Test mapping, evidence updates, and denominator management methods.

The original is the `IEEE_Std_1800-2023_SystemVerilog.pdf` located in a document directory outside the repository (default: the `IEEE_1800-2023_SystemVerilog` adjacent to the repository, modifiable via environment variable `IEEE1800_SOURCE`).
The full 1,354 pages of the PDF serve as the positional reference; the standard text itself is not cached in the repository.

Verification command:

```sh
python3 tools/behavior_coverage.py --check --require-source-reviewed \
  --verify-source ../IEEE_1800-2023_SystemVerilog
python3 tools/import_standard_sections.py ../IEEE_1800-2023_SystemVerilog --check
python3 -m unittest discover -s tools -p 'test_behavior_coverage.py'
python3 -m unittest discover -s tools -p 'test_requirement_audit.py'
```

CI requires all sources to be checked. It compares against the baseline to detect changes that drop a previously checked clause.
`--require-complete` currently fails as intended because it requires resolved interpretations, a complete denominator, test mappings, and passing executions.
AI agents performed the audit. Passing automated checks does not establish that an interpretation of the standard is correct or that an independent person approved it.
