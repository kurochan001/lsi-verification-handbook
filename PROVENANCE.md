# Provenance and revision history

[日本語](PROVENANCE.ja.md)

The original material and tools in this repository were copied from [kirimasim-tests](https://github.com/kurochan001/kirimasim-tests). The first import used commit `c88b0c3` (2026-10-24). When upstream materials changed, we imported fresh copies from the commits listed in the table.
We updated the relative Markdown links when copying the files. Links to material included here now use relative paths to its new location. Links to material outside this repository point to the corresponding commit in the upstream repository.
`README.md`, `docs/case-study-ieee1800/README.md`, `tools/README.md`, `PROVENANCE.md`, `.gitignore`, `docs/templates/`, `examples/`, and `.gitlab-ci.yml` (removed 2026-10-31) were written for this repository, except for the external SoCLib sources added later. The generalized method guide includes the following additions and revisions.

## Upstream provenance and current verification evidence

We record the revision copied from upstream, the additions and changes made locally, and the revision and scope of each verification run.

```mermaid
flowchart TD
  accTitle: Upstream provenance and current verification evidence
  accDescr: We record the revision copied from upstream, the additions and changes made locally, and the revision and scope of each verification run.
  U["Upstream path and commit"] --> C["Imported documents and reference tools"]
  N["Examples written for this repository"] --> L["Record of local additions and changes"]
  C --> L
  L --> R["Source, configuration, and tool versions used for the run"] --> E["Verification scope, results, and remaining limitations"]
```

The diagram shows how these records relate. Historical measurements and pass records describe the revision tested at the time. They do not record a rerun on the current revision.

## Additions and revisions made in this repository

- On 2026-12-04 the repository was renamed from `lsi-verification-method` to `lsi-verification-handbook`. The README, methodology guides, runnable examples, case studies and templates now have linked English and Japanese editions. Diagram labels and descriptions are available in both languages.

- We added [Dedicated FPGA CI](.github/workflows/fpga.yml) and [`run_fpga.py`](tools/run_fpga.py) on 2026-12-03. The workflow verifies the existing pinned OSS CAD Suite distribution, checks functional behavior at RTL and after mapping for the unmodified and mutated designs, checks detection of the faulty implementation, runs place-and-route with two seeds each, and checks the bitstreams and evidence. We added the board sources and their dependency on the existing self-checking circuit to the dependency ledger. The physical board had not been tested, and the integrated regression and lint counts were unchanged. The Actions run history shows whether the new automation passed.

- We added [FPGA verification workflow](docs/method/fpga-verification.md) and [Hands-on iCEBreaker exercise](examples/manual-fpga-icebreaker/README.md) on 2026-12-03. We reused the existing self-checking ALU and added a board-level top, pin and clock constraints, a testbench that judges results at the board pins, and instructions for implementing the correct and mutated designs on an FPGA and checking them on hardware. We checked pin numbers and expected signatures against the official iCEBreaker board documentation, IceStorm pin data, and official nextpnr documentation. At the time of this entry, simulation of the new RTL, synthesis, place-and-route, bitstream generation, and physical board testing had not been run. These results are reported separately from the existing regression and lint totals.

- `docs/method/spec-to-verification-method.md` remains derived from the file identified in the table below. In `3142ad7` we added design, verification, and manufacturing checks for product development to Section 14.
- The 2026-10-25 review clarified how to distinguish functional coverage from correctness, apply and aggregate results by configuration, document evidence and formal assumptions, assess specification changes, and handle signoff and exception approvals at each development stage. The primary sources confirming the technical roles are shown in Appendix C of the procedure manual. These are proposed procedures for future verification. They have not yet been demonstrated on a semiconductor specification.
- `docs/templates/signoff-record.md` is a template newly created following the revised procedure. `tools/README.md` now lists the destination paths for restoring files upstream, their dependencies, and how to verify them.
- `docs/method/uvm-verification.md` is an application plan for UVM newly written in this repository. By referring to Accellera's official documents and reference implementations, the mapping to requirement IDs, RAL, test completion, and regression determination were organized. Refer to Section 9.7 of the generalized procedure manual and the sign-off records. The UART record example is for explanation and is not evidence of execution.
- `docs/method/feature-interaction-verification.md` is a proposed operational plan for cross-verification of newly written features in this repository. Added goal selection from dependencies, observation of concurrency, ordering, and interruption, higher-order combinations, and measurement of reachability and pass rates. Also mapped UVM implementation descriptions and sign-off records. The guide draws on primary sources from NIST and Accellera. The interaction table and the 12 interrupt-IP goals are planning examples developed for this repository, without a claim of prior application.
- `docs/method/constrained-random-verification.md` is a proposed operational plan for random verification newly written in this repository. Organized constraints and search strategies, generation failures, seeds and reproducibility, regression testing, adjustment of uncovered items, failure minimization, and completion conditions. Referenced primary sources from Accellera and Verilator, and also mapped UVM, cross-verification, and sign-off records. The 9 interrupt executions are planned examples that have not yet been implemented.
- `docs/method/sva-verification.md` is a proposed operational plan for SVA newly written in this repository. Organized assertions, assumptions, coverage, sampling, reset and vacuous pass, and records and completion conditions for simulation and formal verification. The sources include the authors' DVCon paper and primary documentation from YosysHQ and Verilator. We wrote the interrupt checker here as an instructional example. It neither reproduces an example from the standard nor documents use on production IP.
- `docs/method/functional-coverage.md` is a proposed operational plan for covergroup newly written in this repository. Organized the design of bins and crosses from the feature list, sampling, exclusions and thresholds, aggregation of instances and DB, and mapping to judgments. References include primary sources from Accellera, OpenTitan, and Verilator. The collector handling the 16 goals of basic operation uses explanatory code created in this repository.
- `docs/method/formal-verification.md` is a newly written formal verification operational plan for this repository. The material documents assumptions and initial states, abstraction and proof decomposition, safety and liveness, bounded checks and unbounded proofs, counterexamples and reachability, and completion criteria. References primary sources from YosysHQ and YoWASP. This repository supplies the small interrupt model, proof setup, and fault injection. We verified them on the teaching model. These results do not establish their use on product IP.
- We wrote `docs/method/verification-gap-review.md` and `docs/templates/verification-scope.md` for this repository as a procedure for reviewing verification gaps and a template for documenting scope. Expanded areas previously limited to overviews in existing documents into tests, analysis, and completion criteria for lint, reset and X-propagation, CDC/RDC, forwarding, error and recovery, performance, low power, security, code coverage, equivalence, and integration. References primary sources from OpenTitan, Verilator, and Accellera. The additional interrupt tests are an unexecuted plan. No product application is claimed.
- Added dynamic CDC and metastability effect injection that randomly vary synchronization latency to the CDC verification in the same document. We consulted the Siemens author's explanation and semify's public model to distinguish this technique from clock jitter and from changing the number of flip-flop stages between runs. The notes cover the −1/0/+1 model conditions, reconvergence, observations, and checks. The team did not install, reproduce, or test the external model.
- `docs/method/mutation-verification.md` is a proposed operation plan for mutation verification newly written in this repository. Using YosysHQ’s primary MCY documentation, we distinguished testing a verification environment’s detection capability from injecting faults into a safety mechanism. We documented mutation selection, control runs, analysis of missed detections and equivalence, classification, counting, and the evidence to retain. The interrupt confirmation example refers to results from explanatory models recorded in existing SVA and formal verification documents. This does not document an MCY installation or a mutation campaign on a product.
- `docs/method/verification-reduction.md` is a proposed operation plan for verification-scale reduction newly written in this repository. Referenced primary sources from ASTQB and NIST, and organized equivalence partitioning, boundary value analysis, combinatorial strength, representative configurations, regression seed and mutation selection, abstraction, and post-reduction verification of objectives, detection power, and evidence. The three-factor example explains how combinations are selected. It does not report DUT results or a reduction in existing interrupt coverage goals.
- `docs/method/continuous-regression.md` is a newly written operational plan for continuous regression in this repository. Using primary documentation from Cadence and GitLab, we described the roles of vManager/Verisium Manager and CI, total cost, regression stages, manifests and distributed execution, licensing and resources, verdicts, retries, coverage, and evidence. This document proposes an operating procedure. It does not report installing, connecting, or running a production runner or a dedicated verification management product. The GitLab CI/CD explanatory execution examples are recorded in the next section.
- `examples/local-irq-cdc/` and `.gitlab-ci.yml` are independent minimal examples newly implemented in this repository. The example includes an illustrative IRQ circuit, 16 basic behaviors, 12 timing relationships, reset during operation, a CDC delay model, random operation sequences, four mutations, X injection, and a Python runner. It checks eight requirements and 50 goals and includes JUnit results, a manifest, GitLab configuration, and run instructions. Refers to official GitLab and Icarus documentation to verify local operation and judgment in error cases. Registered the example in the GitLab demo on 2026-10-25, and confirmed normal regression and nightly regression with Linux Runner and Debian/Icarus 11, JUnit and artifact storage on failure, MR merge prohibition, and normal recovery. After verification, changed the demo to Public on the same day. The URL and scope of verification are described in [Execution records of the examples](examples/local-irq-cdc/README.md#5-scope-of-verification). These results do not establish a general-purpose version of the upstream tools, application to a product, or sustained nightly operation.
- Treats the case study report and tool code as documentation and reference implementation indicating upstream history. Adding generalized procedure manual items does not mean they can be directly inspected by the current tool.
- In the review revision on 2026-10-26, we added this repository's own snapshot at approval to the matching kit's `propose.py` and `merge.py`. Detect changes in matching proposals, test inputs, and related requirements, and approvals in the old format without snapshots; if there are defects in unmerged approvals, stop without writing to the ledger. Added regression testing to `test_matching_kit.py`, and also updated the review procedure for the README, manual, and Workflow. This correction did not revalidate historical upstream approvals or totals.
- In the document revision on the same day, we corrected the escaping of SVA operators, restoration of `new[3](d)` for dynamic arrays, the distinction between design coverage and execution-confirmed coverage, the total number of tests at the synchronization reference point, the implementation status of random verification examples, and the number of IRQ mutations. The synchronization baseline and source commits in the table below are unchanged. We record these edits as local revisions.
- On the same day, we added Mermaid diagrams and supplementary tables to the README, generalized manual, GitLab execution examples, and the matching kit description. The diagrams cover the overall workflow, UVM connections, SVA sampling, reached versus passed goals, random regression, formal verification, mutation testing, regression reduction, CI, and revision checks at approval. The CDC timing table is an example corresponding to the explanatory model and receiver circuit in this repository. The figures and tables organize existing descriptions and implementations. They do not document new product applications or implement previously missing features.
- On the same day, `docs/glossary.md` and `docs/faq.md` were newly created. Existing manuals, measurement rules, and execution examples are referenced to organize the meaning of terms, selection of verification methods, metrics and completion conditions, and the implemented scope. Official documents from Accellera, YosysHQ, and GitLab are also referenced in the term explanations. This does not involve adding new verification features or product application results.
- As part of the review of Japanese expressions on the same day, the explanations for general documentation, FAQ, glossary, execution examples, and case studies were revised. Notation for verification components and formal verification was unified, and explanations for verification completion, coverage closure, independent review, and vacuous pass were clarified. References to Cadence and Synopsys Japanese documentation used for terminology can be found in the glossary. Code, execution conditions, and numerical results have not been changed.

`examples/local-fifo/` is a random verification example of a FIFO newly created in this repository on 2026-10-26. It includes a synchronous FIFO for explanation, a testbench using an independent reference queue, saving of seeds and all input sequences, requirement and coverage judgment by configuration, detection of three types of mutations, GitLab's 6-configuration matrix regression, and runner self-test. Process execution and log judgment reuse the processing of the existing IRQ example. Referencing GitLab's official matrix and JUnit documentation, smoke and nightly tests for all 6 configurations were confirmed locally. In the GitLab verification MR !2, smoke tests for all 6 configurations and runner self-tests also succeeded with Debian and Icarus 11.0. The URL and scope are documented in [Execution log of the FIFO example](examples/local-fifo/README.md#7-evidence-to-save-and-scope-of-verification). These results do not establish use on a production FIFO or verification of an asynchronous FIFO.

`examples/local-fifo-formal/` is a formal verification example of a FIFO using an open-source tool newly created on 2026-10-26. The existing synchronous FIFO example includes an unbounded control proof, bounded data checks, reachability checks for six goals, counterexamples for three mutations, and a diagnostic for an overly restrictive reset assumption. Refer to official YoWASP and YosysHQ documentation, and record the tool version, actually loaded assert/assume/cover statements, states, logs, and traces. Operation was confirmed locally and in GitLab MR !3; the execution scope, including automatic tool preparation, is documented in [Verification record](examples/local-fifo-formal/README.md#7-record-of-execution-verification). This instructional FIFO is eight bits wide and has depths of one and three. The example does not establish unbounded data integrity or use on a production FIFO.

## Cross-checking with the latest version

At the 2026-10-25 synchronization, we fetched upstream and checked the 32 files then in scope against [`3faf239af2614fd8d65cf31c54b0f297108704dd`](https://github.com/kurochan001/kirimasim-tests/commit/3faf239af2614fd8d65cf31c54b0f297108704dd), the latest commit on `main` at the time. The 4 tool files with changes were updated. Files whose contents did not change retain their previously recorded upstream commit. Later additions and revisions to the general methodology documents are recorded separately above.

This tool update prevents duplicate registration of deferred verdicts with issue numbers, adds guidance for test creation and independent verification, changes the simulator under measurement to Lyra, and allows `IEEE1800_SOURCE` to select the standards-document location.
In `simulator-differences.md`, we also restored the upstream wording at two places where an earlier link rewrite had inadvertently changed an array description and a code example.
In pre-release preparation on 2026-10-25, the explanation for 6.20.5 (module-body specparam) in that document was rewritten to this repository's unique expression. The README also specifies how licensing applies to newly authored work and to material copied or adapted from upstream.

### Documentation and totals update (2026-10-26)

In the `3fb116a` of this repository, five case study documents were imported from the [`0da4f2fc`](https://github.com/kurochan001/kirimasim-tests/commit/0da4f2fc247bfcee27fc407b8ef0cd8d8f768dfc) of kirimasim-tests. The review covers the original procedure, measurement rules, accumulated mapping reviews, simulator differences, and the mapping report for unregistered tests. The table below gives the provenance of 33 files, including those additions. The synchronization baseline for the reference tool remains `3faf239`.

In this document update, the upstream [Aggregation of `b2de3bc5`](https://github.com/kurochan001/kirimasim-tests/blob/b2de3bc5ef17071be53d44c6742700c03b1b12a7/coverage/behavior-summary.json) was read, and the README summary values and the number of test files for measurement rules were updated. The values for chapters 1 through 40 in the main text are calculated by summing the per-chapter counts in the same JSON. The upstream ledger, tests, and tool suite have not been synchronized to this version. Earlier reports retain the revisions and figures recorded at the time.

In GitLab, we confirmed the merge of MRs !2 and !3 into main, and the success of 12 jobs and 90 JUnit tests in main CI #2988462019. Each execution example and README reflect that state. We did not change code, verification conditions, or CI configuration in this update.

## Upstream source or basis for each file

| This repository | kirimasim-tests (source commit) |
| --- | --- |
| `docs/method/spec-to-verification-method.md` | [`docs/spec-to-verification-method.md`](https://github.com/kurochan001/kirimasim-tests/blob/0ccbd37/docs/spec-to-verification-method.md) |
| `docs/case-study-ieee1800/requirements-to-tests-method.md` | [`docs/requirements-to-tests-method.md`](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/requirements-to-tests-method.md) |
| `docs/case-study-ieee1800/requirement-extraction.md` | [`docs/requirement-extraction.md`](https://github.com/kurochan001/kirimasim-tests/blob/0ccbd37/docs/requirement-extraction.md) |
| `docs/case-study-ieee1800/requirement-extraction-notes.md` | [`docs/requirement-extraction-notes.md`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/docs/requirement-extraction-notes.md) |
| `docs/case-study-ieee1800/coverage-rules.md` | [`coverage/README.md`](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/coverage/README.md) |
| `docs/case-study-ieee1800/existing-test-matching-20percent-20261023.md` | [`docs/existing-test-matching-20percent-20261023.md`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/docs/existing-test-matching-20percent-20261023.md) |
| `docs/case-study-ieee1800/existing-test-matching-review-20261022.md` | [`docs/existing-test-matching-review-20261022.md`](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/existing-test-matching-review-20261022.md) |
| `docs/case-study-ieee1800/header-vpi-tests-and-matching-20261023.md` | [`docs/header-vpi-tests-and-matching-20261023.md`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/docs/header-vpi-tests-and-matching-20261023.md) |
| `docs/case-study-ieee1800/keyword-tests-20261024.md` | [`docs/keyword-tests-20261024.md`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/docs/keyword-tests-20261024.md) |
| `docs/case-study-ieee1800/gap-tests-20261024.md` | [`docs/gap-tests-20261024.md`](https://github.com/kurochan001/kirimasim-tests/blob/b13204c/docs/gap-tests-20261024.md) |
| `docs/case-study-ieee1800/gap-tests-2-20261024.md` | [`docs/gap-tests-2-20261024.md`](https://github.com/kurochan001/kirimasim-tests/blob/0ccbd37/docs/gap-tests-2-20261024.md) |
| `docs/case-study-ieee1800/lyra-disagreement-review-20261025.md` | [`docs/lyra-disagreement-review-20261025.md`](https://github.com/kurochan001/kirimasim-tests/blob/3faf239/docs/lyra-disagreement-review-20261025.md) |
| `docs/case-study-ieee1800/existing-test-matching-unregistered-20261025.md` | [`docs/existing-test-matching-unregistered-20261025.md`](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/existing-test-matching-unregistered-20261025.md) |
| `docs/case-study-ieee1800/simulator-differences.md` | [`docs/simulator-differences.md`](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/simulator-differences.md) |
| `tools/matching_kit/README.md` | [`tools/matching_kit/README.md`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/tools/matching_kit/README.md) |
| `tools/matching_kit/propose.py` | [`tools/matching_kit/propose.py`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/tools/matching_kit/propose.py) |
| `tools/matching_kit/merge.py` | [`tools/matching_kit/merge.py`](https://github.com/kurochan001/kirimasim-tests/blob/3faf239/tools/matching_kit/merge.py) |
| `tools/matching_kit/runsim.py` | [`tools/matching_kit/runsim.py`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/tools/matching_kit/runsim.py) |
| `tools/matching_kit/partition.py` | [`tools/matching_kit/partition.py`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/tools/matching_kit/partition.py) |
| `tools/matching_kit/withdrawn-20261023.json` | [`tools/matching_kit/withdrawn-20261023.json`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/tools/matching_kit/withdrawn-20261023.json) |
| `tools/matching_kit/workflows/match.js` | [`tools/matching_kit/workflows/match.js`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/tools/matching_kit/workflows/match.js) |
| `tools/matching_kit/workflows/gap.js` | [`tools/matching_kit/workflows/gap.js`](https://github.com/kurochan001/kirimasim-tests/blob/3faf239/tools/matching_kit/workflows/gap.js) |
| `tools/matching_kit/workflows/interpretation-review.js` | [`tools/matching_kit/workflows/interpretation-review.js`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/tools/matching_kit/workflows/interpretation-review.js) |
| `tools/matching_kit/test_matching_kit.py` | [`tools/test_matching_kit.py`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/tools/test_matching_kit.py) |
| `tools/generators/common.py` | [`generators/common.py`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/generators/common.py) |
| `tools/generators/generate.py` | [`generators/generate.py`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/generators/generate.py) |
| `tools/generators/keywords.py` | [`generators/keywords.py`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/generators/keywords.py) |
| `tools/reference/behavior_coverage.py` | [`tools/behavior_coverage.py`](https://github.com/kurochan001/kirimasim-tests/blob/3faf239/tools/behavior_coverage.py) |
| `tools/reference/requirement_audit.py` | [`tools/requirement_audit.py`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/tools/requirement_audit.py) |
| `tools/reference/requirement_matching.py` | [`tools/requirement_matching.py`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/tools/requirement_matching.py) |
| `tools/reference/requirement_source.py` | [`tools/requirement_source.py`](https://github.com/kurochan001/kirimasim-tests/blob/3faf239/tools/requirement_source.py) |
| `tools/reference/suite_results.py` | [`tools/suite_results.py`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/tools/suite_results.py) |
| `LICENSE` | [`LICENSE`](https://github.com/kurochan001/kirimasim-tests/blob/c88b0c3/LICENSE) |

## Addition of APB register verification examples (2026-10-26)

`examples/local-apb/` contains teaching RTL, a testbench, and a runner written for this repository. Using Arm's APB specification as a reference, we defined our own register map, event priority over a W1C clear, state retention on errors, and synchronous reset. The implementation adds independent checks for zero, one and three wait states, seeded inputs, three mutation types, requirements and coverage tracking, and JUnit. It reuses the FIFO example's runner structure and the IRQ example's process execution and exit checks. The example does not reproduce the APB specification's text, figures, or code. See [APB example](examples/local-apb/README.md) for the run scope and results.

APB addition MR !4 succeeded in all 16 jobs in GitLab CI #2988642917, confirming 108 JUnit cases with 0 failures/errors. This work did not include a merge to main or execution of the full 129-item scheduled suite.

## Addition of APB and interrupt integration verification example (2026-10-26)

`examples/local-apb-irq/` reuses the existing APB RTL in an instructional integration circuit. It drives an interrupt from the low four mask bits and the latched event state. The runner and checker extend the APB example and also reuse the IRQ example's process execution and exit checks. Order, simultaneous operation, multiple factors, wait, error, and reset were added to the 32 cross combinations of 4 factors × mask × clear × event. For each configuration, evaluate its 44 or 45 goals and three mutation types, and save the evidence. The design uses PENDING in the existing APB peripheral to hold state, avoiding a duplicate connection to the single-source `irq_pending`.

Additionally, MR !4 of the standalone APB example was merged into main, and it was confirmed that all 16 jobs and 108 JUnit cases succeeded in CI #2988663611. After adding these integration checks, the plan contains 20 jobs with 126 JUnit cases for ordinary runs and 153 for scheduled runs. This does not demonstrate use in a production interrupt system or with real application software.

For integration verification MR !5, all 20 jobs and 126 JUnit cases passed in CI #2988726525. The archived evidence confirms the respective configurations' 44 and 45 goals and detection of three mutation types. We verified all three nightly configurations locally. This run did not include the full 153-item GitLab scheduled suite. We did not merge MR !5 into main.

## Addition of a random verification example for ready/valid communication (2026-10-26)

`examples/local-stream/` is a runner and checker extended based on a new explanatory ready/valid buffer and a FIFO example. This example uses the IRQ example's process execution and exit checks. We consulted LaForest’s ready/valid design notes and specified this circuit’s data-holding behavior, replacement when full, and discarding of pending data on synchronous reset. The example does not reproduce RTL or figures from external sources. For depths 1 and 3 crossed with widths 8 and 16, the runs check the mandatory 25/29 goals and three mutation types. They also verify final draining and compare the numbers accepted, received, and discarded on reset.

Additionally, confirm that MR !5 for the APB and interrupt integration verification has been merged into main, and that all 20 jobs in CI #2988757915 succeeded with 126 JUnit cases. After the ready/valid additions, the plan has 25 jobs and 150 ordinary JUnit cases, or 185 scheduled cases. This does not prove full AXI conformance or liveness under arbitrary stalls.

For ready/valid MR !6, all 25 jobs and 150 JUnit cases passed in CI #2989066110. The archived evidence confirms the respective configurations' 25 and 29 goals, detection of three mutation types, and matching transfer counts. We verified all four nightly configurations locally. This round did not include the full 185-item GitLab scheduled suite. We did not merge MR !6 into main.

## Addition of SVA execution examples (2026-10-26)

`examples/local-sva/` is a runnable SVA example built on the existing IRQ RTL and its process execution and exit-status handling. We connected six concurrent assertions and 12 cover goals to six requirements, and implemented three RTL mutations, three checker-input violations, and a diagnostic for missing antecedent stimulus. Refer to Verilator's official documentation to cross-check coverage logs, native counters, connection destinations, and sources. At the final observation clock, only the start of the new 1-cycle post-condition is suppressed. Based on the explanatory SVA code in the main text, it is expanded into syntax adapted to the tool in use.

GitLab MR !6 was still open, so the new SVA MR !7 targeted its source branch. The configuration with SVA called for 27 jobs, 160 regular JUnit cases, and 197 scheduled cases. The 78 runner self-tests are counted separately. The example uses two-state simulation. It does not establish X/Z handling, support for the full SVA syntax, or a formal proof.

In MR !7 of SVA, all 27 jobs and 160 JUnit cases of CI #2989571313 succeeded. The checker handles the Verilator 5.006 native database format and applies the same checks on labels, sources, hierarchy, and counts as for 5.052. The saved evidence also confirmed six requirements, 12 goals, six sensitivity checks, one diagnostic, and completion of all planned cases. We ran nightly locally. This round did not include the full 197-item GitLab scheduled suite. We did not merge MR !6 or !7.

## Addition of a comparison example of regression reduction (2026-10-26)

`examples/local-reduction/` is a new comparison runner, testbench, and wrapper for history-dependent mutations. The example reuses the existing IRQ RTL, three mutation types, and the process-launch and exit-status handling. Choose cases greedily using observations from all candidates on the correct design. Then run the full set, the goal-only selection, and the selection that retains stress cases afresh. We compare retention of the 19 goals, checking cycles, detection of three baseline mutations, and detection of an added history-dependent mutation whose detection outcome played no part in selection. This result does not establish a general mutation detection rate for regression reduction or validate it for a product.

Additionally, it was confirmed that SVA MR !7 was merged into the ready/valid branch, MR !6 was also merged into main, and main CI #2989619450 succeeded with all 27 jobs and 160 JUnit cases. After adding degeneracy examples, there are 29 jobs and 178 normal JUnit cases, with the schedule planned for 215 cases. The runner's self-test of 89 cases is in a separate category.

For reduced-suite comparison MR !8, all 29 jobs and 178 JUnit cases passed in CI #2989712015. The archived evidence confirms retention of all 19 goals, the respective 233, 42, and 47 check cycles, detection of three baseline mutations, and the difference in detection of the history-dependent mutation. An existing job initially failed during runner setup because of an authentication error. We reran it without changing the verification code. We verified nightly locally. This round did not run the full 215-item GitLab scheduled suite or merge MR !8.

## Addition of arbiter verification examples (2026-10-26)

`examples/local-arbiter/` is a runner extended based on a new explanatory round-robin RTL and testbench, and FIFO examples. The runner reuses process execution and exit-status handling from the IRQ example. The configurations with two, three, and four requesters check mutual exclusion, a stable selection while the receiver waits, acceptance order, and conditional fairness. Their respective coverage targets number 21, 31, and 49. The implementation also records acceptances and waits, diagnoses a stalled receiver, tests three mutation types, and verifies that an independent fairness monitor detects a violation in a dedicated configuration with order comparison disabled. These results do not establish correctness for arbitrary infinite request sequences or demonstrate use in a product.

Additionally, confirmed that the MR !8 for degradation comparison was merged into main, and all 29 jobs and 178 JUnit cases succeeded in CI #2989744619. After adding the arbiter, the plan called for 33 jobs, 199 regular JUnit cases, and 242 scheduled cases. The runner's self-tests (102 cases) are in a separate category.

In the arbiter's MR !9, all 33 jobs and 199 JUnit cases of CI #2989838991 succeeded. The archived evidence also confirms the respective configurations' 21, 31, and 49 coverage goals, three mutation types, stall diagnostics, and the checks of accepted transactions and wait cycles. Nightly was run locally. The 242-case GitLab scheduled suite and the merge of MR !9 were outside this run.

## Addition of random verification examples for UART (2026-10-26)

We wrote the RTL, serial stimulus, and waveform-comparison testbench in `examples/local-uart/` for this example. The runner and self-self-tests were extended based on the FIFO example, reusing the process execution and termination judgment of the IRQ example. The README cites primary Microchip documentation for frame formats and receive errors. The example does not reproduce RTL or verification IP from a particular product. Start pulses, error notifications, resets, etc. are specifications unique to this educational material.

We implemented six configurations (8N1, 8E1, and 8O1 at divisors 8 and 16), independent transmit and receive checks, representative patterns, error injection, false starts, reset and recovery during a transfer, 21/22 goals, and three/four mutation types. Locally confirmed smoke tests across all 6 configurations, 13 tests, and 1000 random operations per configuration with 3 seeds. The results do not establish behavior under frequency error or noise, physical CDC safety, or standards compliance of a production UART.

Additionally, confirmed the merge of MR !9 into main and the success of all 33 jobs and 199 JUnit cases in CI #2989957235. After adding UART, there are 40 jobs, 239 regular JUnit cases, and 294 cases scheduled; the runner's self-tests of 115 cases are in a separate category.

In UART MR !10, all 40 jobs and 239 JUnit cases of [CI #2990037734](https://gitlab.com/kurochan001/lsi-verification-handbook-ci-demo/-/pipelines/2990037734) succeeded. Using the archived evidence, we also checked each configuration’s coverage goals, mutation detections, completion count, source hashes, and the commit used for the run. This work did not run the full 294-item GitLab scheduled suite or merge MR !10.

## Addition of APB, UART, and interrupt integration verification examples (2026-10-26)

`examples/local-apb-uart/` reuses the existing UART and adds a new APB register block and interrupt-latching logic for it. Inherited the existing examples for APB wait and completion processing and the concepts of masking and W1C, and extended the runner and self-test based on the UART example. The example reuses the IRQ example’s process runner and exit-status checks. Independent Python code generates the stimulus and expected receive events. The expected values do not use internal UART outputs or events.

Nine configurations exercise actual transmission and reception, errors, bus responses, interrupts, and races involving W1C, mask updates, and receive reads. The applicable configurations check 60, 61, 69, or 70 goals and five mutation types. OpenTitan's UART test plan and operation examples informed the choice of test scenarios. We did not reproduce its code or register specification. The receiver holds one byte, and the registers and priorities follow a specification defined for this example. The results do not cover a CPU, a real driver, or integration across different clocks.

Locally, I confirmed 14 tests on the runner and all 9 configurations in nightly (128 scenarios each for seeds 17 through 19). Additionally, I confirmed that the UART MR !10 was merged into main and that all 40 jobs succeeded with 239 JUnit entries in CI #2990074629. With the integration examples, the plan totals 50 jobs and 311 ordinary JUnit cases, or 384 scheduled cases. The 129 runner self-tests are counted separately.

For merge request !11 in the integration example, the GitLab UI showed that all 50 jobs in [CI #2990155891](https://gitlab.com/kurochan001/lsi-verification-handbook-ci-demo/-/pipelines/2990155891) passed and reported 311 JUnit cases. Using the saved summaries and coverage for all nine configurations, we also checked the required goals, the five mutation types, completion of all seven cases, and the documented exclusions. We did not run the 384-case GitLab scheduled suite on this occasion. Subsequently, the merge of MR !11 to main and the success of all 50 [CI #2990167574 on main](https://gitlab.com/kurochan001/lsi-verification-handbook-ci-demo/-/pipelines/2990167574) jobs were confirmed, with 311 JUnit cases and 0 failures/errors.

## Re-cross-checking of the current document (2026-10-26)

Confirmed the public main [`5fb3c45d`](https://github.com/kurochan001/kirimasim-tests/commit/5fb3c45d73e4946d99690389752b82c86eecaa50) of kirimasim-tests, and updated the README summary values and test counts/references based on [The aggregate JSON of the same version](https://github.com/kurochan001/kirimasim-tests/blob/5fb3c45d73e4946d99690389752b82c86eecaa50/coverage/behavior-summary.json) and the aggregate document. Of the 12,319 requirements, 10,209 are mapped and 5,639 have successful execution; of the 7,144 tests, 4,730 are registered for mapping and 2,414 are unregistered. Summing the chapter-level counts for chapters 1–40 gave 9,486 requirements, of which 7,833 were mapped to tests and 3,765 had evidence of a passing run. The denominator is provisional and unapproved. The figure is the union of successful runs across multiple environments. These changes leave the documentation import baseline `0da4f2fc` and the reference-tool synchronization baseline `3faf239` unchanged.

In GitLab, confirmed the merge of MR !12 of the confirmation record into main and the success of [CI #2990241122](https://gitlab.com/kurochan001/lsi-verification-handbook-ci-demo/-/pipelines/2990241122) of main `ec594de7`. CI #2990210417 of MR !12 has 50 jobs in total, 311 JUnit items, and 0 failures/errors. We corrected the counts in the current procedure from 12 jobs and 90 cases to 50 jobs and 311 cases, and marked historical run counts as the values at the time. The record distinguishes the 129 runner self-tests from the 384 cases planned for the scheduled suite. We did not change the RTL, verification conditions, or CI configuration, or rerun the regression on this occasion.

## Corrections by overall review (2026-10-27)

Cross-checked the document, execution examples, CI settings, and reference tools, and corrected the following two points.

- The arbiter example did not accept the `+WAVE` argument, so VCD files were not generated. The testbenches now save waveforms. The existing three-configuration checks verify the VCD file and header for every normal, mutation, and stall-diagnostic case.
- The SVA example did not check the mapping between assertion names and cover statements in the requirements catalog. Reproduced and fixed the issue where regression succeeded even with unimplemented assertion names; added self-tests to cross-check the fixed six assertions and twelve coverage items for typos, duplicates, incorrect mappings, and omissions. Re-verified native SVA regression for the normal catalog.

The SVA runner's self-test count increased from 11 to 12 tests, and the total execution example covers 130 tests. The plan still contains 50 jobs and expects 311 JUnit cases in normal runs and 384 in scheduled runs. These fixes and checks were performed locally. Existing GitLab CI records were retained as evidence for the specific commits on which they ran. For the reference tool, we restored the tracked files from synchronization baseline `3faf239` into a temporary directory and overlaid this repository’s copies at their corresponding paths. All 89 tests passed in that environment.

All 130 example self-tests passed after the fix. The four-requester arbiter also reached all 49 goals in nightly, detected all three mutation types, and saved the waveforms. With Verilator, the SVA example met all 12 native cover targets and detected six types of violation. An invalid catalog produced exit code 1 as expected. In a temporary environment with pinned formal tools, all 16 tasks at FIFO depths 1 and 3 passed. The bmc, prove, and cover tasks also passed on the IRQ example saved from the documentation. Confirmed syntax for 20 figures, 434 local references, and heading references. These local checks covered only the stated scope. They do not establish product use or a post-fix GitLab CI run.

## Addition of three examples for local use only (2026-10-27)

The RTL, testbenches, stimulus generation, request catalogs, and self-tests for `examples/local-ecc/`, `examples/local-spi/`, and `examples/local-timer-watchdog/` were created for this instructional material. `examples/local-common/` is a new common runner that reuses process execution, timeout, and termination judgment logic from existing IRQ examples. None of the three examples reproduces commercial IP, product RTL, or product verification IP.

ECC cross-checks all 256 data patterns of shortened extended Hamming (13,8) and 23,552 patterns of 0/1/2-bit errors against independent expected values derived from a codebook and minimum distance. Refer to the Microchip primary source documented in the README for SECDED terminology; the symbol placement and output specifications are unique to the course materials. The two examples of a three-bit miscorrection and an undetected four-bit error are diagnostics outside the guarantee. They do not count toward the 97 goals for the unmodified design.

For the SPI CPOL/CPHA mapping we consulted the primary Microchip documentation cited in the README. Each of the eight configurations (four modes × two divisors) independently drives and checks signals against the scheduled times and evaluates 16 goals. The start, completion, and CS hold periods are unique to the course materials. The timer and watchdog also use a custom synchronous specification. A reference model based on virtual time advanced by enable and on scheduled expiration times checks the 4- and 8-bit configurations against 20 goals each. The watchdog only raises a reset request. The model leaves system reset to external logic.

Local runs covered smoke and nightly for all 11 configurations, detected all 44 configuration/mutation combinations, and checked two ECC diagnostics. For normal cases, JUnit totals 79 smoke and 101 nightly runs across all configurations. The additional self-tests total 30 runs (14 common + 6 ECC + 4 SPI + 6 timer watchdog) and are separate from the 130 self-test runs of the existing GitLab example runners. The verification environment uses Python 3.14.7 and the Icarus Verilog 14.0 development version. This is not a proof for arbitrary input sequences or verification of physical device timing, physical characteristics, or product safety.

The root GitLab CI configuration and the existing examples' CI configurations were unchanged. We did not add these examples to GitLab or start CI. The existing GitLab totals of 50 jobs, 311 normal JUnit cases, and 384 scheduled cases remain unchanged. Added to the README, FAQ, and continuous regression and mutation verification documentation that these are local-only and included links to the execution destinations.

## Added examples of asynchronous FIFO, I²C, and APB timer integration (2026-10-27).

The RTL, testbenches, stimulus and expected-value generators, requirements catalogs, and self-tests for `examples/local-async-fifo/`, `examples/local-i2c/`, and `examples/local-apb-timer/` were created for these exercises. The first two examples are new RTL, and the APB integration example is a new wrapper that connects without modifying the existing `local-timer-watchdog/rtl/timer_watchdog.sv`. The examples use the existing local common runner and do not reproduce production IP or external verification code.

The asynchronous FIFO exercises four configurations combining depths of 4 and 8 with two and three synchronizer stages. A reference queue and delayed absolute running counts check data and flags, with 17 coverage goals per configuration. Also inspect changes in the source Gray-coded pointer. Includes two clock ratios, same period, discrete jitter of -1, 0, or +1, and a common reset. Altera's primary sources are references for the necessity of physical CDC constraints, not models that reproduce physical delays or metastability.

The I²C example checks a single-byte target with a seven-bit address against an independent controller BFM, with 18 goals in each of two configurations. Checks ACK/NACK, Repeated START, stretching, and mid-operation reset via signal lines. Refer to NXP UM10204 Rev.7.0 for the bus basic procedures; register, rejection input, and reset specifications are unique to the course materials. The scope excludes arbitration among multiple controllers and conformance with electrical timing requirements.

The APB combined example has four configurations (width 4 or 8 × wait states 0 or 2), each with 24 targets. Cross-checks bus completion, expiration and clear/kick/load, IRQ masking, and reset interruption using an independent model based on register acceptance rules, virtual time, and expiration schedules. Refer to Arm's primary APB documentation for the basic bus transfer procedure; register configuration and priority are unique to the course material. The watchdog outputs only a reset request and does not model the system reset wiring.

The ten new configurations passed smoke and nightly locally with Python 3.14.7 and an Icarus Verilog 14.0 development build. Four mutation types per configuration (40 combinations) and 18 self-tests also produced the expected results. The additional JUnit tests are 70 for smoke and 90 for nightly. The 6 local examples combined with the existing 3 total 21 configurations, 149/191 JUnit tests in total, and 48 self-tests including common ones. Updated the links for README, FAQ, common procedures, continuous regression, and mutation verification, as well as the current summary statistics.

We did not register the examples in GitLab, start CI, or change the existing CI configuration. The local example values are not added to the existing GitLab example's 50 jobs, 311 normal JUnit tests, 384 scheduled tests, and 130 runner self-tests.

## Addition of AHB-Lite and AXI4-Lite local examples (2026-10-27)

The RTL, testbenches, stimulus and expected-value generators, requirements catalogs, and self-tests for `examples/local-ahb/` and `examples/local-axi/` were created for these exercises. Uses the existing local common runner for execution, judgment, and evidence storage. The bus descriptions refer to Arm’s primary documents IHI 0033A and IHI 0022E, as cited in the respective READMEs. No text from the standards or third-party RTL or verification code was reproduced.

The AHB-Lite example uses a 32-bit signal subset and three configurations with zero, one, or three wait states. Each configuration has 21 goals. An independent model with byte-addressed storage and absolute completion times checks address and data pipelining, byte lanes for three transfer sizes, SINGLE, INCR4 and BUSY, two-cycle ERROR responses, cancellation of the next address, and reset. Misaligned and oversized HSIZE are negative tests intended to check for invalid requests. The scope excludes multiple masters and full AHB conformance.

The 32-bit AXI4-Lite implementation accepts at most one outstanding transaction in each direction. Both configurations, with zero and two cycles of extra response-generation latency, have 39 goals each. Separate AW and W queues and scheduled response times let the model check which channel leads, all 16 WSTRB patterns, B and R stability under stall, simultaneous reads and writes, updates with a read outstanding, and reset with half a write or a response pending. Reflecting all WSTRBs, snapshots at AR acceptance, error policies, and fixed delays are specifications unique to this instructional material. This example excludes AXI4 bursts, IDs, out-of-order completion, and AXI4-Stream.

Five new configurations of smoke and nightly tests, each with four types of mutations (20 combinations with configurations), and 16 self-tests for AHB 8 and AXI 8 succeeded on Python 3.14.7 and the Icarus Verilog 14.0 development version. The additional JUnit tests consist of 35 smoke tests and 45 nightly tests. The eight local examples, including the existing ones, span 26 configurations. JUnit reports 184 smoke and 236 nightly cases. There are 64 self-tests including the shared ones. We added navigation and scope notes to the README, common procedure, FAQ, continuous-regression guide, and mutation-verification guide.

We did not register the examples in GitLab, start CI, or change the existing CI configuration. Keep the GitLab example's 50 jobs, 311 normal JUnit cases, 384 scheduled cases, and 130 runner self-tests separate from the local examples.

## AHB/AXI random extensions and formal examples (2026-10-27)

The randomized AHB-Lite tests now include SINGLE and INCR4 transfers, BUSY cycles, and reset during a transfer. The AXI4-Lite tests now include longer channel delays and response waits, plus resets after only AW or only W has arrived, or while B or R is pending. The runner still preserves the seeds and generated vectors and applies the same pass criteria. The simulation and common checks total 66, including the two added tests. The regression still expects 184 and 236 JUnit cases for the two profiles.

`examples/local-bus-formal/` is a new local-only harness, runner, and self-test. Use the process execution handling of existing IRQ examples and the fixed toolset of existing FIFO formal examples. The checks use a two-state, single-clock model with reset sampled on the clock. The only assumptions are input stability and an initial reset. They assume neither fairness nor simultaneous arrival of AW and W. Each README cites the primary SBY/Yosys documentation and the Arm specification. The examples do not reproduce external code.

AHB: three properties (response timing, ERROR, reset); AXI: eleven properties (acceptance, response, hold, causality, reset, and auxiliary conditions) are proved unbounded. We added four FORMAL-only assertions to the AXI RTL. Together with an auxiliary condition in the reference model, they strengthen the induction argument. Auxiliary conditions are also verification targets, not just assume constraints on inputs. Normal simulation behavior is unchanged. One word selected with an arbitrary constant is tracked and compared for data; AHB (4 properties) and AXI (12 properties) data checks are treated as BMC with depth 12.

With the fixed tool and Python 3.14.7, AHB (3 configurations, 27 tasks) and AXI (2 configurations, 18 tasks), totaling 45 tasks, were judged as expected. The unmodified designs have 48 cover goals (8 × 3 + 12 × 2). The mutants produce 20 counterexamples (4 × 5). In all five configurations, forcing reset to remain asserted made the proof pass while the normal cover target remained unreachable. In AHB demo-bug 1, safety proof passed but data BMC failed, resulting in a regression exit code of 1.

Added 12 judgment/evidence tests; local verification totals 66 + 12 = 78 tests. Smoke and nightly runs for all five AHB/AXI configurations after random extension also succeeded. We added the execution instructions and scope of the guarantees to the README, individual example procedures, FAQ, continuous regression guide, and formal documentation. We did not register the examples in GitLab, start CI, or change the existing CI configuration. These results are separate from the existing GitLab example's 50 jobs, 311/384 cases, and 130 runner self-tests.

## AHB/AXI additional checks, APB bridge, AXI4 (2026-10-27)

`examples/local-bus-validation/` now includes an independent port-only checker, native SVA, named coverage crosses, four-state X checks, a short reset pulse between clock edges, performance and long response stalls, lint, and line/toggle coverage collection. Additional measurements of the existing AHB/AXI-Lite testbench are valid only at `BUS_VALIDATION` definition time. The original RTL, normal regression, and formal targets remain unchanged. The target for AHB cross is 12 each, and for AXI-Lite is 22 each.

Add each intended violation to the checker and cross-check against the expected detection label and abnormal termination. Check Icarus in four-state mode and Verilator in two-state mode separately. Verify that X in an invalid payload raises no false positive and that a reset between clock edges cancels the hold requirement. Cancellation of native SVA also uses changes in the asynchronous reset epoch. Reset with a width of 1ns and three phase variations applied to the actual DUT is a test of digital operation, not physical verification of RDC or recovery/removal.

`examples/local-bus-bridge/` is a new AHB-Lite/AXI4-Lite to APB3 bridge. Connect the existing APB registers, APB timer, and timer/watchdog RTL, and cross-check the upper-level response and APB/peripheral status with an independent model. The four configurations combine two buses with zero or two APB wait cycles. Each configuration has 18 goals and four mutation types. Explicitly stated the policy of excluding partial writes and treating zero WSTRB as a no-op within the allocated area. Since the existing Python timer reference model is also used, arbitrary `EXTRA_INPUTS` hash recording was added to the common runner.

`examples/local-axi4/` is a new memory RTL distinct from Lite. Limit to 32-bit, INCR 1–4 beats, 2-bit ID, and up to 2 uncompleted transfers per read/write, and cross-check BID, RID, RESP, RLAST, and data against byte array expected values. The 26 goals and four mutation types cover ordering within an ID, partial and zero strobes, legal transfers immediately before and after a 4 KiB boundary, illegal boundary crossings, stable responses during stalls, early W data, overlapping reads and writes, and reset. The implementation does not return responses out of order or interleave burst responses. These results neither establish full AXI4 conformance nor constitute a formal proof.

Bus rules are documented in each README, referencing Arm IHI 0033A and IHI 0022E; measurements refer to Verilator's primary sources. The RTL, checkers, expected results, tests, and requirements catalogs were written for these examples or reused from this repository. They do not reproduce external IP or text from the standards.

The additional smoke and nightly checks passed with Python 3.14.7, an Icarus Verilog 14.0 development build, and Verilator 5.052. The parent JUnit has 64 items; children are 28/36 for the bridge and 7/9 for AXI4. In each configuration, the performance cases checked 512/4,096 writes and the same number of reads. We documented the reason for each known lint warning and retained unreached points in the code coverage record. We did not report this as a 100% pass. Formal verification results for existing RTL (45 tasks) are not extended to new bridges or AXI4.

Additional self-tests total 21 items: 9 for the bridge, 6 for AXI4, and 6 for additional verification. A total of 99 tests, including the existing 78, passed. The common runner simulation has 10 examples and 31 configurations; JUnit has 219/281 tests. The extra checks can invoke the same child regression, so parent verdicts and child results are counted separately.

Added links and scope to the README, common procedures, AHB/AXI procedures, FAQ, continuous regression, formal, and mutation documentation. We did not register the examples in GitLab, start CI, or change the CI configuration. Managed separately from the existing GitLab examples: 50 jobs, JUnit 311/384 tests, and runner self-tests: 130 tests.

## Seven examples (2026-10-27): integration, recovery, low power, and equivalence.

Added `examples/local-dma/`, `local-interconnect/`, `local-cdc-bridge/`, `local-recovery/`, and `local-power/` as local-only simulation teaching materials. The examples supply RTL, independent expected results, a requirements catalog, mutation detection, and self-tests, and run through the existing local common runner. No external IP or verification code was reproduced.

The DMA example connects APB configuration, AXI4 memory-to-memory transfers, and an interrupt. In each of two configurations it checks 12 goals covering splits at boundaries, which partial writes persist, aborts, errors, and reset. Verify the interconnect with 2 masters × 2 RAM targets, owner, ID, round-robin, and response hold for each direction with 12 targets for 1 configuration. Both use the existing `local-axi4/rtl/axi4_ram.sv`.

The asynchronous APB bridge connects a wide-packet FIFO based on the existing asynchronous FIFO and existing APB registers. The original FIFO is unchanged; the width and domain-specific resets of the new FIFO are extended in the instructional material. The example checks seven goals in each of two clock configurations and states that asserting either reset discards transfers in both directions.

Recovery examples check 10 targets each for a 4/8-clock deadline, old tag elimination, upper response hold, and tag exhaustion. Tags do not wrap. Reuse requires a coordinated reset that also discards any downstream responses. The low-power example has ten goals for each of two configurations. It checks draining, isolation, retention, and resumption, and verifies that internal X values do not escape while the domain is off. These results do not establish UPF behavior or physical verification.

Added `examples/local-axi4-formal/` and `local-equivalence/`. In the common `local-formal-common/runner.py`, cross-check source copies, hashes, actual property/assumption names and counts, tool exit, status, engine completion, VCD, and witness. Do not treat UNKNOWN, TIMEOUT, violations from other asserts only, or missing evidence as success. The tool uses existing fixed versions of YoWASP and Z3, and employs `memory_map` for expansion to logic circuits.

Added a memory capacity parameter to the AXI4 RTL, maintaining the default 8 KiB simulation behavior. Added auxiliary assertions specific to `FORMAL` and overapproximation of read values. For 16/32 bytes and one/two beats, we prove 11 control and count conditions without a depth bound. We use BMC at depth 12 for 15 conditions, including data comparisons for serialized inputs with actual memory in the model. Nine reachability goals including concurrent acceptance are handled in a separate task. The two configurations have nine tasks each (18 total), with 18 normal reachability goals and eight mutation counterexamples. The proof does not extend to an 8 KiB, four-beat configuration or arbitrary concurrent data streams.

The equivalence example compares shift and ring methods at 4 bits and depths 2/4 using SBY miter. The 16 tasks cover unbounded proofs under five conditions, five reachability goals each, four mutation types, and a diagnostic for overly restrictive assumptions. It is not the result of launching EQY, nor is it equivalence of the post-synthesis netlist. We clarified that conformance of the reference implementation to its specification requires separate functional verification and review.

`examples/local-system-regression/` is the parent runner that invokes all seven examples. Check the child success and exit codes along with the expected and actual counts, and separately save the parent's aggregated judgment for the seven items and the child's detailed JUnit results. The JUnit results for the nine additional simulation configurations are 63/81 items, and the formal results are 18+16 items. Do not double-count the same tests as the existing regression.

With Python 3.14.7, Icarus Verilog 14.0 development version, and fixed versions of YoWASP and Z3, the normal regression for all seven examples, four types of mutations for each configuration, and nightly runs for five examples succeeded. The original AXI4 smoke/nightly tests were also re-confirmed. Additional checks succeeded in 143 tests, including 99 existing ones, across 28 simulations, 8 common formal, 3 AXI4 plans, 2 equivalence plans, and 3 parent runners, totaling 44 tests. Common simulations cover 15 examples with 40 configurations, and JUnit has 282/362 entries.

We updated the README, example guides, common procedures, and FAQ, along with navigation and the stated scope of the continuous regression, formal verification, and mutation testing guides. Referenced primary sources for Arm AXI specifications, YosysHQ SBY/EQY, and AMD arbitration; targets, constraints, and policies are described in each README. We did not register the examples in GitLab, start CI, or change the CI configuration. These local results do not count toward the existing GitLab example’s 50 jobs, its 311/384 JUnit cases, or the runner’s 130 self-tests.

## Seven examples: Packet, C, Numerical Operations, Differential, and Completion Deadline (2026-10-27)

Added `examples/local-axis/`, `local-dsp/`, `local-memory-order/`, `local-c-driver/`, `local-cocotb/`, `local-differential/`, and `local-progress/`. Both are local-only examples. Neither reproduces external IP or verification code. The scope of reuse of existing RTL, testbenches, and process execution mechanisms is documented in each README.

AXI4-Stream is a new 32-bit packet FIFO. With depths of 2 or 4, it cross-checks the 11 targets for TLAST, TKEEP, backpressure, simultaneous input/output, and mid-packet discard. The fixed-point example is a new 2-tap FIR, with two configurations combining FRAC 3 or 4 and latency, each with 10 targets. Cross-check Python rounding via quotient and remainder against RTL wide integer arithmetic, verifying sign, exact upper/lower bounds, rounding, saturation, history, and hold.

For the contention example in the same region, existing interconnect and AXI4 RAM are used without modification. A byte-reference memory is newly created based on the scheduled times for actual W acceptance and R snapshots, cross-checking data at both the target and the requester. Concurrent edge reads return the pre-update value, as per the contract of this RAM. One configuration covers nine goals. It exercises three RTL mutations affecting response routing, address decoding, and W data, plus one mutation that gives the reference model the wrong priority when edges coincide. Added a self-test that corrupts RDATA returning to the requestor. This is not a proof of a general memory model across all AXI masters.

Compile the C driver as C11 and link the object into the Verilator executable. MMIO callbacks drive the APB signals. The example checks configuration of the existing DMA RTL, copying, IRQ, errors, and rerunning after an abort. The memory side is a C++ byte model. This does not verify CPU instructions or MMIO on physical hardware. The single configuration has eight goals. It detects four C-code mutations affecting word count, completion status, the IRQ, and error handling.

cocotb was pinned to 2.1.0 and its dependent packages in a dedicated temporary virtual environment. The existing APB RTL is driven by Python coroutines, and SETUP/ACCESS, wait, read, and update states are cross-checked against the register reference model. For each of wait=0 and wait=2, we exercised six goals, three RTL mutations, and one diagnostic with an incorrect expected ID. We also checked the raw JUnit and FST outputs. A diagnostic that makes correct RTL fail by supplying an incorrect expected value is excluded from the RTL mutation detection rate.

For the difference cases, the same input is applied to all four DSP/Stream configurations, and after requesting cross-checking of the reference models for both Icarus and Verilator, normalized valid observations are compared. Three targets each. A diagnostic that disables expected-value comparison and inverts data on only one side, and a diagnostic with valid X inputs for Icarus only, are executed separately. Normal cases that do not miscompare X for invalid inputs are also included. Do not treat X/Z, missing, duplicate, or corrupted observations as matches, and do not add diagnostics to the normal run coverage.

The completion-deadline example uses a new server with two requesters. With a bound on consecutive cycles of READY stalls, it proves the acceptance and completion deadlines, holding and ownership properties, and 12 supporting conditions without a search-depth bound. Separate checks show that the safety property still holds without a progress assumption and produce a deadline-violation counterexample when READY remains low. The two configurations have eight tasks each. The results cover 14 positive cover goals, eight RTL mutation counterexamples, and two environment counterexamples. This does not prove general LTL liveness properties or system-wide deadlock freedom. We added a category for expected environment counterexamples to the shared formal verdict logic.

`local-host-common/` aggregates exit-status, count, requirement, and evidence checks for C, cocotb, and differential runs. `local-advanced-regression/` launches all seven examples. Saves JUnit for 7 parent cases, 72/96 simulation child cases, and 16 completion deadline cases by hierarchy. The three shared simulation examples contribute 35 smoke and 45 nightly checks. The three host examples contribute 37 and 51, respectively. Each test appears only once.

With Python 3.14.7, Icarus Verilog 14.0 development version, Verilator 5.052, and fixed versions of cocotb, YoWASP, and Z3, all 7 normal regression cases and 6 nightly simulations succeeded. The additional checks are 47 items: Stream 6, DSP 6, contention 6, common host 8, C driver 4, cocotb 5, difference 5, completion deadline 3, parent 3, and addition to shared formal 1. A total of 190 items, including the existing 143, succeeded. The common simulation consists of 18 cases with 45 configurations, resulting in 317/407 JUnit items.

Updated the guides for README, common procedures, FAQ, continuous regression, formal, mutation, and existing connection examples, and referenced primary sources from Arm AXI, AMD Stream, cocotb, and YosysHQ. We did not register the examples in GitLab, start CI, or change its configuration. This is a separate tally from the existing GitLab's 50 jobs, JUnit 311/384 items, and runner self-tests of 130 items.

## Failure minimization, convergence, width conversion, protection, ECC memory, clock, UVM (2026-10-27)

Added seven examples: `examples/local-failure-reduction/`, `local-coverage-feedback/`, `local-width-converter/`, `local-access-control/`, `local-ecc-memory/`, `local-clock-reset/`, `local-uvm/`, along with the common evidence aid `local-exploration-common/` and the aggregate runner `local-workflow-regression/`. The instructional RTL, testbenches, reference model, and exploration code were created anew in this repository, reusing existing Stream, SECDED, APB, and common runners.

The failure-reduction example removes operations while preserving the original failure label for a stream data-inversion mutant. It also simplifies values, replays the result, checks that the correct RTL passes, and verifies that removing any one remaining operation loses the failure. The smoke 25 operations and nightly 101 operations for seed 17 were minimized to one operation each, with RTL trials conducted 9 and 11 times, respectively. The example fixes initialization and drain conditions. Its results do not establish the ability to discover unknown defects or that the selected sequence is shortest among all candidates. Referenced primary sources from Hypothesis, but did not launch that tool.

Stimulus adjustment uses 11 observed targets in Stream, placing operations that are not yet covered into the next batch. Fixed-distribution random methods can also generate the same fault and reset conditions. Cycle budgets for each method were aligned to smoke 384 and nightly 768×3 seed. For seeds 17, 18, and 19 in this instance, both methods ultimately reached 11 targets, and selections for the next batch via feedback were also recorded. These results do not establish a general performance advantage.

Width conversion uses AXI4-Lite 64→32-bit, 8-byte aligned, single-operation instructional material, cross-checking lower accesses independently. It does not provide atomicity for two accesses or rollback on errors; it verifies already-completed writes and re-reads after reset. The zero- and two-wait configurations each have 15 goals and four mutation types. We referenced the Arm AXI specification and defined the supported subset, error aggregation, and other choices for this teaching example.

Access protection uses APB PPROT and configuration lock, cross-checking allowed/denied responses, zero responses for prohibited reads, and side-effect-free denied writes. Each of the 14 targets for wait 0/2 has 4 types of mutations. We wrote this implementation using OpenTitan's REGWEN primary documentation as a reference. It does not reproduce external RTL or authenticate an upstream requester.

The ECC memory checks read repair, background scrubbing, notifications, and normal-write priority using the existing codec and an independently derived set of codewords. Depths 4 and 8 each have 11 goals and four mutation types. Distinguish from full single-unit ECC inspection; this is not an evaluation of a specific SRAM macro, single-port implementation, MBIST, or functional safety compliance.

Clock and reset use operating models for always-active and stoppable sides, confirming drain, actual clock edge count, resumption, asynchronous reset assertion, and deassertion synchronized by the work clock. Each of the 10 targets for 2/3-stage deassertion has 4 types of mutations. Distinguish from physical glitches, metastability, STA, CDC/RDC, and UPF guarantees.

UVM drives existing APB using SystemVerilog agents, sequencers, drivers, monitors, independent scoreboards, adapters, and RAL. Handles frontdoor return status, auto prediction, explicit prediction after hardware events, mirror matching via actual reads, and separate resets for the DUT and model. Both APB configurations (zero and two wait states) must meet nine goals each. The checks also cover three RTL mutations and a diagnostic using a wrong expected ID. Data sequences with seeds use their own fixed algorithm and do not use SV constrained randomize. This does not implement a native covergroup database or the UART UVM environment described in the main text.

Downloaded the official Accellera UVM 2020-3.2 archive to an external temporary directory and fixed the SHA-256. We used the distribution unchanged, retained its LICENSE, NOTICE, and DEVIATIONS files, and did not copy it into this repository. At execution time, hashes of all src files are saved. Run with Verilator 5.052 in UVM_NO_DPI configuration, explicitly acknowledge the two known warnings, convert UVM_FATAL to a non-zero exit, and cross-check the count, native summary, and VCD.

With Python 3.14.7, Icarus Verilog 14.0 development version, and Verilator 5.052, all 7 smoke/nightly cases succeeded. The parent JUnit has pass/fail judgments for 7 cases each, and the child total is 83/111 cases. This includes 56/72 cases across four circuits and eight configurations, six reduction cases, 8/16 stimulus-tuning cases, and 13/17 UVM cases. The number of executions during exploration is recorded separately. All 40 additional self-tests also succeeded, and it was confirmed that the source hashes of each child manifest match the current source. The plan for local self-tests combined with the existing 190 cases is 230 cases, and this execution adds 40 cases.

The common simulation plan covers 22 examples and 53 configurations, with 373 smoke and 479 nightly JUnit cases. Updated the guidelines for README, common procedures, FAQ, UVM, randomization, coverage, continuous regression, and mutation. We did not register the examples in GitLab, start CI, or change its configuration. These results are counted separately from the existing 50 GitLab jobs, 311/384 JUnit cases, and 130 runner self-tests.

## Overall review: width conversion judgment, observation, and stop processing (2026-10-27)

We reviewed the documentation, runnable examples, shared checks, and reference tools across the repository and reproduced and fixed the following issues. The review checked consistency between the exercises, explanations, and acceptance criteria. It did not validate product applications or guarantee correctness of every function.

- The width conversion testbench returned exit code 0 even with an erroneous implementation that returns a B response for reads. The checker now matches the request type to the response channel. It also detects the reverse error of returning an R response for a write.
- A bug in the expected-memory update made a valid operation fail when WSTRB enabled only the upper half and reset followed the first downstream response. Updated the expected memory to reflect the valid strobe side executed first.
- Covered the AW/W precedence order starting from the planned input start time. Measurement uses the actual VALID/READY handshake edges. Presenting W first does not count as a W-first transfer if its acceptance occurs later.
- The test used to credit reset recovery whenever it saw a read from a fixed address. Required success in re-reading the region after a preceding mid-operation reset.
- When `os.killpg()` failed in the common process-termination code, the exception interrupted the run before aggregation and saving JUnit. Attempts to stop child processes, sets an upper limit on the final wait, and saves stop failures as execution errors. A run cannot count as a pass or a mutation detection if the harness could not confirm that the entire process group had terminated.

Added four width conversion cases and two common stop processing cases to regression testing. Width conversion checks total 9 cases, IRQs 14 cases, and all 366 cases (234 local examples and 132 GitLab examples) succeeded. There are no skips. Smoke and nightly tests for the latest 7 cases including UVM also succeeded, and hash consistency was confirmed for 7 parent JUnit cases and 83/111 child cases in the current source. The existing regression JUnit plan and its 50 GitLab jobs were unchanged.

The reference tool restored the tracked tools, coverage, tests, generators, and README for synchronous reference `3faf239` to a temporary directory, overlaid the copy of this repository onto the target, and confirmed the success of 89 tests. No changes were made to the original upstream checkout or the reference code in this repository. This verification is a unit test of the reference tool, not a re-execution of the full upstream simulator suite.

Checked the syntax of 121 Python files in examples and tools, the JSON of the requirement catalog, 673 local links across 81 documents, and whitespace in diffs. We updated the current test counts in the README, execution instructions, and continuous regression guide. The earlier GitLab run records retain the counts for the versions tested at the time. We did not register the examples in GitLab, push to GitLab, or start CI. The behavioral changes this time are on the verification and execution management side; the functional RTL of the instructional material was not changed.

## Seven examples covering UVM randomization, specification-based generation, counterexample replay, and integration testing (2026-10-27)

Added `examples/local-uvm-random/`, `local-register-spec/`, `local-formal-replay/`, `local-priority-irq/`, `local-descriptor-dma/`, `local-credit-link/`, `local-cache-dma/`, and the aggregate runner `local-soc-regression/`. The instructional RTL, testbench, reference model, and generator are created in this repository. We reused the existing APB implementation and UVM agent/scoreboard, DMA core, AXI RAM, FIFO pair and formal harness, common runners, and evidence utilities. No external RTL or verification IP was reproduced.

The UVM examples execute actual SV constraint-based randomization and native covergroup. Each wait configuration and each normal run requests 24 bins, and checks independent scoreboard, legality, reproducibility with the same seed, unsatisfiable constraints with collection disabled, and three types of RTL mutations. Because it includes fixed-boundary operations, it is not a result of evaluating the convergence performance of the random approach. We used the existing pinned Accellera UVM 2020-3.2 archive, unpacked into a temporary directory outside the repository. We retained the src hash without modifying or redistributing the archive contents here.

Register generation fixes the actual SystemRDL compiler 1.30.1 and its dependency packages, and generates RTL, C header, UVM RAL, and metadata. Handwritten independent contracts detect errors common to all views, performing RTL execution, C11 compilation and constant matching, and UVM reference implementation RAL attribute matching. Front-door access from the generated RAL to the RTL is not implemented. The counterexample-replay example generates new witnesses for four mutations of the existing FIFO at depths 2 and 4. It reproduces the same violation using only top-level inputs and checks that the unmodified RTL passes. We did not force internal state or extend the proof scope.

Each of the four circuits has two configurations. The priority interrupt example checks claim/complete operations coinciding with events. The ring DMA checks descriptor fetches, copies, errors, aborts, and IRQ. The credit-based link checks acceptance, transmission, credit return, and stalls on two channels. The small cache checks one-word lines, partial writes, maintenance operations, and DMA visibility. The cache example uses a serial request model and does not verify actual CPUs, OS, or hardware coherence. Each circuit was tested against four mutation types. Diagnostics unrelated to fault injection are recorded separately.

With Python 3.14.7, Icarus Verilog 14.0 development version, Verilator 5.052, and fixed versions of SystemRDL, SBY, YoWASP, and Z3, the 7 smoke/nightly cases succeeded. The parent JUnit has 7 cases each, and the direct child cases have 113/137 cases. The four circuits account for 56 smoke and 72 nightly checks, UVM for 17 and 21, and generation for 16 and 20. Counterexample replay adds 24 to each. The 8 nested BMC cases for counterexample generation are not double-counted. All 36 new self-tests also succeeded. The plan for local verification, including the existing 234 cases, totals 270 cases, and this execution covers 36 new cases.

The common simulation plan covers 26 examples, 61 configurations, and 429/551 JUnit cases. Each README identifies its scope and primary sources, including official documentation for Verilator, Accellera SystemRDL, SystemRDL Compiler, YosysHQ, OpenTitan, and the RISC-V PLIC. We did not register the examples in GitLab, push to GitLab, start CI, or change the CI configuration. These results are counted separately from the existing 50 GitLab jobs, 311/384 JUnit cases, and 132 runner self-tests.

In the final confirmation, also verified that the SystemRDL generator does not skip but rejects unsupported hierarchies and additional attributes. After the fix, we reran smoke and nightly for the generation example and five additional checks. After the whitespace adjustment, we reran smoke and nightly on the four circuits and verified that the relevant source hashes matched the current files. The saved hashes for UVM, counterexample reproduction, and aggregation also matched the current version. We checked the syntax of 138 Python files in examples and tools, 41 JSON files, 754 local file references in 91 documents, and whitespace in added or modified files.

## Documentation figure/chart organization (2026-10-27)

We updated 74 documents, including the README, 11 method guides, the glossary and FAQ, scope and sign-off templates, parts of the case study, example and common procedures, and tool guides. Added 74 Mermaid diagrams and 47 tables, and replaced structure diagrams consisting only of text and AHB timing tables. The figures and tables were prepared from this repository's text, implementation, and verification records. None were reproduced from external sources.

The diagrams distinguish the data and reference paths, sampling and state updates, IRQ notification and claim, visibility before and after cache maintenance, proofs versus BMC and cover, and parent verdicts versus the child regressions they aggregate. We marked the case-study figures as a summary of the revision examined at the time, and annotated simplifications in the diagrams and limitations of the individual examples.

All 91 documents have diagrams or tables. Checked syntax for all 95 diagrams in Mermaid 11.17.2, column counts for all 212 tables in Markdown, 782 local links, 98 heading references, code fences, and whitespace. We checked that the 113 executable code and command blocks in the edited documents were identical to those before the additions. This check covered figures, tables, and document structure.

## Overall review: SystemRDL event specifications, RAL attributes, and regression aggregation (2026-10-27)

We reviewed the documents, figures and tables, examples, and verdict and aggregation logic, then made the following corrections.

- SystemRDL PENDING had no specification for retention method or conflict priority in the original, so only the generated RTL had event retention and event priority. Explicitly specify `stickybit; precedence=hw;` in the original, and reject undefined or omitted definitions in the generator. We checked Sections 9.9.1 and 9.10 of SystemRDL 2.0 and how the compiler interprets them, then added the update rules and their priority to the independent contract.
- The generated RAL had PENDING, which is hardware-updatable, set to non-volatile. Generate volatile from the compiler's access attributes and cross-check with the UVM reference implementation objects. Added a negative test that corrupts only the volatile attribute. The generated RAL continues to be verified by structural and attribute matching, with no front-door access to the generated RTL.
- With four aggregate runners, duplicate results with the same ID were accepted as successful if the number of listed results matched the expected count. We reproduced the pre-fix acceptance and modified the process to verify non-empty unique IDs, result element types, and pass/fail status. We confirmed that the 21 previously saved actual child results are also accepted with the new judgment.
- In the description of the small cache, cache lines were referred to as "word lines." Corrected to "a 1/2 line configuration where 1 word constitutes 1 line." We also updated the run instructions and aggregate counts.

Regression verification added 1 SystemRDL item and 1 item each for the 4 aggregate runners, totaling 5 items; 407 tests in total (275 local and 132 for GitLab) succeeded. We also reran the six SystemRDL checks after finalizing the source specification. The seven examples passed seven parent checks in both smoke and nightly, plus 114 child checks in smoke and 138 in nightly. With the addition of volatile diagnostics to the SystemRDL examples, the child count became 17/21, and other regression plans are maintained. After finalizing the original, both profiles of the generated examples were re-executed, and the hashes of the corresponding current source were also verified.

We checked 138 Python files, 41 JSON files, 12 YAML files, 95 Mermaid diagrams, 212 Markdown tables, 782 local document links, 98 heading references, and whitespace in the diff. Earlier verification results and case counts are preserved as records of their respective revisions. We did not register the examples in GitLab or start CI.

## RAL and RTL connections, AXI response order, DMA ownership, Stream DMA, CRC, counters, MBIST (2026-10-27)

Added `examples/local-generated-ral/`, `local-axi-reorder/`, `local-dma-ownership/`, `local-stream-dma/`, `local-packet-crc/`, `local-counter-snapshot/`, `local-mbist/`, and the aggregate runner `local-extension-regression/`. New RTL, testbenches, independent models, and textbook figures were created in this repository. Existing SystemRDL originals, generators, independent contracts, UVM agents, adapters, monitors, AXI4 RAM, ring control and DMA cores, Stream FIFOs, and common runners were reused. We did not reproduce external IP or verification code.

The generated RAL uses frontdoor access to the actual APB. The tests check an independent scoreboard, UVM_CHECK, prediction of the specified values after W1C writes and events, and separate resets for the DUT and the model. For each wait configuration, the normal run has nine goals. The checks include three RTL mutations and one diagnostic that supplies an incorrect mirror value. PENDING remains volatile. The only permitted warnings are three known mirror warnings and two associated with running without DPI. Accellera UVM is used without modification, as it is an existing fixed version expanded externally, and hashes of all src files are saved.

AXI4 response order is verified by adding buffers for 2 or 4 transactions per direction to shared RAM, checking order within IDs, swapping between IDs, and holding, with 10 targets each. release_enable is a scheduling input in the teaching material and does not retract the selected VALID. The model processes R responses one burst at a time. It does not support interleaving or arbitrary AXI attributes.

For DMA ownership, each configuration checks 11 goals alongside actual copies by the existing DMA. They cover publishing, processing, completing, and reclaiming descriptors in the internal RAM, adding descriptors during processing, ring wraparound, and IRQ. The example does not implement CPU cache handling or barriers for shared DRAM, or a dynamic tail pointer. The stream DMA connects to the existing RAM and FIFO. Each configuration has 12 goals covering one-way transfers of 0–32 bytes, KEEP and LAST, and the data left after an error at each position. The memory side is limited to a single beat and one incomplete transaction.

CRC is an 8-bit engine with polynomial 0x07, initial values of 0 or 0xFF, and no inversion or final XOR. Polynomial division of the entire Python message, known vectors, comparison with received CRC, boundaries, initialization, and retention are verified with 8 targets each. The CRC is a separate output field. This circuit does not serialize it into the payload. The 64-bit counter uses a custom specification. Each configuration has 10 goals covering snapshots over 32-bit APB, atomic application of split writes, carries, and simultaneous compare and W1C events.

For 8- and 16-bit-cell configurations, the MBIST example uses nine goals each to check the 10N operations of March C−, the first failing location, stuck-at, transition, aliasing, and a specified inversion-coupling fault model, as well as stalls and reset during a test. Cross-check Python's planned operations and independent cell models against SV's actual operations and fault models. The example does not evaluate physical SRAMs, word-oriented tests, coverage of all manufacturing faults, ATPG, or functional safety certification.

With Python 3.14.7, Icarus Verilog 14.0 development version, Verilator 5.052, SystemRDL Compiler 1.30.1, and UVM 2020-3.2, all 7 smoke/nightly tests succeeded. Each parent reports seven verdicts. The children report 99/127 cases: 84/108 from 12 configurations of six circuits plus 15/19 from the generated RAL. Each configuration reports mutation detections separately from normal-run coverage goals. All 36 new self-tests also succeeded. The existing 407 tests are not added to the count of tests re-executed this time; the verification plan covers a total of 443 tests (311 local + 132 for GitLab). Confirmed that the hash of the source in the execution manifest matches the hash of the external UVM src.

The common simulation plan covers 32 examples, 73 configurations, and 513/659 JUnit cases. Updated the README, each procedure and existing examples, FAQ, and guidance on UVM, continuous regression, cross-verification areas. Referenced primary sources for Arm AXI, AMD Stream, CRC RevEng, and Microchip March C−, and clearly specified the selection policy and scope of correspondence for the instructional materials. We did not register the examples in GitLab, start CI, or change the CI configuration.

The final checks covered 154 Python files and 47 JSON files, 103 Mermaid diagrams and 220 Markdown tables across 99 documents, 833 local links, 98 heading references, and whitespace in added or modified files. Also cross-check the VCD and generated artifact hashes for each execution.

## Review corrections for 7 additional examples (2026-10-28)

We reviewed the new RTL, testbenches, independent models, aggregation, and documentation and made the following corrections.

- In the DMA ownership example, the address alone determined whether a read went to internal descriptor memory or external data memory. We reproduced the failure to complete when a transfer started at source address 6144. We fixed the routing decision to use the ID as well: ID=0 for descriptors and ID=1 for copy data. Added to fixed-depth cases of depth 2 and 4, and to self-tests.
- In this example, the initial memory pattern repeated every 256 bytes, so the source and destination could already contain identical data. We incorporated upper address bits into the initial values and verified that the copy changed the final memory contents. Also specified that the return count is 8-bit and wraps around at 256.
- Reproduced the issue where the R-data order for the same ID is disrupted when the signed sequence number of the AXI response order overflows just before the overflow point. The fix tracks relative rank among outstanding buffer entries and closes the gap whenever an entry is returned. This avoids sequence-number overflow. Added a slot reuse test for continuous batches without reset.
- The Stream DMA AW address checker used the W acceptance count, causing a false failure with valid W-first behavior. Modified to an AW-only counter and added fixed and random tests that generate W-first behavior with a 1-beat test buffer. The number of goals increased from 12 to 13 per configuration.
- Reproduced a case where a defective RTL that completes without waiting for a B response is treated as normal. Added a self-test that cross-checks the counts of AR, R, AW, W, and B at the end, as well as Stream input/output, to reject defective RTL.
- Only the upper value of the counter changed, and the carry target was incremented, allowing the target to be reached even during a stopped LOAD. Added checks that count only a carry or full-width wrap caused by an enabled addition. A change caused by LOAD does not increment the count.

Referenced [Arm AXI specification](https://documentation-service.arm.com/static/602a9df190ee6824a1e02b98) sections A3.3 and A6 for AW/W independence and response ordering for the same ID. Updated counts and verification scopes for each README, common procedures, root README, and continuous regression.

The count of added 7 examples increased by 5 to 41. All 67 suites including existing examples, totaling 448 cases (316 local + 132 for GitLab), passed. We also reran smoke and nightly for all seven examples. Both parent runs passed seven checks, and the children passed 99 smoke and 127 nightly cases. Kept coverage for normal runs and negative test judgments separate, and cross-checked hashes of executed sources, artifacts, and external UVM src.

We checked 154 Python files, 48 JSON files (47 in examples and one in tools), and 12 YAML files. Across 99 documents we checked 103 Mermaid diagrams, 220 Markdown tables, 833 local links, and 98 heading references. We also checked whitespace in the diff. We did not register the examples in GitLab, start CI, or change the CI configuration. The figures recorded above when the example was introduced are retained as results for that revision.

## Figures and tables added to seven examples and the aggregation procedure (2026-10-28)

We added eight Mermaid diagrams and eight supplementary tables to eight READMEs: the seven examples for generated RAL, AXI response ordering, DMA ownership, stream DMA, CRC, counters, and MBIST, plus the aggregate procedure. Alongside the existing architecture diagrams, the new material explains predicted and observed PENDING reads, concrete response order by ID, IRQ acknowledgment and reclamation, five-byte transfers and W-first handshakes, CRC byte order and held results, snapshots across a carry, continuing all operations after fault detection, and how to read parent verdicts and evidence.

The new eight diagrams were drawn in SVG and PNG, and Japanese labels and placement were confirmed. With Mermaid 11.17.2, I am checking the syntax of all 99 document items and 111 diagrams, the number of columns in all 228 Markdown tables, 833 local links and 98 heading references, and whitespace in code fences and diffs. The existing diagrams, execution commands, and 342 tracked files outside the documentation matched their contents before the additions. We also checked the AXI response order and numerical CRC examples against the existing independent Python models. The scope of this review is the figures and document structure.

## Six examples (2026-10-28) supplementing the verification coverage

Added `examples/local-secure-lifecycle/`, `local-performance-monitor/`, `local-cdc-handshake/`, `local-jtag-tap/`, `local-address-map/`, `local-lockstep-monitor/`, and the aggregate runner `local-gap-regression/`. The RTL, testbenches, standalone models, and figures in the instructional materials were created in this repository. We reused the existing common runner, evidence utilities, and Icarus execution flow. We did not reproduce external RTL or verification IP.

The six examples supplement the following areas identified in the verification coverage inspection as instructional materials for digital behavior.

- Security lifecycle: secure/insecure attributes, locking, debug key attempt limits, key erasure on tamper, and W1C IRQs. This example permits secure reads of the key for checking. Its key-handling rules are specific to the teaching design.
- Performance monitor: outstanding transaction count of tagged requests, completion count, maximum latency, completion count and elapsed cycles in the measurement interval, and error responses. Limited to 8-bit maximum values and simulation cycles.
- CDC handshake: 4-phase req/ack for multi-bit signals, pulse synchronization via toggle, and asynchronous assertion and synchronous deassertion of reset. Handles 2/3-stage synchronization, three types of clock ratios, and jitter. Does not address the physical characteristics of metastability.
- JTAG TAP: 16-state TAP, IR/DR, IDCODE, BYPASS, SAMPLE/PRELOAD, EXTEST, and 8-bit boundary scanning. This does not establish conformance with every IEEE 1149.1 instruction and mandatory behavior.
- Address map: decoding of RAM, timer, and GPIO, aliases, unassigned accesses, byte strobes, 2-bit IRQ aggregation, and W1C. Simple zero-wait bus, not address translation of a real APB or real SoC.
- Lockstep monitoring: two-core comparison, 1-bit fault injection, safe state, resynchronization upon recovery, illegal instructions. The example does not demonstrate lockstep operation on a physical CPU or establish safety certification.

Each example has two configurations and four mutation types. The normal-run coverage goals number 15 for security, 13 for performance, 14 for CDC, 12 for JTAG, 13 for the address map, and 12 for lockstep. Fixed scenarios and random stimuli are prepared separately, and negative test observations are not added to the normal run coverage. Python does not replicate RTL bit assignments or shift registers; it separately maintains registers, requests, responses, and state transitions.

On 2026-10-28, with Python 3.14.7 and Icarus Verilog 14.0 development version, 6 examples of smoke/nightly succeeded. The parent JUnit has 6 items each; the children have 84 smoke items and 108 nightly items. The six self-tests total 33 items (5 security, 5 performance, 6 CDC, 6 JTAG, 6 address map, 5 lockstep); adding the 4 items from the aggregate runner yields 37 items. The local verification plan, which adds 37 items to the existing 316 items, totals 353 items; the overall total, including 132 items for GitLab, is 485 items. We ran the 37 new checks. We did not rerun the 316 existing checks on this occasion. The execution results of the existing examples were not reused for the new examples.

The README, common procedures, and verification-scope checklist now identify each example’s scope, primary sources, run commands, and limitations. We did not register the examples in GitLab, change the CI configuration, or start CI.

## Review, figures/charts, and recurrence prevention for the 6 added examples (2026-10-29)

We reviewed the six examples and aggregate procedure added in `bc0aee7` and corrected the following issues in the RTL, expected values, checkers, and coverage.

- The performance monitor accepted tags 2 and 3 even with SLOTS=2, creating requests not included in the outstanding transaction count. Valid tags range from 0 to SLOTS−1. A response outside that range is invalid. We reproduced the case where a 300-cycle wait is truncated to the lower 8 bits. Specify saturation at a maximum value of 255; the RTL computes the saturation elapsed value per request, and Python computes it from the time difference without width limitation. Response interleaving coverage is determined by independent reception order.
- The CDC adds the target for pulses accepted and pulses even outside clock edges, allowing a single pulse to satisfy the continuous pulse target. We changed the stimulus to count only rising edges on the transmitting and receiving clocks and to produce real wait edges and two pulses. Cross-check data, transmission count, reception count, reset discard count, and remaining pulse count against the cycle model separately, and flush them before completion. The independent comparison still rejected the result when the same data corruption was injected into both the RTL and the cycle-by-cycle expected values. Jitter profile3 is also made mandatory, and the target for each configuration is updated from 14 to 15.
- In JTAG, the pin values in normal mode were not reflected until Update-DR, and there was no PRELOAD output hold stage. Capture/Shift and output hold use separate stages. The IR and the output-hold stage update on the falling clock edge in their respective Update states. When EXTEST is selected, the PRELOAD value is driven and held during shifting. Unimplemented IRs are redirected to 1-bit BYPASS, and the LSB-first random IDCODE instruction is corrected. We changed the even-valued test ID to 0x12345679 so its LSB is 1. The documentation identifies it as a test value without a JEDEC product registration. Python predicts using LSB-first bit sequences, and recovery by applying TMS=1 five times is also checked in the actual RTL from all 16 states. Add two PRELOAD targets, making 12 to 14 targets per configuration.
- The address map does not directly compare GPIO outputs, and the short normal-case accepted buggy RTL that always sets outputs to 0. Compare pin values every cycle, and read back all 64 words of RAM after the final write. Added the last word alias, zero strobe, timer/GPIO events, and W1C conflicts to fixed cases and self-tests.
- Lockstep limited error_code comparison to when the previous operation was an illegal instruction, and the state after the final operation was also unobserved. Compare code every cycle, and place observations after the final operation. Reproduced the oversight of the final operation of buggy RTL that always sets LOAD results to 0, and confirmed rejection after the fix. Recovery and re-detection coverage also verify the actual state, not the point at which recover is presented.
- Security also compares key erasure during tampering immediately after the update edge, adding a conflict with key writes. The coverage check now excludes nonsecure SCRATCH reads from the secure-read goal. Explained that SCRATCH cannot be written during tamper input, the DEBUG key is a dedicated input rather than wdata, and the differences for lifecycle=1 to 3 are unimplemented. We also documented the limits of the implementation. LOCK and tamper do not clear the history of successful authentication, and this history does not authorize access to an actual debug port.

We used [AMD XPM_CDC_PULSE](https://docs.amd.com/r/en-US/pg382-xpm-cdc-generator/XPM_CDC_PULSE) for pulse spacing and [AMD UG570](https://docs.amd.com/r/en-US/ug570-ultrascale-configuration/Device-Identification-IDCODE-Register) and [Intel's boundary scan documentation](https://cdrdv2-public.intel.com/820039/ug-ag-jtagbst-820038-820039.pdf) for JTAG IDCODE, PRELOAD, and falling-edge updates. Did not directly use the intervals, reset conditions, or instruction numbers of external macros as the training material specifications.

Added 12 recurrence prevention items, and this confirmation of 49 items (6 examples 45 + parent 4) all succeeded. Smoke and nightly passed for all six examples and 12 configurations. Child JUnit reports list 84 smoke and 108 nightly cases. The parent records six verdicts in each profile. In each configuration, the expected checkers detected all four mutation types. Those runs were excluded from normal-run coverage. We checked all 40 source hashes from each profile against the current files. The overall verification plan has 497 items (365 local + 132 for GitLab), but did not add the existing 448 items to the number of verifications performed this time.

Added 7 Mermaid diagrams and 7 tables to the 7 items consisting of each example and the aggregation procedure, and also modified the existing configuration diagram of the performance monitor. We rendered and inspected the eight new or revised figures. Checks covered 125 Mermaid diagrams and 255 Markdown tables in 106 documents, 875 local links, 98 heading references, 168 Python files, 54 JSON files, code fences, and whitespace in the diff. We retained the execution commands and JUnit hierarchy and updated each example's assumptions and exclusions. We did not register the examples in GitLab, change the CI configuration, or start CI.

## Review of Japanese expressions and terminology (2026-10-29)

Reviewed 106 Japanese documents and revised the body text, headings, and figure labels of 92 items. Standardized "transaction" for bus operations as "Transaction", post-change re-verification as "Regression", and "direct test" as "Directed test". The glossary now uses “negative test” and distinguishes normal runs that verify required behavior on the reference RTL, checks that detect deliberate faults or invalid verification conditions, and self-tests of the verification environment. Since normal runs also include verification of DUT abnormal responses, these have not been uniformly replaced with "error case tests".

The documentation explains an aggregation “gate” as a pass/fail check. It retains the established terminology for gate arrays, gated clocks, and clock gating in descriptions of circuits and language features. Organized terms such as outstanding transaction count, measurement interval, scoreboard, and front-door access into expressions that clarify the target and processing. We clarified that the counter mutation called “raw upper-word read” returns the current upper word instead of its saved value. Updated obsolete UVM-unimplemented descriptions in the glossary to references for current execution examples, and distinguished between unimplemented plans for random verification procedures and implemented UVM examples.

For notation references, refer to Cadence's [Japanese explanation of functional coverage, assertions, and regression testing](https://www.cadence.com/japan/archive/soconline/vol22/tech/tech_1.html) and [Japanese explanation of performance verification using transactions](https://www.cadence.com/ja_JP/home/for-testing-only/newsoc/2021/may/volume34/issue2.html), and Synopsys's [Japanese description of verification products](https://www.synopsys.com/ja-jp/verification.html). The glossary definitions also explicitly state the execution categories and aggregation rules within this repository.

We verified that hashes of the 374 tracked non-document files, the 163 non-Mermaid code blocks, and inline identifiers, APIs, and commands all matched their pre-change versions. The recorded specification values, counts, and run results were also preserved. Updated references with changed heading names, and verified 878 local links and 98 heading references across 106 documents, the syntax of 125 Mermaid diagrams, the column counts of 255 Markdown tables, code fences, and diff whitespace. The 30 figures with changed labels are drawn as SVG/PNG, and their placement is also verified. The scope of this review is document expression and structure.

## Incorporation of the functional cross-coverage proposal (2026-10-29)

The provided `docs/feature-interaction-coverage-proposal.md` is retained as a review record, and the operational plan is reflected in cross-verification between functions, reduction of verification scale, functional coverage, and generalized verification procedures. In addition to configurations, model prior state, acceptance, and relative timing. Review the required interaction strength and priority groups, then select additions for unhit goals using actual observations and verdicts from existing tests. The records distinguish coverage promised by the plan, coverage actually observed, and a pass supported by a correctness check.

We added `docs/templates/interaction-coverage-plan.md` with fields for the model, target set, evidence, missed targets, comparison cost, and adoption decision. Links are established from Sign-off, scope of application, FAQ, glossary, and README to corresponding explanations. We added a derivation showing how nine rows for four factors at three levels cover 54 pairwise goals, and an example in which deleting forbidden rows alone also loses legal goals. These figures are not measured counts of RTL tests or measurements of savings on a product.

We checked the existing testbench and documented in the trial plan when it samples the 32 APB/interrupt crosses: the target bit's PENDING value before the transfer must be 1, and a valid W1C transfer must complete. The per-configuration checks retain 44 goals for wait=0 and 45 goals for wait=1 or 3. These are counted separately from the 12 goals in the planning example. We did not implement the comparative trial, generator, or automated collector, or change the RTL, runners, existing catalogs, or GitLab CI.

The primary references cited are the Accellera UVM 1.2 User's Guide sections 4.10.1–4.10.2, NIST SP 800-142, NIST IR 7878, and guidelines for order selection and event sequences. The procedures and templates are operational proposals for this repository and do not mean that the cited sources have demonstrated this proposal or LSI sign-off criteria.

Checked the relative links and heading references for 108 documents including new proposals and record templates, 127 Mermaid syntax instances, and the column counts of 274 tables. For the 4-factor 3-level table, it was independently confirmed that 9 rows cover 54 two-factor targets out of the 81-row full combination, that three-factor coverage is limited to 9 out of each 27 cases, and that deleting prohibited rows causes achievable targets to be lost. The 374 tracked non-Markdown files and the existing executable code blocks were unchanged.

## Application of the cross model to APB + interrupts (2026-10-29)

Created `examples/local-apb-irq-coverage/` and applied the functional cross coverage proposal to the existing APB + interrupts teaching material. For each interrupt source, measure separately the 96 two-factor goals involving prior PENDING, the mask, W1C clear, and the event, the 32 priority goals with prior PENDING = 1, and the 48 timing goals with the event one edge before, coincident with, or one edge after W1C. The 44/45 targets of the existing catalog are retained, and the 4-factor 64 targets are displayed separately as diagnostics. The two normal RTL files and the existing catalog were unchanged.

Arbitrary TRACE output and REGISTER_MUTATION (default 0) were added to the existing APB + interrupts testbench. Collect observations from pre- and post-update real signals and cycle-level judgments, separating planned satisfaction, actual reach, and pass status after all checks are complete. The existing 12 APB and interrupt tests passed with the usual command, COVER output, and JUnit count preserved. Reuse the existing common runner for process execution and termination judgment, greedy selection, and aggregated evidence processing.

The candidates are 114/116 cases in total: existing boundary cases, 2/4 random cases, 64 state cases, and 48 timing relation cases. From the passed learning results, retain existing cases, select candidates to fill gaps, and newly execute all candidates and post-selection cases. Verify up to the first scheduled detection for each method using fixed-order cases included in each method, covering six types: missing saves during masking, mask ignoring, IRQ holding, clear priority, early writes in SETUP, and side effects of illegal writes. Mutation observations do not count toward positive-run passes.

Execute smoke and nightly tests with wait=0/1/3 on the Icarus Verilog 14.0 development version; all 61 aggregated judgments succeeded. With seed=17 and default operands, 36 cases with wait=0/1 and 30 cases with wait=3 were selected from all 114 smoke candidates; the number of check cycles was 1847→1124, 2512→1556, and 3823→2284. Nightly selected 6/9/12 cases from 116 cases, resulting in 15911→14874, 22315→20987, and 35230→33317 cycles. In every configuration, both methods retained 96 pairwise goals, 32 priority goals, 48 timing goals, the existing 44 or 45 goals, and detection of all six error types.

All 16 new self-tests passed. They also verified that the checks reject missing, duplicate, or unknown observations, input mismatches, wrong time windows, incorrect implementations on normal runs, unreached goals, omitted additional candidates, build failures, and attempts to overwrite existing outputs. At this point the local self-test plan contained 365 + 16 = 381 cases, separate from the 132 GitLab example cases. This entry does not record a rerun of all 381.

The measurements include the cost of learning, preparation, version discovery, builds, reruns, and mutation detection. Nightly used about 5–7% fewer cycles. The reduction in case count cannot by itself establish cost savings. Commercial license usage, peak memory during measurement, and the cost of manual analysis were not measured. The checked-cycle count is the number of observed input rows. Initial clock cycles outside the measurement interval are excluded. These results do not compare run times with the original APB regression, establish savings on a product, or demonstrate full protocol compliance.

Added guidance from the README list, proposal status, functional cross-functional coverage and degradation procedures, record templates, FAQs, and existing APB examples to new execution examples. We did not change the GitLab CI configuration, add jobs, or start CI. We cross-checked the hashes of the sources actually run against the smoke and nightly manifests and the current files. We saved them with each case's waveforms, observations, and pass/fail result.

## Review of the entire document and operational confirmation of all verification examples (2026-10-30)

We reviewed 109 tracked Markdown documents and corrected technical descriptions, counts, run conditions, and Japanese wording. Defined "degradation" meaning reduction of functional verification executions as "reduction" and distinguished it from ATPG "fault degradation." We clarified terminology such as “prioritized interrupt” and “simulator,” when a write becomes visible in memory, which errors the CRC can miss, and how the tests handle invalid inputs and detect mutations. Historical work records in this document retain the terminology used at the time.

Technically, corrected a diagram that confused SVA sampling in Preponed with evaluation in Observed after NBA updates. We distinguish an inconclusive UVM run that hits the wall-clock time limit from a test failure caused by a missed response deadline in the specification. We also clarify the scope of the unbounded equivalence proof. Compiled and executed the SVA checker included in the book with Verilator, confirmed pass for normal operation, coverage reach after contention, and detection via `IRQ_SET_WINS` when changing to clear priority.

The IEEE 1800 case study now states the date of its records and its dependence on the upstream directory layout. We checked the report on matching unregistered tests against the upstream commit and ledger from that date. We corrected the breakdown of 45 tests, the pending totals of 512 tests, 803 decisions, and 1,198 pairs, and the 4,153 rows checked by execution. We corrected the record to show that resolving one requirement interpretation leaves the clause `in_progress` if a different issue in that clause remains open. The outdated description of the input digest for the matching procedure has been aligned with the implementation that matches the snapshot at approval of this repository. In the simulator differences documentation, three descriptions, including dynamic array generation that was broken during URL conversion, have been restored.

The operational verification was executed using Python 3.13.15, Icarus Verilog 14.0 development version, and Verilator 5.052. For formal verification, SystemRDL, and cocotb, fixed dependency packages for each example were installed in dedicated virtual environments; for UVM, the 1800.2-2020.3.2 package was obtained using existing preparation scripts and its Hash was verified.

- All 513 self-tests across 75 directories succeeded. The breakdown is 132 tests for GitLab and 381 tests for local execution. The initial run of six SystemRDL cases lacked the required packages and was not counted as a pass. We reran them in a dedicated environment and confirmed that they passed.
- All 71 `run.py`s, including the Aggregate runner, were executed directly or from a parent. All 109 runs, including smoke/nightly for GitLab and formal verification, succeeded. The 211 generated JUnit files had no failures, errors, or skips, and the hashes of the 282 source files recorded in the 211 manifests matched the current files. The parent verdicts and the numbers of child tests are counted separately.
- The reference matching kit reproduced the upstream layout in a temporary directory, and 10 items succeeded: 9 approved snapshots and 1 section split. Checks that require the original requirements ledger, test suite, or standards documents were outside the scope of verification using this repository alone.
- Verified 952 relative links and 139 heading references across 109 documents, column counts in 280 Markdown tables, code fences, syntax in 128 Mermaid diagrams, and `git diff --check`.

This change involves documents only. Within the scope reviewed, we found no clear errors in the RTL, Python, or C/C++ that required further changes. Jobs for GitLab were also executed locally; GitLab CI was not started. Command logs, JUnit, manifests, and inspection results are saved to `artifacts/review-20261030/`.

## Incorporation of Qiita and mxfp4 specifications and circuits (2026-10-30)

Added `examples/local-mxfp4/` from [Qiita design specification article](https://qiita.com/sukimaengineer/items/ead428dd5487ae3cd7da) and the mxfp4 repository (private). The source of incorporation is fixed to `347edbb8e45454e84945a13c1815e08937feff3f`, and 106 files such as specification Rev.1.0–1.3, appendices, figures, RTL, SV/UVM verification environment, reproducers, and Makefile are saved. The SHA-256 of the original files and their acquisition sources were recorded in `upstream.json`. (Addendum: Since the source was not publicly available, the scope was narrowed to 28 files of RTL and plain SV testbenches on 2026-11-13.) See [Record of correspondence](#external-review-20261113). ) The upstream source had no LICENSE file. We did not add a new license notice to the original files.

We used the implemented Rev.1.3 as the reference. A prototype begun from the article’s description alone was set aside. It can execute MXFP4 block dot product, 4×4 GEMM, quantization from FP32, FIFO, near/far, gradual underflow, and 3/4 scaling. Appendix B specifies the FP16/MXFP8 extensions. The original RTL does not implement them. The UVM environment in Appendix A was also incorporated, but execution with UVM, Ghost, and commercial simulators is not included in this success.

The following were corrected or added during incorporation:

- Cleaned up the names of the reference model's `x/y` and `X/Y`, resolving the SIMILARNAME warning in Verilator 5.052. The class's random-element array was changed to a packed array with the same element layout, avoiding UNDRIVEN warnings for the generated temporary array. Verification of constraint and randomization success was maintained.
- The original SV test could report an error and still exit with code 0. We changed mismatches and simulation timeouts to exit nonzero via `$fatal`. The build destination absolute path in the Makefile and the specification of the Verilator executable were also corrected.
- The GEMM test is now configurable. We tested 4 × 4 with KBLK=4, 4 × 4 with KBLK=1, and 2 × 3 with KBLK=3. Verify all outputs, completion cycles, output hold before done, cancellation by reset during processing, and restart while holding the input buffer. The specification that had KBLK=1 as unsupported and the skeleton declaration that could result in a width of 0 were aligned with the implementation and verification results.
- An independent Python rational-number model and an SV testbench were added. Terms with extended exponents retain their range until addition. The model rounds at each accumulation step. Cross-check all 256 element products, all 7 midpoints with adjacent values and signs, all input positions for special values, extreme scales, order dependence, and random sequences. We also check independently that an incorrect expected bit triggers `BDP_DATA`.
- Organized the specification's explanation of 'exact calculation using real', the difference from the method of summing all columns and rounding only at the end, the direction of quantization bias, the difference between unbiasedness assuming probabilistic rounding and RNE, and the UVM implementation status. Fixed incorrect Markdown links and unescaped vertical bars in tables, including in the old version. We made no functional changes to the arithmetic RTL.

Pass/fail judgments for 19 smoke and 19 nightly tests succeeded using Python 3.14.7, Verilator 5.052, and Z3 on the PATH. In 12 nightly SV executions, there were a total of 4,649,535 checks and 0 errors. Independent rational matching compared 7,259 input cycles across 4 configurations, yielding 1,548 results per BDP and 1,144 results per encoder. These counts do not represent parent or child JUnit counts or a native covergroup coverage percentage. The 8 new self-tests and 14 existing common runners also succeeded. The current plan for all self-tests is 521 items (132 for GitLab, 389 local), but this does not mean all existing items were re-executed this time.

Evidence, logs, JUnit, VCD, and rational vectors are saved in `artifacts/qiita-gemm-20261030/`, which is outside Git management. The README example index and common procedure link to the example. We did not add it to or run it on GitLab CI, or write to the upstream repository.

## Implementation of FP16/MXFP8 extensions (2026-10-30)

Per the request after the above ingestion, implemented FP16, MXFP8 (E4M3), and MXFP4 dot products, GEMM, and conversions from FP32 in `examples/local-mxfp4/rtl/` based on Appendix B, Option A. Element layout uses a 136-bit common bus, with 8/16/32 elements per cycle. Retains the existing MXFP4 circuit and shares the FP32 adder core. Implementation specifications, I/O contracts, rounding positions, and execution procedures are described in `MULTIPRECISION.md`. The scope excludes E5M2 and BF16, three-mode support in the UVM environment, synthesis, STA, and PPA evaluation.

The implementation and specification review led to the following corrections.

- The product of finite FP16 values is converted to an exact FP32 value, and RNE is performed at each stage of the balanced addition tree (8→4→2→1) and at the accumulator addition per cycle. We corrected the draft description of the reference model as a “sequential FP32 sum” and checked an example whose result differs from sequential addition.
- E4M3 accumulates 32 products exactly across two beats in a signed 42-bit value. The implementation and its checks treat the block-end conversion to FP32 and the subsequent accumulator addition as separate rounding points. The exponent correction is sa + sb − 272.
- We fixed an E4M3 encoder bug that incorrectly returned zero for every relative exponent of −10 or lower. Denormalized values are rounded with RNE in steps of 2^-9, distinguishing the halfway tie and the value immediately above it. Even when rounding to a NaN code at the maximum exponent, saturate to 448. FP16 conversion handles denormalized numbers, Inf, and normalized NaNs.
- Retain the scale of the first half-cycle of MXFP8 upon acceptance, and correctly compare it with the second half-cycle even if an input idle period intervenes. When a mismatch occurs, generate a diagnosis and adopt the scale of the first half-cycle. The checks also diagnose a mid-operation mode change and a nonzero FP16 header. Computation uses the captured mode. Rejects reserved mode, and retains data and control information when output is stopped.
- Fixed the mismatch in index widths between the common address port and the A/B individual buffers in the original rectangular GEMM. Check the full-width address before narrowing it and ignore out-of-range writes. Does not change the numerical calculation of valid addresses.

An independent Python rational-number model and a SystemVerilog testbench checked multiply-accumulate, conversion, and GEMM in three modes, output stalls, reset and restart during processing, and a nonzero exit for an incorrect expected value. For FP4, directly compares the bit sequences and cycles of the existing BDP/GEMM and the conversion results of the existing encoders. GEMM configurations are 4×4 with KBLK=4, 4×4 with KBLK=1, and 2×3 with KBLK=3.

With Python 3.14.7, Verilator 5.052, and Z3, all 26 smoke/nightly tests including existing parts, the mapping for 15 requirement groups, and 18 self-tests succeeded. The nightly run included conversions via FP32 for all 65,536 element pairs of E4M3 and all 65,536 FP16 codes, resulting in 67,289 BDP results, and cross-checked 2,481 encoder inputs, 9,193 encoder outputs, and 134 GEMM operations each. NaN conversions are compared against normalized NaNs as specified. The results do not establish coverage of every pair of FP16 elements or every possible FP32 input. The current plan for all self-tests comprises 531 tests (132 for GitLab and 399 local), which is distinct from the 18 tests in this instance.

The hashes of the 96 sources recorded in the manifests for both profiles matched the current version. I also verified the syntax and whitespace differences for 1,026 local links across 125 documents, 139 heading references, 483 Markdown tables, code fences, and 130 Mermaid diagrams. Evidence is stored in `artifacts/multiprecision-20261030/`, which is outside Git management. We did not add jobs to or start GitLab CI, or write to the upstream repository.

## Review and verification reinforcement of FP16/MXFP8 extensions (2026-10-30)

Reviewed the additions to `b3cd107`, and confirmed numerical conventions, pipeline, input/output control, independent models, and pass/fail criteria. We found no new defects in the arithmetic or control RTL within the reviewed scope and made no RTL changes. The verification side made the following corrections.

- The configurable GEMM testbench used a fixed 512-bit expected value that truncated results for configurations with more than 16 outputs. We fixed the width. Changed the expected value width to 32×ROWS×COLS.
- The GEMM runner checked the completion count but did not require the expected number of comparisons to pass. The updated check requires the observed number of comparisons to match the plan, including output stability before completion, the final result, comparison with the existing circuit, cancellation on reset, and rejection of a start request.
- Round-tripping every FP16 encoding does not test how ties are rounded. For each of the 31,743 adjacent pairs of nonnegative finite FP16 values, the nightly suite now tests the midpoint and the FP32 values immediately below and above it. There are 190,458 elements in total, combining positive and negative. The expected result is derived independently of the conversion model from adjacent FP16 codes and the parity of their significands. We added carry-over for each exponent and the boundary between denormalized and normalized numbers to smoke.
- We explicitly check examples where the result changes when the two-stage rounding at the end of an MXFP8 block and in accumulation is omitted, mid-mode changes across all modes, and the initial output timing of the encoder. We also corrected the existing FP4 circuit comparison so an unintended change to the input mode could not change the reference in the same way.
- For rectangular GEMM, write to every representable out-of-range address and verify that subsequent matrix results remain intact. We added a check to ensure that existing non-zero results are retained even when the reserved mode startup is rejected.

With Python 3.14.7, Verilator 5.052, and Z3, 26 smoke (seed 42) and 26 nightly (seed 17) tests each, 15 groups of requirements, and 19 self-tests including existing MXFP4 all passed. The nightly tests include conversion of all 65,536 E4M3 element pairs and all FP16 codes, in addition to the midpoint checks above. The encoder checks covered 8,429 inputs and 32,985 output beats. The additional GEMM configurations of 1×1 with KBLK=1, 3×2 with KBLK=3, and 5×4 with KBLK=1 were each executed 22 times, all successfully. In the 3×2 configuration, the mutation removing the B-buffer bounds check built successfully and was detected by `MP_GEMM_DATA`. Confirmation of these additional configurations and mutations was performed during a review run separate from the 26 tests of the default runner.

Hash matches for 96 source files across both profiles, 1,026 local links and 139 headings in 125 documents, 483 Markdown tables, 130 Mermaid diagrams, and whitespace in Python syntax, JSON, and diffs were all verified. The current plan for all self-tests comprises 532 tests (132 for GitLab and 400 local). Command logs, JUnit results, VCDs, additional configurations, and mutation verification scripts are saved to `artifacts/mp-review-20261030/`, which is not under Git management.

## Overall review: Strengthening APB reset response and verification gaps (2026-10-30)

Reviewed the RTL, testbenches, runners, and documentation for all verification examples. The only RTL differing from the specification was the reset response for two APB registers. Otherwise, there were verification gaps where the design would pass even with incorrect implementations of the behavior described in the README or requirements. For each item, we injected a fault into a working copy and confirmed that it passed under the original plan, then failed at the expected check label after the plan was corrected.

The following were fixed in the RTL:

- `local-apb/rtl/apb_regs.sv` and `local-apb-uart/rtl/apb_uart.sv` returned PREADY=1 during ACCESS in reset and also returned PSLVERR=1 for invalid addresses. Aligned with the specification that transfers are not accepted during reset and PSLVERR occurs only in the completion cycle; gated PREADY with `rst_n`, same as `local-access-control` and others. Added checks for PREADY and PSLVERR during reset to the APB, APB+interrupt, and APB+UART testbenches. `local-bus-bridge`, `local-cdc-bridge`, and `local-apb-irq-coverage`, which reuse `apb_regs`, also passed.

The following were strengthened on the verification side.

- UART: Because the line was returned to high immediately after a short stop bit, an erroneous implementation that omitted waiting for line recovery passed. Changed to stimulus that keeps low for 2 bits (APB+UART is similar). We also added a case in which a parity error coincides with a low stop bit. The parity-enabled configuration has 9 requirements and 23 goals.
- In the APB and UART boundary test, the testbench did not read STATUS after receiving a frame with an error. As a result, the smoke run with parity disabled missed a stuck-at fault on the error bit. Read STATUS after a framing error (including a parity error when parity is enabled).
- APB and interrupt cross coverage: `selected/fresh` checked only the stage name supplied by the caller, and `selected/mandatory` used the same condition as `selection`. We changed the first check to verify that a rerun reproduces both the training trace's SHA-256 and the checked goals. We removed the second check. JUnit has 58 cases in all 3 configurations and 20 cases in 1 configuration.
- The MXFP4 extension's runner had not checked the output-stall cycle counts reported by the dot-product and encoder testbenches. Added match with the planned value as a pass condition.
- The bus and address tests now exercise unmapped ranges and high addresses in the address map, AHB error responses at the 0x14–0x1F boundaries, and access protection at addresses whose low five bits match an existing register. AXI4 checks BVALID before WLAST acceptance and read-back of an invalid write destination. AXI response reordering also causes failures for RESP X.
- Post-reception hold: In width conversion, multiple master connections, and access conflicts within the same region, confirm that the upper-side values are inverted after AW, W, and AR are received, and the values at the time of reception are retained and used. We expanded the width-conversion example to 36 directed operations so it also detects a stale response code when nothing else changes.
- New timing and contention cases cover the CDC handshake (present different next data while a request is active), the asynchronous APB bridge (SETUP, wait counts, and register initialization on a one-sided reset), DSP (input VALID during processing or while output waits), credit flow (a send on a full channel coincident with credit return), the 64-bit counter (LOAD_HI and COMPARE_HI while enabled), and low power (capture retain when accepting sleep_req).
- DMA and memory checks cover DMA state after IRQ clear, rejected writes, and simultaneous start and abort. They also cover a ring-descriptor DMA interrupt before completion, the ownership ring’s IRQ on each clock, and cleaning or evicting a clean, stale cache line after DMA changes the backing address.
- The additional cases cover MBIST (start while busy, holding done and clearing busy, and clearing the record by restarting after failure), prioritized interrupts (a write to a read-only register), SPI (holding MOSI during idle), and the security lifecycle (a smoke test for clearing a key slot on reset). For access protection, only a reset after locking can earn credit for `reset/reconfigure`.
- cocotb: Previously `access/wait-policy` was reported unconditionally. It is now reported only when PREADY is observed after the configured number of wait cycles. We added an unaligned address to the directed tests and corrected the README's requirement count from three to two. We did not run this example because cocotb was not installed in the environment. Also corrected the target count in the CDC handshake README to 15.

With Python 3.14.7, Icarus Verilog 14.0 development version, Verilator 5.052, and Z3, the modified examples for smoke/nightly, 38 common runners, smoke for differential verification (613 JUnit cases), 4 examples modified for GitLab (APB, APB + interrupt, APB + UART, UART) in all configurations, 26 MXFP4 cases, and the simulation phase of six aggregate runners (`core`/`simulation`) succeeded (only `local-cocotb` within `local-advanced-regression` failed due to missing dependent tools). Of the 532 self-tests, all except three `local-register-spec` tests passed. Those three lacked the systemrdl dependency. The total test count did not change. The JUnit plan for common runners (smoke 597 cases / nightly 767 cases) and the scheduled case counts for GitLab CI (311 cases / 384 cases) also remain unchanged. We did not run examples requiring UVM, cocotb, SBY, or systemrdl because their dependencies were unavailable. We did not apply or run this change in GitLab CI.

## Execution confirmation of examples using external tools (2026-10-30)

At the time of the review in the previous section, examples using UVM, cocotb, SBY, and SystemRDL, which could not be executed due to missing dependent tools, were confirmed. Tools are prepared in a temporary working area rather than being installed across the entire system.

- Formal: Introduced a fixed version of `local-bus-formal/tools-requirements.txt` (YoWASP Yosys 0.70.0.0.post1259 and SBY, wasmtime 47.0.1, z3-solver 4.15.3.0) into the virtual environment.
- UVM: we fetched Accellera UVM 2020-3.2 using `local-uvm/setup_uvm.py` and verified the archive’s SHA-256 digest.
- cocotb 2.1.0, systemrdl-compiler 1.30.1: Introduced fixed versions of each `tools-requirements.txt` into separate virtual environments.

With Python 3.14.7, Icarus Verilog 14.0 development version, and Verilator 5.052, all of the following succeeded as planned. The number of JUnit items matches the descriptions in each README.

- Formal checks in smoke and nightly include FIFO depths 1 and 3 (eight checks each), 45 AHB/AXI-Lite tasks, 18 AXI4 checks, 16 FIFO equivalence checks, 16 completion deadline checks, and 24 counterexample replays.
- UVM smoke/nightly totals were 13/17 for APB UVM and RAL, 17/21 for constrained-random UVM, 15/19 for generated RTL with UVM RAL, and 17/21 for SystemRDL-based specification generation.
- cocotb: 14/18 items (smoke/nightly). An actual cocotb run also verified the conditional output for `access/wait-policy` changed in the preceding section.
- Self-tests: 6 SystemRDL items and 5 cocotb items with `COCOTB_PYTHON` specified (including 2 actual cocotb executions) succeeded. All 532 self-tests are now successful. `tools/matching_kit` is out of scope because it requires the kirimasim-tests layout.
- Aggregate runner: All 6 stages (smoke) succeeded. Child JUnit reports: system 97 items (63 simulations, 18 AXI4, 16 equivalence), workflow 83 items, soc 114 items, extension 99 items, gap 84 items, advanced 88 items (72 simulations, 16 completion deadlines). Advanced, which previously failed due to missing dependent tools in the previous section, including cocotb, also succeeded.

We did not run this on GitLab CI.

## Five examples of AI circuits and aggregation procedure (2026-10-30)

Added `examples/local-systolic-array/`, `local-requantize/`, `local-activation/`, `local-conv-window/`, `local-topk/`, and the aggregate runner `local-ai-regression/`. This repository supplies the RTL, testbenches, independent models, figures, and tables. We did not reproduce external RTL or verification IP. The examples reuse the common Icarus and formal runners and the evidence helpers. A section for "AI circuits" was added to the verification example list in the root README, and existing FP16, MXFP8, and MXFP4 examples were moved there.

- INT8 systolic array: fixed-weight scheme, N=2/4. Input shifting and alignment, global stop, waiting for weight writes during processing, and accumulation width. At N=2, the only sum outside the signed 16-bit range occurs when every element is -128. A self-test confirmed that random testing (96 vectors, seeds 17–19) misses the accumulator-width mutation.
- Requantization: INT32 to INT8, with per-channel scale, shift, and zero point. Rounding rules: [gemmlowp fixed-point functions](https://github.com/google/gemmlowp/blob/master/fixedpoint/fixedpoint.h) (`SaturatingRoundingDoublingHighMul` and `RoundingDivideByPOT`) rounding methods are listed. We neither ran nor reproduced code from gemmlowp or TensorFlow Lite. Python computes the expected values with exact rational arithmetic on integers. The self-tests check agreement with the integer procedure used by gemmlowp.
- Activation functions: piecewise linear approximations of sigmoid (Q3.8) and tanh (Q2.9), with 64 segments. The table values are constants computed in double precision. The reference uses `math.exp` and `math.tanh`, and the pass limit is 1.25 LSB. The measured maximum errors were 237/256 and 272/256 LSB. A diagnostic with a 2.5 LSB upper bound shows that two mutations of about 1 LSB can escape detection.
- Convolution line buffer: 3×3 window, zero padding, stride 1/2, and output every W+1 cycles. The design explanation and self-test demonstrate that removing zero padding at the top and bottom edges is an equivalent mutation. Draining and reset already shift zeros through this design, so the output does not change.
- Top-K selection: stable top K elements via odd-even transposition sort (N=4, K=2; N=8, K=3). We proved six assertions with k-induction at depth 4 and detected four mutations with BMC counterexamples. Separately, cross-check with small-scale exhaustive and highly-tied random numbers using stable sorts in Icarus and Python.

Confirmed on 2026-10-30 with Python 3.14.7, Icarus Verilog 14.0 development version, Verilator 5.052, and YoWASP versions of Yosys, SBY, and Z3 (fixed version of `local-bus-formal/tools-requirements.txt`). All smoke and nightly stages of the Aggregate runner have succeeded.

- The child JUnit reports 98 smoke cases (60 from Icarus examples, 12 from Top-K, 26 from MXFP4) and 114 nightly cases (76, 12, and 26 respectively). The parent pass/fail determination consists of 6 cases each.
- The target counts for normal runs are 18 for the systolic array, 19 for requantization, 14 for the activation function, and 17 for the line buffer. Top-K coverage has 6 targets. For all examples, both configurations reach all targets using only fixed scenarios.
- There are 39 new verification tests (7 systolic array, 9 requantization, 7 activation function, 7 line buffer, 4 Top-K, 5 aggregate), all of which succeeded.
- The local verification plan adds 39 cases to the existing 400, totaling 439 cases; the overall total, including 132 cases for GitLab, is 571 cases. The count was determined by loading the tests. This run covered the 39 new checks. The 400 existing checks were not rerun.
- The common simulation runner plan comprises 42 examples and 93 configurations; JUnit comprises 657 smoke items and 843 nightly items.

For the eight changed documents, we checked local links, references to headings, and table column counts. The syntax of the 10 figures was verified using Mermaid 11.17.2 (`mermaid.parse` on jsdom). We did not register the examples in GitLab, change the CI configuration, or start CI.

## Addition of supplementary table (2026-10-30)

Tables were added at 7 points in sections that are difficult to follow with text alone. No figures were added. We left documents alone where the existing figures and tables were sufficient.

- Case study procedure: The deliverables for each stage A through G, the conditions for proceeding to the next stage, and the detailed chapters were consolidated into a single table.
- Open questions in requirements extraction: We split the 46 issues into tables of 19 still pending and 27 resolved. These were created mechanically from the "2026-10-24 re-review" entries in the section for each issue, and the count was verified to match the 19/27 figures in the main text.
- The functional cross-coverage proposal now tabulates the normal, priority, and timing targets, how to select cases for each, and what does not qualify as coverage.
- Three examples of AI circuits:
  - Systolic array: An edge where each PE processes one vector (N=2)
  - Requantization: worked examples with two rounding steps and with a single rounding step
  - Line buffer: pixels arriving for each processing sequence and the center of the aligned window
  - The numerical values were calculated with each example's Python reference model.

We checked local links, heading references, table column counts, and the syntax of five diagrams in the six changed documents. The 53 new heading links also match the heading IDs for the same document displayed by GitHub.

## Four examples supplementing the verification method (2026-10-31)

I added four examples handling verification methods not present in the existing examples. The RTL, testbench, expected-value model, and generation scripts were created in this repository. We did not reproduce external RTL or verification IP.

- SoC connectivity (`examples/local-connectivity/`). The example generates the checker from a CSV connection table and a Yosys-extracted port list, then proves the top-level wiring with each of the eight blocks represented as a port-only black box. Because the open-source version of Yosys cannot handle `bind` or hierarchical references, `expose` is used to extract the flattened SoC internal terminals. Therefore, a `prepare` hook that substitutes the reading procedure into [Shared formal verification procedure](examples/local-formal-common/README.md) and `PARAMETER_MODULE` specifying the module for cross-checking parameters were added. At generation time, it detects table omissions, duplicates, width mismatches, and unused outputs.
- Simulation of the post-synthesis netlist (`local-gate-sim/`): the same testbench is run with the RTL and the netlist synthesized with YoWASP version Yosys 0.70 (`simcells.v` cells, flip-flops without reset, and without initial values). Four mutations passed RTL simulation and failed only in netlist simulation: `translate_off`, `parallel_case`, startup reset via an initial value, and a blocking assignment in a separate block. A `build_sources` hook to prepare sources for each configuration and mutation, and a `add_arguments` hook to add options were added to [Common Icarus procedure](examples/local-common/README.md). It is confirmed by a self-test that swaps block orders that the pass in the RTL for mutation 4 depends on the execution order of Icarus.
- Multi-cycle divider (`local-divider/`): Results for special cases were aligned with the definition of [RISC-V M extension](https://github.com/riscv/riscv-isa-manual/blob/main/src/unpriv/m-st-ext.adoc). 32-bit and 8-bit designs are simulated, while 4-bit and 8-bit designs are verified formally to match Verilog `/` and `%` for all inputs. The minimum depth at which induction closes without auxiliary invariants is W+2 (6 for W=4, 10 for W=8); with auxiliary invariants, the depth was 2 for W=8. W=16 did not complete within 10 minutes using either method.
- Sequential comparison of the RISC-V core and ISS (`local-riscv-iss/`): Retirement of the 5-stage pipeline RV32I core (32 instructions for word-unit load/store, arithmetic, branch, and jump) is compared one instruction at a time with the Python ISS trace. Self-tests confirm that assembler instruction words match the output of LLVM 23.1.4 `llvm-mc` for both a fixed instruction sequence and two random instruction sequences. Scenarios where the transfer source retires from WB during data memory wait states were identified and addressed during design. Mutation 4 removes this handling. A comparison with no wait states cannot detect it.

Confirmed on 2026-10-31 with Python 3.14.7, Icarus Verilog 14.0 development version, Verilator 5.052, and YoWASP versions of Yosys, SBY, and Z3 (fixed version of `local-bus-formal/tools-requirements.txt`).

- Connectivity: 6 tasks succeeded (approximately 2 seconds each). Injecting 4 mutations into the proof tasks resulted in all of them failing.
- Post-synthesis netlist: smoke/nightly succeeded; JUnit results were 14/18, target is 9.
- Multi-cycle divider: simulation smoke/nightly succeeded; JUnit results were 14/18, target is 16. Formal verification: 12 tasks succeeded (approximately 2 minutes).
- RISC-V core and ISS: smoke/nightly succeeded; JUnit results were 7/9, target is 16.
- In each of the four examples, the directed scenarios alone hit every goal and all four mutations were detected as expected. The new RTL was verified with Verilator `--lint-only -Wall`. For the post-synthesis netlist example only, warnings remain regarding the mutation writing itself (documented in the README).
- The new verification tests total 33 items (connectivity 9, post-synthesis netlist 6, divider 8, RISC-V 8, common formal procedure 1, common Icarus procedure 1). All succeeded.
- The local verification plan, adding 33 items to the existing 439, totals 472 items; the overall total, including 132 items for GitLab, is 604 items. The count was determined by loading the tests. Of the existing tests, we reran the 15 and 10 tests for the two modified common procedures. The other tests were not rerun.
- After modifying the common Icarus procedure, smoke tests were executed for all 45 examples using this procedure, and all succeeded. JUnit has 692 tests and 98 configurations in actual measurement. The nightly total of 888 combines the existing 843 cases with 45 cases measured for the three new examples. After changing the shared formal procedure, we reran the FIFO equivalence example and it passed.

We did not register the examples in GitLab, change the CI configuration, or start CI.

## Withdrawal from GitLab and renaming of the initial 11 examples (2026-10-31)

Stopped execution in GitLab CI. Each example can originally be executed in the local environment where this repository was obtained. GitLab's free-tier limits prevented even a README-only sync MR from merging until the next month. We concluded that maintaining the CI was no longer worth the effort.

- We retired [Public GitLab demo](https://gitlab.com/kurochan001/lsi-verification-handbook-ci-demo) from execution and archived it with its historical run records. MR !14, which synchronizes the README, will not be merged.
- We removed the root `.gitlab-ci.yml` and the per-example `gitlab-ci.yml` files (12 files total). From each runner's manifest, the hash of the CI configuration file and the CI identifiers (`CI_COMMIT_SHA`, `CI_PIPELINE_ID`, `CI_JOB_ID`) have been removed.
- The 11 examples of `gitlab-*` have been renamed as follows. References in the repository, including records prior to this record, have been replaced with the new names. The paths in the GitLab demo remain with the demo-side names.

| Old names | New name |
| --- | --- |
| `gitlab-regression` | `local-irq-cdc` |
| `gitlab-fifo` | `local-fifo` |
| `gitlab-formal` | `local-fifo-formal` |
| `gitlab-apb` | `local-apb` |
| `gitlab-apb-irq` | `local-apb-irq` |
| `gitlab-stream` | `local-stream` |
| `gitlab-sva` | `local-sva` |
| `gitlab-reduction` | `local-reduction` |
| `gitlab-arbiter` | `local-arbiter` |
| `gitlab-uart` | `local-uart` |
| `gitlab-apb-uart` | `local-apb-uart` |

- The document replaces GitLab-specific procedures (registration with CI, pipeline variables, schedules, artifact retention periods, and merge conditions) with instructions for local execution and general CI considerations. We retitled the root README appendix “Configurations of the first 11 examples and historical CI runs.” CI execution records with dates for each example are retained. Methodological descriptions regarding GitLab CI/CD as a product (role division with verification management tools, costs, and official documentation) are also retained.
- The self-test category "132 items for GitLab" is renamed to "132 items of the initial 11 examples." The count does not change.

On 2026-10-31, all 604 self-tests across 86 directories passed. We ran the six SystemRDL cases in a dedicated Python environment. Smoke passed for all 11 renamed examples, with formal runs at depth 1.

## Deletion of the GitLab project (2026-10-31)

In the previous section, the demo project was archived, but the policy was changed to delete the project. Links to gitlab.com (MRs, pipelines, commits) in records prior to this section will no longer open. We retained the original account of the work as a historical record.

- We removed all mentions of GitLab from the README. We removed each example's historical CI run narrative. Its dated result now records that it also passed on Debian with Icarus Verilog 11.0, Verilator 5.006 for SVA, and Python 3.11.17 for formal verification. We also documented that the CDC model's `input integer` declaration failed to compile in this environment in the IRQ/CDC example, and that we fixed the issue.
- The appendix of the root README was revised to 'the initial 11 examples of configuration'.
- Links to the demonstration and historical records were removed from documents other than the README. Descriptions of how to engage with GitLab CI/CD as a product (role division with verification management tools, costs, links to official documentation) and explanations of MRs and PRs for the glossary are retained.

## Overall review and corrections (2026-10-31)

The three commits on this day (addition of 4 examples, withdrawal from GitLab and renaming, removal of GitLab from the README) were inspected in three independent reviews with distinct perspectives. The perspectives are the correctness of the new 4 examples, the impact of the common runner and renaming, and the accuracy of the documentation. Issues were fixed after being reproduced.

- Multi-cycle divider: There was a loophole where proofs passed even if accepted divisions disappeared without producing results. This was because `ap_latency` was only checked at the point when results were available. We added `ap_completion`, which requires an eventual result if neither cancellation nor reset occurs, and the auxiliary invariant `ai_pending`. This brings the assertion count to 13. Both were errors that discarded the results of negative division, and we verified that the proof fails. The minimum depth required for induction to close in the absence of auxiliary invariants changed to W+3 (7 for W=4, 11 for W=8), and the table was remeasured.
- Connectivity:
  - The proof could still pass when someone changed only the table and forgot to regenerate the checker. The SHA-256 hashes of the table and RTL were written to the beginning of the artifact, and `run.py` stops without starting the proof if they do not match.
  - Table checks were strengthened. Inspection of unused outputs was changed from port-level to bit-level, and SoC inputs were added as targets. `from`, `when`, and `reset` are restricted so that only block outputs and SoC inputs can be written.
  - The proof depth was increased from 2 to 3. At depth 2, errors in the CPU interrupt line passing through registers resulted in UNKNOWN instead of FAIL.
  - The number of self-tests increased from 9 to 12.
- RISC-V core and ISS:
  - We tightened the tag for forwarding across a stalled access. It had also been set immediately after a jump, where no forwarding occurs, and when the forwarded value equaled the old value, where incorrect forwarding would be invisible.
  - Branches that established at pc+4 were counted as "not established," so the decision was changed to use the conditions evaluated by the ISS.
  - With the upper limit of `--iterations`, the instruction sequence exceeded the testbench memory, causing failures even in the correct core; therefore, the memory was expanded to 16384, and an error is generated in vector generation when exceeded.
  - The number of self-tests increased from 8 to 10.
- Post-synthesis netlist:
  - `builds.json` now records the results of preparation (synthesis), the Yosys version, the location of the used `simcells.v`, and the SHA-256 of the actually compiled file.
  - `simcells.v` uses the ones provided with Yosys specified by `--yosys`.
  - When preparation fails, it points to the existing log.
  - Corrected the burst interval in the requirement catalog description (2 cycles).
  - Alongside warnings about how the mutations are written, Verilator reports `CASEOVERLAP` and `CASEINCOMPLETE` for the priority `casez`. Both warnings reflect intentional coding choices. This adds detail to the earlier entry for the same date.
- Common procedure test: I ensured that the `prepare` procedure of the formal procedure actually enters the SBY configuration, and that results for all cases are available when preparation fails.
- Document:
  - Fixed descriptions in the FAQ and elsewhere that assumed the existence of CI configuration.
  - Added Top-K, connectivity, and divider to the description of the default values for the formal procedure.
  - We retitled the common Icarus workflow README, added 14 missing examples to its test-command list, and moved the total self-test count to the section on checking the runner itself.
- The number of self-tests increased from 472 to 478 locally, and from 604 to 610 overall.

There are also points that have not been fixed.
- The formal procedure's `prepare` has the same name as the host-integration procedure's `prepare`. Different runners invoke the two, so their names do not conflict.
- Removing the `ci` field when retiring the integration did not require a bump to the manifest's `schema_version` because the manifest had no consumers.

After the fix, the following were confirmed.
- All 610 self-tests across 86 directories succeeded. SystemRDL and cocotb were executed in dedicated environments; the 2 cocotb cases were skipped because `COCOTB_PYTHON` was not set.
- 45 smoke tests using the common Icarus procedure succeeded (692 JUnit cases, 98 configurations).
- The divider's 12 formal tasks (about 90 seconds) and all six connectivity tasks passed.
- RISC-V nightly and `--iterations 10000` smoke tests succeeded.
- The post-synthesis netlist smoke test succeeded with both the YoWASP and Homebrew versions of Yosys.
- The document checks found no problems with links, heading references, table column counts, or diagram syntax.

## New processor example: RISC-V instruction decoder (2026-10-31)

Added `examples/local-riscv-decoder/`. The formal proof checks that the handwritten RV32I decoder matches expected values generated from the official instruction table for all 2^32 instruction words.

- The expected values originate from the [riscv-opcodes](https://github.com/riscv/riscv-opcodes) commit `f24ac23ec9fa947011781a09cd6fd25a7c36dc45` in `extensions/rv_i` and `extensions/rv32_i`. The files were imported unchanged into `upstream/` with their BSD-3-Clause LICENSE. `upstream.json` records their origin and SHA-256 hashes. RV32I consists of 37 lines excluding pseudo-instructions in `rv_i`, plus 3 shift instructions defined in RV32 form by `rv32_i`, totaling 40 instructions.
- The text of [ISA manual](https://github.com/riscv/riscv-isa-manual/blob/main/src/unpriv/rv32.adoc) confirms that FENCE ignores `rs1` and `rd` and that the behavior of reserved instruction encodings is unspecified. The decoder for this example treats all instruction words not in the table as invalid.
- All four mutations produced a counterexample instruction word: accepting an RV64-style shift amount, rejecting reserved FENCE fields, deciding funct7 solely from bit 30, and using the wrong bit 11 of a branch immediate. Icarus Verilog confirmed that none of these faults is exposed by the instruction sequences generated for the ISS comparison example. Even with 100,000 uniformly random instruction words, some seeds miss mutation 1.
- Adding `--demo-bug 1` to a proof task left an intermediate counterexample from the induction step without a witness. The common formal runner classified it as ERROR instead of FAIL. An induction-step counterexample can start from an unreachable state, in which case it is not a genuine counterexample from reset. The common formal procedure now archives this output without requiring a witness or counting it as a counterexample. One self-test was added for this case.

On 2026-10-31, 6 tasks (approximately 16 seconds total) with Python 3.14.7 and the YoWASP versions of Yosys, SBY, and Z3, along with 9 self-tests (Icarus Verilog 14.0 development version, LLVM 23.1.4 with `llvm-mc`), succeeded. Injecting 4 mutations into the proof tasks resulted in all of them failing. After changing the shared formal procedure, we also reran the FIFO equivalence and connectivity examples. Both passed. The local self-test count increased from 478 to 488, and the overall count from 610 to 620.

## Add processor example: branch predictor (2026-10-31)

Added `examples/local-branch-predictor/`. We added the `PREDICT` parameter to the RV32I core in the ISS comparison example: 0 disables prediction, 1 predicts JAL and backward branches taken, and 2 uses sixteen two-bit saturating counters. We also added performance counters `perf_ctrl` and `perf_flush`. The default value of 0 preserves the original behavior. The ISS comparison regression and its self-tests continued to pass.

- The testbench now reads expected-counter rows (type 4, checked by `ISS_PERF`) and records two coverage tags: a loop exit and a prediction two instructions after a misprediction. The ISS comparison example's vectors contain no type-4 rows, so that example does not check the counters.
- Added an option to the random instruction sequence generator to create a loop that counts iterations (disabled by default). Verified that the generation result does not change when disabled, by comparing with the pre-change generator.
- Core mutations 5 through 8 introduce errors in the predictor. The diagnostic confirmed that the no-prediction configuration was unchanged and that dynamic prediction did not expose the performance errors in mutations 6 and 7. The initial version of the fixed instruction sequence read uninitialized registers. Since core registers hold undefined values and the ISS treats them as 0, the testbench detected mismatches and corrected the instruction sequence.

On 2026-10-31, smoke and nightly passed for three configurations using Python 3.14.7 and the Icarus Verilog 14.0 development build (21 and 27 JUnit cases). The runs met 10 goals, detected six mutations, and passed six diagnostics and six self-tests. In Verilator 5.052 `--lint-only -Wall`, there are no warnings for any combination of `PREDICT`0 to 2 and mutations 0 to 8. The plan for the common simulation runner is 46 cases and 101 configurations, JUnit 713/915 cases, with 494 local self-tests and 626 total self-tests.

## Addition of processor example: Load/Store (2026-10-31)

Added `examples/local-load-store/`. The RV32I core example for comparison with the ISS includes byte/halfword load/store (LB, LH, LBU, LHU, SB, SH) and byte-unit write permission to the data memory `dmem_be`. The testbench modifies only the bytes that are permitted to be written.

- Six instructions were added to the ISS and the assembler. The added instructions follow the conventional 32 instructions, and the ISS rewrites only the corresponding bytes for subword stores. Pass the list of instructions required by the goal for all instructions as a vector; the example for comparison with the ISS requires the conventional 32 instructions. The instruction sequence and expected values for the example compared with the ISS remain unchanged.
- Added an option to the random instruction sequence generator to select load/store sizes (disabled by default). Verified that the generation result does not change when disabled, by comparing with the pre-change generator.
- Core mutations 9–12 affect loads and stores: incorrect zero extension, incorrect write lane, incorrect read lane, and missing extension only on the forwarding path.
- Initially, the directed program contained only loads and stores. Only random programs reached the goals for all instructions. We prepended the directed instruction stream from the ISS comparison example so the directed instructions alone reach all goals.

On 2026-10-31, with Python 3.14.7 and an Icarus Verilog 14.0 development build, smoke and nightly passed (7/9 JUnit cases), as did the checks for 11 goals, four mutation types, and eight self-tests. The encoding of the 6 instructions matches the output of `llvm-mc` from LLVM 23.1.4. Verilator 5.052 reports no warnings with `--lint-only -Wall` for any combination of `PREDICT` settings 0–2 and mutation settings 0–12. The ISS comparison and branch predictor regressions and their self-tests continued to pass. The common simulation runner plan covers 47 examples and 102 configurations, with 720/924 JUnit items, 502 local self-tests, and 634 overall self-tests.

## Processor example addition: exceptions and interrupts (2026-10-31)

Added `examples/local-riscv-traps/`. The RV32I core for ISS comparison examples includes the `TRAPS` parameter and the interrupt line `irq`. With `TRAPS=1`, machine-mode CSRs (MIE and MPIE in mstatus, MEIE in mie, mtvec, mscratch, mepc, mcause, mtval, mip in direct mode), four types of synchronous exceptions (illegal instruction, ECALL, misaligned load/store), external interrupts, and MRET operate. Trap CSR writes and MRET are committed in the MEM stage, so exceptions are precise. The default `TRAPS=0` preserves the existing behavior.

- The core uses `rv32i_decoder`, proved in the instruction-decoder example, to identify illegal instructions. Therefore, decoder RTL was added to the source for the ISS comparison example. The ISS also uses the same riscv-opcodes instruction table for determination.
- Options to enable traps (disabled by default), eight CSRs, and ECALL, MRET, and CSR instructions were added to the ISS. The testbench drives the interrupt line with a store to the last word of the data memory and cross-checks the trap as a retirement record type 3 (mcause, mtval). Interrupts are accepted after the line rises and is enabled, before the first instruction to proceed to MEM. Since the ISS also accepts before the next instruction, the retirement columns can be compared one instruction at a time. The README states that comparison must be aligned with the DUT for cores that interrupt at arbitrary times from outside.
- Core mutations 13–16 introduce an incorrect mepc, accept an interrupt without observing MIE, write rd on a misaligned load, and omit the stall immediately after a CSR read.
- The following issues were found and fixed during creation. The process of inserting events into a random instruction sequence inserted an instruction between AUIPC and JALR, causing the calculated branch target to shift and exit the instruction sequence (discovered in nightly builds). An event that reads and uses a CSR occurred before the generator's register initialization, reading an uninitialized register (the core treats it as an undefined value, while the ISS treats it as 0, causing the testbench to detect a mismatch). The instruction immediately after the CSR read did not use the value it returned. The random instruction sequences alone therefore failed to detect mutation 16 in 300 instructions. The insertion positions and contents were corrected for all, and the prerequisites were verified in self-tests. A usage immediately after a load was added to the fixed instruction sequence.

On 2026-10-31 with Python 3.14.7 and an Icarus Verilog 14.0 development build, both configurations passed smoke and nightly (14/18 JUnit cases). We verified ten goals, eight mutation detections, and nine self-tests. The 2,000-instruction runs also passed for seeds 1–12 and 20–25. The random programs for seeds 17–19 alone detected every mutation from 13 through 16 in just 300 instructions. In Verilator 5.052 with `--lint-only -Wall`, there are no warnings for any combination of `PREDICT`0 to 2, `TRAPS`0 to 1, and mutations 0 to 16. The ISS comparison, branch predictor, and load/store regressions and self-tests continued to pass, as did the instruction decoder example. The common simulation runner plan covers 48 cases and 104 configurations, with 734/942 JUnit entries; self-tests total 511 locally and 643 overall.

## Addition of PMP, cache coherence, and internal scan (2026-10-31)

Added the following three cases that were not handled in existing access protection, cache and DMA, and JTAG TAP. The RTL, reference model, testbench, and self-tests were written specifically for this repository.

- [`local-riscv-pmp`](examples/local-riscv-pmp/README.md): A reduced model with 4 entries, referencing [RISC-V Privileged Specification v20260120](https://docs.riscv.org/reference/isa/v20260120/priv/machine.html). A Python model checks which region contains each byte of an access. It covers TOR/NA4/NAPOT, lowest-numbered-region priority, containment of the entire access, M-mode permissions, configuration locking, and locking the TOR lower bound. The specification permits 0, 16, or 64 implemented entries. This circuit does not claim conformance with the full PMP specification. Two configurations with 16/18 bits and 16 targets.
- [`local-cache-coherence`](examples/local-cache-coherence/README.md): Two clients each hold a one-word cache, and a central circuit that simplifies MSI processes requests serially. [gem5 official tutorial](https://www.gem5.org/documentation/learning_gem5/part3/cache-intro/) provides the reference for the cache states. Compare responses and every valid line with the latest values in an uncached memory model. Verify invalidation, transfer of dirty data, write-back on eviction, and response holding. Two configurations with latency 1/3 and 12 targets.
- [`local-scan-atpg`](examples/local-scan-atpg/README.md): We built an explicit internal scan circuit using [OpenROAD DFT documentation](https://openroad.readthedocs.io/en/latest/main/src/dft/README.html) as a reference. For all 64 input combinations (16 states of four flip-flops and four primary inputs), thoroughly investigate 14 single stuck-at faults across seven nodes and select three patterns using a greedy algorithm. Observe all 13 detectable faults at the RTL serial output. Classify the remaining fault separately as redundant. Two configurations for both shift directions, totaling 10 targets. The self-tests check the RTL in both configurations across all combinations of 64 inputs and 14 faults.

During development, Icarus exposed a scan fault-injection function that was not reevaluated when only its fault input changed. As a result, the captured value for sa1 differed from the expected value. Fixed to pass fault inputs as function arguments as well.

Each example includes 4 mutations and 7 self-tests. Mutation 4 for scan is a missing connection in the verification fault model. All three examples reach every goal with the directed scenarios alone. We added links from the README index, common procedure, and verification-area checklist. We also documented exclusions such as PMP integration into the core, distributed coherence, and physical DFT.

Confirmation results (Python 3.14.7, Icarus Verilog 14.0 development version):

- The common smoke simulation passed for 51 examples and 110 configurations (776 JUnit cases). The 3 additional nightly tests also passed (54 JUnit entries). The 996 nightly cases across 51 examples are a plan total. At the time of this entry, only the three added examples had been rerun in nightly.
- All 664 self-tests across 93 directories passed without failures or skips. SystemRDL and cocotb used the existing dedicated environment, and the cocotb execution environment was explicitly specified for confirmation. With the 21 additional entries, the local plan has 532 entries, and the common simulations and their runners have 350 entries.
- In Verilator 5.052 `--lint-only -Wall`, all 6 configurations of the new RTL combined with 0 to 4 mutations (30 combinations) passed without warnings. Loaded all 6 configurations in Yosys, and `proc; opt; check -assert` also succeeded.
- Checks found no problems with links and tables in 142 documents or with the syntax of 146 Mermaid diagrams. All 373 source hashes in the manifests matched the current sources across 55 runs, covering the complete smoke suite, the additional nightly cases, and the instruction decoder proofs below.

## Introduction of an open-source environment for the instruction decoder (2026-10-31)

Created a dedicated Python virtual environment for `artifacts/toolchains/formal-venv` and installed YoWASP version Yosys, SBY, and Z3 from existing fixed requirements. Do not use `/tmp`; place it in a location that is not subject to OS temporary file deletion. The environment and run evidence are stored outside Git. [Shared procedure](examples/local-formal-common/README.md) and [Instruction decoder procedure](examples/local-riscv-decoder/README.md) now document initial setup and the steps for subsequent runs.

The distribution files are `yowasp-yosys==0.70.0.0.post1259`, `yowasp-runtime==1.96`, `wasmtime==47.0.1`, and `z3-solver==4.15.3.0`. Yosys is 0.70 (`28ba3cb92`), and Z3 is 4.15.3. SBY reports its own version as `unknown SBY version`. We identify the build by the pinned version of the YoWASP distribution that includes it. No commercial EDA license is used.

All six instruction-decoder tasks passed in this environment. Their combined SBY runtime was about 18 seconds. We checked the equivalence proof for all 2^32 instruction words, confirmed all six cover goals were reached, and verified the expected assertion counterexamples, waveforms, and witnesses for four mutations. All four runs with `--demo-bug 1..4` injected into the proof target reported a failed proof and exit code 1. The 9 self-tests are also included in the 664 items mentioned above.

## Addition of virtual memory, information flow, and static timing analysis (2026-10-31)

Reviewed areas that remained weak even after adding the previous three examples, and created the following three examples as new. Each README lists the execution steps, pass conditions, and exclusions. The root README and the verification-area checklist link to the examples.

- [`local-sv32`](examples/local-sv32/README.md): A standalone two-stage page table walker based on [Sv32 of the RISC-V Privileged Specification v20260120](https://docs.riscv.org/reference/isa/v20260120/priv/supervisor.html). Compares 4KiB/4MiB pages, 34-bit PTE read destinations and physical addresses, U/S, SUM, MXR, PTE validity, Svade-style A/D insufficiency, access faults, and page faults with a Python model on a per-transaction basis. Two configurations with zero and two wait states, 17 goals, four mutations, and seven self-tests. Does not include integration with the CPU, OS, or TLB.
- [`local-constant-time`](examples/local-constant-time/README.md): A circuit that performs secret value comparison across all bytes. Share public inputs across two circuits with independent secret inputs, and prove that the public port values and cycle counts match. Explicitly allow the disclosure of comparison results, and also verify that the values and results at acceptance in each circuit match. The two- and four-byte configurations use five assertions, one assumption, and seven cover statements. The proofs, cover runs, and four mutant cases total 12 tasks. Icarus has 6 self-tests. The scope excludes physical power consumption, electromagnetic emissions, and side channels on hardware.
- [`local-sta`](examples/local-sta/README.md): Load custom fabricated Liberty, gate netlist, and SDC files into OpenSTA, and perform actual STA. Cross-check the 6 slacks for setup/hold across 3 paths with separate manual calculations, and also detect constraint omissions and missing critical paths. JUnit reports 11 cases. Ten analyses cover the normal case and four kinds of error under two conditions. One additional case checks the recorded tool versions and source hashes. The nine self-tests also include rejection of cases where the expected-value array is empty and matching is skipped. The scope excludes a physical PDK, wiring parasitics, post-route STA, and sign-off.

The constant-time comparison proof also establishes, as an assertion, the range of the auxiliary model’s remaining-cycle counter. This has not been added to the environment assumptions. In the result-retention property, cancellation by reset is permitted as specified. For STA, Python independently evaluates Tcl verdicts from the measurements. Crashes, missing reports, NaNs, duplicates, and unexpected missing paths cannot count as successful detections.

### OpenSTA execution environment

Built the open-source version of [OpenSTA](https://github.com/parallaxsw/OpenSTA) to `artifacts/toolchains/opensta-build/sta`. The source is from the official repository at `cc365d0914ddd11b61575c4a06cde3ecceeb0d01`, and the version display is 3.1.0. We used CUDD commit `f54f533303640afd5dbe47a05ebeabb3066f2a25` (`cudd-3.0.0`) and installed it under the same `artifacts/toolchains/` directory.

macOS build dependencies included Homebrew's Eigen 5.0.1, SWIG 4.5.1, and Tcl 8.6.18. CMake explicitly selects the Tcl 8 library and headers. The existing Tcl 9 installation remains in place. The fixed commit and verified dependency versions are in `toolchain.json`, and the initial build procedure is recorded in the example README. External tool sources and binaries stay outside Git and retain their original licenses. Liberty, netlist, Tcl, and Python files added to the repository are newly created.

### Run results

Python 3.14.7, Icarus Verilog 14.0 development version, Verilator 5.052, fixed versions of YoWASP Yosys/SBY/Z3, and OpenSTA 3.1.0 were used.

- All 686 self-tests across 96 directories succeeded without failures or skips. This addition comprises 22 items in total: 7 for Sv32, 6 for constant-time comparison, and 9 for STA. The local plan contains 554 items, and the common simulation and its runner contain 357 items.
- The common smoke simulation passed for 52 examples and 112 configurations (790 JUnit cases). The Sv32 nightly build succeeded (18 JUnit items). The 1,014 nightly cases across all 52 examples are the planned count. Only Sv32 was rerun under nightly in this update.
- The 12 tasks for constant-time comparison succeeded (the total execution time for each SBY task is approximately 25 seconds). Induction completed and all cover goals were reached in both configurations. Every mutation produced the expected assertion counterexample, waveform, and witness. The four additional proofs that applied `--demo-bug 1..4` to the `bytes2` target all reported FAIL and exited with status 1.
- OpenSTA's 10 analyses and evidence checks succeeded. Under each condition we detected setup and hold violations, missing input-delay constraints, and register-to-register paths improperly excluded as false paths. We introduced four types of error into otherwise passing cases. The self-tests confirmed exit code 1 for all four.
- All 15 combinations of the 3 new RTL configurations and 0 to 4 mutations succeeded without warnings using Verilator's `--lint-only -Wall`. Loading in Yosys and `proc; opt; check -assert` also succeeded for all 3 configurations.
- Checks found no problems with links and tables in 145 documents or with the syntax of 149 Mermaid diagrams. All 370 source hashes in the manifests for 55 runs covering all smoke cases, Sv32 nightly, constant-time comparison, and STA matched the current source.

## Addition of TLB, store buffer, and retry link (2026-10-31)

To supplement interactions beyond the unit examples, the following three examples were added. RTL, model, testbench, and self-test are newly created and executed from existing common simulation procedures.

- [`local-tlb`](examples/local-tlb/README.md): A fully associative TLB with 2/4 entries was connected to the existing Sv32 walker. The example covers 4 KiB and 4 MiB pages, 9-bit ASIDs, global translations, rechecking permissions on a hit, selective invalidation, and draining outstanding operations. The reference source is [RISC-V Privileged Specification v20260120](https://docs.riscv.org/reference/isa/v20260120/priv/supervisor.html). The example has 21 goals, four mutations, and seven self-tests. It also checks the distinction between ASIDs 1 and 0x101, the G bit on a nonleaf PTE, a fence targeting an address within a superpage, and a new translation after a PTE update. The retention, replenishment, and replacement rules for global translation are fixed as the implementation policy of this material. The ISA permits a broader invalidation scope. This example does not treat that behavior as an ISA violation.
- [`local-store-buffer`](examples/local-store-buffer/README.md): Placed a store FIFO of depth 2/3 for each of the two harts, separating acceptance from reflection into shared memory. Cross-check forwarding from the latest own store, FIFO-ordered drain, drain and operation in the same cycle, and FENCE waiting. Refer to [Explanation of RVWMO](https://docs.riscv.org/reference/isa/v20260120/unpriv/mm-eplan.html) and performed exhaustive state-space exploration of finite retiming for Store Buffering. Without fence: 34 states, 4 results; with fence: 31 states, 3 results. Representative realizations for each result are provided to the RTL. This does not cover all possible RTL execution traces or the full RVWMO model. 18 targets, 4 mutations, 7 self-tests.
- [`local-retry-link`](examples/local-retry-link/README.md): Combined CRC, ACK, retransmission, deduplication, and retransmission limit. [RFC 916](https://www.rfc-editor.org/rfc/rfc916.html) references stop-and-wait and sequence numbers, using its own 17-bit frame and 4-bit ACK encoding. At the retransmission limit, verify both cases where data is undelivered and where delivery succeeded but only the ACK was lost, stopping new transmissions until both ends reset. Two TIMEOUT/RETRIES configurations, 20 goals, four mutations, and seven self-tests. The checks also compare the RTL CRC for all 512 messages and test single-bit errors at all 17 bit positions.

Aligned with the TLB connection, added leaf attributes, page size, and global attributes in the path to the Sv32 walker success response. Returns 0 on failure and in Bare mode. We added a comparison to the standalone testbench and a self-test for inheriting the G bit from a non-leaf entry. The standalone Sv32 suite now contains eight tests.

In the final review, the location where the old ACK injection value was derived from the DUT's current sequence number was changed to explicitly specify the value in the test vector. Removed unnecessary DUT dependencies from the stimulus, re-executed the smoke, nightly, and 7 self-tests for the retry link, and confirmed success.

Confirmed with Python 3.14.7, Icarus Verilog 14.0 development version, Verilator 5.052, and Yosys 0.70+post.

- All 708 self-tests across 99 directories succeeded without failures or skips. This addition consists of 22 items in total: 21 items from 3 new examples and 1 item from Sv32. The local plan has 576 items, and the common simulation and its runner have 379 items.
- The common smoke simulation passed for 55 examples and 118 configurations (832 JUnit cases). The nightly tests for the 3 new examples had 54 JUnit items, and the nightly tests for the modified metadata Sv32 had 18 items, all of which succeeded. The 1,068 nightly cases across 55 examples are the planned count. Only the four examples listed here received fresh nightly runs for this update.
- The 3 new cases reached all targets for each configuration using only fixed scenarios. Mutation verification coverage is not added to the coverage of normal cases.
- The 40 combinations of all 8 configurations of the new RTL and modified Sv32 with 0 to 4 mutations succeeded without warnings in Verilator `--lint-only -Wall`. Loading in Yosys and `proc; opt; check -assert` also succeeded for all 8 configurations.
- For the 59 executions of all smoke tests and the 4 nightly cases above, the 400 source hashes in the manifest match the current source. For the retransmission link, the total uses the rerun after the final fix. It excludes the earlier run to avoid double counting.
- Checks found no problems with links and tables in 148 documents or with the syntax of 152 Mermaid diagrams.

Updated the README for each example, common procedures, root directory listings, and verification area inspection documents. Full CPU/OS integration, multihart TLB shootdown, conformance to the full memory model, and arbitrary channels with delays and reordering remain outside the scope. We have made it possible to confirm the differences between FENCE for normal memory and SFENCE.VMA for address translation through mutual links.

## Addition of DRAM, SHA-256, and packet switch (2026-10-31)

Added three examples to supplement the data path, timing constraints for external memory, and packet-level control. We wrote the RTL, reference model, testbench, and self-tests for this repository. We did not import implementation code from an external project.

- [`local-dram`](examples/local-dram/README.md): A proprietary command-level tutorial referencing [LiteDRAM row and column management](https://github.com/enjoy-digital/litedram/blob/master/litedram/core/bankmachine.py) and [Refresh control](https://github.com/enjoy-digital/litedram/blob/master/litedram/core/refresher.py). Handles 2 banks and 32 words, including tRCD, tRP, tRAS, tWR, tRFC, row conflicts, and refresh during response hold. For the RTL subtraction counter, the Python and actual-command monitors determine results using absolute cycle numbers. The memory model performs reads and writes via actual commands, and expected data is derived separately from acceptance requests. Two configurations (fast and slow) and 18 goals. The scope excludes conformance to a particular SDRAM or DDR device, the PHY, and initialization sequences.
- [`local-sha256`](examples/local-sha256/README.md): Following [RFC 6234 algorithm](https://www.rfc-editor.org/rfc/rfc6234.html#section-4.1), pad messages of 0–119 bytes into one or two blocks and apply the compression function. The constants were derived from the fractional parts of square and cube roots of primes. The RFC’s C code was not copied. Digests are cross-checked against `hashlib.sha256` from the Python standard library and known values for empty messages and `abc`. Two configurations and 15 targets per 1/2 round. The example excludes arbitrary-length streams, HMAC, cryptographic module certification, and physical side channels.
- [`local-packet-switch`](examples/local-packet-switch/README.md): A unique 2x2 switch using [gem5 Garnet routing and arbitration](https://www.gem5.org/documentation/general_docs/ruby/garnet-2/) as the domain reference. Holds the header destination and output owner, releasing them upon tail acceptance. Cross-checks contention after head presentation, input blanks, body destination changes, output stalls, and simultaneous transfer to both outputs. In addition to the software ownership model, a scoreboard was added to track acceptance inputs by destination. Two configurations and 14 targets for 8/16 bits. The scope excludes virtual channels and deadlock avoidance across the entire network.

Each example has four mutations and seven self-tests. Its directed scenarios alone reach the required goals in every configuration. The self-tests verify that applying a mutation to a normal case causes that case to fail. The following were corrected and strengthened in the ongoing review.

- Mutations of the DRAM column address were limited to read operations only. The same error in the read and write paths can hide an address swap on readback. The checker therefore also matches each accepted request to the bank, row, column, and write data of the ACT, READ, and WRITE commands. An additional negative run corrupts only the returned data and checks that `DRAM_DATA` detects it.
- SHA-256 rejects incomplete termination at the end, and self-tests confirm that termination in the middle of input fails.
- The switch adds checks for source valid/payload hold, and reuses the scoreboard array cyclically to avoid unnecessary capacity limits due to cumulative transfer counts.
- Yosys could not parse an expression that combined a one-bit cast with inversion. We rewrote it as a comparison to identify which requester gets priority next.

The overall self-test and smoke tests were executed in the existing dedicated Python 3.13.15 environment, and the three new individual self-tests and nightly runs were executed in Python 3.14.7. The simulator is Icarus Verilog 14.0 development version, static checking is Verilator 5.052, and Yosys is 0.70+post.

- All 729 self-tests across 102 directories succeeded without failures or skips. There are 21 additions. The local example plan has 597 items, and the common simulation and its runner have 400 items.
- The common smoke simulation passed for 58 examples and 124 configurations (874 JUnit cases). The 3 new nightly runs consist of 54 JUnit tests, all of which passed. The 1,122 nightly cases across all 58 examples are the planned count. This work did not rerun them all.
- Verilator `--lint-only -Wall` completed without warnings for all 30 combinations of the new RTL’s six configurations and mutations 0–4. Reading by Yosys for all 6 configurations and `proc; opt; check -assert` also succeeded.
- For the 61 total executions of all smoke and 3 new nightly runs, the 407 source hashes in the manifest match the current source. The 3 new cases adopted the runs performed after the final change to the checker and were not counted twice with previous runs.
- Checks found no problems with links and tables in 151 documents or with the syntax of 155 Mermaid diagrams. Guidance and scope were added to the root verification example list, common procedures, and verification area inspection materials.

## Complementing Native Functional Coverage (2026-10-31)

To supplement measured functional coverage, [`local-functional-coverage`](examples/local-functional-coverage/README.md) was created. We used `covergroup`, `coverpoint`, and `cross` as supported by the installed Verilator 5.052 to rerun the existing DRAM, SHA-256, and packet-switch RTL and scoreboards. UVM or additional solvers are not required. [Verilator assertion support](https://verilator.org/guide/latest/languages.html#coverage) and [Collection Method](https://verilator.org/guide/latest/simulating.html#covergroup-coverage) have been confirmed.

- DRAM measures bank, command, and their cross, response hold during REF, and response ready in 18 bins.
- SHA-256 consists of 9 categories for acceptance request length, result, ready, and their cross in 17 bins.
- The switch has 14 bins for the 3-factor cross of output, tail, and ready. Fixed stimuli were applied to hold both outputs waiting for the body and tail.

Each of the two configurations was executed separately, requiring hits in all bins for each normal case. Cross-check the native DB's bin set, sources, and cross attributes against the expected hit counts per bin counted separately from the vectors. It is also specified in the README where to count: upon request acceptance, presentation cycles, or completion. When a request is canceled by reset after acceptance, distinguish between the reachability of the input length and the reachability of the result.

Each configuration includes diagnostics for insufficient stimulus and for sampling being disabled. The RTL functional comparison and completion checks must pass, while the coverage check must reject the run for an unhit goal. Build failures, crashes, and missing databases do not count as successful diagnostics. Diagnostic bins never contribute to coverage for normal runs. The eight self-tests include rejecting cases where all bins have positive values but expected hit counts differ, as well as missing bins, duplicates, bins from other sources, errors in cross attributes, and measurements in actual RTL and diagnosis.

Fixed explicit width comparisons for a 32-bit file handle negated with logical NOT and a 7-bit length compared with an integer, as pointed out by Verilator in the three existing testbenches. The new runner does not suppress warnings in bulk and builds all six configurations without warnings.

Re-executed [Existing UVM example](examples/local-uvm-random/README.md) and confirmed collection of 24 bins. At that time, fixed the issue where a solver specified with a relative path could not be found after the simulation working directory was changed. Resolved Verilator and solver executables to absolute paths at startup and added one self-test to check for relative paths containing spaces and undetected executables. The actual Z3 was also re-specified with a relative path and confirmed.

The confirmation results with Python 3.14.7, Verilator 5.052, Icarus Verilog 14.0 development version, existing UVM 2020-3.2, and Z3 4.15.3 are as follows.

- With all 6 configurations of the new runner, 36 smoke and 48 nightly JUnit tests succeeded. The directed cases alone hit every bin. Every counter in each normal case matched its expected count.
- For the existing UVM examples, 17 smoke and JUnit tests succeeded in both configurations. This includes normal collection, reproducibility with the same seed, RTL mutation, constraint contradiction, and collection invalidation.
- The Icarus smoke 42 cases / nightly 54 cases and 21 self-tests for the 3 modified examples, 8 new examples, and 5 UVM examples succeeded, totaling 34 self-tests. Adding 8 new cases and 1 additional UVM case to the previous 729 cases, the plan for all self-tests is 738 cases, and the local examples are 606 cases. This does not mean that all unchanged tests were re-executed.
- The common simulation plan still covers 58 examples and 124 configurations, with 874 smoke and 1,122 nightly JUnit cases. The new runner and UVM JUnit are tallied separately.
- Among the 64 executions (smoke for the previous 55 unchanged cases, smoke/nightly for the current 3 cases, 2 new runner executions, and 1 UVM execution), the source hashes for 457 cases and the external UVM sources for 186 cases match the current content. Only executions after the final revision were adopted.
- Checks found no issues with the links and tables in 152 documents or with the syntax of 156 Mermaid diagrams. Execution examples are guided from the methodology document, each case, common procedures, and the root list.

Procedural `COVER` goals continue to be used. Functional coverage does not require covergroup syntax. It does require a clear mapping to requirements, sampling conditions, a denominator, and rules for identifying unmet goals. This update measures selected sets of bins in three examples. It does not provide native coverage for all 58 examples, establish support for every construct, cover the entire specification, or establish UCIS compatibility.

## Organization of functional coverage documentation (2026-10-31)

Functional coverage is explicitly stated in the README's introduction, purpose-specific guides, and preparation steps, allowing progression from a dedicated section to the plan, native measurement, UVM, FAQ, and sign-off records. Reading order has also been added to the beginning of the methodology document.

FAQ questions Q32–Q35 explain functional versus code coverage, execution with open-source tools, COVER logs and native databases, and how to cross-check the measurement environment itself. We also updated the glossary, general procedure, random-verification and continuous-regression guides, and the verification plan and sign-off templates. They now record sampling conditions, bins and crosses, per-configuration denominators, hit counts, unhit goals, and comparison results. We removed functional coverage from the mapping to expected outputs, making clear that measuring reachability and judging correctness serve different purposes. We corrected the README's outdated count of 48 examples using the common runner to the then-current count of 58.

The changes are to the documentation only. Checked the syntax of local links, heading references, tables, code fences, and 156 Mermaid diagrams across 152 files in the entire documentation. Cross-checked the options of the execution commands for the documented functional coverage against the CLI help. The counts of simulation results and self-tests carry forward from the previous section's records and are not included in the record of re-running regression testing for this documentation update.

## Addition of code coverage procedures and execution examples (2026-10-31)

Added [Code coverage techniques](docs/method/code-coverage.md) and [`local-code-coverage`](examples/local-code-coverage/README.md). From the dedicated section in the README, purpose-specific guides, example lists, FAQ Q36–Q39, glossary, generalized procedures, functional coverage, regression, verification areas, verification plan, and sign-off templates, one can trace to measurement, unmet analysis, execution, and recording.

The example’s four-state circuit, Python expected values, C++ driver and comparison logic, measurement plan, runner, and self-tests were written for this project. Checked the description format with [Verilator measurement definitions](https://verilator.org/guide/latest/simulating.html#coverage-analysis), [Integration and annotations](https://verilator.org/guide/latest/exe_verilator_coverage.html), and [Official FSM test (v5.052)](https://github.com/verilator/verilator/blob/v5.052/test_regress/t/t_cover_fsm_basic.v). We did not import external implementation code.

Compare the 8- and 16-bit addition, XOR, and permission-denied responses with the expected values computed from each accepted request. Supplement the remaining uncovered items in the basic tests with fixed additional tests and seed-based operation sequences, and integrate only the passing DBs of the same configuration into the actual `verilator_coverage --write`. Determine whether all counters match the sum of the input DB, the fixed point set and mandatory reachability, and the generation of source annotations. A data-only mutation must fail the functional comparison even when all required coverage goals are met. Its database is excluded from the merge. In builds with measurement disabled, functional comparison success still rejects missing DB entries.

The original point counts are: 8-bit configuration has line 7, branch 18, expr 16, toggle 108, FSM state 4, FSM transition 6; the 16-bit configuration has toggle 188 only. For the default of a 2-bit state enumerating all 4 signs, separate the 1 row item and the 1 synthesized transition item from mandatory judgment. Fix the reason in the plan, and retain the original zero counter and the denominator before exclusion in the report. Neither an aggregate percentage nor a display reading 100% is sufficient to pass the checks.

During creation checks, there were cases where FSM items were not generated with direct Low-active reset or normal always-based descriptions. Extraction is verified using internal positive-logic reset, state-only always_ff, and meta-comments. Even so, the FSM coverage items still omit this circuit's conditional transitions and self-transitions from IDLE. These were verified via branch and expression functional comparison, and it was explicitly stated that the rate of extracted items is not called the source-wide FSM transition coverage rate.

The new examples were verified with Python 3.14.7, Verilator 5.052, and Yosys 0.70+post. The common simulation uses a dedicated environment with existing Python 3.13.15.

- In both configurations of the new examples, 23 smoke and 27 nightly JUnit tests passed. It includes unmet basic tests, addition and integration of tests, achievement of all mandatory items, source annotations, data mutation, rejection of measurements without execution, and source hash consistency after execution.
- All 10 new self-tests passed without failures or skips. It includes DB anomalies (invalid, duplicate, different source), integration inconsistencies, empty mandatory sets, mid-process source changes, functional failures at coverage achievement, and execution with actual tools. The plan for all self-tests covers 748 items, and the local examples cover 616 items; this does not mean that all 748 items were re-executed this time.
- The existing 58 common simulation and 124 configuration smoke tests also succeeded (874 JUnit cases). The common runner's plan and its expected nightly count of 1,122 remain unchanged. The new code coverage examples are aggregated separately.
- The 4 combinations of 2 configurations × 0/1 mutations of the new RTL succeeded with Verilator `--lint-only -Wall` without warnings. The Yosys read-in and `proc; opt; check -assert` for the same 4 combinations also succeeded.
- Among the 60 total nightly runs of all smoke tests and new examples, the 403 source hashes in the manifest match the current contents. The new examples adopt the runs after final modifications.
- There are no issues with the links, heading references, tables, code fences of the 154 document files, and the syntax of the 157 Mermaid diagrams. Ran the basic test annotation commands and confirmed unmet items by point.

## Procedure for shifting manual checks to assertion-based regression testing (2026-10-31)

Added [Turning visual checks into automated verdicts](docs/method/assertion-based-regression.md) and [Migration record template](docs/templates/assertion-migration.md). For each check, identify the specification, requirement, clock, antecedent, consequent, and reset behavior. Verify that the checker passes the correct design and detects faulty behavior, then link its result to the regression exit criteria and supporting evidence. Handle the division of labor with scoreboard and waveform analysis, and also record remaining manual checks.

Guidance is provided from the README, SVA procedures, FAQ Q40–Q43, glossary, generalized procedures, continuous regression, verification plan, and sign-off template. The executable example reuses the existing interrupt SVA. The guide identifies what to look for in a visual review and connects those observations to the existing six assertions, 12 targets, and exit codes. The circuit, checker and runner code and the planned counts were unchanged.

With Python 3.14.7 and Verilator 5.052, the existing smoke (10 JUnit tests) and nightly (12 tests) examples succeeded, and the 6 requirements, 12 goals, and 6 types of sensitivity checks were re-confirmed. The four executions of `--checker-off` and `--demo-bug 1..3` all terminated with exit code 1 as intended. With the checker disabled, all native cover counts were zero and the required detections and hits were missing. We also confirmed that the normal boundary case returned the expected failure label for each RTL mutation. All 12 runner self-tests passed without failures or skips.

All 42 source hashes from the six runs matched the files being checked. Checks found no issues in the links, heading references, tables, or code fences of 156 documents, or in the syntax of 158 Mermaid diagrams. These checks were not recorded as reruns of the unchanged regression and self-test suites.

## Reorganization of README and document index (2026-10-31)

We reorganized the root README from 437 lines to 190, with sections for reader entry points, the verification workflow, examples by domain, setup and execution, repository information, and licensing. The method guides now follow the sequence of planning, stimulus and checking, then coverage and recurring execution. Guidance on functional coverage, code coverage, and assertions follows the same sequence.

We moved the detailed index of all examples and the configuration table for the first 11 examples to [examples/README.md](examples/README.md). The import and synchronization baseline, totals at the time of review, suggested reading order, and technical notes moved to [Case study index](docs/case-study-ieee1800/README.md). We retained the detailed example entries, the counts for the original 11 examples, and the license text. We updated relative links and references from the continuous regression guide to point to the new locations. All 28 previous README headings are still reachable through a current heading or a compatibility anchor.

The changes are to the documentation only. Verified local links, heading references, tables, code fences in 158 files, and the syntax of 157 Mermaid diagrams. We also verified that the new README and both indexes reach the original link destinations, and that the detailed list and configuration table are complete. This documentation reorganization did not include a rerun of simulations or self-tests.

## Enhancement of README descriptions and figures (2026-10-31)

We retained the section structure described above and expanded the README so readers can understand the verification workflow and get started from that page alone. We added a diagram showing how methods, examples, and records relate, and another showing the roles of stimulus, the DUT, the reference model, observations, checking, and coverage. A table summarizes the purpose and scope of expected-value comparisons and assertions, functional coverage, code coverage, and formal verification.

We added an example separating interrupt requirements into stimulus, checks, and coverage goals, six examples organized by purpose, the FIFO default configuration and sample output, differences between smoke and nightly, evidence files, and failure investigation. The README is 301 lines long and includes 3 figures and 13 tables. Maintains links to the detailed list and case study index, as well as references to conventional headings.

Checked links, heading references, tables, code fences, and syntax for 159 Mermaid diagrams across 158 document files. Rendered the main part of the README, including its three figures and additional explanations, locally as HTML for verification, and shortened labels where Japanese text in the figures was wrapping mid-line. With FIFO depth 3 and width 8, both the default smoke run (six JUnit cases) and the documented nightly run with seed 73 (eight cases) passed. Each met all 22 mandatory goals and detected three mutation types. The RTL, checkers, and runners were unchanged. We did not rerun the full regression.

## Repository-wide review and tool path fixes (2026-10-31)

The review traced the README and methodology through the runnable examples to their evidence and examined the shared code, main RTL, checkers, and pass criteria for exit status, counts, coverage, and mutation detection. Reproduced the failure where a compiler specified with a relative path could not be found after moving to the execution directory, and added common processing to resolve the executable in the directory from which the CLI was launched. Applied to runners such as common, standalone, host, formal, UVM, and aggregated; symbolic links are not resolved and are kept to preserve the Python virtual environment. If a tool is not found, pass to the conventional error determination.

Added two tests: one for execution with a relative tool path containing spaces, and one for confirming that the Python of a virtual environment specified with a relative path preserves that environment. The common runner has 17 tests; self-tests other than the initial 11 examples have 618 tests; the total, combining the initial 11 examples' 132 tests, is 750 tests. The plan for 58 common simulations and 124 configurations, with 874 smoke cases and 1122 nightly cases, remains unchanged.

The description of the instruction decoder has been revised to remove assertions that make full simulation impossible, aligning it with the scope of implemented properties. The legal/illegal classification was checked for all 2^32 instruction words. Comparisons of the instruction ID, immediate, and register-use signals apply only to legal instructions. The README and example index now make clear that the proof does not cover these outputs for illegal instructions.

With the fix in place, all of the following checks passed with no failures or skips.

- All 750 self-tests in the local 104 directory.
- Smoke tests for the 58 common simulations and 124 configurations (874 JUnit cases).
- SVA (10 cases), native functional coverage (36), code coverage (23), UVM/RAL (13), UVM randomization (17), the bus stage of the bus checks (29), and formal verification of the instruction decoder (six tasks).
- Consistency among 1008 JUnit cases from the above 65 executions, 468 manifest input source hashes, and 372 external UVM source hashes. Normal behavior is counted separately from detections of planned faulty implementations and diagnostic cases.
- Compliance of 158 document files with local links, heading references, tables, code fences, and 159 Mermaid diagrams, and of 241 Python files with Python 3.10 syntax.

Python 3.13.15, Icarus Verilog 14.0 development version, and Verilator 5.052 were used for common simulation, self-tests, and native execution. The instruction decoder was executed in the existing fixed formal environment, and launching tools specified by relative paths was also verified. This entry does not record a nightly run of every example or a fresh proof for every formal example.

The reference tools assume their original directory layout. We restored that layout and separately checked ten tests covering the matching kit's approved snapshot and section splitting. This does not include matching tests requiring the actual ledger and test suites, nor re-execution of the entire upstream test suite.

## Re-execution of all nightly and all formal examples (2026-10-31)

The execution source baseline is `2ce30f3080f600b2b01c7a93c4ab78c3c58d7c64`. Audited 100 execution entries (93 individual examples and 7 aggregate tests), and executed the nightly configuration for 83 examples, the full aggregate runner, all formal examples, and OpenSTA using 80 root executions excluding duplicate child launches. Used the default nightly/formal plan for each example; did not reduce the number of test runs, seed set, configuration, search depth, or judgment conditions. Some aggregate runs used longer timeouts of 1,800 seconds for formal verification and 7,200 seconds for child runs. Only the time limits changed.

Selected all combinations: FIFO depths 1/3/8 × widths 8/16; ready/valid depths 1/3 × widths 8/16; APB and APB + interrupt wait states 0/1/3; UART prescalers 8/16 × 3 parity types; APB and UART combined wait states 3 types × 3 parity types; and arbiter request sources 2/3/4. We also ran the FIFO formal checks at both depths, 1 and 3. For examples with configuration selection built in, used the default value to execute all configurations.

The nightly verification results are as follows.

- Common simulation: 58 cases, 124 configurations; 1122 JUnit items passed. Confirmed the mandatory targets per configuration and the judgments for normal cases, mutations, and diagnostics.
- Initial 11 cases: 39 configurations; 384 JUnit items passed. This includes 16 FIFO formal items and 12 SVA items, which overlap with the formal and method-specific counts detailed below.
- FP16/MXFP8/MXFP4: 26 items of `--stage all --profile nightly` passed. We verified the 12 existing benches, four kinds of rational-arithmetic comparison, the precision extensions, detection of incorrect expected values, and the mappings to requirements.
- Native functional coverage: 48 items, Code coverage: 27 items, UVM RAL: 17 items, UVM randomization: 21 items, SystemRDL: 21 items, generated RAL: 19 items also passed.
- The remaining nightly-compatible examples for C drivers, cocotb, diff verification, search and reduction, and the 7 aggregate runners also succeeded.

All 159 tasks across the following 10 examples and 21 configurations in formal verification succeeded. The report distinguishes a normal PASS from a task that succeeded by finding the expected counterexample or observing that a target was not reached.

| Target | Execution configuration | Number of tasks |
| --- | --- | --- |
| FIFO | Depth 1/3, width 8 | 16 |
| AHB-Lite / AXI4-Lite | AHB wait states 0/1/3, AXI response latency 0/2 | 45 |
| AXI4 | Memory 16/32 bytes | 18 |
| FIFO equivalence | Depth 2 or 4, width 4 | 16 |
| Progress conditions and completion deadlines | service1-gap2 / service2-gap3 | 16 |
| Top-K | n4-k2 / n8-k3 | 12 |
| SoC connectivity | soc | 6 |
| Divider | Width 4 or 8 | 12 |
| RISC-V instruction decoder | rv32i | 6 |
| Constant-time comparison | 2 or 4 bytes | 12 |
| Total | 21 configurations | 159 |

By method: 34 prove, 93 BMC, 32 cover. prove also includes diagnosis of overconstraints. The results were 64 passes and 95 detections of expected counterexamples or unreachable targets. Unknown results, timeouts, and unexpected violations were excluded from successes. Each proof applies only to its model and assumptions. Each data BMC result covers only the finite depth configured for that check. The divider was executed in both nightly simulation and formal verification.

The counterexample replay example generated eight new BMC cases (four mutations at depths 2 and 4). All 24 checks passed, including replaying the fault using only external inputs and checking those inputs against the unmodified RTL. The handbook's interrupt model was also extracted from the main text, and 8 tasks including normal BMC, proof, cover, clear-priority mutations, and diagnosis of conflict-avoidance and always-reset assumptions succeeded. Lists of compiled assert/assume/cover, reachability/unreachability/violation names, and VCD/witnesses are cross-checked.

OpenSTA has no nightly profile, so it runs all default configurations; 10 analyses and 11 JUnit items for evidence inspection succeeded.

The final cross-check passed all 2,056 JUnit cases from 122 invocations of 93 individual examples, 49 child checks from aggregation and bus verification, eight child BMC JUnit cases for counterexample replay, and eight handbook checks. Aggregation and child determinations have not been added to independent verification examples. The input source hashes for 1019 manifest entries and 744 external UVM source hashes match the current files, with no missing examples, configurations, or tasks. The local plans, logs, waveforms, databases, counterexamples, and summaries were saved in `artifacts/nightly-all-20261031/`.

Python 3.13.15/3.14.7, Icarus Verilog 14.0 development version, Verilator 5.052, UVM 2020-3.2, SystemRDL compiler 1.30.1, cocotb 2.1.0, the existing fixed-version YoWASP environment, and OpenSTA were used. The versions, packages, and commands at execution time are in the trace of each execution. Changes after execution are limited to the guidance in this record and the README/list.

## Entry points for AI-assisted verification (2026-10-31)

Added "Verification using AI" to the README's "Choose from what you want to learn," and linked to Section 12 of the generalization procedure and case studies. Section 12 now identifies where AI can propose work and where review or execution must verify it. It covers requirements extraction and checking, drafting tests, reference models and assertions, analyzing failures and missed goals, and organizing the results. The walkthrough builds a verification proposal from a synchronous FIFO specification and compares it with the existing environment. It separates authorship from review, checks the specification and run evidence, and assigns the decision to the human owner and approver.

We checked local links, heading references, tables, and code fences in 158 documents. The guide's four existing code blocks match their pre-change versions. Only documentation changed. We did not rerun simulations or proofs as part of this update.

<a id="仕様書から検証項目を作る完成例2026-10-31"></a>

## Completed example of creating verification items from the specification (2026-10-31)

Created [Worked interrupt controller example](docs/method/spec-to-test-items-walkthrough.md) and [Worksheet](docs/templates/spec-to-test-items.md). The exercise turns ambiguities in a short fictional specification into open questions. After incorporating the example answers, it derives six requirements, eight verification items, 16 normal-operation combinations, and cases for reset, immediate post-reset behavior, mask changes, and consecutive operations. We linked stimulus, expected values, observation points, checkers, coverage goals, and run evidence, and added paths from the README, the general procedure, the scope template, and the existing SVA example.

The text clarifies that the existing SVA example's 12 cover targets do not measure each combination and ordering in the item table separately. Separated the number of requirements, number of items, number of combinations after expansion, and coverage count from the status of planned, implemented, and confirmed states. We wrote the specification and responses for this exercise. They neither reproduce an external specification nor document approval of a product.

The changes are to the documentation only. With Python 3.14.7 and Verilator 5.052, the SVA runner self-test (12 items), smoke (seed 73, 10 JUnit items), and nightly (seeds 73–75, 12 JUnit items) succeeded, confirming 12 goal reachability for normal cases and detection of 6 types of planned violations in both profiles. `--demo-bug 1` and `--checker-off` exited with exit code 1 as expected.

Executed the input sequence expanded from 8 item table entries into 38 scenarios and the numerical examples of 6 edges in the main text with the existing SVA testbench, for a total of 39 executions. For 151 samples, including 16 normal-operation combinations, we compared the post-update PEND and IRQ in the VCD with expected values calculated from the example specification. All samples matched. This was a local execution performed for document verification and does not add new per-item completion gates to existing runners.

Verified syntax for 160 local links, headings, tables, code fences, and Mermaid diagrams across 160 documents, and inspected newly created document figures by rendering them to HTML. The verification inputs, waveforms, comparison results, and rendered figures are stored in the Git-ignored `artifacts/spec-to-items-20261031/`. This check did not rerun all unchanged examples or the full set of formal examples.

<a id="クロス検証の条件選定の具体化2026-10-31"></a>

## Concretization of cross-verification condition selection (2026-10-31)

Created [Selecting cross-coverage conditions](docs/method/cross-test-selection-walkthrough.md). Use shared state, requirements, and fault impact to identify mandatory higher-order conditions, timing relationships, boundaries, and tests to retain. Choose representative cases for ordinary behavior separately from additional cases selected to fill demonstrated gaps. Added wiring from the README, generalization procedures, interaction and reduction procedures, previous item creation examples, and APB execution examples, and appended a selection judgment table to the existing cross-model template.

The example considers all 16 combinations of four factors. Five ordinary candidates cover all 24 pairwise goals but miss an important four-factor condition. Adding eight targeted PENDING=1 combinations still leaves six legal combinations unselected. We cross-checked the tables, expected values, and reference calculation using the standard library. The original five rows covered three of eight priority combinations. The expanded ten covered all eight. Both sets covered all 24 pairwise targets. In the mathematical model, the ordinary candidates missed the hypothetical fault that depends on four conditions. The targeted additions detected it. This is not the result of adding new mutations to the RTL.

We also verified the explanation example of selection cost using the existing greedy function, confirming consistency in the K3→K1 order, the additional cost of 12, and that another retention test is not excluded. We have confirmed the NIST combinatorial test, NIST IR 7878, and event sequence test using primary sources. The reasons for selecting factors and priority combinations, the sets of test rows, and the assumed costs were created for this repository. They do not establish the interaction strength a product needs, a reduction rate, or completion of product verification.

The changes are to the documentation only. Using Python 3.14.7 and Icarus Verilog, we re-executed the APB selection example with smoke and nightly (nightly with seeds 73–75) at wait=0/1/3, and all 58 JUnit entries per profile succeeded. For each configuration, both the complete candidate suite and the selected subset met all 96 pairwise goals, 32 priority goals, and 48 timing goals, as well as all 44 or 45 existing goals for that configuration. Both suites detected all six faulty implementations. With seed 73, the test-reduction comparison passed all 18 JUnit cases. All methods met the 19 goals, but selection by goals alone missed the history-dependent M4 mutation. Running the full set or retaining stress cases detected it. Self-tests for both examples succeeded with 16 and 11 items, respectively.

All 30 source hashes in the run manifests matched the current files. We also checked local links, heading references, tables, and code fences in 161 documents, and parsed the syntax of 161 Mermaid diagrams. Figures and charts in new documents and updated templates are rendered to HTML for inspection. We saved independent plan checks, execution results, waveforms, traces, summary JSON, and renders in the Git-ignored `artifacts/cross-test-selection-20261031/`. We did not rerun every unchanged example or every formal example on this occasion.

<a id="uvmへの段階的移行ガイド2026-10-31"></a>

## Step-by-step migration guide to UVM (2026-10-31)

Created [UVM Migration Guide from Existing Environment](docs/method/uvm-migration-guide.md) and [Migration plan template](docs/templates/uvm-migration-plan.md). The plan starts with an inventory of existing stimulus, observations, reference models, checkers, SVA, coverage, and runners. It then preserves a baseline, adds passive observation, runs the verdicts side by side, replaces the stimulus, adds components such as RAL, and proceeds to regression and switchover. Added wiring from the README, generalized procedures, UVM procedures, and non-UVM/UVM APB examples.

We documented the old/new comparison contract, driver ownership, sampling, why identical seeds cannot guarantee identical stimulus, and how to preserve reset, cancellation, outstanding work, four-state values, and end-of-test checks. We checked the catalogs against the implementations: the original APB example has 20 or 21 goals and wait settings 0, 1, and 3. The UVM example has nine goals and wait settings 0 and 2. The current UVM agent is active-only; concurrent passive operation, old input replay, and automatic gating of old/new differences are not yet implemented. The migration phases and proposed JSON are for planning and explanation purposes and do not represent the result of having fully implemented or completed the entire migration.

The changes are to the documentation only. Using Python 3.14.7, Icarus Verilog, Verilator 5.052, and the prepared Accellera UVM 2020-3.2, smoke tests with seed 73 were executed in each environment. The old APB example passed six JUnit cases with wait=0. We verified 20 goals and detection of three RTL mutation types. All 13 UVM JUnit cases passed, including wait=0 and wait=2. In each configuration, we checked nine goals, three RTL mutation types, and the diagnostic for an incorrect expected value. The two environments were run independently. This check did not replay common inputs or compare the old and new environments against each other. The 12 and 5 related self-tests also succeeded.

We verified that the shared RTL for APB has the same hash, and cross-checked that the hashes of 15 execution source files and 186 external UVM source files match the current contents. We parsed the W1C observation JSON in the text and independently recomputed the expected post-update value of 1 from a prior value of 3, clear mask of 3, and event value of 1. We confirmed Accellera's distribution information and the agent's reference implementation as primary sources.

We verified the syntax of local links, heading references, tables, code fences, and 162 Mermaid diagrams across 163 documents, and inspected them by rendering the new guide and template figures to HTML. The records, builds, logs, waveforms, comparisons, and renders are stored in `artifacts/uvm-migration-20261031/`, outside Git. We did not rerun every unchanged example or every formal example on this occasion.

<a id="qiitaのuvm連載の整理とpassive移行の実行例2026-10-31"></a>

## Organization of the Qiita UVM series and execution examples of passive migration (2026-10-31)

We consulted sukimaengineer’s [Fundamentals](https://qiita.com/sukimaengineer/items/ac92b4ba4830eeb6e18b), [Practical guide, part one](https://qiita.com/sukimaengineer/items/1fb074acc63fb61aea91), and [Practical guide, part two](https://qiita.com/sukimaengineer/items/5bc4af399d766d2a53c3) when creating [UVM Fundamentals and Learning Guide](docs/method/uvm-basics.md) and [Design of Configuration, Coordination, and Top-Level Reuse](docs/method/uvm-practical-design.md). [Source metadata](docs/references/qiita-uvm-sources.json) records each article’s update time, body hash, and reference URL. Organized as references to articles, along with original explanations, numerical examples, and execution examples.

Added guidance from item, phase, objection, factory, configuration, and TLM to multiple-agent coordination, configuration update and acceptance-time handling, ownership scope of RAL model/map/prediction, SVA reporting, and analysis of uncovered items. Treat top-level reuse and virtual sequence integration as design examples, distinguishing them from implemented and executed features. For the custom GAIN example, we verified expected values of 21 and 35 even with the callback order reversed for coincident inputs and configuration writes. We also checked diagnostics for saturation, range, unknown events, and multiple writes.

The new [Passive UVM migration example](examples/local-uvm-migration/README.md) is a custom implementation reusing the repository's APB RTL, input generation, UVM scoreboard, and C++ harness. Apply the same saved inputs to the old Icarus environment and the Verilator UVM environment, and compare 14 fields before and after each update along with the original goal IDs. The comparison uses two separate simulations. The old and new checkers do not run alongside each other within one simulation. Do not complete migration of the 9 targets in the basic UVM example; retain the 20 targets with wait=0 and the 21 targets with wait=1/3. Also verify configuration objects, passive generation, factory replacement, completion events, comparison count, and native SVA reporting and reachability.

With Python 3.14.7, Icarus Verilog, Verilator 5.052, and the prepared Accellera UVM 2020-3.2, the smoke test (wait=1, 200 random operations, 25 JUnit tests) with seed 73 and the nightly test (wait=0/1/3, seeds 73–75, 2,000 random operations each, 91 JUnit tests) succeeded. All 14 items matched in the normal cases, across three sets and 768 cycles in smoke and 15 sets and 68,003 cycles in nightly. Coverage rose from 4/20 to 20/20 in one configuration and from 5/21 to 21/21 in the other after boundary cases were added to nominal operation. Failure and diagnostic cases earned no coverage credit.

Three types of RTL mutations were detected in both old and new versions, and four diagnoses were confirmed on the UVM side: monitor destruction, scoreboard disconnection, incorrect active setting, and SVA observation value destruction. `--demo-bug 1` and `--sva-off` recorded all planned judgment items and returned an overall regression exit code of 1. Two native SVA cover goals are checked against source, hierarchy, and action counts. They are separate from the procedural collection for the original 20 or 21 goals. Related self-tests succeeded: 12 for old APB, 5 for basic UVM, and 9 for new ones, totaling 26 tests.

We also ran our own [covergroup calibration code](examples/local-uvm-migration/coverage_probe.sv). For the two known samples, the native DB had 11 bins with 5 non-zero bins, and the individual counters matched the expected values. Verilator 5.052's `get_inst_coverage()` was 45.454545%, and `get_coverage()` was 0%. Since the overall bin ratio is 45.454545% and the average achievement rate of items with equal weights is 55.555556%, I added a note to distinguish the displayed value from the aggregation definition. We documented the model, tool versions, and scope of the totals for both the article's reported results and this calibration. Calibrate required bins against known samples and the actual counters. The percentage reported by the API alone cannot establish that each bin was hit.

I have verified the Accellera reference implementations for sequences, events, analysis ports, and registers, as well as the Verilator 5.052 coverage runtime, as primary sources. The hashes of 56 execution source files and 744 external UVM source files matched the current content, and the hashes of the text bodies of the three articles also matched the obtained versions. Checked syntax for 166 local links, headings, tables, code fences, and 165 Mermaid diagrams across 166 files, and inspected the rendered HTML of new materials and the updated migration guide.

The retrieved article, plan, inputs, source details, builds, logs, VCDs, native databases, old/new comparisons, calibration results, and renders are stored in `artifacts/qiita-integration-20261031/`, outside Git. This run covered the new examples and related components. We did not rerun every unchanged example or every formal example.

## Time limit for overall review and aggregated execution (2026-10-31)

Starting from `b7ca7937e7a4ec54c63fac5724c2685b8206b865`, reviewed the configuration and wiring of the README, methodology document, templates, verification examples, and reference tools, the mapping of requirements and goals, and the judgment, observation, and termination processing of the common runner and recent UVM migration examples. Audited 101 total execution entries (94 individual examples and 7 aggregated ones) and planned 81 root executions excluding duplicate child launches.

In the first parallel nightly execution, two cases of the system-aggregated DMA and one case of the SoC-aggregated ring DMA reached the default limit of 10 seconds for each child command. Extending the aggregate runner’s time allowance for a child did not change the timeouts enforced inside that child. Added `--simulation-timeout` to these two aggregate runners and modified them to pass through to the five system-side simulation builds and executions and the four SoC-side core builds and executions. When omitted, the option preserves the child runner’s default. It does not change formal task timeouts or settings for the tools group. The specified value is also retained in the manifest.

Added four self-tests to verify argument propagation to children, defaults when unspecified, separation from formal and tools, and rejection of 0, negative numbers, NaN, and infinity. The two aggregates re-executed all stages with `--simulation-timeout 60` specified at the new output destination, and both succeeded. Evidence of the initial timeout is retained separately. We kept the input counts, seed set, configurations, search depth, and pass criteria. A timed-out trial never counts as successful detection of a defect. Added to each README the differences in time limits for children overall, each command, and formal, along with how to specify them.

Confirmed with evidence matching the corrected version.

- The 763 self-tests in the local examples and common processing 105 directory succeeded without failures or skips.
- The configuration for all 84 nightly-compatible examples and the 7 full-aggregation runs succeeded. The 58 common simulation examples and 124 configurations comprise 1122 JUnit cases; the initial 11 examples include 16 formal cases, totaling 384 cases.
- The passive UVM migration examples also succeeded: nightly runs (91 JUnit cases) with wait=0/1/3, 3 seeds each, and 2,000 random operations each. We checked 14 comparison items across the old and new environments, 20 and 21 goals in the respective configurations, two native SVA targets, RTL mutations, and environment diagnostics.
- Across all 10 formal examples and 21 configurations, 159 tasks matched their expected results, distinguishing ordinary passes from expected counterexamples and unreachable targets. Eight new BMC cases for counterexample replay and eight tasks for the interrupt model extracted from the method guide also passed. Each proof is limited by its stated model and assumptions. Each bounded model check reaches only the configured finite depth.
- Including OpenSTA's default full configuration, 94 individual examples and 123 runs succeeded, totaling 2147 JUnit cases. We report separately the 49 child verdicts from aggregate and bus checks, eight child BMC cases for counterexample replay, and eight tasks from the method guide.
- We verified that 1,033 input source hashes and 930 external UVM source hashes in the manifest matched the current contents and that no examples, configurations, or tasks were missing.

Re-verified the GAIN simultaneous update model and numerical examples from cross-selection in the UVM documentation. Rebuilt and executed the accompanying covergroup calibration code; the 11 individual bin counters, 5 non-zero bins, instance 45.454545%, type 0%, equal-weight average of items 55.555556%, and overall bin ratio 45.454545% matched the documentation. Verification of the document's calculation model and RTL proofs are handled separately.

Restored the reference tools to the specified upstream directory structure and separately verified 10 tests for approved snapshots and section splitting. Cross-check tests that depend on ledgers and test suites not included in this repository, as well as the upstream suite as a whole, are not included in the verification targets.

Python 3.13.15/3.14.7, Icarus Verilog 14.0 development version, Verilator 5.052, fixed versions of the YoWASP, SBY, and Z3 environments, and Accellera UVM 2020-3.2 were used. Compliance of Python 243 files with Python 3.10 syntax, internal links, heading references, tables, and code fences in 166 documentation files, and syntax of 165 Mermaid diagrams were also verified. The plan, initial and rerun logs, inputs, waveforms, databases, counterexamples, hash checks, and totals are stored in `artifacts/review-complete-20261031/`, outside Git.

<a id="verification-workflow-expansion-20261031"></a>

## Item cross-checking, integrated execution, active UVM migration, and coordination of multiple agents (2026-10-31)

Starting from `cd70eb90c80ccaec938bfa6386308108abb16184`, automatic cross-checking of the verification item table and results, a formal all-example runner, UVM drive replacement and additional RAL checks, and examples of coordination among multiple agents were added. Guides from the README, example list, methodology document, migration plan, and FAQ to each procedure have been added, and the scope of implemented items and design proposals has been updated.

[General-purpose item cross-checking tool](tools/verification_plan.py) maps sources, requirements, items, configurations, tests, checkers, and goals. It checks planned and completed counts, positive comparison counts, the required number of observations, and hashes of the plan, sources, and original evidence. [Interrupt example](examples/local-plan-traceability/README.md) generates 6 requirements and 6 items from its own concise specifications, and normalizes existing native SVA executions and the database via an adapter. The checker count is the verification count derived from the corresponding cover, not the number of assert evaluations inside the tool. The adapter checks all child results and the source inventory. It also rejects inputs that change during execution. This is not the result of automatically determining all combinations and orders of the existing 8-item table.

During the final review, it was reinforced to reject cases where checker verifications from other tests and goal achievements are brought together. For each item, count observations only from a single test that demonstrated every required checker for that item. We confirmed 11 diagnostics by checking nonzero exits from the actual matching CLI. They covered missing or duplicate entries, zero comparisons, missing checkers or goals, mismatched configurations, unmapped requirements, stale plans, source or evidence, and the combination of evidence described here. The final nightly for the target example has 14 JUnit tests passing. It is not a tool that automatically guarantees the meaning of mapping, extraction of requirements, adapter validity, and human approval.

[Unified runner](tools/REGRESSION.md) and the registration table explicitly register 103 `run.py` and the divider `formal.py`. Verify the parent-child relationships of aggregation, configuration matrix, dependent tools and Python packages, and UVM libraries; do not succeed by omitting unregistered or insufficient items. Adhere to the number of parallel processes and time limit, and perform final cross-checking of the child summary, JUnit, source, and external UVM versions. Upon interruption, children in other sessions are also stopped, and incomplete or non-zero exit statuses are retained. It is an implementation that can be used independently, separate from the reference tool of the case study.

In [Active mode of the UVM migration example](examples/local-uvm-migration/README.md#active-replay-and-ral), replay saved transactions in the sequence, sequencer, and driver, and stop the old replayer. The comparison with the previous environment retains reset during SETUP and ACCESS and checks 14 items, the 20 and 21 goals in the respective configurations, and detection of three RTL mutations. After replay, add CONFIG write, mirror comparison, actual readback, and ID read, and check status, expected values, and three completion records. Also diagnose RAL omission and incorrect expected values. Old-new comparison is performed in the replay interval; the RAL interval uses a separate judgment. This is not the result of migrating all old requests to RAL.

In [Example of coordination among multiple agents](examples/local-uvm-coordination/README.md), APB settings, input data, and receiver-ready are started concurrently via a virtual sequence. Map the two monitors for settings and data by edge ID, determine expected values from GAIN before update, and then update the settings. Cross-check two callback orders, waits, and cancellations via synchronous reset using an independent SV scoreboard and a Python model. The native covergroup has 23 bins, and the SVA cover has 4 targets. Verify three types of RTL mutations and four types of environment diagnostics in both orders. This is a tutorial for single-clock, one-stage, synchronous 0/1 operation.

The final operation check is as follows.

- Executed all 86 nightly cases and 7 aggregated tests using 84 root launches without reducing the default number of test runs, seed count, configuration, or search depth. The overall parent JUnit succeeded with 84 jobs and 85 consistency checks.
- To reinforce the judgment of item matching after the overall execution, the nightly run for the relevant case was re-executed to a different new output destination. The final cross-checking adopts the new results and the results of other examples whose sources have not changed. Earlier results were left intact.
- 96 individual examples, 126 executions of JUnit 2283 items, and 49 child determinations of existing aggregation and bus checks succeeded. The two parent checks for the new rerun and the 12 checks in the child SVA run are counted separately. These are not summed as independent requirement counts.
- 58 common simulation examples and 124 configurations totaling 1122 items, 91 passive and 97 active UVM migration items, 25 multi-agent coordination items, and 14 item cross-checking items succeeded.
- All 159 tasks across 10 formal examples and 21 configurations passed, as did eight new BMC runs for counterexample replay and eight tasks for the guide’s interrupt model. A normal PASS is recorded separately from an expected counterexample or an unreachable target. Each proof applies to its model and assumptions. BMC checks only the configured finite depth. The default OpenSTA configuration also succeeded.
- All 800 self-tests in the local example, common processing 107 directory, and `tools/tests` succeeded without failures or skips. The final reinforcement targets are re-executed and cross-checked.
- `--demo-bug 1` for the active migration (27 checks) and `--sva-off` for the coordination example (19 checks) both completed their builds and recorded every planned case. Each then returned the expected overall exit code 1.
- The 1086 input source hashes and 1302 external UVM source hashes adopted matched the current content, confirming no missing examples, configurations, or modes.

The main execution used Python 3.13.15, Python 3.14.7 for formal and some self-tests, Icarus Verilog 14.0 development version, Verilator 5.052, fixed versions of YoWASP, SBY, and Z3, and Accellera UVM 2020-3.2. Fixed SystemRDL 1.30.1, cocotb 2.1.0, and z3-solver 4.15.3.0 were also installed in the new Python 3.14.7 virtual environment, and dependency verification and actual cocotb regression testing were confirmed. Checked compliance of 251 Python files with Python 3.10 syntax, internal links, heading references, tables, and code fences in 171 documentation files, syntax of 170 Mermaid diagrams, and drawing of figures and charts in new and extended materials.

The overall execution before implementation review was interrupted by SIGTERM and retained as incomplete with exit code 143. We saved the final full run, targeted reruns, positive and negative inputs, logs, VCDs, native databases, counterexamples, source checks, totals, rendering results, and environment setup records in `artifacts/additions-20261031/`, outside Git.

<a id="regression-integrity-review-20261101"></a>

## Strengthening of overall review and regression determination (2026-11-01)

Reviewed documentation, verification environment, and circuit examples starting from `c9d779112d85f52f1534a52f67c59d2fc93f380c`. [Unified runner](tools/REGRESSION.md) now rejects missing JUnit in examples that report numeric completion counts, incomplete result sets against the fixed `check_ids`, pass records that contradict incomplete work or failures, inconsistent JUnit aggregate attributes, and missing or empty external UVM source records. Reflect missing or duplicated intermediate results and scheduled jobs into the parent JUnit's consistency determination, and reject duplicate configurations of numbers and strings that result in the same command arguments before launching. Missing fixed plans or UVM records, etc., reproduce incorrect acceptance before correction.

Fixed descriptions that could be read as operational plans for unimplemented features, including the implemented local integration runner and per-configuration result cross-checking. Clarified the aggregation of the initial 11 cases, all current cases, and operational plans for product CI, distributed execution, and approval; and aligned Japanese expressions with the README and execution example list confirmation records.

Executed 103 `run.py` and divider `formal.py` across all 84 jobs. In the first completed overall execution, 4 DMA ownership cases in [Aggregation of 7 extended cases](examples/local-extension-regression/README.md) timed out at the default 10 seconds, resulting in exit code 1. The other 83 jobs succeeded. Added arbitrary `--simulation-timeout` to this aggregation and enabled transfer of `--command-timeout 60` from the standard registration table. If unspecified, retains the default values of the conventional child. Transfer only the 6 examples from core, and do not change the upper limits for building the generated RAL, or the number of tests, configurations, seeds, or search depth.

Using the updated registration table after reinforcement, run the nightly for the relevant aggregation to the new output destination, and confirmed that the parent 7 judgment, child 127 judgment, and the parent 2 judgment of the integrated runner succeeded. Confirmed that all cases, configurations, and saved inputs from core match the initial state, and that the 6 examples take 60 seconds. Reflected the same content as the registration table used for re-execution into the standard placement.

The final comparison used the new aggregate result and the results from the other 83 jobs whose input sources had not changed. We regenerated all 84 commands from the current registry and compared them with the original plan. The only difference was the added timeout for the corrected aggregation step. We did not adopt the hash of the child tree of the old aggregation and the old registration table in the final evidence, and we kept the pre-correction failures, parent JUnit, and logs as they are. The adopted results are as follows.

- The run covered 86 nightly-capable examples and seven aggregate suites. It passed 2,283 JUnit cases across 96 individual examples and 126 launches, plus 49 child verdicts from the existing aggregate and bus checks. Do not double-count parent and child requirements into separate requirement counts.
- All 159 tasks across 10 formal examples and 21 configurations passed, as did eight new BMC runs for counterexample replay, eight interrupt-model tasks in the handbook, and every default OpenSTA configuration. We distinguish a normal PASS from an expected counterexample or an unhit goal. Each proof or bounded check applies under the model and assumptions recorded for it.
- All 108 groups and 808 items of self-tests succeeded with no failures or skips. We reran both changed groups, the integration tools and the expanded aggregate suite, on the final revision. Approval, integration, and splitting processes of reference tools also succeeded for the 10 self-contained items restored to upstream placement. Tests requiring upstream requirement ledgers and test groups are not included in these 10 items.
- Diagnoses that caused dependency shortages and job timeouts in the final CLI version recorded the expected exit code 1 and JUnit failures. The interruption self-test is also incomplete and confirms exit code 143. Records of attempts interrupted by SIGTERM before the judgment review are also saved.
- The input source hashes of 1085 adopted executions and the external UVM source hashes of 1302 matched the current content. The Python example in the coverage-cross selection guide also reproduced the table: 24 two-factor goals, eight priority goals, and six unselected combinations.

The existing environment used Python 3.13.15/3.14.7, Icarus Verilog 14.0 development version, Verilator 5.052, fixed versions of YoWASP, SBY, and Z3, and Accellera UVM 2020-3.2. Compliance of 251 Python files with Python 3.10 syntax, internal links, headings, tables, and code fences in 171 document files, and syntax of 170 Mermaid diagrams are also confirmed. We saved the initial interruptions and timeouts, the full run, targeted aggregate reruns, self-checks, source and plan checks, inputs, logs, waveforms, databases, and counterexamples in `artifacts/review-20261031-2355/`, outside Git.

<a id="workflow-capstone-and-composition-20261101"></a>

## Capstone exercise, historical reports, top-level UVM environment, and compositional proofs (2026-11-01)

Added [APB and interrupt capstone](docs/capstone-apb-irq/README.md), [Execution history and accepted result report](tools/REPORTING.md), [Top-level reuse of child environments and hierarchical RAL](examples/local-uvm-hierarchy/README.md), and [Verification of assumptions, guarantees, and proof dependencies](examples/local-compositional-formal/README.md) starting from `e3c8a36ffb21304cd628b8982f844ee3dffdd184`. Adding traces from the README, verification example list, and methodology document.

The comprehensive exercise links specification issues, plans for 8 requirements, execution, unmet analysis, specification changes, and sign-off entry examples. The new [Specification change example](examples/local-spec-change/README.md) changes the APB interrupt rule from set priority in r1 to clear priority in r2. It checks the RTL at the output location against an independent reference model and truth-table SVA without changing the original files. Both versions use the same input; Icarus runs all 3 waits, while native SVA and line coverage run with wait=1. There are also diagnostics for the old procedural checker, SVA, plan hash, and SVA invalidation. Separate the matching success of change requests from overall sign-off, and explicitly list as remaining issues the full catalog of r2, cross-model re-evaluation, and human approval.

The report tool cross-checks the current plan, which can be regenerated from the registration table, against the execution history specified in chronological order. We retain initial failures. If a job's last attempt failed or did not finish, an earlier success cannot make that job pass. Distinguish between configuration, seed, stimulus, and arguments that change boundaries, and acknowledge differences that are solely in the time limit after recording them. Verify parent results, JUnit, child fixed plan, JUnit, current source, and external UVM, and save JSON, HTML, JUnit, and hash. Also adds the same plan metadata at runtime to `--list`. [Runnable example](examples/local-regression-report/README.md) uses actual timeouts across all six FIFO configurations and a rerun of the same plan. It checks normal result selection, runs with failures only, a final attempt that failed, and duplicate selections. No automatic job restart or human approval is performed.

The top-level UVM example has only one set of common driver and sequencer, and reuses existing monitors, independent scoreboards, and register models in two child environments. Register child submaps in the top-level RAL and run the same child code in two placements with swapped physical base addresses. The top-level virtual sequence `start(null)` coordinates the RAL and raw access, reset, and hardware events. Inspect independent read-back and mirroring, transfer and comparison, ownership count, UVM reporting, 7 functional goals, and 3 native SVA covers. Execute 3 types of RTL mutations and 3 types of environment diagnostics in both placements. The target is synchronous 0/1 operation of a single-clock, common-reset, 1-master system.

The compositional proof example proves the sender's hold guarantee, the receiver's conditional guarantee, that the actual wiring satisfies the hold assumption, and the correctness of the connected implementation. Directly verify and cross-check the combined implementation of the small circuit, and also confirm counterexamples with removed assumptions for the receiver and counterexamples with miswired correct blocks. The dependency ledger cross-checks the ID, configuration, mode, classification, and source of the four guarantees, and rejects missing, duplicate, unproven, BMC-only results, outdated sources, cycles, and orphans. The 11 internal tasks, including four normal proofs, and the nine parent checks are counted separately. It is not an implementation that guarantees automatic derivation of any contract or speedup through decomposition.

In the final confirmation, 109 registered items, including 107 `run.py`s, the divider's `formal.py`, and internal entry points of the decomposition proof, were executed from 88 root launches. During the overall execution, the final review reinforced the clear distinction between the original parent's completion status and the report's judgment completion, and the ability to re-cross-check saved completed children even if the parent was aborted. Therefore, the history report example that was completed in the old version is rejected by the current source hash check at termination, and the initial overall execution remains with exit code 1. The other 87 jobs succeeded.

Re-executed the nightly for the target example with the final version to the new output destination, and the parent 6 checks and the integrated runner's 2 checks succeeded. Applied the new report tool itself to the full execution and target re-execution, regenerated all 88 commands from the current registration table, and cross-checked the adoption destination, input version, completion status, and JUnit for all jobs. The full report, retaining the initial failure, ended with exit code 0, and the JUnit 89 checks succeeded. Independent aggregations also confirm the same adoption destination and hash.

- The run covered 89 nightly-capable examples and seven aggregate suites. There were 2,366 passing JUnit cases across 100 individual examples and 130 launches, plus 58 passing parent verdicts for aggregation, proof dependencies, and related checks. These are reported separately from the 89 top-level verdicts and two parent verdicts for targeted reruns. They are not added to the total as independent requirements.
- For the top-level UVM nightly, 20 items, 46 specification changes, and 6 history report examples succeeded. In both versions of the specification change example, all 7 native covers for normal execution were reached, and the line counter for the targeted register RTL was also 7/7.
- All 170 tasks across 11 formal examples and 22 configurations passed, as did nine parent checks for the compositional proofs, eight new BMC runs for replaying counterexamples, eight tasks for the guide’s interrupt model, and all OpenSTA configurations. Ordinary proofs, finite-depth checks, and expected outcomes such as counterexamples or targets not reached are reported separately.
- The self-test succeeded for 111 groups and 836 items without any failures or skips. After executing 835 items in total, 43 tool groups that were finally reinforced were re-executed and adopted.
- The 1241 input hashes and 1488 external UVM source hashes listed in the manifest of adopted executions matched the current contents. The child tree of the history report example in the old version was not adopted into the final evidence.
- It was confirmed that the internal links, headings, tables, and code fences of 181 documents, the syntax of 174 Mermaid diagrams, and the compliance of 262 Python files with Python 3.10 syntax were correct. Verify drawing of the comprehensive exercise, example entries, high-level UVM, divided proof, and report procedures, and display of the generated overall, retry, and failure reports; no horizontal overflow occurred.

Used Python 3.13.15/3.14.7, Icarus Verilog 14.0 development version, Verilator 5.052, fixed versions of YoWASP, SBY, and Z3, Accellera UVM 2020-3.2, and the existing OpenSTA environment. No new external dependencies or CI configurations were added. The full run, targeted reruns, accepted results, self-checks, compiled properties, native databases, inputs, waveforms, counterexamples, hash checks, and renders are stored in `artifacts/workflow-completion-20261101/`, outside Git.


<a id="verification-quality-20261101"></a>

## 2026-11-01: Shared lint, failure analysis, AI review, and multiclock UVM

Starting from `3e7db757eac39eb5dc62442dc9f04e0e36821ed5`, the following four were added. New explanations, diagrams, tables, and entry templates are mapped to the README's purpose-based and learning-based entry points, the list of verification examples, and the methodology documentation.

- [Shared DUT lint checks and warning management](examples/local-lint/README.md): Loads 99 files and 100 modules, including RTL fetched from upstream, with 258 explicitly specified top/parameter configurations. We map all 111 `run.py` scripts to their own and shared DUTs, procedures, and models. The checks reject missing mappings. Each example's build checks its own testbench, generated HDL, synthesized netlist, and related artifacts.
- [Failure analysis and rerunning after a fix](examples/local-failure-triage/README.md) distinguishes faulty RTL, incorrect expected values, disabled SVA and comparators, missing tools, and real timeouts. It checks that the same inputs pass after the fix. Prepared [Issue report](docs/templates/verification-issue.md) and examples of entries for each execution.
- [AI proposal review exercise](examples/local-ai-review/README.md) uses archived proposals, actual simulation, native SVA, and independently derived specification values to identify missing requirements, incorrect `$past` usage, vacuous antecedents, and a fault shared by the DUT and its reference model. The proposals were written as instructional examples. They are not actual responses from a particular model. No API key is required. Added [Recording requests and acceptance decisions](docs/templates/ai-verification-request.md) as well.
- [Subsystem-level UVM with multiple clocks and separate resets](examples/local-uvm-multiclock/README.md): The mailbox allows one outstanding request. Across two clock configurations and two monitor notification orders, the example checks unilateral reset, the two possible orders of reset release, cancellation, rejection of stale responses, and transfers after recovery. Manage expectations by timestamp, ID, and reset epoch, and reconstruct them independently from raw observations in Python as well.

During initial lint cleanup, confirmed and fixed an issue where temporary variables in CRC and Top-K combination processing lacked initial assignments, which would infer unnecessary latches. We also made the Top-K index width explicit. In the address map, we made zero extension of the interrupt read value to 32 bits explicit and defined a default for an unreachable case. We reran the functional tests after these fixes. For Top-K, we also rechecked the proofs, cover targets, and detection of four mutations in both configurations.

### Lint verdicts and unresolved issues

The common entry point uses Verilator 5.052 `--lint-only --Wall -Wno-fatal`, performing strict analysis while outputting warnings. This environment reproduced a SARIF JSON syntax error, so text diagnostics are used. Unknown diagnostic formats, abnormal tool startup/shutdown, new or resolved warnings, and differences in source, configuration, and tool versions are rejected.

957 items, including duplicates per configuration, were recorded in the ledger. Of the findings, 909 remain unresolved under `known-debt` and 48 have explicitly scoped `waived` status. The latter includes free values and unused inputs in the connectivity model, multiple modules and filenames, and intentional structures in synthesis-diffusion teaching materials. Each item records its rationale, impact, reviewer, review procedure, and conditions that invalidate it. Codex provided automated assistance for the initial review. Human approval was not part of that step.

**The common lint check passes when there are no new findings and existing findings are unchanged. Warnings may still be present.** The run result retains `clean=false`. Remaining findings, including width issues, unused signals, and mixed synchronous and asynchronous use, require further review for application to a product. Do not automatically adopt blank candidate registries; if the source or configuration hash changes, require re-review.

### Overall confirmation in the final version

Used the same prepared environment as the previous section: Icarus Verilog, Verilator 5.052, Accellera UVM 2020.3.2, YoWASP version of Yosys, SBY, Z3, OpenSTA, SystemRDL, and cocotb. The overall runner specifies parallelism of 2, `--command-timeout 60`, `--formal-timeout 1800`, `--build-timeout 600`, `--child-timeout 7200`, and `--job-timeout 10800`. The application targets for each option and the individual upper limits held by children are recorded in the execution manifest.

- The 92 root jobs ran all 114 registered entries, including 111 `run.py` scripts, `formal.py` for the divider, and the internal entry points for the partitioned proof and common lint. The overall process is complete, with exit code 0. In addition to the 92 individual examples with nightly support, we ran the formal tasks, STA, and common lint in the fixed plan.
- The 103 individual simulation, formal, and STA examples produced 2,431 passing JUnit cases across 133 launches. The 261 common-lint child verdicts and 70 parent verdicts for aggregation, diagnostics, proof dependencies, and related checks also passed. The 93 top-level checks and the checks in the historical report are not counted a second time as independent requirements.
- All 170 tasks across the 22 configurations of the 11 formal examples passed, along with eight new BMC runs for replaying counterexamples and eight tasks for the interrupt example extracted from the guide. Success here includes correctly identifying expected mutation counterexamples and unhit goals. Each example documents its proof assumptions and model, and the depth limit of any bounded model check.
- All 12 checks in the new failure-analysis example, all nine in the AI review example, and all 44 in the multi-clock UVM nightly run passed. The common lint confirmed all 258 configurations of the child, three judgments for tool, ledger, and version, and 12 judgments for the parent. Diagnoses of environment failures are not counted as detection of circuit misimplementation.
- Self-tests succeeded for 113 groups and 861 items with no failures or skips. The 627 files with fixed execution targets matched the final content, and the 271 Python files could be parsed with Python 3.10 syntax.
- We checked 1,384 input hashes and 1,674 external UVM hashes against the current contents. Completion of all jobs, JUnit, scheduled items, and child results were also cross-checked.
- We confirmed internal links, headings, tables, and code fences in 190 Markdown documents, and syntax in 177 Mermaid diagrams. We displayed the root README, new methodology documents, and UVM examples in a browser, and confirmed that diagrams and tables rendered correctly without horizontal overflow.

Local evidence was saved to `artifacts/verification-quality-20261101/`. The full set is in `nightly-all/`, self-tests are in `selftests/`, extracted execution of the methodology document is in `formal-document/`, and independent aggregation is in `final-audit.json`. Full history cross-checking was saved to `effective-report/`. Re-execution is possible from [Integrated execution procedure](tools/REGRESSION.md) and the README of each example.

The multi-clock examples cover the range of two always-running clocks, at most one incomplete request, and reset stimuli that do not overlap with edges. This does not guarantee completion of verification for physical CDC/RDC, metastability, timing, arbitrary phases, or clock stops, nor for production hardware.

<a id="documentation-refresh-20261101"></a>

## 2026-11-01: Document consistency review and expansion of the glossary and FAQ

Reviewed the README, methodology document, and verification example list against the `bcbc8ed505459d28fb93e58aecd0496160e7782f` implementation and records. Updated only the document; the RTL, testbench, runner, registration table, warning ledger, and external dependencies were not changed.

- Corrected the outdated explanation in [FAQ](docs/faq.md) that assumes the entire tools suite relies on a separate repository. Separated the independently usable item matching, full execution, history matching, and lint from the reference tools derived from case studies, and organized the required environments and entry points in a table.
- In the UVM [Fundamentals](docs/method/uvm-basics.md), [Application procedure](docs/method/uvm-verification.md), and [Section 9.7 of the general procedures](docs/method/spec-to-verification-method.md#97-uvm-implementation), we revised wording that made the implemented child environments, top-level RAL, and multiclock examples sound as though they were still at the design stage. We continue to distinguish the instructional UART record from proposals for production use, and to identify exclusions such as physical CDC/RDC.
- We standardized references to current configurations and counts so they can be distinguished from the totals reported when [Continuous regression](docs/method/continuous-regression.md) was introduced. The results at the time of the addition remain in this file's history. We also linked failure analysis and defect reports to the review of existing lint findings and waivers.
- [Glossary](docs/glossary.md) increased the number of terminology entries from 109 to 161. Three chapters now cover static checking and warning management, failure analysis, and AI. We added guidance on acceptance and backpressure, elaboration, RAL, observation time versus notification time, reset epochs, proof dependencies, and which results are accepted. Distinguished between functional coverage and function coverage.
- Increased the number of FAQ questions from 43 to 69. The guide covers passing lint versus zero warnings, separating RTL from the expected results, timeouts, errors correlated with AI suggestions, UVM migration and higher-level reuse, individual resets, specification changes, proof dependencies, `complete` and `success`, and using the final attempt's result. Retained existing headings and added references from the README and methodology document.
- We revised the AI review’s SVA explanation to use `event_accept` as in the executable example. This avoids mistaking the SystemVerilog keyword `event` for a signal name. This is not a change to the SVA being executed.
- We corrected wording that suggested expected values are derived independently of the specification. They must be derived from the specification independently of the DUT implementation. In the failure analysis and FAQ, it was clarified what is being made independent.

The verification inspected that internal links, headings, 661 tables, code fences, and the headings of the existing terminology list and FAQ in the 190 Markdown documents were preserved, as well as the syntax of the 177 Mermaid diagrams. We rendered six documents in a browser: the README, glossary, FAQ, UVM fundamentals, UVM application guide, and continuous regression guide. We checked the added tables and questions, chapter navigation, and the absence of horizontal overflow.

We regenerated the overall, formal, and simulation plans from the current registry and confirmed that all 92 nightly root jobs matched the plan in the previous section. We rechecked completion, JUnit records, planned items, child results, and input hashes for all 92 jobs archived in the previous section against the current source. We also verified that none of the 627 files used by those jobs had changed. This update did not run new simulation or proof tasks or rerun the entire self-test suite.

The document review and confirmation were performed by Codex. Local evidence was saved to `artifacts/documentation-refresh-20261101/`, which is not managed by Git. `documentation-check.json` contains the document checks, `mermaid-check.json` the diagram checks, `render-check.json` the rendering checks, and `evidence-check.json` the comparison of the implementation with the archived results.

<a id="quality-automation-20261101"></a>

## 2026-11-01: Document inspection, environment preparation, lint cleanup, and periodic CI

Starting from `b9466b810d9c0806d66681ebab432fc24205df98`, common checks for documents and environments, warning cleanup, and CI for both change-triggered and periodic execution were added. Revisions and reviews were performed by Codex and do not constitute human approval records.

- [Documentation checks](tools/QUALITY.md) fixes the Git Markdown list and determines input changes by parsing internal links, headings, tables, code fences, terminology duplicates, FAQ numbers, and fixed-version Mermaid syntax. Fail if the required parser is missing or diagram results are absent. The checks do not establish external URL availability, execution of every code sample, or semantic correctness.
- Prepared docs, smoke, and full for [Environment setup and diagnostics](tools/ENVIRONMENT.md). Prepared a dedicated venv, fixed Python dependencies, Mermaid, and the official UVM; diagnosed tool versions, imports, C++20/C11, diagram syntax parsing, and UVM source with LICENSE and NOTICE. Registered source commits for Icarus, Verilator, CUDD, and OpenSTA, and added an entry point to build them in a dedicated installation location for CI.
- Resolved width and sign warnings for all 258 configurations. Expands counters and parameters for comparison, performs sign extension before arithmetic, verifies indices within the legal range, and explicitly specifies truncation as defined in the specification. In requantization, retained the extension width and sign before shifting; in DMA, retained the extension before addition and the meaning of burst boundaries. Time units, generate names, and top-level name hiding have also been organized. We left the MXFP4 RTL copied from upstream unchanged.
- Lint warnings have been reduced from 957 to 487, including duplicates across configurations. The record retains 439 open findings and 48 narrowly scoped exclusions, together with their rationale, impact, and review procedure. `clean=false` and additional reviews during product application continue. The check requires Verilator release 5.052 and preserves the distribution’s full build identifier in the run evidence.
- Added [Quality / Nightly CI](tools/CI.md). Upon changes, documentation, tools, representative RTL, all self-tests, all examples, all formal proofs, STA, lint, and history cross-checks are performed for nightly and manual executions. We configured read-only permissions, pinned Actions to fixed SHAs, set finite timeouts, and enabled evidence upload even on failure. CI uploads only selected artifacts such as logs, verdicts, inputs, databases, and counterexamples. The complete local output contains additional files.

The glossary now has 165 items, and the FAQ has 72 questions. Added environment diagnostics and circuit verification, document structure inspection and content/drawing reviews, and differences between release versions and build identification strings.

In confirmation, all 113 groups and 880 items of self-tests succeeded without failures or skips. New negative examples include invalid diagrams, links, FAQs, terminology, empty false parse results, preparation failures, erroneous source commits, adding tests during execution, and overlooking links after extra HTML closing tags. The 375 judgments for all 193 documents, 664 tables, 177 figures, 165 terms, and 72 questions also succeeded. We opened seven documents in a browser, including the README, new procedures, lint methodology, FAQ, and glossary. We checked navigation to figures, tables, and sections and verified that nothing overflowed horizontally.

Actually prepared the dedicated docs/full environment, and the final full diagnostic 29 judgments also succeeded. For the guide’s formal examples, we reran all eight extracted tasks and checked the proofs, counterexamples, and unreachable cases against the actual property lists. Syntax for 278 Python files (3.10) and 2 workflows (checked by actionlint 1.7.12) was also verified. Python 3.13.15 was used to prepare and execute all examples.

Local evidence is saved to `artifacts/quality-automation-20261101/`, which is not managed by Git. Results for all examples are in `nightly-all/`, self-tests in `selftests-complete/`, environment diagnostics in `environment-final/`, proofs from the method guide in `formal-document/`, and historical result checks in `effective-report/`.


### Overall verification after fixes

The overall runner executed with limits of 2 parallel jobs, 60 seconds for commands, 1800 seconds for formal, 600 seconds for build, 7200 seconds for child overall, and 10800 seconds for root jobs; all 92 root jobs completed successfully. The configuration matrix, seed count, and search depth were not reduced.

- Confirmed all 114 registered items and 111 `run.py` instances. All 2,431 JUnit cases from 133 invocations of 103 individual examples, 261 child checks in shared lint, and 70 parent checks in aggregation and related steps passed. These counts are reported separately from the 93 top-level verdicts.
- All 11 formal examples (22 configurations and 170 tasks) and eight new BMC cases for counterexample replay produced their expected results. Together with the eight handbook tasks checked separately, we compared proofs, counterexamples, and unreachable targets with the expected outcomes. Success includes detecting the intended mutations and overconstraints. It does not mean the mutated circuits were proved correct.
- We checked 1,389 input hashes and 1,674 external UVM hashes against the current files. Also fixed and cross-checked the contents of 700 files such as sources and configurations. We also cross-check the input hashes of the document, environment, and self-test.
- We re-cross-checked the planned, completed, JUnit, and input versions in the history report and confirmed that all jobs can be adopted. Known lint warnings are retained in `clean=false`.

Each example retains its stated assumptions, model, and exclusions. The STA results apply to the constraints defined in the exercise. It is not a confirmation of product-specific timing conditions, physical CDC/RDC, metastability, or any configuration/operation sequences.


### First verification of GitHub Actions

Implementation revision `6b9d7d58aec4ee905bff1746ec70a36a301be7b4` was incorporated into main, and [First execution of Quality](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41252810351) passed. On Ubuntu 24.04, we set up and diagnosed the documentation environment, checked all documents and diagrams, ran 72 tool self-tests, built Icarus and Verilator from pinned commits, checked the smoke environment, and ran the configuration matrix for representative RTL. We also checked 343 saved evidence hashes for the documents and tools against the contents of that commit.

During further local review, we strengthened link checking so that an extra closing HTML tag cannot stop the rest of the scan and added a negative test. The self-tests after this reinforcement are the aforementioned 880 tests. Distinguish between the implementation version and subsequent revisions of documents and inspection tools, and map Nightly results to the actual versions executed.


In [First Nightly](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41252788211), the generated CUDD Makefile referred to Automake 1.14, which did not match the version on Ubuntu, causing the build to fail. We retained the failure logs and evidence, changed the build to run `autoreconf -fi` for CUDD, and added Libtool to the environment. This change does not alter the RTL, the formal models, or the pass criteria. Reconfirming the self-tests of 73 related tools and workflow syntax.


In [Nightly after environment setup fixes](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41254542123), the build and full diagnostics passed. Two STA self-tests assumed a fixed local installation path, so they skipped when they could not find OpenSTA in CI. The full suite's rejection of skipped tests exposed this gap. We changed tool discovery to select OpenSTA from PATH and support relative paths to installations outside the repository. With the external installation location on PATH, all nine tests passed on the machine, with no skips.

The native tool cache configuration was changed to save immediately after the environment diagnostics succeed. Even when downstream verification fails, pre-diagnosed build results can be reused. Added self-test `tests.json`, as well as JSON reports for documentation, diagrams, lint, and history, to the CI save targets. Logs and evidence for failed executions are retained.


We canceled [First run](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41256331474/attempts/1) for `91fc54e` after it spent more than eight minutes waiting for Ubuntu's Azure mirror, then collected the logs. To distinguish stalled dependency downloads from verification results, we updated CI to use the official HTTPS mirror, bound network timeouts and retries, limit the OS installation step, and specify `--error-on=any`.


In additional reviews of documentation checks, we also fixed an issue where links to locally existing generated directories ignored by Git were overlooked. We cross-checked directories containing target files against ignored directories, re-executed all 113 groups and 880 self-tests and documentation checks, and confirmed success.


In [Nightly reached all cases](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41258629278), environment setup, documentation checks, and all 880 self-tests passed. All 92 root jobs completed, but the MXFP4 class-based test reached the 120-second limit, causing the AI aggregation example and overall/historical cross-checks to fail. The other 91 root jobs succeeded. Tests in the same 5000 series complete in approximately 50 seconds on macOS. To allow enough time on shared CI runners, we set the MXFP4 runner’s default timeout to 600 seconds per run. We left the test volume, seeds, expected values, pass conditions, and upstream RTL unchanged. Records of failed executions are retained, and they are re-executed after the fix.


### Post-fix Ubuntu Nightly and final cross-check

With the implementation version `d4ebbb466ce69d92860c591ea4a33fd76246f501`, [Quality](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41262111180) and [All examples Nightly](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41262114477) succeeded. Used Ubuntu 24.04, Python 3.13.17, and Node.js 24, and restored diagnosed fixed-commit-derived native tools from cache. We verified successful completion of environment diagnostics, all documentation checks, all self-tests, the full example suite, historical comparisons, and evidence transfer.

- All 113 groups of self-tests, totaling 880 items, had no failures or skips.
- All 92 root jobs checked 114 registered entries. There were 2,431 passing JUnit cases across 103 individual examples and 133 launches, plus 261 common-lint child verdicts and 70 aggregate and other parent verdicts. Do not count top-level verdicts or parent and child verdicts as independent requirements and add them together.
- Across all 11 formal examples, 22 configurations, and 170 tasks, the results matched the expected normal proofs, counterexamples for deliberate mutations, and unhit goals under overconstraints. The eight tasks extracted from the method guide were verified separately on macOS and are excluded from this CI count.
- The MXFP4 class-based tests completed the same 5000-series in approximately 197 seconds. The 120-second limit proved insufficient. The same workload passed with a 600-second limit.
- Re-cross-checked all execution plans, JUnit results, and completion statuses of the obtained evidence. All 1384 input hashes matched the files of the execution commit or the generated inputs saved in the same CI; the 1674 external UVM hashes matched the contents of the official fixed version. The input hashes for documentation, self-tests, and environment diagnostics were also cross-checked against the execution commit. Only the targets for absolute paths were moved; the saved evidence was not rewritten.
- The common lint succeeded for all 258 configurations, retaining 487 known issues (439 unresolved, 48 limited exclusions) and `clean=false`.

After changing the limit, we also reran the six examples in the AI aggregate, including the 26 MXFP4 checks, and all 880 self-tests on macOS with Python 3.13.15. All passed. The local class-based test took approximately 107 seconds. We checked the historical records for 91 unchanged top-level jobs and one rerun. We verified the accepted results for all 92 jobs, 1,389 input hashes, 1,674 external UVM hashes, and 700 source and configuration files against the current contents. The simulation and proof results are saved to `nightly-ai-timeout-retry/`, `selftests-timeout-final/`, and `effective-report-final/` without being overwritten.

The 5-case difference in the input hash count depends on whether the child manifest was generated before the stop in the historical report material designed to trigger intentional timeouts. The composition and scheduled items of the normal case and the accepted result match.

The obtained Ubuntu evidence is `ci-nightly-final/`, its independent cross-check is `ci-nightly-final-audit.json`, and the local final cross-check is `final-audit.json`. Subsequent verification-record additions changed documentation only. The RTL, models, runners, dependencies, and CI configuration retained the versions described above.

<a id="repository-review-20261101"></a>

## 2026-11-01: Repository-wide review and stronger checks of execution evidence

Starting from `f0e1d2170338f0546e70ee22d02e6a652a7ac019`, I reviewed the documentation pathways and explanations from the README, covering the implementation, common runner, environment preparation, and CI. The review by Codex reproduced the following two points as negative examples and applied fixes. The implementation changes are in [Regression runner](tools/run_regression.py) and its [Self-tests](tools/tests/test_run_regression.py).

- The JUnit checks did not validate the root element or test-case membership. The old check accepted XML rooted at `result` as long as it found a `testcase` with the expected name. I modified it to verify the hierarchy of `testsuite`/`testsuites` and the affiliation of each `testcase`. A planned ID that occurs in more than one `classname` is also rejected because the evidence cannot be mapped unambiguously. Coverage judgments added by individual runners are still permitted.
- Insufficient path checks for child evidence in the aggregate: The registry allowed absolute paths, `..`, or the parent itself. As a result, the comparison could use an unrelated result outside the parent directory or in the parent itself. At registration, reject empty, absolute, parent-reference, and duplicate placements; during execution result cross-checking, resolve symbolic links and require that the result be located below the parent output. Allow normal nested placements.

Negative cases included JUnit-incompatible XML, `testcase` not belonging to the group, invalid hierarchy, ambiguous schedule IDs, and paths or symbolic links referencing outside the parent or the parent itself. Also confirmed that correct group format, normal nested child outputs, and additional coverage judgments pass. Reflected in [Execution and pass conditions](tools/REGRESSION.md) and [Quality inspection](tools/QUALITY.md).

### Fix verification

All nightly examples were executed on macOS with Python 3.13.15, using the same content as the implementation `de55d1fd2bf7895a5db184a4b57f79aed3d64009`. Limits of 2 parallel, 60 seconds for commands, 1800 seconds for formal, 600 seconds for build, 7200 seconds for child total, and 10800 seconds for root jobs were used, while maintaining configuration, seed count, and search depth.

- All 92 root jobs completed successfully. 114 registered items and 111 `run.py` were verified; 2431 JUnit cases (103 individual examples and 133 launches), 261 child judgments for common lint, and 70 parent judgments for aggregation, etc., succeeded. The top-level 93 judgments are not summed into independent requirement counts to avoid duplication.
- All 11 formal examples (22 configurations and 170 tasks) and eight new BMC cases for counterexample replay produced their expected results. We checked the expected outcomes separately: proofs holding on the normal design, counterexamples for deliberate mutations, and unreachable goals under excessive constraints. Eight other tasks extracted from the document are not included in the count of re-executions for this run.
- All 113 groups and 883 cases of self-tests succeeded without failures or skips. There are 76 tools. Including the three new tests in the overall runner, multiple negative cases within a case are not counted as separate independent test cases.
- We checked 1,384 input hashes and 1,674 external UVM hashes against the current contents, and verified the pinned contents of 683 source, configuration, and related files. The historical report cross-checked the plan, completion, JUnit results, and input revisions for all 92 jobs and confirmed that every result could be accepted.
- Lint results for all 258 configurations matched the ledger. It retains 487 findings (439 open and 48 narrowly scoped waivers) and records `clean=false`.
- We checked all 29 full-environment diagnostics, Python 3.10 syntax in 278 files, and the structure and syntax of 193 Markdown documents, 664 tables, and 177 diagrams. All 375 documentation checks passed, including checks for 165 glossary terms and 72 FAQs. Updated the README guidance and latest results.

[Implementation version Quality CI](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41266949901) succeeded on Ubuntu; confirmed documentation, tool tests, and all 14 root jobs of the representative RTL. The re-execution of all examples this time as nightly is based on the results from the above macOS environment.

Local evidence was saved to `artifacts/repository-review-20261101/`. All examples: `nightly-all/`; self-tests: `selftests/`; environment diagnostics: `environment/`; documentation: `docs-final/`; history cross-checking: `effective-report/`; final independent cross-check: `final-audit.json`. Documentation checks follow [Quality inspection procedure](tools/QUALITY.md). Each example retains its assumptions, model, and stated scope.

<a id="advanced-verification-20261101"></a>

## Multiple outstanding UVM requests, change-impact selection, automatic mutations, and progress without a deadline (2026-11-01)

Start with `e25c022ba20e6d5634acd023edf745bbda759cc6`. Added support for unordered UVM ID-based responses per user request, conservative selection from Git diffs, detection capability comparison of automatically generated candidates by MCY, and unbounded final completion proofs assuming fairness. As for changes to existing examples, each README documents the verification model, comparison scope, negative cases, and evidence.

The external tool uses the 2026-10-31 version of YosysHQ OSS CAD Suite; the SHA-256 of the official distribution archive and the hashes of all files, links, and executable bits after extraction are fixed to `tools/oss_cad.json`. The supported platforms are Linux x64 and macOS arm64. The tool and its license are stored in the Git-ignored installation directory. We did not import upstream code under this repository's license.

Since the macOS arm64 version lacks suprove, to use the same method on both OSes, we use exact liveness-to-safety conversion of finite state machines and ABC PDR instead of SBY `live`. For simple two-requester contracts only, we also verify using independent full state graphs and counterexample replay with inputs. The method reference is [Schuppan and Biere's paper](https://fmv.jku.at/papers/SchuppanBiere-STTT-5-2-3-2004.pdf), and the automatic mutation classification is [MCY methodology](https://yosyshq.readthedocs.io/projects/mcy/en/latest/methodology.html).

The implementation commit is `2b3a309e472e8d90aca6d55b317aaf62e803b74c`. A new full environment was prepared on macOS arm64, and 9 preparation checks and 33 environment diagnostic checks succeeded. In addition to native Icarus 14 series, Verilator 5.052, OpenSTA 3.1.0, LLVM, official UVM 2020.3.2, the fixed version of YoWASP, and Z3, the OSS CAD Suite mentioned above is explicitly used.

The final local verification is as follows. The output base path is `artifacts/advanced-verification-20261101/`.

- `selftests-reviewed/`: All 116 groups and 919 tests succeeded, with no skips. It includes 97 tests in tools and 3 new examples, totaling 15 tests.
- `docs-final/`: Inspected 197 documents, 671 tables, 180 Mermaid diagrams, 170 terms, and 76 FAQs, all successful. Separated explanation reviews from syntax checks, executing them after appending the final record.
- `nightly/`: Executed all 117 registered items from 95 root jobs, all successful. Includes all 12 formal examples, 23 configurations, 175 tasks, STA, common lint, and the default nightly plan for all examples. Cross-checking of scheduled/completed status, JUnit, current source, external UVM, and OSS CAD Suite at execution completion was also successful.
- `audit/`: Audited saved results even in historical reports using the same execution manifest, all successful. We excluded early development outputs and older results for which an input change had been detected during execution.
- `affected-focused/`: Added comments to the instruction set simulator runner to not change behavior in a separate working tree created from implementation commits. The five-root job, including the dependent test cases and lint, was selected; the new execution and audit of the five jobs succeeded, and `hardware_verified: true` was reached. This is the plan excluding parent-child duplicates of lint from the six items on the ledger.

The nightly run of the unordered-response UVM succeeded with seeds 17, 18, and 19. For each seed, the independent UVM and Python ledgers agree on 52 accepted requests, 48 completions, 4 cancellations, a peak of 4 outstanding requests, 36 overtakes, 48 ID reuses, and 0 requests left outstanding. The eight goals in the actual SVA coverage database, four faulty implementations, and the controls with the acceptance monitor or scoreboard disconnected all matched their expected outcomes.

The nightly run of MCY completed three evaluations for each of the 96 candidates, resulting in 29 equivalent, 67 non-equivalent, 0 contradictions, and 0 incomplete. Detection of non-equivalent candidates was 31/67 with weak tests and 67/67 with enhanced tests. The comparison covers pending and irq. The unspecified debug output is outside its scope. The control case that does not convert compiler absence detection into success also succeeded. The 96 unbounded equivalence proofs here are not added to the 175 tasks for proof-only cases.

The fairness-constrained PDR proof for eventual completion without a deadline agreed with the independent graph check for the unmodified circuit. Starvation and request disappearance with no fairness and fixed priority detected counterexamples of the planned assertions, reproducing prefixes of 3/3/4 steps and cycles of 1/2/1 steps from the inputs, respectively. In the two counterexample cycles requiring fairness, opportunities for enable also exist. Coverage for acceptance, completion, and 16-cycle stop was also reached. Coverage at depth 32 and proofs without a deadline are kept separate.

The common lint ran on 102 RTL files, 103 modules, and 261 configurations. The three added configurations have zero warnings. The existing 487 items (439 unresolved, 48 limited exclusions) remain unchanged, and success with no differences is not treated as zero warnings.

The overall concurrency limit was two. Timeouts were 10,800 seconds per job, 60 per general command, 1,800 per formal task, 7,200 per child, and 600 per build. Limits, depth, and assumptions for each task are also recorded individually. The eight existing explanatory tasks in the methodology document are not included in this re-execution.

Each README records the applicable limits, including formal assumptions such as fairness, an initial reset, two-state signals and a single clock. The UVM example uses four IDs and does not check token wraparound. Detection rates apply only to the finite generated candidates, and change-based selection covers only dependencies in the reviewed ledger. If a common input or dependency change is unrecognized, select all examples. For a documentation-only change selecting zero circuits, do not report that the circuits were verified. The nightly run of all cases every evening is also maintained.

In Ubuntu 24.04, all [Quality](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41274375426), [Affected verification](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41274375359), and [Nightly verification](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41274396211) for the implementation commit succeeded. Affected was reverted to smoke for all 95 jobs due to changes in common tools, and new execution and audit of the 95 jobs confirmed `hardware_verified: true`. Nightly also completed all self-tests, nightly runs for every example, all formal checks, the archived-result audit, and evidence storage.

Changes after this confirmation are documentation only. Corrected the old "not introduced" description for automated mutation, and supplemented to proceed to new execution examples from UVM learning order, verification area inspection, and change impact selection. Records distinguish between circuit/tool implementation versions and the final update of the document.

<a id="evidence-review-20261101"></a>

## Overall review: fixed version UVM, execution records, and termination processing (2026-11-01)

Start with `bfb89fcb85e7fcc8c0ee44dafdfc4777224cd9e3`. Inspected circuit examples, common runners, diff selection, CI, and documents, and fixed the following issues regarding result adoption and display.

- Only cross-checking UVM logs against the actual hashes, and accepting that logs are also updated to match modified libraries. The preflight, completion, and historical audits now include a three-way comparison against the pinned ledger, a check of the complete source-file set, and checks of LICENSE and NOTICE. The plan also includes the hash of the fixed ledger itself.
- In differential execution, `hardware_verified` remained true even after detecting input changes after normal completion. In case of failure in input cross-checking at exit, revert to false.
- Differential execution counted failed lines that had not started as executed. We record `started` for every root job. Missing dependencies count as zero starts, while a job that fails, times out, or is interrupted after launch counts as started. Even during interruption, collect and retain executed results.
- Added the `oss-source.json` record to the input hash of the history report.
- Fixed a conflict on macOS where signals sent to terminated processes caused permission errors. Proceed only after confirming that no process-group members remain alive. Report actual permission errors and failures to determine process state as failures of the termination procedure. Use the same processing for individual examples and the overall runner.

The 97 tools tests before the fix succeeded. Additional reproduction tests exposed four problems: a record could remain internally consistent with modified UVM sources, a partial record could be accepted, totals could include jobs never started, and an input changed after verification could still be marked verified. We also confirmed that the plan omitted the pinned ledger hash. The 109 tools tests after the fix are succeeding.

In a separate repository for tests using real processes, selected child execution and history auditing succeeded, and confirmed that adding an unselected shared input during the process causes the final judgment to fail and revert to `hardware_verified: false`. The number of launches remains one. This is a runner integration test, with separate aggregation from DUT functional verification.

In the first full nightly run, 94 out of 95 jobs succeeded, and the timeout test in the history report example detected the aforementioned termination processing race condition. All 20 child processes that terminated quickly reproduced the issue where signals to already-terminated process groups resulted in permission errors; in the final implementation, all 20 completed post-processing successfully. The output from the failed initial run was saved but not adopted as the final result. After fixing the common processing, all 95 jobs were re-executed to the new output destination, and all succeeded.

The fix for result consistency is `0ab1f5ee6caa47ee039bff7d5f3fc5ce43627bb2`, and the fix for termination processing is `5c47f46784a61664d682f11425f14609068b408c`. The related 114 tools tests, the 16 IRQ/common runner tests, and all 6 determinations in the history report example succeeded. The circuit RTL, verification conditions, and search depths were preserved.

The final version was confirmed on macOS arm64 with Python 3.13.15. The output base path is `artifacts/review-followup-20261101/`.

- `nightly-final/`: All 117 registered items were executed from 95 root jobs, and all succeeded. All 95 items are started and completed, and JUnit, input hash, fixed UVM, and OSS CAD Suite end-of-run cross-checking also succeeded. This includes all 12 formal examples, 23 configurations, and 175 tasks, together with STA and lint. Another 8 tasks extracted from explanatory code are not included in this re-execution.
- `selftests-final/`: All 116 groups and 938 tests succeeded. There are no failures or skips, and it also includes 114 tools and additional tests from the common runner.
- `environment-final/`: The 33 checks in the full environment succeeded. Used the same fixed tool, official UVM, and Python environment as the previous section; did not re-download.
- `audit-final/`: Audited the saved results of storing the same manifest as a plan and confirmed that all 95 jobs can be adopted. Include OSS CAD Suite records in the input hash.
- `docs-final/`: Targeted 197 documents, 671 tables, 180 Mermaid diagrams, 170 terms, and 76 FAQs; 382 checks across all documents succeeded. Distinguish between document structure/syntax checks and review of explanatory content.

The common lint matched the ledger with 102 RTL files, 103 modules, and 261 configurations. The 487 findings were unchanged, with 439 open and 48 narrowly scoped exclusions. The report still records `clean: false`. This review is not recorded as a record that all existing lint warnings have been resolved.

The overall execution limits are 2 parallel jobs, root job 10,800 seconds, general command 60 seconds, formal 1,800 seconds, child 7,200 seconds, and build 600 seconds. The number of tests, seeds, configurations, and search depths were retained, as were each example’s assumptions and model scope. MCY's 96 candidates consist of 29 equivalent, 67 non-equivalent, and 0 incomplete; the enhanced tests detected all 67 non-equivalent cases, consistent with the results of the previous section. MCY's equivalence evaluation has not been aggregated into the 175 tasks for proof-only cases.

We retained the initial failure in `nightly/`, the final short-lived-process reproduction in `cleanup-probe-final.json`, the input-change integration test in `selection-drift-result.json`, and the result showing zero launches when dependencies were missing before execution in `preflight-result.json`.

On Ubuntu 24.04, [Quality](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41283871865) and [Affected verification](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41283871907) for the commit fixing the termination process succeeded. The latter selected all 95 jobs from changes to common inputs, completed new execution, audit, and input cross-checking of all 95 smoke jobs, resulting in `hardware_verified: true`. Local nightly and Linux smoke test suites are recorded with separate execution scopes. Changes after this verification affect only the README and this record.

<a id="image-soc-20261101"></a>

## Addition of image processing domain and ROM-boot SoC (2026-11-01)

Start with `d32004fe37b93cb6495844228defb4c82e4c2c6a`. Per user request, an image processing IP with line memory is included as an independent domain, and a small SoC connecting the same RTL to CPU, ROM, RAM, AHB-Lite, APB, and AXI4 is added.

- `local-image-sobel`: Verify two-line history, zero-padded 3x3 Sobel, absolute value sum of signed components with saturation to 8 bits, wait, continuous frames, and reset. Compare all pixels using an independent model that directly references the image array. Reuse existing `conv_window`; the same circuit is unchanged.
- `local-image-soc`: Reuse the existing RV32I core and decoder, execute ROM boot, CPU-based RAM initialization, APB configuration, AXI4 DMA, IRQ after final B response, handler and MRET, and CPU-based verification of all pixels. Added the adapter, fabric, DMA, memory model, ROM program, and combination checker. Did not modify the existing CPU RTL.

Sobel has 2 configurations, 3 requirements, and 12 observation targets; SoC has 2 configurations, 5 requirements, and 27 observation targets. Each example includes four deliberately faulty implementations and requires detection under the specified check label. The SoC checks also cover RRESP and BRESP errors, misalignment, out-of-range and overlapping input/output addresses, writes to ROM, configuration changes and repeated start requests while busy, and global reset during reads or writes. Do not unconditionally add observation or mutation hits from error tests to normal results.

Did not add a dedicated RISC-V compiler or Python package; use the existing RV32I assembler, Python, and Icarus Verilog. For each case, pin the input image, expected image, and ROM contents by hash. Save the VCD, instruction-retirement log, RAM readback, and counts of completions, IRQs, and CPU comparisons. Using an independent image model and Python, all RAM words are also cross-checked.

With `artifacts/image-soc-20261101/registered-reviewed/`, two additional nightly runs from the integrated runner were executed and succeeded. There are 22 JUnit tests for Sobel and 32 for the SoC. All 952 tests in the 118 groups under `selftests-all/` also passed, including 14 self-tests for the two new examples. There are no failures or skips.

Six RTL files, six modules, and 17 configurations were added to the common lint. In total, there are 108 RTL files, 109 modules, and 278 configurations. The 17 new configurations have zero warnings; the existing 487 (439 unresolved, 48 limited exclusions) show no change. The center of Sobel coefficient 0 and unused padding in the input slot explicitly indicate intent as a local unused signal. New warnings are not exempted in the ledger to pass.

Added the 'Image Processing' field guide and verification procedures, unit and SoC READMEs, six image processing terms in the glossary, and four FAQ items. The conventional `local-soc-regression` also explicitly states that it is an aggregation of individual examples.

Instruction fetch for this SoC is directly connected to ROM, and CPU data accesses are aligned LW/SW. AXI4 is a limited model with 1 to 4 beat INCR, one per direction, single clock, and no cache. The line memory is a shift array and the RAM is a digital behavioral model. We did not verify SRAM or FPGA resource inference or physical characteristics. The observation goals are measured in testbench logs. They do not constitute a native covergroup database, code coverage, or a formal proof for the entire SoC. The number of SoCs has not been added to tasks for ISS comparison of existing CPUs or proof-only cases.

The implementation commit is `1fb9f205509fefd85df3c8e0075a1fb53973ae41`. On macOS arm64 with Python 3.13.15, the same pre-prepared fixed tools as in the previous section were used. In `artifacts/image-soc-20261101/nightly-all/`, the nightly run for all 119 registered items and 97 root jobs succeeded, including all 12 formal examples, 23 configurations, 175 tasks, STA, and lint. In `audit-all/`, the saved results were re-audited, and it was confirmed that all 97 jobs can be adopted.

The execution limits are 2 parallel, 10,800 seconds for root jobs, 60 seconds for general commands, 1,800 seconds for formal, 7,200 seconds for child processes, and 600 seconds for builds. We kept the existing examples' input counts, configurations, number of seeds, search depths, and assumptions unchanged. Another 8 tasks extracted from explanatory code have not been included in this execution.

In `cross-simulator/`, the representative configuration was confirmed even with timing-aware simulation using Verilator 5.052. The 10 planned normal SoC cases under `w7h5-wait2`, its early-IRQ mutation, and the five normal Sobel cases under `w7h5` gave 16 runs in total. All matched the expected verdicts recorded with Icarus. RAM reads and completion counts are also cross-checked using the same rules. The Icarus four-state checks remain part of verification alongside Verilator's two-state runs.

The commit that added `.hex` inputs, expected images, ROM, and RAM reads for w7h5-wait2 to the CI save targets is `a86957cead8b26843ad16ffa4435365e2e08cb86`. The save patterns for Quality, Affected, and Nightly were cross-checked against fixtures of the actual directory structure. `ci-hex-preservation.json` records that, after the fix, the four files previously omitted were included along with the retirement log. This change did not alter the inputs for the RTL, verification code, or local execution.

In `docs-final/`, all 388 checks passed across 200 documents, 684 tables, 183 Mermaid diagrams, 176 glossary entries, and 80 FAQ questions. We distinguish mechanical inspection of the figure's syntax and document structure from review of the explanatory content.

In Ubuntu 24.04, [Quality](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41293295066) and [Affected verification](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41293295016) for commits including artifact save settings succeeded. From the common input changes, we selected 97 smoke jobs out of all 97 jobs, completed new execution, audit, and input cross-checking for the 97 jobs, and achieved `hardware_verified: true`. We distinguish all nightly cases on macOS from all smoke cases on Linux.

We also obtained the ZIP of the actually saved CI artifact `affected-41293295016-1` (artifact ID `13079255562`). Across the two image-processing examples, we checked the list and results of 38 cases (22 normal and 16 mutation cases), verified 100 generated-input hashes, and recomputed every expected image from the saved images. For the SoC normal cases, we also re-cross-checked the counts of RAM read-back, retirement logs, CPU comparison, IRQ, and reset, and succeeded. We verify that input, ROM, and RAM read-back are included in the save targets not only by pattern confirmation but also by checking the actually uploaded files. The result is `ci-image-evidence/summary.json`, and the source and ZIP hashes are `ci-artifact.json`.

Changes after this confirmation are limited to the README, this record, and documents describing CI storage contents.

<a id="network-20261101"></a>
## 2026-11-01 Network packet processing domain and CPU-equipped NIC

Based on user requests, we created domain guides and verification procedures linking existing CRC, Stream, packet switch, credit, retransmission, and DMA. We added Ethernet FCS, ARP, IPv4/UDP echo IP, and a network SoC where a real CPU assembles responses. We did not incorporate external circuit sources; instead, we reused existing CPU, bus, and memory for implementation.

The coverage scope for new examples is minimum 64, maximum 96/128 bytes, ARP requests, and IPv4/UDP with a fixed 20-byte header. The scope excludes the PHY, normal MTUs, IPv4 options and fragments, IPv6, TCP, VLANs, physical connections, and post-synthesis performance. RX has no ready signal, and capacity overflow or size exceedance discards all frames. The SoC with CPU uses a single clock, no cache, and AXI4 is configured with 1-beat INCR and one request per direction.

The standalone IP has four requirements and 23 observation goals. The SoC has four requirements and 14 goals. Each configuration counts observations from passing positive cases only. Cross-check the total reply bytes, discards, completion counts, held items, DMA responses, CPU retired instruction sequences, and RAM read-backs after generation. Separate IRQ deassertion from buffer return; RX completes after the final B response, and TX completes after acceptance of the final link byte. For each example, the four intentional implementation errors count as detected only when the designated label appears.

The overall registry contains 121 items and 99 root jobs; the common lint covers 113 RTL files, 114 modules, and 293 configurations. The 15 new configurations this time require zero warnings, and the classification, exclusion, and diagnosis of the existing 487 items remain unchanged. For the standalone IP, JUnit schedules 26 smoke cases and 30 nightly cases. For the SoC, it schedules 34 smoke cases and 38 nightly cases. The existing formal plan, assumptions, seeds, and input counts were retained in full.

The implementation commit is `2bdb6f371bf80c00c94f0cb7e0df85475db3ad88`. Execution evidence is saved to `artifacts/network-20261101/`. Failed executions during development are retained and distinguished from the final version's execution and source hash.

On macOS arm64 with Python 3.13.15, all 120 groups and 974 items of self-tests succeeded. `lint-final/` shows no differences across all 293 configurations, zero warnings for the 15 new configurations, and no increase or decrease in the 487 existing issues (439 unresolved, 48 limited exclusions). All 394 documentation checks in `docs-first/` passed across 203 documents, 697 tables, 186 Mermaid diagrams, 184 glossary terms, and 84 FAQs.

`cross-simulator/` used Verilator 5.052 with timing enabled. All 28 cases matched the Icarus verdicts: 11 for standalone IP with 128 bytes and 17 for the SoC with 128 bytes and WAIT=2. There were 20 positive cases and 8 mutation cases. The positive runs checked completion counts, and the SoC run also checked RAM readback. Verilator's two-valued execution is not used as a substitute for Icarus's four-valued check.

`nightly-all/`'s nightly of all 121 registered items and 99 root jobs succeeded, and in the audit of `audit-all/`'s saved results, all 99 jobs were adopted. This includes all 12 formal examples, 23 configurations, and 175 tasks, together with STA and lint. Using the same prepared, pinned tools as the preceding full check, we limited execution to two parallel jobs. The timeouts were 10,800 seconds for a top-level job, 60 for a general command, 1,800 for a formal task, 7,200 for a child, and 600 for a build. Equivalence proofs for each candidate of MCY and another 8 tasks extracted from explanatory code were not added to the 175 tasks.

The two new nightly examples passed 68 checks, including all 60 cases (44 normal and 16 mutation cases) and checks of per-configuration coverage, tools, and input hashes. The standalone IP is up to 96/128 bytes, and the SoC is 96 bytes with WAIT 0 and 128 bytes with WAIT 2. The 23 targets for the standalone IP and the 14 targets for the SoC have been achieved in all their respective configurations.

Hashes for Ubuntu 24.04 [Quality](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41300530707) and [Affected verification](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41300530705) also succeeded. Selected all 99 smoke jobs from common input changes, completed new execution and audit of the 99 jobs, and achieved `hardware_verified: true`. All macOS nightly cases and all Linux smoke cases are separate executions.

Obtained the ZIP of the actually uploaded `affected-41300530705-1` (artifact ID `13082209112`). For the two new examples we checked the list and results of 52 cases (36 normal and 16 mutation cases) and 290 generated-input hashes. We reconstructed the input frames, including link errors, from the stored RX drive sequence and recomputed every expected reply. The SoC ROM matches the current firmware generation results, and normal-case RAM reads, retirement logs, completion counts, and reset counts were also cross-checked and succeeded. The ZIP SHA-256 also matches the GitHub artifact digest. Results are `ci-network-evidence/summary.json`; sources and hashes are `ci-artifact.json`.

Post-verification changes are limited to the README, verification procedure and terminology expressions, and execution records. RTL, verification code, requirement catalog, configuration, and generation inputs have not been changed from the implementation commit.

<a id="aerospace-20261101"></a>
## 2026-11-01 Aerospace and high-reliability systems and TMR/FDIR

Based on user requests, added guidance for the aerospace and high-reliability systems domain, a TMR control register standalone, and an FDIR subsystem connecting ECC RAM, TMR limits, and a watchdog. Reuse existing SECDED and timer/watchdog; drive upper-level controllers and maintenance operations from the testbench. We did not import circuit sources from external IP.

TMR supports 8/16 bits, with 4 request and 11 observation targets. Verify single-system inversion, majority vote/mismatch/repair, write priority, post-update injection, and reset. Cases with two faulty channels producing the wrong majority decision or repair, and a three-channel common-cause fault that escapes detection, demonstrate the limits of the guarantee. Passing a limit case does not extend the documented fault-tolerance guarantee.

FDIR has two configurations: SECDED RAM of 4/8 words, watchdog values of 5/9, and mismatch persistence thresholds of 3/2, with 5 requests and 22 observation targets. The checks cover normal commit, continuation after a correctable fault, cancellation and output suppression on a fatal fault, simultaneous causes, IRQ set priority, sequence-number wraparound, maintenance repair, and recovery after configuration agreement and a scan of every word. The new memory arbitration injects faults into the codeword after a functional update and maintains new data from simultaneous writes. The fault model for the previous ECC memory example has not been changed.

The new two examples are digital teaching materials with a single clock and synchronous reset. The results do not establish a physical device's radiation sensitivity or event rate, its response to SET, SEL, SEFI, or TID, the physical implementation, aircraft certification, or ECSS compliance. Specifies the protection scope of the FDIR controller, majority voter, common clock, etc. Separates aerospace and space-related public documents and provides guidance to the 2023 engineering and product assurance document that replaced ECSS-Q-ST-60-02C.

The total registration comprises 123 items and 101 root jobs. The common lint covers 116 RTL files, 117 modules, and 302 configurations; the 9 new configurations require zero warnings, and the ledger of 487 existing items remains unchanged. The JUnit plan covers TMR 14/18 cases and FDIR 44/48 cases (smoke/nightly). These results record procedural functional coverage. Native covergroup databases, code coverage, and formal proofs of the new circuits are separate.

The initial implementation is `aec363e48df62eb24d614dde8356e293783ba520`. During review, 260 was mixed into the data generation for an 8-word configuration, and an oversight was found due to truncation during 8-bit comparison. `af6dd08eaa2ab0e380a411cd852f4fbfd3aaba30` changed the data to explicit eight-bit values and added range checks for inputs and expected values in both the model and testbench. We also added a regression test that rejects out-of-range inputs. The DUT RTL was not modified.

Execution evidence is saved to `artifacts/aerospace-20261101/`. Retains failures during development and executions prior to fixes, distinguishing them from the final version's source and generated input hashes. On macOS arm64 with Python 3.13.15, all 122 groups and 998 items of the post-fix self-tests succeeded. `lint-all/` shows no differences across all 302 configurations, the 9 new configurations have zero warnings, and the existing 487 items (439 unresolved, 48 limited exclusions) show no increase or decrease.

`cross-final/` with timing-enabled execution in Verilator 5.052 yielded the same verdicts as Icarus for 7 cases of TMR 16-bit configurations, 22 cases of FDIR 8-word configurations, totaling 29 cases. Among 21 correct implementations and 8 mutation cases, the completion count of correct implementations is also cross-checked. We do not use 2-value execution as a substitute for Icarus's 4-value comparison.

Both [Quality](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41309469225) and [Affected verification](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41309469218) passed for the corrected version on Ubuntu 24.04. We ran and audited three fresh jobs for TMR, FDIR, and shared lint, yielding `hardware_verified: true` for the selected scope. The pre-fix full CI was canceled by the new push, and its completed results were not adopted. This is distinguished from the result of running all 101 jobs on Linux.

We retrieved the ZIP for the stored artifact `affected-41309469218-1` (artifact ID `13085240426`) and checked 50 cases for the two new examples (34 correct-implementation cases and 16 mutation cases), along with 100 generated-input hashes. We used the current generator and independent model to recompute every saved stimulus sequence and expected state. We also rechecked completion, cancellation, and reset counts and confirmed that each mutation produced its specified detection label. The ZIP SHA-256 also matches the GitHub artifact digest. The result is `ci-reliability-evidence/summary.json`, and the source is `ci-artifact.json`.

In `nightly-all/`, all 123 registered items and 101 root jobs succeeded, and in the `audit-all/` save result audit, all 101 jobs were accepted. The TMR and FDIR results match the source hashes after the scope correction. Includes all 12 formal examples, 23 configurations, and 175 tasks, including STA and lint. These counts describe a plan that reran existing formal-only examples. They do not count newly proved circuits. The equivalence proofs performed by MCY per candidate and the other 8 tasks extracted from explanatory code are not added to the 175.

Using the same pre-prepared fixed tools as last time, limits were set to 2 parallel, 10,800 seconds for root jobs, 60 seconds for general commands, 1,800 seconds for formal, 7,200 seconds for children, and 600 seconds for builds. The number of input items, seed count, search depth, and assumptions for existing examples have not been reduced. The two new examples total 58 nightly cases: 42 with correct implementations and 16 with mutants. Including per-configuration coverage, tool, and input-hash checks gives 66 verdicts. Each configuration met all 11 TMR or all 22 FDIR goals, as applicable.

The final document inspection succeeded with 401 checks targeting 206 documents, 710 tables, 190 Mermaid diagrams, 195 terminology items, and 88 FAQ questions. Subsequent changes to record the results of the fix verification were limited to the README, verification procedures, and execution records; the RTL, verification code, requirements, configuration, and generated inputs were not modified from the fix commit.

<a id="robotics-20261101"></a>
## 2026-11-01 Robotics, motion control, and single-axis closed loop

Based on additional user requests, domain guides, standalone examples of complementary PWM and a quadrature encoder with a filter, and a single-axis closed-loop control subsystem using fixed-point PI were added. The upper-level target value and operation are provided in the TB, and the normalized motor model in the TB is updated from the actual DUT's PWM output to return A/B. We did not import external production RTL.

Motion I/O has 4 requirements and 15 observation targets; the closed loop has 5 requirements and 22 observation targets. Two configurations are fixed: PWM period 16/24, blanking 2/3, input filter 2/3, control period 64/96, and computation latency 3/5. Verify PI rounding, saturation, anti-windup, comparison of all states, tracking window, load, stop/timeout/progress, wraparound, cancellation, and explicit restart. If the origin and ARM are simultaneous, use the new origin as the speed reference and ignore origin writes during operation. Return the old shadow command to neutral before resuming.

This is instructional material for single-clock synchronous-reset RTL and a simple plant model. The discrete-time equations use normalized Q12 position and velocity. They do not evaluate a motor in physical units or establish braking or safety performance on hardware. The stated scope distinguishes these checks from CDC and electrical characterization, native covergroup databases, code coverage, and formal proofs of new circuits.

There are 125 total registrations and 103 root jobs. Common lint covers 120 RTL files, 121 modules, and 314 configurations; the 12 new configurations require zero warnings, and the ledger of 487 existing items has not been changed. The JUnit plan schedules 26 smoke and 30 nightly cases for I/O, and 42 smoke and 46 nightly cases for the closed loop. The two examples count their five and four mutation types as detected only at the specified comparison labels. Mutation runs do not contribute to normal coverage.

Execution traces were saved to `artifacts/robotics-20261101/`. Failures during development are retained and distinguished from the final version's source and generated input hashes. The implementation commit is `63aa4094ee44233d8b0e814632faf13269b6aa34`.

On macOS arm64 with Python 3.13.15, all 124 groups and 1,023 cases of self-tests succeeded. `lint-all/` shows no differences across all 314 configurations, the 12 new configurations have 0 warnings, and the existing 487 cases (439 unresolved, 48 limited exclusions) show no increase or decrease. The two standalone nightly examples passed 30 JUnit checks for I/O and 46 for closed-loop control. We verified completion, designated labels, and observed coverage goals for all 68 cases (50 normal and 18 mutation cases).

`nightly-all/` succeeded with 125 registered items and 103 root jobs, and `audit-all/` was able to adopt all 103 jobs of the saved results. This also includes all 12 existing formal examples, 23 configurations, and 175 tasks, as well as STA and lint. The plan reran the existing proof-only examples. The count does not represent new formal proofs for the added circuits. The total of 175 excludes equivalence proofs for individual MCY candidates and eight separate tasks extracted from the illustrative code. We used the same prepared, pinned tools as before. Limits were two concurrent jobs, 10,800 seconds per root job, 60 seconds per general command, 1,800 seconds for formal tasks, 7,200 seconds per child, and 600 seconds per build.

In `cross-final/`, we also ran the larger configuration of each example with Verilator. All 34 cases (25 positive and nine mutated) passed their expected cycle-by-cycle comparisons, count checks, and required detection-label checks. I/O includes carrier, filter, and blank timing; the closed loop includes the Plant running with actual PWM and a tracking window. This is distinct from the results of executing all configurations and all seeds on multiple simulators.

On Ubuntu 24.04, [Quality](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41315550099) and [Affected verification](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41315550143) succeeded against the implementation. Selected smoke from all 103 jobs following common registration and configuration changes, executed and audited all 103 jobs, and confirmed `hardware_verified: true` and completion of saving. Record macOS nightly and Linux smoke separately.

Obtained the ZIP of the actual saved artifact `affected-41315550143-1` (artifact ID `13088403206`) and cross-checked the 60 cases of the two new examples (42 normal, 18 mutated) and the 120 generated input hashes. We used the current generator and independent model to recompute all stimulus sequences, expected states, and completion counts. The planned case list, mutation detections with their assigned labels, and VCD waveforms also checked out. The ZIP SHA-256 also matches the GitHub artifact digest. Results are `ci-motion-evidence/summary.json`; sources and hashes are `ci-artifact.json`.

Final document inspection succeeded with 408 judgments targeting 209 documents, 722 tables, 194 Mermaid diagrams, 205 terminology items, and 92 FAQ questions. The additional 4 diagrams were drawn locally, and characters, connections, and horizontal overflow were confirmed. The closed-loop connection diagram was corrected to a readable vertical layout, and abnormal holding by estop during stop was added to the state diagram. Adjustment of execution records and diagrams was done only in the document; RTL, verification code, requirements, configuration, and generated inputs were not changed from the implementation commit.

<a id="final-review-20261102"></a>
## 2026-11-02 Overall final review and input cross-checking of self-tests

Start with `21c926f9ffaa30b36ca8aafde3fdcaa67da037f6`. We reviewed the registry, dependencies, and rules for accepting results, along with the recently added circuits, their independent models, and the paths from the README to the documentation.

The self-test once hashed only the test code and shared execution logic. We fixed it so it can detect changes to the reference model, RTL, or requirements data while a test is running. For all five change, addition, and deletion cases, we reproduced the pre-fix behavior that incorrectly accepted the result as successful. After the fix, fixed the hashes and list of all inputs managed by Git and not ignored during addition, and rejects all five conditions with a non-zero exit code. Also tests that specified output destinations and generated items ignored in Git are not included in the input list, preventing normal runs from being incorrectly marked as failed. Even when running only the tool, this input scope is maintained to read the example implementation and documentation.

The related self-tests (21 items) succeeded. The FAQ now points to the central results summary. The verification-scope checklist adds eight examples in image processing, networking, aerospace, and robotics and describes where each applies. Did not modify the RTL, requirements, configuration, or lint ledger.

Saved the evidence to `artifacts/final-review-20261102/`, which is outside Git management. `selftest-drift-before.json` and `selftest-drift-final.json` contain the reproduction results before and after the fix; `quality-tools-final.log` contains the results of related tests. The fix commit is `93135ec09b41722fa0c27eac1ddcb82fdbb0b46e`. On macOS arm64 with Python 3.13.15, all 124 groups and 1,026 items in `selftests-all/`, and the 408 judgments across 209 documents, 723 tables, 194 Mermaid diagrams, 205 terminology items, and 92 FAQ questions in `docs-first/` succeeded.

`nightly-all/` passed for all 125 registered entries across 103 root jobs. `audit-all/` also confirmed that the saved results for all 103 jobs matched the current inputs. Includes all 12 existing formal examples, 23 configurations, 175 tasks, STA, UVM, and lint. The total of 175 excludes equivalence proofs for individual MCY candidates and eight separate tasks extracted from the illustrative code. The shared lint results were unchanged across all 314 configurations. The 487 known findings still comprise 439 open items and 48 narrowly scoped exclusions. There are no width or latch warnings; undriven warnings belong to Black boxes used in connectivity formal verification. The run conditions and timeouts match those used for the full check in the preceding section.

Both [Quality](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41322627618) and [Affected verification](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41322627617) passed for the corrected version on Ubuntu 24.04. Smoke tests for all 103 jobs were newly executed and audited, and `hardware_verified: true` and completion of saving were confirmed. Saved artifact `affected-41322627617-1` (artifact ID `13091665587`) was retrieved, and cross-checking was performed on the list, pass/fail status, and audit of 103 jobs, 1,481 hashes for 607 sources in the repository, and lint results for all 314 configurations. The ZIP's SHA-256 also matches the GitHub artifact digest. Aggregation is `ci-campaign-evidence.json`, and the source is `ci-campaign-artifact.json`. The ZIP check did not revalidate external tools or intermediate files excluded from the transfer.

Confirmed success of 117 tests in the Quality preservation artifact `documents-41322627618-1` (artifact ID `13089637784`) and the 1,004 repository inputs recorded by the self-test. All hashes match the content of the fix commit, including model, RTL, requirements, and README. Saved ZIP digest verification and re-verification of input hashes to `ci-selftest-evidence.json`.

Existing random-verification examples cover Python-generated operation sequences and execution of `rand`, `constraint`, and `randomize()` in SystemVerilog/UVM. Added direct links to the purpose and learning items in the README, and distinguished executable materials at the beginning of the manual from the unimplemented plan examples in Section 9. The UVM examples succeeded in all 21 judgments in this nightly run, verifying 100 operations × 3 seeds for each configuration with 0/2 waits, reproduction in different processes with the same seed, 24 native bins, and generation failure/collection invalidation. The campaign also uses 12 directed operations. Reaching every bin therefore cannot be attributed to random stimulus alone.

Save the confirmation results of the final document and all self-tests including that document as input to `docs-final/` and `selftests-final/`, respectively. Subsequent changes are limited to the document; no modifications were made to the RTL, model, requirements, configuration, or verification infrastructure implementation via fix commits.

<a id="final-review-followup-20261102"></a>
## Cross-check the version of the document at the time of reading and recording during the 2026-11-02 document inspection.

Start with `b26d7c1bcd683b1834e0dc0cd37da79b9c312c1f`. Reproduced the issue where, if the document is resaved immediately after parsing and before manifest creation, the inspection result with old content succeeds with the hash of the new content. Before the fix, a version containing a broken link could still be accepted as a successful result.

We changed the check to compute SHA-256 from the document bytes actually read and compare the digest with the recorded input hash. Reject changes after parsing and before recording with `source-freshness`, and retain the version of the `document_read_sha256` in `documentation-check.json` as the parsing target. Confirmed that the hash of the original byte sequence matches even for CRLF documents. The 23 related tests succeeded, and the exit code of the reproduction example changed from 0 to 1. The RTL, model, requirements, configuration, and lint register were unchanged.

Saved the evidence to `artifacts/final-review-followup-20261102/`, which is outside Git management. `document-drift-before.json` and `document-drift-after.json` record the reproduction results, including the hashes at read time and recording time, the change-detection verdict, and the exit code. `quality-tools.log` is the result of related tests. The fix commit is `0ea9aedc8d6f99e627608e4a8be2e36a5c7e748a`. On macOS arm64 with Python 3.13.15, all 124 groups and 1,028 cases in `selftests-all/` passed, as did the 408 documentation checks in `docs-first/`. We also checked the recorded read hashes of all 209 documents against the files themselves. In `audit-carried/`, the plans, completions, JUnit results, generated inputs, sources, and external UVM/OSS records of all 103 nightly jobs from the previous section were re-cross-checked against the current inputs and succeeded. This is distinguished from the results of newly executed circuit nightlies.

Both [Quality](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41351097625) and [Affected verification](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41351097797) passed for the corrected version on Ubuntu 24.04. Smoke tests for all 103 jobs were newly executed and audited, and `hardware_verified: true` and completion of saving were confirmed. Saved artifact `affected-41351097797-1` (artifact ID `13102851449`) was retrieved, and cross-checking was performed on the list, pass/fail status, and audit of 103 jobs, 1,481 hashes for 607 sources in the repository, and lint results for all 314 configurations. The 487 known lint findings are unchanged. The ZIP's SHA-256 also matches the GitHub artifact digest. The subjects of re-matching are the saved job results and the repository source files. Aggregation is recorded in `ci-campaign-evidence.json`, and the acquisition source is recorded in `ci-campaign-artifact.json`.

In the stored Quality artifact `documents-41351097625-1` (artifact ID `13100673100`), we also verified that the hashes recorded when reading 209 documents matched both the manifest and the current files. 119 tests of the tool succeeded, and the hashes of the 1,004 repository input files recorded by the self-test also match. `ci-document-read-evidence.json` records the ZIP digest check and these additional comparisons. `ci-quality-artifact.json` identifies the download source.

The final document inspection is saved to `docs-final/`, and all self-tests including that document as input are saved to `selftests-final/`. After document updates, we re-audit the nightly saved results in `audit-final/`. All subsequent changes were documentation-only. The checker, tests, RTL, model, requirements, and configuration still match the fix commit.


<a id="vci-soclib-20261102"></a>
## VCI Bus and SoCLib CABA Model (2026-11-02)

Added a SystemC example using SoCLib's `VciRam`, `VciTargetFsm`, and `VciSignals` directly in `examples/local-vci-soclib/`. Checks 32/64-bit, two 256-byte RAM regions, contiguous 1/2/4 cells, partial writes, IDs, command/response holding, unassigned errors, and mid-operation resets. There is one accepted incomplete packet. The example does not verify an entire SoC with CPU and interconnect, synthesizable RTL, or conformance to the full VCI specification.

The source is [Official SoCLib SVN revision 2672](https://www.soclib.fr/svn/!svn/bc/2672/trunk/soclib/). Included the 36 required source files and `COPYING.lgpl` in `upstream/`. All covered files are licensed under LGPL-2.1-only and retain their original copyright and license notices. SHA-256 hashes of the original and included versions, and the change log, are in [upstream.json](examples/local-vci-soclib/upstream.json). `soclib_endian.h` is obtained from the standard URL of the same official SVN, and the acquisition source is recorded individually. Referenced [Official CABA rules](https://www.soclib.fr/trac/dev/wiki/WritingRules/Caba) and [Official VCI description](https://www.soclib.fr/trac/dev/wiki/VciProtocol) for model granularity and VCI rules.

The local modification changed the temporary variable in `VciRam::on_write` from `unsigned int` to the cell type `ram_t`. We fixed a 64-bit partial-write bug that discarded the upper 32 bits and recorded the date and reason for the change in the source. Reverting the changes in the distributed version reproduces the `VCI_DATA` counterexample. This distinguishes the original defect from the corrected version's behavior. No patches have been submitted upstream.

The course's unique Python byte-level model, SystemC driver/checker, runner, request, documentation, and tests are Apache-2.0 WITH LLVM-exception. External [SystemC 2.3.4](https://github.com/accellera-official/systemc/tree/5fc1469339775b54b1fcc2020ac744a58be5b50e) is Apache-2.0 and statically builds from a fixed commit to the output destination. The repository's root license does not replace the LGPL for the SoCLib code. Generated artifacts are not included in Git management.

The 23 nightly checks include 13 reachability goals per width, directed tests, 128 operations for each of three seeds, detection of ignored byte enables and a corrupted SRCID, and the counterexample for the original 64-bit implementation. Hashes of the SystemC runtime library and headers are also saved and cross-checked. The execution code is `85be465998fb48ae14f539be781eb75e6282c772`.

On macOS arm64, a new nightly run of all 104 jobs was performed, and evidence aggregation for the same current plan also passed. All 175 tasks in the 12 formal examples matched their expected outcomes, including ordinary proofs, reachability goals, and deliberate counterexamples. VCI passed 23 checks, including 14 normal tests and detection of five intentional fault cases. The 32- and 64-bit configurations each met 13 goals. All self-tests passed: 125 groups and 1,039 tests; the documentation passed: 211 documents, 727 tables, 196 figures, 212 terms, 95 FAQs, and 412 checks. All 314 Verilator lint targets passed. The classification of the 487 existing warnings was unchanged. The full environment diagnosis, including SystemC compilation and startup, also passed 35 checks.

In [Quality 41459926821](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41459926821), the documentation checks, 122 tool tests, and default smoke suite passed. We checked the stored ZIP digest, the hashes recorded when reading 211 documents, and the hashes of 1,051 repository input files against their actual contents. The local complete evidence is `artifacts/vci-soclib-20261102/`.


In [Affected verification 41459926818](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41459926818), we built a fresh native environment including SystemC from pinned sources on Ubuntu 24.04. The full environment diagnostics, smoke for all 104 jobs, and evidence aggregation passed. We verified the archived ZIP digest and checked 1,530 hash entries covering 651 source files. We verified the results of 19 VCI checks, 10 normal tests, detection of the intended faults in 5 tests, 13 targets per width, and the original 64-bit counterexample. Hash records for all 8 SystemC build stages, build conditions for C++17 and static linking, and 230 files such as actual libraries and headers are saved and confirmed to be included in the aggregation targets.

The final additions explain terminology, wait times, the Loader lifetime, and how verdicts are counted, and record the checks performed. The verification code for RTL, SystemC, and Python has not been changed from the executable code. We recorded the circuit-verification rerun separately from the subsequent documentation changes.


<a id="cpp-spice-20261103"></a>
## C++ reference model and SPICE coordination example (2026-11-03)

In `examples/local-cpp-reference/`, a verification example connecting the RTL of a 3-tap FIR and an independent C++ reference model was added. Handles two configurations: 8/12-bit with presentation latency 1/3, including rounding, saturation, acceptance, waiting, and reset. The model does not reproduce the clock; it updates based on accepted samples and checks scheduled presentation times using a separate queue. The model alone is cross-checked against Python rational arithmetic, and fault injection for four RTL types and one model type is evaluated per configuration.

`examples/local-spice-cosim/` is a new example that connects actual ngspice RC analysis and the Verilator-based hysteresis controller in a closed loop using C++. The two configurations pair an 8-bit ADC with a 100 µs time constant and a 10-bit ADC with a 200 µs time constant. Compare the accepted analysis points with the analytical solution for each interval, and check ADC, DAC, control, timing, and counts separately. Analog state continues during RTL reset. Injects errors in circuit constants, ADC, DAC, and RTL control, and confirms detection in the scheduled checks. The target consists of ideal R, C, and ideal converters; it does not verify real devices, PDKs, PVT, noise, or implementation timing.

ngspice is pinned to version 47 from [Official Git repository](https://git.code.sf.net/p/ngspice/ngspice), commit `a80f6e3e95d51534905b1f23410a951802666656`. Reproduced an abnormal termination caused by an uninitialized `ft_sim` reference via a call to the initialization suppression API according to the public header. [Compatibility patch](tools/patches/README.md) delays flag reflection until after `SIMinit` and adds suppression conditions to Unix user configuration reading. The patch and the hashes before and after application are recorded in [ngspice.json](tools/ngspice.json). We did not submit this work upstream.

We built ngspice and its libraries in the output directory and did not add them to Git. The compatible diff and fixes containing the original code are under Modified BSD (BSD-3-Clause), preserving [Copyright and terms of use](tools/patches/ngspice-47-LICENSE). Consult `COPYING` in the fetched upstream sources for the licenses that apply to individual external components. New RTL, C++ models, connections, Python runners, and documentation are Apache-2.0 WITH LLVM-exception.

Common processing is consolidated in `examples/local-native-common/`, saving generation inputs, actual circuits, compilation commands, waveforms, CSVs, numerical errors, and JUnit results. External libraries are re-cross-checked via snapshots of the entity, headers, version, and patch records. The build of ngspice uses a separate cache from existing native tools. Environment diagnostics also verify API initialization, suppression of user settings, and consistency with RC analytical solutions.


On macOS arm64, with the same RTL, C++, and Python as `e404754926475543addf2eb27db467caa1bbcc1c`, the aggregation of evidence for all 106 nightly jobs and the current plan passed. The C++ reference-model example passed 26 checks, including 12 normal tests and detection of all 10 deliberate fault cases. SPICE co-simulation passed 29 checks, including 14 normal tests and detection of all 10 deliberate fault cases. Each configuration met all its goals, 13 and 15 respectively. The maximum SPICE voltage error was about 4.64 µV. For 12 formal examples with 175 tasks, we also checked that proofs, cover goals, and intentional counterexamples produced their respective expected outcomes.

All self-tests passed: 128 groups and 1,051 tests. Thereafter, the remote main README table correction was retained and merged, and it was confirmed that there were no differences in the verification code and that the current document was inspected. The document passed: 217 documents, 734 tables, 201 figures, 222 terms, 100 FAQs, and 423 judgments. Lint passed 318 targets; the 4 new RTL targets had no warnings, and the classification of the 487 existing warnings was not changed. All 12 ngspice installation checks and all 37 full-environment diagnostics, including the real API check, passed.

In [Quality 41494224882](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41494224882), the document, tool 125 tests, and default smoke tests passed. The saved ZIP digest, the read hash of 217 documents, and the repository input of 1,079 files are cross-checked against the implementation commit contents. The complete local evidence is `artifacts/cpp-spice-20261103/`.

On Ubuntu 24.04 [Affected verification 41494224761](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/41494224761), all 106 jobs passed smoke tests, audits against the current plan, `hardware_verified: true`, and artifact saving. The C++ reference model has 22 checks, including eight normal tests and detection of ten fault cases. SPICE co-simulation has 25 checks, including ten normal tests and detection of ten fault cases. The configurations met their respective 13/15 goals. The maximum SPICE voltage error was approximately 4.57 µV. On Linux, ngspice's 9 build stages, 12 judgments, suppression of initialization settings, and actual RC analysis passed.

Retrieved saved artifact `affected-41494224761-1` (artifact ID `13168888127`) and confirmed that the ZIP SHA-256 matches the GitHub digest. For 667 source files in the repository, we plan, complete, and audit 1,558 hashes and 106 jobs, and re-cross-check 318 lint targets against 487 known warnings. In the two new examples, we checked the positive and fault-test case counts and expected labels, every goal, the CSV files, build records, and the actual SPICE circuits, numerical errors, and numbers of analysis points. Snapshots recording 8 external library files, specifications for fixed source and patches, and introduction diagnostics are also saved. Aggregation is in `ci-campaign-evidence.json`; the source and digest are in `ci-campaign-artifact.json`.

After appending to the final record, we perform document inspection and run 125 tool tests in `docs-final/` and `tool-selftests-final/`, cross-checking all 1,079 repository input files and the read version of the document. In `audit-final/`, we do not re-run all 106 local nightly jobs, but re-cross-check saved results against current inputs. Changes since the implementation commit are recorded only in this document; the RTL, reference model, connection parts, requirements, configuration, and verification infrastructure have not been changed.

<a id="automotive-20261103"></a>
## Addition in the automotive field (2026-11-03)

Start with `ea122314f94816c8b9e0e4232b9ec7703af32e0d`. I also confirmed success for Quality (41503432116) and Affected verification (41503432098) against the previous final record.

The new `local-e2e-guard` is a 48-bit proprietary protection format handling CRC-8/SAE-J1850, 16-bit Data ID, 8-bit number, and 16-bit value. It verifies two Data IDs, single-bit corruption at all 48-bit positions, ID, number, wraparound, wait, and reset/flush. The CRC is split between RTL bitwise operations and Python polynomial remainder. The checks exclude conformance to a CAN controller specification or a particular AUTOSAR E2E profile.

The new `local-automotive-ecu` actually connects this guard, handling window watchdog, normal command reflection deadline, range, fault and reflection conflict, cancellation, output inhibit, and separation of ack and recovery. Using two windows and deadline configurations, Python predicts deadlines using absolute time. It prohibits deadline extension due to invalid CRC, ID, or number, and distinguishes and retains early, delayed, deadline, range, and external faults.

Both examples run five faulty implementations in each configuration. A detection requires the expected check label and a nonzero exit status. The functional targets are 16/22 per configuration. Also cross-check the counts for normal comparison completion cycles, acceptance, check pass/discard, output acceptance/reflection, normal cancellation, and reset cancellation. Reuse the shared vector execution process, and save the generated input, expected value, source Hash, VCD/CSV, build/run, and JUnit.

Update the registration table and dependencies, resulting in a total of 130 registered items and 108 root jobs. The common lint covers 124 RTL files, 125 modules, and 322 configurations; the four new configurations have no warnings, and the warning classification for the existing 318 configurations has not changed. We added README entry points by domain, a complete examples index, verification procedures, a checklist for omissions, ten glossary terms, and five FAQs. We also corrected outdated totals in the index.

The storage location for evidence is `artifacts/automotive-20261103/`, which is not managed by Git. The stop output is a training specification and does not claim compliance with real-vehicle braking/holding, independent clocks, actual failure rates, diagnostic coverage, ISO 26262 compliance, or ASIL achievement.

On macOS arm64, the E2E guard passed 24 smoke and 28 nightly checks. The small ECU passed 28 smoke and 32 nightly checks. There are 32 regular nightly tests and 20 planned fault-injection detections. We also checked all 16 and 22 goals in the respective configurations, the CSV column and row counts for every normal test, and the number of completed comparisons. `e2e-final/` and `ecu-final/` are evidence for nightly; `e2e-smoke-final/` and `ecu-smoke-final/` are evidence for the default smoke.

All 130 groups and 1,071 tests of the self-tests passed. The documents (220 documents, 743 tables, 205 Mermaid diagrams, 232 terms, 105 FAQs) and 430 judgments passed, and the common lint confirmed no differences between 322 configurations and the known 487 warnings. After all self-tests, only this record and the glossary descriptions were updated; the RTL, models, requirements, configurations, and verification code were not changed. Following the final additions, we use `docs-complete/` and `tools-complete/` to check the recorded inputs of the documentation checks and 125 tool tests against the revisions actually read.

The new execution of all 108 jobs in `nightly-all/` and the audit of saved results against the current plan and source in `audit-all/` passed. The scope also includes the existing formal, STA, and UVM examples and those using C++ reference models, SystemC, and SPICE. This is the overall nightly execution including the two automotive examples, and is not an aggregation carrying over previous results.

<a id="automotive-reliability-20261103"></a>
## Added explanations for automotive reliability, quality, and functional safety (2026-11-03).

Start with `334bd77856f0c6c81c0aaa421f7f6da05e7f93df`. [Automotive verification procedure](docs/method/automotive-verification.md#reasons-for-prioritizing-reliability-in-in-vehicle-systems) now discusses long service lives, operating environments, and the effects of faults. It distinguishes reliability, quality assurance, availability, and functional safety and explains the respective roles of RTL verification, implementation, component, environmental, and lifetime evaluations. We consulted the public summaries of ISO 26262-5 and ISO 16750-1 and semiconductor manufacturers' explanations of AEC-Q100. We did not reproduce the standards' text.

Updated the links from the README, the full list of examples, and the two automotive examples, and added 10 terms and 4 FAQs. The evaluation scope is explicit: the watchdog and end-to-end checks and their mutation detection rates do not establish physical fault rates, lifetime, or diagnostic coverage.

Changes are limited to the Markdown document; RTL, models, requirements, configurations, and verification code are unchanged. Evidence is saved to `artifacts/automotive-reliability-20261103/`, which is outside Git management. The document checks, tool self-tests, and archived results for all 108 nightly jobs in the preceding section were checked against the current inputs. The record distinguishes an actual circuit rerun from validation of a documentation change.

All 431 checks covering 220 documents, 745 tables, 206 Mermaid diagrams, 242 glossary terms, and 109 FAQ questions passed. All 125 tool tests also passed. All 108 jobs also passed the checks against their saved results. The document and tool inputs after appending the final record are re-confirmed in `docs-final/` and `tools-final/`.

<a id="upstream-dv-20261103"></a>
## Reference examples for Ibex DV, CVA6, and OpenTitan (2026-11-03)

Start with `ac7f01112f279445f327969e4473d73dbcb0593c`. Added reading examples for [Guide to the three environments](docs/method/open-source-dv-environments.md), [Ibex DV](examples/reference-ibex-dv/README.md), [CVA6](examples/reference-cva6-dv/README.md), and [OpenTitan](examples/reference-opentitan-dv/README.md). Describes the order for tracking plan, configuration, agent, RVFI, reference model, and comparison enablement conditions, along with correspondence from small-scale teaching materials. Explained separately source disclosure and tool conditions for each path, Verilator software execution and full UVM, and SV instruction generation and CPU RTL execution.

The actual reading targets obtained are `f4515520c0045bb8ef1e72d46ed82499a6ac5f18` from lowRISC/ibex, `742dc82a0c706e0a3bfb98b709fd3ee06d50d12a` from openhwfoundation/cva6, and `0f8469f729ce8e84993c9987f90af3589172c79d` from lowRISC/opentitan. Confirmed the migration of CVA6 from the old openhwgroup URL and fixed the obtained master branch. The migration target recommended by this version of the README was not executed as part of this check. Confirmed the specification of DVSim 1.52.0 in `pyproject.toml` of the fixed version of OpenTitan and the placement of another `util/testplantool/`.

As a manual exercise without commercial tools, we launched OpenTitan's testplantool with Python 3.13.15 on macOS arm64. We installed click 8.4.2, hjson 3.1.0, Mako 1.3.12, and MarkupSafe 3.0.3 into a dedicated venv, and cross-checked the SHA-256 of the acquired artifacts against the upstream `uv.lock`. We output CSVs from three testpoints: one top plan and two sub-plans, and cross-checked the names and selected fields for the two points V1 and DEV. We did not execute RTL, UVM, ISS, or the chip, and did not add the plan counts to the test pass count or coverage.

In the confirmation version, we reproduced a bug where `query --fields si_stage` also returned `stage`. The cause was a string passed directly to an API expecting a list. In a separate comparison copy, we split the string into a list and checked the output again. The original CLI’s SHA-256 is `10f93df5d698778e86f529ca34ddad34f7dc56c37852b744d2c716136fee51d6`. The patched version’s SHA-256 is `c25904043ed05275c458a52ddb1e471b7c5e6c1350f86490fb9794bdd0c07079`. We left the original Git checkout unchanged. The comparison copy retains the copyright notice and the Apache-2.0 LICENSE and NOTICE files. We did not submit the fix upstream or apply it there.

The evidence is stored in `artifacts/upstream-dv-20261103/`, outside Git version control. `exercise/summary.json` records seven CLI runs covering help, CSV, conditional queries, before/after behavior, selections containing spaces, and all fields. `readme-replay/summary.json` records five CLI runs extracted verbatim from the README's three shell blocks. Obtained the fixed version, verified 3 outputs, condition selection, bug reproduction, post-fix results, and hash consistency between the original and fixed versions.

Added links from README, full example list, environment preparation, and regression, plus 6 terminology items and 5 FAQ questions. Fixed duplicate chapter numbers in the glossary and added missing entry points for existing fields in the glossary and FAQ tables of contents. Only Markdown changed. No copy of the upstream sources or new HDL runner was added to Git. The 3 reference examples are not added to the 130 registered items or 108 root jobs; verification is performed via document inspection, tool self-testing, and auditing the saved results of all 108 jobs up to the previous section.

Cross-checked the clean acquisition of 3 fixed versions in `source-reference-audit.json` and the 30 Git objects indicated. All 436 documentation checks passed across 224 documents, 754 tables, 207 Mermaid diagrams, 248 glossary terms, and 114 FAQs. The tools also passed 125 self-tests. In `audit-carried/`, the archived results from all 108 existing nightly jobs passed the checks against the current plan and inputs. These records are separate from a fresh run of the circuit. Additional diagrams were drawn, and line breaks and connections were verified. After the final additions and figure adjustments, the documentation and tool checks at the same output location again recorded and compared the hashes of the inputs and the versions actually read.

<a id="random-search-20261103"></a>
## Deduplication of search runs, reproducibility, and regression of failure cases (2026-11-03)

Start with `a6ed57b30f70a75440b7b3ad0f3be121de8e50e9`. Added [Management explanation](docs/method/random-search-management.md) and [Exercises using existing examples](docs/method/random-search-management-walkthrough.md). It explains separating duplicates of seeds, generation conditions, inputs, behaviors, bin sets, and failure signatures; condition IDs and per-trial IDs; double submission in parallel; adaptive selection; preservation and reproduction of original failures; registration and termination conditions for fixed regressions; and retention of case collections.

We consulted Python's official documentation and the UVM seeding implementation and clarified that the same numeric seed alone is insufficient to reproduce a run. Distinguish between generator, constraints, configuration, tool, random source, saved input timestamp, environment response, initialization, faithful cycle replay, and high-level operation replay. Added README, random verification, continued execution, failure analysis, verification reduction, full example list and links from reduced examples, five terminology items, and five FAQ questions.

The evidence is stored in `artifacts/random-search-20261103/`, outside Git version control. We extracted the exercise's three shell blocks verbatim into `replay-walkthrough.sh` and ran them twice in separate processes and output directories, `replay-a/` and `replay-b/`, on macOS arm64 with Python 3.13.15 and Icarus Verilog 14.x. For FIFO, performed five trials per run, cross-checking two seed values, four generation conditions, and four inputs; all inputs, generation conditions, and hashes matched across both processes. Distinguish from RTL execution of FIFO and evaluation of statistical sequence independence.

For AXI4-Stream, performed nine RTL executions reducing from 25 operations to one operation per run, and two RTL executions providing saved fixed inputs to newly built normal RTL and three mutations. Both runs passed six reduction checks and two fixed-replay checks, confirming comparison and completion on the correct RTL and detection of the deliberate `AXIS_DATA` violation. The publication procedure execution consists of 22 RTL runs in total. Initial prototype verification is saved separately and is not included in this tally. The comparison uses the unmodified RTL and deliberately introduced faults. It does not record the discovery and repair of an unknown defect.

Changes are limited to Markdown; the input generator, RTL, checker, and registration table are unchanged. The exercise case collection is outside Git management, and automatic registration to the integrated nightly or distributed duplicate management for actual operation is not implemented. The 130 registered items and 108 root jobs are not added. Verification is performed through document inspection, tool self-testing, and auditing the saved results of all 108 existing nightly jobs, and the RTL newly executed in the exercise and the re-matching of existing results are recorded separately.

In `walkthrough-audit.json`, we verified that the published blocks matched the executed script. For both processes, we rechecked every input, generation condition, and hash, plus each run's six and two checks, JUnit, source hashes, and fresh-build results. The file SHA-256 of fixed inputs is `924d63bc08d0823337390493a3c512fa147c4cfa861c5946a1e5eaf75ccd9d35`. All 439 documentation checks passed across 226 documents, 763 tables, 208 Mermaid diagrams, 253 terms, and 119 FAQs. The tools also passed 125 tests. The audit of all 108 jobs of `audit-carried/` also passed, and drawing, line breaks, and connections of additional diagrams are being verified. Hashes from `docs-final/` and `tools-final/` also verify the document and tool inputs after the final additions.

<a id="regression-retention-20261103"></a>
## Retaining regression tests after a previous PASS (2026-11-03)

Start with `2959dcd36a357fd6eb2784d74269ac434599503b`. [Random search management](docs/method/random-search-management.md#do-not-use-past-pass-results-as-a-reason-for-permanent-exclusion) now states that a previous PASS alone is insufficient grounds to remove or permanently exclude a test. The guide gives separate conditions for temporary selection in a short regression, a change in execution frequency, temporary isolation of a flaky test, and consolidation or retirement after a specification change or replacement. We track each test's latest run, next scheduled run, maximum permitted interval without execution, and actual start and completion. Results from a rotation across different commits do not count as a full-suite pass on the final revision.

The guide also explains how to retain normal-operation boundary, contention, and recovery cases as rerunnable assets. When a specification is retired or a test is merged into a replacement, record the original ID, requirement, replacement, detection capability, and rationale. Large exploratory inputs and waveforms have separate retention periods from required regression assets. Reflect in the README, verification reduction and continuous regression, exercises with reduced examples and fixed inputs, one terminology item, and two FAQ questions.

The evidence is stored in `artifacts/regression-retention-20261103/`, outside Git version control. Changes are limited to Markdown descriptions; the RTL, generator, checker, registration table, published shell blocks, and figures are unchanged. Exercises newly executed in the previous section are not treated as re-executed here; instead, cross-check the hashes of published blocks, saved inputs, and runtime sources. Verify through document and tool inspections, and auditing saved results for current inputs across all 108 existing nightly jobs.

All 439 checks covering 226 documents, 764 tables, 208 Mermaid diagrams, 254 glossary terms, and 121 FAQ questions passed. The audit of all 108 jobs in `audit-carried/` also passed. In `walkthrough-carried.json`, confirm consistency among the three published blocks, saved inputs, and runtime sources. We retained the existing nightly schedule and its selection of all registered entries. We did not remove tests or automatically change their execution frequency. After the final update, document and tool inspections are saved to `docs-final/` and `tools-final/` along with their input hashes.

<a id="upstream-dv-expansion-20261103"></a>
## Reference examples for CV32 series, CVFPU, HPDcache, Mirafra, and PicoRV32 (2026-11-03)

Start with `d6f844573104d39905f66dc5c8f6f53b10ab8e9c`. We added [CV32 series](examples/reference-core-v-verif/README.md), [CVFPU / cvfpu-uvm](examples/reference-cvfpu-uvm/README.md), [HPDcache](examples/reference-hpdcache/README.md), [Mirafra mBits](examples/reference-mirafra-vip/README.md), and [PicoRV32](examples/reference-picorv32/README.md) to [External DV guidance](docs/method/open-source-dv-environments.md), bringing the number of reference examples to eight. DV placement and targets are separated for CV32E40P, E40X, and E40S; E40P reads the `cv32e40p_v1.8.3` tag. Each reference example provides a pinned SHA and links to the files, and documents its comparisons, dependencies, execution requirements, and unverified scope.

The target for new acquisition is 10 repositories. The CV32 series has 3 DVs, CVFPU and TB have 2 each, HPDcache and TB have 2 each, Mirafra APB and AXI4 have 2 each, and PicoRV32 has 1. `artifacts/upstream-dv-expansion-20261103/pins.json` records the revision fetched. The upstream sources and license remain outside Git. In the CVFPU TB, explain the need to parse the actual placement of README, `.gitmodules`, and Bender, and to save the resolution results of variable branches and `--remote`. The HPDcache SystemC path also notes that SCV etc. are required, the limitations of the UVM README, and the difference between applying Mirafra's b2b and the product DUT.

Check the archived status of PicoRV32 on GitHub and treat it as a learning example for a fixed version. On macOS arm64 with Python 3.13.15 and Icarus Verilog 14.x, we ran the upstream `test_ez`. In a copy of the testbench, we added independent checks of values, order, and counts, and a timeout that fails the test. The normal case succeeded with 8 stores and 7 loads; a program changing addition to +2 was detected as `PICOTOUR_DATA`, and memory response stop was detected as `PICOTOUR_TIMEOUT` with a non-zero exit and no success display. The latter two cases are controls for checking the verdict. Neither counts as a CPU RTL mutation or as detection of a previously unknown defect.

We also extracted the three shell blocks from the PicoRV32 README unchanged and reran them with results in a new `readme-replay/` output directory. `native-ez.log` is the original display example, `checked/` is a new build and execution with 1 normal case and 2 negative cases, and `pico-summary.json` is the record of SHA, command, and result. We recorded the prototype’s three checks separately from the three checks of the published commands and verified that the original Git checkout stayed clean. We did not run full-ISA CPU tests, compare against an ISS, or test IRQ, PCPI, other buses, or formal properties.

The changes are confined to Markdown. Upstream source and binaries are outside Git version control here. Updated the README, the list of all examples, the UVM learning guide, environment preparation, integration execution pathways, 5 terminology items, and 5 FAQ questions. The existing 130 registered items and 108 root jobs are maintained. We distinguished the new manual PicoRV32 run from the earlier OpenTitan metadata exercise and the unexecuted full UVM and HPDcache testbenches. We checked the documentation and tools and audited the saved results of the existing nightly run.

`source-reference-audit.json` checked the pinned SHA, clean checkout, and license for 13 repositories, including those already present, and verified links to 78 Git objects. All 444 documentation checks passed across 231 documents, 773 tables, 208 Mermaid diagrams, 259 glossary terms, and 126 FAQs. The 125 tool tests and the check of all 108 saved nightly jobs in `audit-carried/` also passed. The modified comparison diagrams were verified for drawing, line breaks, and connections. The final additions and formatted documents and tool inputs are re-confirmed with `docs-ready/` and `tools-ready/`.

<a id="reference-review-20261103"></a>
## Review of judgments for reference examples and random search exercises (2026-11-03)

Start with `1c487c8c48c1f09e27e3c73407d5b53eed8b2d95`. We reviewed the descriptions, pinned versions, execution conditions, and verdicts for recent reference examples and associated exercises. We fixed checks that could disappear under Python optimization. When injecting a compilation failure into the Python code for PicoRV32, the normal run ended with a non-zero exit code, but with `PYTHONOPTIMIZE=1`, all 3 executions returned exit code 0 despite a return value of 255, resulting in `success: true`. [Official Python documentation](https://docs.python.org/3.13/reference/simple_stmts.html#the-assert-statement) also documents the conditions under which `assert` statements are disabled.

We changed the published PicoRV32, OpenTitan metadata, and random-search code to reject mismatches through explicit conditionals and exceptions. In OpenTitan, cross-check not only the set of names in the selection results but also the count, and reject duplicate records. The installation record also requires a unique set of four packages, a fixed version, and a download hash, and does not treat empty or missing values as success. In the FAQ and assertion operational documentation, explained the judgment of the Python runner and the SystemVerilog assertions separately.

Added 5 tests to `tools/tests/test_documented_recipes.py`. Directly extract the sample code, and in four cases: normal, `-O`, `-OO`, and `PYTHONOPTIMIZE=1`, reject compilation failures, non-reproducible generation inputs, query duplicates, and empty dependency records, and also verify paths that accept the planned normal and negative examples. The tests use stand-ins for Git, parsers, and other tools. These stand-ins do not substitute for running the external projects or verifying their cryptographic hashes. In the sample code before the fix, 16 sub-tests failed, and all 5 tests after the fix succeeded.

The evidence is stored in `artifacts/reference-review-20261103/`, outside Git version control. `optimization-before.json` reproduces the false PASS. `recipe-regression-before.json` records the regression results before the fix. Extracted the shell blocks of the three manual exercises and re-executed both the default settings and `PYTHONOPTIMIZE=1` to the new output destination on Python 3.13.15 and macOS arm64. Successfully completed classification, reduction, and fixed reproduction of inputs for the random search, along with extraction, querying, and before/after comparison using the OpenTitan real CLI, and one normal case and two negative cases for PicoRV32.

The circuits, generators, existing checkers, registry, figures, and pinned upstream SHA were retained. All 108 jobs of the existing nightly builds are recorded separately for auditing saved results against current inputs and for new executions. Adding tests to the tools reverts to all cases via change-impact selection, so the CI during changes targets all 108 jobs as smoke tests. Separately save the final inputs and pass/fail results for the documentation and tools, as well as the evidence for the manual exercises under default and optimized settings.

`manual-recipe-audit.json` rechecked the nine published shell blocks against the executed scripts, the verdicts for each exercise, PicoRV32’s eight stores, seven loads and three checks, and OpenTitan’s three points and two selections. It also verified reproduction of every random-search input and all eight checks per run. All 444 documentation checks passed across 231 documents, 773 tables, 208 diagrams, 259 glossary terms, and 127 FAQs. All 130 tool tests also passed. Audit of all 108 existing nightly jobs for `audit-carried/` also passed. Documents and tool inputs after the final addition are reconfirmed with `docs-ready/` and `tools-ready/`.

<a id="noncpu-dv-20261103"></a>
## Added 5 public DV environments other than CPU (2026-11-03).

Start with `6128571b64179526673ae963da5b6af1136bcb25`. Added [PULP AXI](examples/reference-pulp-axi/README.md), [LiteDRAM](examples/reference-litedram/README.md), [Corundum](examples/reference-corundum/README.md), [NVDLA](examples/reference-nvdla/README.md), and [Caliptra](examples/reference-caliptra/README.md), making the number of reference examples 13. Obtained upstream sources with fixed versions, and read verification components, stimuli, comparisons, termination, and dependencies. The sources remain outside Git. Each README records a pinned SHA, links to the actual files, a guided reading exercise, execution requirements, and the scope of verification.

For PULP AXI, the initial state and enablement of the general-purpose scoreboard, the crossbar-specific monitor, and configuration, seed, and CI splitting are handled separately. Corundum proceeds from packet expected-value computation to the NIC, PCIe, and DMA, and specifies the conditions of the fixed version of cocotb, etc. NVDLA targets `nvdlav1` trace and output comparison, and does not confuse the v2 UVM procedure, C++ harness, and arithmetic C model. For Caliptra, we traced SHA-512 expected vectors, the predictor, TLM connections, and the covergroup. We recorded the conditions for the commercial VIP and Verilator paths.

LiteDRAM also acquires the fixed versions of Migen and LiteX, and executes three tests for refresh and three tests for ECC normal operation, 1-bit correction, and 2-bit error detection in a dedicated venv for Python 3.13.15 and macOS arm64. Test-internal parameters and injection counts are not added to the number of independent tests. Execution of generated Verilog, all tests, and verification of the PHY, actual DRAM, and FPGA are distinguished. We saved the Python package resolution in the pip report and freeze output. The environment does not pin every transitive dependency.

The README, the full list of examples, comparison of public DV environments, UVM learning guide, environment preparation, and regression pipelines are also updated. The README's conventional heading links to the eight items are retained using explicit anchors. The changes are document-only; the RTL, generator, checker, and registration table are unchanged, and the 13 reference examples and manual exercises are not added to the 130 registered items and 108 root jobs.

The evidence is stored in `artifacts/noncpu-dv-20261103/`, outside Git version control. We save separate records for pinned-source checks, reruns of the published shell blocks, documentation checks, and tool self-tests. Building and simulating the RTL/models of PULP AXI, Corundum, NVDLA, and Caliptra, upstream full UVM, coverage closure, and security evaluation have not been performed.

`source-reference-audit.json` checked HEAD, the tracked source files, and LICENSE for seven repositories, along with 41 Git objects referenced by the published links. We extracted both shell blocks from the LiteDRAM guide verbatim into `readme-replay.sh` and reran them with a fresh checkout and virtual environment. All six tests in `readme-replay.log` succeeded, and the fixed versions, tracked files, and installation records of the three sources were also cross-checked. The six tests that passed earlier appear in a separate log. They do not increase the count of distinct tests to 12.

All 449 documentation checks passed across 236 documents, 782 tables, 208 diagrams, 259 terms, and 127 FAQ entries. All 130 tool tests passed as well. Change-based selection classified this as documentation only and scheduled zero jobs. This was not a fresh run of the RTL for the 108 existing jobs. The updated figures and the 13-line table in the README were also rendered, and it was confirmed that there is no character overlap or overflow. Documents and tool inputs after the final addition are reconfirmed with `docs-ready/` and `tools-ready/`.

<a id="noncpu-review-20261103"></a>
## Review of non-CPU reference examples and an I/O fix (2026-11-03)

Start with `8a641205094ef950fa77069ab341361c308b2dfa`. Reviewed the 5 additions, the README, the comparison guide, and the execution conditions. The explanation for starting the generic `axi_scoreboard` with `run()` was incorrect, and the fixed version's API was `monitor()`. The guide distinguishes the generic model from the crossbar-specific `axi_xbar_monitor.run()`. It now covers reenabling checks after reset, the generic model’s assumptions about INCR or single-beat transfers and the absence of ATOPs, and how it handles uninitialized memory.

In the fixed version of NVDLA `TraceLoader::axievent()`, we confirmed an issue where `creat()` is judged by `if (!fd)`, skipping comparison for valid descriptor 0 and missing negative failures. We are reproducing the case where `passed=1 reads=0` occurs in a child process with closed standard input, even with data mismatches. Furthermore, the results of `write()` and `close()` are not reflected in the pass/fail outcome. We preserved the original and patched a comparison copy to handle negative values and fail on errors during creation, writing, or close. We published [Differences in reference materials](examples/reference-nvdla/README.md#defects-and-correction-examples-in-output-file-processing). The change has neither been submitted nor incorporated upstream.

The evidence is stored in `artifacts/noncpu-review-20261103/`, outside Git version control. `check_dump_io.py` extracted the original and corrected methods verbatim and compiled them as C++17 with Apple clang 21.0.0. With the bus response replaced by a stub, child processes checked eight conditions: matching and mismatching values, matching and mismatching values with file descriptor 0, failure to create or write the file, a zero-byte write, and failure to close it. In six configurations, the original differed from the expected verdict or comparison count. The corrected version passed all eight configurations. Descriptor 0 uses an actual file, and I/O failures inject the return values of substitute functions. The copy retains the original copyright notice and LICENSE.

This is a unit check of a comparison branch limited to file I/O. This is not the result of confirming NVDLA RTL, arithmetic C models, all traces, upstream full DV, or coverage closure. The 13 reference examples, registry, circuits, and diagrams were unchanged. Verification covers documentation checks, tool self-tests, pinned-source checks, and a rerun of the published LiteDRAM exercise.

In `review-audit.json`, we rechecked seven repositories, 41 referenced Git objects, and their LICENSE files, and verified the PULP launch API. The published diff matched the one we tested, and applying it to the original produced the tested revision. `dump-io-results.json` saves all 8 conditions and outputs of the original and fixed versions. The LiteDRAM included test block was newly executed with the existing fixed source and a dedicated venv, and all 6 tests in `litedram-tests.log` succeeded. This is distinguished from the result of newly constructing the dependency environment this time.

All 449 documentation checks passed across 236 documents, 782 tables, 208 diagrams, 259 terms, and 127 FAQ entries. All 130 tool tests passed as well. We did not rerun the 108 existing RTL jobs on this occasion. After the final addition we recheck the document and tool inputs and their verdicts in `docs-ready/` and `tools-ready/`.

<a id="visual-review-20261103"></a>
## Review of the overall document figure and table structure (2026-11-03)

Start with `af97c8c12ab865456a300e44f89e83a2a49d7970`. For the 236 Markdown documents under Git management, fields, lengths, headings, and existing figures and tables were listed, relevant body text and sources were checked, and additional items were selected. Figures already appeared in 31 of the 34 method guides and 126 of the 135 local documents. We did not add figures indiscriminately to short navigation pages, fill-in templates, dated reports, or materials imported from upstream.

8 Mermaid figures and 5 tables were added to 13 materials. The diagrams show CVFPU’s transaction ID tracking and reference calculation, Caliptra’s TLM connections for expected and observed values, Corundum’s hash comparison, and NVDLA’s trace and memory comparisons. Adoption and integration of the Code coverage DB, two paths and saved items of the random search exercise, lint diff review, and independent review and integration of case studies are also organized into figures.

The tables cover PULP AXI’s two comparators and launch API, the PicoRV32 pass criteria for normal and negative cases, LiteDRAM’s ECC conditions and expected results, the plan, launch counts, and verified-status display for change-based selection, and the next state of one bit in the APB specification change. This organizes existing descriptions, fixed versions, sources, and measurement results; it does not add new execution records or full DV success.

The evidence is stored in `artifacts/visual-review-20261103/`, outside Git version control. `inventory.json` and `decisions.json` store the document structure and selection reasons. `prepare_previews.py` compares non-Mermaid code fences before and after the change and confirms that the published commands, Python, C++, and diffs in all 13 documents are unchanged. The specification change table cross-checked all 8 states (PENDING, event, clear) against the update expressions of both versions. This is distinct from the results of newly executed RTL simulations.

The added figures were rendered at 1200 and 760 pixels wide using fixed-version Mermaid and a local browser. Japanese line breaks and arrow placements crossing other boxes were corrected, and it was confirmed that the 26 drawings have no text, label, or table wrapping or overflow. We did not change the RTL, runners, checkers, registry, or executable specification data.

The 457 documentation checks passed across 236 documents, 787 tables, 216 diagrams, 259 terms, and 127 FAQs. The tools also passed 130 tests. Change impact selection applies to documents only, with 0 circuit jobs. This work did not rerun the RTL in the 108 existing jobs or the upstream DV environments. Documents and tool inputs after the final addition are reconfirmed with `docs-publish/` and `tools-publish/`.

<a id="svg-review-20261103"></a>
## SVG diagrams for reading timing, coordinates, and circuits (2026-11-03)

Start with `b11de645f7e056099f492429bd3b62f35c116a64`. Reviewed the structure and related body text and source of the existing 236 documents, and added SVGs to 6 topics where fixed positional relationships aid understanding. Figures are consolidated into [List and editing policy](docs/figures/README.md), embedded in 10 documents, and an entry point has been added to the root README. The procedure and general configuration retain existing Mermaid diagrams and tables; only the specific AXI return-order diagram has been replaced with an SVG that has ID-based placement.

The figures cover ready/valid stability, coordinates in the 3×3 window and zero padding at image edges, observation time and notification order, skipped Gray pointer values at the observer, AXI ordering by ID, and the RC circuit and control feedback path in SPICE. Image processing shares the same SVG for window generation, Sobel, and method explanations; the time diagram is shared with UVM examples and design explanations; the RC diagram is shared with SPICE examples and method explanations. The numbers, waveforms, and ordering are illustrative. They are not recordings of measured waveforms.

The SVG itself serves as an editable original and includes `viewBox`, `title`, `desc`, and alternative text. It does not depend on external fonts, images, or scripts; meaning is indicated by color, characters, line styles, and numbers. Solid lines in the circuit diagram represent connections in `plant.cir.in`; dashed lines represent value transfer for C++ connection parts including ideal ADC/DAC.

The evidence is stored in `artifacts/svg-review-20261103/`, outside Git version control. `document-review.json` contains document structure and selection; `svg-audit.json` contains verification of XML, identifiers, alternative descriptions, and reference resources for the 6 SVGs, and saves hashes of the SVGs and reference sources. We checked the drawn ready/valid waveforms, handshake edges, and held values, the 18 window elements and five zeros at the corner, the one- and two-bit differences in Gray codes, notification times and order, and AXI candidate selection. Also confirms that non-Mermaid existing code fences remain unchanged.

Rendered the standalone SVG and its embedding in the body at 1200x760 pixels in a local browser. Checked 12 standalone images and 20 body images for text, overflow outside frames, text overlaps, image loading, and body wrapping, and corrected the placement of arrows in the Gray diagram that crossed headings. The SVG checks cover explanatory diagrams. They do not count as fresh RTL or upstream DV runs, physical CDC assurance, or analog hardware evaluation. We did not change the RTL, runners, checkers, registry, or executable specification data.

All 457 checks covering 237 documents, 788 tables, 215 Mermaid diagrams, 259 glossary terms, and 127 FAQ questions passed. All 130 tool tests passed as well. The 6 SVGs are separately cross-checked against XML for diagram content and rendering. Change impact selection applies to documents only, with 0 circuit jobs. Documents and tool inputs after the final addition are reconfirmed with `docs-publish/` and `tools-publish/`.

<a id="kirimasim-examples-20261103"></a>
## Measured 80 local examples with kirimasim (2026-11-03 to 04).

Start with `aabb243ffcc5ae33b3bd06cc387a39840b5c3056`. Created new entries for [Execution records and re-execution procedures](docs/case-study-kirimasim/README.md), [Machine-readable records by configuration](docs/case-study-kirimasim/results-20261103.json), the execution adapter `tools/run_kirimasim_examples.py`, and four self-tests. Links are available from the README, the environment, integrated-execution, and tool guides, and the READMEs for the two corrected examples. The default CI tool, registration table, and pass conditions are maintained.

On 2026-11-03, cross-checked the public `main` of kirimasim against `d73d8922dfa20e19ccb9411adbe42a6d258bb49d` and executed it on a local dev/Debug build displaying the same commit. We copied the binary to the evidence directory and pinned its SHA-256. We did not rebuild the release configuration or compare performance.

Of 130 registered entries, the run selected the 80 simulation examples that required only Icarus. It ran their 107 configurations using the existing smoke plan and seed 17. Of the initial attempts with unspecified time units, 46/107 failed; 105/107 with the default time unit supplemented by `--timescale=1ns/1ps` failed due to AXI4 and width conversion. For AXI4, the packed array holding the filename was changed to `string`, and for width conversion, the conflict between counter updates at the same edge and observation of `ready` was fixed with non-blocking assignments. The DUT, expected values, required goals, mutations, and detection labels retained their original requirements.

After the fix, smoke passed on both kirimasim and Icarus for all 80 examples and 107 configurations. The additional nightly configurations for FIFO, AXI4, and width conversion (8 total) also passed in both. For all smoke tests in kirimasim, there were 936 lowering operations and 2,314 actual simulations; exit code 0 occurred 1,509 times, and exit code 1, judged as expected failures by the existing runner, occurred 805 times. The audit confirmed that unsupported features, crashes, and timeouts were not counted as mutation detections. We compared the pre-run and post-run hashes of 760 execution-related source files and binaries. The existing six self-tests and nine tests for AXI4 width conversion also passed.

The 3,609 files in total, including `.txt`, `.hex`, and `.mem` files for both smoke tests (inputs, expected values, execution traces, etc.), were identical, and the contents and occurrence counts of the `COVER`, `COUNT`, `RESULT`, and `CHECK_FAIL` entries in the 2,314 logs matched. For 16 logs, only the display order of the `COVER` entries differed. Cross-checked 66 files and 66 logs for the additional nightly runs. This is not an inspection of waveform equivalence for all signals at all times.

For examples using representative SVA cases and the official UVM 2020.3.2, we additionally attempted lowering. The first run stopped because concurrent assertions were unimplemented. The second stopped on a UVM source parsing error. The exit code was 2, and neither run counts as successful execution. This run excluded the complete workflows for the remaining 50 registry rows, nightly for all 80 examples, native functional and code coverage, reproving all formal examples, C++/DPI, cocotb/VPI, SystemC, SPICE co-simulation, and upstream DV environments.

The evidence is stored in `artifacts/kirimasim-20261103/`, outside Git version control. `full-smoke/` and `full-smoke-timescale/` contain the failures recorded before the fix. `final-smoke/` and `icarus-final/` contain the final smoke runs, and `selected-nightly/` and `icarus-nightly/` the additional nightly runs. Previously recorded outputs were preserved. Saved the execution procedure JSON, event logs of actual commands and exit codes, input/log/waveform data, and the original runner's JUnit, coverage, and hash results. `publish_results.py`, located in a directory outside Git management, cross-checks the final evidence with the current source to create a public JSON and results table.

Passed 459 judgments across 238 documents, 794 tables, 216 Mermaid diagrams, 259 terms, and 127 FAQs, along with 134 tool tests. Change-impact selection conservatively selects all 108 jobs. Selecting a job does not count any unexecuted stage as passed. Documents and tool inputs after the final addition are reconfirmed with `docs-publish/` and `tools-publish/`.

<a id="kirimasim-adapter-fixes-20261106"></a>
## Fix for the kirimasim adapter (2026-11-06)

Start with `6e87b32f6513cc7fa1264bc3df435f39c6a2757f`. Fixed the issue in `tools/run_kirimasim_examples.py` found during code review and increased self-tests from 4 to 7. We fixed timeout handling: the documented `--command-timeout 60` had produced `--max-wall-time=60.0`, which kirimasim rejected, and timeout events were missing from the run log. Interruptions could leave jobs running without a top-level `summary.json`, and abnormal exits outside an individual job could fail to affect the overall verdict. We also fixed launches through symbolic links or interpreter paths containing spaces, rejected missing `-g2012` and duplicate sources, and removed duplicate per-run hashing of the binary.

Round up the value of `--command-timeout` for use as the kirimasim upper limit, set the adapter monitoring interval to 5 seconds, and set the existing runner-side upper limit to 10 seconds longer. The RTL, testbench, expected values, and registry were unchanged. Since [Measured record JSON](docs/case-study-kirimasim/results-20261103.json) was not rewritten, the adapter hash in the record is the value at the time of measurement.

Using the same kirimasim binary as on 2026-11-03, we ran smoke once for all 107 configurations with the corrected adapter, explicit `--command-timeout 60`, four parallel workers, and Python 3.14. All 107 passed. We recorded 936 lowering runs, 2,314 actual simulations, 2,445 exits with code 0, and 805 with code 1. The sources were unchanged. The output comparison with Icarus and the additional nightly runs were not repeated. The evidence for this run is placed in a temporary directory and is not included in the repository's evidence.

All 459 documentation checks and 137 tool tests passed.

<a id="repository-review-20261107"></a>
## Review and fix of verification holes across the entire repository (2026-11-07)

Start with `6e87b32f6513cc7fa1264bc3df435f39c6a2757f`. Reviewed the tools and CI, 17 cases in the processor memory system, 13 cases in image/network/high-reliability/control/automotive, 16 cases in verification methods, and documents, dividing the work. No RTL bugs violating specifications or definitions were found. The RTL changes are only those adding mutations behind `MUTATION`.

Most findings involved passing regressions in which no run exercised a behavior that the README claimed was checked. We first confirmed that faulty RTL could pass, then added stimulus and checks that fail when the same fault is introduced.

| Scope | Main issues | Fixes |
| --- | --- | --- |
| Affected CI | After a canceled or failed push workflow, the next push could omit those changes from its diff. A revision containing RTL changes could therefore pass without testing any circuits. | Set the push comparison baseline to the last successful run on the same branch, and restricted rollbacks to pull requests only |
| Unified runner | Configuration matrix values were not cross-checked against evidence. A plan-only run had incorrectly marked `execution` and `audit` as passed. Processes were left behind by `--child-timeout`, etc. The `local-common` self-test always failed on macOS | Cross-checked with `matrix_evidence`, did not issue a verdict based on the plan alone, halted the entire process tree, resolved the paths, and performed the comparison. Added negative verdicts. |
| RISC-V example. | In the branch predictor README table, `static` and `dynamic` were swapped, and the conclusion was also reversed. Did not cross-check the dynamic prediction counters. Did not test interrupts in the trap example for MEIE, mip, MPIE, and immediately after MRET. The trap recording consumed the wait table. | Corrected the table and conclusion to measured values. Added `counters` to `dynamic`. Added each scenario to the fixed instruction sequence. Aligned the wait table to only actual accesses. |
| TLB, PMP, retransmission, store buffer, fixed-time comparison | Did not test TLB hit permissions, PMP `hi>lo`, reserved bits, wrap, simultaneous reception and receipt, or FENCE waits. Could not prove detection of leaks from `match` during processing. | Added fixed scenarios, added `ap_match_quiet` and `ap_match_idle`. |
| FDIR, network, SoC, E2E, ECU, motion, FIR, Sobel | Write suppression, invalid frames, in-flight DMA errors, register specifications, out-of-range addresses, priority, and saturation boundaries were not tested. The NIC comparison was based on the DUT internals. The reset goal was achieved at startup. | Added stimulus and comparisons, cross-checked received frames and RAM as references, and counted only resets during operation. |
| Examples of UVM and formal methods. | The unordered response example had only one response order and passed four defects. The multi-clock example never had its notification order swapped. The assumptions and guarantees of the divided proof were separate expressions, and the wiring proof did not use the producer's results. | Added reordering of injection and requests being drained. Swapped in the induction scenario. We derived each assumption and guarantee from the same statement and passed it from producer through connection to consumer. Specified that proofs of the binding implementation are independent checks. |
| MCY, failure analysis, and AI review. | Unchanged candidates were counted as equivalent candidates. Classification looked at injection settings rather than evidence. Did not verify the detection capability of the corrected SVA. | We separated unchanged candidates as controls, classified results using reachability and comparison counts, and added a case that disables the comparator |
| Documentation | There were outdated counts in the present tense, failing commands, and inconsistencies across documents. | We updated the current figures and dated the historical figures. Also fixed the issue where `tools/tests` assumed the existence of `artifacts/`. |

The counts have changed as follows. The common simulation remains at 58 examples and 124 configurations; JUnit has 875 smoke tests and 1123 nightly tests. Proof-only examples consist of 23 configurations and 182 tasks. For the independent runner's JUnit, in the order of smoke/nightly: Image SoC 40/44 tests, Network IP 30/34 tests, NIC SoC 48/52 tests, FDIR 56/60 tests, Motion I/O 28/32 tests, Closed-loop control 48/52 tests, Small ECU 30/34 tests. The integration plan remains at 130 registration items and 108 root jobs.

The execution environment is macOS arm64, Icarus Verilog 14.0 development version, and Verilator 5.052, using fixed versions of UVM, OSS CAD Suite, SystemC, ngspice, and OpenSTA. All smoke and nightly tests passed at 108/108, and all self-tests passed with 130 groups and 1,179 items without any skips. In kirimasim, all 107 configurations passed smoke tests at 107/107, with 936 lowering operations, 2,367 actual simulation runs, 2,495 exits with code 0, and 808 exits with code 1. All 459 documentation checks passed. The initial all-example smoke test failed the fixed-version cross-check for `local-spice-cosim` because ngspice was incorrectly specified before patch addition. The results above are from retrying after correcting the installation destination.

The following questions remain unresolved or unverified.

- We did not run the comparison-baseline step on GitHub Actions. The step itself was executed with a fake `gh` and the actual Git history, and verified by reading the same query via the GitHub API. Execution on Linux is also left to CI at this point in the record.
- The five TLB fence errors pass through a fixed scenario. Random tests detect these faults overall. Seed 18 alone does not detect the fault that ignores the address in both formats. The PMP `lower_locked` error that ignores TOR mode also passes through a fixed scenario and is detected in random tests.
- The multiclock example misses two faults: removing `src_seen[1]` from `dst_valid` and directly connecting the receive-side channel release. I believe these cannot be observed from the ports of this example, but I have not proven equivalence.
- `VCI_COMMAND_HOLD` is a driver-side check, and only response-side checks verify DUT hold. Only the document was fixed; no checks were added.
- We did not test the conflict between bit 3 of `IRQ_MASK` that enables the NIC DROP IRQ and the same-edge W1C conflict of `done` and `error` in the image SoC.
- `run_selftests.py` leaves one process of the running unit test when it receives SIGTERM. It does not affect the determination. We did not add negative cases for OSS snapshot comparison.

Among these, we addressed the items excluding the Actions comparison criteria in the subsequent [Resolution of verification gaps](#verification-gaps-20261107).

<a id="wsl-linux-check-20261107"></a>
## Re-verify all cases on WSL2 Linux (2026-11-07)

The verified commit is `b18e36b65f664a98755bb5653e8b994fcadac5c0`. Executed [Handoff](docs/handoff-wsl-linux.md) from top to bottom, building all tools from Ubuntu 24.04 without development tools installed. Every check passed on its first run. No rerun was needed. The RTL, testbench, plan, and time limit were unchanged.

| Item | Value |
| --- | --- |
| WSL | 3.0.3.0, WSL2, kernel 6.18.54.1 |
| OS | Ubuntu 24.04.1 LTS, x86-64 |
| CPU, memory | 32 logical CPUs, 110 GiB, 32 GiB swap |
| Compilers, etc. | GCC 13.3.0, CMake 3.28.3, Ninja 1.11.1 |
| Python, Node.js | Python 3.13.18 (uv), Node.js 24.22.2 |
| Built tools | Verilator 5.052, Icarus Verilog 14.0 development version, OpenSTA 3.1.0, SystemC 2.3.4, ngspice 47, fixed OSS CAD Suite, UVM |
| kirimasim | `d73d8922dfa20e19ccb9411adbe42a6d258bb49d`, built with GCC 13.3.0 |
| Parallelism | Tool build and execution of all examples: 2 Only the kirimasim build is the preset default |

The output of Section 6 of the handoff is as follows:

```text
docs success True complete True 460 / 460
selftests success True complete True 132 / 132
smoke success True complete True 108 / 108
nightly success True complete True 108 / 108
selftests groups 130 tests 1179
kirimasim success True 107 / 107 {'success': True, 'lowering': 936, 'simulations': 2367, 'abnormal': 0} {'1': 808, '0': 2495}
```

The count of all items matched the macOS results included in the handoff. The number of skipped self-tests is zero. The `regression_report.py` audit passed all 108 jobs for both smoke and nightly. The kirimasim sources and the working tree were unchanged after execution. The post-execution `setup_oss_cad.py --check` also passed.

The differences from macOS were the path announced by the handoff, `libngspice.so`, the Hash of the OSS CAD Suite for Linux x64, and the time and disk usage.

| Stage | Time | Disk |
| --- | --- | --- |
| Building native tools | About 10 minutes | 2.9GB |
| Preparing the OSS CAD Suite | About 1 minute | 3.2GB |
| Building ngspice | About 2 minutes | 213MB |
| Preparing the full environment | Approximately 30 seconds | 348MB |
| Documentation checks | 2 seconds | 604KB |
| Self-tests | About 2 minutes | 888KB |
| All examples smoke | About 18 minutes | 12GB |
| Nightly full regression | About 21 minutes | 15GB |
| Building kirimasim | About 3 minutes | 8.9GB |
| kirimasim smoke test | About 12 minutes | 915MB |

Disk usage at completion was 47 GB, including the OS. The smoke and nightly outputs increased compared to the 4.8 GB and 7.8 GB actual measurements on macOS. The cause of the increase has not been investigated.

The CI was as follows, and both commits used the same comparison criteria as expected for the handoff. However, this applies only when the immediately preceding push passed. Cases involving a failed or canceled push in between have not been tested on GitHub Actions.

| Commit | Quality | Affected | Comparison criteria | Selection |
| --- | --- | --- | --- | --- |
| `05e957f` | Pass (`42285207933`) | Pass (`42285207844`) | `6e87b32` | `full planned 108 executed 108` |
| `b18e36b` | Pass (`42286800826`) | Pass (`42286800859`) | `05e957f` | `docs-only planned 0 executed 0` |

The changes made from the handoff procedure are as follows.

- Used an unused `Ubuntu-24.04` already present on the same machine instead of creating a new distro. Initial disk usage was 1.3 GB. Neither GCC nor CMake was installed. We used a separate distribution because the default development installation contained GCC 15, CMake 4.2, a different Verilator version, and a `VERILATOR_ROOT` setting.
- Appended `[interop]` to `/etc/wsl.conf` while leaving the existing `[boot]` section intact, and restarted only this distro using `wsl --terminate` instead of `wsl --shutdown`. This was because another build was running on the same VM.
- Root operations were performed using `wsl.exe -u root` instead of `sudo`. Commands were passed from another distro using `wsl.exe --exec`, and long-running commands were executed within tmux. Arguments for each command were not changed.

One attempt failed. The failure did not come from a check. When `nvm install 24` was piped to `tail` to narrow the output, the PATH change was lost in the subshell, and `node` was not found. This was an error on the execution side and would not occur if the procedure were followed. `nvm.sh` was re-read and execution continued.

To align with the execution results, the handoff corrected the following items.

- The introductory statement, “We have not yet run this on WSL.”
- The writing style of `wsl.conf` in Section 1, the restart method, and the handling when a distro with the same name already exists.
- The disk space estimate in Section 1. Increased to 50 GB because 30 GB is insufficient, and replaced the breakdown with WSL actual measurements.
- Time estimates for Sections 4 and 5.

We reran the documentation checks in a separate clone, including the corrected documents and this section. All 460 checks passed. With no changes to the circuits or tools, we did not rerun all examples.

Not yet verified. kirimasim nightly, cross-checking of Icarus and kirimasim outputs, Arm version of Windows, and other CPU counts and memory sizes. We did not upgrade OS packages with `apt-get upgrade`, so Ubuntu remained at 24.04.1. The evidence is outside Git management and remains on the machine's `artifacts/wsl-check/`.

<a id="kirimasim-latest-ci-20261107"></a>
## Run the latest version of kirimasim on GitHub Actions (2026-11-07)

Added [Kirimasim latest](.github/workflows/kirimasim.yml). Build the latest commit of kirimasim `main`, and run smoke tests for [80 examples and 107 configurations for Icarus](docs/case-study-kirimasim/README.md) daily, when pushing with different examples and execution tools, or manually. Other tools remain fixed. [Triage of procedures and failures](tools/CI.md#latest-kirimasim) is described in the CI documentation. [Measured record of `d73d8922dfa2`](docs/case-study-kirimasim/README.md) has not been rewritten.

On macOS arm64, build the latest commit `416cca52d085` (72 commits after `d73d8922dfa2`) with the `dev` preset, and run smoke tests for all 107 configurations. 107/107 PASS, with 936 lowerings, 2,367 actual simulations, 2,495 exit codes of 0, 808 exit codes of 1, and 0 abnormal terminations. This value matches the result at `d73d8922dfa2`.

Added 3 items to `tools/tests`. The checks select exactly one commit from the latest `main` or an explicit override, reject incomplete hashes, and stop before verification if the binary reports a different commit. The total number of self-tests has become 1,182. The 1,179 items in [WSL verification](#wsl-linux-check-20261107) are the count before this addition.

After the push, the results in GitHub Actions are as follows. All are executions of `0dd92f8`.

| Workflow | Startup | Result |
| --- | --- | --- |
| Kirimasim latest (`42308647137`) | push | Build the `main` head `b279f56275cd` with GCC 13.3.0, 107/107 PASS. Build approximately 8 minutes, smoke approximately 20 minutes |
| Kirimasim latest (`42312231158`) | Manually specify the same commit | Skip the build, and 107/107 PASS with the binary restored from cache. The hash is the same `4cc6be8f2459` as the previous execution. Smoke approximately 21 minutes |
| Quality (`42308647177`) | push | Pass |
| Affected (`42308647082`) | push | The comparison baseline is `f1b1977`. Passed with `full planned 108 executed 108` |
| Nightly (`42310539185`) | Periodic | All checks passed: 460 documentation checks, 1,182 self-tests in 130 groups with none skipped, 108/108 example runs, and 108/108 archived-result audits |

The two runs of Kirimasim latest both had 936 lowering operations, 2,367 actual simulations, 2,495 exits with code 0 and 808 with code 1, and 0 abnormal terminations, matching the values for the two macOS versions. The cached binary is 133 MB. Nightly is the first run on a commit that includes review fixes.

Periodic starts are delayed relative to schedule. Nightly is scheduled for 18:23 UTC. The six runs from 2026-11-01 through 11-06 were created about 3 hours 50 minutes to 6 hours 40 minutes after the scheduled time, between 22:08 UTC and 01:02 UTC the next day. The cause has not been investigated.

The following items remain unverified.

- The periodic startup of the latest Kirimasim has not run even once. (Update: All four subsequent scheduled runs through 2026-11-11 passed. `42421603869`, `42531904707`, `42739526680`, and `42927683689`. )
- Since failures due to changes in kirimasim have not yet occurred, [Triage procedure](tools/CI.md#latest-kirimasim) has not been tested with actual failures.
- A commit in the kirimasim repository itself does not trigger this workflow. There is a period before the next periodic execution during which the latest commit has not been tested.

We verified the Actions comparison-baseline step previously listed as unverified in [Repository review](#repository-review-20261107). In `05e957f`'s Affected, the comparison criteria became `6e87b32`, and all 108/108 smoke tests passed. For the documentation-only commit `b18e36b`, the comparison baseline was `05e957f` and no circuits were selected.

<a id="kirimasim-results-page-20261107"></a>
## kirimasim execution results page (2026-11-07)

Added [Execution results page](docs/case-study-kirimasim/results.md) accessible from the README. There is a table by version and environment, and a table by `b279f56275cd` example. [`kirimasim_results.py`](tools/kirimasim_results.py) generates the per-example tables from [Record JSON](docs/case-study-kirimasim/results-20261107.json). Tests check that the generated tables match the page. The same tool writes a table in this format to the Summary of every Kirimasim latest run. We do not display PASS for a failed or incomplete run.

Previous records mixed two methods for counting exit codes. The counts of 1,509 and 805 on 2026-11-03 cover only simulations. The later counts of 2,495 and 808 cover all invocations, including 936 lowering runs. If only simulations are counted, the numbers are 1,559 and 808. `416cca52d085` and `b279f56275cd` identify the event evidence. We checked the 2026-11-03 record against that evidence as well. Added `simulation_returncodes` to the adapter's `summary.json`, and the page now has this count. The section counts in [WSL verification](#wsl-linux-check-20261107) and [Results of Actions](#kirimasim-latest-ci-20261107) retain the values recorded at the time.

Added 6 items to `tools/tests`, bringing the total self-tests to 130 groups and 1,188 items. All cases passed on macOS, as did all 461 documentation checks. The circuit, testbench, and plan were unchanged.

The following items remain unverified.

- The new table in Summary has not yet been generated by Actions. This can be verified by the execution after the push. (Addendum: In subsequent executions, the table appears in Summary.) Verified with `42358356916`. )
- The table on the page is not updated automatically. Automatic updates would require granting write access to the workflow or enabling GitHub Pages. That change was outside this update. The current state is confirmed via badges and the execution list.

<a id="testbench-race-fix-20261107"></a>
## Fixed race conditions in the DMA testbench (2026-11-07)

While reviewing [Fixes for kirimasim](docs/case-study-kirimasim/README.md#4-issues-found-during-execution-and-their-fixes), I found that race conditions identical to those in width conversion remain. Changed `cycles` in `examples/local-dma/tb/dma_tb.sv`, and `tick_count` and `fetches` in `examples/local-descriptor-dma/tb/descriptor_tb.sv` to non-blocking assignments. Changed the coverage condition for reading `fetches` from `fetches>1` to `fetches>0` to read the value before update. The meaning is the same. The RTL, expected values, targets, and mutations were unchanged.

The method of finding them is a regular expression search across all 131 testbenches. Confirmed that the pre-fix `width_tb.sv` can be detected. To check whether the pattern found by the search actually affected the results, we delayed the DUT and RAM clocks through five stages of continuous assignments in a temporary copy. The result in `416cca52d085` is as follows.

| Testbench | Do not change the execution order. | Change the execution order. |
| --- | --- | --- |
| Pre-fix `width_tb.sv` (control) | Failed (`WIDTH_SUBDATA`) | Failed (`WIDTH_SUBDATA`) |
| `dma_tb.sv` before the fix | Pass | Failed (`DMA_PROTOCOL`, `DMA_TIMEOUT`) |
| `descriptor_tb.sv` before the fix | Pass | Failed (`SG_TIMEOUT`, `SG_COPY_ADDRESS`) |
| Nightly run of `descriptor_tb.sv` with only `tick_count` fixed | Pass | Failed (`SG_FETCH`, `SG_TIMEOUT`) |
| Post-fix `dma_tb.sv`, `descriptor_tb.sv`, smoke and nightly | Pass | Passed (16 cases) |

Conflicts in `fetches` do not appear in smoke. This is because there are 0 lines aborting with the second and subsequent descriptors in smoke, and 15 lines in nightly.

The fix verification is as follows.

- In Icarus smoke runs before and after the fix, the 12 files generated by each of `local-dma` and `local-descriptor-dma` matched exactly, as did their 282 and 178 lines of check output, respectively. The results with the current execution order have not changed.
- Smoke for 80 cases and 107 configurations passed 107/107 on both Icarus and `416cca52d085`. Lowering was performed 936 times, simulation 2,367 times, with simulation exit code 0 occurring 1,559 times and 1 occurring 808 times. The 4,030 generated files were identical, and the content and count of the test outputs for the 2,367 logs matched. In 17 files, only the order of `COVER` entries differed.
- Nightly passed on both simulators for both corrected examples. The 4 types of mutations were detected with the expected labels in both configurations.
- The five dependent aggregate jobs, including `local-lint`, passed smoke and nightly with the pinned tools.

The following items remain unverified.

- Not tested with other simulators, including commercial ones. Icarus also passed an experiment intended to vary execution order. The delay may have left that order unchanged, so the experiment does not establish race freedom.
- Regular expression search does not guarantee all instances. Post-fix detection count is zero.

<a id="kirimasim-uvm-check-20261107"></a>
## Kirimasim UVM analysis confirmation (2026-11-07)

Added to [Kirimasim latest](tools/CI.md#latest-kirimasim) a check to confirm whether Kirimasim can process UVM. [`kirimasim_uvm_check.py`](tools/kirimasim_uvm_check.py) attempts parsing of the fixed UVM 2020.3.2 and lowering of `local-uvm`, and outputs the results at the beginning of the Summary. Results are classified as passed, unsupported, crashed, timed out, or not run. Does not affect pass/fail for the 107 configurations. This is a marker for running the [When kirimasim supports UVM](docs/case-study-kirimasim/README.md#when-kirimasim-supports-uvm) UVM example.

Added 7 items to `tools/tests`, making the total self-tests 130 groups and 1,195 items.

We built `60c26d7c8113` from the tip of `main` on macOS and tried both features. Neither was supported. Exit code 2, with 20 instances of `expected subroutine port declaration`; the first is `src/base/uvm_globals.svh:139` ([#110](https://github.com/kurochan001/kirimasim/issues/110)). Stops at the error limit, so it is unknown whether other issues exist afterward.

kirimasim guides with `--error-limit=` when stopping at this limit, but does not accept that option. Reported as [#112](https://github.com/kurochan001/kirimasim/issues/112).

The first execution after push ([`42330580132`](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/42330580132), `bfa9e79`) produced unexpected results. Building the leading `4bb954f2b205` of `main` with GCC 13.3.0 passed UVM library parsing, but `local-uvm` lowering stopped at `examples/local-uvm/tb/uvm_apb_pkg.sv:69`. Smoke test for 107 configurations also passed 107/107. The three commits since `60c26d7c8113` changed only the records and the test generator.

Building the same `4bb954f2b205` with AppleClang on macOS stopped during analysis and also reproduced the minimal example from #110. UVM uses the same archive source, and the hashes of the 188 files on the macOS side also match. Within the scope tested, issue #110 affected only the macOS build. The initial statement that execution stopped during UVM parsing was incorrect for Linux. Reported in [Comment on #110](https://github.com/kurochan001/kirimasim/issues/110#issuecomment-6701653360).

`uvm_apb_pkg.sv:69` is an issue with the testbench of this repository. The argument name `item` in `bus2reg` differs from the UVM `bus_item`. We checked the rule that overriding virtual methods must preserve argument names (IEEE 1800 clause 8.20) against the cited secondary source. We did not verify it against the text of the standard. No issue was filed because this is not a bug in kirimasim.

The argument name on this line was corrected to `bus_item`. The changes are limited to the declaration of this argument and the one location that reads it. Under Verilator, `local-uvm` passed all 13 smoke checks and all 17 nightly checks. The 13 affected jobs (including each UVM example and `local-lint`) also passed smoke and nightly with the fixed tool, and passed the saved results audit. We checked 244 methods in the other UVM examples with a regular expression and found no further instances of this mismatch. This is not a guarantee of all.

In the first run after fixing ([`42344642005`](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/42344642005), `e7ea9f5`), building the head of `main` with `97d5b0001e7c` using GCC 13.3.0 caused lowering to exceed `uvm_apb_pkg.sv:69` and stopped at UVM's `src/base/uvm_policy.svh:51`. `local uvm_object m_extensions[uvm_object_wrapper];` becomes `unsupported: type 'uvm_object$[uvm_object_wrapper]' (not implemented yet)`. The exit code is 2, with 1 error. Smoke for 107 configurations is 107/107 PASS.

The kirimasim `docs/P1_SUPPORT.ja.md` also states that associative arrays are not supported. When running the minimal example with a build of `4bb954f2b205` on this Mac, the diagnosis was `not implemented yet` regardless of whether the key was `int` or a class. The diagnosis explicitly indicates an unimplemented feature, so it is not a bug and no Issue has been filed. Searching the UVM source with regular expressions reveals approximately 80 declarations of associative arrays. This is not a guarantee of all. Since only one error is reported, it is unclear whether there are other issues beyond the associative array.

The following items remain unverified.

- The minimal example for issue #110 itself was not run on Linux. Neither GCC on macOS nor Clang on Linux has been tested, so it is unclear whether the cause is the compiler or the standard library.
- Even if it passes, there is no notification such as an email.

<a id="verification-gaps-20261107"></a>
## Resolution of verification gaps (2026-11-07)

Mapped the items left in [Repository review](#repository-review-20261107) and the items left in kirimasim's work. RTL behavior has not been changed. The only RTL changes were the added mutations.

| Item | Changes | Things verified |
| --- | --- | --- |
| TLB fence | Added directed scenarios to check that each invalidation form removes only its target and that a hit leaves the replacement position unchanged | 16 types, including 11 errors that had passed the fixed scenario, become `TLB_FLOW` for both configurations. Fix the 10 representative types in the self-test |
| PMP `lower_locked` | Add to the fixed scenario that only the locked TOR fixes the previous address | Detect the 5 errors that had passed Fix in the self-test |
| Multi-clock: Release on the receiving side | Added clock condition 2 (4 ns source period and 30 ns destination period), `ap_receiver_release`, and mutation 6 | Mutation 6 becomes `MC_CHANNEL` under condition 2, and passes under conditions 0 and 1 |
| Multi-clock: `src_seen` gate | Add [Formal verification](examples/local-uvm-multiclock/formal/mailbox_formal.sv) and three self-tests | For any clock ratio, phase, and reset order, k-induction proves `present` implies `src_seen[1]`. Cover reaches acceptance and completion; breaking the chain causes failure |
| VCI hold | Add one mutation each for the DUT and driver | `VCI_RESPONSE_HOLD` and `VCI_COMMAND_HOLD` actually fail at each width |
| NIC `IRQ_MASK` bit 3 | Added scenario `drop-irq`, goal `drop/irq`, and mutation 5 | Allow only DROP and let the handler run. A mutation that ignores bit 3 becomes `NET_SOC_COMPLETION` |
| Image SoC W1C same edge | Add [Block-level testbench](examples/local-image-soc/tb/dma_status_tb.sv) and 2 self-tests | done and error do not lose to W1C. The error where W1C wins becomes `DMA_STATUS_LOST` |
| Race conditions in execution order | Add [`check_tb_races.py`](tools/check_tb_races.py) and 5 tests | Zero out of 114 testbenches. Detect the fix applied on 2026-11-07 |
| `run_selftests.py` | Stop the running group with SIGTERM | In the old version, unittest processes remain; in the new version, they do not |
| OSS snapshot | Add negative cases for comparison | Fails regardless of whether release, archive, tree, or file count is changed |
| Guide for UVM verification | Issue guidance only when `local-uvm` lowering succeeds | Guidance is not issued for analysis-only passes |
| kirimasim nightly | Execute all 80 cases | `97d5b0001e7c`: 107/107, 2,719 simulations, 0 abnormal terminations |

The following was discovered during work:

- In the TLB and PMP, more errors passed fixed scenarios than the review records indicated. The record had listed five TLB mutation types. A recount found 11, including one that treats ASID 0 as matching every ASID.
- Regarding the receiver-side deassertion, the previous expectation that it "cannot be observed from the pin" was incorrect. The effect was absent only in clock configurations 0 and 1. It appears at the pin when the transmitter is sufficiently fast. The `src_seen` gate does not appear at the pin, as confirmed by formal verification.
- Adding clock condition 2 causes a short reset to fit between the two receiver edges, causing `ap_hold` to fail incorrectly in the fixed Verilator 5.052. It passed in the 5.053 development version, and since the latter was used in standalone execution, it was found only during full example execution. Addressed with `reset_since_dst_edge`, which remembers the reset between edges, and verified passing in both versions.
- `ap_receiver_release` initially reacted to mutation 2 first, preempting the check for `MC_STALE`. Targeted only requests with the same ID accepted after deassertion. Stale responses remain the scoreboard's responsibility.

On macOS arm64, all smoke and nightly tests passed with 108/108, and all self-tests passed with 130 groups and 1,211 tests (no skips). `tools/tests` has 201 items. In kirimasim `97d5b0001e7c`, smoke passed 107/107 (lowering 938 times, simulation 2,371 times, exit codes 0/1 occurred 1,561/810 times), nightly passed 107/107 (simulation 2,719 times, 1,903/816 times), and abnormal terminations occurred 0 times.

The following items remain unverified.

- Execution on Linux. This can be seen in Actions after pushing. Formal verification and image SoC tests are included in all self-tests and are executed in Nightly. (Addendum: The first three Nightly runs failed due to formal verification tests.) It passes after the fix. See [The section below](#nightly-formal-fix-20261110). )
- kirimasim's nightly runs only on macOS builds. We did not run this on GitHub Actions. Output comparison with Icarus is also not performed.
- Formal verification is a proof on the logical model. It does not include physical metastability.
- Clock condition 2 is a single ratio. Not all ratio tests. `check_tb_races.py` uses text search and does not guarantee all numbers.

<a id="nightly-formal-fix-20261110"></a>

## Fix for nightly multi-clock formal verification (2026-11-10)

In GitHub Actions nightly verification `42737039795` (and `42418277397`, which includes the same failure), three formal proofs for self-test `local-uvm-multiclock` failed because they could not read `task/model/design_prep.il`.

The cause was that the test launched `yowasp-sby` directly, and its internals searched for `yosys` and `yosys-smtbmc` on the PATH. The local run passed because Yosys was installed system-wide. The CI self-test put only wrappers such as `yowasp-yosys` on PATH and lacked the unprefixed `yosys`. Consequently, the `prep` stage of `sby` did not finish and produced no output artifacts.

The test explicitly directs `YOSYS`, `SMTBMC`, and `WITNESS` to `yowasp-yosys`, `yowasp-yosys-smtbmc`, and `yowasp-yosys-witness`, and includes sby's standard output and standard error in the failure message if there are no artifacts. All 14 `local-uvm-multiclock` tests passed with a CI-like PATH that excluded the unprefixed Yosys executable. The same 14 tests also passed with the normal PATH. We had not yet rerun GitHub Actions.

Update on 2026-11-11: scheduled Nightly verification run `42923645700` passed at `db8e657`, which includes the fix. Since all self-tests treat skips as failures, the three formal proofs and the tests for the same edge of the image SoC were actually executed and passed on Linux. Nightly passed for all 108 examples, as did the checks of the report. The Nightlies that failed were `42418277397`, `42529177368`, and `42737039795`, three times in total. The scheduled Kirimasim latest run `42927683689` on the same day also passed (kirimasim `7de185f776a1`). UVM status was unchanged: lowering `local-uvm` still stops at the same associative array.

<a id="repository-review-20261111"></a>

## Repository review and corrections (2026-11-11)

We reviewed `c6a2831` in three parts: tools and CI, the six examples changed since 2026-11-07, and documentation consistency. Before fixing each finding, we reproduced it or verified it by inspecting the relevant code.

### Issues found and fixed

| Issue | Fix |
| --- | --- |
| When the core accepts an interrupt while a load issued to the bus is waiting for a response, the core cancels that load, but [`cpu_ahb`](examples/local-image-soc/rtl/cpu_ahb.sv) continued executing the cancelled access to completion and returned its response to the handler's first load. In the NIC SoC `bytes128-wait/drop-irq`, the handler read the value of DROP_COUNT as STATUS and wrote it to W1C. | [Core](examples/local-riscv-iss/rtl/rv32i_core.sv) waits for interrupts until accesses issued to the data memory complete. Core mutation 17 omits this stall |
| The NIC SoC firmware passed over the above error. This is because it only required that the state seen by the handler include the DROP bit. | It requires only DROP. We verified that `bytes128-wait/drop-irq` fails in the pre-fix RTL. We added NIC SoC mutation 6 (core mutation 17). The configuration with wait states detects it as `NET_SOC_COMPLETION`. JUnit has 53/57 items. |
| The NIC SoC's `ownership/w1c-keeps-buffer` counted even without owning the buffer. | Count only when owned and RX_DONE is asserted |
| [`check_tb_races.py`](tools/check_tb_races.py) previously read a block of the form `always @(posedge clk) if(...) begin … end` only as far as the first `;`. Across the 114 testbenches, 17 blocks had this form. A report of zero findings therefore did not cover those blocks in full | Read the entire statement (if/else, loop, case) Added one test |
| The fixed detector found 7 cases across two testbenches In [`memory_order_tb.sv`](examples/local-memory-order/memory_order_tb.sv), two blocks ran on the same edge. One read the ledger that the other wrote with `=`. [`core_tb.sv`](examples/local-riscv-iss/tb/core_tb.sv) had another block at the same end reading the `running` at the stopped end | The former is a model task called after the ledger update. The latter uses non-blocking assignments for `running` and `dmem_ready`. There are zero detections. |
| In the multiclock proof, the test that broke the synchronizer chain failed an auxiliary invariant. It had not demonstrated that the target assertion itself could fail. | Add a breaking test that satisfies all auxiliaries while breaking only the target, and verify that the failed assertion is only on the target line. |
| [`run_selftests.py`](tools/run_selftests.py) does not handle SIGINT and waits for the running group to end on Ctrl-C. | Stops like SIGTERM and returns 130. The test runs with both signals. |
| The evidence for Nightly and Affected did not include `preflight.json`. | Added to the upload list. |
| The document count and status were outdated. The corrections cover JUnit counts in the examples index, the number of multiclock conditions, the self-test total, the kirimasim version and CI status in the WSL handoff, the results-page heading, one broken link in this document, and two items still described as pending | Corrected to the current values and added supplementary notes. |
| The imported `Makefile` (removed on 2026-11-13) retained the absolute path of the source working environment. | Changed to only the executable file name. The runner for this example does not use this variable. |

### Checks

Executed on macOS arm64.

- The six examples sharing the core (`local-riscv-iss`, `local-riscv-traps`, `local-branch-predictor`, `local-load-store`, `local-image-soc`, `local-network-soc`) and `local-memory-order` passed in smoke and nightly.
- Lint confirmed that the warning contents did not change, and reflected only the hashes of the two modified files into the baseline.
- Of the 130 self-test groups (1,213 cases with no skips), 129 groups passed. `tools/tests` consists of 202 items. The single failure is in `local-spice-cosim`, because the ngspice preparatory items remaining on this machine do not run. The same failure occurs even when changes are reverted, so it is not due to the current changes, but this group has not been verified locally.
- The 461 documentation checks passed, and `check_tb_races.py` found zero candidates in 114 testbenches.

### Outstanding fixes and unverified behavior

- A documentation failure caused the Nightly workflow to skip all subsequent self-tests and example runs. The job still reported a failure, but it produced no circuit results for that night. We left this unchanged because it would require modifying the workflow configuration. (Addendum: Fixed on 2026-11-12. All self-tests and all examples in Nightly, and self-tests in Quality/tools, run even if previous checks fail, provided environment preparation succeeds. If any of them fail, the job fails. Tests verify the workflow configuration. It has not been exercised by deliberately failing a check on GitHub Actions. )
- We did not run smoke and nightly for all examples, run on Linux, or test with kirimasim. This can be seen in Actions after pushing.
- The issue of withdrawn accesses does not occur in the single-core example where the interrupt line changes upon store completion. Only one NIC SoC scenario and one mutation check interrupts during a wait. The image SoC has no scenarios targeting this situation. (Added: 2026-11-12 to the image SoC. See the paragraph below. )
- The review did not execute `local-vci-soclib`. Mutations 4 and 5 were only read and verified.
- The review did not read through some tools such as `tools/verification_plan.py`, examples unchanged since 2026-11-07, and most of `docs/method/`.

On the same date, 2026-11-12, I also reconciled two descriptions that appeared to conflict due to differences in counting methods. Both the "7 aggregated, 12 total formal examples" of [List of examples](examples/README.md) and the "`formal` 13 lines, 9 aggregated lines" of the kirimasim case are correct values. In the registration table types, `formal` includes one line for a child task, and `aggregate` includes two lines for common lint. I recorded this mapping in the list of examples.

On the same date, 2026-11-12, I enabled verification of "interrupts during wait" in the image SoC. We first carried core mutation 17 into the image-processing SoC as mutation 5. The existing scenarios missed it in both configurations. This is because whether a withdrawn response reaches the handler's load depends on the interrupt timing. [Testbench](examples/local-image-soc/tb/image_soc_tb.sv) now checks every cycle that once the CPU issues an access, it holds the access until the response (`SOC_CPU_HOLD`). Mutation 5 is detected with this label in both configurations. Added a scenario `irq-during-read` where APB is also read in the wait loop, and the observation target `irq/waits-for-access`. Both configurations achieve this goal during normal execution. The request catalog has 37 goals, JUnit has 44/48 items, self-tests have 13 items, and total self-tests have 1,214 items. On macOS arm64, the smoke and nightly tests for this example, lint, 202 items of `tools/tests`, and document inspection passed. The NIC SoC testbench does not include the same hold check.

Subsequently, the same hold check was added to the NIC SoC [Testbench](examples/local-network-soc/tb/network_soc_tb.sv) (`NET_SOC_CPU_HOLD`). Previously, only the configuration with wait states detected mutation 6. A firmware check reported it as `NET_SOC_COMPLETION`. Now, in both configurations, the withdrawal itself is detected as `NET_SOC_CPU_HOLD`. As a result, there are no longer mutations that independently exercise the firmware check that "the state seen by the handler is only DROP." As confirmed on 2026-11-11, this check fails on the pre-fix RTL. With the addition of the observation target `irq/waits-for-access`, `drop-irq` is achieved in both configurations. The requirement catalog has 22 targets; JUnit has 54 out of 58 items. On macOS arm64, this example passed smoke, nightly, its self-tests, `check_tb_races.py`, all 202 tests in `tools/tests`, and the documentation checks. We did not run on Linux or kirimasim or run the full set of examples.

<a id="wider-review-20261112"></a>

## Review and corrections for the remaining scope (2026-11-12)

We divided the material not examined in [Previous day's review](#repository-review-20261111) into seven areas and reviewed them. The groups cover buses and protocols, memory/DMA/CDC, CPUs and systems, formal and static analysis, UVM/coverage/host models, the common runner and method examples, and documentation. I verified each comment by reproducing it with an RTL containing the error or by reading the relevant section, then made the corrections.

No DUT defects were found. What was found was a lack of stimulus and checks, such that verification passed even when errors were injected.

### Items that passed even when errors were injected

The "verified error" is one that was temporarily inserted into the RTL, passed before the fix, and failed after the fix.

| Example | Items not verified | Fix |
| --- | --- | --- |
| `local-spi` | The edge for sampling MISO in modes 0 and 2 | The testbench outputs the inverted value after the sampling edge. Mutation 5 was added to read on the opposite edge. |
| `local-axi-reorder` | Even if `release_enable` is lowered, the output response must be held. | Stimuli to lower the signal while a response is output, and mutation 5 to retract it, were added. |
| `local-address-map` | The timer's MATCH is compared using only the lower 16 bits. | We added stimulus that matches a MATCH value with its upper bits set. |
| `local-credit-link` | Do not send when the credit for the channel prioritized by round robin is 0. | Applied fixed stimulus to create that state. It never occurred in smoke. |
| `local-packet-crc` | Acceptance requires both `s_valid` and `s_ready`. | Applied beats while holding the result, and data without valid. |
| `local-cache-dma` | Do not accept requests while processing or waiting for a response. | Continue issuing other requests during the wait. |
| `local-dma`, `local-stream-dma`, and `local-dma-ownership` | AXI ID and length must not be undriven (X/Z) | Changed comparison to `!==`. With `!=`, comparing a value containing X did not produce a definite mismatch, so the check did not fail |
| `local-dma` and `local-stream-dma` | Rejection of transfers with excessive length and those that go out of bounds | Added fixed cases for maximum length, maximum length + 1, and transfers exceeding the boundary |
| `local-stream-dma` | Do not issue completion before the B response | Verify the number of responses while completion is issued (`STREAM_RESPONSE`) |
| `local-retry-link` | The transmitter must ignore inputs while not ready | Applied stimulus that continued to output the next frame during line wait states |
| `local-counter-snapshot` | Rejection of writes to the read-only COUNT | Added writes to both words |
| `local-uvm-random` | Detection of mutation 3 is independent of the seed | The fixed plan wrote the same data to all addresses, so it was changed per address Seed 18 had missed it |
| Four examples in RISC-V | Load and store based on the register written immediately before | Added to the fixed instruction sequence |
| `local-riscv-traps` | Overlap of MRET and prediction, cancellation of prediction immediately after a trap, CSR instruction immediately after a load, and mtval being 0 for interrupts | Added to the fixed instruction sequence and handler |
| `local-progress` | Do not allow access to sources that were not requested | We added `ap_requested` (13 conditions) |
| Format of `local-divider` | `out_valid` goes low after passing the result, condition of `in_ready` | Added `ap_release` and `ap_ready` (15 assertions) |

For `local-progress`, `local-divider`, and prediction immediately after a trap in `local-riscv-traps`, I relied on the reviewer's results for the same fixes and independently checked only the post-fix passes.

### Other fixes

- **Shared runner** requires a waveform file both for a pass and for a mutation to count as detected. Before the fix, a run could pass without a waveform. The runner previously required exactly four mutation types. It now lets each example declare its own set in `MUTANTS`.
- **Test of judgment rules**: Added a test to verify the judgment of a single execution (exit code, completion line, label) in a table. Previously, the self-test passed even if the judgment rules were removed. Added tests for `Evidence.finish()` returning failure and for the number of JUnit failures.
- In **`local-uvm-hierarchy`**, a continuous assignment drove an interface variable that also had an initializer. We changed it to `always_comb`. Verilator accepts it, but Icarus rejects the same form.
- **`local-axi4-formal`**: The cover for "W-precedence" was satisfied by inputs alone. Added the condition that W waits without being accepted.
- **`local-cdc-bridge`**: Reset deassertion sometimes overlapped with the rising edge of `pclk`. Deassert while each clock is low.
- **Self-test of `local-sta`**: Failed depending on the directory in which it was executed.
- **`local-mxfp4`**: Changed matching of pass rows to full-line matches.
- **Documentation**: in the IEEE 1800 case study, the interpretations of Reactive region ordering in clause 4.5 and of `always @*` in 9.4.2.2 were incorrect. Verified and corrected the upstream correction (`f0908394`). We also corrected outdated descriptions of work as pending, the self-test counts, and the virtual-environment path for formal verification. The initial 11 self-tests were 136 cases, not 132.

### Checks

Executed on macOS arm64.

- All 25 modified simulation examples (32 jobs) passed both smoke and nightly in their final form. `local-uvm-random` passed smoke with seeds 17, 18, and 19; `local-uvm-hierarchy` passed smoke. The 3 formal examples (`local-progress`, `local-divider`, `local-axi4-formal`) passed with the default configuration.
- All self-tests passed with 130 groups and 1,218 items (no skips) in the final state.
- Lint confirmed that the warning contents did not change, and reflected the hashes of the modified files into the baseline. `check_tb_races.py` reported zero findings, and the documentation checks passed.
- `local-spice-cosim`, which could not be verified locally with `ba559a3`, passed after rebuilding ngspice.

### Outstanding fixes and unverified behavior

- We did not run the complete smoke and nightly suites locally. This is because the preparation items for OSS CAD Suite and SystemC were removed. This can be seen in Actions after pushing. Linux and kirimasim are the same.
- The shortage of tests in the common runner has only been partially filled. Aggregation of host, native, and formal runners, along with nine guards in `verification_plan.py` and several guards in `regression_report.py`, remain undetected by self-tests even if removed. No errors have been found in the current judgment. (Addendum: I fixed them on the same day.) I added a total of 44 tests to the common, search, host, formal, and native runners, as well as to `verification_plan.py` and `regression_report.py`. Each test verifies that it fails when the corresponding rule is removed. Of the 113 variations tried, 112 failed; the remaining one does not produce a state that the actual execution function creates, so no test was added for it. This work revealed that the formal runner passes an empty plan, so I fixed it to reject such plans. The total self-tests consist of 130 groups and 1,262 items, with `tools/tests` containing 218 items. For the formal runner, it remains that JUnit does not report a failure when the only deficiency is insufficient coverage. This does not occur in actual examples. )
- `local-bus-formal`, with `ahb-wait3` and `axi-delay2`, reaches only one write and its read at depth 12. The depth is unchanged; the range was written in the README.
- The reduction of `local-failure-reduction` uses a mutation that reproduces with any single beat, so it always results in one operation. It was only written in the README and has not been fixed for bugs that require a history.
- The RISC-V testbench does not compare the value on the store bus with the data memory at the time of stopping. Errors in stores that subsequent loads do not read are not visible. (Update: Later the same day, we added a comparison of all 256 data-memory words at halt against the ISS's final memory (`ISS_MEM`). The four cases using comparison with the ISS pass in smoke tests. The fixed instruction sequence contains one store that a subsequent load does not read. When the testbench dropped a write to this word, the fixed instruction sequence passed without the comparison. Enabling the comparison made it fail at `ISS_MEM`. Among the errors injected into the core, none was detected exclusively by this comparison. )
- Two cases remained untested: interruption during PROGRAM in `local-descriptor-dma` and comparison of the final read in `local-mbist`.
- There are files that reviewers did not read in detail. These include the latter portions of the `local-apb-irq-coverage`, `local-apb-uart`, and `local-arbiter` runners, most of the `local-mxfp4` RTL, the `local-liveness` proof (the local tools were unavailable, so we did not run it), and about 400 lines of individual entries in `simulator-differences.md`.

### Results in Actions (added 2026-11-12)

The changes in this section span three commits: `fc00b39`, `e36f87c`, and `728d63c`. All three passed Quality, Affected verification, and Kirimasim latest triggered by push. The Affected verification workflows for `fc00b39` and `728d63c` ran smoke for all 108 examples.

The scheduled Nightly verification workflow `43130080782` also passed for `728d63c`. The suite includes all self-tests (any skip fails the suite), nightly runs of all 108 examples, and validation of their reports. This verified the previously unconfirmed full smoke and nightly suites and their execution on Linux. The scheduled Kirimasim latest run `43134667106` on the same day (kirimasim `cae3134e4c1a`) also passed all 107 configurations. The UVM status was unchanged. Lowering remained unsupported for `local-uvm`.

GitHub Actions did not run the kirimasim nightly suite. Output comparison with Icarus is also not performed.

<a id="external-review-20261113"></a>

## Response to external review comments (2026-11-13)

Received an external review targeting `23eab6e`. The review was conducted using Icarus Verilog 12.0 and slang 12.1 on Ubuntu 24.04, yielding 8 comments. The scope of responses is as follows:

- **Detection of mutation 5 depends on the seed (finding 2)**: Mutation 5 (`SOC_CPU_HOLD`) in [Image SoC](examples/local-image-soc/README.md) survived seeds 21, 777, and 90210. Reproduced with seed 21 even on the fixed Icarus 14 series. This was because whether an interrupt arrives during an access hold was left to the memory wait determined by the seed. The 2026-11-12 statement that both configurations detected the fault referred to the default seed, 17. [Testbench](examples/local-image-soc/tb/image_soc_tb.sv) stops the CPU from waiting for a RAM access to write the last pixel in scenario 9, and makes the CPU wait for one cycle for the interrupt. All 13 review seeds (1, 2, 3, 5, 8, 13, 17, 21, 34, 55, 89, 777, and 90210) passed and detected mutation 5. The 3 seeds previously missed are verified with [Self-tests](examples/local-image-soc/tests/test_seed_independent.py). [NIC SoC](examples/local-network-soc/README.md) uses the same mechanism. It passed with 20 seeds (4, 6, 7, 9–12, 14–16, 21, 100–106, 777, and 90210), but detection has not been made deterministic.
- **Incorrect failure in Icarus 12.0 (point 3)**: We found 12 checks across four testbenches that passed concatenations to `$isunknown`. Replaced with the same construct as other testbenches: `(^{...})===1'bx`. Icarus 12.0 is not available locally, so passing in 12.0 is based on the reviewer's report. Wrote the version used for verification in [README](README.md#run-your-first-simulation).
- **README history (point 5)**: We moved the dated history from the README to [End of this document](#readme-history-20261101). This document has not been split.
- **`CLAUDE.md` (Comment 6)**: Added [CLAUDE.md](CLAUDE.md) and placed the key points of the work commitment.
- **RTL coding style (Comment 7)**: Instead of aligning them, I wrote the policy in [README notes](README.md#notes). RTL files without `` `timescale`` were 80, not 97 (out of 107 files).
- **Minor points (Comment 8)**: Fixed the character overlap in the two figures (`spice-rc-loop.svg`, `observation-order.svg`), rendered them, and verified. Removed worker-perspective phrasing from the record of incorporating mxfp4.

- **Non-public mxfp4 content (Comment 1)**: Reduced the 106 files of `examples/local-mxfp4/upstream/` to 28 files: 17 RTL files used by the runner and 11 plain SV testbench files. Excluded 78 files: specification, diagrams, UVM environment, reproducer, README, and Makefile. The 7 lint runs performed by the Makefile are executed by [Runner](examples/local-mxfp4/run.py) with the same targets and options. Changed links to the non-public repository to non-link descriptions. The excluded files remain in the history prior to this commit. The history has not been rewritten.

The following points have not been addressed.

- We did not reformat code that places multiple statements on one line (finding 4). Doing so would change line numbers in the lint baseline and require rerunning every example.
- Both Cadence URLs also returned HTTP 403 from this environment, so we could not verify their contents. A mechanism to update the Actions version has not been implemented.

The self-tests now total 130 groups and 1,263 items (14 items for the image SoC). On macOS arm64, the full self-test suite, smoke tests for the four changed examples, the image SoC nightly, lint, `check_tb_races.py`, and the documentation checks all passed. We did not run on Linux or kirimasim or run the full set of examples.

<a id="gate-timing-20261120"></a>

## Example of gate-level simulation with delays (2026-11-20)

Added [Gate-level simulation with delays](examples/local-gate-timing/README.md). Previous [Example of a post-synthesis netlist](examples/local-gate-sim/README.md) had no delays and did not handle SDF and timing checks. The new example runs the same testbench in three configurations: RTL, netlist without delays, and netlist with SDF. STA passes, and three types of errors that fail only with SDF are verified: specification of an old multicycle path, a false path to a slow input, and analysis with an ideal clock.

- **Preliminary check**: With `-gspecify -ginterconnect -Tmax`, Icarus Verilog 14 applied the path delays from the SDF produced by OpenSTA. The implementation did not support `$setup`, `$hold`, or the SDF `TIMINGCHECK` section. For this reason, the flip-flops in the cell models for instructional purposes check their own data inputs, and the limits are read and set from the SDF by the runner.
- **Period**: Derive the period from OpenSTA measurements so that the check remains valid if the Yosys version changes synthesized delays. It was 1.75 ns on my end (the multi-cycle path delay plus setup is 3.28 ns).
- **Mutation**: All three pass STA under the given constraints, and the `rtl` and `gate` configurations also pass. With SDF, the three cases are detected by `MC_DATA`, `MC_DATA`, and `MC_X`, respectively. With constraints that correctly represent the mutations, STA reports setup violations of −1.55 ns and −0.10 ns and a hold violation of −0.05 ns. The runner requires both of these. Mutation 1 produced an incorrect result in 70 of the 74 operations driven by random stimulus.
- **Shared runner**: Added the `iverilog_options` hook that returns compile options for each configuration. The behavior of the undefined example remains unchanged.
- **Registration**: The integrated plan now had 134 registered entries and 112 root jobs, and shared lint covered 380 configurations. This example uses Yosys and OpenSTA, so it is not included in examples run with kirimasim.

On macOS arm64, the example passed smoke, nightly, and five smoke runs with different seeds. The full self-test suite (134 groups, 1,319 tests, including 18 for this example), lint, `check_tb_races.py`, and documentation checks also passed. We did not run on Linux or run the regression for all examples.

Items not verified are described in the example README under "Verification Scope". Delays are constants of a fictional library; wiring delay is 0, and there is one corner.

<a id="tmr-force-20261120"></a>

## Correcting `force` in the TMR comparison testbench (2026-11-20)

The Kirimasim latest workflow at `aae9fdf` failed with 109 of 110 examples passing. Three comparison configurations of `local-tmr` failed to compile. This occurred because [Comparison testbench](examples/local-tmr/tb/tmr_compare_tb.sv) applied `force` to a variable bit-select. IEEE 1800-2023 section 10.6.2 does not permit this; kirimasim treats it as an error, while Icarus Verilog accepts it. We did not open an issue because this was not a kirimasim bug.

The fix applies `force` to the entire variable in replica 0. The injected value fixes bit 0 and takes its upper bits from the fault-free replica 1. On macOS arm64 with Icarus Verilog, smoke, nightly, the self-tests, `check_tb_races.py`, and the documentation checks all passed for this example. It has not been executed locally with kirimasim; verification will be performed in Actions.

The SHA-256 digest for the UVM download also failed to match in that run. Retrieving from the same URL on 2026-11-20 matched the recorded values. The distribution was unchanged, so the failure was attributed to the download attempt.

<a id="readme-history-20261101"></a>

## Additional history moved from the README (2026-11-01 to 2026-11-02)

On 2026-11-13, the dated history that was under 'Select by field' in the README was moved here. The counts are those recorded at the time. Refer to [Counts and run history](examples/README.md#counts-and-run-history) for the current count.

The expansion on 2026-11-01 added UVM multiple incomplete and unordered responses, automated mutation and equivalence, fairness, a progress proof assuming no deadline, and change-based regression selection. It also provides bulk environment preparation and diagnosis, document inspection, and CI at change time and nightly. The links above describe the required environment, pass criteria, and limitations for each example. [Record of additions and re-verification](#advanced-verification-20261101) records the original results.

The subsequent repository-wide review corrected the pinned-UVM check, invocation counts and verified-status reporting in change-based runs, evidence for external tools, and process termination on macOS. The modifications are summarized in [Overall review records](#evidence-review-20261101). For the maintenance history of the glossary and FAQ, refer to [Document review confirmation records](#documentation-refresh-20261101).

As an image processing domain, we added a Sobel IP that uses history for two lines and a small-scale SoC that actually connects CPU, ROM, RAM, AHB-Lite, APB, and AXI4. You can learn separately about individual operations, boundaries, and waits, and from ROM boot through DMA, IRQ, and CPU result verification. Refer to [Addition records for image processing IP and SoC](#image-soc-20261101) for the latest execution conditions and verification results.

Added an ARP/UDP echo IP handling non-stoppable RX and full frame discard, and an SoC with a NIC where the CPU generates responses, to the networking domain. Also linked to existing switches, credits, CRC, retransmissions, and DMA. The checks exclude the PHY and conformance to the entire standard. We explicitly document [Scope and verification records](#network-20261101).

Added TMR control registers and an FDIR subsystem with ECC and watchdog to the aerospace and high-reliability systems domain. You can learn separately about single-fault protection, out-of-guarantee limits, cancellation and output inhibit during anomalies, and recovery with checks. See [Verification procedure](docs/method/aerospace-verification.md) for aviation and space assurance activities and the scope of RTL verification, and [Additional records](#aerospace-20261101) for run conditions.

At the robotics milestone (125 registered items and 103 root jobs), the archived results of all 103 macOS nightly jobs passed a fresh audit against the current inputs. These included all 12 existing formal examples, with 23 configurations and 175 tasks. We also reran all 1,028 self-tests in 124 groups and 408 documentation checks, all of which passed. On Linux, smoke tests for all 103 jobs were newly executed and succeeded through audit. The current plan comprises 130 registered items and 108 root jobs. Refer to [Counts and run history](examples/README.md#counts-and-run-history) for the latest counts.

The two motion-control examples available at the time also passed comparisons in Verilator for 34 cases, comprising 25 normal cases and nine mutant cases. Linting the 12 configurations for motion control produced zero warnings, and the existing 487 findings remained unchanged.

For the robotics and motion control domains, unit examples for complementary PWM and quadrature encoders were added, along with a single-axis closed-loop example driving a simple Plant with actual PWM output. Automatically verify fixed-point PI, tracking window, load fluctuations, stop/resume, and deadline violations. See [Verification procedure](docs/method/robotics-verification.md) for the respective scope of the normalized model and hardware evaluation, and [Additional records](#robotics-20261101) for execution conditions.

Added small ECUs that combine communication protection using CRC, Data ID, and sequence numbers with window watchdogs and communication deadlines in the automotive field. Automatically inspect invalid data discard, race conditions between faults and reflections, cancellation of incomplete commands, and permission for resumption. In automotive applications, it addresses both reliability and functional safety to mitigate risks during faults, considering long-term use and conditions such as temperature, power supply, and vibration. [Roles of reliability, quality, and functional safety](docs/method/automotive-verification.md#reasons-for-prioritizing-reliability-in-in-vehicle-systems) and [Additional records](#automotive-20261103) explain what the exercises verify, how component and environmental evaluations complement them, and how the checks relate to automotive standards.

In final review, we fixed two gaps: input changes during a self-test could go undetected, as could a document resaved after parsing but before its input hash was recorded. Updated the summary guide and domain-specific inspection tables, enabling random verification to be selected directly from objectives and learning items. Recorded reproduction test, input version, and execution scope in [This additional revision](#final-review-followup-20261102) and [Previous confirmation record](#final-review-20261102).

## Asynchronous verification organized as a separate domain (2026-11-18)

Added [Verifying asynchronous crossings](docs/method/asynchronous-verification.md) and placed it under the README's objective-based, learning-item, and domain-based entry points. Starting from the existing CDC/RDC and delay-injection procedures, the guide organizes the review into ten items covering the inventory of crossings, synchronizers, pulse and multibit transfers, reconvergence, asynchronous FIFOs, resets, stop and restart behavior, and physical checks. Mapped to templates for the glossary, FAQ, and scope, as well as to existing execution examples.

The discussion of reconvergence separates independently synchronized copies of one signal, related controls, control and data, and reset deassertion. For each, it identifies the conditions that change relative arrival times and the downstream result to check. The asynchronous FIFO organizes Gray-coded pointers, full/empty including synchronization delay, wraparound, discard and recovery at reset, and actual memory and physical constraints. We identify the 18 existing IRQ/CDC goals and the FIFO example's shared reset and fixed synchronizer depth separately from the additional verification still needed. There are no changes to the RTL, runner, requirement catalog, or registered job counts. Primary sources refer to the Accellera, AMD, and Altera documents in each section.

The glossary supplements the definition of reconvergence and references to the FAQ, adding synchronizers, multiple synchronizers, data integrity, pulse stretching, toggle, req/ack, bus skew, and timing exceptions. The FAQ adds 10 questions (Q128–Q137) on the meaning and testing of reconvergence, short pulses and multi-bit transfers, FIFO flags, Gray values, one-sided reset, RDC on the same clock, clock relationships, and false paths. Existing question numbers are maintained, and navigation proceeds from the initial question-by-question guide and table of contents to the CDC section and then to new questions.

<a id="dft-lbist-20261118"></a>

## Added DFT procedures and parallel LBIST instructional materials (2026-11-18)

Added [DFT verification workflow](docs/method/dft-verification.md) and [LBIST example](examples/local-lbist/README.md). Comparisons with the existing scan/ATPG, MBIST, and JTAG examples explain test-mode entry, execution, observation, exit, and recovery, as well as fault classification, coverage denominators, and the extra work required for physical scan, OCC, at-speed testing, test power, and ATE. The README, glossary, and FAQ now also include entry points and explanations.

LBIST is new RTL that applies the lower 4 bits of an 8-bit PRPG to small combinational circuits and compresses the 4 outputs into an 8-bit MISR. Executes 16/32 patterns and verifies seed and expected signature retention, rejection of zero seed, restart during execution, comparison including final response, and isolation of abort and normal outputs. The example covers 17 goals, four mutation types, and eight specified stuck-at output faults. Flipping a response twice can produce the same signature. A separate diagnostic observes the actual response differences in this aliasing case. It does not count toward normal coverage.

The Icarus Verilog 14.0 development build passed smoke and nightly for both configurations, all 10 self-tests, and an integrated smoke run combining this example with the three existing DFT examples. These results do not establish production scan insertion, detection coverage for all physical faults, X masking, behavior with physical test clocks, or manufacturing-test results.

Registered in the overall runner, change-impact dependency ledger, and common lint; the current integration plan has 131 registered items and 109 root jobs, and the common simulation has 59 examples and 126 configurations. Automatic selection for kirimasim now covers 81 examples in 108 configurations. We did not run them with kirimasim in this round. We preserved the earlier measured results for 80 examples and 107 configurations.

## Guidance for writing specifications and synthesizable RTL (2026-11-18)

We added [Writing an LSI specification](docs/method/lsi-specification-writing.md) and [Specification template](docs/templates/lsi-specification.md) at the start of the README's guide by purpose. The guide distinguishes design intent, requirements, environmental assumptions, and implementation constraints. It covers organizing chapters by function and contract, requirement IDs, acceptance, results and timing, boundaries, contention, errors and recovery, the CSR source of truth, figures and tables, open questions, and change control. A worked example uses set priority in an interrupt register to trace design intent through requirements, event timing, and verification items.

As a subsequent purpose-specific item, [Synthesizable RTL guidelines](docs/method/synthesizable-rtl-guidelines.md) has been added. Combinational and sequential processing, width and signedness, latches and multiple drivers, clock and reset, FSM and X, memory, initial values, and parameters are organized, with implementation dependencies for ASIC and FPGA separated. This does not establish that all existing RTL already conforms to the new conventions. Cross-references are also added to existing verification procedures, item creation examples, entry sheets, the glossary, and the FAQ. There are no changes to the RTL or the registration job.

The two examples of counters and combinational logic published in the description rules were compiled and simulated with Icarus in 8 combinations of widths 1, 8, 16, and 32, with zero warnings from Verilator 5.052, and general synthesis with YoWASP Yosys 0.70 confirmed no latches. This is not the result of mapping to specific technologies or executing STA. The example specification and template are documentation proposals. They do not record approval of a product specification or changes to the existing catalog.

<a id="video-async-20261118"></a>

## Added an image pipeline with an asynchronous FIFO (2026-11-18)

Added RTL to [Runnable example](examples/local-video-async/README.md) to drive color key, YCbCr→RGB, straight alpha compositing, and fixed-timing display in 4 clocks. Three Gray-pointer asynchronous FIFOs carry pixel and control packets that are 58 or 26 bits wide. Keep background and alpha, SOF/EOL in the same entry, and do not remove transparent pixels. The existing 8-bit FIFO has not been modified.

For the default three frames of 64×32 pixels, compare every pixel against an independent integer reference model in Python. The checks cover standalone FIFOs of depth 4 and 8, simultaneous reads and writes, stream bubbles and stalls, a 22 ns processing clock and 20 ns pixel clock, and changes to the processing period. They also check underflow when input stops or slows to 80 ns, a black output that preserves sync timing, and restart with a new generation after a midstream reset. Save the image PPM, pixel and occupancy CSV, waveforms, and source/generated input hashes.

On 2026-11-18 and 2026-11-19, all 20 smoke and 22 nightly cases passed with Icarus Verilog/vvp 14.0 (development build `s20260301-411-gca6b8d376`). We also verified a separate run with 23×11 pixels, modified period, phase, and depth, and seed 123. The 13 self-tests include reproduction with the same seed, image modification, and negative cases involving arithmetic coefficients, Gray code, removal of a transparent SOF, and X data. The 21 configurations of the new RTL have zero lint warnings in Verilator 5.052.

This verification covers the scope of RTL functionality and protocol. We did not evaluate metastability, static CDC/RDC analysis, physical placement of synchronizer flip-flops, Gray-bus delay or skew, a physical memory macro, a PLL, a physical display interface, synthesis, place-and-route, or hardware. We did not run the testbench on other simulators.

<a id="ram-ports-20261119"></a>

## Added verification of RAM port configurations and Word/byte address validation (2026-11-19).

Added [Runnable example](examples/local-ram-ports/README.md) for single port, 1R1W/simple dual port, and 2RW/true dual port. The checks cover synchronous reads on a common clock, 32- and 64-bit accesses, byte enables, conversion between word indices and byte addresses, range and alignment, first and last addresses, a depth of 13 words, and contents retained across reset. Compare READ_FIRST, WRITE_FIRST, and NO_CHANGE for reads and writes to the same address; valid double writes are rejected by both.

The Python model builds expected values from a byte array independently of the RTL's address-bit selection. Write on the Word side and read on the Byte side, and also verify the reverse. Examine side effects of writes on error by re-reading. The example also demonstrates two faults that ordinary readback can hide. A one-to-one address swap cancels when reads and writes use the same faulty mapping, and at base 0x100 wraparound can hide a missing base subtraction. Comparison against the native word port exposes the swap, and the 0x108 base configuration exposes the missing subtraction.

On Icarus Verilog/vvp 14.0 (development build `s20260301-411-gca6b8d376`), we ran the 12 standard configurations and 12 mutation types. All 38 smoke and 62 nightly cases passed. The 10 self-tests include known values, byte lanes, collisions, retention, reproducibility, limits of weak tests, and negative cases for X and asynchronous reads. All 27 configurations of the new RTL produced zero lint warnings with Verilator 5.052. You can proceed from the README, glossary, and FAQ to the execution examples.

This result covers the RTL functionality, requirements, and checker scope. The checks did not cover synthesis or inference of a physical memory macro, independent-clock collision windows, memory-cell faults, ECC/MBIST, static timing analysis, place-and-route, hardware, or running the testbench on other simulators.

<a id="memory-integration-four"></a>

## Added four advanced materials using RAM (2026-11-20).

Added the following example to [Entry point for the four lessons](examples/local-memory-common/README.md) by combining existing RAM, ECC, image, and CDC materials. Proceed from the root README's 'Select materials by purpose' to the field-specific list.

- In [Partial writes in ECC RAM](examples/local-ecc-rmw/README.md): Verify 32/64-bit SECDED, update of Byte enable and ECC regeneration after correction, waiting for the next request to the same word, priority of foreground requests over scrubbing, no change for uncorrectable errors, and RMW interruption. Python generates expected values from a fault-free byte array and separately managed fault locations.
- [Image double buffering](examples/local-video-double-buffer/README.md): Verifies a two-port synchronous RAM, separate clocks for drawing and fixed display, ownership transfer via toggle, switching at frame start, re-display of the completed image, and the new generation after coordinated reset. Python compares every pixel, every accepted input, and every display synchronization period. The run saves reference and observed PPM images and CSV traces.
- [An asynchronous FIFO with synchronous RAM](examples/local-sync-ram-fifo/README.md): Verifies read-out 1/2 stages, prefetch reservation and output hold, area release only after external consumption, widths of 1/8/32, depths of 4/8, fast/slow/simultaneous edge/phase difference, and mid-operation reset. The array of accepted writes becomes an independent expected value.
- [Unaligned accesses](examples/local-unaligned-memory/README.md): Verifies 32/64-bit, both endians, all start offsets and sizes, splitting into at most two words, byte enable, range checking, and that only the first half of an error and reset remain, using an independent byte array.

Each example is provided with RTL, a self-checking testbench, a Python runner, a requirement catalog, self-tests, and a Japanese README. The shared evidence helper reuses the existing process-result checks and verifies completion counts, mandatory goals, source-input versions, and waveforms alongside the exit code. A corrupted or incomplete image-comparison log does not count as detection of the intended mutation. The 21 new self-tests cover known byte values, every mutation, repeatability by seed, unknown values, incorrect expectations, altered image or sync data, invalid SOF/EOL, missing waveforms, duplicate counts, and unrelated abnormal termination.

On macOS arm64, Python 3.14.7, and Icarus Verilog/vvp 14.0 (devel, `s20260301-411-gca6b8d376`), executed the final smoke and nightly runs, both of which passed. Smoke uses seed 17; nightly uses 17/18/19. Across the four examples, JUnit recorded 54 smoke cases and 84 nightly cases. Both profiles detected all 16 types of deliberately faulty implementations. Distinguish between normal tests and intended mutations, and achieved all required targets in all typical configurations.

Saved evidence to `artifacts/memory-four-final-*-smoke-20261120/` and `artifacts/memory-four-final-nightly-20261120/`, which are outside Git management. Nightly executed four jobs from the root integrated runner and also cross-checked individual JUnit, plans, and source hashes. The representative smoke runs for all four examples used `--waves`. The image run saved reference and observed PPM files for frames 65–68, the full display trace and accepted-input trace as CSV, and a VCD in `fast-writer/seed17/`. The pixel bytes matched for all four pairs.

All 402 common lint configurations succeeded with Verilator 5.052, and the 22 new configurations had zero warnings. The existing 487 warnings were unchanged. We report zero warnings for the new examples separately from the absence of changes to the existing warning baseline. The registration table has 138 items and 116 root jobs; the RTL has 147 files and 148 modules. Registered common evidence aids in the dependency table, as well as the sharing relationships of the reset synchronization components used by the double buffer. These results do not represent a fresh nightly run of all 116 jobs.

Before the change, we also verified 462 documentation checks, the testbench race check (122 benches, zero findings), and the full self-test suite (134 groups, 1,319 tests). Because the default environment initially lacked coverage in the self-test, the test was re-executed with fixed Verilator, pre-prepared cocotb Python and formal environments, and ngspice paths specified, and it succeeded. The final documentation checks after the change are stored in `artifacts/memory-four-final-docs-20261120/` and the full self-test results in `artifacts/memory-four-final-selftests-20261120/`. Check for updates to inputs, including documents.

The checks cover RTL behavior, protocol operation, responses to faults, and the ability of the checkers to detect those faults. We did not run the testbench on other simulators or verify synthesis or inference of a physical memory macro, post-implementation STA, static CDC/RDC analysis, synchronizer flip-flop placement, physical constraints for the Gray bus or stable data, metastability, or hardware behavior. It does not claim guarantees for ECC with three or more arbitrary bit errors, nor atomicity for unaligned split writes as a whole.

<a id="pll-adc-pwm"></a>

## Added three tutorials on PLL, ADC, and PWM (2026-11-20)

[PLL lock acquisition and recovery](examples/local-pll-recovery/README.md) verifies PLL output response monitoring using an independent always-running clock, continuous lock confirmation, reset assertion during stop, and two-stage deassertion using the PLL clock. With two PLL configurations (slow/fast), verify that the `LOCKED` signal remains High even without lock, with a short lock notification, and during clock stop, and confirm resumption.

[ADC conversion control](examples/local-adc-conversion/README.md) uses an 8-bit ADC and two combinations of acquisition and conversion times. The checks cover the voltage at sampling, the conversion-completion time, every quantization boundary, repeated requests, waiting for a result, and reset during a conversion. Python computes the expected values from deadlines expressed in absolute cycles and the boundaries of voltage transitions.

[Center-aligned PWM and ADC](examples/local-pwm-adc/README.md) starts the ADC only during the upward count of the PWM. Cross-check 10/16 clock cycles, simultaneous reflection of two settings at the cycle start, startup suppression when disabled, re-triggering during result waiting, and the timing of capture and conversion. Reuse the ADC RTL and independent model from the unit test.

Three examples of 44 smoke tests and 56 nightly tests succeeded on macOS arm64, Python 3.14.7, and Icarus Verilog/vvp 14.0 development version (`s20260301-411-gca6b8d376`). In each profile, both configurations detected all 13 types of deliberately incorrect implementations. We saved the evidence in `artifacts/clock-adc-pwm-final-smoke/` and `artifacts/clock-adc-pwm-final-nightly/`. Per-case vectors, logs, `wave.vcd`, coverage, and JUnit results can be confirmed.

The three examples were registered for regression, and the dependency of PWM referencing ADC was also recorded. Common linting succeeded across all 408 configurations of Verilator 5.052, with zero warnings for the six new configurations. Verification covers the digital behavioral model and its surrounding RTL. We did not evaluate the physical PLL's jitter or lock characteristics, the ADC's accuracy or settling, the electrical characteristics of the PWM output stage, physical CDC/RDC, actual hardware, or other simulators.

<a id="pwm-spice"></a>

## Practical Exercise on PWM/RC and ADC Sampling Times (2026-11-20)

[Runnable example](examples/local-pwm-spice/README.md) observes the PWM RTL output, determines the linear RC voltage using the actual ngspice shared library, and reproduces the voltage to the existing ADC RTL with the same PWM settings. Two configurations use time constants of 47 µs and 100 µs with a 10 µs clock. Each compares the measured voltage with the analytical solution on every clock. We independently derive the ADC code from the voltage at the sampling instant and check both the conversion times and the number of conversions.

All 15 smoke and 19 nightly cases passed on macOS arm64 with Python 3.14.7, an Icarus Verilog/vvp 14.0 development build (`s20260301-411-gca6b8d376`), and pinned ngspice 47. The maximum voltage difference for the positive case is approximately 7.16µV, within the tolerance of 0.5mV. The runs detected a doubled resistance and voltage replay one clock too early, each in two configurations. With the PWM waveform unchanged, delaying sampling by 40 µs changed the last ADC code from 144 to 81 for the 47 µs configuration and from 113 to 89 for the 100 µs configuration.

We saved the evidence in `artifacts/pwm-spice-final-smoke/` and `artifacts/pwm-spice-final-nightly/`. The nightly run executed four jobs, including the existing ADC+PWM and ADC+SPICE co-simulation. `artifacts/pwm-spice-final-wave/` records a run with relative paths and seed 42. It includes the reference-versus-measured CSV, circuit, and waveforms. Cases specifying configuration commands with relative paths were also added to self-tests using the actual tool. There are 142 registered items, and the root job for the full regression is 120. This example reuses the existing RTL. Circuit models exclude the physical ADC's input loading and sample-and-hold circuitry and the physical PWM power stage.

<a id="pll-clock-quality"></a>

## Practical exercise on measuring the period, pulse width, and jitter of the PLL output (2026-11-20)

[PLL clock measurement exercise](examples/local-pll-clock-quality/README.md) reuses the existing lock and stall monitoring RTL. Measure TIE relative to the High/Low width, period, and nominal period, and the difference between adjacent periods, from the actual edge times of the clock generated by the testbench. At the start of the measurement interval, check lock, operating enable, and reset deassertion. Also check both boundary edges and count every stimulus row.

On macOS arm64 with Python 3.14.7 and the Icarus Verilog/vvp 14.0 development build (`s20260301-411-gca6b8d376`), both the 20 ns and 34 ns configurations passed. The runs comprised 16 smoke cases and 20 nightly cases. Both configurations met all seven goals and individually detected a short high pulse, a short low pulse, an excessive period, accumulating phase drift, and an excessive difference between adjacent periods. In the phase-drift case with a nominal period of 20 ns, the actual period remained 20.25 ns and the difference between consecutive periods remained 0 ps. TIE reached 1250 ps, exceeding the 1000 ps limit. At that time, lock, operation enable, and reset deassertion were all High.

We saved the evidence in `artifacts/pll-quality-final-smoke/` and `artifacts/pll-quality-final-nightly/`. In the nightly run, PLL recovery, PWM, and RC exercises were also executed in the same regression. We saved the VCD and a CSV of actual edges, recomputed the directed test's high- and low-pulse widths, period error, TIE, and adjacent-period differences from the CSV, and checked the boundary values. Direct negative-case execution also confirmed exit code 1 and `PLL_TIE`. The registration table contains 143 items and 121 root jobs. Measurement of the actual PLL's jitter distribution, phase noise, and electrical characteristics has not been performed.

<a id="review-additions-20261120"></a>

## Corrections and new domain-specific guides and verification examples following review (2026-11-20)

This record follows the batches of work arising from the 2026-11-20 review of commit `00fb0b1`. The local environment is macOS arm64, Python 3.14, Icarus Verilog 14.0 development version (`ca6b8d3`), Verilator 5.052, YoWASP version Yosys 0.70, OpenSTA 3.1.0, and ngspice 47. We did not test locally on Linux or kirimasim, or run the complete smoke and nightly suites locally.

### Batch 0: Correction of minor inconsistencies

| Item | What was fixed |
| --- | --- |
| Number of RTL files | Fixed [README](README.md#notes) from "27 out of 109 files" to "27 out of 150 files". The denominator uses the common lint ledger’s scope (`.sv` and `.v` files under `examples/**/rtl/**`. including 17 upstream RTL files of MXFP4 incorporated), and 27 files contain `` `timescale`` |
| Detection of count discrepancies | Added [`test_document_counts.py`](tools/tests/test_document_counts.py). Six checks recount the RTL files and `` `timescale`` directives, verify the automatic kirimasim selection plan, count the registered entries and top-level jobs, and compare the common lint inventory with the documentation. We verified that three checks failed on the documents before the fix |
| Directories without links | Created a section titled "Common Processing and Aggregate Runner" in [Verification examples](examples/README.md#shared-utilities-and-aggregate-runners), listing 13 directories including the 11 that previously had no links. Added links to `local-native-common` and this section from the root README. |
| Aggregation paragraph | In the verification example index, the “Totals and run records” section now lists JUnit counts by example, smoke, nightly, and runner in a table instead of one paragraph. The numerical values have not been changed. |
| Plan for kirimasim | Added `--list` to `run_kirimasim_examples.py`. It only displays the selected examples and the number of configurations; it does not execute anything. The plan at this point had 91 examples and 118 configurations. We corrected the old figure of 81 examples and 108 configurations in the README, [CI guide](tools/CI.md), and [Cases for kirimasim](docs/case-study-kirimasim/README.md). Also corrected [Guide to the public DV environment](docs/method/open-source-dv-environments.md)'s "131 registered items and 109 root jobs" to the current 143 and 121. |

`tools/tests` changed from 218 items to 224 items. The documentation checks, `check_tb_races.py` (131 testbenches, zero candidate races), and 224 tool self-tests passed.

### Batch A: Domain-specific procedures (documents only)

Added procedures to [`docs/method/`](docs/method/) for the 8 areas that had examples but lacked domain-specific procedures. These were documentation-only additions; no new verification was performed. Following the existing aerospace and automotive guides, this guide documents scope, requirement decomposition, priority crosses, independent expected values, detection capability, links to existing examples, gaps in the examples, additional product-level checks, and the primary sources consulted.

| Procedure | Existing examples that were mapped | Items explicitly specified |
| --- | --- | --- |
| [Processors](docs/method/processor-verification.md) | 11 processor examples and 4 reference examples (Ibex, CVA6, CORE-V-VERIF, PicoRV32) | Risk that the custom ISS and the core share the same misunderstanding. Cross-checking against external benchmarks has not been performed. |
| [Low-power design](docs/method/low-power-verification.md) | Low-power control, clock gating and reset, and PLL recovery | Ranges where UPF cannot be executed. A passing RTL behavioral model does not establish power-aware verification |
| [Security](docs/method/security-verification.md) | Access protection, lifecycle, timeout, SHA-256, PMP | Observe not only rejection responses but also side-effect freedom. Physical side channels and fault injection are outside the scope |
| [Gate-level verification and timing](docs/method/gate-level-and-timing-verification.md) | gate-sim, gate-timing, sta, equivalence | What each method finds and what it does not find. X optimism and pessimism |
| [Hardware/software integration](docs/method/hw-sw-integration-verification.md) | SystemRDL, C driver, cocotb, two SoC examples, DMA | Execution covered host-side C and RTL simulation only |
| [Memory](docs/method/memory-verification.md) | RAM, ECC, MBIST, cache, DRAM, FIFO | Use separate denominators for functional verification and manufacturing fault testing |
| [Bus protocols](docs/method/bus-protocol-verification.md) | Examples for APB, AHB, AXI, AXI4-Stream, and VCI | A correspondence table for each protocol and a table of unsupported features (such as WRAP, narrow transfers, exclusive access, etc.) |
| [Arithmetic datapaths](docs/method/arithmetic-datapath-verification.md) | FIR, divider, activation, requantization, MXFP4, SHA-256, CRC | Differentiation in the use of bit matching, tolerance, and statistics. There are no examples of statistical determination yet |

Added 8 rows to the purpose-based table and 8 rows to the domain-based table in [README](README.md#find-a-guide-for-your-task), and linked them to the corresponding 7 sections in [Verification examples](examples/README.md) and the domain table in [Checking for gaps in the verification plan](docs/method/verification-gap-review.md#1-determine-applicable-verification-areas-first). Verified responses for the 32 cited external URLs on 2026-11-20 (4 of the Arm AMBA specification URLs returned 403 Forbidden, refusing automated retrieval). Did not copy the body text of the standard. All 486 documentation checks passed.

### Batch B onwards: 9 verification examples

[Verification examples](examples/README.md) now covers CDC and RDC structural analysis, clock gating, clock switching, odd clock division, multiple power domains, activity-based power estimation, RTL-to-netlist equivalence, proofs that uncovered targets are unreachable, transition faults, memory repair, and STA by mode and corner.

All nine examples passed their individual smoke runs on macOS arm64, and all nine nightly jobs passed through the integrated runner. For the nightly run we checked the examples' 238 JUnit cases and their configuration and source hashes. The results are in `artifacts/field-examples-integrated-nightly/`. Lint reported no warnings across the 28 added RTL configurations. The shared registry contains 152 entries and 130 root jobs. The new auto-selection plan for kirimasim covers 94 cases and 121 configurations. The README for each example states the model’s scope and the checks that remain for an implementation.

### Batch B: Per-entry records

For the 9 cases in the section above, per-entry values and remaining limitations are recorded. We divided implementation of the nine examples among parallel workstreams, then reran each completed example locally to verify it. The addition of registers and indices and the push were performed in `a104bf4` by another work session running in parallel in the same repository. Subsequently, individual re-executions documented here, smoke/nightly runs in the integrated runner, all self-tests, and the remaining indices (README table, glossary, FAQ, verification area table, and aggregations) were added.

| Item | Example | Configuration | JUnit (smoke / nightly) | Requirements and goals | Mutation and negative examples detection | Self-tests | Tools |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B-1 | [Structural CDC/RDC analysis](examples/local-cdc-structural/README.md) | 1 | 29 / 31 | 7 requirements and 28 targets | 6 negative example RTLs, 6 rule invalidations, 3 excluded negative examples, 3 unreadable inputs. All as planned | 23 | Yosys＋Python |
| B-2 | [RTL-to-netlist equivalence](examples/local-lec-netlist/README.md) | 1 | 16 (indistinguishable) | 5 requirements and 12 targets | All five equivalence proofs passed, and the checks detected all seven negative cases, including the diagnostic that removes an assumption. | 17 | Yosys |
| B-3 | [Multiple power domains](examples/local-power-domains/README.md) | 2 | 20 / 24 | 6 requirements and 23 targets | Detected 14 cases with 7 mutation types and 2 configurations | 21 | Icarus |
| B-4 | [Clock gating](examples/local-clock-gating/README.md) | 2 | 16 / 20 | 4 requirements and 12 targets | Detected 10 cases with 5 mutation types and 2 configurations | 12 | Icarus |
| B-5 | [Proving unreachability for coverage gaps](examples/local-coverage-unreachable/README.md) | 1 | 42 / 52 | 8 requirements, 17 items | 10 reachable, 3 unreachable, 1 conditionally excluded, 2 unclassified, 1 invalid. Rejected 6 types of ledger tampering | 21 | Verilator＋SBY |
| B-6 | [Transition fault](examples/local-transition-fault/README.md) | 2 | 15 / 19 | 4 requirements and 10 targets | 7 detected with 4 mutation types; 2 diagnostics not visible at low speed | 19 | Icarus＋Yosys＋OpenSTA |
| B-7 | [Memory repair](examples/local-memory-repair/README.md) | 2 | 18 / 22 | 6 requirements and 19 targets | 12 detected with 6 mutation types across 2 configurations | 12 | Icarus |
| B-8 | [STA across modes and corners](examples/local-sta-modes/README.md) | 4 | 31 (indistinguishable) | Contract: 13 paths, 52 expected slacks | 6 negative cases × 4 configurations = 24 17 detected; 7 diagnostics not visible from their analysis | 14 | OpenSTA |
| B-9 | [Estimate power from switching activity](examples/local-power-estimate/README.md) | 3 | 23 (indistinguishable) | Contract: Range of the ratio of cell energy to the three configurations | 4 negative cases × 3 configurations = 12. 11 detections, 1 diagnosis | 13 | Icarus＋OpenSTA |

Supplementary notes for each item.

- **B-1**: Cross-checked the intersection of the existing 3 cases with the ledger. The CDC handshake has three synchronizers and eight findings, the asynchronous FIFO has two synchronizers and 16 findings, and the IRQ/CDC receiver has two reconvergence findings. Six exclusions cover these findings, each with a rationale and a condition that invalidates it. The source side of the CDC handshake and both clock domains of the asynchronous FIFO use asynchronous reset without synchronized deassertion. Both behaviors fall outside the stated scope of the respective READMEs. We recorded them as known gaps (known-debt). The exclusions are tied to hashes of the target RTL. Changing the RTL in any of the three examples causes this example to fail until the exclusions are reviewed. The ledger's first edition was created from the checker's output and verified by reading the RTL. Fully independent expectations are the flip-flop count and the random design configuration.
- **B-2**: The fixed version of the environment has no EQY and is not used. Yosys first uses `equiv_make`, `equiv_simple`, and `equiv_induct` to prove equivalence at individual compare points. A bounded check from reset then uses `miter` and `sat`. The mapping is by name only, and `synth -nofsm` stops state machine re-encoding. Scan insertion is a script for educational purposes. "Differences in initial values" are treated as differences in synchronous reset values, and `initial` values at power-on are not handled.
- **B-3**: The power intent table is in JSON, not UPF. Isolation of the "previous value" is handled by storing it in a continuously operating register rather than a latch. Only the registers listed in the table become X, and cross-checking the table against the RTL is limited to `reg` declarations directly under the area module. The self-tests confirm that the missing-isolation mutation escapes detection unless X values are injected.
- **B-4**: The example covers zero-delay RTL behavior and excludes physical ICG cells and STA clock-gating checks. Inputs change at least 100 ps away from the clock grid so the result is independent of the execution order of simultaneous events. Recording of output edges has been changed to write to the waveform's neighbor (`wave.vcd.edges.csv`) instead of the working directory.
- **B-5**: For `command_unit` in the code coverage example, we mapped the ten points Verilator measured as unhit to individual entries: two lines, four branches, one FSM state, and three FSM transitions. We reran eight reachability cases and confirmed the actual hits. We recorded the counts of three unhit expression points and 41 unhit toggle points without classifying them. The new `guarded_unit` was checked only with formal verification. No measured coverage is available. Supplying a ledger with an additional reachable item through `--ledger` made the check fail with exit code 1, as expected.
- **B-6**: The denominator is the output of the six named nodes. Both configurations detected all 12 stuck-at faults. At-speed testing detected 10 of the 12 transition faults, and low-speed testing detected none. The two undetected transition faults can both be detected when modeled as stuck-at faults. Delay faults are included via cell models, not by rewriting SDF. The plan excluded 69 cases in which detection depended on a glitch.
- **B-7**: Allocation uses a method that counts all row pairs, ensuring that faults repairable by exhaustive search are always repaired (with a 4x4 configuration plus one spare each, all 697 patterns with three or fewer faults match the exhaustive search results). Counting takes 2^n cycles where n is the number of rows, so it is not suitable for large arrays. The injected faults are stuck-at faults only. The reference is the 1987 paper by Kuo and Fuchs. No text or figures were reproduced.
- **B-8**: `set_clock_groups -asynchronous` excludes bidirectional paths from analysis, while `set_false_path`, which applies to only one direction, leaves the reverse path; this difference was observed in OpenSTA 3.1.0 and used as a negative example. The netlist is hand-written, and the Liberty file is fictional. STA is launched for each configuration; it does not analyze multiple modes and corners in a single batch.
- **B-9**: The request was for items to be skipped if they could not be executed with the fixed version, but they could be executed with OpenSTA 3.1.0 using `read_vcd` and `report_power`. The measured values (without/with gate, µW) are: low 15.682/3.275, mid 18.149/7.574, high 28.224/24.895. The values are from a fictional library and do not represent actual power. The netlist is hand-written and was not synthesized with Yosys. For the high case, a ratio of 0.80 or greater passes. This threshold gives the locally measured value some margin and has no analytical derivation. Connecting the ICG enable to constant 1 revealed behavior where internal gate power was excluded from calculations; this was avoided by connecting it to an input port. The cause has not been investigated.

In the added RTL `event_meter`, one WIDTHTRUNC warning that appears only when parameters are overridden was found and resolved by explicitly specifying bit selections. With this, the lint for the 28 added configurations has zero warnings.

The following checks all passed on macOS arm64 on 2026-11-21.

- Smoke and nightly tests for each of the 9 cases (the 3 indistinguishable cases once each), and self-tests for each case.
- 9 smoke and nightly (9 jobs each) in the integrated runner. This included checking hashes for the plan, JUnit results, configuration, and sources.
- Common lint (170 RTL files, 171 modules, 436 configurations. No differences), `check_tb_races.py` (136 testbenches, 0 conflict candidates), document inspection (504 items).
- Full self-test suite: 1,499 tests in 149 groups. No skips.

The common simulation runner plan has 68 items and 145 configurations; JUnit has 1,038 smoke and 1,328 nightly items. GitHub Actions Quality, Affected verification, and Kirimasim latest triggered by the `a104bf4` push have succeeded. The Kirimasim latest UVM check remains unchanged, and `local-uvm` lowering is not yet supported. Nightly runs for all cases have not been executed locally; they are verified via scheduled Nightly verification.


<a id="processor-batch-20261121"></a>

## Added seven processor verification cases (2026-11-21).

This entry records batch C (processors) of the additions prompted by the 2026-11-20 review. See [Processor verification workflow](docs/method/processor-verification.md) for their role in the verification flow. The local environment was macOS arm64, Python 3.14, Icarus Verilog 14.0 development build `ca6b8d3`, Verilator 5.052, YoWASP Yosys 0.70 and SBY, Z3 4.15.3, and Homebrew LLVM (`llvm-mc`). We did not run local tests on Linux or kirimasim.

We divided implementation by item and worked in parallel, then reran each completed example locally. Two cases that share different cores (Privilege mode, Debug) were performed sequentially, and regression of existing cases using the core was verified after each.

| Item | Example | Configuration | JUnit (smoke / nightly) | Requirements and goals | Mutation and negative examples detection | Self-tests | Tools |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C-1 | [Formal checks at instruction retirement](examples/local-riscv-formal/README.md) | 1 (three internal predictors) | 32 / 44 | 6 requirements, 28/40 SBY tasks | Counterexamples for mutations 1–5 and 8–12. Record as diagnosis that 6 and 7 are not found. | 14 | SBY |
| C-2 | [Public test programs](examples/local-riscv-official-tests/README.md) | 3 | 214 / 225 | 6 requirements, 40 rv32ui tests | Detect errors in data rewriting and relocation. Mutations 1–5 and 8–12 are found; 6, 7, and 13–17 are not found. | 17 | Icarus＋`llvm-mc` |
| C-3 | [Privilege mode and PMP integration](examples/local-riscv-priv/README.md) | 2 | 18 / 22 | 6 requirements and 25 targets | Detected 12 cases across six mutation types (core mutations 18–23) | 15 | Icarus |
| C-4 | [Debug](examples/local-riscv-debug/README.md) | 2 | 18 / 22 | 6 requirements and 29 targets | Six mutation types (24 through 29), with 12 detections | 11 | Icarus |
| C-5 | [LR/SC and AMO](examples/local-riscv-atomic/README.md) | 2 | 18 / 22 | 5 requirements and 40 targets | 6 mutation types, 12 detected | 13 | Icarus |
| C-6 | [Register renaming, free list, and ROB](examples/local-rename-rob/README.md) | 2 plus 2 formal cases | 18/22, plus 16 formal cases | 6 requirements and 17 targets | 6 mutation types. 12 simulation cases and 12 formal counterexamples | 18 | Icarus＋SBY |
| C-7 | [Floating-point adder](examples/local-fp-adder/README.md) | 2 plus 2 formal cases | 30/34, plus 18 formal cases | 6 requirements and 25 targets | 7 mutation types. 14 simulation cases and 14 formal counterexamples | 15 | Icarus＋SBY |

### Changes to shared files

- We added two parameters to [`rv32i_core.sv`](examples/local-riscv-iss/rtl/rv32i_core.sv). `PRIV` enables M/U modes, PMP, extended interrupts, and mutations 18–23. `DEBUG` enables debug mode, `dcsr` and `dpc`, single-step execution, and mutations 24–27. Both parameters default to 0. The default and previously supported parameter configurations retain their behavior, as do mutations 1 through 17.
- In `PRIV=1`, `irq` is extended to 3 bits. In `DEBUG=1`, debug requests and responses are carried on the upper bits of `irq` and `halted` rather than on new ports. The image-processing and network SoCs reference internal core signals by hierarchy. Adding ports would generate unconnected-port lint warnings in both SoCs. Named signals are assigned `rv32i_debug_core.sv` for the debugging example.
- Added parameter `EXT` (default 0) to [`jtag_tap.sv`](examples/local-jtag-tap/rtl/jtag_tap.sv). The instruction and data registers for debug transfers are exposed externally only when `EXT=1`.
- We removed the single `` `timescale`` line from [`pmp.sv`](examples/local-riscv-pmp/rtl/pmp.sv). Adding it to the core would cause Verilator to report a mismatch between modules.
- Added privileged execution (`execute_privileged`) and calls at the debugging boundary to [`iss.py`](examples/local-riscv-iss/iss.py). Existing paths remain unchanged. [`core_tb.sv`](examples/local-riscv-iss/tb/core_tb.sv) now supports `PRIV` and a three-bit `irq`.

After the change, smoke and self-tests passed for the eight existing examples using the core or TAP: core/ISS comparison, branch prediction, load/store, exceptions and interrupts, PMP checking, image-processing SoC, network SoC, and JTAG TAP. Their JUnit counts stayed the same.

### Notes on individual items

- **C-1**: All checks are bounded, with no induction proofs. The depth is 10 for results and memory, and 11 for register consistency and PC (12 for nightly). Setting results and memory to depth 11 took about 18 minutes in total, so it was kept at 10. The core's retirement port lacks the read register values and the next PC, so the wrapper constructs them from outside the core. Register consistency is limited to observable reads, tracking registers selected with anyconst. The target is only the configuration of `TRAPS=0`. A scaled-down version of the riscv-formal approach; upstream is not used.
- **C-2**: Fetch the archives for riscv-tests `3df703cd52d5f0d8224e3c50bf03c6cb70efff98` and riscv-test-env `6de71edb142be36319e380ce782c3d1830c65d68` and verify their SHA-256 hashes. Both include a `LICENSE` with the University of California's three-clause BSD terms. We do not redistribute those sources in this repository. Preprocessing is performed with clang or `cc`, assembly with `llvm-mc`, and a simple linker in this example handles placement and relocation instead of a linker. Of the 42 rv32ui tests, two are outside the scope: `fence_i` (self-modifying code) and `ma_data` (successful reads and writes at misaligned addresses). The remaining 40 tests achieved `tohost`=1 on all three core configurations and the custom ISS, and the retirement traces also matched. The upstream environment header `env/p` does not pass as-is, so the minimal version in this example is used. Because the core lacks `mhartid` and the shared ISS cannot execute FENCE, the runner verifies this every time. The test body and macros remain upstream. We did not run arch-test, Spike, or Sail.
- **C-3**: There is no timer software interrupt source (such as `mtimecmp`); the testbench drives the line. Interrupts are received only immediately after a store or while waiting in WFI. The scope excludes S-mode, integrated paging, and Smepmp.
- **C-4**: This is a partial implementation for instructional purposes and is not a compliant implementation. It has not been cross-checked against the RISC-V Debug Specification document, and this is explicitly stated in the README. Since the existing TAP instruction register is 4 bits, the instruction encoding for `dtmcs` and `dmi` differs from the specification. The implementation excludes a program buffer, system-bus access, triggers, multiple harts, and authentication. The combination of `PRIV=1` and `DEBUG=1`, and the halt during WFI, have not been verified. It is not connected to an external debugger.
- **C-5**: It is a circuit that receives an operation port with a core number, not the core that executes instructions. There are five litmus tests; the LR/SC spin lock has 62 states and 3 results; the state where two cores are in the critical section simultaneously is 0. With a lock implemented using only loads and stores, both harts enter the critical section in 13 of the 64 states. Progress has not been verified.
- **C-6**: The conservation law was written for one physical register selected by anyconst and proved unbounded using Z3's k-induction (depth 4). The proofs completed for the two configurations with four-entry ROBs, taking about 110 seconds and 30 seconds, respectively. The ROB 8-entry configuration did not finish within 200 seconds, so it was verified by simulation only.
- **C-7**: The 8-bit format (4-bit exponent, 3-bit mantissa) was exhaustively executed across all 655,360 combinations, and the 8-bit and 10-bit formats were formally proven with all inputs (approximately 36 seconds and approximately 150–180 seconds). binary32 was neither verified nor proven for all inputs within the range of 38,440 combinations of 62 boundary values and random values. Multiplication is not implemented. Berkeley TestFloat was not obtained, and no cross-checking was performed.

### Registration and verification

The registration table contained 161 items and 139 root jobs; the common simulation runner covered 73 cases and 155 configurations (JUnit 1,140/1,450 tests); the automatic selection for kirimasim resulted in 99 cases and 126 configurations. The common lint covered 177 RTL files, 178 modules, and 456 configurations. Of the 20 added configurations, 4 including the JTAG TAP each produce one existing known warning for the TAP (unused parameter of `BYPASS`). No new types of warnings. Changes to the core, TAP, and `pmp.sv` required updating the baseline hashes of the 18 existing configurations that use them. The content and count of warnings have not changed.

A step to fetch public RISC-V test programs (riscv-tests) was added to the Affected and Nightly workflows.

The following checks all passed on macOS arm64 on 2026-11-21.

- Smoke and nightly, formal, and self-tests for each of the 7 items.
- Smoke and nightly for the 9 added jobs on the integrated runner, and for the 8 existing examples using the core and TAP (17 jobs each). This included checking hashes for the plan, JUnit results, configuration, and sources.
- Common lint (456 configurations, no differences), `check_tb_races.py` (141 testbenches, 0 candidates for conflicts), and document inspection (518 items).
- Full self-test suite: 1,602 tests in 156 groups. No skips. After this execution, only the wording of this record was changed.

Nightly runs for all cases have not been executed locally; they are verified via scheduled Nightly verification. For the public test-program example, we did not locally verify preprocessing on Linux (`cc -E`) or execution with the apt package's `llvm-mc`.

<a id="document-review-20261121"></a>

## Review of the entire document (2026-11-21)

We compared 270 tracked Markdown files against the code, registry, and execution results current at the time and corrected stale or inaccurate statements. The reading work was performed in parallel across nine scopes, and the resulting differences were verified one by one. This record and records with dates in filenames or section headings reflect facts at that time, so they have not been updated to current values. Twelve files in the IEEE 1800 case study describe work in the upstream repository that cannot be verified here. The review only searched them for conflicting totals and claims using “current” or “latest.”

Fixed 30 document files.

- **Descriptions where added examples were not reflected**: We updated the shared core README's `PRIV`, `DEBUG`, and mutations 18–27, the exclusions and integration status in the PMP, exception, power-control, scan, and gate-level examples and guides, the entry tables in the low-power, gate-level, DFT, security, and arithmetic guides, and the list of users of the common SBY and simulation runners (from 58 to 73 examples).
- **Old counts**: We updated the self-test counts for the initial 11 examples (132 to 136), PMP and TLB (7 to 8), and workflow aggregation (45 to 51), the number of `--suite formal` examples (12 to 16), and registration counts cited by two reference examples. We corrected three places that presented kirimasim’s “80 examples and 107 configurations” as current and marked the handover count table as a snapshot from 2026-11-07.
- **Missing procedures**: Added the step for obtaining the public test programs to the full-suite and handover instructions. Added `select_regression.py`, `setup_oss_cad.py`, and `setup_ngspice.py` to the tool list.
- **Fault**: Errors in the SPI example: the number of mutations (5, not 4), the number of plugin hooks (3, not 2), the verification area table split into two by a blank line, the FAQ's "all existing examples" (only the example using the core was verified), and the continuous regression procedure document which designed CI as a proposal.

The registration counts cited in the two reference examples were added as targets for cross-checking in the count self-test.

The verification method involved cross-checking each example against `run.py`, `requirements.json`, and the number of tests, along with re-running the examples. We ran about 190 example smoke runs in total, including nightly runs for about 60 examples. Every JUnit count agreed with the corresponding README. Some formal examples, the automatic mutation example requiring a pinned OSS CAD Suite, and the 13 reference examples requiring external sources received static checks only.

Some items were left uncorrected. [kirimasim run results](docs/case-study-kirimasim/results.md) contains no results later than 2026-11-07.

On the same day, the four items deferred during the review were also corrected.

- The "Z3 5.3.1" entry in the [Formal verification procedure document](docs/method/formal-verification.md) record dated 2026-10-25 was initially suspected to be a typo, but was confirmed as a real version published on PyPI on 2026-10-15. The record remains unchanged; a note has been added indicating that this is a different version from the fixed version of the verification example (4.15.3).
- Where a later example covers a topic previously listed as out of scope, we added a link from the original. We updated 13 example READMEs and the asynchronous, bus, security, formal, and verification-area guides.
- Created section 23 "Processor" in [Glossary](docs/glossary.md) and moved the six processor items from section 11. The content of the items has not been changed.
- Removed the GitLab name and links to materials from the terminology glossary and [FAQ](docs/faq.md) Q24. The locations cited by [Continuous regression testing procedure document](docs/method/continuous-regression.md) as general products and the upstream repository file names are retained.

Documentation checks (518 items) and all self-tests (156 groups, no skips) passed both after the first correction and after the four pending issues were fixed. We ran `check_tb_races.py` (141 testbenches, zero candidates) after the first correction. The only change after the last execution was in this paragraph.

<a id="readme-purpose-order-20261121"></a>

## Reordering of "Selecting Materials from Objectives" in the README (2026-11-21)

We reorganized the 49 rows of [Table by objective](README.md#find-a-guide-for-your-task) under ten subheadings. The first headings follow the work from orientation through specification and RTL, planning, testbench design, execution and regression, and verification closure. The rest group resources by circuit type, individual topic, application, and project operation. The circuit types are ordered by how commonly the checks are needed across IP blocks. The wording and links in each row were preserved.
<a id="testbench-batch-20261121"></a>

## Added 9 verification examples of testbench techniques (2026-11-21)

This record covers batch D (DPI, UVM, SVA, and formal verification) of the additions prompted by the 2026-11-20 review. The local environment is macOS arm64, Python 3.13 (formal is 3.14), Icarus Verilog 14.0 development version (`ca6b8d3`), Verilator 5.052, Accellera UVM 2020-3.2 (`UVM_NO_DPI`), YoWASP version Yosys 0.70 and SBY, and Z3 4.15.3. We did not run local tests on Linux or kirimasim.

Implementations were performed in parallel for each item, and the completed examples were re-executed from the integration runner to verify them. For the 3 UVM items, as requested, we first conducted small-scale tests to check whether each function works with the fixed version of Verilator and UVM.

| Item | Example | Configuration | JUnit (smoke / nightly) | Requirements and goals | Mutation and negative examples detection | Self-tests | Tools |
| --- | --- | --- | --- | --- | --- | --- | --- |
| D-1 | [Connecting a C reference model through DPI-C](examples/local-dpi-model/README.md) | 2 | 58 / 74 | 6 requirements and 30 targets | Two methods detected five types of RTL mutation (20 cases). Comparison with Python caught five types of errors in the C model | 18 | Verilator＋C＋Icarus |
| D-2 | [UVM responder agent](examples/local-uvm-reactive/README.md) | 1 (2 tests) | 20 / 24 | 7 requirements and 22 targets | Detected 9 types of mutations and 5 types of controls on the verification environment side | 14 | Verilator＋UVM |
| D-3 | [Built-in UVM register sequences](examples/local-uvm-reg-sequences/README.md) | 1 | 26 / 28 | 8 requirements and 34 targets | 9 types of mutations. The built-in sequences alone passed for four of the mutations. Dedicated tests detected all four. | 15 | Verilator＋UVM |
| D-4 | [UVM sequence layering](examples/local-uvm-layering/README.md) | 1 | 11 / 13 | 6 requirements and 12 targets | The checks detected four RTL mutations and four misconfigurations of the testbench. | 16 | Verilator＋UVM |
| D-5 | [Reusable property patterns](examples/local-sva-patterns/README.md) | 1 | 79 / 95 | 9 requirements and 78 targets | 7 mutation types. 7 simulation cases and 7 formal counterexamples | 20 | Verilator＋SBY |
| D-6 | [Checking data integrity by tracking a single item](examples/local-formal-data-integrity/README.md) | 1 | 26 (indistinguishable) | 4 requirements, 26 tasks | Five proofs, 14 mutation counterexamples, and four records of faults not detected | 14 | SBY |
| D-7 | [Generating and proving register properties](examples/local-register-formal/README.md) | 2 | 48 / 53 | 8 requirements, 34/39 goals | Eleven mutation types (11 cases in smoke, 14 in nightly). Five generator errors rejected by the expectation table | 19 | SystemRDL＋SBY |
| D-8 | [Prove values are defined after reset](examples/local-reset-x-formal/README.md) | 2 plus 2 formal cases | 32/36, plus 22 formal cases | 6 requirements and 21 targets | 6 mutation types. Simulation produced 12 detections and eight diagnostics for missed detections. Formal verification produced 14 counterexamples and two diagnostics for missed detections. | 23 | Icarus＋SBY |
| D-9 | [Accelerating long-running counter tests](examples/local-long-counter/README.md) | 4 plus 2 formal cases | 37/45, plus 20 formal cases | 5 requirements and 17 targets | 6 mutation types. Simulation: 17 detections and seven diagnostics documenting misses. Formal: 12 counterexamples | 14 | Icarus＋SBY |

No new tools were required. The C compiler for D-1 (`cc`) already uses SystemRDL examples.

### Findings from the fixed version of the tool

- **Yosys 0.70** does not read concurrent assertions and `bind`. Hierarchical references from the top level do not cause errors; they become separate implicit nets with only warnings. A property disconnected from the circuit can still pass. For D-5, D-6, and D-7, the runner inserts checks into a copy of the circuit or connects the nets after flattening, then compares the assertion names in the model with the expected list.
- **Assertions in Verilator 5.052**. We found five forms it accepts but evaluates incorrectly, including an antecedent with a ranged delay, a consequent with unbounded repetition, and a local variable combined with `[->1]`. The minimal example is in D-5's `probes/eval.sv`. Each run compares the result with the record. Properties for multiple clocks are not read. No reporting to upstream has been performed.
- **Verilator 5.052 DPI**: Passing a dynamic array to an open-array argument causes an internal error. Timing waits within an exported task are unsupported. Writing a vector bit-select to the read destination of `$fscanf` results in generated C++ that cannot be compiled. X in a `logic` argument is lost at the boundary, as expected in a two-state simulator.
- **UVM 2020-3.2 (`UVM_NO_DPI`)**: Callbacks, factory overrides, analysis FIFOs within sequencers, lock/grab, arbitration modes, built-in register sequences, and memory walks worked. The HDL path backdoor stops at `uvm_hdl_read`, so D-3 is replaced with a custom backdoor. Without a configured backdoor, the test exits successfully even though it checked zero accesses.

### Notes on individual items

- **D-1**: Only Verilator ran the DPI tests. We did not run a four-state simulator to check an X reaching `svLogicVecVal`. The same person wrote all three implementations (C, Python, and RTL) from the same specification. The only external reference values are two published CRC check values. IEEE 1800 section numbers are unmatched.
- **D-2**: There is always 1 unmet requirement. Python does not independently recompute the draws to verify that the randomized callback followed its seed.
- **D-3**: We did not run the four built-in sequences, including `uvm_mem_access_seq`. There is only one field per register.
- **D-4**: Within the observed scope of the fixed version, a difference between `lock` and `grab` occurs only when there is a lock holder and other `lock` requests are also waiting. Not cross-checked against the standard text.
- **D-5**: Only four properties on the target circuit have unbounded proofs: stability, one-hot, bounded response, and fixed latency. No duplicates, data ordering, and multiclock behavior are bounded checks. Only the auxiliary-register form was verified with SBY. The assertion form for data order has no tool that evaluates it correctly, and its meaning has not been verified during execution.
- **D-6**: Read the existing synchronous FIFO and AXI4-Stream RTL without modification. The width conversion was written anew because the existing example is not a stream. Liveness has not been proven. Overwriting of the 12-stage FIFO is not found in a bounded check with depth 10, but a counterexample is found at depth 24. The 16-stage design did not fit within the time limit.
- **D-7**: The generator supports only RW, RO, and W1C event retention. The expectation table verifies properties up to the property table; the portion of the table used to write SystemVerilog relies on proof, mutation, and name matching.
- **D-8**: Only single-clock and synchronous reset. The proof is two-valued; formal features for propagating X are not used.
- **D-9**. The table records detections and misses for the fixed scenarios used here. The common formal runner cannot classify a failure confined to the induction step as an expected result. We therefore ran the control case without the auxiliary invariant manually and recorded it in the README, outside the planned campaign.

### Registration and verification

The registration table has 172 items and 150 root jobs; the common simulation runner has 75 examples and 161 configurations (JUnit 1209/1531 items); the automatic selection for kirimasim resulted in 101 examples and 128 configurations. The common lint covers 187 RTL files, 188 modules, and 473 configurations; the 17 added configurations produce zero warnings. The criteria for existing configurations have not changed.

The verifications performed are as follows.

- Smoke and nightly runs of the 11 added jobs in the integrated runner, including checks of the plan, JUnit results, configurations, and source hashes Nightly used the same time limits as CI, including `--command-timeout 60`.
- Common lint (473 configurations, no differences), `check_tb_races.py` (160 testbenches, zero candidates), document inspection (533 items).
- Full self-test suite: 1,755 tests in 165 groups. No skips. The first run overlapped with another heavy run, causing the exhaustive test of `local-ecc` to time out; it was rerun. After this execution, the only changes made were to this record and to two documents that cite the counts.

Nightly runs for all cases have not been executed locally; they are verified via scheduled Nightly verification. Additionally, the old configuration count (107 configurations) was removed from the UVM verification text appearing in the Kirimasim latest Summary.

<a id="repository-review-20261121"></a>

## Repository-wide review and corrections (2026-11-21)

Following the document review, the entire repository was reviewed with a focus on the code and mechanisms. We conducted the read-only review in parallel across seven areas: tools and CI, common runners and aggregation, four alphabetical groups of examples, and repository hygiene for public release. For each example, we examined the runner’s plan and pass criteria, the testbench checkers, and the independence of the expected values. We then introduced small faults one at a time in working copies of the RTL, such as replacing an operator, ran smoke, and reviewed every fault that survived. We injected about 1,100 faults, primarily in examples using the common simulation runner (264, 225, 288, and approximately 320 across the four assignments). Most surviving faults had no observable effect: unused branches, reset values overwritten immediately, or constructs present only during formal verification.

No critical paths that falsify pass/fail were found. The following three types were found and fixed on this day.

### Judgment omissions (common code)

- **Common formal runner**. The runner previously collected names of failed assertions from the entire log without distinguishing the base case from the induction step. Through this path, a run could count as an expected detection even when the actual counterexample violated another property: the designated property only needed to fail in the induction step from an unreachable state. We excluded lines from the inductive step.
- **Integrated runner and formal verification plan**: the common formal runner’s manifest lacked a fixed configuration-by-task inventory (`check_ids`). The run could therefore pass even if both the results and JUnit omitted all tasks for one configuration. I verified that writing the list to the manifest causes the integration runner to reject it when one component is omitted from the actual output.
- **The line for `CHECK_FAIL`**. Some lines with details after the failure label escaped detection. With exit code 0 and a completion line, the run could incorrectly pass. No current testbench triggers this case, but we changed the check so it cannot pass.
- **The integration runner's `--suite`**: The runner silently omitted an example named with `--example` if that example was outside the selected suite. Stop with an error.
- **Affected workflow**: Only tool self-tests ran on changes. If a push modified only an example's tests, those tests did not run until the following morning's nightly workflow. When one or more circuits are selected, all example self-tests (without skip) are also executed.

Tests are added to each.

### Test gaps (per example)

For examples where faulty RTL could be shown to pass, we added tests for the missing scenarios. The RTL and existing mutations were not changed. After adding each check, we used a working copy of the RTL to confirm that the error reproduced by the reviewer caused the example to fail. The number of JUnit test cases has not changed.

| Example | Missed scenarios | Added tests |
| --- | --- | --- |
| [Address map](examples/local-address-map/README.md) | Write 0 to a W1C register and retain the value | Write and read back 0 in states where the factor is set and cleared |
| [Clock gating](examples/local-clock-gating/README.md) | Immediately after reset deassertion during clock switching | Reset while one option is selected, and observation immediately after deassertion |
| [Activation function](examples/local-activation/README.md) | When the output is X, the tolerance comparison fails to flag the error and the case passes | Check that treats an X in a valid output as a failure |
| [JTAG TAP](examples/local-jtag-tap/README.md) | Does not pass through Pause-IR/Exit2-IR on the IR side | The Pause path on the IR side and the targets divided between the DR and IR sides |
| [Interconnect](examples/local-interconnect/README.md), [Memory ordering](examples/local-memory-order/README.md) | Lowering the address ready during the incomplete state | Monitor checks and stimulus that keeps valid asserted |
| [Image-processing SoC](examples/local-image-soc/README.md) | Memory-side ready and DMA error conditions (BID and beat count) | Checks in the SoC testbench. DMA error conditions are covered by block-level self-tests |
| [ECC read/write](examples/local-ecc-rmw/README.md) | Address that the scrub advances to after correction | Place correctable faults at all addresses, run one iteration, and re-read all addresses |
| [DMA](examples/local-dma/README.md) | Setting where only the transfer destination is misaligned | Single line of fixed vector |
| [Descriptor DMA](examples/local-descriptor-dma/README.md) | Interrupt timing is limited, and two judgment points complement each other | Three interrupt timings, plus checks before start and during acquisition |
| [Sv32 page-table walk](examples/local-sv32/README.md) | Request handshake (idle cycles, in-progress request), rejection of W and X | Fixed and random stimuli, fixed rejection scenario and target |
| [Width converter](examples/local-width-converter/README.md), [Stream DMA](examples/local-stream-dma/README.md) | Handling of requests arriving during processing, and the timing of response reception | Operations that delay the next request during processing, and cross-checking with data already received |
| [UART](examples/local-uart/README.md) | Sampling position of reception | Waveform in which each bit has the correct value only during its middle half |
| [Frame reception and retransmission](examples/local-network-echo/README.md) ([SoC](examples/local-network-soc/README.md) uses the same model) | Frame exactly one byte over the maximum length | Frames of maximum length plus 1 byte |
| [Lifecycle states](examples/local-secure-lifecycle/README.md) | Rejection of writes during tampering | Fixed-scenario procedures and objectives |
| [Formal checks at instruction retirement](examples/local-riscv-formal/README.md) | The reachability goal "branch taken" can also be satisfied by a jump | Add the condition that the immediately preceding instruction was a conditional branch |

Operations that do not violate the rules are not treated as violations. The relevant READMEs now identify limits in the tests: the width converter and Stream DMA assert response ready in advance, and the UART sample position is shifted only within the middle half of the bit period. We changed four testbenches that compared DUT signals using `!=` to use `!==`, which detects X values.

### Self-test and capture records

- We added 39 self-tests across five examples that previously had none: [ADC conversion](examples/local-adc-conversion/README.md), [PLL lock acquisition and recovery](examples/local-pll-recovery/README.md), [PWM-triggered ADC conversion](examples/local-pwm-adc/README.md), [PLL output quality](examples/local-pll-clock-quality/README.md), and [Review of AI suggestions](examples/local-ai-review/README.md). The common lint and historical report examples were not added again because `tools/tests` already checks the same behavior.
- In `upstream.json` for [MXFP4 example](examples/local-mxfp4/README.md), we recorded the current hashes of all 28 imported files and documented why 13 differ from upstream. We added two tests to verify those records. One file, `rtl/quant_encoder.sv`, already differed from the original hash when it was imported. No record explains the difference. The record therefore states “no record.”
- The cocotb example test had a default value that executed the fixed-path Python of `/tmp` when environment variables were unset. Remove defaults; fail if not set.

### Items left unchanged.

- **License for the imported MXFP4 files**: The upstream source had no license notice, and the repository had not stated which of its licenses applied to those files. That same day, following the author's decision, we stated in the root README, the example README, and `upstream.json` that the files use the same license as this repository.
- **Commit author field**: Historical commits contain email addresses in the author field. Confirmed that leaving it as is is acceptable.
- **Abortion of custom runners**: Runners using common processing for exploration leave child tools when stopped with SIGTERM. Stopping via the integrated runner does not cause issues because it stops processes by traversing the process tree.
- **Aggregate runner's `--iverilog` and `--vvp`**: The aggregate runner accepts these options and records them in its manifest without passing them to the child runners.
- **Hash pinning of Python dependencies**: The version is pinned, but the hash of the distribution is not pinned.
- **Default value of `--out`**: Many runners, including the aggregate runner, default to `artifacts/` relative to the working directory. It is consistent, so it has not been changed.
- **Cross-checking of environment diagnostic versions**: Icarus passes if it starts with "14.". CI is protected by cross-checking the commit at build time.
- **Duplication of child pass/fail determination in the aggregate runner**: Five aggregate runners duplicate the logic for deciding whether their children passed, with small differences between them. Fixing only one side causes discrepancies, leaving room to move the common processing. [Additional runner for bus verification](examples/local-bus-validation/README.md) previously checked only the child's `success`. It now also requires the planned work to finish and the counts to match (see “Additional fixes” below).
- **Aggregate verdict for reachability goals in the common formal runner**: Create an aggregate verdict for the cover goals only in examples with a task named `scenario-cover`. For examples that do not have it, the pass/fail of individual reachability tasks is used for the determination alone. The applicable one is [Example of tracking a single data item](examples/local-formal-data-integrity/README.md), which is described in the README.
- **Changes to inputs during standalone execution**. The shared simulation runner, formal runner, and search utilities do not recheck input hashes at exit. If the RTL changes during a standalone run, the run can still pass with the initial hash in the manifest. Execution via the integrated runner is cross-checked by the parent.
- **Acquisition of public RISC-V test programs (riscv-tests)**: Affected and Nightly are acquired from the network each time (hashes are cross-checked). What is fixed is the hash of the archive that GitHub automatically creates from commits. CI can fail if the download service is unavailable or if the upstream archive format changes. It does not result in a false pass.
- **Testbench failure labels**. Many failure labels appear in none of the expected results for the mutations. We did not individually verify whether each of those checks actually fired.

### Areas that did not receive review

- For the UVM example, build time limited the campaign to five injected faults. We inspected the runners for ten examples and confirmed that mismatches and UVM_ERRORs propagate to the test verdict as failures.
- For the formal examples we reviewed how the verdicts are determined. The review did not assess whether the properties themselves were strong enough.
- Reading of each example is sampled. For the first 13 examples in alphabetical order (including APB, AHB, bus formal verification, the main cocotb testbench, code coverage, and connectivity), and some later files (including SPICE co-simulation, Top-K, VCI, and the main testbenches of six UVM examples), the review used automated searches and fault injection only. These files were not read end to end.
- We did not report the batch D findings upstream: five assertion forms that the pinned Verilator accepts but evaluates incorrectly, and the DPI internal error. The minimal examples are in [Property pattern examples](examples/local-sva-patterns/README.md) and [DPI-C example](examples/local-dpi-model/README.md).

### Checks

- 161 items in the integration runner, excluding examples requiring aggregation and external tools (smoke tests with the same CI time limit). All checks passed with both the shared verdict-code changes and the new tests in the individual examples present. The added tests were also verified with nightly runs and multiple seeds for each example.
- Common lint (473 configurations, no differences. The RTL was unchanged), `check_tb_races.py` (160 testbenches and zero candidates), and the document checks (533 items).
- Full self-test suite: 1,804 tests in 170 groups. No skips. After this execution, only this section and two documents citing item counts were changed.

Execution via the Aggregate runner, nightly runs for all cases, and execution on Linux are not performed locally; verification is done with Affected and Nightly.

### Additional fixes

After the above verification, two of the remaining issues were fixed.

- The [Additional runner for bus verification](examples/local-bus-validation/README.md) previously used `success` alone to determine whether a child regression passed. It also requires that the scheduled completion (`complete`) matches the scheduled count and the result count. One test was added.
- The [Example of PLL output quality](examples/local-pll-clock-quality/README.md) testbench used to write its edge log under a fixed name in the working directory. Using the common runner places each case in its own directory, so there is no practical impact, but running the testbench directly leaves files in place. As with the clock-gating example, writes are made to the adjacent file (`wave.vcd.edges.csv`).

The self-tests for the two examples passed, as did smoke through the integrated runner and nightly for the PLL example. The 533 documentation checks and all self-tests (170 groups, 1,805 cases, no skips) also passed. After that run, the only edits were to this paragraph and two documents that cite the counts.

<a id="comm-dsp-batch-20261121"></a>

## Eight additional communications and signal-processing verification examples (2026-11-21)

This record covers batch E (communications and signal processing) of the additions prompted by the 2026-11-20 review. The local environment was macOS arm64 with Python 3.13 (3.14 for formal verification), an Icarus Verilog 14.0 development build (`ca6b8d3`), Verilator 5.052 for lint only, YoWASP Yosys 0.70 and SBY, and Z3 4.15.3. We did not run local tests on Linux or kirimasim. No new tools were required.

Implementations were performed in parallel for each item, and the completed examples were re-executed from the integration runner to verify them. To catch the kinds of test gaps found in [Review of the entire repository](#repository-review-20261121) that day, we injected small faults into working RTL copies for each completed example, ran smoke, and individually examined the faults that survived.

| Item | Example | Configuration | JUnit (smoke / nightly) | Requirements and goals | Mutations and detection | Additional injected faults | Self-tests |
| --- | --- | --- | --- | --- | --- | --- | --- |
| E-1 | [CAN 2.0A controller](examples/local-can/README.md) | 2 | 28 / 32 | 8 requirements and 36 targets | 10 types, 20 detections | Detected 15 of 16. Detected 3 by combining scenarios and checks | 22 |
| E-2 | [8b/10b encoding](examples/local-linecode-8b10b/README.md) | 1 plus 1 formal case | 12/14, plus 12 formal cases | 7 requirements and 23 targets | Nine types. 9 simulation cases and 7 formal counterexamples | Detected all 13. One detected by adding scenarios. | 21 |
| E-3 | [Scrambler and PRBS](examples/local-scrambler-prbs/README.md) | 4 plus 3 formal cases | 60/68, plus 30 formal cases | 9 requirements and 29 targets | Twelve types. Simulation: 46 detections and two diagnostics for missed detections. Formal verification: 15 counterexamples. | Detected 12 of 13. Two were detected by adding scenarios The remaining one is not visible from the outside | 21 |
| E-4 | [Additional AXI4 features](examples/local-axi4-full/README.md) | 1 | 10 / 12 | 8 requirements and 64 targets | 7 types, 7 detections | Detected all 30. Three were detected by adding rows | 13 |
| E-5 | [CORDIC](examples/local-cordic/README.md) | 2 | 26 / 30 | 5 requirements and 27 targets | 6 types, 12 detections. 2 diagnostics | Detected 10 of 11. The remaining 1 has the same value after rounding | 14 |
| E-6 | [CIC decimator](examples/local-cic-decimator/README.md) | 2 | 26 / 30 | 5 requirements and 14 targets | 7 types, 16 detections. 2 diagnostics | Detected 10 of 12. The remaining two change only values whose meanings are unspecified | 13 |
| E-7 | [IIR filter (biquad)](examples/local-iir-biquad/README.md) | 5 | 80 / 90 | 5 requirements and 20 targets | Nine types. 43 detections, 2 diagnoses in non-operational configurations | Detected 15 of 16. The remaining one shows no difference in behavior | 27 |
| E-8 | [Error correction and error rate](examples/local-fec-ber/README.md) | 2 | 30 / 36 | 9 requirements and 20 targets | 6 types, 12 detections. 8 diagnostics | Detected 10 of 12. Two were detected by adding scenarios The remaining 2 show no difference in behavior | 23 |

E-9 (I2S, FFT, the sensor packet layer, and the bridge from a published bus standard to APB) had lower priority and had not been started.

### Notes on individual items

- **E-1**. The same author implemented the model and RTL from the same interpretation of the specification. Neither was checked against an external implementation, published frame examples, or a conformance test. The section numbers for the Bosch CAN Specification 2.0 are from memory, and the README states "Unverified". **The behavior of truncating phase shifts with SJW has not been verified.** Among the additional injected faults, the one that omits the clamp still passed. The fault does change behavior, but this environment cannot observe the difference because it rounds run lengths to nominal bit counts for comparison. Propagation delay is 0, and clock differences are only 0.8% and 0.5%. The scope excludes ISO 11898 conformance, CAN FD, and the physical layer.
- **E-2**: We generated the code table from the rules without consulting a table, then exhaustively checked its one-counts, running disparity, run lengths, decoding uniqueness, and comma positions. I have not cross-checked with the Widmer and Franaszek paper or the IEEE 802.3 table. The formal checks exclude the alignment circuit. In Icarus, the version of the table written with `always @*` and `case` resulted in the first bit after reset being X (because the input remains unchanged from time 0 and the block is not evaluated). I have converted the table into a function and used it with `assign`.
- **E-3**: The proof of equivalence for the 16-bit width checker did not complete within 300 seconds. Align the formal verification to 8-bit width, and cross-check the 16-bit width against the model using simulation. With the 58-bit polynomial, the difference does not appear for 39 bits after reset, so the bounded verification depth is set to 48. For state comparison, the RTL exposes extra outputs only inside `` `ifdef FORMAL``.
- **E-4**: Writes and reads are performed one at a time; no time-overlapping tests were conducted. The example specifies that reads outside the selected lanes return zero and a failed exclusive write consumes the reservation. Not cross-checked against section numbers in Arm IHI 0022.
- **E-5**: The upper limit of the tolerance for the rotation component is 5, and the maximum measured across all 65,536 angles was 2. The derived bound sums worst-case values. Reducing that bound itself by one unit does not make the case fail. To check that the tolerance is reasonably tight, the case passes with the tolerance reduced to the largest measured error and fails when it is reduced by one more unit. The derived upper limit is used for pass/fail determination. The total count consists solely of rotation angles; vectoring is performed via sweep and random methods.
- **E-6**: Only configurations that do not skip intermediate stages. We checked width and wraparound with two configurations and independent model calculations. This is not a proof for arbitrary parameters.
- **E-7**: The frequency-response check cannot distinguish a one-LSB coefficient error, a limitation recorded by the self-test. Limit cycles and oscillations are observations with one set of coefficients and one input sequence. NumPy is not used; conversion is performed using the standard library.
- **E-8**: The unit of trial is a frame (600 frames, each 64 bits). The check uses a binomial interval for the number of erroneous frames and a skewness-corrected interval for the number of bit errors. The reference value is the distribution obtained by running the reference model with a different seed, and the theoretical upper bound is loose (approximately 10 times), so it is used only for consistency confirmation. Across 2,200 reference-model seeds, the test falsely rejected correct circuit behavior three times (0.14%). The communication channel is binary symmetric only. The input for the statistical case has one frame packed into one line. Keeping one line per clock resulted in the common runner copying the input to `manifest.json` becoming 88 MB in smoke; after packing, it is about 5 MB.
- **Size of the evidence**: The shared simulation runner copies the inputs for every case into `manifest.json`. The CORDIC nightly sweep of all angles results in about 53 MB (smoke is about 9 MB). To retain only the hash of large inputs requires changes to the common runner, and since there are 10 self-tests that read the manifest input, no changes were made this time.

### Registration and verification

The registration table has 182 items and 160 root jobs; the common simulation runner has 83 examples and 180 configurations (JUnit 1481/1843 items); automatic selection for kirimasim resulted in 109 examples and 136 configurations. The common lint has 203 RTL files, 204 modules, and 503 configurations; the 30 added configurations have 0 warnings. The criteria for existing configurations have not changed.

In the guide’s table of topics awaiting examples, these eight topics and two covered in the previous batch (property libraries and single-item tracking) are now marked as having runnable examples.

The verifications performed are as follows.

- Smoke and nightly ran for the ten added jobs through the integrated runner, with the same time limits as CI. This included checking hashes for the plan, JUnit results, configuration, and sources. The JUnit count matched the table above. We reran the error-correction example after repacking its inputs.
- Common lint (503 configurations, no differences), `check_tb_races.py` (168 testbenches, 0 candidates), document inspection (544 items).
- Full self-test suite: 1,959 tests in 178 groups. No skips. After this execution, only this section and two documents citing item counts were changed.

Nightly runs for all cases have not been executed locally; they are verified via scheduled Nightly verification.

<a id="affected-selftests-linux-20261121"></a>

## Defects found on the first full self-test run in Affected verification (2026-11-21)

All self-tests added to the Affected workflow had `8ec8a7b` as their first execution on Linux. All 160 regression jobs passed. Of the 170 self-test groups, only [Property pattern examples](examples/local-sva-patterns/README.md) failed.

The cause is that YoWASP Yosys substitutes its own temporary directory for `/tmp` inside its sandbox. This runner passed scripts to a script that verifies whether the tool accepts the syntax, using absolute paths. The self-tests write to a temporary directory under `/tmp` on Linux. In that setup Yosys cannot see the script. Runs through the integrated runner passed because their output directory was inside the repository. We could not reproduce the issue locally on macOS, where the temporary directory was outside `/tmp`. We verified with a minimal execution that passing a script placed under `/tmp` via an absolute path fails to read it, while passing it via a relative path from the same directory succeeds.

The runner was fixed to copy the verification source next to the script and pass both via relative paths from the working directory. The other examples, including those using the common formal runner, passed relative paths and succeeded in the same run. After the correction, the example and its 20 self-tests passed locally. Verification on Linux will be performed in the following Affected steps.

<a id="comm-dsp-low-priority-20261121"></a>

## Added 4 examples with lower priority for communication and signal processing (2026-11-21).

These are the 4 examples from E-9 of Batch E (low priority). The procedure and environment match [The above 8 items](#comm-dsp-batch-20261121). We also checked the additional injected errors. We chose the Classic interface of the openly specified Wishbone B4 bus for its simple protocol.

| Example | Configuration | JUnit (smoke / nightly) | Requirements and goals | Mutations and detection | Additional injected faults | Self-tests |
| --- | --- | --- | --- | --- | --- | --- |
| [I²S transmitter and receiver](examples/local-i2s-audio/README.md) | 2 | 20 / 24 | 6 requirements and 17 targets | 7 types, 14 detections | Detected 13 of 16. Detected 1 by adding a scenario The remaining 3 show no difference in behavior | 18 |
| [Fixed-point FFT](examples/local-fft/README.md) | 3 | 45 / 51 | 5 requirements and 19 targets | 10 types, 30 detections. 3 diagnostic items with the upper limit narrowed by 1 | Detected 16 of 20. Detected 2 by adding a frame The remaining 4 show no difference in behavior | 18 |
| [Sensor packet receiver](examples/local-sensor-packet/README.md) | 2 | 26 / 30 | 7 requirements and 44 targets | 10 types, 20 detections | Detected all 27. 3 detected by adding scenarios. | 21 |
| [Wishbone-to-APB bridge](examples/local-wishbone-apb/README.md) | 2 | 42 / 46 | 6 requirements and 26 targets | 9 types, 18 detections. Monitor-only diagnostic: detects four types of errors, while five still pass | Detected 19 of 21. The remaining 2 show no difference in behavior | 13 |

- **I2S**: The scope excludes left-justified and right-justified formats, TDM, and MCLK. Not cross-checked against the section numbers of the Philips I2S bus specification.
- **FFT**: The upper bound of the tolerance is derived in this material and has not been cross-checked against the formula in the literature. For sinusoidal frames, the bounds were 6, 9, and 4 in configuration order. The maxima measured over 2,000 random frames at the same amplitude were 2, 3, and 2. Product truncation and a one-unit table error both stay within the bound. Only the bit-exact check detects them.
- **Sensor packet receiver**: The format is proprietary and is not an implementation of a specific standard. The lane-layer model shares the circuit’s structure so that the comparison can also check the exact cycle in which each item is removed. Comparison with the model can miss a structural mistake shared by both implementations. A separate self-test therefore checks that every permitted lane skew produces the same pixel sequence. The shared lint run reported one width warning in the four-lane configuration. Making the comparison constant’s width explicit resolved it.
- **Wishbone-to-APB bridge**: Only in classic standard mode. Sending a response to the wrong destination and transferring an item twice both obey the protocol rules at each interface. Protocol monitoring alone misses them. Comparison with the model detects them. Not cross-checked against the section numbers of the Wishbone B4 and APB specifications.

The registration table has 186 items and 164 root jobs; the common simulation runner has 87 examples and 189 configurations (JUnit 1614/1994 items); the automatic selection for kirimasim has 113 examples and 140 configurations; the common lint has 208 RTL files, 209 modules, and 514 configurations.

We checked smoke and nightly for four jobs through the integration runner, using the same time limits as CI. The packet-layer example where the width warning was fixed was subsequently re-run; common lint (514 configurations, no differences); `check_tb_races.py` (172 testbenches, 0 candidates); document inspection (549 items); all self-tests (182 groups, 2,029 items, no skips). The only things changed after the all self-tests were this paragraph and the two documents that cite the item counts. We did not run local tests on Linux or kirimasim.

<a id="ams-spice-batch-20261121"></a>

## Added four verification examples for analog/mixed-signal and SPICE (2026-11-21)

This is a record of additions based on the 2026-11-20 review, specifically for batch F (analog/mixed-signal and SPICE). As with existing SPICE co-simulation examples, it calls a fixed ngspice shared library from Python. This is because the installation directory for the fixed version lacks a batch-execution executable. No new tools were required. The model cards, circuit constants, and Liberty library were all created for the exercise and use illustrative values. No physical process design kit was used. Each README states this at the beginning.

Implementations were performed in parallel for each item, and the completed examples were re-executed from the integration runner to verify them. Three items stopped due to usage limits during the work, and the work was resumed from the remaining items on disk. As in Batch E, after completing each item we injected small faults into a working copy and checked which ones still passed. For SPICE-only items, we injected errors into netlist values, model values, and the formulas used by the checks.

| Item | Example | Configuration | JUnit (smoke / nightly) | Requirements and goals | Mutation and negative examples detection | Additional injected faults | Self-tests |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F-1 | [Real-number model of a SAR ADC](examples/local-rnm-sar-adc/README.md) | 2 | 47 / 51 | 7 requirements and 28 targets | Detected all 14 cases across seven SAR logic mutation types. Three types of analog negative cases × two configurations | Detected 14 of 19. The remaining 5 show no difference in behavior | 23 |
| F-2 | [Automated pass/fail checks for SPICE regressions](examples/local-spice-regression/README.md) | 1 | 32 / 34 | 8 requirements and 34 targets | All 12 negative cases detected with the expected labels. 1 diagnostic | Detected 15 of 18. In the first version, 8 slipped through; the tolerance was narrowed and additional negative examples were added. | 30 |
| F-3 | [Relating Liberty timing to SPICE](examples/local-liberty-vs-spice/README.md) | 1 | 31 / 35 | 7 requirements and 27 targets | All 10 types of negative examples were detected with the intended labels. | Detected 19 of 20. In the initial tolerance, 2 slipped through; the tolerance was tightened. | 31 |
| F-4 | [Supply ramp and power-on reset](examples/local-por-sequence/README.md) | 2 | 57 / 65 | 7 requirements and 34 targets | The checks detected 18 RTL mutation cases across nine mutation types. 4 types of analog negative examples, 8 cases detected. | The checks detected 12 of the 14 mutations injected into the RTL and all seven injected into the netlist. | 26 |

F-5 (I2C open-drain behavior and the delta-sigma modulator) had lower priority and had not been started.

### Notes on individual items

- **F-1**: ngspice and RTL have not been run simultaneously. The Python driver performs the search with ngspice, then replays its comparator decisions into the RTL to check agreement. At a slow clock (40 ns), the real-number model, ngspice code, and upper electrode voltage matched (maximum difference was about 1 nV and about 0.07 µV). With a 2 ns clock, ngspice produces the wrong code for 63 of the 64 inputs, while the real-number model continues to pass. Predicted the minimum allowable period analytically (8.4 ns for 6 bits, 18.6 ns for 8 bits) and swept to verify that zero incorrect codes occurred at 1.1 times or more that value. The switch is a resistor; there is no charge injection, noise, or leakage. The comparator is nearly ideal.
- **F-2**: Only RC can be determined with a tool-independent expression. The inverter and ring oscillator expected values were recorded with the same tool, so we combine the match between ngspice's `meas` and the Python-side measurements with a digit-level cross-check against rough hand calculations. The slowest rise occurs at `ss`, −40 °C, and 1.08 V. This differs from the corner named `slow`. The Monte Carlo acceptance interval uses an exact binomial calculation. The probability of a false failure is at most 0.001 in each tail. We found that ngspice returns exit code 0 even for truncated transient analyses, so we do not determine pass/fail based solely on the return value.
- **F-3**: The pass/fail criteria for setup and hold are 110% of CLK→Q when data is provided 1 ns early. Changing the criterion to "it is sufficient for the value to become new" changes setup from 3.91 ps to −2.34 ps. The three existing example Liberty libraries use synthetic values. We compared orders of magnitude without requiring exact agreement. The created `ff_measured.lib` was not loaded into OpenSTA.
- **F-4**. SPICE runs first, and its detector output is passed to the RTL as a sequence of events. Since there is no signal returning from the digital side to the analog side, the results do not change even when operated simultaneously. It assumes that the comparator reference voltage remains correct even during the power supply rise. The minimum pulse width of flip-flops, recovery/removal, and metastability do not appear in the RTL, so the shortest pulse width of the reset is verified on the analog side.

### Registration and verification

The registration table consists of 190 items and 168 root jobs. Each of the four examples has a dedicated runner and uses ngspice, so they are outside automatic kirimasim selection (113 examples and 140 configurations). The common lint covers 212 RTL files, 213 modules, and 522 configurations; the 8 added configurations have zero warnings. The two examples without RTL are classified as `workflow` in the lint ledger.

From the manual's "items with no examples yet," the sources for power-on reset and Liberty values were changed to "with execution examples," and the positioning of four examples was added to the SPICE coordination manual.

We verified four jobs in smoke and nightly through the integration runner with the CI time limits, shared lint across 522 configurations (no differences), `check_tb_races.py` (175 testbenches and zero candidates), 555 documentation checks, and all 2,139 self-tests across 186 groups with none skipped. The only things changed after the all self-tests were this paragraph and the two documents that cite the item counts. We did not run the checks locally on Linux. We expect OS-dependent differences in the last floating-point digit to be small relative to each example's tolerance, but we have not verified this.

<a id="security-safety-batch-20261121"></a>

## Added six verification examples for security and functional safety (2026-11-21).

This entry records batch G (security and functional safety) of the additions prompted by the 2026-11-20 review. The local environment was macOS arm64 with Python 3.13 (3.14 for formal verification), an Icarus Verilog 14.0 development build (`ca6b8d3`), Verilator 5.052 for lint only, YoWASP Yosys 0.70 and SBY, and Z3 4.15.3. No new tools were required.

All serve as teaching materials for defensive-side verification; attack procedures are not written. For ISO 26262, NIST SP 800-90B, and FIPS 197, we cite clause numbers and explain the relevant provisions in our own words. We did not reproduce the standards' text. None of the section numbers were cross-checked against the main text, and each README states "Uncross-checked". We make no claims of certification, compliance, or an ASIL rating.

Implementations were performed in parallel for each item and verified by re-executing from the integration runner. Work in progress for the following batch was already in the working tree, so we ran these checks in a separate directory containing only the committed revision plus this batch of six examples.

| Item | Example | Configuration | JUnit (smoke / nightly) | Requirements and goals | Mutation and negative examples detection | Additional injected faults | Self-tests |
| --- | --- | --- | --- | --- | --- | --- | --- |
| G-1 | [Fault-tolerant state machines](examples/local-fsm-hardening/README.md) | 2 plus 2 formal cases | 28/32, plus 28 formal cases | 7 requirements and 23 targets | Eight types. 16 simulation cases and 16 formal counterexamples | Detected 9 of 10. Two were detected by adding scenarios The remaining 1 does not violate the requirement. | 16 |
| G-2 | [Trace key information flow](examples/local-secret-flow/README.md) | 2 plus 2 formal cases | 18/22, plus 18 formal cases | 7 requirements and 28 targets | 5 types. Twelve simulation cases and twelve formal counterexamples. 2 missed diagnoses. | Detected 9 of 11. Detected 1 by adding a scenario The remaining 2 are not visible from the output or do not cause a difference in behavior. | 19 |
| G-3 | [Fault injection campaign](examples/local-fault-campaign/README.md) | 1 | 26 / 32 | 6 requirements and 25 targets | 13 cases (four mutations in the example, three injection errors, five classifier or aggregation errors, and one ledger error) | Detected all 12. 2 detected by adding fixed faults. | 17 |
| G-4 | [Entropy source health tests](examples/local-trng-health/README.md) | 2 | 26 / 34 | 7 requirements and 27 targets | 8 types, 16 detections. One scenario in which the statistical test detects an error shared by the circuit and model, and one unobservable diagnostic case | Detected 11 of 15. Two were detected by adding scenarios The remaining 4 show no difference in behavior | 15 |
| G-5 | [AES-128 encryption core](examples/local-aes/README.md) | 1 plus 1 formal case | 13/15, plus 7 formal cases | 6 requirements and 22 targets | All 9 types detected. One diagnosis missed by random testing alone | Detected 11 of 12. The remaining one shows no difference in behavior | 13 |
| G-6 | [Secure boot](examples/local-secure-boot/README.md) | 2 | 64 / 84 | 7 requirements and 26 targets | 9 types, 18 detections | Detected 10 of 15. The remaining 2 were detected by adding cases. The remaining 5 show no difference in behavior within the scope of this example | 16 |

### Notes on individual items

- **G-1**: Inversion is entered into the register using verification inputs. We proved using k-induction (depth 3) that making the inversion mask a free input causes the system to enter ERROR without granting permission, regardless of how many times a 1-edge 1-bit event occurs. The guarantee covers a single-bit fault. A two-bit counterexample involving the counter and a three-bit state counterexample are recorded separately as diagnostics. When the same lock is encoded in 2's complement, a 1-bit inversion transitions it to a permitted state. Only transient flips in stored bits are in scope. The example excludes faults in combinational logic or checking logic, and stuck-at faults. We have not verified that the synthesis tool does not re-encode the state machine.
- **G-2**: We derive properties from the policy table (which outputs may depend on the key in which states). We proved the four auxiliary inductive invariants as assertions rather than assumptions. A faulty clear operation that leaves a readback copy intact is invisible at the production outputs. Only the internal check detects it. The example observes only digital port values and clocks. It does not cover leakage through power, electromagnetic emissions, or delay.
- **G-3**: The subject is lockstep-monitoring RTL, used without modification. The fault list is extracted from the Yosys netlist, totaling 1,827 faults (29 bits × 3 types × 21 cycles). Structural analysis identified two bits that cannot reach an observed output. We excluded their 126 faults and recorded the rationale and the RTL hash in the ledger. The detection rate across the population was 53.0% (714 of 1,346). Weaknesses in the subject were also identified. At least 80% of the differences occur in `result`, which the comparison excludes. In some cases, resynchronization during recovery propagates the error to the healthy core. The fault counts as detected because it raises an alarm, even though the final value remains wrong. This value is not the diagnostic coverage of ISO 26262.
- **G-4**: The noise source is binary, assuming a minimum entropy of 2 and 1. The false alarm probability was determined exactly using integer dynamic programming and the binomial distribution, matching the total count enumeration. When the false-alarm probability is very low, a practical number of statistical trials cannot reveal an incorrect cutoff shared by the circuit and model. Failures such as alternating sequences are not detected by either test.
- **G-5**: For the S-box, the independent model exhaustively searches for inverses, while the circuit computes the 254th power, using different formulations. Formal verification could not complete the induction step with the actual data path, so it replaced the round results and key expansion with arbitrary values. Proofs are structured as "time and elimination hold for any data path," and ciphertext values are cross-checked via simulation. The example covers encryption only. Countermeasures against side channels and fault injection are outside the scope.
- **G-6**: An SoC that connects the existing core SHA-256 lifecycle RTL without changing files. ROM and images are converted to machine code using a shared ISS assembler (`llvm-mc` is not required). Prepare three incorrect ROMs, such as reading the key while ignoring the judgment and jumping to the image from interrupt processing, and verify that hardware gating stops them. This is matching against the OTP hash value, not signature verification. The example does not cover changes to flash contents after verification.

### Registration and verification

The registration table has 199 items and 177 root jobs; the common simulation runner has 92 cases and 198 configurations (JUnit 1763/2181 items); the automatic selection for kirimasim has 118 cases and 145 configurations; and the common lint covers 218 RTL files, 219 modules, and 533 configurations. The 11 added configurations have zero warnings. The fault injection campaign shares the existing configurations of the target RTL as lint targets.

From the "items with no examples yet" in the manual, I changed six items (security manual), AES (operation manual), and Secure boot (HW/SW manual) to "with execution examples".

The checks covered nine integration-runner jobs in smoke and nightly with the CI time limits, shared lint across 533 configurations (no differences), `check_tb_races.py` (181 testbenches and no candidates), 564 documentation items, and all 2,235 self-tests in 192 groups with none skipped. The only things changed after the all self-tests were this paragraph and the two documents that cite the item counts. We did not run local tests on Linux or kirimasim.

<a id="affected-8b10b-linux-20261121"></a>

## Formal task plan mismatch for 8b/10b found by the Affected workflow (2026-11-21)

In Affected verification for `b38cbc2`, all Linux self-tests passed, confirming the fix for the earlier issue ([YoWASP version of Yosys and `/tmp`](#affected-selftests-linux-20261121)). Of the 168 regression jobs, only [8b/10b encoding formal](examples/local-linecode-8b10b/README.md) failed. In the task for decoder mutation 6, the counterexample violated `ap_accept` instead of the expected `ap_other`. This mutation can violate either property, depending on the counterexample the solver selects. The tool chose `ap_other` as its counterexample on macOS. The same pinned version chose `ap_accept` on Linux. The responsible implementer noted this possibility in the README, but the schedule was fixed to one item.

For the mutation 6 task alone, we enabled only `ap_other` among the reverse-direction properties (`SIDE=3`), ensuring that every counterexample violates the intended property. The first fix also enabled the forward property condition (`SIDE != 2`) for `SIDE=3`. The common formal runner rejected the run because the loaded property list differed from the plan. We also corrected the forward property's condition. Local runs confirmed that all 12 tasks matched their expected results (only `ap_other` fails for mutation 6) and that the self-tests passed. Verification on Linux will be performed in the following Affected steps.

<a id="soc-reuse-batch-20261121"></a>

## Added examples and documents for SoC, reuse, prototype, and verification management (2026-11-21)

Among the additions based on the 2026-11-20 review, this is the record for batch H (SoC, reuse, prototyping, and verification management). The local environment matched [Batch G](#security-safety-batch-20261121), with the addition of pinned SystemC 2.3.4 and its TLM-2.0 headers. No new tools were required. H-7 (VHDL version of APB) has low priority, and since it is not possible to verify locally whether GHDL is available in the fixed version of OSS CAD Suite, work has not started.

The READMEs for the Portable Stimulus, TLM, and high-level synthesis examples explain up front which ideas they model in miniature and that they do not run the actual languages or tools.

| Item | Examples and documents | Configuration | JUnit (smoke / nightly) | Requirements and goals | Mutation and negative examples detection | Additional injected faults | Self-tests |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H-1 | [Reusing test intent](examples/local-portable-scenario/README.md) | 2 | 50 / 90 | 6 requirements and 25 targets | 6 types, 20 detections. Four diagnostic cases in which standalone block tests miss an SoC-only fault | Detected 9 of 12. Two were detected by adding scenarios Two of the three remaining errors are unobservable by this method. One requires usage excluded by the constraints, and the other involves a time-dependent value. | 19 |
| H-2 | [TLM-2.0 and RTL](examples/local-tlm-platform/README.md) | 2 | 28 / 36 | 6 requirements and 13 targets | Detect all 7 types of RTL mutations. 1 error in the TLM model | Detected all 12. Reset omissions are detected by randomizing RTL initial values | 14 |
| H-3 | [Synthesizable self-checking testbench](examples/local-synth-testbench/README.md) | 2 | 26 / 30 | 5 requirements and 14 targets | Detect all 7 types in both configurations. Diagnosis of errors invisible with pass/fail alone | Detected 10 of 11. The remaining one shows no difference in behavior | 13 |
| H-3 | [Trace buffer](examples/local-trace-buffer/README.md) | 2 | 26 / 30 | 5 requirements and 18 targets | Detected all 7 types in both configurations | Detected 8 of 10. The remaining 2 show no difference in behavior | 11 |
| H-4 | [Latency-insensitive comparison](examples/local-latency-insensitive-compare/README.md) | 3 | 27 / 33 | 5 requests, target 14–16 | All 9 types detected. 4 diagnostics | Detected 10 of 12. The remaining 2 show no difference in behavior | 10 |
| H-5 | [Buffer management](examples/local-buffer-manager/README.md) | 2 plus 2 formal cases | 20/24, plus 18 formal cases | 6 requirements and 17 targets | Detected all 7 types 14 formal counterexamples | Detected 10 of 12. One detected by reordering the scenario The remaining 2 show no difference in behavior | 15 |
| H-5 | [OTP](examples/local-otp-fuse/README.md) | 2 | 20 / 24 | 5 requirements and 19 targets | Detected all 7 types | Detected all 12. Detected 3 by adding scenarios and rules | 13 |
| H-5 | [Token bucket](examples/local-rate-limiter/README.md) | 2 plus 2 formal cases | 16/20, plus 26 formal cases | 5 requirements and 16 targets | 5 types. Ten simulation cases and ten formal counterexamples. 4 diagnoses not visible with upper limits alone | Detected 7 of 9. The remaining 2 show no difference in behavior | 13 |
| H-5 | [Downscaling and upscaling](examples/local-image-scaler/README.md) | 2 | 24 / 28 | 6 requirements and 28 targets | 9 types, 18 detections | Detected 9 of 10. One is detected by adding checks. | 11 |
| H-6 | [Verification closure trends](examples/local-closure-trend/README.md) | 1 | 25 / 34 | 8 requirements | Nine counting errors and seven input-rejection cases | 11 to the generator. Three are detected by adding scenarios, all detected. | 12 |

The documents are three: [Verification metrics and closure](docs/method/verification-metrics-and-closure.md), [Simulation performance](docs/method/simulation-performance.md), [Prototyping and post-silicon validation](docs/method/prototyping-and-post-silicon.md), and five templates of `docs/templates/` ([Testbench architecture template](docs/templates/testbench-architecture.md), [Review checklist](docs/templates/review-checklists.md), [Fault injection plan](docs/templates/fault-injection-plan.md), [Analyze a defect that escaped verification](docs/templates/escape-analysis.md), [Formal proof plan](docs/templates/formal-proof-plan.md)). The review perspective includes types of test omissions found in a review of the entire repository on this day.

### Notes on individual items

- **H-1**: Since the fixed version of the environment lacks an RV32I C compiler and linker, the SoC-side instruction sequence is written in the assembler of a shared ISS rather than in C. Constraints are expressed through constructive generation and separate checks, not via a solver.
- **H-2**: The TLM model, RTL, and contract model are written by the same person. TLM time is intentionally coarse; time correctness is verified only on the RTL side. The race condition between clearing and expiring the same edge is built on the assumption that the driver knows the RTL's cycle counting method.
- **H-3**: The example excludes synthesis with FPGA tools, place-and-route, and physical hardware testing. Verification of the post-synthesis structure is limited to counting flip-flops. The signature-aliasing rate assumes that all error sequences are equally likely.
- **H-4**: The specification only specifies that results are output in the order of acceptance. Latency and throughput are outside the scope of the comparison.
- **H-5**: The proof of unboundedness for buffer management uses only 4 buffers; the 8-buffer configuration was excluded because the inductive step did not finish within 5 minutes. The model treats OTP programming pulses as all-or-nothing. It does not cover weak cells or read margin. Token bucket formal verification covers only two small configurations. Reduction and expansion use only nearest-neighbor; bilinear was not chosen because weight rounding causes expected values to fluctuate.
- **H-6**: The history is fictional and does not represent actual project metrics or guidelines. Performance document values are measured on a local high-load computer, reporting both CPU time and wall-clock time. During measurement, the same seed `$random(seed)` was observed to produce different initial values in Icarus and Verilator 5.052. We have not cross-checked which conforms to the standard, nor have we concluded that it is a defect.

### Preliminary checks with kirimasim

A locally built kirimasim at the latest `main` (`cd1bdfafc49e`) passed all 11 Icarus-only examples from this batch and batch G. At the same commit, the CORDIC example added in batch E stops with an internal error ([kirimasim #144](https://github.com/kurochan001/kirimasim/issues/144)).

### Registration and verification

The registration table has 211 items and 189 root jobs; the common simulation runner has 99 examples and 212 configurations (JUnit 1945/2427 items); the automatic selection for kirimasim has 124 examples and 151 configurations; the common lint has 235 RTL files, 236 modules, and 565 configurations. The 32 added configurations have zero warnings. An example of a closure metric without RTL is the `workflow` classification in the lint ledger.

From the "items with no examples yet" in the procedure manual, we changed TLM, scenario reuse, carry-over from prototyping (HW/SW procedure manual), buffer management, and once-writable memory (memory/security procedure manual) to "with execution examples".

We ran smoke and nightly for 12 jobs through the integrated runner under the CI time limits, common lint (565 configurations, no differences), `check_tb_races.py` (188 testbenches, zero candidates), documentation checks (586 items), and all self-tests (202 groups, 2,366 cases, no skips). The only things changed after the all self-tests were this paragraph and the two documents that cite the item counts. We did not run the checks locally on Linux.

<a id="ams-low-priority-20261121"></a>

## Added two low-priority analog/mixed-signal cases (2026-11-21).

These are two cases of F-5 in Batch F (low priority). The procedure and environment are the same as [Batch F](#ams-spice-batch-20261121).

| Example | Configuration | JUnit (smoke / nightly) | Requirements and goals | Mutation and negative examples detection | Additional injected faults | Self-tests |
| --- | --- | --- | --- | --- | --- | --- |
| [I²C open-drain signaling and sampling time](examples/local-i2c-open-drain/README.md) | 3 | 72 / 84 | 4 requirements and 15 targets | Detected all six RTL mutation types and four types of analog negative case | The checks detected nine of ten faults injected into RTL and all four faults injected into the verdict equations. One is detected by adding checks. | 19 |
| [Delta-sigma modulator and CIC](examples/local-sigma-delta/README.md) | 2 | 38 / 42 | 6 requirements and 14 targets | 8 types, 16 detections | Detected 10 of 12. One is detected by adding checks to the self-test | 17 |

- **I²C open-drain signaling**: Only SDA is released; SCL is an ideal signal. The read-side RTL is written within this example because the existing I2C example is the target side. The example covers only the data phase. START, address, and ACK are outside the scope. Not cross-checked against the NXP I2C bus specification.
- **Delta-sigma modulator and CIC**: The CIC example RTL is used without modification, and its configurations (ratio 32, 2-stage and 3-stage) are added to the lint targets. Every modulator state is a fraction with denominator 2^15, so `real` and Python’s `float` produce the same bit sequence without rounding. The model excludes thermal noise, jitter, and finite integrator gain. During verification with the integrated runner, names of SNR checks added after execution collided with simulation case names such as `order1-overload`. The runner failed the run because the expected JUnit case was ambiguous. This is an error invisible in the example's standalone execution. We changed the check name to `<configuration>-check-<check>` and added a test for name collisions.

The registration table has 213 registration items and 191 root jobs; the common simulation runner has 100 examples and 214 configurations (JUnit 1983/2469 items); the automatic selection for kirimasim has 125 examples and 152 configurations; the common lint has 236 RTL files, 237 modules, and 570 configurations. From the "items with no examples yet" in the manual, the Delta-sigma modulator (operation manual) was changed to "with execution example."

What was confirmed was the smoke and nightly of the 2 jobs in the integration runner (with the same time limit as CI. The example of the Delta-sigma modulator with the name corrected was redone subsequently: common lint (570 configurations, no diffs), `check_tb_races.py` (191 testbench candidates, 0 items), document inspection (589 items), all self-tests (204 groups, 2,402 items, no skips). Adding two questions to section 38 of the FAQ required renumbering the questions that follow. No links use those numbers. The only things changed after the all self-tests were this paragraph and the two documents that cite the item counts.

After the above verification, running the Delta-sigma modulator example with the latest `main` kirimasim (`cd1bdfafc49e`) resulted in the testbench `wire real` being rejected. A `real` net in this form is prohibited by Clause 6.7.1. Icarus accepted it as an extension, so the difference was not a kirimasim defect. We changed the `real` variable to use a continuous assignment. The example passed its self-tests, the integrated smoke and nightly runs, and the kirimasim smoke run. All self-tests have also been redone (see the paragraph below). None of the other examples in the repository contain `wire real`.

The full self-test rerun also passed: 2,402 tests in 204 groups, with no skips. The only change made after this execution is this paragraph.

<a id="debug-spec-check-20261121"></a>

## Comparison of the debug example with the RISC-V Debug Specification (2026-11-21)

Cross-checked [Debug example](examples/local-riscv-debug/README.md), which was left as "not cross-checked against the specification" in batch C, with the approved RISC-V Debug Specification 1.0 (tag `1.0`, commit `5695c0aaa7a3`). The review covered the portions implemented here: DMI register addresses, the bits in `dmcontrol`, `dmstatus`, and `abstractcs`, the abstract register-access command format, `dcsr` and `dpc`, and the `dtmcs` and `dmi` formats. The specification body was not copied.

Fixed two discrepancies. `dmcontrol.haltreq` is a field that reads as 0, but the written value was being read back; and `cmderr` was set to 2 instead of 3 for accesses to registers not present in the hart. We added a read from a register absent from the hart to the fixed scenario and confirmed that the behavior before the fix makes the test fail. The README explains the remaining differences in instruction-register encoding (the existing TAP uses four bits) and the omitted features, including `havereset`, `ndmreset`, and `dmireset`. Did not change the shared core or the ISS.

On the same day, we decided to leave the remaining two items of Batch C as is. Debug signals occupy the upper bits of an existing port. Giving them their own named port would trigger unconnected-port lint warnings in the two SoCs that use the core. The environment header of the public RISC-V test programs requires changes to the shared core and shared ISS to revert to the upstream version, affecting many examples using the core.

After fixing, we re-ran the 18 smoke and 22 nightly tests for this example from the integrated runner, and updated the lint baseline only for the four targets whose source hashes changed (the number of issues did not change).

A build from another project was putting the local machine under heavy load. Each of the two full self-test runs had one failure, in a different case each time. Neither is related to the changes in this instance.

- The first time was a timeout for the full test of [ECC example](examples/local-ecc/README.md). This had occurred once before. Rerunning the test in isolation passed.
- The second time, one of the integration runner tests (`test_cancellation_stops_detached_grandchild`) read the pid file written by the child process while it was in the empty state immediately after creation. Test time races become apparent under high load. We changed the code to write the PID under a temporary filename and then rename it. Repeated runs passed.

The third full self-test run passed all 2,402 cases in 204 groups, with no skips. The only change made after this execution is this paragraph.

<a id="affected-gcc-warning-20261121"></a>

## GCC warnings found in Affected (2026-11-21)

In the Affected workflow for pushed commit `cf45659`, all 191 regression jobs passed on Linux, confirming [Fix to the 8b/10b formal checks](#affected-8b10b-linux-20261121) and the Batch G, H, and F-5 examples on Linux. Across the full self-test suite, only one of 206 checks failed, in [Latency-independent comparison example](examples/local-latency-insensitive-compare/README.md).

The cause was the C++ driver generated by that self-test. A `while` and the following statement shared a line. GCC on Linux issued `-Wmisleading-indentation`, and `-Werror` stopped compilation. macOS clang does not issue this warning, so it passed locally. We reproduced the issue locally by compiling with GCC 16 and the same options, then rewrote the driver using parentheses and line breaks. When compilation stops, the compiler message is included in the test results. This example’s self-tests passed both when `c++` selected GCC 16 and when it selected clang. Since only this example's test file changed, we did not rerun the entire self-test suite. Confirm Affected in Linux as follows.

<a id="domain-expansion-20261123"></a>

## Verification examples across 12 domains: interrupts, memory ordering, communication, etc. (2026-11-23)

We took over the RTL, testbenches, and design notes present in the November 22 working tree and added [Entry point for 12 examples and aggregation](examples/local-domain-expansion/README.md). Python models, RTL, requirements, mutations, and tests for each example were created for this repository. Public references consulted for CAN FD and USB, and the adopted frame formats and timing approximations are documented in each example's README.

- Two configurations for each example in Icarus Verilog. smoke: 144 child executions, 24 coverage determinations per configuration; nightly: 192 child executions, 24 coverage determinations. Each profile detected all four mutation types in both configurations of all 12 examples. For each child, the parent checks exit status, JUnit, seed, profile, coverage, and source hashes.
- With SBY, Yosys, and Z3, we proved that the multiplier product appears after the specified number of stages and that both harts cannot read zero in the SB test when both execute a fence. We verified cover reachability and the counterexample for each corresponding faulty implementation separately.
- Added 15 RTL files, 15 modules, and 29 configurations to the common lint of Verilator 5.052. All new configurations have zero warnings. The existing warning ledger is carried over as is.

<a id="review-interrupt-lin-20261129"></a>

## Fixes to the integration of 12 examples, interrupt and LIN additions, and UVM download diagnostics (2026-11-29)

Reviewed the repository and fixed the issues found. Additionally, added two examples and procedures to supplement the interrupt paths and automotive bus. We used Ubuntu 24.04 (x86-64, two logical CPUs), Python 3.13.18, Node.js 22, GCC 13, and tools built from pinned commits: Icarus 14.x (`ca6b8d3`), Verilator 5.052, OpenSTA, and SystemC.

### Items fixed during review

- **The 12 examples from 2026-11-23 were not reachable from the guide**: the 12 examples were linked only from [Aggregation entry point](examples/local-domain-expansion/README.md). They were absent from the topic tables in [Verification examples](examples/README.md) and the root README, the topic guides, and the list in [Shared runner](examples/local-common/README.md). Added the 12 examples to the domain tables and the procedure documents for [Processors](docs/method/processor-verification.md), [Bus protocols](docs/method/bus-protocol-verification.md), [Automotive systems](docs/method/automotive-verification.md), [Memory](docs/method/memory-verification.md), [Low power](docs/method/low-power-verification.md), [Asynchronous](docs/method/asynchronous-verification.md), [Networking](docs/method/network-verification.md), and [Hardware/software integration](docs/method/hw-sw-integration-verification.md). Added links to the examples in the [Inspection of gaps in the verification area](docs/method/verification-gap-review.md) table. Updated the "items with no examples yet" section in the processor procedure document to match the current state of the multiplier and interrupt sources.
- **Assignment of JTAG-to-APB commands**. [JTAG-to-APB examples](examples/local-jtag-apb/README.md) assigns the all-ones instruction (the two-bit value `3`) to APB access and `2` to BYPASS. IEEE 1149.1 specifies that all 1s map to BYPASS. We kept the RTL and clarified in the README that the assignment was chosen for this tutorial. [JTAG TAP example](examples/local-jtag-tap/README.md) uses the assignment specified by the standard.
- **Flash command numbers**: [Flash control example](examples/local-flash-ctrl/README.md) defines its own command numbers. It uses `D8` for erase-all and `C7` to clear a fault. On many serial NOR devices these codes instead mean 64 KB block erase and whole-chip erase, respectively. To avoid confusion with actual device numbers, I listed representative data sheet numbers and added a note.
- **SB RISC-V fence types**: We clarified that the fence in [SB RISC-V example](examples/local-rvwmo-litmus/README.md) corresponds to RISC-V `fence w,r` (or `fence rw,rw`) and that `fence.tso` does not forbid this outcome.
- **USB line and remainder notation**: We documented that `J=01` in [USB example](examples/local-usb-linecode/README.md) uses `{D−, D+}` bit order. The receiver compares `0x06` and `0xb001`, which are the bit-reversed forms of the USB 2.0 specification's residues `01100b` and `1000000000001101b`, respectively.

We checked the CAN FD example's CRC17 and CRC21 polynomials, initial values and fixed-stuff-bit counts, its DLC-to-data-length mapping, and the USB PID and CRC polynomials against published values. No discrepancies were found.

### Cause of CI failure (unresolved)

The nightly run for `df6d3e9` passed on 2026-11-26. On November 27 and 28, environment setup failed. The GitHub Actions logs show that `examples/local-uvm/setup_uvm.py` stopped with `download SHA256 mismatch` during the November 28 Kirimasim latest run. The acquisition result from the Accellera official archive no longer matches the fixed SHA-256. Nightly `setup_environment.py` also includes the same acquisition. The work environment could not reach the artifact host to download the nightly outputs, so we could not identify which check had failed.

When verification fails, the downloader now reports the received content’s SHA-256 hash, byte count, file signature (gzip or HTML), and HTTP status. These details help distinguish a changed upstream distribution from a download that returned different content, such as an HTML page. We also added `setup_uvm.py --archive` and `setup_environment.py --uvm-archive` as ways to supply a previously downloaded archive. The matching is the same. The fixed hash has not been changed. If the change is from the distribution source, a decision is required to verify the content before updating the fixed value.

The known [Internal error of CORDIC](docs/case-study-kirimasim/README.md#cordic-constant-branching-within-generate-kirimasim-144) was the only failure in Kirimasim latest (163 of 164 passed). In the 11-27 run, the UVM check stopped at `src/base/uvm_policy.svh:51` as before, so UVM support had not advanced.

### Added items

- [Interrupt verification workflow](docs/method/interrupt-verification.md): Divided into source, pending and clearing, enabling, selection, CPU acceptance, and software completion, and mapped existing interrupt examples by stage and conflict. The guide also lists topics awaiting examples, including CLIC, AIA, MSI, and latency measurements.
- [mtime and mtimecmp](examples/local-clint/README.md): Circuit for reading and writing 64-bit registers from 32-bit APB in a SiFive CLINT-compatible layout. An independent Python model checks each clock for unsigned comparison, including equality, torn reads and retries, the two-write and three-write mtimecmp update sequences, and wraparound at 2^64. Only the two-write sequence raises a spurious interrupt. Two configurations, six requirements, 19 coverage goals, and four mutation types.
- [LIN responder node](examples/local-lin/README.md): A protocol model operating in bit times checks break detection at the 11-bit threshold, sync, protected-ID parity, classic and enhanced checksums, response spacing, interbyte gaps, release on a bit error, and reception after an error. Two configurations, five requirements, 19 goals, and four mutation types. The self-test checked the protected IDs against published values for IDs 0x00–0x03, 0x3C, and 0x3D. We did not compare the implementation against the text of the LIN standard (ISO 17987).
- Added 8 items to [Glossary](docs/glossary.md) (mtime, mtimecmp, CLINT, ACLINT, spurious interrupts, claims and completions, SB Rutherford, CAN FD, LIN, USB NRZI) and 41 sections (Q184–Q186) to [FAQ](docs/faq.md).

### Checks

- Both new examples passed smoke (12 runs each) and nightly (16 each) when run directly and through the integrated runner. Each configuration met 19 of 19 goals, and each example detected all eight expected mutations. Self-tests: 8 cases for mtime/mtimecmp, 9 cases for LIN.
- The aggregate smoke run for all 12 examples passed, as did self-tests for the examples whose READMEs were corrected. The SB litmus and multiplier self-tests included formal verification using YoWASP SBY, Yosys, and Z3.
- Shared lint passed all 606 checks. The existing 599 configuration has no differences from the ledger (the same warnings are reported even with Verilator 5.052 built on Linux). The new 4 configuration has zero warnings and was added to the ledger.
- `check_tb_races.py` has zero candidates in the 205 testbenches. Document inspection: 620 check passed.
- Full self-test suite: 212 of 219 groups passed, across 2,513 tests. All seven failing groups (I2C open-drain, Liberty versus SPICE, power-on reset, PWM and SPICE, SAR ADC, SPICE cosimulation, and SPICE regression) failed because `lsi-ngspice-config` was missing. It could not be built because this working environment cannot connect to the ngspice source (SourceForge). The inputs for these seven groups have not been changed this time.

The work environment could not reach the official Accellera UVM and ngspice sources, so we did not run the UVM examples or the full nightly suite locally. Verification is performed with Affected and Nightly (Nightly is halted until the UVM acquisition above is fixed).

<a id="fpga-constraint-picoseconds-20261204"></a>

## Compare the FPGA clock constraint as a period (2026-12-04)

FPGA verification (`fpga.yml`) had failed four place-and-route checks on every run since it was added on December 3. Place and route itself succeeded in all four, with achieved frequencies of 62 to 65 MHz. The check script (`tools/run_fpga.py`) was at fault. nextpnr keeps a clock constraint as a whole number of picoseconds, so it rounds 12 MHz (83,333.33 ps) to 83,333 ps and reports `12.00004768 MHz`. The check compared that value with 12 MHz at a relative tolerance of 1e-6 and treated the correct constraint as a mismatch.

The reported value in the CI evidence corresponds to 83,333.00 ps. The check now compares periods and accepts a difference below 1 ps. New tests pass the value that CI actually reported, and reject constraints two or more picoseconds away, 12.1 MHz, 11.9 MHz, zero, a negative value and NaN. The pinned OSS CAD Suite is not installed locally, so place and route and bitstream generation were not run here. The four bitstream steps, which the failing check had stopped until now, will run for the first time in the next FPGA verification.

Checks run: the FPGA tests, document inspection (1,245 checks), `check_tb_races.py` (206 testbenches, no race candidates), and the full self-test suite (219 groups, 2,531 tests, no skips).

<a id="kirimasim-binary-identity-20261205"></a>

## Stop hashing the kirimasim binary at every tool start (2026-12-05)

Since December 3, `local-apb-irq-coverage` had reached its 900-second job limit in Kirimasim latest, after 767 of its 822 simulations. The run over all examples had also grown from about 1,800 seconds to 3,342 seconds. Dividing each example's added time by its number of kirimasim starts gave a median of 0.54 seconds per start across 165 examples, the same whatever the length of the simulation.

The adapter in this repository (`tools/run_kirimasim_examples.py`) was the cause. Each time it started kirimasim in place of `iverilog` or `vvp`, it read the whole binary and computed its SHA-256 again. From commit `7f4f3dba` on December 3, kirimasim builds the Z3 constraint solver by default, and the debug build that CI uses (the `dev` preset) grew from 508 MB to 1.08 GB, mostly debug information. Hashing took about twice as long. kirimasim's own start-up became only about one millisecond slower. This is not a kirimasim bug, so no issue was filed. On macOS the binary is 58 MB, so the slowdown did not show there.

The adapter now works as follows.

- The copy of the binary in the output directory is made read-only, and its SHA-256 is computed once at the start.
- At each tool start, the adapter compares the device, inode, size and modification time. Replacing or rewriting the file changes at least one of them.
- When the campaign ends, the adapter compares both the identity and the SHA-256. This also catches a rewrite that restores the size and modification time. The documents already described this as checking the SHA-256 before and after execution.
- The hash is computed one mebibyte at a time instead of reading 1 GB into memory at once.

Tests check that the binary becomes read-only, that a rewrite changing the size is caught at a tool start, that a rewrite restoring the size and modification time is caught when the campaign ends, and that replacing the file is caught at a tool start.

In an Ubuntu 24.04 virtual machine (aarch64, g++ 13.3.0), the latest kirimasim (`56bf484f`, debug build with Z3) ran `local-apb-irq-coverage` and `local-ram-ports` through the adapter before and after the change. The verdicts (2 of 2 pass), 45 lowerings, 846 simulations and the exit codes (843 zeros and 48 ones) were the same. `local-apb-irq-coverage` went from 522.3 to 59.4 seconds, and `local-ram-ports` from 27.4 to 3.3 seconds.

Checks run: document inspection (1,245 checks), `check_tb_races.py` (206 testbenches, no race candidates), and the full self-test suite (219 groups, 2,532 tests, no skips). CORDIC still fails until kirimasim issue #144 is fixed. In the UVM check of Kirimasim latest, the UVM library parses, and lowering `local-uvm` stops at the unsupported `virtual interface class property`.

<a id="kirimasim-ams-sar-adc-20261205"></a>

## A SAR ADC closed through a SPICE circuit with kirimasim-ams (2026-12-05)

[The new example](examples/local-ams-sar-adc/README.md) closes the SAR logic of the real-number model example through a kirimaspice circuit during one HDL run, using the kirimasim-ams VPI bridge. It runs on kirimasim and on Icarus Verilog and compares the two hosts bit for bit. The circuit (a sampling switch, a hold capacitor, a resistor DAC with a load and a comparator) and all its values are written for this repository. The expected codes and voltages come from closed forms in `model.py`, which does not read the netlist.

`tools/setup_kirimasim_ams.py` builds kirimaspice's C API, kirimasim and the bridge from the three commits in `tools/kirimasim_ams.json`, which are the commits that the pinned job of kirimasim-ams CI tests together (kirimasim 0.4.0). It records the SHA-256 of every installed file and diagnoses the installation with an RC run through the bridge. Affected and Nightly build it into a separate cache keyed by the SuiteSparse version, check it before use, and add it to `--tool-bin`. The registry gained one entry, giving 229 entries and 195 root jobs.

While sizing the cases, kirimasim turned out to slow down with the square of the run length under the bridge. A minimal VPI plug-in that registers one callback per time step reproduced it on kirimasim 0.4.0 and on the latest `main` (0.5.0, `8053b96f`). The cause is a linear search over every VPI handle created so far, and it was filed as [kirimasim #198](https://github.com/kurochan001/kirimasim/issues/198). On the latest `main`, each value written through VPI also scans every callback registered so far, which was added to the issue. With the same results, the full fixed case took 2.3 seconds on Icarus, 1,418 seconds on kirimasim 0.4.0 and 728 seconds on `main`. Until it is fixed, kirimasim runs 15 threshold conversions and the 4 ns clock, and Icarus runs the whole matrix.

Three findings went to kirimasim-ams. With a 0.1 ns step and 1 ps ticks, about a third of the committed points land 1 ps after the `.tran` grid, because a step that rounds a few ulps past a tick gets a second, almost 1 ps step. kirimaspice counts that step, so a run reaches ITL5 at about 78% of its points ([#1](https://github.com/kurochan001/kirimasim-ams/issues/1)). The bridge then reports only `transient step failed; rollback before retry` ([#2](https://github.com/kurochan001/kirimasim-ams/issues/2)). The kirimasim slowdown above also deserves a note in the bridge's guide to speed ([#3](https://github.com/kurochan001/kirimasim-ams/issues/3)). The example sets `.options itl5` to ten times the number of points and compares each decision with the records within one analog step of it, so neither changes its results.

Results: smoke (24 tests) and nightly (26 tests) passed on macOS arm64. All 192 conversions at 20 ns gave the ideal codes. All 53 kept inputs at 4 ns gave the predicted codes, 22 of which differ from the ideal codes. The two hosts agreed in every pin, every voltage record and every synchronization count. Seven faults planted in the generated netlist were all detected. The example has not yet run on Linux; the next Affected run will build the toolchain there for the first time.

Checks run: the example's self-tests and smoke after the last change, document inspection (1,245 checks), `check_tb_races.py` (207 testbenches, no race candidates), and the full self-test suite (220 groups, 2,553 tests, no skips). In the UVM check of Kirimasim latest (0.4.1, `81e6e9f21cc4`), the UVM library parses, and lowering `local-uvm` still stops at the unsupported `virtual interface class property`.

<a id="uvm-archive-cache-20261205"></a>

## Keep the checked UVM archive in a CI cache (2026-12-05)

On the push of the kirimasim-ams example, Affected failed while preparing the environment, before any example ran. The Accellera site had answered the UVM download with a 12,113-byte HTML page instead of the archive, and `setup_uvm.py` rejected it by its SHA-256. Kirimasim latest downloaded the archive correctly at about the same time, and a download from a workstation afterwards matched the pinned SHA-256, so the page was a passing refusal rather than a changed archive. The same failure had been seen before; the only response then was to show what was received.

`setup_uvm.py --fetch <file>` now only downloads the archive and writes it to a new file once its SHA-256 matches. Affected, Nightly and Kirimasim latest restore the archive from a cache keyed by the hash of `setup_uvm.py`, which holds the pinned SHA-256. On a miss they download and save it. The setup always reads it through `--archive`, which checks the SHA-256 again before extracting. In Kirimasim latest the UVM steps stay a signpost: a failed download is not saved and does not decide the run.

Tests check that `--fetch` writes nothing when an HTML page arrives and writes the archive when the hash matches, and that in all three workflows the cache is restored before the download, saved only on a miss, and used by the step that prepares UVM. Removing `--uvm-archive` from Affected, or saving in Kirimasim latest after a failed download, makes the workflow test fail.

Checks run: a download of the archive with `--fetch` and its extraction with `--archive` (SHA-256 matched), the workflow tests (41 tests), document inspection (1,245 checks), `check_tb_races.py` (207 testbenches, no race candidates), and the full self-test suite (220 groups, 2,555 tests, no skips).

<a id="kirimasim-uvm-progress-20261205"></a>

## kirimasim gets further through UVM (2026-12-05)

Each Kirimasim latest run checks whether kirimasim can process the pinned UVM 1800.2-2020.3.2. The check reports only and does not decide the run. The three runs on 2026-12-05 were all built on Linux with GCC 13.3.0.

| Run (UTC) | kirimasim | UVM library parse | First unsupported construct when lowering `local-uvm` |
| --- | --- | --- | --- |
| 01:42, scheduled | 0.4.1 (`81e6e9f21cc4`) | Pass | `virtual interface class property`, at `src/base/uvm_resource.svh:60` |
| 13:21, push of `922548f` | 0.5.0 (`d244de0d75ea`) | Pass | `container of unpacked structures with member defaults`, at `src/reg/uvm_reg_map.svh:2058` |
| 15:15, push of `af02053` | 0.5.0 (`0cb468e7494e`) | Pass | Same as the row above |

kirimasim no longer stops at the class property in the base layer. The new stop is in the register layer. `accesses[$]` there is a queue of `uvm_reg_bus_op` structures, and `uvm_reg_bus_op` gives its `data` member a default value (`data=0` in `src/reg/uvm_reg_item.svh`). `local-uvm` uses the register layer through its adapter (`apb_adapter extends uvm_reg_adapter`), so it cannot run until this construct is supported.

Lowering still ends with exit status 2, so the condition for starting in [When kirimasim supports UVM](docs/case-study-kirimasim/README.md#when-kirimasim-supports-uvm), a UVM check that ends with exit status 0, is not met yet. The UVM examples were not run on kirimasim. The table in that section, which showed the status as of 2026-11-07, now shows these results. A macOS build of the latest `main` (`29bbb7a667f4`, AppleClang 21, `release` preset) also parses the library and stops at the same place, now that [#110](https://github.com/kurochan001/kirimasim/issues/110) is fixed. The same section now notes that [#111](https://github.com/kurochan001/kirimasim/issues/111) added a first subset of concurrent assertions, untested with these examples, and the handoff guide gives the new stop point. In both runs on 0.5.0, 165 of 166 examples passed, and the only failure was the known CORDIC failure (kirimasim #144).

Checks run: the UVM check on the macOS build above, document inspection (1,245 checks), `check_tb_races.py` (207 testbenches, no race candidates), and the full self-test suite (220 groups, 2,555 tests, no skips).

<a id="kirimasim-uvm-adapter-20261206"></a>

## The UVM examples get a kirimasim adapter, and a trial with UVM 2020.3.1 (2026-12-06)

kirimasim's README says it runs UVM, so the UVM examples were tried on the latest `main` (`88ce928ca991`, 0.5.0). The run used a macOS build (AppleClang 21, `release` preset) and the Linux build of Kirimasim latest.

Kirimasim latest on Linux (GCC 13.3.0, run of 2026-12-05 22:28 UTC, started by hand) gave the same UVM check result as macOS. Its smoke run passed 165 of 166 examples; the only failure was the known CORDIC failure (kirimasim #144).

With the pinned UVM 1800.2-2020.3.2, kirimasim cannot run any of them yet. Every design that imports `uvm_pkg` stops at lowering at `src/reg/uvm_reg_map.svh:2058`, even a top with only `import uvm_pkg::*;` and `run_test()`. That line is the queue `uvm_reg_bus_op accesses[$];`, whose structure gives `data` a default value in 2020.3.2 but not in 2020.3.1. kirimasim's UVM results use 2020.3.1. A design note of kirimasim keeps containers of structures with member defaults unsupported, so it was requested in kirimasim [#203](https://github.com/kurochan001/kirimasim/issues/203).

The [adapter](tools/run_kirimasim_examples.py) gained a `uvm` suite, step 2 of [When kirimasim supports UVM](docs/case-study-kirimasim/README.md#when-kirimasim-supports-uvm). It selects the 12 registered UVM examples (13 jobs) and stands in for Verilator. The build saves the SIR, and the `V<top>` it leaves checks the saved design and runs it. Two known C++ harnesses are reproduced, including exit status 2 when the events run out before `$finish`. The coverage database of one harness is written from kirimasim's coverage file, for `cover property` statements only. With the pinned library the suite passed 0 of 13 jobs on macOS: all 13 builds stopped at the line above.

A trial, which is not a record of passing, used UVM 2020.3.1 from kirimasim-uvm-tests in a scratch copy whose version string said 2020.3.2. The runners were started directly with the adapter's commands, because `run_regression.py` accepts only the pinned library.

| Result | Examples |
| --- | --- |
| Every check passed | `local-uvm` (13), `local-generated-ral` (15), `local-register-spec` (17), `local-uvm-hierarchy` (16), `local-uvm-migration` (25), `local-uvm-reactive` (20) |
| Stops at the check of covergroup bins, which kirimasim's coverage file identifies by ordinal | `local-uvm-random`, `local-uvm-coordination` |
| Lowering ends in an internal error | `local-uvm-multiclock` |
| Lowering reports an unsupported construct | `local-uvm-outstanding`, `local-uvm-layering`, `local-uvm-reg-sequences` |

For `local-uvm-reactive`, the copy also took the rule of 2020.3.2 that a sequence whose parent ends while the test is ending is killed without the `SEQPRTZMB` warning. Without it, 2020.3.1 warns once at the end, and the runner rejects the warning.

The trial led to these changes and reports:

- kirimasim [#202](https://github.com/kurochan001/kirimasim/issues/202) (bug): a virtual method that uses a virtual interface whose interface has no instance ends lowering in an internal error. `local-uvm-multiclock` compiles the package of `local-uvm` for one class without instantiating its interface.
- kirimasim [#204](https://github.com/kurochan001/kirimasim/issues/204) (bug): the coverage file gives every embedded covergroup of a class the class's name.
- kirimasim [#205](https://github.com/kurochan001/kirimasim/issues/205) (request): name each bin in the coverage file.
- The runner of `local-uvm-migration` accepted only Icarus's spelling `1ps` of the VCD timescale. IEEE 1800-2023 21.7.2.1 writes the number and the unit as two tokens, as kirimasim does. The runner now accepts both and still requires 1 ps.
- The table of UVM examples in the case study now lists the 12 examples that take the UVM library. It had listed `local-mxfp4`, which does not use the library, and lacked three. The handoff guides give the new status.

Checks run: the adapter's self-test (27 tests), the uvm suite on macOS with the pinned library, document inspection (1,245 checks), `check_tb_races.py` (207 testbenches, no race candidates), and the full self-test suite (222 groups, 2,561 tests, no skips).

<a id="kirimasim-adapter-review-20261206"></a>

## Review of the UVM adapter and a documentation refresh (2026-12-06)

A review of the [`uvm` suite](tools/run_kirimasim_examples.py) found these problems, and the adapter now handles each one:

| Finding | Effect before the fix | Now |
| --- | --- | --- |
| kirimasim exited with 0 but wrote no result file, or one with an unknown end reason | `V<top>` returned 0. The coverage harness also wrote `coverage.dat`, so the run could count as a normal end | `V<top>` records an error and returns 2 |
| The coverage file was not a JSON object, or a cover name was not a string | The adapter stopped with a Python exception and exit status 1, which the audit reads as an expected `$fatal`. No event was written | The event records the error, and the exit status is 2 |
| A source index of -1, or a count given as a number with a fraction, a Boolean or a string | Accepted. Index -1 named the last source file | Rejected |
| Files without `` `timescale `` | Got 1ns/1ps. Verilator gives them 1ps/1ps, so the `#1` and `#2` in `local-uvm`'s package lasted 1,000 times longer | Get 1ps/1ps |
| `local-uvm-reg-sequences` builds with `--binary --coverage-user` | No `coverage.dat` was written. Verilator's `--binary` main writes it at either end | Written as Verilator does |
| A comment said that iverilog and vvp stay what they are | Both go through kirimasim in the uvm suite too | The comment says so |

The last three could only make a run fail, never pass. The adapter's self-test now has 28 tests. The new tests check the lowering arguments, `--load-sir`, a missing result file and the `--binary` coverage file. Putting back each of six defects made at least one test fail: the missing-result case, the timescale, the `--binary` coverage, the negative index, a dropped `--load-sir` and dropped defines.

The trial with UVM 2020.3.1 was run again with the fixed adapter, and every result was the same:

- Six examples passed every check.
- `local-uvm-random` and `local-uvm-coordination` stopped at the covergroup bins.
- The same three unsupported constructs stopped `local-uvm-layering`, `local-uvm-outstanding` and `local-uvm-reg-sequences`.
- `local-uvm-multiclock` ended in the internal error of kirimasim #202.

With the pinned library the uvm suite again passed 0 of 13 jobs.

The documents now give the state as of 2026-12-06:

- **README, roadmap item 5:** this still gave the UVM status of 2026-11-07. It now gives the stop at the register-layer queue (kirimasim #203), the `uvm` suite and the trial.
- **Case study:**
  - The AXI4 file-name limitation [#74](https://github.com/kurochan001/kirimasim/issues/74) was fixed on 2026-11-28. On 2026-12-06, kirimasim 0.5.0 (`88ce928ca991`) accepted a `reg [2047:0]` file name in `$dumpfile`, `$fopen` and `$value$plusargs`. The testbench keeps `string`.
  - The case study and the CORDIC README now say that CORDIC still stops on 0.5.0 with the same SIR verifier error (#144). An adapter run on macOS reproduced the error.
  - The registry count is now 229.
- **SAR ADC README and the environment guide:**
  - kirimasim-ams fixed [#1](https://github.com/kurochan001/kirimasim-ams/issues/1) after the pinned commit (`b2d99281`).
  - The pinned job of kirimasim-ams CI moved to kirimasim 0.5.0 and kirimaspice `60c52d5` later on 2026-12-05.
  - This example still uses the earlier set and has not been run with the new one.
- **Handoff guide:** the plan counts are updated. Document checks are still 1,245, and the self-test suite has 222 groups.
- **CI guide:** it now links the new section on running the UVM examples.

Checks run: the adapter's self-test (28 tests), the trial and the pinned uvm suite above, document inspection (1,245 checks), `check_tb_races.py` (207 testbenches, no race candidates), and the full self-test suite (222 groups, 2,562 tests, no skips).

<a id="dram-and-status-20261226"></a>

## A DRAM controller example, a DRAM guide and the status of UVM on kirimasim (2026-12-26)

The guides, the examples and the registry were checked for what they lack for the verification of DRAM controllers and memory subsystems.

| Finding | What was done |
| --- | --- |
| The only DRAM example handled one request at a time with a fixed command sequence. Start-up, mode registers, bursts, bank groups and write masks had no example | Added [start-up, mode registers and bursts](examples/local-dram-burst/README.md): a controller that looks ahead, a device model that obeys its own mode registers, and checks of rules, data and progress |
| No guide covered a DRAM controller as a whole | Added [Verifying DRAM controllers and memory subsystems](docs/method/dram-verification.md), 8 glossary terms and 3 FAQ entries |
| The PHY boundary, several ports, and a UVM environment with an exchangeable verification IP have no example | Filed as issues [2](https://github.com/kurochan001/lsi-verification-handbook/issues/2), [3](https://github.com/kurochan001/lsi-verification-handbook/issues/3) and [4](https://github.com/kurochan001/lsi-verification-handbook/issues/4) |
| Open items stood only in the tables of the guides | Collected in issue [6](https://github.com/kurochan001/lsi-verification-handbook/issues/6) |
| Three rows said "not started" although the examples exist: the formal proof of data integrity, the formal checks of registers, and the built-in register sequences | Corrected |
| The totals of the shared runner in the [examples index](examples/README.md) were those of an earlier state | Recomputed from the registry: 115 examples, 244 configurations, and 2,202 and 2,748 JUnit tests for smoke and nightly |
| The status of UVM on kirimasim dated from 2026-12-06 | Updated, see below. Issue [5](https://github.com/kurochan001/lsi-verification-handbook/issues/5) asks for a run with the pinned library |

The new example was written for this repository. No code of other projects was used. Its limits are not those of a standard, and the texts of the JEDEC and DFI documents were not consulted.

### UVM on kirimasim

The [daily run of 2026-12-25](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/51863770868) parses and lowers the pinned UVM 2020.3.2. The trial of 2026-12-06 was repeated with the release archive of kirimasim 0.7.3 for Linux x86-64 and a scratch copy of UVM 2020.3.1. Nine of the 12 UVM examples passed every check. `local-uvm-random`, `local-uvm-coordination` and `local-uvm-reg-sequences` stopped only where covergroup bins are read ([kirimasim #205](https://github.com/kurochan001/kirimasim/issues/205)). The [case study](docs/case-study-kirimasim/README.md#when-kirimasim-supports-uvm) has the table. The trial led to two changes:

- `examples/local-uvm-migration/tb/top.sv`: a variable of an `initial` block got its value in the declaration, without the keyword `static` that IEEE 1800-2023 6.21 asks for. kirimasim 0.7.3 reports an error, Verilator does not. The value is now assigned in a statement of its own.
- `examples/local-uvm-reg-sequences/model.py`: the reference model refused the unknown read data that a four-state simulator shows during the first write to a memory word. It now ignores them on a write, and refuses unknown bits on a read with a message of its own. A test was added.

CORDIC, which stopped on kirimasim until #144 was closed, passed with 0.7.3.

### Checks run

In a Linux x86-64 environment with Python 3.13:

- `local-dram-burst` with the pinned Icarus (`ca6b8d37`): smoke (26 JUnit tests) and nightly (30) passed. Both configurations reached all 37 goals, and each of the 10 mutations was detected in both with the planned label. Smoke also passed with kirimasim 0.7.3.
- The two lint configurations of the new RTL gave no warning with a development version of Verilator 5.053. The lint run of the whole repository needs the pinned version and was not made.
- Document inspection (1,257 checks) and `check_tb_races.py` (208 testbenches, no race candidates).
- Self-tests: 188 of the 223 groups passed, among them the tools, `local-common` and the examples whose code changed. The other 35 need tools that this environment lacked (YoWASP, ngspice, OpenSTA, cocotb, PeakRDL, the pinned Verilator). They are left to CI.

### Not checked

- The pinned Verilator 5.052 and the pinned UVM 2020.3.2 were not available in the environment of these changes. The two changed UVM examples were run with a development version of Verilator 5.053 and the scratch copy of UVM 2020.3.1. `local-uvm-migration` passed in both modes (25 and 27 tests). `local-uvm-reg-sequences` failed at the names of covergroup bins, the known difference of newer Verilator versions in [issue 1](https://github.com/kurochan001/lsi-verification-handbook/issues/1), and passed its other cases.
- macOS, and a nightly run of the whole registry.

<a id="docs-npm-update-20261227"></a>

## Update the npm packages of the document check, and turn on the security settings (2026-12-27)

The security settings of the GitHub repository were checked. Private vulnerability reporting, to which `SECURITY.md` sends reporters, secret scanning with push protection, and Dependabot alerts were off, and `main` had no protection. With the maintainer's approval all of them were turned on. A ruleset now refuses force pushes to `main` and its deletion; direct pushes work as before. [Issue 7](https://github.com/kurochan001/lsi-verification-handbook/issues/7) lists what is still open. A scan of all 208 commits with gitleaks reported 26 places, all of them hashes or ordinary code.

`npm audit` named 13 packages in `tools/docs/package-lock.json` (12 high, 1 low). They are used only to parse the Mermaid diagrams of this repository.

| Package | Before | Now |
| --- | --- | --- |
| `mermaid` | 11.12.2 | 11.17.2 |
| `jsdom` | 26.1.0 | 31.3.0 |

- Two low findings are left: `katex` 0.16.47, and `mermaid` because it depends on it. The fix that `npm audit` offers is `mermaid` 13, a new major version, so it was left for a separate change.
- `jsdom` 31.3.0 asks for Node.js 22.22.2 or later in the 22 series, 24.15.0 or later in the 24 series, or 26 or later. `package.json`, the environment diagnosis, the environment guide and the handoff guide now say so. Until now they accepted any version from 22. The Nightly run of 2026-12-26 used Node.js 24.22.3, which is in the range.
- A new self-test checks the limits of this range, and that `package.json` and the pinned `jsdom` declare the same one.

Checks run on macOS arm64 with Python 3.14.7 and Node.js 26.13.1:

- Document inspection passed before and after the update, with the same 562 diagrams.
- `check_tb_races.py`: 208 testbenches, no race candidates.
- Self-tests of the base commit `22fc3e7` and of this change, side by side: 185 of 221 groups passed in both, and no group changed its verdict. The tools group passed (249 tests). The same 36 groups failed in both. Most of them need pinned tools that this environment lacked (YoWASP, ngspice, OpenSTA, cocotb, PeakRDL). `local-ecc` ran into a time limit under the load of the two runs and passed on its own. The causes for `local-code-coverage`, `local-functional-coverage`, `local-latency-insensitive-compare` and `local-tlm-platform` were not looked into. The full environment is left to CI.

Not checked: Node.js 22 and 24, and Linux.

<a id="kirimasim-uvm-20261227"></a>

## Run the UVM examples with kirimasim and the pinned UVM library (2026-12-27)

[Issue 5](https://github.com/kurochan001/lsi-verification-handbook/issues/5) asked for a run of the 12 UVM examples with the pinned UVM 1800.2-2020.3.2. Earlier trials had used UVM 2020.3.1. No example, runner, plan or pass criterion was changed for this run.

- Simulator: the release archive of kirimasim 0.7.4 for macOS arm64 (commit `52b90da9e71d`, built with AppleClang 21.0.0). The SHA-256 of the archive matched the published one.
- Library: the Accellera archive, whose SHA-256 `setup_uvm.py` checks. `run_regression.py` checked the sources against the pinned inventory.
- Command: `run_kirimasim_examples.py --suite uvm --jobs 4`, smoke plan, seed 17, SystemRDL compiler 1.30.1.

Result: 10 of 13 jobs passed, which are 9 of the 12 examples. There were 29 lowering invocations, 236 simulator invocations, no abnormal terminations and no input changed during the run. The [results page](docs/case-study-kirimasim/results.md#uvm-examples) lists the jobs.

`local-uvm-random`, `local-uvm-reg-sequences` and `local-uvm-coordination` failed. Of their 21 failed checks, 16 are simulations that ended with `RESULT PASS`, without a UVM error or fatal, and were refused because the coverage file does not name covergroup bins ([kirimasim #205](https://github.com/kurochan001/kirimasim/issues/205)). The other five summarize those simulations. The examples stay marked as failed until bins can be read by name. No new kirimasim bug was suspected, so none was filed.

The case study, the results page, the README and the handoff guide now record this run. Not checked: Linux with the pinned library, other seeds, the nightly plan, and kirimasim commits after 0.7.4.

<a id="docs-mermaid13-20261227"></a>

## Update mermaid of the document check to version 13 (2026-12-27)

The [previous update](#docs-npm-update-20261227) left `katex` 0.16.47 with one low finding (GHSA-238p-pmpm-9mq7), because its fix needed a new major version of `mermaid`. `tools/docs` now pins `mermaid` 13.0.0 instead of 11.17.2. This version no longer depends on `katex`. The lock file went from 142 to 67 packages, all from the npm registry with an integrity hash and without install scripts, and `npm audit` reports nothing. `check_mermaid.mjs` and the range of Node.js versions did not change.

`mermaid` 13 is a rewrite, so its verdicts were compared with those of 11.17.2:

- Both accept all 562 diagrams of this repository (498 flowcharts, 40 sequence diagrams and 24 state diagrams).
- 4,404 damaged copies of these diagrams, made with nine kinds of damage such as a missing bracket, quote or arrow, got the same verdict from both: 4,340 refused and 64 accepted. The 64 are changes that remain valid syntax in both versions.
- Version 13 knows diagram types that 11.17.2 refuses, for example `usecase`. This repository does not use them. The [quality guide](tools/QUALITY.md) now warns that such a type can pass here and fail on GitHub.

This package only parses the diagrams. GitHub draws them with its own version, so this update does not change how they look, and no drawing was compared.

Checks run on macOS arm64 with Python 3.14.7 and Node.js 26.13.1: document inspection passed (1,257 checks), and `check_tb_races.py` found no candidates in 208 testbenches. In the self-tests, 186 of 221 groups passed, including the tools group (249 tests). The other 35 also failed before the update. `local-ecc`, which had run into a time limit then, passed. CI had passed all of these groups on Linux for the previous update (`0461961`), and its document check used Node.js 24.22.3. Not checked for this update: Linux, and Node.js 22 and 24.

<a id="kirimasim-uvm-daily-20261227"></a>

## Report the UVM examples in the daily kirimasim run (2026-12-27)

The maintainer decided that the daily Kirimasim latest run also executes the UVM examples, as a report only ([issue 5](https://github.com/kurochan001/lsi-verification-handbook/issues/5)). The new steps start after the verdict on the 167 configurations and may all fail or time out without changing it.

- `kirimasim_uvm_report.py` compares each run with the [recorded result](docs/case-study-kirimasim/results.md#uvm-examples). Three jobs are known to fail. For them it also compares the number of passed checks, so that a new failure does not hide behind a known one.
- New self-tests cover the comparison, each kind of difference, a missing or unreadable result, the agreement of `KNOWN_FAILURES` with both results pages, and the order and conditions of the workflow steps.
- The security settings of the sibling repositories in the [series table](README.md) were read again. Private vulnerability reporting, secret scanning, push protection and Dependabot alerts were already on in all of them, so nothing was changed.

On macOS arm64, the script reported no difference for the recorded run. Document inspection, the race check and the tool self-tests passed. Not checked at the time of this entry: the new steps on GitHub Actions, and how long the suite takes with the `dev` preset. The first run after the push shows both.

<a id="kirimasim-uvm-daily-z3-20261227"></a>

## Install Z3 for the UVM examples in the daily kirimasim run (2026-12-27)

The [first run with the new steps](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/52073027370) (`41ec924`, kirimasim `f71f85455296`) passed the 167 configurations but executed none of the 13 UVM jobs. `local-uvm-random` needs the `z3` program, which the workflow did not install, and the preflight of `run_regression.py` stops the whole suite if one program is missing. The Mac used for the earlier check had `z3` installed, so the check did not show this. As intended, the verdict of the workflow did not change.

- The workflow now installs `z3-solver` with the version pinned in `tools/simulation-requirements.txt`, next to the SystemRDL compiler. A self-test compares the programs that the UVM examples need with those that the adapter, the runner image and this step provide.
- If the preflight fails, `kirimasim_uvm_report.py` gives its reason in one line instead of a warning for each job. `preflight.json` is now among the preserved files.
- The report no longer says that the coverage file has no names of bins. kirimasim writes them since `160be534c875`, but the adapter does not read them yet, so the same three jobs still fail.

The suite was run again on macOS arm64 with only the system tools and a fresh Python environment with the two pinned packages on the `PATH`. Both kirimasim 0.7.4 and a local build of `44cc08a9472d` with one more commit gave the recorded result: 10 of 13 jobs, 29 lowering and 236 simulator invocations, no abnormal terminations.

The same workflow run also reported that kirimasim `f71f85455296` crashes with a segmentation fault while lowering `local-uvm` on Linux (GCC 13.3, `dev` preset). The run of the day before, with `93bfea2721fe`, had passed this check, and four macOS builds that contain `f71f85455296` pass it too. The cause is not known. No bug has been filed yet, because the crash has not been reproduced on the latest `main` and there is no minimal example. Until it is fixed, the UVM report on Linux can show failures that come from this crash. Not checked: the changed step on GitHub Actions.

<a id="kirimasim-uvm-bins-20261227"></a>

## Read the names of covergroup bins from kirimasim's coverage file (2026-12-27)

kirimasim names each covergroup bin in its coverage file since commit `160be534c875` ([#205](https://github.com/kurochan001/kirimasim/issues/205)). The adapter now turns these rows into records of `coverage.dat`, so the runners of `local-uvm-random`, `local-uvm-reg-sequences` and `local-uvm-coordination` can check the bins. No example, runner, plan or pass criterion was changed.

- The runners read the form of the pinned Verilator 5.052, for example `__vlAnonCG_bus_cg.aw.cfg_x_read`. It was taken from the source of that version and from `coverage.dat` files that it wrote in CI (run 52062656633).
- Only forms known to get the same name are written: single bins of a labelled coverpoint, and automatic bins of a cross of such bins, in a covergroup of a class. The hits of all instances are added, as Verilator does. Array elements, automatic bins of a coverpoint, default bins, declared cross bins and covergroups outside classes are left out and counted, as are bins without a name.
- For the 12 executions of `local-uvm-reg-sequences` and `local-uvm-coordination` that wrote a `coverage.dat` in that CI run, the records made from kirimasim's files have the same fields and the same hit counts. Only the column differs, because kirimasim gives the position of the coverpoint and not that of the bin. `local-uvm-random` was not in that run and was not compared.

The suite ran on macOS arm64 with the pinned UVM library, the smoke plan and seed 17. No input changed during the runs, and there were no abnormal terminations.

| kirimasim | Jobs passed | Bin records written | Bin rows left out |
| --- | ---: | ---: | ---: |
| 0.7.4 (`52b90da9e71d`) | 10 of 13, as recorded | 0 | 322 |
| Local build of `44cc08a9472d` with one more commit that is not public | 13 of 13 | 172 | 0 |

The results page keeps the released version. `KNOWN_FAILURES` stays as it is too, so the daily report shows the three jobs as better than the record until a run with a public commit replaces it.

Verilator 5.054 writes these records in another form, for example `p::c::cg.aw.<cfg,read>`. The three runners would refuse it, so an update of the pinned Verilator has to change them and the adapter together.

Document inspection, the race check and the tool self-tests passed. Not checked: Linux, the nightly plan and other seeds.

<a id="kirimasim-uvm-linux-20261227"></a>

## Record the UVM examples passing on Linux with a public kirimasim commit (2026-12-27)

The daily workflow ran the `uvm` suite with kirimasim [`f00035ac2970`](https://github.com/kurochan001/kirimasim/commit/f00035ac29703ea40c67773a59f5b98418d974e1) on Linux x86-64 (GCC 13.3.0, `dev` preset, [Actions run](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/52090055658)) and this repository at `af21c21f3673`. It used the pinned UVM 1800.2-2020.3.2, the smoke plan and seed 17.

- All 13 jobs of the 12 examples passed, with 29 lowering and 236 simulator invocations, no abnormal terminations and no changed input. The adapter wrote 172 bin records and left out no bin row, the same numbers as in the macOS run of the section above.
- The results page, the case study, the README and the handoff guide now give this run as the recorded result, in place of the 10 of 13 jobs of the release 0.7.4. No example, runner, plan or pass criterion was changed.
- `KNOWN_FAILURES` in `kirimasim_uvm_report.py` is now empty, so the daily report warns if any of the 13 jobs fails. The tests of the report use a record with failures of their own, and a new one covers a record without failures. The self-test that compares the script with the results pages now also checks that it read all 13 rows.

This run also closes two open points of the sections above.

- The step that installs Z3 works on GitHub Actions. The run before this one (52088483211, kirimasim `a6631cf26429`) passed the preflight, but every one of the 13 jobs stopped because kirimasim crashed during lowering.
- That crash is the one seen with `f71f85455296`. It was reproduced with a build of `a6631cf26429` for Linux x86-64 with GCC 13.3. Two loops in `src/sir/verify.cpp` read a part of a temporary object that no longer existed, which GCC before 15 and Clang before 19 do not keep alive. `cdbb7a160bc7` introduced the loops and `f00035ac2970` corrected them. A build of the latter for the same target lowers `local-uvm`. No bug was filed, because it was already fixed when the cause was found.

Document inspection, the race check and the tool self-tests passed. Not checked: the nightly plan, other seeds, and a release of kirimasim that names covergroup bins.

<a id="kirimasim-uvm-075-20270101"></a>

## Record all UVM examples passing with the kirimasim release 0.7.5 (2027-01-01)

This is the check that was left in [Issue 5](https://github.com/kurochan001/lsi-verification-handbook/issues/5): a run with a kirimasim release that names covergroup bins. 0.7.5 contains the commit that does so, `160be534c875`, and `f00035ac2970`, which corrects the crash on Linux.

- Simulator: the release archive of kirimasim 0.7.5 for macOS arm64 (commit [`632a8c0b9fe9`](https://github.com/kurochan001/kirimasim/commit/632a8c0b9fe960bc36048a108d19cf69697161c0), built with AppleClang 21.0.0). The SHA-256 of the archive matches the published value.
- Library: the pinned UVM 1800.2-2020.3.2. `setup_uvm.py` checked the SHA-256 of the archive, and `run_regression.py` checked the sources.
- Conditions: this repository at `8f199df`, `run_kirimasim_examples.py --suite uvm`, the smoke plan, seed 17 and `--jobs 4`. The time limits were those of the daily workflow, 120 seconds for a command and 1200 seconds for a job. `PATH` held only the system tools and a Python 3.14.7 environment with the two pinned packages (SystemRDL compiler 1.30.1 and `z3-solver` 4.15.3.0).

All 13 jobs of the 12 examples passed, with 29 lowering and 236 simulator invocations, no abnormal terminations and no changed input. The adapter wrote 172 bin records and left out no bin row. `kirimasim_uvm_report.py` reported the same result as the record.

The results page, the case study, the README and the handoff guide now include this run. The table that the daily report uses for its comparison is still that of the run on Linux. The values of each job are the same, so `KNOWN_FAILURES` stays as it is. No example, runner, plan or pass criterion was changed.

On macOS arm64 with Python 3.14.7 and Node.js 26.15.1, document inspection, the race check (208 testbenches, no candidates) and the tool self-tests passed. Of all 221 self-test groups, 186 passed, and the other 35 are the ones that failed at the time of the [mermaid update](#docs-mermaid13-20261227). Not checked: the release 0.7.5 for Linux, the nightly plan and other seeds.
