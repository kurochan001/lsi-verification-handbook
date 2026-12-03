# Generating negative tests for reserved keywords (2026-10-24)

[日本語](keyword-tests-20261024.ja.md)

This case study records work performed in kirimasim-tests. Numeric values, tool versions, and work status reflect the verification point documented in the main text; paths, commands, and CI assume the source configuration unless otherwise specified. See also [Required files and restoration layout](../../tools/README.md#working-directory-and-dependencies).

[Reference version tally](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/docs/behavior-coverage-summary.md) / [Requirement extraction and ledger review](requirement-extraction.md) / [Differences between simulator behavior and the standard](simulator-differences.md)

In the ledger review on 2026-10-24, rows for reserved words were reorganized into invalid-case requirements stating that using the word as an identifier without escaping it is rejected.
A test to verify that requirement was created using the generation script.

## Summary

| Item | Before | After |
| --- | ---: | ---: |
| Requirements mapped to tests (provisional design coverage) | 3,889 (31.569121%) | **4,386 (35.603539%)** |
| Requirements with passing evidence for the current inputs (provisional execution coverage) | 2,396 (19.449631%) | **2,893 (23.484049%)** |
| Mapped requirements in the main text (Chapters 1–40, 9,486 lines) | 2,779 (29.30%) | 3,028 (31.92%) |
| Number of tests (including generated tests) | 3,986 (812) | 4,482 (1,308) |

- The 497 mapped rows comprise 248 in Annex B, 248 for keywords reserved by each language version in 22.14.2–22.14.8, and one VERSION-SET row in 22.14.2.
- The VERSION-SET for 22.14.2 covers all reserved words from 1364-1995. This AND set is satisfied only when all 102 tests pass in the same run.
- VERSION-SET rows for other versions were not mapped because there are no tests to try reserved words from previous versions in those versions.
- 22.14.9 (1800-2017 and 1800-2023 do not add new reserved words) is also out of scope.
- The determined values (both design and execution) remain undetermined.

## Generator

`generators/keywords.py` writes 496 illegal-case tests to `tests/gen/`.

- `tests/gen/ch5/test_gen_kw_2023_<word>` covers each reserved word in Annex B (248 tests).
- `tests/gen/ch22/test_gen_kw_<version>_<word>` (248 cases): each reserved word added by each edition in 22.14.2 through 22.14.8.

Each test declares `reg <word>;` inside `begin_keywords "version"` and uses `:expected_stderr_regex:` to require a diagnostic on that line.
The placement of `begin_keywords` is because the set of keywords when not writing them is implementation-dependent (22.14).

`generators/common.py` was also extended to enable generating illegal-case tests. Cases with `should_fail_because` do not have an expected output file. Identify the expected diagnostic line by finding the source line that ends with `// illegal`.

The reserved-word lists are organized by the words added in each version, taken from the tables in 22.14. The generator verifies that combining them matches the 248 words in Annex B.

## How to verify

- Independent verification agents independently extracted the list of reserved words from the PDF tables using two different methods.
  The generator's version-specific list (102, 21, 1, 97, 23, 4 words) and the 248 words in Annex B both matched completely.
- The reviewers confirmed that each of the 496 test bodies contains only five lines, in order: `begin_keywords`, module, `reg <word>;`, endmodule, and `end_keywords`.
  It was also confirmed that the cause of the error is solely the declaration of a reserved word and that the line number of `:expected_stderr_regex:` matches the line of `// illegal`.
- All 497 matching cases in the matching plan were adopted.
  - Due to changes in the wording of the generator's comments, the error line numbers changed for the 190 cases in Annex B.
  - For those 190 entries, the recorded evidence was remapped to the new line numbers. The original acceptance decisions were retained.

## Run evidence

| Run | Result |
| --- | --- |
| `coverage/results/keyword-tests-20261024-icarus13.json` (Icarus Verilog 13.0, v13_0-dirty) | 496 pass |
| `coverage/results/keyword-tests-20261024-verilator-seed1.json` (Verilator 5.052, seed 1) | 493 pass, 3 known |
| `coverage/results/keyword-tests-20261024-verilator-seed73.json` (Verilator 5.052, seed 73) | 493 pass, 3 known |

- Following the rules for generated tests, `:oracle:` records only Icarus 13.0 (`spec iverilog@13.0`).
- Verilator 5.052 accepted the following three declarations.
  - `global` under `begin_keywords "1800-2023"` and `"1800-2009"`.
  - `ifnone` under `begin_keywords "1364-1995"`.
- Icarus 13.0 ignores `"1800-2017"` and `"1800-2023"` as unknown versions and uses the default keyword set.
  The default keyword set reserves the same words as Annex B, so all 248 Annex B tests match.
  However, the Icarus results do not confirm the effect of `begin_keywords "1800-2023"` itself.
- Recorded both differences in [Differences between simulator behavior and the standard](simulator-differences.md).

## Scope not verified.

- The test verifies only that the keyword is reserved in the specified edition.
- We have not verified that the specified edition does not reserve other keywords, or that `begin_keywords` is effective instead of the default set.
  These are separate requirements: the excluded words in 22.14.4 and the individual rows in 22.14.
