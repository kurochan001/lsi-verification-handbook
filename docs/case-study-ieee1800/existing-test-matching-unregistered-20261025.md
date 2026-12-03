# Matching previously unregistered tests: first pass (2026-10-25)

[日本語](existing-test-matching-unregistered-20261025.ja.md)

This case study records work performed in kirimasim-tests. Numeric values, tool versions, and work status reflect the verification point documented in the main text; paths, commands, and CI assume the source configuration unless otherwise specified. See also [Required files and restoration layout](../../tools/README.md#working-directory-and-dependencies).

[Reference version coverage](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/behavior-coverage-summary.md) / [Matching ledger for all tests](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/test-requirement-matching.md) / [Matching method](requirements-to-tests-method.md) / [Previous findings](existing-test-matching-review-20261022.md)

This document records the first stage of a review that began with 2,514 existing tests that had no registered requirement mapping.
Reviewers checked test stimuli and expected outputs against the text of IEEE 1800-2023. Only mappings approved after independent review were incorporated into the register.

- Newly mapped tests total 45. The set comprises 16 existing tests, 6 new tests for requirements with insufficient stimulus, and 23 tests imported from the simulator's CTest suite. Due to an increase of 29 total tests, the number of unregistered tests is 2,498 (from 2,514).
- Newly mapped requirements: 99 rows (7,341 rows → 7,440 rows).
- Provisional design coverage rose from 59.590876% to **60.394513%** (7,440/12,319). 568 rows remain to reach 65%.
- Provisional execution coverage rose from 33.566036% (4,135/12,319) to **33.712152% (4,153/12,319)**. These counts combine the new test runs with stored evidence for the current inputs. A batch re-execution of all existing tests was not performed.
- Deferred mappings involved 512 tests, 803 review decisions, and 1,198 test–requirement pairs. The breakdown of the number of judgments is `citation_refinement` 34, `compound_requirement` 111, `oracle_issue` 49, `partial_observation` 609. Since a single judgment may include multiple requirements, the number of judgments differs from the pair count.

The earlier counts included some figures from before the additions. We corrected them on 2026-10-30 after checking [Post-ingestion tally (`cd027776a433`)](https://github.com/kurochan001/kirimasim-tests/blob/cd027776a433/coverage/behavior-summary.json) and [Deferred ledger (`c95a57e6ba4f`)](https://github.com/kurochan001/kirimasim-tests/blob/c95a57e6ba4f/coverage/test-matching-reviews.json). The figures of 490 tests, 721 judgments, and 1,061 pairs describe the stage at which the 16 existing tests were mapped (`72b9c088d1c5`), before the additional tests were incorporated.

The number of registered items is the count of items that have a mapping with at least one requirement.
This does not mean that all observations of the 45 registered items have been thoroughly examined; the conceptual cross-checking of all tests remains unmet.

## Method

The reviewers used `propose.py` in [Matching kit](../../tools/matching_kit/README.md) to read each candidate and propose `add` or `hold`. A different reviewer recorded the decision in `verdict`. `merge.py` applied only approved proposals to the register.
Proposals, decisions, and working notes were kept outside the repository in `/tmp/opencode/matching/`. Only `merge.py` and the generation tools updated files in the repository.

The registration criteria are as specified in Chapter 6 of [Method document](requirements-to-tests-method.md)

- Stimulus must cause the **All conditions**.
- Expected output must distinguish an implementation that violates only that requirement.
- Do not rely solely on name, description, quoted sections, or API call facts.
- Do not rely on a non-NULL check alone, a check that passes even with a constant result, a self-comparison, a count alone, or an observation whose order the standard leaves unspecified.
- For a requirement on an illegal construct, use only tests that include both `:should_fail_because:` and `:expected_stderr_regex:`.

If uncertain, do not register; record as deferred with limited scope.
A deferred entry records an unresolved mapping to that requirement. It gives no approval to the test as a whole.

## Registered mappings

Breakdown by chapter. Each requirement ID identifies a row in `coverage/behaviors.json`.

| Chapter | Test | Requirement |
|---|---|---|
| 5.6.3 | [test_vpi_systf_names](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch36/test_vpi_systf_names.sv) | `PLI-SYSTEM-EXTENSION`, `SYSTEM-NAME-CHARACTERS`, `SYSTEM-PREFIX` |
| 11.4.6 | [test_gen_xz_wne_03](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/gen/ch11/test_gen_xz_wne_03.sv) | `UNMASKED-UNKNOWN` |
| 11.5.3 | [test_static_prefix_disjoint_field_drivers](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch11/test_static_prefix_disjoint_field_drivers.sv) | `LONGEST-STATIC-PREFIX` |
| 13.6 | [test_dpi_import_calls_exported_value](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch13/test_dpi_import_calls_exported_value.sv) | `DPI-SUBROUTINES` |
| 16.5 | [test_assertion_clocked_by_named_event](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch16/test_assertion_clocked_by_named_event.sv) | `CLOCK-TICK` |
| 16.14.6.4 | [test_procedural_concurrent_assertions](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch16/test_procedural_concurrent_assertions.sv) | `DISABLE-PROCESS` |
| 18.5.10 | [test_static_constraint_mode](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch18/test_static_constraint_mode.sv) | `STATIC-BLOCK`, `STATIC-MODE-SHARED` |
| 19.8.1 | [test_cg_sample_from_contexts](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch19/test_cg_sample_from_contexts.sv) | `CUSTOM-SAMPLE-CONTEXT` |
| 19.11.3 | [test_cg_merge_auto_and_transition_names](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch19/test_cg_merge_auto_and_transition_names.sv) | `SCALAR-BIN-IDENTITY`, `TRANSITION-IDENTITY`, `AUTO-BIN-IDENTITY` |
| 21.2.1.6 | [test_pattern_format_enum_string_null](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch21/test_pattern_format_enum_string_null.sv) | `PATTERN-STRING`, `PATTERN-HANDLES` |
| 21.3.7 | [test_file_fflush_ferror](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch21/test_file_fflush_ferror.sv) | `FERROR-CLEAR` |
| 23.2.1 | [test_module_header_styles](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch23/test_module_header_styles.sv) | `HEADER-STYLES` |
| 23.3.3.7.1 | [test_interconnect_port_merge](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch23/test_interconnect_port_merge.sv) | `INTERCONNECT-MERGE` |
| 36.3 | [test_vpi_systf_names](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch36/test_vpi_systf_names.sv) | `NAME-CASE` |
| 38.10 | [test_vpi_gate_delays](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch38/test_vpi_gate_delays.sv) | `DELAY-LAYOUT-0-0` |
| 38.32 | [test_vpi_gate_delays](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch38/test_vpi_gate_delays.sv) | `PUT-LAYOUT-0-0` |
| 38.35 | [test_vpi_put_value_array](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch38/test_vpi_put_value_array.sv) | `ONE-VALUE` |
| 6.18 / 8.27 | [test_typedef_declaration_forms](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch6/test_typedef_declaration_forms.sv) | `CLASS-FORWARD-OMISSION` |
| A.2.1.3 | [test_typedef_declaration_forms](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch6/test_typedef_declaration_forms.sv) | `TYPEDEF`, `FORWARD-TYPES` |

The 45 tests registered this time consist of the above 16 plus 29 new ones from the next two sections.
The main observations are as follows.

- **36.3 / 5.6.3**. Register six PLI names: two that differ only in case, one containing `$`, one containing a digit, and two 72-character names differing only in the last character. Check that each runs under its own registered name.
  Observe name case sensitivity, arbitrary length, and full character significance, along with additional system tasks via PLI simultaneously.
- **19.11.3**. With `merge_instances` enabled, the coverage values show same-name bins merging across instances for a single bin (`one_t`, 100.00), a transition array (`t`, 50.00), and automatic bins (33.33 to 66.67).
- **19.8.1**. Override `sample` with a version that takes arguments and check that it receives data from an automatic function (1/8), two forked processes (3/8), and a sequence match item (4/8). The sequence samples the Preponed values of `d` (2 and 6). Sampling `d` after NBA updates (6 and 7) would instead yield 5/8, so the test distinguishes the two cases.
- **38.10 / 38.32**. With `mtm_flag=FALSE` and `pulsere_flag=FALSE`, check that `da[0]` gives the first delay and `da[1]` the second. The readback `3 5` and the programmed rise and fall values of 17 and 39 distinguish the correct order from a swap.
- **6.18 / 8.27 / A.2.1.3**. Test that `typedef Fwd;` resolves to a later `class Fwd;` declaration. Check three typedef alternatives, four kinds of unpacked dimension, and five forward-type keywords using values such as `deep_t=32`, `w5_t=5`, and `p=3,4/2`.
- **18.5.10**: the declaration of `static constraint` and that constraint_mode is shared across all objects.
  Also include the counterpart where the usual constraint `c_d` is not shared in the same output.

## Deferred items resolved by adding stimulus (6 new tests)

Regarding 13 requirements that were deferred because existing test stimulus did not meet all conditions, 6 new tests have been added.
Expected values were derived first from the standard text, and consistency was verified using Icarus Verilog 13.0 (some using Verilator 5.052 as well).

| Requirement | New tests | Added stimulus | `:oracle:` |
|---|---|---|---|
| 5.6.1 `ESCAPE-CHARACTER-DOMAIN` | [test_escaped_identifier_character_domain](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch5/test_escaped_identifier_character_domain.sv) | Each printable ASCII character from 33 to 126, multiple character names from standard examples, and escaped keywords `\net` | iverilog + verilator |
| 5.7.1 `FILL-CONTEXT` | [test_unsized_fill_all_values](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch5/test_unsized_fill_all_values.sv) | `'0`/`'1`/`'x`/`'z` × 8/33/65 bits, self-determined width `$bits('1)` | iverilog |
| 5.8 `TIME-NUMERIC-FORM` | [test_time_literal_units_and_fraction](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch5/test_time_literal_units_and_fraction.sv) | 6 units of `fs/ps/ns/us/ms/s` and fixed-point `3.5ns` | iverilog + verilator |
| 11.4.6 `RIGHT-ONLY-WILDCARD` | [test_wildcard_lhs_unknown](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch11/test_wildcard_lhs_unknown.sv) | LHS x/z (non-wildcard), RHS `?`/x/z matches LHS 0/1/x/z, 0 determined by known mismatch | iverilog |
| 20.7 `DIMENSION-NUMBERING`, `PREDEFINED-INTEGER-DIMENSION`, `DIMENSIONS`, `UNPACKED-DIMENSIONS` | [test_array_query_functions](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch20/test_array_query_functions.sv) | Four-dimensional array dimension number, typedef expansion, single packed dimension for integer type, dimension count for packed/unpacked/dynamic/string/real | verilator |
| 20.7 `ARRAY-QUERY-SYNTAX`, `CONSTANT-ARRAY-QUERY`, `INCREMENT`, `RIGHT-BOUND`, `INVALID-DIMENSION` | [test_array_query_types_and_invalid](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch20/test_array_query_types_and_invalid.sv) | Type argument, constant expression, -1 for empty queue/dynamic array, all x for invalid dimension | spec |

- **5.6.1**: Icarus 13.0 misparses one-character name `\#` as a special name, so `#` is stimulating inside `\a#b` The other 93 characters are declared as single names, and character codes are concatenated to verify resolution one by one
- **5.7.1**: Since existing tests were only `'0`/`'1`, `'x`/`'z` and 33/65-bit contexts were added with self-determined width 1
- **5.8**: Since only integer units of unit `ns` existed, all 6 units and fixed-point fraction were added
- **11.4.6**: In the first verification, it was pointed out that there is no row where RHS wildcard faces LHS known 0, so 4 rows including `0000 ==? ????` were added for re-verification Observe separately that the LHS x/z is non-wildcard, the RHS wildcard matches all of 0/1/x/z, and known mismatches resolve to 0.
- **20.7**: Array queries were split into 4 executable requirements and 5 specification-only requirements because Icarus 13.0 does not accept type arguments and constant expressions, returns 0 for empty queues `$right`/`$increment`, and counts `int dyn[]` as zero-dimensional. The executable side matches with Verilator 5.052, while Icarus differs only in the dimension count of dynamic arrays.
- All six pass `lint_metadata.py`, and `runsim.py` confirms the results as described in `:oracle:`. Verilator is a two-state simulator. It cannot run the `'x`/`'z` tests or wildcard comparisons whose four-state right-hand operand is not a constant.

## Incorporation from the CTest suite on the simulator side (23 items).

There are 2,818 SystemVerilog tests in `../kirimasim`'s `tests/suite` with the same metadata format (`:lrm:`, `:oracle:`, `:expected_stdout:`).
There is no duplication in filename or content with the existing suite, and it can be incorporated as is. However, the following constraints apply.

- Of those tests, 2,125 use `:expected_stderr:` to match warning or error strings exactly. They cannot be imported as written into this suite’s `:expected_stderr_regex:` format.
- The 57 tests for illegal constructs lack `:expected_stderr_regex:`.
- In 61 tests, `:args:` specifies simulator-specific options.
- For 26 tests, the first cited clause is in Annex A, which does not match the directory convention (`chNN`).
- `:tags:` is a classification like `proc` or `sched`, so it is rewritten to `chNN`; `:generator:` is removed because there is no generator for this in this repository, and `test_` is appended to the filename.

The reviewers imported 540 of these tests in one batch and matched them against the outstanding requirements first. There were 641 unmapped requirement rows with candidate tests. The estimate was **If all links are established, 65.13%**.
The reviewers registered 21 tests against 58 requirement rows. They deferred the rest because observations were partial, requirements combined multiple conditions, or diagnostics had not been checked. The 519 tests that failed registration were withdrawn to prevent an increase in unregistered tests (they remain on the original kirimasim side).

| Chapter | Examples of tests imported and registered | Main requirements |
|---|---|---|
| 21 | test_display_radix_forms, test_display_finish, test_time_format_matrix, test_empty_argument_matrix | Format, %% , %t, empty arguments |
| 21 | test_file_close_fd, test_file_output_initial | File descriptors, fdisplay |
| 23 | test_net_port_merge_kinds, test_instance_arrays | Port collapse in Table 23-1, instance arrays |
| 9 | test_edge_matrix, test_delay_value_matrix | Edge table 9-2, x/z delays |
| 10 | test_delay_matrix, test_procedural_continuous_assign, test_net_strengths_wire | Vector delays, force, and drive strength |
| 6/12/20/22/28 | test_package_call_matrix, test_cond_truth, test_time_query_matrix, test_unconnected_drive_none_module, test_gate_containers | Continuous assignments, truth values in if statements, time queries, unconnected ports, and gate arrays |

- Imported tests are placed in `tests/imported/chNN/` without changing the directory contents (input digest) of the existing chapter.
- Expected values are not used directly from the original suite; instead, they are re-derived from the standard text for each batch and independently verified.
- `test_always_star` was rejected at the time because `always @*` self-reading was considered non-convergent according to the standard. This reasoning is incorrect. Writes made by the block happen while it is executing, before it returns to the event control, so they do not wake it again (9.4.2.2). The `ch9/test_implicit_event` row in [Differences between simulator behavior and the standard](simulator-differences.md) describes the same behavior. This rejection is a candidate for review.
- For `test_instance_arrays` and `test_net_port_merge_kinds`, the `:oracle:` metadata does not match the actual simulator results. The expectation aligns with the standard so the link is valid, but `:oracle:` is a candidate for correction.

### Outlook for 65%.

- At the time of the record, design coverage was 60.39%. Another 568 rows were needed to reach 65%.
- The estimated 65.13% from candidate inclusion is a rough estimate for work in progress. Listing a candidate does not establish an approved mapping. The candidate count is not the number of requirements that can be added to the final total.
- To reach 65%, the next steps under consideration are to review the remaining candidate mappings, normalize warning tests with `:expected_stderr:`, and write tests for requirements that have no mappings.

## Rejected mapping proposal.

The proposal where the verification owner pointed out the deficiency and did not register it. Rejection does not prohibit future re-submission.

| Requirement | Test | Reason for rejection (summary) |
|---|---|---|
| 5.6.1 `ESCAPE-CHARACTER-DOMAIN` | test_escaped_identifier_with_dot | Exercises only one character, `.`, leaving the rest of the allowed character range for escaped identifiers unobserved |
| 5.7.1 `FILL-CONTEXT` | test_unsized_fill_wide_part_select_nba | Stimulate only `'0`/`'1` without stimulating full-bit fill of `'x`/`'z` |
| 5.8 `TIME-NUMERIC-FORM` | test_time_literal_scaled_to_unit | Stimulate only integers and `ns` without stimulating other units and fixed-point sections |
| 11.4.6 `RIGHT-ONLY-WILDCARD` | test_gen_xz_weq_01 | No row pairs `z` on the left with a known bit on the right, so the test cannot distinguish an implementation that treats `z` as a wildcard |
| 11.4.10 `SHIFT-SIGN-CONTEXT` | test_gen_width_ashr_01 | The test covers a signed left operand in only one direction. It cannot distinguish whether an unsigned left operand is filled with zeros |
| 16.12.17 `NO-NEGATION-STRONG` | test_illegal_recursive_property_negated | Stimulate only `not` of the 6 operators and do not observe the remaining 5 rejections |
| 16.16 `MULTICLOCK-LEADING` | test_illegal_multiclock_two_leading_clocks | Do not stimulate the inheritance (permissive clause) of the default leading clock; observe only the mandatory clause |
| 19.6.1.4 `CROSS-SET-EXPRESSION` | test_cg_cross_set_expression | Observe only array literal acceptance and bin selection; do not observe non-literal expressions and cast requirements |
| 19.11.3 `AUTO-CROSS-IDENTITY` | test_cg_merge_auto_and_transition_names | With merging disabled, an instance-weighted average would also produce 8.33/16.67. This result does not distinguish a union |
| 21.2.1.6 `PATTERN-ENUM` | test_pattern_format_enum_string_null | Stimulate only the name display of valid values; do not stimulate the base type display of invalid values |
| 23.2.1 `MODULE-HEADER-FIELDS` | test_module_header_styles | In expected output, cannot distinguish between default lifetime and port type misimplementation; `(8 bits)` is the parent variable width |
| 39.4.1 `SYSTEM-ENABLE-FAIL-TEXT` | test_vpi_assertion_system_control | Suspected dependence on the order of system callbacks at the same simulation time |
| 39.4.1 `SYSTEM-DISABLE-FAIL-TEXT` | test_vpi_assertion_system_control | As above |
| 39.5.1 `CONTROL-VPIASSERTIONSYSEND` | test_vpi_assertion_sys_end_discards_and_blocks | Cannot verify the claim that discard, new stop, and subsequent control after SysEnd were observed in a single instance |
| 40.3.2.1 `RETURN-SV-COV-CHECK-SV-COV-NOCOV` | test_coverage_uninstantiated_module | An implementation that always returns NOCOV passes, with no contrast to OK/PARTIAL |

## Tendency to defer

The 803 decisions on 1,198 test–requirement pairs fall into four categories.

- `partial_observation`: Stimulating only part of the multiple conditions of a requirement.
  Examples include printing only the width from `$bits` without performing a bit-stream cast, observing only a false VPI protection flag, exercising only the signed shift case, or exercising only `get` for a constraint.
- `compound_requirement`: Multiple independent conditions bundled into a single row.
  Example: The 6 operators of `16.12.17`, the multiple bin identities of `19.11.3`, and the 7 header items of `23.2.1`.
  Split the requirement by condition or use an AND set containing multiple tests.
- `oracle_issue` indicates that the expected result depends on an implementation choice, or that the standard does not determine a unique order or time.
  Examples include whether `cbReadWriteSynch` occurs before or after NBA updates, ordering among callbacks at the same simulation time, and values observed after a VPI handle has been released.
- `citation_refinement`: the section referenced by the test's `:lrm:` differs from the section of the API actually called.
  Examples include citing `38.16` for array retrieval while calling only `vpi_get`, or citing `38.31` for put_data while calling only `vpi_release_handle`.

`propose.py` automatically excludes deferred mappings. Before proposing the same test–requirement pair again, address the reason for its deferral.

## Remaining and next candidates

The candidate and unmapped counts below are interim estimates. The final count after incorporation was 4,879 unmapped rows. The candidate count is not added directly to the final tally.

- The total test count is 6,038 (including 29 new tests in this run). There are 2,498 unregistered tests. About 380 have no candidate requirement, indicating a need to split requirement rows or define observable behavior in the register.
- Of the 4,952 unmapped requirement rows, about 1,970 have an unregistered test as a candidate.
  The remainder are not candidate tests themselves but are targets for new tests.
- Each of these 197 tests is the **The only candidate test** for at least one unmapped requirement.
  Few individual tests can satisfy several requirements, but those candidates are worth checking first.
- Candidates for the next range include type conversions in `ch6`, VPI arrays and handles in `ch38`, `$bits` in `ch20`, non-ANSI ports in `ch23`, and the remaining coverage topics in `ch19`.
- For generated tests (`tests/gen/`), several tests can observe the same requirement. Only the most complete test is registered, and the other candidates remain deferred.

## Reproduction

```sh
python3 tools/matching_kit/partition.py /tmp/opencode/matching/assign
python3 tools/matching_kit/propose.py scope /tmp/opencode/matching/assign/p01-*.json
python3 tools/matching_kit/propose.py test tests/chN/test_x.sv
python3 tools/matching_kit/propose.py req SV2023-...
python3 tools/matching_kit/merge.py /tmp/opencode/matching/proposals/wave2 \
  --reviewer 'DeepSeek V4.1 Flash (AI); not an independent human review' --date 2026-10-25
python3 tools/behavior_coverage.py --update
python3 tools/requirement_matching.py --update
python3 tools/behavior_coverage.py --check --require-source-reviewed
python3 tools/requirement_matching.py --check
python3 -m unittest discover -s tools -p 'test_*.py'
```

## Notes

- Matching and verification were performed by AI, not by independent human review.
  The `reviewer` column in the ledger also records this fact.
- In existing test matching, stimulus, expected values, and requirement definitions were maintained. The sections above describe the addition of 6 newly written tests and 23 imported tests.
  Expected values were derived from the standard text, not mapped from simulator output. Saved execution results are not overwritten by partial executions.
- Bulk re-execution of existing tests and execution of added tests are distinguished. Requirements registered only with mapping are not counted as execution-confirmed; only requirements with matching input and runner and successful evidence are counted.
- Tests marked `:oracle: spec` include coverage in Clause 19, interconnect in Clause 23, and VPI system tasks in Clause 36. Neither Icarus 13.0 nor Verilator 5.052 matched the expected results, so these tests have no corroborating execution evidence.
