# Problems found when matching existing tests to requirements (2026-10-22, updated 2026-10-26)

[日本語](existing-test-matching-review-20261022.ja.md)

This case study records work performed in kirimasim-tests. Numeric values, tool versions, and work status reflect the verification point documented in the main text; paths, commands, and CI assume the source configuration unless otherwise specified. See also [Required files and restoration layout](../../tools/README.md#working-directory-and-dependencies).

The subject is the mapping between existing tests and the IEEE 1800-2023 requirement ledger.
This is not a report stating that semantic matching for all tests is complete.
Consult [Matching ledger for all tests](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/test-requirement-matching.md) together with [Measurement results of the reference version](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/behavior-coverage-summary.md).
The subsequent work results are in [Matching for unregistered tests (2026-10-25)](existing-test-matching-unregistered-20261025.md).

## Distinguish a test’s existence from evidence that it exercises a requirement

Before approving a mapping, verify that the stimulus, observations, and expected result can distinguish compliance from a violation. A test name or citation alone is insufficient.

```mermaid
flowchart TD
  accTitle: Distinguish a test’s existence from evidence that it exercises a requirement
  accDescr: Before approving a mapping, verify that the stimulus, observations, and expected result can distinguish compliance from a violation. A test name or citation alone is insufficient.
  T["Existing tests and citation sections"] --> C["Identify candidate test-to-requirement mappings"] --> R["Review stimulus, observations, and pass criteria"]
  R --> A["Approve only the observations that directly exercise the requirement"]
  R --> H["Point out insufficient observations and doubts about expected values"]
  A --> E["Cross-check input hash and execution evidence"]
```

The figure illustrates how to read the review organized in the main text. The numerical values for each date and commit are to be read as the verification scope at that point in time.

| Stage | What to check | Items to distinguish |
| --- | --- | --- |
| Registration of candidates | Verify the existence of cited clauses and files | Reviewers have yet to confirm that the test exercises the requirement |
| Mapping of observations | Verify specific stimuli, observations, and assertions | The entire test may still need review |
| Run results | Accept evidence from a successful run using the current inputs | A recorded design-level mapping alone does not establish that the test ran |

## Current achievement point

- For all 3,938 items, registered the cross-check ledger with unapproved candidates based on cited clauses and input hashes
- Registered test cases increased from 55 to 1,386, and mapped requirement rows increased from 114 to 2,465
  The count of tests with one or more mapped observations does not mean all 1,386 observations and requirements have been thoroughly reviewed
- We manage 2,552 unregistered items as open issues. Semantic matching for all items remains incomplete.
- We utilized execution results from all 3,912 saved runs of Icarus 13.0/Verilator 5.052 and separate execution results for added and modified tests.
  Partial executions are not treated as a single batch re-execution of all 3,938 items.
  Known mismatches are not included as successes. Refer to the linked summary and execution evidence for the count of successes.
- For registered rows, provisional design coverage is 20.009741% (2,465/12,319) and execution coverage is 10.49% (1,292/12,319).
  The definitive values remain undetermined.
  Measurement Rule 3 allows multiple tests to cover different parts of one requirement. The history records the rule revision and denominator identifier.
- The stimulus, expected values, and requirement definitions for existing tests have not been changed. Only the `:lrm:` references for the previous 7, the 4 during subroutine matching, and the 7 during associative array matching were concretized and corrected, then re-executed after the update.
  This cross-check left the stimulus, expected values, and verdict issues described from M01 onward unchanged.

## Latest continuation results (2026-10-26, at the time of taking in `0da4f2fc`)
On 2026-10-25 and 2026-10-26, the reviewers verified and incorporated all remaining ranges that had been awaiting verification.
- Reviewers accepted 397 of 402 proposed mappings in p01, p05, p07, and p12, 461 of 473 in p09, p10, p13, and p15, and 507 of 513 in the annex and gap reviews (a01–a05, g05, g08, g09, h01, and h02).
- Tests: added new tests that passed verification (256, 188, 176). Tests deemed defective during verification were either fixed (omitting input ports for `var`, error line numbers, `:oracle:` notation, etc.) or removed if erroneous in meaning.
- Independent review approved 18 new tests for requirements in K.2, I.3, and N.2, plus 30 for assertion control, coverage, checkers, and IEEE 1364 VPI. For Annex A syntax, 517 proposed mappings yielded 369 accepted mappings and 93 tests.
- `:oracle:`: Among tests based solely on the standard, `iverilog@13.0` was recorded for 277 tests where Icarus 13.0 reproduced the expected output and diagnostics, and they were re-executed.
- Existing test matching: Candidate tests were independently reviewed across 12 scopes, 341 requirements were mapped, and 1,392 items that observe only part of the requirements were recorded as deferred.

The tally is 9,585 requirements (77.80664%) and 5,424 successful evidence requirements (44.029548%), exceeding the 75% target. The main text (chapters 1–40) alone accounts for 77.46%.

## Continuation results from 2026-10-24
In [Second run of new tests for uncovered requirements](gap-tests-2-20261024.md), resumed creation of the 8 intervals that were interrupted and incorporated matching proposals for 933 new tests that completed independent verification.
The tally is 7,341 requirements (59.590876%), with 4,135 requirements (33.566036%) having successful evidence. Coverage of the main text alone (Clauses 1–40) is 62.57%.
Review rejected 102 of 1,030 proposed mappings and found 26 defective tests among the 962 new tests.
As new types of defects, there were examples where comments placed on the same line as `` `line `` repeatedly violated 22.12, and examples where virtual interfaces were made into input ports of typeless.

This is the result from 2026-10-24 prior to this one.
In [New tests for uncovered requirements](gap-tests-20261024.md), incorporated matching proposals for 594 new tests across 13 intervals that completed independent verification.
The mappings reached 6,430 requirements (52.195795%), exceeding the 50% target. Passing execution evidence covered 3,734 requirements (30.310902%). With only the main text (Chapters 1–40), the figure is 53.47%.
Review rejected 166 of 2,215 proposed mappings and found 30 defective tests among the 624 new tests.
One imported test, since fixed, and seven existing tests, still unfixed, declared a two-state input port without an explicit port kind (`input int`). Under 23.2.2.3 and 6.7.1 it defaults to a net, making this declaration illegal.

This is the result from 2026-10-24 prior to this one.
In [Review of the requirement extraction ledger](requirement-extraction.md), the reserved-word rows were reclassified as illegal cases and 27 interpretation issues were resolved.
The subsequent [Generating tests for illegal uses of reserved words](keyword-tests-20261024.md) added mappings between 496 generated tests and 497 requirements. This brought the totals to 4,386 mapped requirements (35.603539%) and 2,893 requirements with passing evidence (23.484049%). The main text (chapters 1–40) alone accounts for 31.92%.

## Continuation results as of 2026-10-23
In [Adding and mapping annex-header and VPI tests](header-vpi-tests-and-matching-20261023.md), we incorporated the portion completed for independent verification.
The tally is 3,889 requirements (31.569121%) and 2,396 successful evidence requirements (19.449631%). The update added 24 tests of the C headers in Annexes I/K/L/M (1,081 requirements), 24 new Clause 37 VPI tests (193 requirements), mappings from existing tests to 150 requirements, and 32 deferral decisions (M98–M129).
Most newly covered rows are constants from the annexes. For the main text alone (Clauses 1–40), coverage is 29.30% (2,779/9,486). The review had not yet reached its 50% target. Unverified mappings were left out.

The following is a record from the point of reaching 20% previously.
[20% exceedance matching results](existing-test-matching-20percent-20261023.md) achieved this time's target.
The tally is 2,465 requirements (20.009741%), 1,292 successful evidence requirements (10.487864%). All tests' semantic matching remains incomplete.
The reviewers added 1,296 pieces of evidence from 418 tests while retaining the requirement definitions, denominator, and existing inputs. The review added findings M65–M97 and recorded 42 decisions to defer a mapping. This is the result of excluding 20 provisional mappings inconsistent with existing deferrals in the final audit and replacing them with 20 from a separate fixture.

In the preceding [VPI mappings and the 10% milestone](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/existing-test-matching-vpi-20261023.md), 55 tests supplied 442 pieces of mapping evidence. The number of mapped requirement rows increased from 810 to 1,242 (+432).
Provisional design coverage reached 10.081987%, exceeding the 10% target. Execution verification was 754 lines, 6.12%.
The record covers M59–M64, 39 decisions for individual ranges, and 5 pieces of AND-set evidence. Existing inputs and requirement definitions are retained.
The review compared the recorded hashes of the test inputs and runner with the current versions. It did not rerun the original tests.
The preceding [Compiler directive review results](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/existing-test-matching-preprocessor-20261023.md) added 32 tests, 18 requirement rows, and 85 pieces of mapping evidence. The record includes M52–M58, 5 sets of evidence, and 41 decisions for individual ranges.
Without changing existing stimulus, expected values, or metadata, cross-checked the current input hash against stored execution evidence.
All 18 new requirement rows have success evidence. This is not a re-run of all original tests or an addition of new tests.
In the preceding [Test additions for missing observations in associative arrays](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/associative-gap-tests-20261023.md), findings M45–M50 led to 15 new tests and 28 pieces of mapping evidence covering 24 requirement rows.
With seeds 1 and 73 on Verilator 5.052, eight tests matched and seven showed known differences. All 15 showed known differences on Icarus 13.0.
The number of verified requirement rows increased by 12. Only the measured results of the updated inputs are adopted.
The preceding [Review results of associative arrays](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/existing-test-matching-associative-arrays-20261023.md) added 35 tests, 22 requirement rows, and 74 pieces of mapping evidence. The record includes M44–M51, 12 pieces of evidence for sets of cases, citation corrections in seven tests, and 40 test reruns.
The preceding [Review results of array methods](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/existing-test-matching-array-methods-20261023.md) added 35 tests, 21 requirement rows, and 119 pieces of mapping evidence. Recorded M36–M43 and deferred reasons, along with 8 pieces of collective evidence.
The preceding [Review results of class constructor methods](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/existing-test-matching-classes-20261023.md) added 45 tests, 27 requirement rows, and 92 pieces of mapping evidence. Recorded M29–M35 with deferred reasons and 3 sets of collective evidence.
The preceding [Review results for control statements and loops](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/existing-test-matching-control-flow-20261023.md) mapped 51 tests to 26 requirement rows. Recorded M23–M28 with collective evidence, execution evidence, and deferred reasons.
In the preceding [Added tests for missing observations](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/expression-gap-tests-20261023.md), findings M18–M22 led to 11 new tests and mappings for 29 requirement rows. The tests were run with the updated inputs.
Matching for the preceding expression, width, signedness, and arithmetic added matching for 29 tests and 42 requirement rows.
[Results of the expression and arithmetic review](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/existing-test-matching-expressions-20261023.md) records M18–M22, collective evidence for exponentiation, the reasons candidates were rejected, and execution evidence.
See [Results of the subroutine review](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/existing-test-matching-subroutines-20261023.md) for the preceding 42 tests and 27 requirement rows, and [Results of the assignment system review](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/existing-test-matching-review-20261023.md) for the earlier 43 tests and 41 requirement rows.
In the matching portion, existing inputs and expected values are not changed; added portions are recorded as new tests.
Requirement definitions have not been changed. The following progress notes and findings are current as of 2026-10-22.

## Continuation of the previous cross-check and inspection (as of commit 0e9cc29)

The review expanded from 410 tests and 386 rows to 597 tests and 493 rows. The additions covered strings, dynamic arrays, queues, enumerations, conversions, illegal type and class constraints, and generated tests for x/z propagation, shifts, and reductions.
The increase over the previous review was 187 tests and 107 requirement rows. The definitions and pass criteria for all 12,319 lines of requirements remain unchanged.

[Recorded in the review judgment ledger](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/coverage/test-matching-reviews.json) records 32 range-specific decisions to defer mappings involving 31 tests.
Partial observations, expectation/diagnosis issues, concretization of citations, and organization of compound requirements are distinguished.
The checker compares input hashes and supporting text to identify decisions that are out of date.
This figure does not count fully reviewed files and does not contribute to the coverage numerator.

The following seven cases were re-executed on both simulators while preserving stimulus and expected outputs, with citations concretized.
Every file passed in at least one simulator. Known mismatches and unsupported cases received no pass credit.

- `ch15/test_semaphore_multiple.sv`: 15.3.1–15.3.4.
- `ch6/test_enum_method_edge.sv`: individual sections for next/prev/num/name.
- `ch6/test_enum_methods_navigation.sv`: individual sections for enumeration navigation and name.
- `ch6/test_enum_methods_name_num.sv`: 6.19.5.5–6.19.5.6.
- `ch6/test_enum_explicit_cast_and_failed_dynamic_cast.sv`: 6.24.2.
- `ch7/test_dynamic_array_edge_cases.sv`: 7.5.1–7.5.3.
- `ch7/test_dynamic_array_corner.sv`: 7.5.1.

The citations changed after the full suite ran. The reviewers reran the seven tests and saved the results in `citation-refinement-icarus.json` and `citation-refinement-verilator.json`. Runs with the old input hashes received no credit.
The full-suite snapshot has neither been overwritten by a partial run nor reconstructed from partial runs.
The requirement for compound evidence is currently 7 rows, adopting only groups where all executions succeed.

We ran the management tool's 74 tests, checked the consistency of the generated artifacts, verified the hashes of the standards documents, and checked that the evidence for each mapping was current.
We have also mechanically verified that there are no differences from the original stimulus and expected values.

## Continuation for 2026-10-22: process, event, and termination handling.

Increased from 597 tests and 493 rows to 637 tests and 533 rows (increment of 40 tests and 40 rows).
There are 65 new pieces of mapping evidence. The review focused on Clause 9 event expressions, iff, fork start and termination, wait fork, disable, process states, always_comb sensitivity, and paths to final execution.
The checks also covered #0 processing under 4.4.2.3, implicit termination in a Clause 35 DPI test, and a Clause 36 VPI end-of-simulation callback.
For DPI and VPI tests, reviewers also read the associated C files to verify the calls actually made and the output produced.

The test inputs for this run remain unchanged. Matching the input hashes and passing results from the existing full-suite run increased the number of requirement rows with verified executions from 448 to 483.
Of the additional 40 lines, 5 lines lack evidence of execution success and are design mappings only.
The counts retain known differences and unsupported cases as such. They rely on existing evidence and do not claim a new simulator run.
The requirement definitions and acceptance criteria for all 12,319 rows are unchanged, as is the denominator identifier.

The new collective evidence covers five requirements. They concern disable fork for direct children and for descendants whose intermediate parent has exited, continuation after a named block or task, termination of nested tasks and fork descendants, execution of final on explicit and implicit termination, and wait when its condition is already true or becomes true later.
The collective evidence requirements now total 12 lines. Success of a single partial test does not constitute overall success.

There are now 56 reasons for deferral across 53 tests. This round added 24 reasons across 22 tests.
This figure counts decisions within the stated scope. It does not count files reviewed in full.
M07 and M08 now indicate new coverage gaps.
Other open cases retain explicit reasons for deferral. These include await exercised only on normal termination, kill without descendants, begin/end with no timing observation, and sensitivity tests that lack a citation to the specific subsection.

We ran the management tool's 74 tests and checked the consistency of the requirement mappings, standards document hashes, generated artifacts, and metadata.

## M01: Normal-case test passing a numeric literal to $isunbounded.

Target: [test_system_isunbounded.sv](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch20/test_system_isunbounded.sv).

`$isunbounded(100)` requires a return value of zero as the expected normal result.
The text of 20.6.3 and Syntax 20-8 (physical page 631 of the supplied PDF) restrict the argument to a parameter name.
Therefore, the current expectation that implementations rejecting this call are non-compliant is inappropriate.
Acceptance by existing simulators alone does not establish that the stimulus conforms to the standard.

For normal cases, declare `localparam int FINITE = 100` and pass the name.
To verify rejection when passing literals, separate from normal cases and treat as error cases.
The current file is not approved as a mapping for 20.6.3. The test body and expectations have not been changed.

## M02: Declaration and name alone do not constitute verification of that function.

For example, [test_macro_concat.sv](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch22/test_macro_concat.sv) defines double-backtick token concatenation in `MAKE_NAME(base)` but never invokes the macro.
The test observes the result of `STRINGIFY`, a declaration macro, and nested numeric macros. Defining the name-concatenation macro alone cannot count toward verification of `MACRO-TOKEN-DELIMITER`.

[test_macro_advanced.sv](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch22/test_macro_advanced.sv) likewise defines `STRINGIFY` and `CONCAT` without exercising them.
The test must invoke the macros and check that the constructed identifier can be accessed or that the expanded string has the expected value.
In this registration, no additional mappings based on these unused definitions have been added.

## M03: Rows that cannot be approved as-is due to compound requirements and the distinction between normal and illegal cases

This is not an indication of missing tests, but remaining items for splitting and organizing on the requirement ledger side.
For example, `SV2023-22.8-EXTRACT-NETTYPE-DEFAULT-NONE` combines the default implicit wire with the prohibition on undeclared nets under `default_nettype none` in one row.
Because of `kind: error`, a positive test that observes the implicit wire is insufficient to register a mapping for this whole row.

[test_resetall_default_nettype.sv](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch22/test_resetall_default_nettype.sv) observes that, after reset, an implicitly declared net behaves as a one-bit wire.
To preserve what the tests actually demonstrate, split valid and illegal cases into independent requirements and map each one separately.
Since splitting involves changes to the source, denominator, and baseline, we have not relaxed the requirement or excluded it from the denominator in this cross-check.

[test_semaphore_blocking_keys.sv](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch15/test_semaphore_blocking_keys.sv) starts with two keys and observes that two can be acquired after `put(3)`. That observation establishes neither a capacity above the initial count nor exactly one key remaining after the acquisition.
If the implementation truncates to two keys or consumes too many, the subsequent request for two keys fails in either case.
The observed wait and release behavior is worth testing. It does not cover the whole requirement for preserving the remaining count or supporting unbounded capacity.

## M04: Expectation limiting the success of semaphore.try_get to exactly one.

The review concerns [test_std_package_access.sv](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch26/test_std_package_access.sv) and its [expected output](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch26/test_std_package_access.expected).

It prints `s1.try_get()` directly and expects `semaphore: 1, std::semaphore: 0`. Section 15.3.4 (physical pages 374–375 of the supplied PDF) defines the return value on success as a positive integer. It need not be exactly 1.
For example, an implementation that returns 2 on success complies with the standard, but the current test will show a mismatch.

Normalize the success determination to `s1.try_get() > 0` and inspect the failure side for 0.
The file observes references to and hiding of names from the standard package. Its current expected result still prevents approval of the mapping.
The test body and expectations have not been changed.

## M05: Expectation output limiting the non-zero result of string.compare to exactly -1

The review concerns [test_string_methods_extended.sv](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch6/test_string_methods_extended.sv) and its [expected output](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch6/test_string_methods_extended.expected).

`"abc"` and `"abd"` comparison results are displayed as-is, and `Test 7 PASS: compare=-1` is required.
Standard 6.16.6 specifies negative, zero, and positive based on magnitude relationships, without fixing the absolute value of non-zero results.
For example, a compliant implementation returning -2 would fail under the current expectation output.
The test itself checks `!= 0`, so even a positive result passes despite indicating the wrong ordering.

Change the test’s internal check to `< 0` and report only the sign of the comparison in the success output.
The file’s other string operations are also worth testing, but the current expected results prevent approval of its requirement mappings. The test body and expectations have not been changed.

## M06. Matching the line number in a negative test does not establish that the tool detected the intended violation

Examples include [test_illegal_interconnect_data_type.sv](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch6/test_illegal_interconnect_data_type.sv) and [test_illegal_ref_in_static_function.sv](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch13/test_illegal_ref_in_static_function.sv).

The current illegal-design runner can report `pass` whenever an error line matches `expected_stderr_regex`.
On inspection, the first test produced a syntax error in Icarus 13.0. Verilator 5.052 reported `Unsupported: interconnect` and a syntax error. For the second test, Icarus reported `Reference ports not supported yet` and rejected a non-input argument to a function. Neither diagnostic establishes that the prohibition on ref arguments with static lifetime was detected. Verilator accepts the latter.

The stimulus exercises the intended violation. The runner’s `pass` alone cannot distinguish rejection of unsupported syntax from detection of that violation. Check that a valid use of the same feature is accepted and that the reported diagnostic identifies the intended violation.
In both files, `oracle` contains only `spec`. The behavior-coverage calculation therefore does not treat either file as having an approved negative-test oracle for a pinned simulator version, and excludes the incidental `pass` from execution coverage.
We also recorded the reason for deferral in the review judgment ledger.

## M07: A scenario prints PASS without observing the behavior it is meant to check

Tests 5–7 in [test_edge_detection.sv](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch9/test_edge_detection.sv) drive rising and falling edges on sig and change rst_n, then print a fixed PASS message.
The monitor watches only clk. It has no event detectors for sig or rst_n and does not check their event counts.
The expected output for these three scenarios matches even if the target edge is completely unprocessed.
We must prepare monitoring for each target signal and verify both detection counts and non-detection for each stimulus.

In [test_disable_stmt_edge_cases.sv](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch9/test_disable_stmt_edge_cases.sv), `accum_block` likewise skips the check of the local sum, assigns 10 to a different count after the block, and prints `[PASS] Disable with accum`. This output stays the same even when sum reaches 55.
inspect the final value of sum directly Other scenarios with value checks, including preserve_block, are mapped as collective evidence.

[test_task_disable_2.sv](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch9/test_task_disable_2.sv) uses inputs for which found, row, and col retain the same values even if the search continues instead of stopping early. The test passes only 50 to conditional_process. It never drives a negative value or a value above 100, which would enter the disable path.
After mid-stop, counters that should not change, duplicate target values, and inputs entering branches are required.
Observations of return within this file are not used as evidence for disable.

## M08: Even if delay is executed, the delay duration and the evaluation time of the right-hand side are not inspected.

[test_timing_edge_cases.sv](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch9/test_timing_edge_cases.sv) checks the result of assigning a constant after `#(delay_val)` or `data = #5 8'hAA`. It does not sample immediately before and after the target delay or from a separate process during the wait.
Even an incorrect implementation that ignores the delay at this assignment site may produce the same PASS output.
Furthermore, since the right-hand side is a constant, the rule for preserving pre-wait values cannot be verified.

To verify the preservation of the right-hand side by checking elapsed time and states before and after updates, the right-hand side must be changed during the wait.
Existing test [test_assign_delay_edge_cases.sv](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch9/test_assign_delay_edge_cases.sv) checks elapsed time, and [test_intra_assignment_repeat_nonblocking.sv](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch9/test_intra_assignment_repeat_nonblocking.sv) observes the update value and time after the right-hand side and repeat count change. These observations were registered separately as valid evidence.
A negative repeat example of the latter is not included in the evidence for the entire set of boundary requirements covering 0, x, and z.

## Registration criteria

For generated tests, the review compares each output file with the source expression or table. Only requirements with verified input states, observation points, and expected values are registered.
The review grants no automatic credit for unexercised truth-table cells, cases insensitive to signedness, or types, widths, and error conditions that successful compilation alone cannot verify.
`coverage/behaviors.json` records the evidence for each mapping, the input SHA-256, the reviewer, and the review date.
Cross-checking is performed by AI and does not signify independent confirmation by a person.

Three tests were combined in `check_groups` for package imports in module, interface, and program headers.
Require all three tests to pass in the same run before recording a pass for the requirement.
