# Matching existing tests to requirements: passing 20% coverage (2026-10-23)

[日本語](existing-test-matching-20percent-20261023.ja.md)

This case study records work performed in kirimasim-tests. Numeric values, tool versions, and work status reflect the verification point documented in the main text; paths, commands, and CI assume the source configuration unless otherwise specified. See also [Required files and restoration layout](../../tools/README.md#working-directory-and-dependencies).

[Reference version tally](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/docs/behavior-coverage-summary.md) / [Matching ledger](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/docs/test-requirement-matching.md) / [Cumulative progress and findings](existing-test-matching-review-20261022.md)

Repeated reviews of existing tests produced this result: **Provisional design coverage reached 20.009741% (2,465 of 12,319 requirements). The target of exceeding 20% has been achieved.**. With the denominator fixed at 12,319, 2,464 requirements suffice to exceed 20%. The recorded value rounds to 20.01% at two decimal places. We also give six decimal places so readers can check the exact increase.

## Separate the metrics for 20% attainment

Organize the record of 2026-10-23 by requirement row mapping, execution verification, and test count

```mermaid
flowchart TD
  accTitle: Separate the metrics for 20% attainment
  accDescr: Organize the record of 2026-10-23 by requirement row mapping, execution verification, and test count
  R["Fixed registered requirement rows"] --> D["Mappings after reviewing observation points"] --> P["Provisional design coverage"]
  D --> E["Current input success evidence"] --> X["Provisional execution coverage"]
  T["At least one test mapped to a requirement"] --> C["Number of registered mapped tests"]
```

This table summarizes the record at that time. Updates to latest values and completion of semantic matching for all tests are not indicated.

| Metrics as of 2026-10-23 | Recorded values in the main text | Meaning |
| --- | --- | --- |
| Mapped requirement rows | 2,465 / 12,319 | Provisional design coverage of 20.009741% |
| Requirement rows with successful execution evidence | 1,292 rows | Distinct from the above mapped row count |
| Tests with registered requirement mappings | 1,386 tests | Not the total number of observations examined for each test |

## Summary

- Matched requirements: 1,242 at start → **2,465 (1,223 additional requirements)**
- Additional matching rationale: **1,296 items, 418 tests** Only the observations verified in each file are in scope
- Tests with one or more mappings: 1,030 → **1,386 tests**. Of the 3,938 tests, **2,552** remain unregistered.
- Provisional design coverage rose from 10.081987% to **20.009741% (2-digit display 20.01%)**.
- The count of requirements with evidence of a passing run against current inputs rose from 754 to **1,292 (538 requirements added)**.
- Provisional execution coverage rose from 6.120627% to **10.487864% (1,292/12,319, displayed 10.49%)**.
- Confirmed value: **Undetermined for both design and execution**. Denominator approval, semantic duplicate consolidation, and existing interpretation deferrals remain.
- Requirements with AND-set evidence rose from 55 to **126 requirements**. Partial successes from separate execution runs are not synthesized.
- Deferred ledger: 372 files, 504 items → **406 tests and 546 deferred decisions (42 new decisions)**.

The existing tests, expected outputs, C helpers, citation metadata, requirement definitions, and denominator remain unchanged.
The 10% completion of uncommitted work existing at the start is also retained. As in the previous review, the original tests were not rerun. The review checked that the inputs and runner used for the saved results still matched the current versions.
The responsible party is Codex (AI), and it has not been verified by an independent person. This is not the number of files reviewed in their entirety, nor the percentage of all input combinations attempted.

## The scope verified in this run

The review covered numeric and string literals, generated bufif strength tests, operators, VPI UDPs, value retrieval, array APIs and registration information, random distributions, PLAs, covergroups, randomize, display and input formats, SVA properties and sequences, clocking, checkers, assertion VPI, the coverage API, FSM recognition, SDF annotation, specify paths, timing checks, interfaces, DPI and Annex H types, array and context APIs, integral types, strings, classes and weak references, array and bit queries, the process API, enums and typedefs, soft constraints, UDPs, covergroup inheritance and cross selection, subroutine lifetimes, VCD, program termination and exit, config binding, sampled-value functions, assertion control, short-circuit and equality operators, VPI models for variables, nets, instances, scopes, expressions, atomic statements, processes, primitives and assertions, package initialization and std, external generate names, interface classes, string packing, SVA local variables, file positioning and binary fread, net truth tables, VPI handle creation and release, interfaces and modports, statement children, and observation of specify paths and timing checks.
Annex N's 19 return values and updated seeds were independently recomputed via LCG, IEEE float conversion, and each distribution transformation, including rounding, to verify matching. Statistical convergence of the distribution’s mean and spread is a separate requirement with no mapped test.

For example, bufif L/H compares not only %b x but also %v StL/PuH.
The SVA tests use specific end times and pass/fail queues to check truth at different times, the multiplicity of matches, simultaneous earliest matches for first_match, the requirement on every antecedent match for implication, and the existence condition for followed-by.
When a test observes only part of a compound row, map it to an individual requirement, require an AND set containing all necessary tests, or defer the mapping and record the reason.

## Additional observations and deferrals

- **M65: PLA output is a net.** `test_pla_sync_snapshot_versus_async_update` declare the output argument asynchronous as wire. 20.16 requires a variable lvalue, so it is deferred as a valid simulation case.
- The cases for **M66: escape content is not compared.** `test_lexical_strings` are primarily length comparisons, so errors with the same length after conversion in ASCII also pass. We do not treat newline/backslash/quote values as verified.
- **M67. No stimulus exercises a drive-strength conflict.** The case in `test_net_resolution_multi` described as a strong driver overriding another driver has no competing pull-strength driver.
- For **M68. The test does not observe the negative case for vacuity under not.** `test_nonvacuous_evaluation_forms`, the not can produce the same output even if always misclassified as nonvacuous. Excluded this inheritance rule's provisional mapping during audit.
- **M69: Insufficient at the time of set expression construction.** `test_cg_bins_with_set_expr` do not verify the non-visibility of within-covergroup names. The entire compound row for timing and visibility is deferred.
- **M70: Return value signedness unconfirmed.** `test_urandom_range_bounds` do not independently verify the function's unsigned type because they assign to int unsigned. Mapped only the individual rows for default/reverse.
- **M71: Description of 1step differs from the standard.** `test_clocking_input_step_skew` states after Observed/NBA, but the standard specifies the value at the immediately preceding time step. Since stimulus does not distinguish between the two methods, this explanation cannot serve as a basis for expected values.
- **M72: Fails to detect updates that are too early for off-event drive.** `test_clocking_drive_between_edges` states that the first read occurs after the next event. RHS capture is verifiable, but updates before the next event cannot be excluded.
- **M73: The cycle drive definition clause is not cited.** `test_clocking_output_skew_cycle_delay` does not cite section 14.16 of the provided version. Section 14.16.1 alone does not map to different requirements; existing inputs were retained.
- **M74: The bin set expression references the module's variable queue.** In `test_cg_bins_with_set_expr`, `bins picked[] = vals` conflicts with the restrictions in 19.5 on variables permitted in a covergroup expression. Legality must be clarified for using non-ref covergroup arguments and similar constructs.

- **M75: Only the acceptance of coverage types is verified.** `test_coverage_api_minimum_types` passes even with uncollected NOCOV because it permits anything other than ERROR. Evidence for the collection functionality of each type is deferred.
- **M76 passes the scope-sum and reset/stop checks even when all values are 0.** `test_coverage_scope_sums` and `test_coverage_reset_and_stop` do not require non-zero counterparts. Deferred registration of scope aggregation and control effect.
- **M77: Omit inspection when collection start fails.** Both `test_vpi_coverage_assertion` and `test_coverage_fsm_pragma_states` produce the expected output even when collection fails to start. Credit only the cases actually compared, such as the unconditional VPI maximum.
- Deferred control effect because **M78. The VPI control check also passes when every result is zero.** `test_vpi_coverage_control` and `test_vpi_coverage_instance_control` do not verify collection before reset/stop and always pass even with constant zero.

- **M79: Connect generic interface in ordered fashion.** `test_generic_interface_parameterized_instances` does not use the named port connection required by 25.3.3. Whatever value the width should have, the reviewers deferred mapping this as a valid use of the interface.
- **M80. The check verifies only that the status returned by the exported DPI task is nonzero.** `test_dpi_disable_import_task` checks only `!=0`, so it passes even if an implementation returns 2 or another nonzero value instead of the required 1. The disable state is observable, but the strict export status row is deferred.
- **M81. The test modifies a DPI input formal argument.** `test_dpi_input_inout_semantics` advance the input numeric values and pointers on the C side. Approval of the full input-protection requirement remains deferred until the review reconciles the prohibition on modifying a formal and the protection of the actual if it is modified (35.5.1.2) with the const provision in H.8.7.
- **M82. The test did not exercise the compound condition in the scope API requirement.** `test_dpi_context_scope` do not compare unknown-name, the return value of the previous scope itself, or return values when userdata is unregistered or an error occurs. Register the current scope and full name to be verified in practice; all conditions containing these are deferred.

- **M83: Incorrect expected value for the dimension count of scalar logic.** `test_array_multidim_query` expects `$dimensions(scalar_val)` to be 0, but it is 1 according to the simple bit vector definitions in 20.7 and 6.11.1. Do not use this entire file as a new basis for mapping; instead, register the size change of a correct alternative test.
- **M84: The basis for the tag encoding of a 3-member tagged union is unconfirmed.** The fixed tag encodings expected by `test_tagged_union_packed` are 00, 01 and 10. It remains unresolved whether a declaration-order encoding for an arbitrary number of members can be required from the minimum width and placement in 7.3.2 and the 0/1 in the 2-member diagram. Approval of this file is deferred; linkage between tags and payload was cross-checked using a pattern test independent of encoding.

For soft constraints, reviewers deferred the compound requirement covering handle declaration order and aliasing. For `disable soft`, they recorded two cases the tests had not exercised: the target name appears only in an enclosing condition, and a constraint is discarded even though no conflict exists. VCD is limited to the scope of comparing raw values with declared width, time, and section, and does not register uninspected header items or unstimulated types.

- **M85. The VPI check verifies only that the configuration name is nonempty.** `test_vpi_module_binding_properties` compare library/cell with concrete values, but config passes if non-empty. The requirement for `vpiConfig` to return the correct value is deferred.
- **M86: Errors in future values and action delays may cancel each other out.** `test_global_clocking_sampled_functions` have the same global clock and assertion clock, and compare the evaluation of future functions and delayed actions at a single queue time. The test cannot distinguish an implementation that substitutes a past value for a future value while also omitting the action delay. It therefore earns no individual credit for either the future value or the delay. A separate VPI test distinguishes the event time from the time its callback executes. Only that observed distinction was registered.
- **M87: The management side does not accept a negative API harness that ends normally.** `test_vpi_chk_error_callbacks` is a valid negative example that confirms the invalid API's NULL return value and error status, and the successful execution of a legal callback. The current validator accepts error requirements only for cases with `should_fail_because` and a regular expression for stderr, so it rejects entries in this format. No credit is given until the record format is explicitly extended and checked. The existing test inputs were left intact.
- **M88. The test did not exercise the full condition for a package export.** The positive outputs of `test_package_export_all` and `test_package_export_named_wildcard` alone cannot distinguish declaration identity across multiple re-export paths, export before import, or whether an unreferenced wildcard candidate is withheld from re-export. We deferred mapping to the full set of requirements, including these.

- **M89: Can pass even if bind is ignored.** `test_bind_assertion_basic` compares the DUT's ready but does not check for the existence of the bound instance or pass/cover counts. The basis for the bind operation requirement is deferred.
- The first decay of **M90: Does not execute cancellation of pending decay.** `test_trireg_charge_decay` expires at t30, and redrive is at t40. The condition for the comment about canceling by re-driving before expiration has not been stimulated. Only individual start and expiration requirements were registered.
- **M91: Distinguish X output and X input in generated net tests.** `test_gen_strength_tri0_16` inputs only the nine combinations of 0/1/Z. A change from a known opposing value to StX does not count toward the truth-table cell for an X-valued input driver. Each cell for a known logic value was also restricted to cases where the active drive strength at that instant matches the table’s strong-drive condition.
- **M92: The re-audit excluded relationship checks that establish only that a handle is non-NULL.** The reviewers withdrew four mappings concerning a class object, a nested pattern inside a tagged pattern, and the condition and body of a do-while loop. The tests did not check that the returned handles had the right type, value, and identity. Using the same criterion as M60, we excluded checks that would pass with an incorrect non-NULL handle as evidence of a one-to-one relationship.

- **M93: Compare only whether the constraint condition is non-NULL.** `test_vpi_constraint_items` do not verify the correct value or operator of the condition. Distinguish from observations of group types or iterator counts; the condition relation itself is deferred.
- **M94: The NULL of no resolver is not directly verified.** `test_vpi_nettype_declarations`'s `none` occurs even if the returned handle is non-NULL but its name is NULL. Evidence for `vpiWith == NULL` is deferred.
- **M95: enum last matches the maximum value.** `test_enum_first_last_num`'s 3/1/6 is non-monotonic, but last's 6 is also the numeric maximum. Cannot distinguish from an incorrect implementation that returns the maximum value for last.
- **M96: The count of callbacks alone does not prove pre-execution.** `test_vpi_statement_callbacks` named begin/while do not compare against execution before the first run of the block or side effects of the condition. We have registered separate requirements for other tests that compare side effects and time.
- **M97: There is no false counterpart for the string relational operator.** `test_string_compare` tests `<`, `<=`, `>`, and `>=` only with inputs that make them true. An implementation that always returns 1 therefore passes. The complete rule for each operator remains deferred.

We reconfirmed that M84’s tag encoding remains deferred and excluded three provisional mappings for width and layout in the same file from the final totals. For M92, the mapping instead uses a separate fixture to distinguish `c.v=7` from the default value of 0 on another object. The judgment of the original fixture that was deferred has not been changed.

## Final deferred matching audit

We rechecked the existing register of deferred items against every mapping added in this round. The 2,465 requirements cited above reflect two updates. The reviewers removed 20 provisional mappings covering 16 requirements whose pending issues remained open, then added 20 mappings covering 17 requirements using other existing tests. The interim tally of 2,464 requirements has not been finalized as-is.

- For string putc/getc, checking only a write at a valid index does not establish that out-of-range accesses or zero writes have no effect, or establish the type of the index formal argument.
- Comparing every element after an ordinary sort, then checking only the endpoints or first element of a sort using with, does not establish that all elements were ordered by the projected key for sort/rsort (M38).
- For property initialization, checking the default after new cannot establish the value before the constructor body ran. For methods, testing virtual dispatch alone cannot establish static binding of a nonvirtual method (M33).
- `test_std_package_access`: This file is not used as new evidence in this round due to an existing oracle issue where the success value of try_get is fixed to 1 (M04). The signature of self was verified in a separate thread-identifying fixture.
- For the VPI virtual initializer and interface parent, the test can print `none` when a handle is NULL or when a non-NULL handle has a NULL name. This output was excluded as evidence for a requirement that the returned handle itself be NULL.
- For VPI vector uses, counting objects by kind cannot rule out a different object of the same kind (M60). case-item relationships are excluded due to an existing issue where the helper performs an inappropriate Lhs query on a different statement (M64).

The overlap between remaining identical test and identical requirement deferrals is a task local lifetime override. The original test covers one direction, a static local in an automatic task. An AND set with a separate test of an automatic local in a static task covers both directions. The original decisions to defer mappings based on partial observations still stand.

The last additions checked out-of-range reads and writes of part-selects, indirect localparam dependencies, reinitialization of automatic locals, the return type of process::self, individual display-format conversions, newline handling in write versus display, and the return value of sformatf. The hexadecimal and octal grouping rules require an AND set containing both fixtures. The format mapping is an example of conversion behavior and does not mean that uppercase aliases or all input combinations were checked.

`coverage/test-matching-reviews.json` records the ID under review, the input hash, and the location of the stimulus for each decision.

## Preservation of denominators and evidence.

The denominator is 12,319 and the denominator identifier is `d9e94724b317c8668673f4f4883c4923bf94caad46d79ba7c79e1fd16302e6ac`.
The update preserved the requirement definitions, existing checks and AND sets, earlier deferral decisions, the source index, and the identifiers for the PDF and extracted text.
Do not exclude uncovered requirements containing 49 lines of interpretation deferral from the denominator.

## Verification

The review checked 74 management-tool tests, behavior coverage and document hashes, the mapping ledger, suite statistics, the catalog, citation depth (at least two tests), generated-test reproducibility, metadata lint, and `git diff --check`.
Comparison against the initial snapshot also verified that the requirement definitions, existing checks and AND sets, prior deferral decisions, existing history, fixed denominator, and source index were preserved.
This is not achieved by re-running the original SystemVerilog/C tests or by adding new tests.
