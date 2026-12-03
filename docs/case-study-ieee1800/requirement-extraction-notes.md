# Open issues in extracting IEEE 1800-2023 requirements

[日本語](requirement-extraction-notes.ja.md)

This case study records work performed in kirimasim-tests. Numeric values, tool versions, and work status reflect the verification point documented in the main text; paths, commands, and CI assume the source configuration unless otherwise specified. See also [Required files and restoration layout](../../tools/README.md#working-directory-and-dependencies).

On 2026-10-22, the review completed all 1,740 sections and 15,846 source blocks in Clauses 1–41 and Annexes A–Q.
All source material in scope has been reviewed (100%). Every section has been reviewed.
[Extraction results](requirement-extraction.md) / [Reference version tally](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/docs/behavior-coverage.md)

The initial review left 46 interpretation issues open across 42 sections and 49 registered requirement rows. In the re-evaluation on 2026-10-24, 27 points (22 sections) were resolved based on internal standard rationale, leaving 19 points, 20 sections, and 21 registered rows with deferred status.
The corresponding descriptions are retained in the requirement ledger, with sections marked as `in_progress` and corresponding rows marked as `checks: []`.
The 100% document verification rate is not to be reinterpreted as 100% interpretation finalization or 100% functional testing.
The cross-check results presented here are from the provided PDF and do not imply that IEEE official corrections or interpretations have been confirmed.

The 'status' for each point refers to the initial deferred content. Refer to the post-review decision at the end, 'Reconsideration on 2026-10-24', and its rationale. If another unresolved issue remains in the same section, resolving individual issues leaves the entire section as `in_progress`.

## Track unresolved interpretations explicitly

Preserve the rationale for contradictions and ambiguities, and reflect resolved issues and unresolved issues into the ledger state.

```mermaid
flowchart TD
  accTitle: Track unresolved interpretations explicitly
  accDescr: Preserve the rationale for contradictions and ambiguities, and reflect resolved issues and unresolved issues into the ledger state.
  Q["Contradictions between sources and questions of interpretation."] --> E["Record section, page, block, and ledger IDs."] --> R["Reconsider the rationale within the standard."]
  R --> C{"Can be resolved with rationale?"}
  C -- "Yes" --> D["Record the resolution reason and review the requirement"]
  C -- "No" --> H["The section has status in_progress. Its requirement rows have no mapped checks."]
```

Each deferral applies to an individual issue discussed in the main text. Matching within the provided materials, which does not indicate that official corrections or interpretations have been confirmed

| State | Information to retain | Treatment |
| --- | --- | --- |
| Materials confirmed | Source confirmation is complete | Compatible with deferred interpretation |
| Unresolved issue | Retain requirement row and rationale | Keep items in the denominator unless their exclusion is justified. |
| Resolved issue | Retain cross-check rationale and update history | Distinguish from IEEE official errata verification |

## List of issues

A list created from the 'Reconsideration on 2026-10-24' entries in the sections for each issue Each linked entry records the evidence and, for any issue still open, identifies what evidence is needed for a decision. Sections refer to the section numbers of the primary sources

### 19 interpretation issues still open

| Issue | Section | Description |
| --- | --- | --- |
| [STATIC-BLOCK-LIFETIME](#static-block-lifetime--lifetime-of-block-variables) | 9.3.4 | Lifetime of block variables |
| [CHANDLE-EVENT-CONTROL](#chandle-event-control--event-style-for-chandle) | 6.14 | chandle event expressions |
| [MULTICLOCK-SEQUENCE-STRENGTH](#multiclock-sequence-strength--multiclocked-sequence-properties) | 16.13.2 | Multiclock sequences and properties |
| [FOUR-STATE-BIN-RESOLUTION](#four-state-bin-resolution--explicit-bins-including-xz) | 19.5.7 | explicit bins containing x/z |
| [ENUM-AUTO-COVERAGE-DENOMINATOR](#enum-auto-coverage-denominator--denominator-for-enum-auto-bins) | 19.11.1 | automatic bin denominator for enums |
| [TIMEFORMAT-PRECISION-DOMAIN](#timeformat-precision-domain--number-of-decimal-places-for-time-display) | 20.4.3 | decimal places for time display |
| [FILE-READ-OPEN-MODES](#file-read-open-modes--modes-for-readable-files) | 21.3.4 | readable file mode |
| [VIRTUAL-INTERFACE-SENSITIVITY](#virtual-interface-sensitivity--waiting-for-events-on-the-virtual-interface) | 25.9 | virtual interface event waiting |
| [VIRTUAL-CLOCKING-MODPORT-SCOPE](#virtual-clocking-modport-scope--clocking-block-and-modport) | 25.9.2 | clocking block and modport |
| [AMBIGUOUS-STRENGTH-UNION](#ambiguous-strength-union--combining-ambiguous-strength-ranges) | 28.12.2 | Combining ambiguous drive-strength ranges |
| [WIDTH-COINCIDENT-EDGES](#width-coincident-edges--width-check-simultaneous-edges) | 31.4.4 | Width check simultaneous edge |
| [LIBRARY-MAP-CONTENTS](#library-map-contents--library-map-contents) | 33.3.2 | Library map contents |
| [CONFIG-PARAMETER-OVERRIDE-GRAMMAR](#config-parameter-override-grammar--config-parameter-initialization-syntax) | 33.4.3 | Config parameter initialization syntax |
| [DIGEST-KEY-BLOCK-NAME](#digest-key-block-name--storage-location-for-the-digest-key) | 34.5.16.2 | Digest key storage location |
| [CALLBACK-RELATION-CARDINALITY](#callback-relation-cardinality--cardinality-of-the-callback-relationship) | 37.80 | Callback relationship multiplicity |
| [ASSERTION-SYSTEM-OFF-CALLBACKS](#assertion-system-off-callbacks--assertion-callbacks-during-suspension) | 39.4.1 | Assertion callback during stop |
| [BIND-SEMICOLON-GRAMMAR](#bind-semicolon-grammar--terminating-semicolon-for-bind) | A.1.4 | Bind termination semicolon |
| [DPI-SIGNED-BITS-MACRO](#dpi-signed-bits-macro--dpi-sign-extension-macro) | H.10.1.2 | DPI sign-extension macro |
| [DISTRIBUTION-C-WIDTH](#distribution-c-width--c-integer-width-of-the-random-number-algorithm) | N.2 | C integer width of the random number algorithm |

### Resolved 27 issues

| Issue | Section | Description |
| --- | --- | --- |
| [CONSTANT-TIMESCALE-NAME](#constant-timescale-name--function-name-usable-in-constant-expressions) | 11.2.1 | Function names usable in constant expressions |
| [CROSS-RETAIN-OPTION-SCOPE](#cross-retain-option-scope--placement-of-the-automatic-cross-bin-retention-option) | 19.7 | Placement of the automatic cross-bin retention option |
| [CROSS-AUTO-COVERAGE-DENOMINATOR](#cross-auto-coverage-denominator--denominator-when-automatic-cross-bins-are-discarded) | 19.11.2 | Denominator when automatic cross bins are discarded |
| [GENERATE-REGION-CONTAINER](#generate-region-container--syntactic-position-where-a-generate-region-can-be-placed) | 27.3 | Syntactic positions where generate regions can be placed |
| [NOTIFIER-ARGUMENT-POSITION](#notifier-argument-position--position-of-the-notifier-argument) | 31.6 | Argument position of the notifier |
| [DATA-KEYNAME-COMBINE](#data-keyname-combine--selection-of-the-data-key) | 34.5.12.2 | Data key selection |
| [DIGEST-KEY-OWNER-SPELLING](#digest-key-owner-spelling--name-of-the-digest-key-owner) | 34.5.22.2 | Digest key owner name |
| [KEY-KEYNAME-DECRYPT-TARGET](#key-keyname-decrypt-target--block-to-be-decrypted) | 34.5.25.2 | Decryption target block |
| [REMOVE-CALLBACK-API-NAME](#remove-callback-api-name--callback-cancellation-api-name) | 37.2.2 | Callback release API name |
| [ACTIVE-TIME-FORMAT-NAME](#active-time-format-name--relationship-name-to-time-display-format) | 37.82 | Time display format relation name |
| [SCALAR-OBJECT-FORMAT-NAMES](#scalar-object-format-names--scalar-value-format-names) | 38.15 | Scalar value format name |
| [UDP-SYMBOL-BYTE-ORDER](#udp-symbol-byte-order--byte-arrangement-of-udp-symbols) | 38.15 | UDP symbol byte layout |
| [ARRAY-SHORTREAL-FIELD](#array-shortreal-field--shortreal-acquisition-field) | 38.16 | shortreal acquisition field |
| [PUT-ARRAY-SHORTREAL-FIELD](#put-array-shortreal-field--shortreal-setting-field) | 38.35 | shortreal setting field |
| [ASSERTION-SYSTEM-FAIL-ACTION-EVENT](#assertion-system-fail-action-event--event-of-the-fail-action) | 39.4.1 | failure action event |
| [COVERAGE-MODULE-MACRO-NAME](#coverage-module-macro-name--module-scope-macro-name) | 40.3.2.1 | module scope macro name |
| [CURRENT-COVERAGE-RETURN-TEXT](#current-coverage-return-text--return-value-of-current-value-and-maximum-value) | 40.3.2.3 | return value of current value and maximum value |
| [FSM-STATE-VALUE-ARGUMENT](#fsm-state-value-argument--fsm-state-value-api-argument) | 40.5.2 | FSM state value API argument |
| [VPI-COVERAGE-SAVE-CONSTANT](#vpi-coverage-save-constant--name-of-the-coverage-save-constant) | 40.5.3 | coverage saving constant name |
| [SEQUENCE-COPYOUT-DIRECTION](#sequence-copyout-direction--copyout-direction-for-sequences) | F.4.1.1 | sequence copyout direction |
| [VACUITY-NEXT-INDEX](#vacuity-next-index--index-for-evaluating-nonvacuity-of-nexttime) | F.5.3.3 | Index for evaluating nonvacuity of nexttime |
| [LOCAL-ACCEPT-CONTEXT](#local-accept-context--local-context-of-accept_on-expression) | F.5.6.1 | accept_on expression local context |
| [LOCAL-PROPERTY-DISABLED-MARKER](#local-property-disabled-marker--disabled-symbol-of-a-local-declaration-expression) | F.5.6.1 | disabled symbol in local declaration expression |
| [PAST-GATED-GROUPING](#past-gated-grouping--parentheses-for-past-expressions) | F.6.2 | parentheses of $past expression gate |
| [PAST-GLOBAL-INDEX](#past-global-index--condition-and-index-for-past_gclk) | F.6.2 | condition and index of $past_gclk |
| [FUTURE-GLOBAL-INDEX](#future-global-index--subscript-of-future_gclk) | F.6.3 | index of $future_gclk |
| [DPI-GET-USER-DATA-RETURN](#dpi-get-user-data-return--return-value-when-retrieving-user-data) | I.3 | return value of user data acquisition |

<a id="static-block-lifetime--ブロック変数の寿命"></a>

## STATIC-BLOCK-LIFETIME — lifetime of block variables

- Source: 9.3.4, PDF physical page 230, B004. The text specifies that all block variables are static and their values do not change on entry or exit.
- Related: 6.21, PDF physical page 134. The text explicitly specifies automatic variables within blocks, the default of automatic, and overwriting by static.
- Unresolved point: the scope of application of the unlimited description in 9.3.4. A test that treated this as a general prohibition on automatic lifetime would conflict with the permission in 6.21.
- Status: retain 9.3.4 as `in_progress`. Test mappings to `SV2023-9.3.4-EXTRACT-STATIC-TEXT-CONFLICT` cannot be approved.
- Resolution condition: the scope of application can be explained in primary documentation. Modify the requirement, rationale, and audit record before marking the clause as complete.
- The issue remained open after the 2026-10-24 review. It requires text limiting 9.3.4 B004 to variables with static lifetime (the default under 6.21), a provision establishing which of 9.3.4 and 6.21 takes precedence, or an official erratum. The rows for 6.21 and 12.7.1 already specify the observable behavior of automatic and static block variables, so this open issue does not prevent those tests.

<a id="chandle-event-control--chandleのイベント式"></a>

## CHANDLE-EVENT-CONTROL — event-style for chandle

- Source: 6.14, PDF physical page 112, B006. The provision prohibits using a chandle in a sensitivity list or event expression.
- Related: 9.4.2, PDF physical page 234, B016. For simple object handles or chandle variables, explicitly specifies events caused by writes that change the value.
- Unresolved point: whether a normal value change event for chandle is permitted. Discarding either the permission or the prohibition without evidence leaves one of the two passages unaccounted for.
- Status: retain 9.4.2 as `in_progress`. Test mappings to `SV2023-9.4.2-EXTRACT-HANDLE-CHANGE-EVENT` cannot be approved. The register also retains the prohibition in 6.14.
- To close the issue, establish the scope of both sections or confirm a correction from a primary source, then review the expected results for both valid and illegal cases.
- The issue remained open after the 2026-10-24 review. It requires a rule establishing precedence, such as restricting 9.4.2 B016 to class handles or making a value-change-event exception to the prohibition in 6.14, or an official erratum.

<a id="constant-timescale-name--定数式で使用できる関数名"></a>

## CONSTANT-TIMESCALE-NAME — function name usable in constant expressions

- Source: 11.2.1, PDF physical page 271, B002. Lists `$timescale` and `$timeprecision` as timescale functions usable in constant expressions.
- Related: 20.4, PDF physical page 623. The function list names `$timeunit` and `$timeprecision`. `$printtimescale` and `$timeformat` are listed separately.
- Unresolved point: the first function name in 11.2.1. A name that differs from its cross-reference is not taken as permission to use a separate API.
- Clause 11.2.1 remains `in_progress`. The test mapping for `SV2023-11.2.1-EXTRACT-CONSTANT-TIMESCALE-NAME` is deferred.
- Resolution condition: cross-check detailed API definitions and official corrections/interpretations to definitively establish the set of functions permitted in constant expressions with justification.
- Resolved on 2026-10-24. The timescale functions that can appear in constant system-function calls are $timeunit and $timeprecision, as listed in 20.4. The $timescale within parentheses in 11.2.1 is read as a typo for $timeunit and shall not be treated as permitting or requiring an independent $timescale function.
  Clause 11.2.1 B002 identifies the relevant functions by reference to the timescale system functions listed in 20.4, and gives $timescale and $timeprecision in parentheses. Clause 20.4 B002 lists $timeunit, $timeprecision, $printtimescale, and $timeformat. Only $timeunit and $timeprecision are system functions, as defined in 20.4.1 B002 and B004 of Syntax 20-3. The other two, $printtimescale and $timeformat, are tasks. The classification list in 20.1 also lists only these two. A search of the entire standard found $timescale only in this passage of 11.2.1 and as a keyword in the VCD file format in 21.7. It is never defined as a system function. The referenced list, syntax definition, and classification all agree. The reviewers therefore identified the first name in parentheses as a misspelling of $timeunit, an instance of prose disagreeing with otherwise consistent API and syntax definitions.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="multiclock-sequence-strength--マルチクロックのシーケンスプロパティ"></a>

## MULTICLOCK-SEQUENCE-STRENGTH — Multiclocked sequence properties

- Source: 16.13.2, PDF physical page 468, B005. The description says a sequence evaluated as a property is true only when it matches from the starting point.
- Related: 16.12.2, PDF physical page 444, B002–B003. The default strength of a sequence property is weak in assert and assume contexts and strong elsewhere. A weak property holds unless a finite prefix establishes that a match is impossible.
- The open question is how to reconcile the description in 16.13.2 with the default strengths and their formal semantics for a finite execution in which the clock stops. The review does not infer that multiclocked properties alone are always strong.
- Status: Set 16.13.2 to `in_progress` and defer test matching for `SV2023-16.13.2-EXTRACT-MATCH-STRENGTH-TEXT`.
- The reviewers have checked Annex F. F.3.4.3.1 gives weak as the default for assert and assume. F.5.3.1 defines weak using prefixes. The scope of application for the unlimited matching description in 16.13.2 remains deferred.
- Resolution condition: Ability to explain the scope of application with the formal semantics. Confirm official corrections or interpretations as needed and finalize expectations for finite executions.
- This issue remained open after the 2026-10-24 review. A decision requires an Annex F derivation for a bare clocked sequence S used as a property (the S counterpart to F.3.4.3.1), text establishing that 16.13.2 B005 follows the default strength (so weak and strong can differ on a finite execution), or an official erratum.

<a id="four-state-bin-resolution--xzを含む明示的なビン"></a>

## FOUR-STATE-BIN-RESOLUTION — explicit bins including x/z

- Source: 19.5.7, PDF physical page 597, B002–B003. It states that a warning shall be issued if x/z are present in bin values other than wildcard, and the corresponding single value shall be removed.
- Related: 19.5.4, PDF physical page 595, B002. For normal explicit integer values and transition bins, x/z are matched using case equality.
- Unresolved point: scope of application—whether to remove normal 4-state bins during construction or to count sample x/z.
- Status: 19.5.7 and `SV2023-19.5.7-EXTRACT-WARN-UNKNOWN-TEXT` are deferred.
- Resolution condition: define the scope of application for both sections in primary documentation and finalize expectations for value bins and transition bins respectively.
- The issue remained open after the 2026-10-24 review. It requires text limiting the scope of rule 3) and the removal rule in 19.5.7 (for example, to a two-state effective type), text giving the four-state bins in 19.5.4 precedence over removal under 19.5.7, or an official erratum. Required for both value bins and transition bins.

<a id="cross-retain-option-scope--自動クロスビン保持オプションの配置"></a>

## CROSS-RETAIN-OPTION-SCOPE — Placement of the automatic cross-bin retention option.

- Source: 19.7, PDF physical page 608, B025. `cross_retain_auto_bins` is included as an option that can be set only in covergroup/coverpoint definitions.
- Related: Table 19-2 (physical page 609, B038) and the struct definition in 19.10 permit covergroup/cross but do not include coverpoint.
- Unresolved point: It must be determined separately the allowable syntactic placement and whether the constraint can be changed after construction.
- Status: 19.7 and `SV2023-19.7-EXTRACT-CROSS-RETAIN-SCOPE-TEXT` are deferred.
- Resolution condition: Explain the relationship among table, struct, and text in the primary documentation and determine expectations for placement and change timing.
- Reconsideration (resolution) on 2026-10-24: cross_retain_auto_bins shall be an option available only at definition time. Within a covergroup definition, this option can be set at covergroup level as a default for crosses, or within a cross. It cannot be set in a coverpoint or through procedural assignment after instantiation. The phrase “covergroup or coverpoint” in B025 applies literally to auto_bin_max and detect_overlap. For cross_retain_auto_bins, Table 19-2 and the structure in 19.10 indicate that it refers to a covergroup or a cross.
  19.7 B025 groups auto_bin_max, detect_overlap, and cross_retain_auto_bins together as options that can be set only in a covergroup or coverpoint definition. The main point of this sentence is the distinction in timing, as indicated by the immediately following sentence: it can be set only at definition time (other options can be assigned procedurally after generation). Regarding the syntactic levels where it can be set, B028 positions Table 19-2 as its summary. Table 19-2 B038 allows cross_retain_auto_bins on a covergroup (as the default for crosses) and on a cross. It disallows the option on a coverpoint. The structures in 19.10 agree. The member occurs in the cross option structure (B005) and the covergroup option structure (B003), but is absent from the coverpoint option structure (B004). The effects described in Table 19-1 B014 and in 19.6.1 B004 also apply only to cross bins. A literal reading of B025 would require assigning to a member absent from the coverpoint option structure. It would also prohibit setting the option on a cross, contrary to both the table and the structures. Table 19-2 and the structures in 19.10 agree. For this option, the reviewers therefore read coverpoint in B025 as cross. This is a discrepancy between the prose and the defining table and structures. Maintain the constraint specific to the definition-only period, as it does not contradict any other description. The behavior field in SV2023-19.7-EXTRACT-DEFINITION-ONLY-OPTIONS still says “subject to the unresolved cross_retain_auto_bins wording,” although that row has no open interpretation. The coordinator needs to update it to reflect the same interpretation.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="enum-auto-coverage-denominator--enumの自動ビンの分母"></a>

## ENUM-AUTO-COVERAGE-DENOMINATOR — denominator for enum auto bins

- Source: 19.11.1, PDF physical page 616, B005–B007. The denominator for auto bins is `min(auto_bin_max, 2**M)`.
- Related: 19.5.3, PDF physical page 595, B003. For an enum, the text calls for as many bins as there are enumerated values.
- Unresolved point: denominator when the number of enumeration values is not a power of two. How to apply the enum-specific count to the general formula.
- Section 19.11.1 and `SV2023-19.11.1-EXTRACT-AUTO-DENOMINATOR-TEXT` remain deferred.
- Resolution condition: verify the application rule for calculations on enum in primary documentation and determine the ratio when all enumeration values are observed.
- Still open after review on 2026-10-24. The proposed interpretation uses N, the number of automatic bins created under 19.5.3, as the denominator for automatic-bin coverage. B008 excludes bins with no values. MIN(auto_bin_max, 2**M) gives N for integral coverpoints other than enums. For an enum coverpoint, the proposal uses the number of enum values as the denominator. The proposal excludes the case where the number of enum values exceeds auto_bin_max. The reviewers considered this proposal but kept the issue open because independent verification found its supporting evidence inconclusive. Reason: The core inference is correct. According to 19.8 B012, the second argument to get_inst_coverage for coverpoint is the 'number of defined bins', which serves directly as the denominator. 19.5.3 B003 defines the number of bins N for an enum as the number of enumerated values. Therefore, 19.11.1 B006 MIN(auto_bin_max, 2**M) can be read as an expression representing N for cases other than enums. The reason for sending back is that the rewrite exceeds the scope of the judgment. The adopted_interpretation field explicitly excludes the case where the number of enum values exceeds auto_bin_max. That is the point of tension between 19.5.3 B003 and Table 19-1 B012. The behavior and review_note fields, however, give the number of enumeration values as the denominator in every case. For example, with 100 enum values and auto_bin_max at its default of 64, the behavior field would require total=100. That would give an unsupported answer to a question that is still open. Limit behavior and review_note to the number of automatic bins actually created under 19.5.3, or qualify the statement so it applies only when the number of enumerated values does not exceed auto_bin_max. Alternatively, decide separately with basis for cases exceeding the upper limit. The acceptance criteria (total=3 for a 3-valued enum, sampling only 2-valued results in 2/3) may remain as is.

<a id="cross-auto-coverage-denominator--自動クロスビンを保持しない場合の分母"></a>

## CROSS-AUTO-COVERAGE-DENOMINATOR — Denominator when automatic cross bins are discarded

- Source: 19.11.2, PDF physical page 617, B004–B005. The number of automatic bins is expressed by the formula subtracting the cross-product count of user bins from the product of bin counts for each coverpoint.
- Related: 19.6.1, B004, and `cross_retain_auto_bins` in Table 19-1. When false and explicit bins exist, remove all automatic bins.
- Unresolved point: How to adjust the automatic bin count when the retain option is false.
- Status: Defer 19.11.2 and `SV2023-19.11.2-EXTRACT-CROSS-AUTO-FORMULA-TEXT`.
- To resolve this issue, use primary sources to establish when the retention option and formula apply, then determine the denominator of the percentage.
- Reconsideration (resolution) on 2026-10-24: Bc is the actual number of existing automatic cross bins. When automatic bins are retained (cross_retain_auto_bins is true, the default), their number is ∏Bj − Bb. When it is false and there are explicit cross bins, the automatic-bin count is 0 and the denominator is Bu alone.
  Basis: 19.11.2 B005 defines Bc as the number of automatic cross bins. The expression ∏Bj − Bb in B004 counts the products outside user-defined cross bins. That count equals the number of automatic bins under the default in 19.6.1 B004, which retains automatic bins for products that do not intersect user bins. 19.6.1 B004 states that the retention is controlled by cross_retain_auto_bins. Table 19-1 B014 stipulates that when false, if there is at least one explicit cross bin, all automatically generated bins are removed. Thus, if cross_retain_auto_bins is false and an explicit cross bin exists, no automatic cross bins remain. By the definition in B005, Bc = 0. This agrees with 19.8 B012, which uses the number of defined bins as the denominator of get_inst_coverage for a cross. The formula conflicts with the definition only when the option is false. B005 in the same subclause and Table 19-1 then determine Bc uniquely. The correction follows from the prose that defines the quantity in the formula. This decision leaves open whether ignore_bins or illegal_bins alone count as explicit cross bins and trigger removal of the automatic bins. The acceptance criteria use ordinary bins. Options are set at the covergroup level. Both Table 19-2 and 19.7 B025 agree on this level, so this conclusion is independent of the decision on CROSS-RETAIN-OPTION-SCOPE.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="timeformat-precision-domain--時刻表示の小数桁数"></a>

## TIMEFORMAT-PRECISION-DOMAIN — Number of decimal places for time display

- Source: 20.4.3, PDF physical page 626, B006. Integer range `-15..2` is applied to both `units_number` and `precision_number`.
- The example in the same clause (physical page 627, B016 and B023) uses `$timeformat(-9, 5, " ns", 10)` and describes displaying five digits after the decimal point.
- Unresolved point: scope of the statement imposing the same range on the exponent of time units and the number of decimal digits for display.
- Status: Deferred 20.4.3 and `SV2023-20.4.3-EXTRACT-FORMAT-PRECISION-DOMAIN-TEXT`.
- To resolve this issue, establish the formal argument range for the number of decimal places from a primary source. Do not treat 5 as an out-of-range value without that evidence.
- The issue remained open after the 2026-10-24 review. It requires normative text defining precision_number (decimal places or an exponent for the time unit) and its valid range, or an erratum limiting the range in B006 to units_number.

<a id="file-read-open-modes--読み取り可能なファイルのモード"></a>

## FILE-READ-OPEN-MODES — Modes for readable files

- Source: 21.3.4, PDF physical page 670, B004. Files opened for reading are described in modes r or r+.
- Related: Table 21-6 (physical page 667) defines w+, a+, and binary versions for both read and write operations.
- Unresolved point: The set of modes that can be passed to the read task. The test must not impose a blanket prohibition on update modes.
- Status: Deferring 21.3.4 and `SV2023-21.3.4-EXTRACT-READ-OPEN-MODES-TEXT`.
- To resolve this, establish the scope of the read task and the definition of update mode from primary sources, then determine which cases are permitted and which are prohibited.
- The issue remained open after the 2026-10-24 review. A decision requires text stating whether the functions in 21.3.4 can read from an fd opened in w+ or a+ mode (including their binary variants), a statement that the list in B004 is exhaustive, or an official erratum. Additionally, the specified result when applying a read function to an fd where reading is not permitted.

<a id="virtual-interface-sensitivity--virtual-interfaceのイベント待ち"></a>

## VIRTUAL-INTERFACE-SENSITIVITY — waiting for events on the virtual interface

- Source: 25.9, PDF physical page 803, B015. The text prohibits using virtual-interface components in a sensitivity list.
- Related: The example in the same section B021 uses `@(posedge bus.grant)`. The example in 25.9.2 also includes waiting for clocking events via a virtual interface.
- Unresolved point: The boundary between sensitivity lists and procedural event waits. Tests that uniformly declare all waits appearing in examples as invalid are not approved.
- Status: 25.9 and `SV2023-25.9-EXTRACT-VIRTUAL-SENSITIVITY-TEXT` are deferred.
- To resolve the issue, compare the detailed rules for event controls and clocking, then establish which syntax is prohibited and which is permitted.
- The issue remained open after the 2026-10-24 review. A decision requires a definition of sensitivity list that distinguishes the event control at the start of an always procedure and the implicit list for always_comb from procedural event controls and waits for clocking events. An explicit rule permitting or prohibiting virtual-interface components in event controls would also resolve it.

<a id="virtual-clocking-modport-scope--クロッキングブロックとmodport"></a>

## VIRTUAL-CLOCKING-MODPORT-SCOPE — clocking block and modport

- Source: 25.9.2, PDF physical page 805, B002. This description limits direct clocking references to interfaces without modports.
- Related: 25.10, physical page 807, B002 distinguishes between the existence of a modport and access restrictions by modport selection. 25.9 also treats the selected modport as part of the type.
- Unresolved point: whether 'no modport' refers to non-existence of the declaration or to non-selection in a reference.
- Status: defer 25.9.2 and `SV2023-25.9.2-EXTRACT-VIRTUAL-CLOCKING-SCOPE-TEXT`.
- Resolution condition: Separate references via unselected virtual interfaces from those via selected modports, and explain applicability across sections.
- Still open after review on 2026-10-24. If an interface declares a modport, the reviewers could find no explicit rule governing access to its members, including clocking blocks, through a virtual interface that selects no modport. A virtual-interface counterpart to 25.5 B025, or text showing that “modports” in 25.9.2 B002 means a selection, would settle the question.

<a id="generate-region-container--generate領域を置ける構文上の位置"></a>

## GENERATE-REGION-CONTAINER — syntactic position where a generate region can be placed.

- Source: 27.3, PDF physical page 819, B005. Explicit generate regions are restricted to only directly under a module.
- Related: The formal syntax in 24.3 and 25.3 also includes generate regions in the program and interface items.
- Unresolved point: Scope of application of the term 'module'. A prose overview alone cannot rule out constructs permitted by the formal grammar for program and interface declarations.
- Status: Defer 27.3 and `SV2023-27.3-EXTRACT-GENERATE-REGION-CONTAINER-TEXT`.
- Resolution condition: Determine the region placement conditions based on the formal syntax and item constraints of each container.
- Resolved on 2026-10-24. An explicit generate region can appear directly in the body of a module, interface, program, or checker. These containers list generate_region directly in their item syntax. The "module" in 27.3 B005 refers to these containers. The direct-placement restriction still excludes locations such as packages and generate blocks. The prohibition on nesting also remains.
  27.3 B005 says an explicit generate region can appear only directly inside a module. The item syntax for each container in normative Annex A explicitly permits a generate_region as a direct item. For a module, see non_port_module_item in 23.2.4 B003. For an interface, see non_port_interface_item in 25.3 B002. For a program, see program_generate_item in 24.3 B005. For a checker, see checker_or_generate_item leading to checker_generate_item in 17.2 B002/B003. Footnote 5 of 24.3 B006 and Footnote 6 of 17.2 B004 constrain the contents of the generate items in program/checker. Footnote 35 (B009) in the syntax of 27.3 itself also constrains generate_item within interface and checker declarations. The examples in 17.9 (B008–B009, B015) place generate regions directly under checker (for reference). Chapter 27 is written centering on module (27.2 B002 "module items", 27.3 B004). Annex A B004 says the prose supplements the BNF. A restriction disabling generate_region in all three containers that explicitly list it would contradict the grammar. The formal grammar is consistent. It supports one reading of “module” in B005: a container that admits generate_region as a direct item (module, interface, program, or checker). The discrepancy is between the prose and the grammar. Retain B005’s direct-placement restriction and the prohibition on nesting, which is recorded separately under SV2023-27.3-EXTRACT-GENERATE-OPTIONAL-REGION.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="ambiguous-strength-union--曖昧な強度範囲の結合"></a>

## AMBIGUOUS-STRENGTH-UNION — Combining ambiguous strength ranges

- Source: 28.12.2, PDF physical page 846, B024. The text describes two ambiguous strengths as combining into a range containing the strength levels of the constituent signals.
- Related provisions address strength dominance in 28.12.1 and the rules for retaining or eliminating individual components in 28.12.3. Ambiguous strengths also include strength ranges with a known logic value.
- The open question is whether this can be read as a general rule retaining all constituent levels even when every strength in one range exceeds every strength in the other.
- Status: Defer 28.12.2 and `SV2023-28.12.2-EXTRACT-AMBIGUOUS-UNION-TEXT`.
- To resolve this, specify when range combination and strength dominance apply. Until then, a simple union of the two ranges cannot serve as the expected result.
- This issue remained open after the 2026-10-24 review. The missing evidence is an explicit rule or diagram for combining two ambiguous signals when one range is always stronger than the other, or text establishing that the component rules in 28.12.3 also apply when both signals are ambiguous.

<a id="width-coincident-edges--幅チェックの同時エッジ"></a>

## WIDTH-COINCIDENT-EDGES — Width check simultaneous edges

31.4.4 states that opposite-direction edges must not be simultaneous, but the scope of application including delta events at the same time is unclear. Do not adopt the expectation of uniformly excluding zero-width pulses.

- Source: 31.4.4, PDF physical page 913, B020.
- Ledger ID: `SV2023-31.4.4-EXTRACT-WIDTH-COINCIDENT-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Still open after review on 2026-10-24. The reviewers found no explicit rule defining how $width handles opposite transitions in the same time slot as reference and data events, including whether it detects coincident edges or updates the timestamp. There is no description indicating that B020 is merely informational.

<a id="notifier-argument-position--notifierの引数位置"></a>

## NOTIFIER-ARGUMENT-POSITION — position of the notifier argument

The description of 'last argument' in 31.6 conflicts with the formal syntax for compound timing checks, where arguments also appear after the notifier. The syntax of each API must be distinguished from the scope of the general description.

- Source: 31.6, PDF physical page 916, B003.
- Ledger ID: `SV2023-31.6-EXTRACT-NOTIFIER-POSITION-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Reconsideration (resolution) on 2026-10-24: the notifier is passed at the location defined by the syntax of each timing check. For $setup/$hold/$recovery/$removal/$skew/$period/$width/$nochange, the last argument is the notifier. For $setuphold and $recrem, the notifier may be followed by timestamp_condition, timecheck_condition, delayed_reference, and delayed_data. For $timeskew and $fullskew, event_based_flag and remain_active_flag may follow.
  31.6 B003 describes the notifier in general terms as the last argument to a timing check. In contrast, the description defining the notifier's location consistently places optional arguments after the notifier for the four types of extended checks. The relevant passages are Syntax 31-1 (31.2 B003/B004), the syntax excerpts in 31.3.3 B003, 31.3.6 B003, 31.4.2 B003, and 31.4.3 B003, and Annex A.7.5.1 B001/B002. Clause 1.8 B047 identifies Annex A as the formal syntax. The argument tables show the same ordering, with timestamp_condition and other arguments following the notifier. See Table 31-3 (31.3.3 B012 onward), Table 31-6 (31.3.6 B012 onward), Table 31-8 (31.4.2 B011 onward), and Table 31-9 (31.4.3 B013 onward). The normative text at 31.9.2 B005 explicitly places timestamp_condition and timecheck_condition immediately after notifier. Examples (31.9.2 B006/B012/B013, 31.4.2 flag-attached $timeskew) follow the same form. The definition side is consistent; in the other eight types of checks, the notifier is actually the final argument. Therefore, the 'final argument' in B003 can be uniquely interpreted as the position of the notifier defined by the syntax of each check. The kind remains boundary.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="library-map-contents--ライブラリマップの内容"></a>

## LIBRARY-MAP-CONTENTS — Library map contents

The limited list in 33.3.2 does not match the formal syntax including config declarations and empty statements in 33.3.1 and A.1.1. A.1.1 has been verified.

- Source: 33.3.2, PDF physical page 938, B003.
- Ledger ID: `SV2023-33.3.2-EXTRACT-MAP-LIMITED-CONTENTS-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Still open after review on 2026-10-24. The reviewers found no text deciding whether a config_declaration and an empty ';' statement are legal in lib.map. Evidence that could settle this includes a normative example placing a config in lib.map, a note like A.10 restricting library_text, or a rule stating whether the main text or the Annex A syntax takes precedence.

<a id="config-parameter-override-grammar--configのパラメータ初期化構文"></a>

## CONFIG-PARAMETER-OVERRIDE-GRAMMAR — config parameter initialization syntax

33.4.3 describes reset via #() and .W(), but the relationship with the formal syntax in 33.4.1/A.1.5 is unclear. It is necessary to determine which delimiters to accept and how to specify empty.

- Source: 33.4.3, PDF physical page 943, B034.
- Ledger ID: `SV2023-33.4.3-EXTRACT-CONFIG-RESET-GRAMMAR-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Still open after review on 2026-10-24. The reviewers found no grammar production or note that accepts `use #( ... )` and the empty form `use #()`, and no normative text showing how to reset every parameter using the grammar in A.1.5.

<a id="data-keyname-combine--データ鍵の選択"></a>

## DATA-KEYNAME-COMBINE — Selection of the data key

34.5.12.2 repeats data_keyname for both selection terms and differs from the explanation of pairing with data_keyowner on the decryption side.

- Source: 34.5.12.2, PDF physical page 959, B003.
- Ledger ID: `SV2023-34.5.12.2-EXTRACT-NAME-COMBINE-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Resolved on 2026-10-24. When data_keyname is present in the input, the encryption tool combines data_keyname with data_keyowner to determine the data-encryption key for the encrypted output. The second occurrence of data_keyname in the text is read as data_keyowner.
  In 34.5.12.2 B003, the wording would combine the data_keyname pragma expression with itself. Read literally, it therefore gives no substantive rule. All descriptions defining the same concept refer to the counterpart as data_keyowner. In the same subclause, B002 specifies an error unless data_keyname identifies a known key for the given data_keyowner. B005 combines data_keyname and data_keyowner to select a single key during decryption. 34.5.10.2 B002 says the encryption tool uses data_keyowner to select the encryption key for data_block. The parallel passages have the same structure: 34.5.18.2 B003 combines digest_keyname with digest_keyowner, and 34.5.25.2 B003 combines key_keyname with key_keyowner. The intended operand can be recovered unambiguously as data_keyowner, and no normative provision conflicts with the literal reading. The corrected line does not exceed the scope of the requirement already present in 34.5.10.2 B002.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="digest-key-block-name--ダイジェスト鍵の格納先"></a>

## DIGEST-KEY-BLOCK-NAME — Storage location for the digest key

The digest_key_block in 34.5.16.2 is not in the formal keyword set. The relationship with the related key_block must be determined.

- Source: 34.5.16.2, PDF physical page 961, B003.
- Ledger ID: `SV2023-34.5.16.2-EXTRACT-DIGEST-OWNER-OUTPUT-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Still open after review on 2026-10-24. The reviewers found no definition of digest_key_block. For a digital signature, the reviewers also found no passage that uniquely specifies which method encrypts digest_keyowner (key_method or digest_key_method) or which block contains it (key_block or digest_block).

<a id="digest-key-owner-spelling--ダイジェスト鍵所有者の名前"></a>

## DIGEST-KEY-OWNER-SPELLING — Name of the digest key owner

The digest_key_keyowner in 34.5.22.2 differs from digest_keyowner defined in 34.5.16.

- Source: 34.5.22.2, PDF physical page 964, B003.
- Ledger ID: `SV2023-34.5.22.2-EXTRACT-DIGEST-KEY-OWNER-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Resolved on 2026-10-24. The reviewers read digest_key_keyowner in the paragraph on digest generation as the defined pragma keyword digest_keyowner. The message digest is encrypted with the key selected by digest_keyowner together with digest_keyname, digest_public_key, or digest_decrypt_key.
  Clause 34.5.22.2 B003 identifies digest_keyname, digest_key_keyowner, digest_public_key, and digest_decrypt_key as the fields that specify the key used to encrypt the digest. However, digest_key_keyowner is not defined in Table 34-1 or 34.5, and appears in only this one location in a full-text search. The defining side consistently uses digest_keyowner. The relevant references are Table 34-1 in 34.4 B020, the syntax in 34.5.16.1 B002, 34.5.16.2 B002 on selecting the encryption key for digest_block by digest_keyowner, and 34.5.18.2 B002/B004 on the combination of digest_keyname and digest_keyowner. The other three names in the list are defined digest_* selectors. The only defined keyword for the owner of the digest key is digest_keyowner. key_keyowner is the owner of the key encryption key (34.5.23.2) and is not involved in digest encryption. Therefore, it can be uniquely corrected as a spelling error.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="key-keyname-decrypt-target--復号対象のブロック"></a>

## KEY-KEYNAME-DECRYPT-TARGET — block to be decrypted

34.5.25.2 specifies data_block, whereas the key input definition and 34.5.23/.24/.26 target key_block.

- Source: 34.5.25.2, PDF physical page 966, B004.
- Ledger ID: `SV2023-34.5.25.2-EXTRACT-KEY-NAME-DECRYPT-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Resolved on 2026-10-24. When decrypting an input, select one key using key_keyname together with key_keyowner and use that key to decrypt key_block. In the main text, data_block is read as key_block.
  34.5.25.2 B004 says the key selected using key_keyname and key_keyowner decrypts data_block. However, the descriptions of the key_* family consistently identify key_block as the block to decrypt. The evidence includes B002 in the same section (key_keyname names the key that decrypts key_block), Table 34-1 at 34.4 B029 (key_keyname names the key-encryption key) and B031 (key_block is a block of key data), as well as 34.5.23.2 B004, 34.5.24.2 B002/B004, and 34.5.26.2 B004. The key used to decrypt data_block is selected by data_keyname and data_keyowner (34.5.12.2 B005 and 34.5.10.2 B004). Reading literally, the two selection rules each select a single key for data_block, which conflicts with the layered structure of the data key and key encryption key. The sentence in B004 follows the same form as 34.5.12.2 B005 and 34.5.18.2 B004, with an apparent copying error confined to the block name. The intended block can be identified unambiguously because key_block is the only block corresponding to key_*.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="remove-callback-api-name--コールバック解除api名"></a>

## REMOVE-CALLBACK-API-NAME — callback cancellation API name

Section 37.2.2 uses the name vpi_remove_callback, while 38.39 and K.2 B151 define the API as vpi_remove_cb. No separate independent API is added.

- Source: 37.2.2, PDF physical page 1000, B003.
- Ledger ID: `SV2023-37.2.2-EXTRACT-CALLBACK-RELEASE-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- The 2026-10-24 review resolved this issue. The reference to vpi_remove_callback() in 37.2.2 means vpi_remove_cb(). As part of its operation, vpi_remove_cb() frees the corresponding callback handle.
  37.2.2 B003 says that vpi_remove_callback() frees the corresponding callback handle. However, this name appears only in this one location throughout the text and is not declared in the normative header K.2 either. The API definitions consistently name the routine for removing a callback vpi_remove_cb(). The evidence includes Table 36-1 (36.11 B007), the related routines in 38.36 B009, 38.36.1.3 B003, the definitions in 38.39 B002–B010, and the `vpi_remove_cb(vpiHandle cb_obj)` declaration in K.2 B151. 38.39 B010 states that the handle becomes invalid after the call, which also aligns with the release description. Therefore, it can be uniquely corrected as a spelling error. No additional APIs will be added.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="callback-relation-cardinality--コールバック関係の多重度"></a>

## CALLBACK-RELATION-CARDINALITY — cardinality of the callback relationship

The relationship between the single arrow in 37.80 and the description iterating multiple callbacks in 38.23/38.36 must be clarified.

- Source: 37.80, PDF physical page 1083, B002, B003, B004.
- Ledger ID: `SV2023-37.80-EXTRACT-CALLBACK-ARROW-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- The issue remained open after the 2026-10-24 review. The text does not say whether to traverse the relationship from an object to its callbacks using vpi_handle or vpi_iterate, that is, whether the relationship is one-to-one or one-to-many. Either a double-arrow diagram matching Detail 2 or text explicitly stating access during iteration is required.

<a id="active-time-format-name--時刻表示形式への関係名"></a>

## ACTIVE-TIME-FORMAT-NAME — relationship name to time display format

The diagram in 37.82 and the header in K.2 B043 give vpiActiveTimeFormat. The explanatory text gives vpiActiveFormat. Cross-checking against the header is complete, but discrepancies in the source remain.

- Source: 37.82, PDF physical page 1084, B003.
- Ledger ID: `SV2023-37.82-EXTRACT-ACTIVE-FORMAT-NAME-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- The 2026-10-24 review resolved this issue. If $timeformat() has not yet been called, vpi_handle(vpiActiveTimeFormat, NULL) returns NULL. Read vpiActiveFormat in the detailed description as vpiActiveTimeFormat.
  On physical page 1084 of the PDF, the diagram for 37.82 (B002) labels the tag vpiActiveTimeFormat. Normative header K.2 B043 also defines `#define vpiActiveTimeFormat 119`. The spelling vpiActiveFormat in B003 is absent from all three headers in K, L, and M. This is its only occurrence in the entire text. Since the diagram and header definitions match, spelling errors can be uniquely corrected.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="scalar-object-format-names--スカラー値形式の名前"></a>

## SCALAR-OBJECT-FORMAT-NAMES — scalar value format names

Distinguish the names vpiScalar and vpiStrength in the prose of 38.15 from the value-format constants vpiScalarVal and vpiStrengthVal in Table 38-3 and K.2 B108.

- Source: 38.15, PDF physical page 1102, B014.
- Ledger ID: `SV2023-38.15-EXTRACT-SCALAR-OBJECT-FORMAT-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- The 2026-10-24 review resolved this issue. When vpiObjTypeVal is requested for a scalar, format is replaced with either vpiScalarVal or vpiStrengthVal and the value is filled in. Read vpiScalar and vpiStrength in the prose as references to these two value-format constants.
  For vpiObjTypeVal, 38.15 B014 says that the format field changes. It names vpiScalar and vpiStrength for scalar values. The value entering the format field is consistently a *Val value format constant on the defining side. The evidence includes the comment `vpi[...Scalar,...,Strength,...]Val` in Figure 38-7 (38.15 B016), vpiScalarVal in Table 38-3 B029, vpiStrengthVal in B035, K.2 B105, and the value-format list in B108. The other items in the same list are vpiIntVal, vpiRealVal, vpiTimeVal, and vpiVectorVal. Each name ends in Val. No header defines vpiStrength. The related names that do exist are vpiStrength0 and vpiStrength1. K.2 B054 defines vpiScalar as a net/port property with value 17. It is not a value format. The value 17 is already assigned to vpiRawTwoStateVal. The only consistent interpretation is vpiScalarVal and vpiStrengthVal. Which one to return will remain as 'either one' as stated in the text. The reviewers also resolved the other issue in 38.15, UDP-SYMBOL-BYTE-ORDER. Both issues in this clause can therefore be marked resolved.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="udp-symbol-byte-order--udpシンボルのバイト配置"></a>

## UDP-SYMBOL-BYTE-ORDER — Byte arrangement of UDP symbols

38.15 states abit/bbit, but the structure uses aval/bval. There is ambiguity between the explanation of four positions and the symbol placement in 2-byte units within 32-bit pairs.

- Source: 38.15, PDF physical page 1105, B041.
- Ledger ID: `SV2023-38.15-EXTRACT-UDP-SYMBOL-ORDER-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- The 2026-10-24 review resolved this issue. Each s_vpi_vecval element of a UDP table entry holds two-byte symbols in the order aval[31:16], aval[15:0], bval[31:16], bval[15:0]. In each pair, the first character is the upper byte, and the lower 2-byte position of the 1-character symbol contains ASCII \0. The abit and bbit in the text refer to aval and bval.
  Basis: Placement can be determined from the text of 38.15 B041 alone. The array-size expression ((table_entry_size–1)/4 + 1) implies four symbols per s_vpi_vecval element. Each symbol is 2 bytes, so one element is 8 bytes. Figure 38-8 (B018) and K.2 B097/B098 show that s_vpi_vecval has exactly two fields, the 32-bit values aval and bval. The text names four positions: the most- and least-significant positions of abit and of bbit. A one-to-one mapping to four symbols, at two bytes per symbol, makes those positions the high and low 16 bits of each field. Since aval and bval are the only possible fields for abit and bbit, they are unambiguously identified. The text lists the bytes from high to low, so the “second byte of the pair” is the low byte. It contains ASCII \0 for a one-character symbol. The example code and outputs in B050, B054, and B058 all corroborate the same layout: the first symbol occupies the high 16 bits of aval and the first character occupies the high byte of its pair. For example, in `0(01):?:-`, aval becomes 0x30003031. However, the correction basis does not rely on the example code.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="array-shortreal-field--shortreal取得フィールド"></a>

## ARRAY-SHORTREAL-FIELD — shortreal acquisition field

The description in 38.16 is shortrealvals; the declaration in the same section and K.2 B106 are shortreals. The official header has been checked.

- Source: 38.16, PDF physical page 1108, B018.
- Ledger ID: `SV2023-38.16-EXTRACT-SHORTREAL-ARRAY-FIELD-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- The 2026-10-24 review resolved this issue. For vpiShortRealVal, read num float values through shortreals, the union member in s_vpi_arrayvalue. shortrealvals in the main text is read as shortreals.
  The description of vpiShortRealVal in 38.16 B018 says that the value is stored in the *shortrealvals field of the union. However, declaration B016 in the same section and the definition of s_vpi_arrayvalue in normative header K.2 B106 give the float member of the union only as `float *shortreals`. The name shortrealvals appears only in 38.16 B018 and 38.35 B017 throughout the text. The declaration and header match, and since there is only one float member corresponding to the 'union field' mentioned in the text, the misspelling can be uniquely corrected.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="put-array-shortreal-field--shortreal設定フィールド"></a>

## PUT-ARRAY-SHORTREAL-FIELD — shortreal setting field

The description in 38.35 refers to shortrealvals, while the declaration and K.2 B106 refer to shortreals. The official header has been checked.

- Source: 38.35, PDF physical page 1130, B017.
- Ledger ID: `SV2023-38.35-EXTRACT-PUT-SHORTREAL-FIELD-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- The 2026-10-24 review resolved this issue. For vpiShortRealVal, pass the num float values to be set through shortreals, the union member in s_vpi_arrayvalue. shortrealvals in the main text is read as shortreals.
  The description of vpiShortRealVal in 38.35 B017 uses the spelling *shortrealvals. In the declaration B015 in the same section, in 38.16 B016, and in the normative header K.2 B106, the only float member in the s_vpi_arrayvalue union is consistently declared as `float *shortreals`. The spelling shortrealvals occurs only in 38.16 B018 and here, and differs from the declaration. For the same reason as ARRAY-SHORTREAL-FIELD, shortreals can be uniquely corrected.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="assertion-system-fail-action-event--失敗アクションのイベント"></a>

## ASSERTION-SYSTEM-FAIL-ACTION-EVENT — event of the fail action

The description of the system fail action enable/disable callback in 39.4.1 mentions success evaluation. 39.4.2/39.5.1 success/failure distinction must be aligned.

- Source: 39.4.1, PDF physical page 1150, B003.
- Ledger ID: `SV2023-39.4.1-EXTRACT-SYSTEM-DISABLE-FAIL-TEXT`.
- Source: 39.4.1, PDF physical page 1150, B003.
- Ledger ID: `SV2023-39.4.1-EXTRACT-SYSTEM-ENABLE-FAIL-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Resolved on 2026-10-24. The reviewers read cbAssertionSysEnableFailAction and cbAssertionSysDisableFailAction as callbacks that report when execution of fail actions is enabled or disabled system-wide for assertions. A fail action is the action executed when an assertion fails. The reviewers treat the phrase “vacuous and nonvacuous success” as text copied from the pass-action entries. They apply no condition involving success to the fail-action callbacks.
  Only the descriptions of cbAssertionSysEnableFailAction and cbAssertionSysDisableFailAction in 39.4.1 B003 say that fail actions are enabled or disabled for “vacuous/nonvacuous success.” The provisions defining the same operation consistently omit any condition about success. The system controls vpiAssertionSys{Enable,Disable}FailAction in 39.5.1 B003 specify only whether assertion fail actions execute. The per-assertion callbacks cbAssertion{Enable,Disable}FailAction (39.4.2 B008) likewise refer simply to the fail action of that assertion. $assertcontrol's FailOn/FailOff (20.11 B035, including the default $error) is the same. A fail action, or fail statement, is executed on failure (16.3 B010). The standard defines no fail action that runs on success, so the qualifying phrase has no referent. This qualifier appears to have been copied from the pass-action entries that immediately follow (39.4.1 B003 and PassOn/PassOff in 20.11 B035). In either reading, the trigger for the callback (enabling or disabling the fail action) remains unchanged. Since the definition side is consistent, this is resolved. Section 39.4.1 still has status in_progress because ASSERTION-SYSTEM-OFF-CALLBACKS has a keep decision.
  Updated the requirement statement, source note, and section ledger to resolve the interpretation deferral on this point. The section remains `in_progress` due to another unresolved issue. An independent verification agent reviewed this judgment. It does not constitute an official IEEE correction or interpretation.

<a id="assertion-system-off-callbacks--停止中のアサーションコールバック"></a>

## ASSERTION-SYSTEM-OFF-CALLBACKS — Assertion Callbacks During Suspension

Distinguish between the new callback suspension description in 39.4.1 and the scope in 39.5.1 that maintains active trials and existing callbacks. A new registration and an actual invocation are counted separately.

- Source: 39.4.1, PDF physical page 1150, B003.
- Ledger ID: `SV2023-39.4.1-EXTRACT-SYSTEM-OFF-CALLBACK-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- The issue remained open after the 2026-10-24 review. What is missing is normative text specifying whether the following callbacks are invoked while execution is stopped. (1) Those originating from trials active before suspension (e.g., cbAssertionSuccess/Failure/Step). (2) Those not belonging to a trial (e.g., lock/unlock, action control). The statement in 39.5.1 that existing callbacks are unaffected shows that their registrations persist. It does not say whether the callbacks are invoked.

<a id="coverage-module-macro-name--モジュール範囲マクロ名"></a>

## COVERAGE-MODULE-MACRO-NAME — Module Scope Macro Name

SV_MODULE_COV in 40.3.2.1 differs from SV_COV_MODULE in 40.3.1/Table 40-2.

- Source: 40.3.2.1, PDF physical pages 1159, 1160, B013, B014.
- Ledger ID: `SV2023-40.3.2.1-EXTRACT-MODULE-SCOPE-MACRO-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Reassessment on 2026-10-24 (resolved). In 40.3.2.1, SV_MODULE_COV in the prose on scope refers to `` `SV_COV_MODULE ``, defined in 40.3.1. Use `` `SV_COV_MODULE `` for module-only scope, which excludes descendant instances. There is no requirement for a separate predefined macro named SV_MODULE_COV.
  Evidence. SV_MODULE_COV occurs only twice in the entire standard, in 40.3.2.1 B013 and B014, and is never defined. The predefined macro for module scope is `` `SV_COV_MODULE `` (value 10) in 40.3.1 B005. It appears four times in the full text. Table 40-2 (B018) and the example in Figure 40-1 (B032) within 40.3.2.1 use this spelling. B013 and B014 also spell the companion macro `` `SV_COV_HIER `` as defined. The predefined scope macros share the SV_COV_ prefix. The definition in 40.3.1, the table and the example agree. Read the spelling in the prose as `` `SV_COV_MODULE `` and do not add another predefined macro.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="current-coverage-return-text--現在値と最大値の戻り値"></a>

## CURRENT-COVERAGE-RETURN-TEXT — return value of current value and maximum value

The definition of current coverage count and percentage in 40.3.2.3 repeats the maximum possible coverage count in the explanation of positive return values. Affects the expected value of partial coverage.

- Source: 40.3.2.3, PDF physical page 1162, B007.
- Ledger ID: `SV2023-40.3.2.3-EXTRACT-CURRENT-VERSUS-MAX-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Resolved on 2026-10-24. A positive return value pos_num from $coverage_get counts items of the requested type already covered in the specified hierarchy. It represents the current coverage level. Not the maximum possible coverage count. The meanings of negative values and 0 remain as in B007.
  Basis: within 40.3.2.3, B003, B004, and B005 are consistent with each other. B003 defines $coverage_get as a function to obtain the current coverage value. B004 specifies coverage% = $coverage_get()/$coverage_get_max()×100. B005 explicitly gives the return value the same form as $coverage_get_max (40.3.2.2), while defining pos_num as the current coverage level, the number of items already covered. The items with positive values in B007 can be read as identical to the wording of B004 in 40.3.2.2, and the part mentioned as replaced by B005 is copied. Read literally, B007 would make $coverage_get return the same value as $coverage_get_max. The percentage in B004 would always be 100%, contradicting B003 and B005. This is resolved because B005 itself specifies the interpretation of B007's type (-2/-1/0 are common, positive values are current values). The meaning of -2/-1/0 remains unchanged.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="fsm-state-value-argument--fsm状態値api引数"></a>

## FSM-STATE-VALUE-ARGUMENT — FSM state value API argument

Clause 40.5.2 describes the second argument of vpi_get_value as a state handle. Clause 38.15 and K.2 B162 require a p_vpi_value argument.

- Source: 40.5.2, PDF physical page 1169, B044, B045.
- Ledger ID: `SV2023-40.5.2-EXTRACT-FSM-STATE-VALUE-CALL-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- The 2026-10-24 review resolved this issue. Retrieve the value of an FSM state with vpi_get_value(fsm_state_handle, value_p). The first argument is the FSM state handle and the second is the usual p_vpi_value. The result is stored in s_vpi_value as specified in 38.15.
  The normative definition of vpi_get_value is consistent between 38.15 and the official header in K.2 B162. 38.15 B004, B006, B008, and B009 give a void return type, vpiHandle obj as the first argument, and p_vpi_value value_p as the second. The application allocates the s_vpi_value that receives the value (B011). The prototype in K.2 B162 also takes (vpiHandle expr, p_vpi_value value_p). C has no overloads. 40.5.2 B002 adds a property for vpi_get. It defines no new calling convention. The first argument fsm_state_handle in 40.5.2 B044 identifies the object whose value is retrieved. The statement in B045 that the routine returns the state value must therefore mean it is returned through value_p. Since the second argument 'state-handle' does not constitute a handle type, it is judged to be a misprint of a pointer to a value structure. The value format follows the format rules of 38.15 (B013, B014), and no new requirement is added.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="vpi-coverage-save-constant--カバレッジ保存定数名"></a>

## VPI-COVERAGE-SAVE-CONSTANT — Name of the coverage-save constant

Section 40.5.3 uses coverageSave, whereas 40.5.1 and M.2 B068 define vpiCoverageSave. The declaration has been cross-checked against the official header.

- Source: 40.5.3, PDF physical page 1169, B005, B006, B007.
- Ledger ID: `SV2023-40.5.3-EXTRACT-VPI-COVERAGE-SAVE-NAME-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- The 2026-10-24 review resolved this issue. In 40.5.3, coverageSave refers to vpiCoverageSave, the constant defined in 40.5.1 and M.2. Use vpi_control(vpiCoverageSave, <coverageType>, name) to save coverage. Its semantics follow $coverage_save.
  The name coverageSave occurs only once in the entire standard, in 40.5.3 B006. B007 continues the same sentence and refers explicitly to the item defined in 40.5.1. The coverage-control constant in 40.5.1 B002 is vpiCoverageSave. The official header in M.2 B068 also defines vpiCoverageSave (755). The parallel description of the merge operation in 40.5.3 B009 uses vpiCoverageMerge, consistent with its definition. Additionally, coverageSave is not a bracketed substitution item like <coverageControl> in B003 and B004. Both definitions (40.5.1 and M.2) agree, so read the name as vpiCoverageSave.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="bind-semicolon-grammar--bindの終端セミコロン"></a>

## BIND-SEMICOLON-GRAMMAR — terminating semicolon for bind

A.1.4 adds a semicolon after bind_instantiation, but each alternative syntax in A.4.1 also has a terminating semicolon. Since expansion would result in duplication, the applicability relationship with the main syntax of 23.11 must be determined.

- Source: A.1.4, PDF physical page 1177, B003.
- Ledger ID: `SV2023-A.1.4-EXTRACT-BIND-INSTANCE-GRAMMAR`.
- Source: A.1.4, PDF physical page 1177, B003.
- Ledger ID: `SV2023-A.1.4-EXTRACT-BIND-SCOPE-GRAMMAR`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Still open after review on 2026-10-24. The review needs normative text showing that one ';' terminates a bind_directive, such as a BNF correction, a note in A.10, or an official erratum. Currently, supporting a single ';' relies only on informative examples and inference from the explanation in 23.11 B008.

<a id="sequence-copyout-direction--シーケンスのコピーアウト方向"></a>

## SEQUENCE-COPYOUT-DIRECTION — copyout direction for sequences

F.4.1.1 specifies inout/input for the prohibition on duplicate actual arguments, while 16.8.2 specifies inout/output. Do not impose an additional restriction on input arguments.

- Source: F.4.1.1, PDF physical page 1244, B008.
- Ledger ID: `SV2023-F.4.1.1-EXTRACT-ACTUAL-DISTINCT-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Resolved on 2026-10-24. The reviewers read 'input' in F.4.1.1 B008 as a typo for 'output', restating the rule in 16.8.2 that the actual arguments bound to inout/output local-variable formals must be distinct. Consequently, the results of the copy-out assignments in 6(b) and 6(c) are independent of their order. No distinctness constraint is imposed on actual arguments of input formal arguments.
  On physical page 1244 of the PDF, F.4.1.1 B008 cites 16.8.2 and requires a_f ≠ a_f' for distinct local-variable formal arguments f and f' with direction inout or input. Text extraction incorrectly changed ≠ to =. The text then concludes that changing the order of the assignments in 6(b) and 6(c) does not change the result. This paragraph explicitly presents itself as a restatement of 16.8.2. The cited passage, 16.8.2 B012, makes it an error to bind the same local variable to two or more local-variable formals with direction inout or output. Only 6(b) (inout) and 6(c) (output) produce copy-out assignments (F.4.1.1 B007); input (6(a)) does not produce assignments. The actual argument for input may be any expression (16.8.2 B012 requires a reference to a local variable only for inout/output). Requiring the inputs to be distinct does not prevent two outputs from sharing the same actual argument, so the paragraph's conclusion does not follow. The reading that matches the referent and supports the conclusion is limited to inout or output, so the issue is resolved. No new restriction applies to input arguments.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="vacuity-next-index--nexttimeの非空虚性の添字"></a>

## VACUITY-NEXT-INDEX — index for evaluating nonvacuity of nexttime

The spelling nextime and the unbound index i in F.5.3.3 must be cross-checked against nexttime and index 1 in F.5.3.1.

- Source: F.5.3.3, PDF physical page 1251, B002.
- Ledger ID: `SV2023-F.5.3.3-EXTRACT-NEXT-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Resolved on 2026-10-24. The property nexttime P is nonvacuous when |w|>0 and P is nonvacuous on the suffix w^{1..}. The spelling nextime is read as nexttime; the unbound i is treated as the subscript 1 of the same suffix as in F.5.3.1 nexttime.
  On physical PDF page 1251, the nexttime row in F.5.3.3 B002 uses the spelling 'nextime', leaves the suffix index i unquantified, and gives the condition |w|>0. Other lines using i all bind i in forms such as 'there exists an i', but this line lacks that binding. F.5.3.1 B013 (PDF page 1250) defines neutral satisfaction of nexttime as |w|=0 or satisfaction of P on w^{1..}. nexttime therefore uses only the suffix beginning at index 1. For the other operators in F.5.3.3, including |->, until, and always, nonvacuity is also defined on the same suffix used for neutral satisfaction. The |w|>0 in the nexttime line corresponds to negating the |w|=0 branch in F.5.3.1, and the remaining branch's suffix is uniquely determined as 1. The spelling 'nextime' is a typo for the nexttime form in F.3.2 B009 (reserved word nexttime). This corresponds to cases where the subscript can be uniquely recovered from the definition of the same concept (F.5.3.1).
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="local-accept-context--accept_on式のローカル文脈"></a>

## LOCAL-ACCEPT-CONTEXT — local context of accept_on expression

The second branch of accept_on in F.5.6.1 omits the local context L0. The relationship between the first branch and surrounding definitions needs explanation.

- Source: F.5.6.1, PDF physical page 1255, B007.
- Ledger ID: `SV2023-F.5.6.1-EXTRACT-ACCEPT-CONTEXT-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Resolved on 2026-10-24. Read the second branch of accept_on (b) P as w^{0,i-1}T^ω, L0 ⊨ P. Evaluate P under the same input context L0 as in the first branch.
  F.5.6.1 B002 introduces the local-variable contexts L0 and L1. In B007, each satisfaction rule for an unclocked property P passes the context in the form “w, L0 ⊨ …”. The first branch of accept_on is also w, L0 ⊨ P, but the second branch is w^{0,i-1}T^ω ⊨ P with no context (confirmed on PDF 1255). F.5.6.1 defines a relation without an explicit context only for the clocked property Q in the first case of B007, where the context is empty ({}). It gives no such definition for the unclocked P. The context-free definition in F.5.3.1 assumes there are no local variables (F.5.3.1 B002), so it cannot be applied to P when P has local variables. The analogous truncation at a top-level disable iff (B004 and B005) passes the same L0 to the extended prefix w^{0,i-1}⊥^ω. 16.12.14 also only prohibits references to local variables in the abort condition and does not state that it changes the context of the operand P. Only L0 makes the relation well-defined and agrees with the first branch and the surrounding expressions. There is no support for alternatives such as the empty context {}.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="local-property-disabled-marker--ローカル宣言式のdisabled記号"></a>

## LOCAL-PROPERTY-DISABLED-MARKER — disabled symbol of a local declaration expression

There is a superscript d for the top-level disabled relationship on a declaration expression handling a normal property P in F.5.6.1. The inconsistency with surrounding normal satisfaction relationships is deferred.

- Source: F.5.6.1, PDF physical page 1255, B007.
- Ledger ID: `SV2023-F.5.6.1-EXTRACT-LOCAL-DECLARATION-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Reconsideration (resolution) on 2026-10-24: w, L0 ⊨ (t v; P) is equivalent to w, L0\v ⊨ P (normal neutral satisfaction with v removed from the context). Treat the superscript d on the right-hand side as a typo and do not apply the top-level disabling relationship.
  Basis: The expression (t v; P) in F.5.6.1 B007 has a superscript d on the satisfaction symbol of the right-hand side in PDF 1255. B005 defines the superscript-d disabling relation only for top-level T/U. Its first case states that for T = P, an ordinary property without disable iff, w, L0 ⊭^d T. The disabling relation therefore never holds in this case. Reading literally, properties with local variable declarations would never be satisfied. This conflicts with the surrounding type, which states that the relationship does not change when the declaration expression removes v from the context. The same pattern appears in the top-level rules (both sides use ⊨ in B004 and ⊨^d in B005) and in the nonvacuity rule for local variables in F.5.6.3 B002 (both sides use non). Only the reading that uses the same relationship on the right-hand side as the left-hand side relationship (⊨) is consistent with the surrounding definitions and can be uniquely restored.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="past-gated-grouping--past式のゲートの括弧"></a>

## PAST-GATED-GROUPING — parentheses for $past expressions

Equation F.6.2 has an unclosed parenthesis and can be read as applying the repetition to e2 alone rather than to the entire c&&e2. The definition of gated clock in 16.9.3 must be cross-checked.

- Source: F.6.2, PDF physical page 1256, B002.
- Ledger ID: `SV2023-F.6.2-EXTRACT-PAST-EQUATION-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Resolved on 2026-10-24. For n≥1, if some index i with 0≤i<j satisfies w^{i,j} ⊨ ((c && e2) ##1 (c && e2)[=n-1] ##1 1), then $past(e1,n,e2,c)[w^j] = e1[w^i]. That is, it takes the value of the character that occurred n times before j with respect to the gated clock c && e2. If no such i exists, evaluate e1 with the initial value.
  On PDF page 1256, F.6.2 B002 prints w^{i,j},{},{} ⊨ ((c && e2) ##1 (c && e2[=n-1] ##1 1) with one closing parenthesis missing. In the abstract syntax, [=m] is defined only for Boolean b (F.3.4.2.3 B002), and && is not a sequence operator (F.3.2 B004). The reviewers therefore read 'c && e2[=n-1]' as applying [=n-1] to the Boolean expression c && e2 as a whole. A.2.10 likewise attaches boolean_abbrev to the entire expression in expression_or_dist [boolean_abbrev]. Every placement of the missing parenthesis that yields a well-formed expression has the same meaning as (c && e2) ##1 (c && e2)[=n-1] ##1 1, because concatenation with ##1 is associative. In this sequence, c && e2 holds at i, holds exactly n-1 times from i+1 through j-1, and is unrestricted at j. Thus i is the position of the nth gated clock tick strictly before j. This matches the following description. Clause 16.9.3 B029 selects the kth strictly earlier time step at which ev iff expression2 occurred. Clause 16.9.3 B041 and B045 sample on the clock gated by expression2. F.3.1 B004 gives τ(e iff b) = τ(e) && b. The grammar rules out applying the repetition to e2 alone.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="past-global-index--past_gclkの条件と添字"></a>

## PAST-GLOBAL-INDEX — condition and index for $past_gclk

F.6.2 defines non-negative j, then uses j<0 as a condition, while the right-hand side uses the unbound i-1.

- Source: F.6.2, PDF physical page 1256, B002.
- Ledger ID: `SV2023-F.6.2-EXTRACT-PAST-GLOBAL-INDEX-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Resolved on 2026-10-24. For 0<j<|w|, take $past_gclk(e)[w^j] = e[w^{j-1}], the value at the preceding global clock tick. For j=0, evaluate e using the variable's initial value.
  F.6.2 B002 first restricts j to 0≤j<|w|, then says that if j<0, $past_gclk(e)[w^j] = e[w^{i-1}]. The reviewers verified that wording on PDF page 1256. This condition never holds, and i on the right-hand side is also unbound. Since the following clause separately defines the case j=0, the scope of the first rule is limited to 0<j<|w| only. The value is determined from the subsequent description. Clause 16.9.4 B006 equates $past_gclk(v) with $past(v,,,@$global_clock). Clause 16.9.4 B002 specifies the value at the preceding global clock tick. Under F.3.1 B004, every clocking event occurs at a tick of the global clock. Since τ($global_clock)=1, each character corresponds to one tick. Substituting n=1, e2=1, and c=1 into the general $past rule in F.6.2 yields i=j-1, allowing the right-hand side e[w^{j-1}] to be uniquely reconstructed.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="future-global-index--future_gclkの添字"></a>

## FUTURE-GLOBAL-INDEX — subscript of $future_gclk

F.6.3 defines j, but the right-hand side is the unbound i+1. A separate rule records that the value at the last position of a finite word is undefined.

- Source: F.6.3, PDF physical page 1256, B002.
- Ledger ID: `SV2023-F.6.3-EXTRACT-FUTURE-INDEX-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Resolved on 2026-10-24. For 0≤j<|w|-1, take $future_gclk(e)[w^j] = e[w^{j+1}], the value at the next global clock tick. The value at the last position of a finite word remains undefined.
  Basis: F.6.3 B002 binds j to 0≤j<|w|-1, but the right-hand side is the unbound e[w^{i+1}] (PDF 1256). 16.9.4 B008 defines $future_gclk(v) as the sampled value at the next global clock tick. F.3.1 B004 specifies that each character is one tick of the global clock, so the next tick corresponds to character j+1. The upper bound |w|-1 on j is exactly what keeps j+1 within the word. This agrees with the following sentence, which leaves the value at the last position of a finite word undefined. Derivations such as $rising_gclk in F.3.4.4 B001 also use $future_gclk as the value for the next character. Therefore, i+1 can be uniquely restored from j+1.
  The requirement text, source notes and clause register were updated, and the clause was marked complete. An independent verification agent reviewed this interpretation. It is not an official IEEE correction or interpretation.

<a id="dpi-signed-bits-macro--dpiの符号拡張マクロ"></a>

## DPI-SIGNED-BITS-MACRO — DPI sign-extension macro

H.10.1.2 and I.3 determine the sign bit for N-bit extraction as bit N. Unlike the normal sign position N-1 for N bits, both sources use the same expression. Note also the domain of definition for C's shift expression.

- Source: H.10.1.2, PDF physical page 1276, B008.
- Ledger ID: `SV2023-H.10.1.2-EXTRACT-SIGNED-TEXT`.
- Source: I.3, PDF physical page 1295, B018.
- Ledger ID: `SV2023-I.3-EXTRACT-SIGNED-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Still open after review on 2026-10-24. What is missing is normative prose defining the result of SV_GET_SIGNED_BITS, particularly which bit is treated as the sign, or an official IEEE erratum. Even now, a test can check the literal expression in the header (its token sequence), but it cannot use the result of sign extension as the pass/fail criterion. There is a separate unresolved issue because -1<<N in SV_MASK has undefined behavior in C.

<a id="dpi-get-user-data-return--ユーザーデータ取得の戻り値"></a>

## DPI-GET-USER-DATA-RETURN — Return value when retrieving user data

The comment in I.3 is 0 on success, while H.9.3 is the retrieved non-NULL data pointer. Setting 0 as the success value would lose the meaning of the retrieval API.

- Source: I.3, PDF physical pages 1298, 1299, B047, B048.
- Ledger ID: `SV2023-I.3-EXTRACT-GET-DATA-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- Reconsideration (resolution) on 2026-10-24: svGetUserData returns void*. Return NULL on error or if svPutUserData has not been called. On success, returns the non-NULL user data pointer saved by svPutUserData. The 'Success 0' in I.3 is read in accordance with H.9.3 B017.
  The comment in I.3 B047 specifies NULL on error and 0 on success. Since the return type is void*, 0 and NULL denote the same null pointer value. Taken literally, success and error cannot be distinguished, and it contradicts the beginning of the same comment (retrieving the user data pointer saved by svPutUserData). In the same annex, I.3 B046, the comment on svPutUserData advises against using 0 (NULL) for userData because that would make errors from svGetUserData indistinguishable from a stored value. This note is meaningful only when the userData saved on success is returned as-is. H.9.3 B017 explicitly states that it returns a non-NULL user data pointer on success for the same declaration. H.9.3 B004 also describes it as a mechanism for later retrieval of put/get. The "0 upon success" in B047 can be read as a copy of the preceding svPutUserData wording (B046: -1 on error, 0 on success). I.3's own B046 and B047 opening, and H.9.3 are consistent, so the literal reading does not hold within I.3 and is resolved. Section I.3 nevertheless remains in_progress because DPI-SIGNED-BITS-MACRO still has a keep decision.
  Updated the requirement statement, source note, and section ledger to resolve the interpretation deferral on this point. The section remains `in_progress` due to another unresolved issue. An independent verification agent reviewed this judgment. It does not constitute an official IEEE correction or interpretation.

<a id="distribution-c-width--乱数アルゴリズムのc整数幅"></a>

## DISTRIBUTION-C-WIDTH — C integer width of the random number algorithm

N.2 uses long and LONG_MIN/LONG_MAX, signed multiplication, and a union of unsigned and float. Do not treat results from compiling the code as written on an arbitrary C host as the expected result without a fixed-width interpretation consistent with the 32-bit, cross-implementation reproducibility requirement in 20.14.1.

- Source: N.2, PDF physical page 1343, B034.
- Ledger ID: `SV2023-N.2-EXTRACT-SEED-UPDATE-TEXT`.
- Status: the clause is marked `in_progress`. Approval of the test mapping for this row is pending. Update the entry once the applicable formal definition and the evidence for applying it have been established.
- The issue remained open after the 2026-10-24 review. It requires either normative text specifying the integer model used to evaluate the C code in N.2 or an official interpretation. Examples include treating long and unsigned as 32-bit types, wrapping signed arithmetic modulo 2^32, and taking LONG_MIN and LONG_MAX to be the 32-bit limits. Currently, only what can be inferred from reproducibility and 32-bit results is available.

## Limitations in corrections and records during extraction

The upper limit of 'operators are at most 3 characters' constructed from the overview of 5.5 is not adopted.
The formal grammar includes the four-character operators `<<<=` and `>>>=`. The requirement follows that grammar.
For Annex A, the reviewers corrected the optional lifetime in wildcard module declarations and the empty parameter list `#()`.
Reviewers checked macro names and structure fields against Annexes K and M. They also checked formulas against the rendered PDF pages.

The requirement ledger includes the occurrence locations of requirement statements, verification items by condition, and specific observation cases for initial registration.
A count of registered rows cannot establish the number of semantically distinct requirements in the full standard.
`recommendation` is a recommendation and is distinguished from mandatory errors.
Do not invent a single expected result for unspecified order, undefined behavior, or implementation-dependent behavior.
Mechanical inspection of source blocks, hashes, and cross-references does not prove correctness of interpretation or decomposition granularity.
Auditing is confirmation by AI and is not approval by an independent person.
