# IEEE 1800-2023 verification case study

[日本語](README.ja.md)

This case study treats the SystemVerilog language standard as a specification. It documents how requirements were extracted, mapped to existing tests, independently reviewed, and linked to verification evidence. Counts, tool versions, and review status apply to the dates given in each document. For the workflow and worked examples used in product development, see [Handbook home](../../README.md).

## Reading guide

Start with [From specification to sign-off](../method/spec-to-verification-method.md) for the overall method. [Glossary](../glossary.md) and [FAQ](../faq.md) explain terms and metrics. Read the case-study documents in the following order.

1. [Verification workflow used in the case study](requirements-to-tests-method.md) traces the path from IEEE 1800-2023 to individual requirements, tests, and supporting evidence.
2. [Requirement extraction and register review](requirement-extraction.md) and [Open interpretation issues](requirement-extraction-notes.md) explain how to split requirements and handle ambiguous provisions.
3. [Coverage measurement rules](coverage-rules.md) describes design and execution coverage, checking evidence against the current revision, and assessing requirements that need multiple tests.
4. Reports on test mapping and new tests
   - [Mapping existing tests (20% milestone)](existing-test-matching-20percent-20261023.md)
   - [Annex headers, VPI tests, and requirement mappings](header-vpi-tests-and-matching-20261023.md)
   - [Generated tests for reserved words](keyword-tests-20261024.md)
   - [New tests for unmapped requirements (50% milestone)](gap-tests-20261024.md)
   - [New tests for unmapped requirements, second round](gap-tests-2-20261024.md)
   - [Mapping unregistered tests](existing-test-matching-unregistered-20261025.md)
5. [Findings from successive verification reviews](existing-test-matching-review-20261022.md) and [Differences between simulator behavior and the standard](simulator-differences.md) document issues found by independent review.
6. [Reviewing disagreements with a comparison simulator](lyra-disagreement-review-20261025.md) shows how a simulator discrepancy prompted a fresh check of the expected output against the standard.

For a product, also consult [Review of verification gaps](../method/verification-gap-review.md), [Verification scope template](../templates/verification-scope.md), and [Sign-off record](../templates/signoff-record.md). Use [Guide in the handbook README](../../README.md#the-verification-workflow) to find guides for a particular verification technique.

## Source revisions and synchronization points

The case-study documents were last imported from kirimasim-tests at [`0da4f2fc`](https://github.com/kurochan001/kirimasim-tests/commit/0da4f2fc247bfcee27fc407b8ef0cd8d8f768dfc) on 2026-10-26. The reference tools were synchronized to [`3faf239`](https://github.com/kurochan001/kirimasim-tests/commit/3faf239af2614fd8d65cf31c54b0f297108704dd) from 2026-10-25. The figures below use upstream revision [`5fb3c45d`](https://github.com/kurochan001/kirimasim-tests/commit/5fb3c45d73e4946d99690389752b82c86eecaa50), checked on 2026-10-26. The general workflow and worked examples include revisions and additions specific to this handbook. See [PROVENANCE.md](../../PROVENANCE.md) for the sources and the scope of the updates.

<a id="適用範囲と確認記録"></a>

## Scope and verification record

- **Applying the method to IEEE 1800-2023**. We applied the method to the public test suite [kirimasim-tests](https://github.com/kurochan001/kirimasim-tests), using the SystemVerilog standard as the specification for extracting requirements, mapping them to tests, and tracking verification status. [Upstream figures (`5fb3c45d`)](https://github.com/kurochan001/kirimasim-tests/blob/5fb3c45d73e4946d99690389752b82c86eecaa50/docs/behavior-coverage-summary.md) gave the following figures when checked on 2026-10-26.
  - The review covered all 1,740 sections and recorded 12,319 requirement rows.
  - A total of 10,209 requirements map to tests (82.87% provisional design coverage), and 5,639 have passing execution evidence (45.77% provisional execution coverage). In the main text (Clauses 1–40, 9,486 requirements), provisional design coverage was 82.57% (7,833 requirements) and provisional execution coverage was 39.69% (3,765 requirements). Both percentages are provisional because the denominator has yet to be approved.
  - Of 7,144 tests, 4,730 have a registered requirement mapping and 2,414 have none. A test counts as registered when at least one requirement mapping has been verified. This does not certify review of the entire test.
  - New tests were written for requirements with no mapped test. From 2026-10-24 to 2026-10-26, each range was reviewed separately, and only tests approved by someone other than their author were incorporated. Across the first two rounds, 1,530 of 1,586 tests passed. The project incorporated 1,527 tests and identified 56 defective tests.
  - At documentation revision `0da4f2fc`, 277 tests had previously relied on the standard alone. Because Icarus Verilog 13.0 reproduced the expected results, that evidence was added to their `:oracle:` metadata.
  - The nightly regression records include Lyra alongside Icarus Verilog, Verilator, and kirimasim. The review also tried nvc, then removed it because it supported too little of the required functionality. Tests whose expected results might conflict with the standard were recorded as candidates for exclusion.
  - 19 open interpretation issues affecting 21 requirement rows. Completion of the source review is tracked separately from resolution of interpretations and approval of the denominator.
  - The new tests and proposed mappings above were incorporated after an independent reviewer checked the author's work. This review did not cover every test in the suite in full.

- **Reference tools for the case study** includes the mapping kit, generated-test framework, and reference implementations for the register and metrics used in this case study. The tools assume the kirimasim-tests directory layout. To run them, use the upstream layout described in [tools/README.md](../../tools/README.md).

## Technical note: verifying the language used for verification

SystemVerilog is used to design and verify integrated circuits. This case study takes the language standard as its specification and tests how SystemVerilog implementations behave. A team can use its verification process to investigate the tools on which that same process depends.

Applying a method to your own development work and feeding the findings back into the method is a form of **Dogfooding**. The term means using the product or tool you build in your own work. See [Microsoft’s use of the term](https://www.microsoft.com/en-us/copilot/blog/2012/07/25/keep-track-of-your-work/). The work provided concrete reasons to revisit how requirements are split, how tests are mapped, which evidence supports an expected result, and how uncovered requirements are handled.

Thinking of a tool used to build another tool also brings to mind a **Compiler-compiler**. A compiler-compiler generates a parser or another language-processing component from a description of a language. [GNU Bison](https://www.gnu.org/software/bison/) is one such parser generator. The case study applies a specification-to-requirements, tests, and evidence workflow to language implementations. The resulting findings inform further revisions to the verification method itself.
