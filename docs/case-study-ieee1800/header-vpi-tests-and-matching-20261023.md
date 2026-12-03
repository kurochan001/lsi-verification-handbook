# Adding annex-header and VPI tests and mapping existing tests (2026-10-23)

[日本語](header-vpi-tests-and-matching-20261023.ja.md)

This case study records work performed in kirimasim-tests. Numeric values, tool versions, and work status reflect the verification point documented in the main text; paths, commands, and CI assume the source configuration unless otherwise specified. See also [Required files and restoration layout](../../tools/README.md#working-directory-and-dependencies).

[Reference version tally](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/docs/behavior-coverage-summary.md) / [Matching ledger](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/docs/test-requirement-matching.md) / [Cumulative progress and findings](existing-test-matching-review-20261022.md) / [Differences between simulator behavior and the standard](simulator-differences.md)

After exceeding 20%, continued work targeting 50% was interrupted midway.
The register includes only the portion of this work that completed independent verification.
New tests and proposed mappings that still await verification were excluded.

## Summary

| Item | Before | After |
| --- | ---: | ---: |
| Requirements mapped to tests (provisional design coverage) | 2,465 (20.009741%) | **3,889 (31.569121%)** |
| Requirements with passing evidence for the current inputs (provisional execution coverage) | 1,292 (10.487864%) | **2,396 (19.449631%)** |
| Mapped requirements in the main text (Chapters 1–40, 9,486 lines) | 2,430 (25.62%) | 2,779 (29.30%) |
| Requirements with AND-set evidence | 126 | 147 |
| Deferred judgment (test count, judgment count) | 406 items, 546 cases | 433 items, 578 cases |
| Test count | 3,938 | 3,986 |
| Tests mapped to a requirement | 1,386 | 1,539 |

- Reviewers added 1,465 pieces of mapping evidence and increased the count of mapped requirements by 1,424.
- **Most of the increase came from the C headers specified in the annexes.** In K.2 and M.2, one constant is registered as one requirement row, resulting in 855 rows consisting solely of constants.
  Provisional values count all registered rows with the same weight, so values based on the main text only are also listed.
- Confirmed values (for both design and execution) remain unconfirmed. The denominator still needs approval, semantically duplicate entries need review, and some interpretations remain unresolved.
- The responsible party is AI (Claude Opus 5.5). A verification agent different from the author checked for errors or verification omissions, but this is not confirmation by an independent person.

## Breakdown

### 1. New tests for the C headers defined in the annexes (24 tests, 1,081 requirements)

| Test | Description | Requirement |
| --- | --- | ---: |
| `ch36/test_vpi_user_h_*_constants` (5 tests) | Values of the 456 constants in vpi_user.h (K.2) | 456 |
| `ch36/test_sv_vpi_user_h_*_constants` (6 tests) | Values of the 399 constants in sv_vpi_user.h (M.2) and the shared value of vpiCoverMax and vpiCoveredMax | 400 |
| `ch36/test_vpi_user_h_routine_declarations` | Types of 41 routine declarations in K.2 | 41 |
| `ch36/test_vpi_user_h_type_declarations`, `test_vpi_user_h_type_guards` | PLI types, vpiHandle, structure field types and order, typedef names, unions, and include guards | 10 |
| `ch36/test_sv_vpi_user_h_declarations` | Structures and callback types in M.2, vpi_register_assertion_cb, include guards, and inclusion of vpi_user.h | 5 |
| `ch35/test_svdpi_h_declarations`, `test_svdpi_h_after_vpi_user_h`, `test_svdpi_h_sv_mask` | The 66 routine declarations, types, macros, include guards, and svDpiVersion in svdpi.h (I.2/I.3 and H.10.1.2) | 78 |
| `ch36/test_vpi_compatibility_h_*` (6 tests) | Version-specific name mappings in vpi_compatibility.h (L.2), version selection in 36.12.2.1, and the include location in K.2 | 91 |

Verification method:

- Constant values were derived from `#define` in the standard text and set as expected outputs. Simulator output was not used.
  The reviewer also independently extracted the values in three ways from the text and the PDF and compared the results.
- Print each constant inside `#ifdef` so that an undefined constant produces no output line. The values appear in the initializer for `enum`. Compilation fails unless they are integral constant expressions. Division by zero stops compilation even outside the range of int.
  For each of 855 constants, reviewers tried eight mutations: add 1, use a floating-point definition, add or subtract 2^32, add a u suffix, substitute a string, define the name as empty, and leave it undefined. Among the 27,360 clang/gcc C/C++ builds, zero matched the expected output.
- Unevaluated expressions in C11 (`_Generic`) and C++ (`decltype`) check that the declaration types match the types specified by the standard exactly. Therefore, linking is not required even for routines not implemented by the simulator.
  We confirmed that misaligning one of the return type, argument type, pointer level, const, or presence of variadic arguments results in the corresponding line being zero.
- The compatibility tests matched the expected output in both C and C++ using vpi_compatibility.h and vpi_user.h reconstructed from the standard.
- Verification was performed three times. In the first review, every constant test was rejected because the `(int)` cast could hide a floating-point definition. The second attempt was again rejected in its entirety because values outside the int range were truncated. Both have been corrected in the tests.
  The tests have been corrected following feedback regarding the function of the guard, the fact that it is a union, the `SV_MASK` expression, and the location of the include.
- The following rows were deferred for mapping. All of these include conditions that cannot be observed based on header declarations alone.
  - Rows specifying rules of use or the meaning of values include DELAY-FIELD, the VALUE and ARRAY members, STEP-STRUCT, TIME, VECTOR, STRENGTH, SYSTF, and L.1 INCLUSION.
  - SIZE-TYPES, which includes a Windows-specific branch.
  - I.3 SCALARS checked the values only through `#if`. The test has been corrected and has yet to be rerun.
  - I.3 UNSIGNED depends on compiler behavior because the operation at N=32 is undefined.
  - Includes conditions that cannot be observed. I.3 MASK
- Simulator results:
  - All 17 tests matched on Verilator 5.052 with both seed 1 and seed 73.
  - The Icarus Verilog 13.0 header provides only a subset of the constants and declarations, so none of these checks match.
  - Since six compatibility tests and `test_svdpi_h_sv_mask` do not match either simulator, we use only `:oracle: spec`.

### 2. New tests for the Clause 37 VPI object model (24 tests, 193 requirements)

- This test traverses relationships and detailed rules for objects such as instance, scope, block, net, port, and ref obj using a C helper to compare values.
- The creation owner wrote 26 tests, and a separate verification owner reviewed all tests and all matching proposals. 24 tests passed, 195 matching proposals were adopted, and 36 were rejected.
  The reviewers excluded two defective tests (`test_vpi_io_decl_relations_props` and `test_vpi_nettype_net_select_kind`) because part of each expected result could not be derived from the standard.
- For 23 tests the only annotation is `:oracle: spec`. Icarus 13.0 lacks required header constants and cannot compile the C helper. Verilator 5.052 cannot invoke the system tasks registered through VPI.
  The C helper was verified to compile without warnings in C and with only string literal conversion warnings in C++ against the 1800-2023 standard header.
  `test_vpi_def_line_directive` matches Icarus 13.0.

### 3. Matching of existing tests (150 requirements)

- Reviewers compared unmapped requirements in nine batches with existing tests that cited them. The batches covered 3.12.1–6.3.1, 6.16.1–15.5.4, 20.4.2–21.3.1, 24.3–28.5, and 37.10–37.16.
- One AI agent proposed mappings and a second verified them. They accepted 166 proposals and rejected 91. The number of requirements addressed using only existing tests is 150.
- The main reasons for the low adoption rate are the following three points.
  - No existing test exists to stimulate the conditions of the requirement.
  - Observation covers only one side of type, signedness, or boundary.
  - The cited section is insufficient, making the item ineligible for matching (many examples could have been addressed by adding citations, but test inputs would change and execution evidence would become outdated, so this was deferred for this round).

## Additional observations and deferred items (M98–M129).

| ID | Test | Category | Key Points |
| --- | --- | --- | --- |
| M98 | `ch11/test_real_operand_result_types` | Expected result | real/shortreal are not bit-stream types, and 20.6.2 does not specify the `$bits` of that expression.  |
| M99 | `ch37/test_vpi_nettype_declarations` | Citation | The diagram in 37.10 uses the tag vpiNetTypedef, which Annex M does not define.  |
| M100 | `ch20/test_pla_sync_snapshot_versus_async_update` | Expected result | The PLA output argument uses a net. 20.16 requires a variable.  |
| M101 | `ch14/test_clocking_output_skew_cycle_delay` | Citation | Observations are made of immediate and next-cycle drives, but 14.16 is not cited.  |
| M102 | `ch8/test_illegal_final_class_extended` | Expected result | The stderr check matches only the file and line number, so it cannot distinguish the intended diagnostic from an error caused by lack of `:final` support.  |
| M103 | `ch8/test_super_new_default` | Partial observation | All base arguments are positional input arguments of type int. The tests cover only some of the conditions for expanding defaults.  |
| M104 | `ch8/test_class_typed_param` | Partial observation | The test neither constructs nor compares specializations that use a class type as the type argument.  |
| M105 | `ch7/test_queue_edge_cases` | Partial observation | Writes that exceed the limit of a bounded queue are not performed.  |
| M106 | `ch11/test_let_nested` | Compound requirement | Substitution and parenthesization are observed, but validation of legality after expansion requires an invalid case.  |
| M107 | `ch39/test_vpi_assertion_system_task_control` | Expected result | Callback with arguments for `$assertkill` does not match Table 20-8.  |
| M108 | `ch20/test_assertcontrol` | Partial observation | The same output is produced even if Unlock is implemented as a no-op.  |
| M109 | `ch21/test_monitor_end_of_step` | Partial observation | The observation does not establish whether output always appears when execution resumes.  |
| M110 | `ch11/test_shortreal_result_and_condition_types` | Expected result | Like M98, the `$bits` for shortreal/real expressions is unspecified by the standard.  |
| M111 | `ch4/test_reactive_region_set_order` | Expected result | The expected line order contradicts the reference algorithm in 4.5 (executing Re-NBA updates in the Reactive region).  |
| M112 | `ch4/test_pli_phase_chain_after_nba_and_end_write` | Expected result | cbReadWriteSynch may be either Pre-NBA or Post-NBA, yet it assumes Post-NBA.  |
| M113 | `ch5/test_attrib_module` | Partial observation | The value of the attribute has never been read.  |
| M114 | `ch6/test_untyped_parameter_width_from_override` | Partial observation | The test does not exercise an override using a real value or the case where the LSB is 0.  |
| M115 | As above | Expected result | The test fixes the width of the unsized literal 1 at 32 bits. The standard specifies a minimum of 32 bits.  |
| M116 | `ch6/test_dollar_parameter_unbounded` | Partial observation | Values contained in `[$:6]` are not tested.  |
| M117 | `ch6/test_illegal_automatic_variable_nonblocking` | Compound requirement | Only for automatic variables, not for dynamic array elements.  |
| M118 | `ch6/test_illegal_dynamic_array_element_continuous` | Compound requirement | Only for dynamic array elements, not for automatic variables.  |
| M119 | `ch10/test_comb_strength_multi` | Partial observation | A faulty implementation that interprets highz0 as a different strength gives the same result.  |
| M120–M123 | `ch14/test_illegal_clocking_*` (outside the compilation unit, package, function, task) | Expected result | Because `clk` is undeclared, the expected line error also appears as an undeclared identifier diagnostic.  |
| M124 | `ch15/test_semaphore_edge` | Citation | The failure of try_get is directly observed, but the reference section does not match.  |
| M125 | `ch15/test_mailbox_typeless_try_type_check` | Citation | Dynamic type checking of a typeless mailbox is observed, but the reference section does not match.  |
| M126 | `ch14/test_clocking_input_with_expression` | Citation | The test observes the value sampled one time step before the clock edge, supplying the observation missing in M71, but cites the wrong clause.  |
| M127–M129 | `ch28/test_primitives_multi_input`, `test_gate_primitives`, `test_gate_primitives_2` | Expected result | A variable is connected to the gate's output port. The syntax in 28.3 requires a net_lvalue.  |

The categories are expected-value issues (`oracle_issue`), partial observations (`partial_observation`), compound requirements (`compound_requirement`), and citations (`citation_refinement`).
The inputs and expected values of these tests have not been changed in this task.

## Run evidence

Results for the 48 new tests were saved separately for the following three runs. The results of all cases have not been overwritten.

- `coverage/results/header-vpi-tests-20261023-icarus13.json`: Icarus Verilog 13.0 (v13_0-dirty). 1 pass, 47 known.
- `coverage/results/header-vpi-tests-20261023-verilator-seed1.json`: Verilator 5.052 (seed 1). 17 pass, 31 known.
- `coverage/results/header-vpi-tests-20261023-verilator-seed73.json`: Verilator 5.052 (seed 73). 17 pass, 31 known.

`known` is not counted as a success. Existing tests matched during cross-checking verify that the input hash of the saved execution results and the runner match the current version.

## Remaining work

- The 50% target has not been met.
- Matching and creation of new tests were advanced in the remaining sections, but new tests that have not been verified and matching proposals are not incorporated. They are planned to be incorporated after verification at a later date.
- Scope where mapping is deferred:
  - Annex B’s reserved-word rows and the version-specific keyword rows in 22.14.x are positive requirements. A test observes that a word is reserved by trying to use it illegally, so the negative test cannot be mapped to those positive rows.
  - The review excluded Annex F (formal semantics of assertions) and Clause 34 (protected envelopes).
