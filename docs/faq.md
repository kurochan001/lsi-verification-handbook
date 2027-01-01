# LSI verification FAQ

[日本語](faq.ja.md)

Before using a result as evidence, check the conditions in [open-source tools and approved uses](OPEN_SOURCE_TOOLS.md).

This FAQ covers common questions about adopting the workflow, interpreting coverage, choosing verification methods, and running the examples. See [Glossary](glossary.md) for terminology and [README](../README.md) for the workflow overview and document index.

The closure criteria and record-keeping procedures are this handbook's proposed practices. Distinguish findings from the case study, checks performed on teaching models, and verification needed for a product.

<a id="疑問に応じた確認の順序"></a>

## Where to start with a question

First distinguish unmet goals, failures, and inconclusive results. Then use the relevant guide to investigate the cause and choose the next step.

```mermaid
flowchart TD
  accTitle: Where to start with a question
  accDescr: First distinguish unmet goals, failures, and inconclusive results. Then use the relevant guide to investigate the cause and choose the next step.
  Q["Are the verification results sufficient?"] --> A{"Is a valid check result available?"}
  A -- "No" --> E["Check for missing runs, execution errors, and stale evidence"]
  A -- "Yes" --> B{"Did comparisons and assertions pass?"}
  B -- "No" --> F["Reproduce the failure and inspect the DUT, expectations, and assumptions"]
  B -- "Yes" --> C["Check for missing requirements, configurations, and goals"]
  C --> D["Record the causes of unmet goals and the residual risks"]
```

Use this diagram to identify the next question. Even when comparisons pass, check whether the planned scope and required behavior have been covered.

| Question | Reference | Check first |
| --- | --- | --- |
| A bin has no hits | [Functional coverage](method/functional-coverage.md) | Stimulus, constraints, sampling time, and applicability |
| A failure cannot be reproduced | [Randomized verification](method/constrained-random-verification.md) | Seed, revisions, configuration, and actual inputs |
| A formal run reports PASS | [Formal verification](method/formal-verification.md) | Assumptions, proof method, reachability, and depth |
| Asynchronous transfers are unstable even though each path is synchronized | [Reconvergence](#async-reconvergence) | Independent synchronizers, relative arrival times, and when recombined values may be used |
| Asynchronous FIFO flags or Gray values differ from expectations | [Checking asynchronous FIFO behavior](#async-fifo-flags) | Synchronizer latency, skipped source updates between destination samples, and the reset contract |
| A regression does not complete | [Continuous regression](method/continuous-regression.md) | Planned versus actual runs, missing results, and deadlines |
| Lint passes but warnings remain | [Static checks and warning management](#13-static-checks-and-warning-management) | `clean`, known findings, waiver rationales, source, and configuration |
| The same comparison error has several possible causes | [Failure analysis](#14-failure-analysis-and-reproduction) | First discrepancy, specified value, observed value, and expected value |
| Should I accept an AI-generated proposal? | [AI-assisted verification](#15-ai-assisted-verification) | Sources, missing requirements, independently derived results, and positive and negative test runs |
| The top-level UVM test fails only after reset | [Top-level UVM and independent resets](#16-uvm-migration-subsystem-reuse-and-multiple-clocks) | Acceptance, completion, cancellation, observation times, IDs, and reset generations |
| How should I report reruns? | [Plan and accepted results](#17-specification-changes-proof-dependencies-and-interpreting-run-results) | Fixed plan, final attempt, stale evidence, and double-counting parent and child results |
| What does a pass in environment setup or documentation checks establish? | [Environment, documentation, and tool versions](#18-environment-setup-documentation-checks-and-tool-versions) | Selected profile and the scopes of diagnostics, structural checks, and functional execution |
| How do I move from an image IP block to a CPU-based SoC? | [Image processing and SoC integration](#20-image-processing-and-cpu-based-socs) | Pixel alignment, line history, RAM readback, final response, and IRQ |
| How do I manage duplicates and failures from random searches? | [Deduplication, reproducibility, and regression](#28-duplicate-random-searches-reproducibility-and-regression-cases) | Generated conditions versus inputs versus bins hit, all attempts, and registering fixed inputs in CI |

## Contents

- [Getting started and scope](#1-getting-started-and-scope)
- [Requirements and coverage](#2-requirements-and-coverage)
- [Randomized verification and fault detection](#3-randomized-verification-and-fault-detection)
- [SVA and formal verification](#4-sva-and-formal-verification)
- [CDC and reset](#5-cdc-verification)
- [Mutation testing and workload reduction](#6-mutation-testing-and-workload-reduction)
- [CI and runnable examples](#7-ci-and-runnable-examples)
- [Reverification after changes and sign-off](#8-reverification-after-changes-and-sign-off)
- [Additional examples](#9-additional-runnable-examples)
- [Measuring functional coverage](#10-measuring-functional-coverage)
- [Measuring code coverage](#11-measuring-code-coverage)
- [Moving from visual checks to assertions](#12-moving-from-visual-checks-to-assertions)
- [Static checks and warning management](#13-static-checks-and-warning-management)
- [Failure analysis and reproduction](#14-failure-analysis-and-reproduction)
- [AI-assisted verification](#15-ai-assisted-verification)
- [UVM migration, reuse at higher levels, and multiple clocks](#16-uvm-migration-subsystem-reuse-and-multiple-clocks)
- [Specification changes, proof dependencies, and interpreting run results](#17-specification-changes-proof-dependencies-and-interpreting-run-results)
- [Environment setup, documentation checks, and tool versions](#18-environment-setup-documentation-checks-and-tool-versions)
- [Out-of-order responses, change-based test selection, automatic mutation, and unbounded progress](#19-out-of-order-responses-change-based-selection-automated-mutation-testing-and-unbounded-progress)
- [Image processing and a CPU-based SoC](#20-image-processing-and-cpu-based-socs)
- [Networking and NICs](#21-networking-and-nics)
- [Aerospace and high-reliability systems](#22-aerospace-and-high-reliability-systems)
- [Robotics and motion control](#23-robotics-and-motion-control)
- [VCI and SoCLib](#24-vci-and-soclib)
- [C++ reference models and SPICE co-simulation](#25-c-reference-models-and-spice-co-simulation)
- [Automotive systems](#26-automotive-systems)
- [External open-source DV environments](#27-external-open-source-design-verification-environments)
- [Random search deduplication, reproducibility, and regression](#28-duplicate-random-searches-reproducibility-and-regression-cases)
- [CPU, FPU, cache, and VIP reference projects](#29-cpu-fpu-cache-and-vip-reference-examples)
- [Practical asynchronous verification: reconvergence, FIFOs, and RDC](#asynchronous-faq)
- [DFT, LBIST, signatures, and fault detection](#31-dft-lbist-signatures-and-fault-detection)
- [Specification writing and synthesizable RTL](#32-writing-specifications-and-synthesizable-rtl)
- [RAM configurations and address units](#ram-addressing)
- [Implementation-related checks: structural CDC, equivalence, power domains, clock gating, unreachable coverage, transition faults, repair, and STA by mode](#34-verification-closer-to-implementation)
- [Processor verification: formal retirement checks, public tests, privilege, debug, atomics, renaming, and floating point](#35-processor-verification)
- [Testbench techniques covering DPI, responder agents, built-in register sequences, hierarchy, property libraries, tracking a single data item, post-reset values, and simulation speed](#36-testbench-techniques)
- [Communications and signal processing: CAN, 8b/10b, parallel LFSRs, AXI4 byte lanes, approximate arithmetic, limit cycles, and statistical checks](#37-communications-and-signal-processing)
- [Analog and mixed-signal verification with SPICE: real-number model scope, SPICE regression, Liberty values, and power-on reset](#38-analog-and-mixed-signal-verification-with-spice)
- [Security and functional safety: code distance, information flow, fault injection denominators, health tests, timing, zeroization, and secure boot](#39-security-and-functional-safety)
- [SoCs, reuse, prototyping, and verification management: reusing test intent, virtual platforms, latency, hardware failures, conservation properties, rate limiting, and closure](#40-socs-reuse-prototyping-and-verification-management)
- [Interrupts and automotive buses: checking interrupt lines, updating mtimecmp, and LIN breaks and checksums](#41-interrupts-and-automotive-buses)
- [DRAM and memory subsystems: expected command sequences, address maps, and external verification IP](#42-dram-and-memory-subsystems)

<a id="1-導入と適用範囲"></a>

## 1. Getting started and scope

### Q1. Where should I start?

If you are starting with the specification, use [Writing an LSI specification](method/lsi-specification-writing.md) and [Fill-in template](templates/lsi-specification.md). Before writing RTL, also review [Synthesizable RTL guidelines](method/synthesizable-rtl-guidelines.md).

Use [General verification procedure](method/spec-to-verification-method.md) to follow a specification through requirements, stimulus, observations, verdicts, and evidence. Use [Review of verification gaps](method/verification-gap-review.md) and [Verification scope template](templates/verification-scope.md) to assign owners, configurations, and development stages. Run the complete workflow on a few requirements for a small IP. To start with a runnable example, try [Synchronous FIFO](../examples/local-fifo/README.md). Continue to [IRQ and CDC examples](../examples/local-irq-cdc/README.md) to explore CDC and X checks.

Use [APB and interrupt capstone](capstone-apb-irq/README.md) to follow a specification issue through planning, execution, a specification change, and the decision to sign off or defer. [README learning guide](../README.md#browse-by-learning-objective) lists examples by objective.

### Q2. What is the purpose of this handbook?

This guide brings together established semiconductor verification practices. It explains how to derive requirements from a specification, choose methods, define stimulus and checks, manage evidence, and decide on sign-off. One case study treats IEEE 1800-2023 as a specification and maps its requirements to language tests. The IRQ, CDC, SVA, covergroup, and formal examples include code and run records to illustrate the methods. Each example documents its own verified scope. See [Provenance and scope of revisions](../PROVENANCE.md) for the origins of the material.

### Q3. What should I record first?

At minimum, link the specification revision and source, requirement ID, conditions and expected results, applicable configuration, stimulus, observation points, pass criteria, required coverage goals, run ID, input revisions, results, and open items. For example, if PEND must set when an event coincides with W1C, drive both to acceptance on the same edge, observe that edge, check PEND after the update, and confirm that the test detects a violation of set priority. Keep the planned checks distinct from evidence collected after execution. [Requirements register and verification plan](method/spec-to-verification-method.md#4-preparation) gives example fields.

### Q4. Is UVM required?

No. Directed tests, procedural checkers, SVA, and formal methods can all provide traceability to requirements. UVM helps reuse transactions and monitors and coordinate multiple interfaces. It still takes review to find missing requirements and incorrect expected results. This repository provides [UVM guide](method/uvm-verification.md) and [Runnable APB UVM and RAL example](../examples/local-uvm/README.md). Set up Verilator and the external UVM library before running the example.

<a id="2-要求とカバレッジ"></a>

## 2. Requirements and coverage

### Q5. How finely should I divide a requirement?

Split requirements into units with specific conditions, observation points, and expected results, so each can be checked and any gap explained. “Interrupts work” leaves it unclear whether set, hold, W1C, conflict priority, masking, and reset have actually been checked. Registering several paraphrases of the same condition distorts the denominator. If several tests cover different parts of a condition, define an AND set and check every required member. See [Requirements extraction](method/spec-to-verification-method.md#6-stage-b--extract-requirements) and [Matching](method/spec-to-verification-method.md#8-stage-d--match-existing-verification-assets).

### Q6. Does 100% coverage mean verification is complete?

The percentage alone cannot establish closure. A 100% covergroup result covers the defined bins, and 100% code coverage covers the selected implementation metric. Check that the model includes the required functionality, results were checked in the same cases, all required configurations and instances were exercised, and gaps, exceptions, and stale evidence have been addressed. See [Functional coverage completion criteria](method/functional-coverage.md#7-aggregation-merging-and-closure-criteria) and [Sign-off record](templates/signoff-record.md).

### Q7. How do design coverage and execution-confirmed coverage differ?

In the case study, design coverage is the fraction of registered requirements matched to tests whose observation points were reviewed. Execution-confirmed coverage is the fraction with passing evidence for the current inputs and runner. Registering a mapping before executing the test increases only design coverage. Review the denominator, input revisions, environment, and whether each figure is provisional or final. The union of passing results across simulators does not give the conformance rate of any single simulator. See [Coverage measurement rules](case-study-ieee1800/coverage-rules.md#meaning-of-measurement).

### Q8. Is it sufficient to cross every feature?

The Cartesian product of all factors grows rapidly and includes combinations with no useful meaning. Start by identifying dependencies in shared state, resources, priorities, modes, and resets, then target combinations with actual interactions. Include event ordering, interruption, and recovery as well as concurrent operation. Checking features individually leaves their interaction in the same scenario unverified. Explicitly retain high-risk combinations of three or more features. See [Cross coverage for feature interactions](method/feature-interaction-verification.md).

### Q9. Can I exclude a bin that has never been hit?

Failure to reach a goal is insufficient reason for exclusion. Investigate missing stimulus, overly restrictive constraints, incorrect sampling, unresolved applicability, and unreachability under the specification. Failure to hit a formal cover at bounded depth does not establish unreachability. For an exclusion or unreachability decision, retain the supporting specification or proof, configuration, approval, and denominator before and after the change. See [Coverage exclusions and aggregation](method/functional-coverage.md).

<a id="3-ランダム検証と検出力"></a>

## 3. Randomized verification and fault detection

### Q10. How many random seeds are enough?

There is no universal run count. Plan around requirements, mandatory configurations, boundaries and interactions, load and time, coverage and verdicts, and detection of known bugs or mutants. Adjust weights or scenarios for uncovered goals and add directed tests where appropriate. A plateau in new bins or exhaustion of the budget cannot establish absence of bugs. Also report unexecuted tests and residual risks. See [Planning randomized verification](method/constrained-random-verification.md).

### Q11. Is the seed alone enough to reproduce a failure?

The seed is only one input to reproduction. Save RTL, tests, constraints, checkers and reference models, configuration, versions of tools and libraries, command arguments, and external random sources. The same numerical seed can produce different stimulus in a different environment. For failures, also retain actual inputs, acceptance and completion events, clock and reset history, waveforms, and logs. Confirm reproduction in the original environment. See [Reproducibility records](method/constrained-random-verification.md#5-ensure-that-the-seed-and-execution-can-be-reproduced).

### Q12. How can I tell if the checker is weak or the expected result is wrong?

Ask an independent reviewer to identify the faulty implementation that would change each required observation or comparison. Derive expectations independently of the DUT. Review both the specification interpretation and the reference model. First confirm that the original circuit passes. Then insert a representative implementation fault and check that the intended checker detects it. Use the specification to resolve disagreements. A majority vote among simulators cannot determine the specified result. See [Independent verification](method/spec-to-verification-method.md#10-stage-f--independent-verification) and [Mutation testing](method/mutation-verification.md).

<a id="4-svaとフォーマル検証"></a>

## 4. SVA and formal verification

### Q13. When should I use an assertion, a cover property or a covergroup?

Use assert to check a required property, cover property to show that an event or temporal relationship occurred, and covergroups to classify sampled values, states, and combinations. For example, cover a simultaneous event, assert the resulting PEND value, and use a covergroup to count combinations with the prior state and IRQ_EN. A coverage hit still needs a check of the result. See [Role of SVA](method/sva-verification.md#1-roles-of-assert-assume-and-cover) and [Functional coverage](method/functional-coverage.md).

### Q14. How can verification be incomplete when no assertions fail?

An assertion may pass vacuously because its antecedent never holds, be aborted by reset every time, remain disabled, or be missing from a required configuration. Check coverage of the antecedent and completion paths, the active evaluation interval, binding sites, and ways X or Z might prevent evaluation. Reset behavior during periods disabled by `disable iff` requires separate checks. See [Reset, X, and vacuous passes](method/sva-verification.md#4-manage-reset-x-and-vacuous-passes).

### Q15. Why does my SVA expected value appear to be one cycle off?

Distinguish values sampled by an ordinary clocked concurrent assertion from the values after NBA updates on the same edge. For a one-cycle antecedent, `|->` evaluates the consequent starting at the same sample, while `|=>` starts at the next sample. For a multi-cycle antecedent, use the end of its match as the reference point. Check sampled values, valid history, and interruptions by reset alongside the values displayed live in the waveform. See [SVA timing operators](method/sva-verification.md#3-align-sampling-with-temporal-operators) and the interrupt timing diagram in the same guide.

### Q16. Does a formal PASS prove every behavior?

Check both the mode and final result. BMC with no counterexample covers only the specified finite depth. An unbounded safety proof establishes the stated property under the model, assumptions, and initial states. A cover hit supplies a path to the goal. These results cover only the properties and modes included. Timeout, unknown, and error are inconclusive results. See [Interpreting formal results](method/formal-verification.md#5-interpret-results-by-proof-method). See [Official configuration reference](https://yosyshq.readthedocs.io/projects/sby/en/stable/reference.html) for the meanings of SBY modes and depth.

### Q17. Will a formal assumption also constrain random simulation inputs?

An assume statement alone does not automatically constrain simulation stimulus. Constrain the generator and check that the inputs actually applied satisfy the assumptions. In formal verification, assumptions restrict the behavior explored. Document each assumption's source, rationale, and responsible component. Do not assume a correct DUT output to prove that output, or exclude a legal conflict just to make the proof pass. See [Role of SVA](method/sva-verification.md#1-roles-of-assert-assume-and-cover) and [Managing assumptions](method/formal-verification.md#3-manage-environmental-assumptions-and-initial-states).

### Q18. Do I still need simulation if I use formal verification?

Choose the appropriate method for each requirement. For example, prove invariants of a small controller formally and use simulation for long scenarios spanning real buses, software, and multiple IPs. Check the assumptions of abstract models and block-level proofs at integration. For either method, record untested configurations and behavior in the register. Verify any claim that the other method covers them. See [Choosing targets for formal verification](method/formal-verification.md#1-what-formal-verification-establishes).

[Formal FIFO example](../examples/local-fifo-formal/README.md) uses the open-source Yosys, SBY, and Z3 tools and runs without a commercial tool license. The tools install in a Python virtual environment without administrator privileges. Read the control proofs separately from bounded data checks.

<a id="5-cdc検証"></a>

## 5. CDC verification

Start with [Verifying asynchronous crossings](method/asynchronous-verification.md). It lists topics including [Reconvergence](method/asynchronous-verification.md#reconvergence) and [Asynchronous FIFO](method/asynchronous-verification.md#async-fifo), the scope covered by existing examples, and the roles of static analysis, dynamic verification, and physical evaluation.

[Practical asynchronous verification FAQ](#asynchronous-faq) addresses specific questions about asynchronous verification. It covers reconvergence, short pulses and multi-bit transfers, FIFO flags and Gray pointers, one-sided reset, RDC within a single clock domain, and timing exceptions.

<a id="q19-1サイクルの遅延や同期化ff段数の変更はcdc検証に使えますか"></a>

### Q19. Can I verify CDC behavior by changing the delay by one cycle or varying the synchronizer depth?

Use it to test tolerance to uncertainty in the observation time at the receiver. Distinguish jitter in the clock edges, a stage count or delay fixed per run, and observation latency that varies from transfer to transfer. Define the units of the nominal delay N and its −1/0/+1 variations, the capture conditions, and legal output sequences. Check that the model itself does not create extra pulses or replay obsolete values. A shift of −1 means observation earlier than nominal and still obeys causality. See [Dynamic CDC guide](method/verification-gap-review.md#4-cdcrdc-and-clock-control).

<a id="q20-そのcdc試験が合格すれば実回路の同期器も安全ですか"></a>

### Q20. Does passing this CDC test establish the safety of the physical synchronizer?

A pass in a logical delay model does not verify physical metastability resolution or MTBF. Review CDC/RDC structures, constraints, and exclusions, then check loss, duplication, and data consistency for each transfer scheme, reset release, and the required physical conditions. The IRQ/CDC example is a limited model of toggle transfers with a held source value and reconvergence of two paths. Short pulses, asynchronous FIFOs, and other CDC structures require their own evidence. See [CDC/RDC scope](method/verification-gap-review.md#4-cdcrdc-and-clock-control) and [Scope of the example](../examples/local-irq-cdc/README.md#1-items-to-execute).

<a id="6-ミューテーションと削減"></a>

## 6. Mutation testing and workload reduction

### Q21. Does detecting a deliberate defect mean the same thing in mutation testing and fault injection?

Give each technique its own objective and pass criteria. Mutation testing checks whether the verification environment catches a deliberate change that violates the specification. When fault-injecting a safety mechanism, expected detection, correction, notification, and recovery may constitute a pass. A compilation failure or unrelated crash is insufficient evidence of fault detection in either case. Record the baseline result, intended failure label, counts of undetected, equivalent, invalid, and incomplete cases, and the denominator. See [Mutation testing](method/mutation-verification.md).

### Q22. Can I reduce a large verification space to pairwise combinations?

Pairwise testing covers legal combinations across chosen pairs of factors. It provides no guarantee for interactions of three or more factors or for operation order. Retain strongly dependent factors in higher-order crosses or directed scenarios. Combine these with equivalence partitioning, boundary values, representative configurations, and selection based on goal-to-test mappings. After reducing the suite, confirm mandatory goals, checker execution, and detection of known bugs and representative mutants. Retain a broader periodic regression and criteria for reevaluating the reduction. See [Reduction workflow](method/verification-reduction.md).

[Cross coverage for feature interactions](method/feature-interaction-verification.md#43-selecting-additions-from-the-coverage-status-of-existing-tests) explains how to define the model and interaction strength, map goals actually reached and checked by existing tests, and add cases for missing goals. A generated plan can show 100% coverage before any run takes place. Report planned coverage, observed coverage, and the pass rate for checked items separately. See also [Record template](templates/interaction-coverage-plan.md). [Local APB and interrupt comparison](../examples/local-apb-irq-coverage/README.md) shows the model, observed hits, retained goals, selection of additional cases, and the cost and fault detection of reruns.

### Q23. Can a pass at a small width or FIFO depth stand in for larger configurations?

A generalization needs supporting evidence. Changing width or depth can affect boundaries, address wraparound, occupancy, arbitration, and timing. Record the conditions for using a representative configuration, boundaries and exceptions to retain, and the formal basis for preserving the property. Without that basis, limit the result to the small model. Gather separate evidence for each mandatory product configuration. See [Reducing configurations and abstracting models](method/verification-reduction.md) and [Per-configuration verdicts](method/spec-to-verification-method.md#95-configurations-and-variants).

<a id="7-ciと実行例"></a>

## 7. CI and runnable examples

### Q24. Does green CI mean the requirements passed? Can a JUnit report by itself fail the job?

A green status indicates that the configured jobs passed. The runner must check for missing planned cases, required goals, incomplete runs, and checker verdicts, and return a nonzero exit status on failure. JUnit output displays results. In many CI services, publishing it alone does not change the job status. Check the documentation for the CI service in use.

Procedural simulations for IRQ, FIFO, APB, APB plus interrupts, ready/valid, UART, and APB–UART integration use `requirements-and-coverage` to check required goals and fail the regression when goals are unmet. Formal examples check the properties and assumptions loaded, the run mode, and the actual result and evidence. To block merges on a CI failure, configure the corresponding merge requirement in the CI service. Check the handling of manual, unstarted, and skipped pipelines as well.

A draft PR remains blocked from merge even after CI passes. Use the merge requirements display to distinguish pipeline failure, draft status, missing approvals, and conflicts.

This repository's [Quality CI](../tools/CI.md) runs documentation and tool checks plus representative RTL smoke tests on pushes and PRs, including documentation changes. Nightly runs all examples and formal checks on schedule or by manual dispatch. The Quality workflow alone covers only its own selected checks.

### Q25. What can I run using this repository alone?

Use the runnable examples and standalone shared tools in `examples` without recreating the original repository's register or tests. Install the simulators and libraries separately. See [Verification examples](../examples/README.md) for targets, configurations, and limitations across all examples, and [Integrated workflow](../tools/REGRESSION.md) for setup.

| What to try | Example entry point | Main prerequisites in addition to Python |
| --- | --- | --- |
| Stimulus, expected results, acceptance, and comparisons | [Synchronous FIFO](../examples/local-fifo/README.md), [APB](../examples/local-apb/README.md), [IRQ and CDC](../examples/local-irq-cdc/README.md) | Icarus Verilog |
| SVA, functional coverage, and code coverage | [SVA](../examples/local-sva/README.md), [Function](../examples/local-functional-coverage/README.md), [Code](../examples/local-code-coverage/README.md) | Verilator, a C++ compiler, and make |
| Static checks and warning management | [Shared lint checks](../examples/local-lint/README.md) | A pinned Verilator release. Lint alone requires no C++ build |
| UVM, RAL, and top-level coordination | [Fundamentals](../examples/local-uvm/README.md), [Top-level RAL](../examples/local-uvm-hierarchy/README.md), [Multiple clocks](../examples/local-uvm-multiclock/README.md) | Verilator, C++20, make, and an external Accellera UVM library. The constrained-random SystemVerilog example also uses Z3 |
| Formal proofs and counterexamples | [FIFO](../examples/local-fifo-formal/README.md), [Instruction decoder](../examples/local-riscv-decoder/README.md), [Compositional proof](../examples/local-compositional-formal/README.md) | Pinned Yosys, SBY, and Z3 environment |
| Specification-driven generation and software integration | [SystemRDL](../examples/local-register-spec/README.md), [C driver](../examples/local-c-driver/README.md), [cocotb](../examples/local-cocotb/README.md) | The generators, compilers, Python packages, and runtime specified for each example |
| Timing constraints and analysis results | [STA](../examples/local-sta/README.md) | OpenSTA and the illustrative models included with the example |
| Post-synthesis logic and delays | [Netlist](../examples/local-gate-sim/README.md), [With SDF delays](../examples/local-gate-timing/README.md) | Icarus Verilog and a pinned Yosys release. The SDF example also uses OpenSTA |
| Failure analysis and review of AI proposals | [Failure triage exercise](../examples/local-failure-triage/README.md), [Exercise with saved proposals](../examples/local-ai-review/README.md) | Verilator, C++20, make. No external AI API required |

`tools/verification_plan.py`, `run_regression.py`, `regression_report.py`, and `run_lint.py` run from this repository alone. `tools/matching_kit/`, `generators/`, and `reference/` are reference tools that expect the registers, tests, and dependencies from the case study. See [Standalone tools and reference tools](../tools/README.md) for the prerequisites of individual tools under `tools`.

Start with [Capstone exercise](capstone-apb-irq/README.md) for the entire workflow from specification to sign-off, [Automated traceability example](../examples/local-plan-traceability/README.md) for linking items to evidence, and [Run history report example](../examples/local-regression-report/README.md) for deciding which run history to accept.

### Q26. What should I check first when a regression fails?

Distinguish missing planned cases or results, build and environment failures, DUT comparison errors, checker or expected-value errors, and missing coverage goals. Use the run ID to trace the manifest, tool versions, build log, per-case logs and waveforms, summary, coverage, and JUnit. The examples count correct detection of deliberate mutants or X values as a successful diagnostic outcome. Classify a failure of the baseline design separately. Preserve the initial failure even if a rerun passes. After interruption, inspect partial records because the final JUnit or summary may be incomplete. See [Evidence to retain](../examples/local-irq-cdc/README.md#4-determination-of-what-to-save) and [Continuous regression workflow](method/continuous-regression.md).

See [Failure analysis](method/failure-analysis.md) for the investigation procedure and [Issue report](templates/verification-issue.md) for records from before and after the fix. [Hands-on exercise](../examples/local-failure-triage/README.md) reproduces six different issues and verifies the corrected behavior with the same inputs.

<a id="8-変更後の再確認と完了判断"></a>

## 8. Reverification after changes and sign-off

### Q27. Do small changes to an approved test or specification require another review?

Assess whether the change affects stimulus, expected results, observation, applicability, or requirement meaning. Repeat the affected matching and execution steps. The local matching-kit revision compares the approved proposal, test inputs, and related requirement snapshots with current content. It blocks stale approvals and approvals without snapshots. Independently review the current inputs before renewing approval. Recording hashes with a command supplies change detection. Review requires examining the content. See [Approval and integration in the matching kit](../tools/matching_kit/README.md#workflows).

### Q28. Can we sign off with outstanding coverage targets?

Use the mandatory criteria and approval authority for that development stage. For every exception, record the unmet goal, impact, alternative verification, residual risk, owner, deadline, approver, and covered revision. A waiver records acceptance of risk and leaves the technical verdict unchanged. Track functional, timing, DFT and manufacturing, physical, and reliability sign-offs separately and collect evidence from their respective owners. See [Sign-off record template](templates/signoff-record.md) and [Additional checks for product development](method/spec-to-verification-method.md#14-additional-checks-for-semiconductor-product-development).

<a id="9-追加の実行例"></a>

## 9. Additional runnable examples

### Q29. Can I try minimizing a failure or closing a coverage gap?

[Shrinking a failing sequence](../examples/local-failure-reduction/README.md) removes operations while reproducing the fault with the same checker. It also checks that the reduced sequence passes on the original correct RTL. [Coverage-guided stimulus adjustment](../examples/local-coverage-feedback/README.md) targets gaps identified from actual RTL observations and compares the result with fixed-distribution random stimulus under the same cycle budget. Evaluate the number of goals reached and correctness of results separately.

Run them together as [Seven examples including width conversion, access protection, ECC memory, clock stop/reset, and UVM](../examples/local-workflow-regression/README.md).

### Q30. Can I try SystemVerilog constrained randomization, covergroups and register generation from a specification?

[UVM randomization example](../examples/local-uvm-random/README.md) exercises SystemVerilog constrained randomization and native covergroups. [SystemRDL example](../examples/local-register-spec/README.md) generates RTL, C headers, and RAL and checks them against an independent contract. The [Aggregate runner for seven examples](../examples/local-soc-regression/README.md) also includes [Counterexample replay](../examples/local-formal-replay/README.md), prioritized interrupts, ring DMA, credit-based communication, and a small cache.

### Q31. Are there exercises that combine multiple existing examples?

See [Seven examples covering RAL integration, AXI ordering, DMA, CRC, counters, and MBIST](../examples/local-extension-regression/README.md). The examples connect generated RAL to a real bus, check response ordering by ID and DMA ownership, and integrate memory with streaming transfers. They also cover CRC, a 64-bit snapshot counter, and MBIST. All run locally. Each README gives the required environment and the limits of the teaching example.

<a id="10-機能カバレッジの計測"></a>

## 10. Measuring functional coverage

### Q32. How does functional coverage differ from code coverage?

Functional coverage measures hits on the functions, values, states, transitions, and combinations selected from the specification. Code coverage measures implementation activity such as executed lines, branches, signal toggles, and FSM behavior. For example, a functional goal asks whether each of ports 0 and 1 presented both a packet body and tail during both acceptance and stalls. Measure both kinds of coverage and confirm that expected-value comparisons and assertions also pass. See [Functional coverage methodology](method/functional-coverage.md) and [Investigating code coverage gaps](method/verification-gap-review.md#10-analyze-and-resolve-code-coverage-gaps).

The English term is “functional coverage.” “Function coverage” generally counts function calls or similar implementation activity. The names are similar, but the metrics answer different questions about specified behavior and execution of the implementation.

### Q33. Can I measure covergroup coverage with open-source simulators?

This repository runs `covergroup`, `coverpoint`, and `cross` with Verilator 5.052. [DRAM, SHA-256, and switch measurement examples](../examples/local-functional-coverage/README.md) uses Python, Verilator, a C++20 compiler, and make, and requires neither UVM nor a solver. Check supported syntax and options for the tool version in use.

```sh
python3 examples/local-functional-coverage/run.py
```

[UVM measurement example](../examples/local-uvm-random/README.md) also requires an external Accellera UVM library and Z3. See each example's instructions for its required environment.

### Q34. Does counting goals from a COVER log qualify as functional coverage?

Procedural observations can provide functional coverage when the goals trace to requirements and the observation points, sampling conditions, denominator, and missing-goal rules are defined. [Shared Icarus runner](../examples/local-common/README.md) checks `COVER` logs from passing baseline cases against the requirements catalog. A native covergroup database records bins and crosses measured by the simulator itself. The methods count different items under different sampling conditions. Report their percentages separately.

### Q35. How do I test the functional coverage measurement itself?

For a known stimulus sequence, independently check the fixed set of generated bins and their hit counts. Use negative controls such as reducing stimulus, disabling `sample()`, or removing or duplicating database bins or counts to ensure the checks reject false passes. [Native coverage measurement example](../examples/local-functional-coverage/README.md) fails even if every bin is positive when the actual counts differ from the expected counts. A failed functional comparison, incomplete run, or missing database is a separate failure from correct detection of a coverage gap. Keep diagnostic hits out of the coverage credited to baseline cases.

<a id="11-コードカバレッジの計測"></a>

## 11. Measuring code coverage

### Q36. Can I measure code coverage in this repository?

[Command execution circuit example](../examples/local-code-coverage/README.md) measures line, branch, expression, toggle, and FSM coverage with Verilator 5.052. It finds gaps in a baseline run, adds tests, merges databases for the same configuration, and produces annotated source. [Existing bus example](../examples/local-bus-validation/README.md) combines line and toggle measurements with protocol, performance, and X checks.

```sh
python3 examples/local-code-coverage/run.py
```

### Q37. At 100% code coverage, do I still need functional coverage and result checking?

Use them together. All measured points can be hit even when a calculation produces a wrong value or required functionality is absent from the implementation. The example demonstrates a design with a corrupted least significant result bit. It achieves the required coverage but fails the functional comparison. Use [Functional coverage](method/functional-coverage.md) to check specified scenarios and [Code coverage techniques](method/code-coverage.md) to inspect gaps in implementation coverage.

### Q38. Can I combine line, branch, condition/expression, toggle and FSM coverage percentages?

Report each metric separately with its own meaning and denominator. Distinguish physical source lines from generated coverage points, transitions in both directions for each signal bit, and FSM states from transitions. Measuring contributions of expression terms does not by itself establish MC/DC. Automatic FSM extraction may leave conditional transitions or other behavior outside the measured set. Consult [Coverage metric definitions](method/code-coverage.md#1-select-metrics-and-measurement-scope) and check the actual tool version and options.

### Q39. How should I handle an unhit target or a missing coverage database?

Distinguish insufficient stimulus, missing functional models, implementation defects, out-of-scope or unreachable behavior, and measurement failures. A missing database or metric is a missing measurement. It cannot establish either 0% coverage or closure. Document the basis and applicable configurations for exclusions. Retain the original denominator and misses before exclusion. Merge databases from tests using the same source, configuration, and measurement settings that passed functional comparisons and completion checks. See [Analyzing uncovered points](method/code-coverage.md#3-analyze-gaps-and-identify-the-tests-needed) and [Record template](templates/signoff-record.md).

<a id="12-目視確認からアサーションへの移行"></a>

## 12. Moving from visual checks to assertions

### Q40. Can visual checks be converted to assertions beyond the example shown here?

Document the check so it becomes a reusable verification asset that can run after every change. The example demonstrates both the process and how to test its fault detection. [Turning visual checks into automated verdicts](method/assertion-based-regression.md) explains how to define the requirement, sampling instant, and consequent, verify correct and violating cases, and add the check to regression. Use [Migration record](templates/assertion-migration.md) to link the original waveform review to assertions, stimulus, and run evidence.

### Q41. Do I still need to inspect waveforms after adding assertions?

Automate the verdict for the conditions you have specified and for which implementation, connection, and fault detection have been validated. Use waveforms to understand initial behavior, clarify the specification or observation conditions, and diagnose failures. Use reference models and scoreboards for complex calculations and comparisons of transaction sequences. Record any remaining visual checks or separate analyses, why they remain, and who owns them.

### Q42. Can a regression pass on the basis of zero assertion failures?

The antecedent might never occur, reset might abort the check, the checker might be disconnected or disabled, or the run might end before the final consequent is observed. Check coverage of required antecedents and completion paths, connectivity and enable settings, expected counts, termination status, and evidence. [Interrupt example](../examples/local-sva/README.md) uses `--checker-off` to reject missed detections or uncovered paths, and `--demo-bug 1` to check that the normal regression fails when it should. Propagate assertion violations through the runner's exit status and JUnit. A warning printed to the log alone can leave the job green.

### Q43. Which visual checks should I convert first?

Start with a local relationship for which the specification and sampling conditions are clear. Examples include event priorities, state retention with no operation, valid and data stability during stalls, mutual exclusion, and a response within a specified deadline. Define the clock, acceptance point, history, reset behavior, and cancellation first. An implementation delay seen in a waveform needs a specification basis before it can be enforced as a requirement. See [Writing and sampling SVA](method/sva-verification.md).

<a id="13-静的検査と警告管理"></a>

## 13. Static checks and warning management

### Q44. Why are warnings still present after the shared lint check passes?

This entry point checks whether findings have changed from the known findings recorded in the register. If warnings remain, `diagnostics.json` is `clean=false`. `known-debt` identifies an unresolved known finding. `waived` is an exclusion with a rationale and scope. Either can be present in a run with warnings. The result records new findings, resolved findings, and revision changes. See [Lint verdicts](method/lint-and-waivers.md#3-distinguish-fixes-known-findings-and-waivers).

### Q45. Does the shared lint run cover every testbench and every parameter value?

The scope includes the DUT tops, dependencies, and baseline configurations listed in [Configuration register](../tools/lint_targets.json). Imported upstream RTL is included. Arbitrary combinations of parameters and defines require additional runs. Each example's build and run checks its testbench, formal harness, generated HDL, and post-synthesis netlist separately. A new DUT file, module, or `run.py` absent from the register fails the check. See [Verification scope](method/lint-and-waivers.md#1-fix-the-scope).

### Q46. Can I accept a proposed warning baseline as is or suppress warnings in bulk?

Read the reported location, configuration, and impact, and fix actionable issues first. For a retained finding, record the disposition, rationale, impact, assigned owner and method, and expiration conditions. The shared entry point rejects candidates that still contain `REVIEW REQUIRED` and leaves updates to explicit review. `-Wno-fatal` keeps processing after emitting warnings. The findings still require analysis before acceptance. See [Updating the findings register](method/lint-and-waivers.md#4-update-the-registry).

### Q47. Why does the baseline check fail after I fix a warning?

Resolved findings also need review. Remove obsolete exclusions, review the fix and its behavioral impact, and update the register. The checker compares source, dependency, and configuration hashes. An edit needs renewed review even if line numbers and counts are unchanged. Use the updated findings to select relevant functional tests and proofs as well as to update the count.

### Q48. Can I report zero warnings if the tool version or diagnostic format changes?

No. Unreadable diagnostics must be distinguished from a successful inspection with no findings. This entry point checks the pinned Verilator version and the diagnostic format. The tested 5.052 environment produced malformed SARIF JSON, so the checker uses strict parsing of the text format. Other distributions of the same version may behave differently. [Shared lint exercise](../examples/local-lint/README.md) includes malformed diagnostics, a missing tool, and a real timeout.

<a id="14-失敗解析と再現"></a>

## 14. Failure analysis and reproduction

### Q49. Which record should I read first after a failure?

Identify the failed job and configuration in the parent result. Read the manifest and tool records, the build log, then the first per-case error. Narrow the waveform to the first discrepancy. Check the accepted inputs, relevant state, and sampling instant. Save the original inputs, command, and revisions before making a fix. Rerun the corrected case in a new output directory. Use [Failure analysis procedure](method/failure-analysis.md) and [Issue report](templates/verification-issue.md).

### Q50. Can a comparison failure tell me whether the RTL or the expected value is wrong?

The comparison error alone cannot identify the cause. For example, if an event coincides with a W1C clear and the specification gives the event priority, the independently derived pending value is 1.

| Observed pending | Expected by test | What to investigate |
| --- | --- | --- |
| 0 | 1 | RTL, input acceptance, connectivity, and sampling time |
| 1 | 0 | Reference model, specification interpretation, and comparison time |
| 0 | 0 | The comparison can pass when both sides share the same error |

In a real failure, also check reset and sampling behavior. Run [Failure analysis example](../examples/local-failure-triage/README.md) and [Correlated error exercise](../examples/local-ai-review/README.md) to observe the difference.

### Q51. Does a timeout or crash during a mutation run count as detecting the mutant?

Distinguish these outcomes from detection by the specified comparator or assertion. Check the expected failure label, exit status, required logs, and waveforms. An unrelated launch failure or crash does not count as detecting the mutant. A wall-clock timeout differs from the requirement that a response occur within N design cycles. Reaching the time limit alone does not distinguish an RTL deadlock from a stalled testbench or environment. [Hands-on exercise](../examples/local-failure-triage/README.md) records actual launch failures and timeouts as execution errors separate from mutation detection.

### Q52. Can I ignore a failure that passes on a rerun?

Keep the first failure and investigate initialization, races, unsaved settings, tools and libraries, and resource exhaustion. A passing rerun alone does not show that the cause of the first failure has been fixed. If quarantining a test, document affected requirements, the quarantine period, owner, alternative checks, and approval. Leave the technical result open. See [Handling intermittent tests](method/continuous-regression.md#7-failure-reproduction-classification-and-unstable-tests).

### Q53. Can I reuse an old passing result by replacing its hashes with the current hashes?

Rewriting a record cannot show that the original execution used the current inputs. Assess the impact on stimulus, expected results, checkers, goals, and configurations and rerun affected checks. If reusing evidence for a change judged irrelevant to its contents, separately record the scope and rationale for reuse. The repository's [Run history report](../tools/REPORTING.md) rejects evidence that does not match current sources.

<a id="15-aiを使う検証"></a>

## 15. AI-assisted verification

### Q54. Which verification tasks can I ask AI to help with?

AI can help organize candidate requirements, identify specification questions, propose verification items, stimulus, expected values and SVA, suggest causes of failures and coverage gaps, and summarize results. Specify the revision, input scope, and deliverable and trace the proposal to its sources. Treat proposal generation, validation by execution, and approval of proposals and residual risk as separate activities. See [Reviewing AI-generated proposals](method/ai-verification-review.md).

### Q55. Does the AI review exercise require an API key or a particular AI product?

[Exercise with saved proposals](../examples/local-ai-review/README.md) does not need one. Use Python, Verilator, a C++20 compiler, and make to test four flawed proposals and their corrected versions. The teaching examples were written for the exercise. They are not responses captured from a particular model or a comparison of model performance. The similarly named [Aggregate examples for AI hardware](../examples/local-ai-regression/README.md) is a separate exercise that verifies arithmetic circuits.

### Q56. Is a reference model independent if I use a different AI or programming language?

Models can share the same error if they inherit a common misunderstanding of the specification or mirror the RTL implementation. Check the result against the original specification, known vectors, a truth table, or a model or assertion expressed independently. Agreement between AI outputs alone is insufficient. In [Exercise](../examples/local-ai-review/README.md), a comparator passes when both DUT and model incorrectly give clear priority. An expectation derived separately from the specification detects the discrepancy.

### Q57. Is a syntactically valid AI-generated SVA property ready to use?

Review the acceptance and sampling edges, the cycle referenced by `$past`, whether its history is valid, the reset and disable conditions, the antecedent, and the path to completion. Check that correct RTL passes and that the designated checker detects representative implementation errors. In the exercise, `event_accept |=> $past(pending)` cannot check the newly set value. An implication with `event_accept && !event_accept` as its antecedent can never trigger. See [Sampling times and vacuous passes](method/ai-verification-review.md#2-check-four-common-problems).

### Q58. What should I record about an AI request and the decision to accept or reject its proposal?

Record the specification revision, source, requirements, configuration, exclusions and open points, tools, expected deliverables, model and date of use, and identifiers for the input and proposal. Keep the original proposal and the edited version. Link them to the decision and rationale, reviewer and review method, run IDs for passing and negative cases, and outstanding checks. You can use [Request and decision template](templates/ai-verification-request.md). Define the processing environment and who may see confidential information before sharing it.

<a id="16-uvm移行上位再利用複数クロック"></a>

## 16. UVM migration, subsystem reuse, and multiple clocks

### Q59. Should I replace the old checker immediately when migrating to UVM?

Keep the previous requirements, configurations, inputs, targets, and known bugs as a baseline. Start with passive monitoring, run the old and new checkers alongside each other, then move stimulus to sequences and drivers. Compare the same accepted transfers, responses, and values before and after each update. Where the two environments agree, check whether they share an error in the expected result. See [Migration guide](method/uvm-migration-guide.md) and [Passive and active examples](../examples/local-uvm-migration/README.md).

### Q60. Is there a runnable example of reusing a child UVM environment or RAL submap at a higher level?

See [Subsystem reuse example](../examples/local-uvm-hierarchy/README.md). Use one shared driver and sequencer and two passive child environments. Add each child's submap to the top-level RAL model. Swap the two base addresses and check each child's observations, comparisons against independent expected values, and readback over the bus. Give each signal one driver across the parent and child environments. Derive expected values independently of the DUT outputs.

### Q61. Does calling RAL reset or predict confirm the actual hardware state?

`reset()` resets the model's state. It does not drive the DUT reset signal. Updating the model with `predict()` alone does not establish that the hardware holds the same value. Tie each DUT operation to an independently calculated expected result and a comparison that uses an actual access. Decide how predictions will account for updates caused by hardware events as well as bus accesses. See [Independent checks alongside RAL](method/uvm-practical-design.md#4-reuse-the-ral-and-block-environment-at-a-higher-level).

### Q62. Can a scoreboard process writes from several monitors in their order of arrival?

Check why the order in which notifications arrive would match the order of operations specified for the design. For simultaneous acceptances or multiple clocks, record observation times, IDs, and causal relationships. Define how to process events with equal timestamps. [Multiple-clock example](../examples/local-uvm-multiclock/README.md#2-environment-and-observation-time) waits 3 ns, longer than the maximum notification delay of 2 ns, then processes events in timestamp order. Arrange for the reset notification to arrive ahead of notifications for acceptance and completion. Check that the test detects a scoreboard that processes arrival order and that swapping the notification delays preserves the intended processing order. This approach depends on a known bound on notification delay.

### Q63. When only one side resets, is clearing the expected queue sufficient?

First specify which transfers must be retained, canceled, or retried and which responses to discard. Clearing a queue alone can let an old response match a new request after reset or let a cancellation count as normal completion. In [Runnable example](../examples/local-uvm-multiclock/README.md), a reset at either end flushes the whole channel. The example never reuses IDs and checks both the reset generation and `accepted = completed + cancelled + outstanding`. Check both orders of reset release and verify transfers after recovery. Physical CDC and RDC checks are also required.

<a id="17-仕様変更証明依存実行結果の読み方"></a>

## 17. Specification changes, proof dependencies, and interpreting run results

### Q64. When a specification changes, is updating the expected test results sufficient?

Review the impact on requirements, test items, stimulus, expected results, SVA, coverage, configurations, and existing evidence together. [Specification change example](../examples/local-spec-change/README.md) changes the priority of a simultaneous event and clear. It applies the same inputs to r1 and r2 and rejects stale expected results, SVA, and input hashes. This example checks the changed requirement. Product approval also requires reevaluating the entire r2 catalog and its crosses. See also [Deferring sign-off in the capstone exercise](capstone-apb-irq/signoff-example.md).

### Q65. Does a proof on individual blocks still hold after they are connected?

Check that the upstream design and its wiring satisfy the lower-level assumptions. Check the configuration, revision, and dependencies for each proof. Check for circular dependencies between assumptions and guarantees, and for wiring errors that invalidate the assumptions. [Compositional proof example](../examples/local-compositional-formal/README.md) starts with the sender's hold guarantee, uses it as an assumption for the wiring proof, then applies the result to the receiver's conditional guarantee. A direct proof of the integrated implementation provides an independent cross-check. Reject missing or stale proofs, circular dependencies, and undischarged assumptions.

### Q66. Why do the counts of examples, jobs, JUnit cases and requirements differ?

One example can run in several configurations, and an aggregate runner can launch several child tests at once. Distinguish the parent's pass/fail verdict, the detailed child tests, and the runner's own self-tests. One JUnit test case does not necessarily correspond to one requirement. See [Counts and run history](../examples/README.md#counts-and-run-history) for the current breakdown and [Plan generated from the registry](../tools/REGRESSION.md#1-select-which-jobs-to-run) for the planned commands.

### Q67. Can a run fail when its summary has complete set to true?

Yes. A completed run can fail. For example, `complete` in [Run history report](../tools/REPORTING.md#3-acceptance-conditions) means that every planned job has a result record for its last attempt. If any final result is a failure, the report sets `success=false`. The report separately retains the original parent's `complete` and the completion status of its children. Read the runner's decision rules and reasons for rejection before interpreting the field names.

### Q68. Can I accept an earlier pass after a rerun fails?

The history report checks the last declared attempt for each job in the order specified. If that attempt failed or is incomplete, the report cannot use an earlier success to mark the job as passed. Even if the last attempt succeeds, the first failure remains in the history. Partial reruns and changes to time limits have their own acceptance conditions. Save the plan and all attempts and follow [Result acceptance procedure](../tools/REPORTING.md). Try [Timeout and retry example](../examples/local-regression-report/README.md).

### Q69. Where can I inspect and reproduce the latest verification run?

[Provenance and verification record](../PROVENANCE.md) records the source revision, scope, run settings, counts, evidence, and residual risks. `--list` in [Unified runner](../tools/REGRESSION.md) displays the plan without running verification. `--check-tools` only checks dependencies. Prepare the design and tools, run the jobs, and match the plan to the results, JUnit records, and input revisions. The nightly profile selects the workload to run. A separate [CI configuration](../tools/CI.md) schedules all examples to run every night. Use [Environment setup and diagnostics](../tools/ENVIRONMENT.md) to diagnose missing environment components and [Documentation checks](../tools/QUALITY.md) to check documentation changes.


<a id="18-環境準備文書検査ツール版"></a>

## 18. Environment setup, documentation checks, and tool versions

### Q70. Does passing environment diagnostics mean simulations and proofs also passed?

For the selected profile, diagnostics check tool versions, Python package imports, compiler capabilities, and libraries. They do not check design requirements or coverage. After [Environment setup](../tools/ENVIRONMENT.md), run [Regression runner](../tools/REGRESSION.md) and check the configurations against the plan, the mandatory targets, completion status, and JUnit results. If a diagnostic fails, use the environment log and its instructions to supply the missing component, then retry in a new output directory.

### Q71. Do the text and figures still need review if the documentation checks pass?

[Documentation checks](../tools/QUALITY.md) performs mechanical checks on internal links, tables, headings, and diagram syntax. Use review and rendered diagrams to check the interpretation of the specification, the independence of expected results, clarity of the Japanese text, and overlapping figure labels. The checks do not test external URL availability or run every code example in the documentation. When changing a code explanation, run its example as well. Passing a structural check establishes only the structure of the document.

### Q72. Distributions of Verilator 5.052 report different version strings. Will lint accept them?

The common lint check compares release numbers. It retains each distributor's full build identifier in the raw log and `tools.json`. Even with the same release, differences in diagnostic content, counts, source, or configuration fail the check. A different release or a development suffix is also a version mismatch. Use [Updating the findings register](method/lint-and-waivers.md#4-update-the-registry) to investigate the failure. Keep the version check and review the candidate ledger before accepting it.

<a id="19-順不同応答差分選択自動変異期限なしの進行"></a>

## 19. Out-of-order responses, change-based selection, automated mutation testing, and unbounded progress

### Q73. Can I check responses carrying IDs in FIFO order?

If the specification permits responses across IDs to arrive out of order, track and match outstanding requests by ID. Use a token or generation to distinguish a late response when an ID is reused. Reject duplicate responses, unknown IDs, and responses to requests canceled by reset. [UVM example with four outstanding requests](../examples/local-uvm-outstanding/README.md) also checks an independent ledger against the actual SVA results database.

### Q74. Can I run only tests affected by a change?

See [Change-based test selection](../tools/AFFECTED.md). Select the examples that own the changed inputs and their dependents. Fall back to all examples for unknown inputs, dependency changes, deletions, renames, or an unknown base revision. Save the selection rationale and the actual number of runs. Report a documentation-only selection with zero runs without claiming that the design passed. All examples also run every night.

### Q75. Does every undetected automatic mutation indicate a missing test?

Some changes are functionally equivalent, and some analyses may be incomplete. [MCY example](../examples/local-auto-mutation/README.md) applies weak tests, strong tests, and an unbounded functional equivalence proof to the same candidates. Identify the outputs observable under the specification. Distinguish equivalent changes, undetected nonequivalent changes, detected changes, contradictory results, and incomplete analyses. Compilation failures and timeouts do not count as detections.

### Q76. How many cycles do I need to check to prove eventual completion?

In general, finding no unfinished transaction within a finite depth cannot prove eventual completion. [Fairness and eventual completion example](../examples/local-liveness/README.md) represents an infinite path without completion as a cycle in the finite state space, then proves the property with unbounded PDR. The assumption allows enable to pause for arbitrarily long intervals and requires only infinitely many opportunities to make progress. Report bounded progress, a cover witness for a long stall, and an unbounded proof separately.

<a id="20-画像処理とcpu付きsoc"></a>

## 20. Image processing and CPU-based SoCs

### Q77. Does the SoC regression actually connect a CPU to the IP blocks?

[Seven-example regression](../examples/local-soc-regression/README.md) provides one entry point for running the examples together. The repository also includes [Image-processing SoC](../examples/local-image-soc/README.md), which connects the components in one design. The CPU boots from ROM, initializes shared RAM, and configures the image-processing IP through an AHB-to-APB bridge. The IP processes the image using AXI4 DMA. The CPU clears the interrupt and verifies the result.

### Q78. May the reference model store a full frame when the IP uses only line buffers?

Yes. The independent model uses coordinates in the image array to compute expected neighborhood values. It avoids duplicating the RTL's history buffers and flush logic. The DUT in [Sobel example](../examples/local-image-sobel/README.md) keeps two lines of history without storing the entire frame. Account separately for storage in the reference model and hardware resources in the DUT.

### Q79. Can the DMA notify the CPU of completion when it sends the last write data?

The completion condition in the transfer contract must hold. [Image-processing SoC](../examples/local-image-soc/README.md#firmware-and-completion-order) distinguishes acceptance of the last W beat from the B response. It asserts done/error and IRQ only after accepting the final B response. The test detects a mutant that asserts IRQ before receiving the response. The results cover a single-clock RAM model without a cache. They establish neither the cache-maintenance requirements of a real CPU nor general memory consistency.

### Q80. Does the SoC example verify all of AMBA or an FPGA implementation?

The example covers aligned AHB-Lite word transfers, APB configuration, and AXI4 INCR bursts of one to four beats with one outstanding transfer in each direction. The example does not check full protocol compliance, FPGA RAM inference or timing, camera or display interfaces, caches, operating systems, or multiple clocks. Use [Image processing workflow](method/image-processing-verification.md#5-separate-execution-records-from-scope) to add the requirements of the actual product.

<a id="21-ネットワークとnic"></a>

## 21. Networking and NICs

### Q81. Do the packet switch and CRC examples also verify Ethernet?

Check the scope of each example. The existing CRC example uses CRC-8. The switch and credit examples illustrate on-chip communications. [New standalone IP](../examples/local-network-echo/README.md) covers Ethernet FCS with CRC-32 and the ARP, IPv4, and UDP protocols. Its scope excludes the PHY, standard MTUs, VLAN, and TCP, among other features. [Domain guide](method/network-verification.md) distinguishes shared techniques from protocol-specific requirements.

### Q82. Does backpressure on the transmit side stop reception from the network?

The RX interface in this example has no ready signal, so input keeps arriving even when TX stalls. If no receive slot is free, discard the entire frame, even if a slot opens before the frame ends. [Standalone IP buffer-full and recovery case](../examples/local-network-echo/README.md#contract-for-full-capacity-and-discard) also checks that reception recovers for the following frame. TX ready cannot pause an Ethernet frame partway through transmission on the wire.

### Q83. Can I reuse the NIC receive RAM as soon as I clear the receive interrupt?

Follow the buffer ownership contract. In [Network SoC](../examples/local-network-soc/README.md#apb-registers-and-ownership), a W1C write to STATUS clears the notification. RX_RELEASE returns the buffer. Keep the buffer reserved while the CPU constructs the response. RX_DONE is signaled after the last B response. TX_DONE is signaled after the last transmitted byte is accepted. The point when DMA finishes reading transmit RAM is distinct from completion of transmission.

### Q84. Are UDP checksums 0 and 0xffff equivalent?

For UDP over IPv4, a received checksum of zero means the sender omitted it. If the computed checksum is zero, transmit 0xffff. For an odd byte count, pad the final byte with zero only for the checksum calculation. Exclude Ethernet padding from the payload. [Standalone IP](../examples/local-network-echo/README.md#fixed-applicable-range) and [CPU firmware](../examples/local-network-soc/firmware.py) include both boundary cases. Do not carry this checksum omission rule over to IPv6. [RFC 768](https://www.rfc-editor.org/rfc/rfc768.html)

<a id="22-航空宇宙高信頼システム"></a>

## 22. Aerospace and high-reliability systems

### Q85. Can aviation and space systems use the same verification criteria?

Use shared logic verification techniques while distinguishing the applicable requirements, assurance activities, and environmental conditions. [Domain guide](method/aerospace-verification.md#1-aerospace-and-space-circuit-testing-and-assurance-activities) points to public sources for aviation development assurance and for space engineering and product assurance. The exercise's requirements catalog is not a comprehensive standards compliance matrix.

### Q86. Does TMR preserve correct operation for any bit flip?

Check assumptions such as only one of the three protected replicas failing. [Standalone example](../examples/local-tmr/README.md#scope-and-limitations) illustrates three limits. Matching flips in two replicas produce the wrong majority, repair can propagate the incorrect value, and simultaneous flips in all three replicas can escape detection. Triplication alone does not establish protection of the voter, shared clock, or reset.

Even if two replicas are faulty, the output can still be correct when their faults affect different bits and at most one replica is wrong at each bit position. A majority vote can protect the output while leaving an internal error unrepaired. [Comparison of a conventional register, majority voting alone, and voting with automatic repair](../examples/local-tmr/README.md#comparison-with-normal-registers) also lets you compare an SEU with a persistent stuck-at fault whose value remains fixed despite a repair attempt.

### Q87. Does passing RTL fault injection establish radiation tolerance?

The results show the logical response to the specified flip locations, times, and counts in the RTL. They do not establish actual fault rates, SET, SEL, SEFI, or TID effects, or behavior due to physical implementation and device characteristics. Use [Defining the fault model](method/aerospace-verification.md#3-define-the-fault-model-first) to record what was injected and what was observed. Fault injection and mutation testing with deliberately incorrect implementations serve different purposes.

### Q88. Can normal operation resume immediately after acknowledging a fault IRQ?

Specify the conditions for recovery separately. In [FDIR example](../examples/local-fdir/README.md#recovery-procedure), ack only clears the notification. SAFE and its cause remain latched. Resume after maintenance repairs, an explicit recover request, agreement among the TMR replicas, and a successful scan of all RAM. Keep checking after restart because a fault can occur in a location that has already been scanned.

<a id="23-ロボティクスモーション制御"></a>

## 23. Robotics and motion control

### Q89. Can I verify the control logic without a physical robot?

Define the inputs, outputs, and timing, then connect an environment model to exercise the RTL. In [Single-axis closed-loop example](../examples/local-motion-control/README.md), the DUT's PWM drives a simple testbench motor model, which feeds A/B signals back to the DUT. The model does not establish the friction, resonance, or electrical characteristics of a real motor, or the machine's stopping performance.

### Q90. If PI controller values match the model, have I verified tracking performance?

Check both bit-exact arithmetic and the response of the closed loop with its delays. [Verification procedure](method/robotics-verification.md#3-independent-calculation-expected-values-and-plant) checks sign, rounding, saturation, and integrator updates separately from the tracking windows after a setpoint change, reversal, or change in load. Success with the specified model and stimuli does not prove stability for arbitrary hardware.

### Q91. Does an unchanged encoder reading indicate a sensor fault?

The signals also remain unchanged when the shaft is stationary or mechanically constrained. [Closed-loop example](../examples/local-motion-control/README.md#stop-and-resume) reports a progress timeout when the command reaches the specified threshold but no step arrives. It leaves the underlying cause open. Test both a plant that continues moving while A/B feedback stops and a plant that is mechanically constrained.

### Q92. Does stopping PWM also stop the mechanism instantly?

Disabling output at a pin does not, by itself, stop, brake, or hold the mechanism in position. Account for inertia, external forces, the power supply, the drive circuit, and brakes as required by [Stopping contract](method/robotics-verification.md#5-specify-the-stop-contract). The exercise checks in RTL that stopping takes priority, pending computations are canceled, ack alone cannot restart operation, and ARM does not reuse the previous command.


<a id="24-vcisoclib"></a>

## 24. VCI and SoCLib

### Q93. Does the SoCLib example boot a SoC with a CPU?

[VCI example](../examples/local-vci-soclib/README.md) uses a minimal setup with the SoCLib CABA RAM and VCI signals. It runs with SystemC alone. Its scope excludes a CPU, VCI interconnect, and cross-compiler. [Verification procedure](method/vci-soclib-verification.md) describes the additional checks for a CPU-based configuration.

### Q94. Can I exercise backpressure with VCI?

Yes, you can check this. Deassert `rspack` to stall the response and check the data, ID, error, and end marker throughout the stall. Present the next command during a read response and verify that the request remains stable until `cmdack` arrives. The example allows one accepted packet to remain outstanding. Concurrent processing of multiple packets is outside its scope.

### Q95. Can an external open-source model serve directly as the oracle?

External models can also contain bugs. This example uses a byte-oriented RAM model independent of SoCLib. It exposed a loss of upper bits during 64-bit partial writes, which the example fixes. Keep the same sequence of operations that fails on the original code and passes on the fixed version. Check the external source revision, hash, reason for the change, and license.


<a id="25-c参照モデルspice協調"></a>

## 25. C++ reference models and SPICE co-simulation

### Q96. Does a Verilator executable built in C++ include an independent C++ reference model?

The C++ generated by Verilator executes the RTL. [C++ reference model example](../examples/local-cpp-reference/README.md) uses a separate class to compute the result from the specification. The class updates when input is accepted, and the test compares its result with the actual RTL output.

### Q97. Should I build the reference model by translating the RTL directly into C++?

Choose an independent calculation, an appropriate level of abstraction, and standalone model tests to reduce the risk of a shared mistake. Here the RTL uses shifts, while the C++ model rounds using quotient and remainder. The example also checks the model against rational arithmetic in Python. Record faults injected into the reference model separately from RTL mutations. See [Verification procedure](method/cpp-reference-verification.md).

### Q98. Does SPICE co-simulation only involve exchanging waveform files?

[RC voltage control example](../examples/local-spice-cosim/README.md) forms a closed loop. It feeds the actual SPICE voltage to the RTL as an ADC code and uses the RTL output to set the voltage source for the next interval. Shared-library callbacks and time boundaries support automatic checks of the analytical solution, interface values, and control rules.

### Q99. Does resetting the RTL also discharge the capacitor in SPICE to 0 V?

It depends on the circuit connections and supply conditions. This example preserves capacitor state and checks discharge and restart after the RTL turns the drive OFF. Restarting SPICE analysis at every digital reset can hide recovery failures that depend on the existing analog state.

### Q100. Should I widen the tolerance when SPICE differs slightly from the expected value?

First check units, time, initial conditions, and interface values. Isolate the effects of timestep, integration method, and quantization. This example compares every accepted point with the analytical solution of the linear RC circuit, using a maximum step of 0.5 µs and a voltage error tolerance of 0.2 mV. For another circuit, choose the tolerance from its reference data and required accuracy. See also [SPICE co-simulation procedure](method/spice-cosimulation.md).

<a id="26-オートモーティブ"></a>

## 26. Automotive systems

### Q101. Does an E2E guard establish CAN or AUTOSAR conformance?

[E2E guard exercise](../examples/local-e2e-guard/README.md) uses a custom 48-bit format. It does not implement CAN arbitration, CRC, or error handling, or a specific AUTOSAR profile. Check the CRC polynomial, initial value, final XOR, placement and range of the Data ID and sequence number, and receiver state transitions against the selected specification.

### Q102. Can I apply a command as soon as its CRC checks out?

Also check the ID, sequence, deadline, and allowed value range. [Small ECU](../examples/local-automotive-ecu/README.md) requires a command value in the range 0–1000 even after the CRC, ID, and sequence checks pass. A CRC and sequence number do not cryptographically authenticate the sender or establish protection against tampering.

### Q103. Will a watchdog serviced by the CPU detect a loss of communication?

A separate monitor is required. This example independently checks the CPU service window and the deadline for receiving a fresh valid command. A stream of frames with an invalid CRC, ID, or sequence number cannot extend the deadline. The output is inhibited when the deadline expires.

### Q104. Is acknowledging the IRQ sufficient to leave the safe state?

Acknowledge the notification and restart operation as separate actions. In the exercise, ack clears only the IRQ. After the fault input clears and both recover and permit are present, the design returns to OFF. A subsequent, separate ARM command enters RUN. If a fault coincides with applying a command, cancellation takes priority.

### Q105. Do passing fault injection tests and coverage goals demonstrate an ASIL or diagnostic coverage?

This evidence covers the exercise's requirements and fault model. For a product, trace vehicle requirements to the fault set and rates, faults in the monitor and common causes, time from detection to physical response, and evidence from analysis and verification. See [Automotive verification procedure](method/automotive-verification.md#5-link-to-product-warranty-activities).

### Q106. Why does automotive verification place so much emphasis on reliability?

The function must remain available under its specified conditions for its intended lifetime. Temperature, power, vibration, and moisture can all depend on the installation location. The consequences of failure also depend on the function, ranging from inconvenience and repair costs to a safety hazard. [Reliability and functional safety](method/automotive-verification.md#reasons-for-prioritizing-reliability-in-in-vehicle-systems) distinguishes assessments that address the likelihood of a failure from those that address the hazards it can cause.

### Q107. Can passing watchdog or CRC tests tell me component lifetime or failure rate?

These tests check detection of the specified faults together with the subsequent state, outputs, and timing. Physical failure rates and component life require evidence about operating conditions and duration, failure mechanisms, and testing and analysis of actual components. The proportion of incorrect implementations detected in the exercise cannot be used as a field failure rate or service life.

### Q108. Does meeting AEC-Q100 qualification requirements establish ECU functional safety?

AEC-Q100 covers qualification of integrated circuits through stress testing. Functional safety also requires traceability between system safety requirements, the effects of faults, monitoring, response and recovery, and development and verification evidence. Identify what each assessment covers and relate the component qualification results to the product requirements. See [Roles of the different assessments](method/automotive-verification.md#connecting-rtl-verification-with-actual-component-and-product-evaluations).

### Q109. Do all automotive IP blocks have the same reliability or ASIL requirements?

Allocate requirements according to the function, consequences of failure, operating environment, intended service period, and role in the system. Distinguish reliability, quality, availability, and functional safety. Identify which requirements apply to each IP and which need verification at system level with the connected components. If high availability is required, plan for continued operation in a degraded mode and for recovery time as well as stopping behavior.

<a id="27-外部のオープンソースdv環境"></a>

## 27. External open-source design verification environments

### Q110. Can I run every Ibex, CVA6 and OpenTitan DV test with open-source tools?

Check the source distribution terms and the tools required for each execution path. The guides for the pinned Ibex core DV and OpenTitan IP UVM revisions include flows that require a commercial simulator. CVA6 provides Verilator and Spike configurations. Instruction generation, UVM, and coverage may have different dependencies. [Comparing run requirements](method/open-source-dv-environments.md#2-separate-source-publication-from-runtime-dependencies) records the revisions reviewed and the parts that were not run.

### Q111. If software runs under Verilator, has the full UVM environment been verified?

Check the simulation target, build, testbench, checkers, and coverage. Running software on a CPU or SoC covers different behavior from a UVM agent that stimulates, observes, and compares transactions. Passing this repository's small UVM examples does not establish that an upstream project's full DV environment runs.

### Q112. Can a single Spike installation serve as the reference for both Ibex and CVA6?

Check the fork, commit, API, and build settings specified by each environment, along with the target CPU configuration. The lowRISC fork used by [Ibex](../examples/reference-ibex-dv/README.md) and the CORE-V dependency used by [CVA6](../examples/reference-cva6-dv/README.md) are not interchangeable on the basis of their names. Align the ISA, XLEN, privilege levels, CSRs, exceptions, interrupts, and memory behavior. Record which values are compared and when the models synchronize.

### Q113. Does extracting testpoints mean the planned tests and coverage targets were met?

Extracting a plan checks its metadata. Separately check test selection and execution, comparison with expected results, functional and code coverage, and the checklist for each verification stage. [Small OpenTitan exercise](../examples/reference-opentitan-dv/README.md#a-small-exercise-that-does-not-use-commercial-tools) uses three locally defined testpoints. It does not run RTL or UVM.

### Q114. Does exit code 0 from the plan CLI establish that its output is correct?

Independently check the requested names, conditions, fields, and counts. The exercise reproduced a bug in the reviewed OpenTitan revision where `--fields si_stage` also returned `stage`. The exercise includes a fix in a comparison copy and checks the output before and after the change. This does not establish that the upstream project has applied the fix.

<a id="28-ランダム探索の重複再現回帰化"></a>

## 28. Duplicate random searches, reproducibility, and regression cases

### Q115. May I skip a run as a duplicate if it uses the same seed?

Compare the generator, constraints, configuration, sequence length, all random sources, and their seeds together. Identical numerical seeds can represent different searches when the generation conditions differ. Even with identical generation conditions, keep distinct attempts for reproducing a failure, comparing revisions before and after a fix, and investigating a flaky test. In [FIFO exercise](method/random-search-management-walkthrough.md#1-classify-duplicates-in-fifo-input-generation), two numerical seed values produce four distinct combinations of generation conditions and input.

### Q116. Can I discard one of two random tests that hit the same set of bins?

The data, operation order, stalls, mid-test reset, load, and checkers run can still differ. Distinguish duplicate inputs, duplicate behavior, and duplicate sets of covered bins. Check mandatory conditions and the ability to detect known bugs and mutants before selecting tests. See [What counts as a duplicate](method/random-search-management.md#2-define-what-constitutes-a-duplicate) and [Reducing the verification workload](method/verification-reduction.md).

### Q117. If the same seed stops failing after a tool or constraint update, is the defect fixed?

First reproduce the failure in the original environment and check that the generated inputs match. A changed input may simply have stopped exercising the failing condition. Replay the saved input, establish the cause against a requirement, and compare the original and fixed designs using that same input. See [Three levels of reproducibility](method/random-search-management.md#4-verify-reproducibility-in-three-stages).

### Q118. Is a record of accepted transactions enough for replay?

This is insufficient when the cause involves holding a signal during a stall, contention before acceptance, environmental responses, or the clock, reset, IRQ, or ready signals. Choose cycle-level or high-level replay and save the initialization, timing, and replay rules. If the DUT's acceptance time changes, do not force an old response time that would create a different violation.

### Q119. Does saving a minimized failing input complete its conversion into a regression test?

Assign a stable case ID. Record the requirement and bug, configuration, initialization, expected result, and termination condition. Register the case with the runner and CI, check that it runs, and verify that an omitted run is detected. The usual passing result is normal completion after the fix. [Saved-input replay exercise](method/random-search-management-walkthrough.md#2-save-the-axi4-stream-failure-and-replay-it-as-a-fixed-input) saves an input to a case collection and replays it against a fresh build. It does not automatically register the case with the integrated CI.

### Q120. Can I permanently remove cases that passed in earlier regressions?

A PASS alone does not justify removing a case. Later changes to the RTL, configuration, or checkers can break behavior that previously passed. Keep the case runnable and check the current revision after changes or on the planned regression schedule. Retiring a case because its requirement was withdrawn or another case replaces it is a separate decision. Review the requirement, detection capability, original ID, and replacement. See [When to retain or retire a case](method/random-search-management.md#do-not-use-past-pass-results-as-a-reason-for-permanent-exclusion).

### Q121. Must every retained regression test run every time?

Keep mandatory cases, select a short regression based on change impact and budget, and retain a broad periodic regression. For a case that runs less often, specify its next scheduled run and maximum interval between runs. Track actual starts and completions. A case whose file remains but is never selected has effectively been retired. Do not combine rotating subsets from different commits into a claim that every case passed on the final revision.

<a id="29-cpufpuキャッシュvipの参照例"></a>

## 29. CPU, FPU, cache, and VIP reference examples

### Q122. Which verification environment should I look at for CV32?

Identify the target core. [Reference project](../examples/reference-core-v-verif/README.md) starts with CORE-V-VERIF for CV32E40P and points to the dedicated DV environments for E40X and E40S. Match the ISA, CSRs, IRQs, debug behavior, model, and configuration to the RTL and DV revisions. Limit each result to its actual core.

### Q123. Are CVFPU and cvfpu-uvm the same project?

CVFPU is the arithmetic IP. The cvfpu-uvm verification environment supplies a wrapper, stimulus, reference model, and comparisons. [Reference project](../examples/reference-cvfpu-uvm/README.md) separates the IP configuration from dependencies the testbench resolves and tracks results, exception flags, IDs, flushes, and any unmatched operations. The two SHAs selected for source review have not been verified as a compatible pair.

### Q124. Is a SystemC installation sufficient to run HPDcache as supplied?

[HPDcache standalone testbench](../examples/reference-hpdcache/README.md) requires SCV and other dependencies in addition to Verilator and SystemC. The UVM environment in the other repository has a different build, configuration, and verification scope. This repository reviewed the sources and conditions for both paths. Neither build nor execution has been verified.

### Q125. If two Mirafra VIP components communicate, is verification of the product bus complete?

Distinguish the b2b mode of [AXI4 AVIP](../examples/reference-mirafra-vip/README.md) from modes that connect a product DUT as master or slave. In addition to agreement between the VIP endpoints, check an independent functional model of the product, protocol rules, errors, stalls, ordering, and any requests still outstanding at the end. Public availability of a VIP does not establish full protocol conformance or compatibility with the chosen tools.

### Q126. Does the small PicoRV32 exercise verify the entire ISA or AXI4-Lite?

The run covered [Small increment program on the native bus](../examples/reference-picorv32/README.md). It checked the values, ordering, and completion of eight stores and seven loads. It also applied negative tests to the verdict logic. The full ISA, IRQ, PCPI, AXI4-Lite and Wishbone interfaces, ISS comparison, and formal proofs require separate plans and runs.

<a id="q127-pythonランナーの終了コードや件数をassert文だけで検査してよいですか"></a>

### Q127. Can a Python runner rely on assert statements alone to check exit codes and counts?

Use explicit conditions with exceptions or a nonzero exit status for operational pass/fail checks. Python disables `assert` statements when [`-O` or `PYTHONOPTIMIZE`](https://docs.python.org/3.13/using/cmdline.html#envvar-PYTHONOPTIMIZE) is enabled. The PicoRV32 exercise reproduced and fixed a bug that recorded a compile failure as a success when optimization was enabled. Keep checks active and use negative cases for build failures, invalid outputs, and missing or duplicate results. Check this Python runner behavior separately from the conditions that enable SystemVerilog assertions.

<a id="asynchronous-faq"></a>

## 30. Practical asynchronous verification of reconvergence, FIFOs, and RDC

<a id="async-reconvergence"></a>

### Q128. What is reconvergence? Are two synchronizer stages on each path sufficient?

Reconvergence occurs when paths that have split are combined again downstream in a comparison, selection, state transition, or similar logic. Even if each path passes through a synchronizer, its new value may appear in a different destination clock cycle. When one source signal changes from 0 to 1, two independently synchronized copies A and B may appear as `(0,0) → (1,0) → (1,1)`. Counting the intermediate XOR as an event creates an event that did not occur at the source.

Consider sharing one synchronized result in the same destination domain, or transfer related control and data together using one handshake or FIFO. If the design permits reconvergence, check the basis for masking, waiting for stability, or using a protocol, and the conditions under which downstream logic consumes the value. See [Types, circuit examples, and remedies](method/asynchronous-verification.md#reconvergence) and [Glossary](glossary.md#8-clocks-resets-and-cdc).

### Q129. Which stimulus and checkers should I use to test reconvergence?

Exercise A-first, simultaneous, and B-first arrival on independent synchronized paths. Include both 0→1 and 1→0 transitions, back-to-back transfers, destination stalls, and overlap with reset release. Use static analysis to trace downstream to the reconvergence point. With a dynamic delay model, record the actual relative arrival order as well as the random values selected. Check for early acceptance, loss, duplication, incorrect data, and transitions into forbidden states.

Distinguish specified waiting or masking from an actual acceptance. An internal transient mismatch alone need not fail the test. When one synchronizer output simply fans out, do not assign its branches independent random synchronization delays. [IRQ and CDC example](../examples/local-irq-cdc/README.md) uses a limited model with 18 targets from nine delay combinations for the two paths and both polarities. It also tests a mutant that accepts too early. See also [Injection model conditions](method/verification-gap-review.md#43-conditions-for-an-injection-model).

### Q130. Will a two-flop synchronizer capture every short pulse?

A pulse that rises and falls between active destination clock edges may be missed. Additional synchronizer stages do not guarantee pulse capture. Choose pulse stretching, a toggle, a request/acknowledge handshake, a counter, or a FIFO based on the minimum event width and spacing and the relative source and destination clock rates. A toggle can also lose an event if it changes twice before the destination samples it.

Check for loss or duplication of successive events, merging while pulses are stretched, and spurious events at reset release. See [Pulse synchronization example](../examples/local-cdc-handshake/README.md) and [AMD pulse CDC usage conditions](https://docs.amd.com/r/en-US/pg382-xpm-cdc-generator/XPM_CDC_PULSE). The minimum spacing specified for a product macro applies to that macro. Reassess it for other circuits.

### Q131. Can I transfer a multibit value by synchronizing each bit independently with two flops?

When related bits arrive independently, the received word can contain a mixture of old and new values. Each bit can settle to 0 or 1 while the complete word still fails to represent a single transfer. For arbitrary words, use a handshake that holds the data while synchronizing the control, or an asynchronous FIFO. Check when the destination captures the word and when the source may begin the next transfer.

Exercise slow data with fast control, destination stalls, the returning acknowledgment, and retaining or canceling transfers at reset. Adding Gray encoding to an arbitrary data bus does not by itself make the crossing safe. See [Multibit transfer procedure](method/asynchronous-verification.md#5-distinguish-multibit-transfers-events-and-rdc), [Bundled-data example](../examples/local-cdc-handshake/README.md), and [AMD handshake CDC documentation](https://docs.amd.com/r/en-US/pg382-xpm-cdc-generator/XPM_CDC_HANDSHAKE).

<a id="async-fifo-flags"></a>

### Q132. Is an asynchronous FIFO faulty if it reports empty with data present, or full with space available?

Empty or full can remain asserted conservatively until the remote pointer passes through the synchronizer. Do not require read-side empty to drop immediately after every write or write-side full to drop immediately after every read. Account for synchronization and flag registration delays in the expected flag values.

Track accepted transfers in a reference queue to compare data values and order. Check flags, valid, and rejection of prohibited operations separately against the specification. A conservative delay does not excuse a flag that exceeds the specified latency or never clears. See [FIFO verification items](method/asynchronous-verification.md#async-fifo) and [Expected-value model in the existing example](../examples/local-async-fifo/README.md#2-independent-expected-values-and-clock-stimuli).

### Q133. Should a Gray pointer also change by only one bit at every receiving clock edge?

Check for a one-bit change per update at the source pointer during normal operation. A slower destination can skip intermediate pointer values. If the source advances through `000 → 001 → 011`, the destination can observe `000 → 011`. A blanket assertion that consecutive destination samples differ by only one bit can produce a false failure.

At the source, check one-step updates on acceptance and a stable value otherwise. At the destination, check FIFO data integrity and flags. Handle initialization by reset separately from normal pointer updates. Physical delay and skew on the Gray bus also need checking. See [Source and destination observation diagram](../examples/local-async-fifo/README.md#2-independent-expected-values-and-clock-stimuli).

### Q134. Can I reset one side of an asynchronous FIFO and immediately continue using it?

It depends on the FIFO contract. Resetting the pointer on only one side can break its relationship to the remote pointer, flags, and unread data. Testing only common reset does not establish support for independent resets. The procedure depends on the design and may require stopping both sides, flushing both together, or handshaking during recovery.

Test with unread data and reads awaiting a response. Vary the reset release order and stop the remote clock. Check for stale data, spurious transfers, and incorrect counts. Use `writes_accepted = reads_completed + discarded + remaining` as the accounting rule and track reads awaiting a response as well. [Asynchronous FIFO example](../examples/local-async-fifo/README.md) uses common reset. In [Asynchronous APB bridge](../examples/local-cdc-bridge/README.md), resetting either side flushes the entire channel.

### Q135. If both sides use the same clock, should I still check RDC and reconvergence on reset release?

Even with a shared clock, an asynchronous reset on the source alone can change its output independently of a clock edge. Domains that release the same external reset through separate synchronizers can also resume on different cycles. Check when downstream logic could see a mixture of active and reset states. [Altera RDC-50002](https://resources.altera.com/quartushelp/21.3/da_rules/rdc_50002.htm) also addresses reconvergence from multiple reset release synchronizers.

For both reset assertion and release, check masking, initial values, ready conditions, discarding stale requests and responses, a stalled remote endpoint, and the first transfer after recovery. See [RDC procedure](method/asynchronous-verification.md#5-distinguish-multibit-transfers-events-and-rdc) and [Cancellation and recovery in multiclock UVM](../examples/local-uvm-multiclock/README.md).

### Q136. Do clocks of the same frequency belong to one synchronous domain?

A common clock frequency alone does not establish the relationship. Independent clock sources may have no guaranteed phase relationship. Check the source, phase and jitter, generated-clock constraints, and clock relationships in every required mode, including switching, stopping, and starting. Record whether STA can analyze the required timing relationship or whether the configuration requires an asynchronous crossing, with the rationale.

A passing simulation at a fixed phase does not establish the clock relationship in every mode. See [Clock and reset domain inventory](method/asynchronous-verification.md#1-inventory-domains-and-crossings). See [Q19](#q19-can-i-verify-cdc-behavior-by-changing-the-delay-by-one-cycle-or-varying-the-synchronizer-depth) for the difference between jitter testing and injection of synchronization delay.

### Q137. Does a false-path constraint complete CDC verification?

Timing exceptions such as false paths change which paths STA analyzes or under what conditions. They do not insert synchronizers or handshakes into the circuit, or prove absence of loss, duplication, reconvergence problems, or incoherent words. Verify the structure and function of CDC and RDC paths as well as the implementation conditions they require. [AMD CDC constraint documentation](https://docs.amd.com/r/en-US/ug903-vivado-using-constraints/About-CDC-Constraints) distinguishes excluding a path from normal timing analysis from applying path delay or bus skew constraints.

For Gray buses and bundled data, identify the delay, skew, and hold constraints required by the chosen design, then check the tool results to confirm the constraints took effect. Command names and precedence depend on the tool. Check whether a broad exception has also disabled required constraints. If a finding is waived in CDC analysis, record the affected path, rationale, and conditions under which the waiver expires. See [Roles of analysis and testing](method/asynchronous-verification.md#6-combine-analysis-and-testing) and [Q20 on the scope of verification, including MTBF](#q20-does-passing-this-cdc-test-establish-the-safety-of-the-physical-synchronizer).

<a id="31-dftlbist署名と故障検出"></a>

## 31. DFT, LBIST, signatures, and fault detection

### Q138. What does the LBIST example add to scan, ATPG and MBIST?

For LBIST, verify on-chip pseudorandom stimulus, compaction of responses into a signature, the seed, test length, expected signature, and start, completion, and abort behavior. [New runnable example](../examples/local-lbist/README.md) drives patterns directly into combinational logic and complements the existing scan and ATPG examples. [DFT verification workflow](method/dft-verification.md) compares these techniques with MBIST and JTAG and lists the exclusions.

### Q139. Does a matching MISR signature establish that all faults were detected?

Different response sequences can compact to the same signature. This aliasing means that a matching signature alone is inconclusive. [LBIST example](../examples/local-lbist/README.md#3-faults-and-aliasing) reproduces an RTL diagnostic case in which two responses differ yet the final signatures match. That check is separate from detecting the eight designated output stuck-at faults. Report detection results for the stated fault model, target nodes, constraints, unresolved cases, and denominator. Those results do not establish product fault coverage.

### Q140. Is checking done and PASS sufficient for DFT verification?

Check that functional traffic stops and drains before the test, settings are applied, the actual operation count is correct, and the final response enters the comparison. Also check failure notification, abort, state discard or reinitialization, test mode exit, and return to functional operation. MBIST and production LBIST can overwrite functional state. Use [Verification items by mode](method/dft-verification.md#2-make-test-mode-contracts-into-requirements) to distinguish the digital exercise's results from checks of real scan chains, on-chip clock control (OCC), at-speed testing, test power, and ATE.

<a id="32-仕様書の作成と合成向けrtl"></a>

## 32. Writing specifications and synthesizable RTL

### Q141. Why record design intent as well as behavior in a specification?

Background, the property to protect, the design decision, and its assumptions help a verifier select the boundaries, conflicts, and errors that exercise that decision. Link design intent to its requirements. Explanatory prose should not introduce hidden pass/fail criteria. For an intent such as “do not lose notifications,” specify the priority when a clear coincides with an event, whether the design preserves the event count, and what happens on buffer overflow. See [Distinguishing design intent from requirements](method/lsi-specification-writing.md#2-distinguish-design-intent-requirements-and-assumptions) and [Completed interrupt controller example](method/lsi-specification-writing.md#6-worked-example-linking-intent-to-verification-items).

### Q142. Should each RTL module get its own specification chapter?

Organize the specification so readers can find user operations, external interfaces, functions, and their contracts. Use a consistent order for each function. Describe the applicable conditions, acceptance, normal behavior, boundaries, conflicts, errors, recovery from reset, and observation points so readers can derive verification items. Keep the mapping to internal modules in a block diagram or implementation design document, and account for requirements that span multiple modules. Use [Suggested specification outline](method/lsi-specification-writing.md#3-organize-the-specification-to-support-verification) and [Fill-in template](templates/lsi-specification.md).

### Q143. Do passing simulation and lint establish that the RTL is suitable for synthesis?

Simulation alone cannot resolve this because synthesis may ignore constructs or infer unintended latches, flip-flops, or memories. Fix the target ASIC or FPGA, synthesis tool, and configuration. Check assignments, width and signedness, clocks and resets, initial values, and the inferred memories. Assign post-synthesis functional checks, implementation, timing, and CDC/RDC checks to the appropriate verification activities. FPGA support for initial blocks or memory initialization does not establish the initial state of a typical ASIC. See [Synthesizable RTL guidelines](method/synthesizable-rtl-guidelines.md).

<a id="ram-addressing"></a>

## 33. RAM configurations and address units

### Q144. Does writing and reading back the same RAM address verify word-to-byte address conversion?

If reads and writes use the same faulty mapping, both can access the same wrong physical location and still appear to match. Use an independent byte array or the native word index to check the mapping, including 4-byte spacing for 32-bit words and 8-byte spacing for 64-bit words. Check adjacent addresses, distinct patterns at every address, first and last locations, out-of-range and unaligned accesses, byte enables, and unselected bytes. [RAM example](../examples/local-ram-ports/README.md#word-byte) shows an address swap that survives a weak readback test and how checking from both sides detects it.

### Q145. Do 2PRAM, 1R1W and dual port mean the same thing?

Check each port's read/write capabilities and clocking conditions against the specification, regardless of its name. This exercise compares single-port RAM with one shared read/write port, 1R1W or simple dual-port RAM with one dedicated write port and one dedicated read port, and true dual-port RAM with read and write access on both ports. Also specify the same-address read-during-write mode and the behavior of two writes to the same address. A dual-port interface alone does not imply support for asynchronous clocks or safe simultaneous writes to the same address. See [Specifications and tests for three configurations](../examples/local-ram-ports/README.md).

<a id="34-実装に近い検証"></a>

## 34. Verification closer to implementation

### Q146. Do I still need structural CDC checks after functional CDC simulation passes?

It is still necessary. Simulation exercises only the supplied phases and frequencies. It can pass even with an unsynchronized crossing or combinational logic ahead of a synchronizer. Structural analysis enumerates all domain-crossing paths in the netlist and classifies missing synchronizers, logic or fanout before synchronization, reconvergence, independent synchronization of multiple bits, and resets without synchronized release. Structural analysis alone does not establish functional correctness. For a crossing made safe by Gray encoding or a handshake, document the waiver rationale and when it expires. [Structural checker for the exercise](../examples/local-cdc-structural/README.md) does not replace a commercial static CDC/RDC tool.

### Q147. Can a scan-inserted netlist be equivalent to the RTL?

The designs differ if scan enable is unconstrained. Compare them under the functional-mode assumption that scan enable is zero. Remove that assumption and check for a counterexample to confirm that it makes a meaningful difference to the check. For an ECO that changes the specification, separately confirm that the intended change produces a mismatch and the preserved behavior remains equivalent. See [RTL-to-netlist equivalence example](../examples/local-lec-netlist/README.md).

### Q148. Can modeling power-off in RTL replace power-aware simulation?

No. A behavioral RTL model checks the sequence of isolation, retention, and recovery when unknown values are injected into the registers listed in the table. It does not show whether the circuit matches its UPF, whether isolation cells or level shifters are missing, or how the power network behaves. [Multiple power domain example](../examples/local-power-domains/README.md) generates unknown-value injection and isolation checkers from a power intent table. It does not execute UPF. See [Low-power design verification procedure](method/low-power-verification.md#2-rtl-behavioral-models-and-power-aware-simulation) for the scope of each method. [Clock gating example](../examples/local-clock-gating/README.md) covers short pulses in a circuit that stops a clock.

### Q149. Can I exclude a target that formal cover did not reach?

A condition cannot be excluded merely because a bounded check did not reach it. To exclude a condition in this example, prove by induction that it can never hold. Overly strong assumptions can make a condition appear unreachable. Under the same assumptions, also verify that the required behavior is reachable. Record the proof task, assumptions, tool version, and source hash in the waiver ledger, and expire the waiver when the source changes. See [Classifying unreachable conditions](../examples/local-coverage-unreachable/README.md).

### Q150. Does high stuck-at fault coverage also demonstrate delay fault coverage?

These fault models use different denominators, so report their counts separately. Detecting a transition fault requires two patterns for launch and capture and an at-speed capture to observe the transition fault. Slow capture can miss the same fault. Some faults are detectable as stuck-at faults but cannot be detected as transition faults because the required two-pattern conditions cannot be established. Compare the two sets of results in [Transition fault example](../examples/local-transition-fault/README.md). [Memory repair example](../examples/local-memory-repair/README.md) shows remapping faulty memory locations to spares. [STA example by mode and corner](../examples/local-sta-modes/README.md) covers timing analysis with separate scan and functional modes.

<a id="35-プロセッサの検証"></a>

## 35. Processor verification

### Q151. Do I still need formal checks after instruction-by-instruction comparison with an ISS passes?

They examine different behavior. An ISS comparison checks the execution paths exercised by the supplied instruction sequences. Formal checks on the retirement interface cover all instruction sequences up to the chosen depth. They check each instruction's result, memory accesses, register consistency, and the sequence of PC values. A functional check can miss performance defects that preserve the result, such as a predictor that never learns. [Formal checks at instruction retirement](../examples/local-riscv-formal/README.md) includes a comparison for each existing mutant. All checks in this example are bounded. None establishes an inductive proof.

### Q152. Could a custom ISS and the core share the same misunderstanding?

Yes, that risk exists. For an external reference, [Public riscv-tests programs](../examples/local-riscv-official-tests/README.md) fetches a pinned revision, checks its hash, and runs 40 rv32ui programs on both the core and the local ISS. These programs focus on basic instruction behavior. They do not target exception return addresses or interrupts. The example therefore lists the existing mutants that these tests miss. Execution traces have not been compared against an external ISS such as Spike or Sail.

### Q153. Must I restart verification when I add privileged or debug modes?

Put new features behind new parameters and preserve the default behavior and existing mutant identifiers. Existing examples can then continue to run as regressions. [Privilege mode and PMP example](../examples/local-riscv-priv/README.md) and [Debug example](../examples/local-riscv-debug/README.md) share the core, testbench, and ISS. After each addition, the project checks that the counts from existing examples using the core stay the same. The debug example implements a teaching subset. The implemented subset was checked against the RISC-V Debug Specification 1.0. It has not been connected to an external debugger.

### Q154. What should I verify about a spinlock built with LR/SC?

Use the set of outcomes to check mutual exclusion, meaning that both harts cannot enter the critical section at the same time, and to check that updates are never lost. [LR/SC and AMO example](../examples/local-riscv-atomic/README.md) exhaustively enumerates outcomes in an abstract model and applies representative execution sequences to the RTL. The specification permits SC to fail. Check that it never succeeds incorrectly, without requiring every attempt to succeed. This check does not establish eventual success or forward progress.

### Q155. Are random operands sufficient for floating-point unit verification?

That is insufficient. Errors arise at rounding midpoints, with subnormals or cancellation, at overflow boundaries, and in the handling of signed zero and NaNs. Uniform random inputs rarely exercise these cases. For the 8-bit format, [Floating-point adder example](../examples/local-fp-adder/README.md) uses exhaustive tests and formal checks for every input and rounding mode. For binary32, it compares against a rational-arithmetic model using all combinations of the selected boundary values and additional random inputs. The binary32 checks do not cover every possible input. See [Rename table, free list, and ROB example](../examples/local-rename-rob/README.md) for proofs that look for resource management errors such as leaks and double frees.

<a id="36-テストベンチの技法"></a>

## 36. Testbench techniques

### Q156. Can a C reference model connected via DPI check X behavior?

A two-state simulator cannot preserve this information. X becomes 0 or 1 before the boundary, and the unknown-state information returned by C is also discarded. Use a four-state simulator to check X behavior. [DPI-C example](../examples/local-dpi-model/README.md) runs the same checks through DPI in Verilator and a file interface in Icarus, making the expected difference a regression check on every run. The simulation can pass when the C model and circuit share a mistake. Check the C model itself against an independent Python implementation and published check values.

### Q157. Is register verification complete if every built-in UVM register sequence passes?

There is more to verify. The built-in sequences check reset values and whether values can be written and read back. They do not expose read side effects, address aliases, W1C behavior, or a memory alias that is consistent on both write and read. [Built-in register sequence example](../examples/local-uvm-reg-sequences/README.md) demonstrates specific tests that detect mutants missed by a run using only the built-in sequences. If the backdoor is left unconfigured, the run can report success after checking zero accesses. See [Generating and proving register properties](../examples/local-register-formal/README.md) for a method of proving properties for each field attribute.

### Q158. What matters in a responder testbench, and when should I use lock or grab?

In [Responder agent example](../examples/local-uvm-reactive/README.md), a write updates the memory model only after the driver finishes sending a successful response. A callback selects whether to return an error, so the sequence waits for the driver's result before updating the model. [Hierarchical sequence example](../examples/local-uvm-layering/README.md) uses grab for work such as interrupt handling that needs to move ahead of queued requests. With the pinned version, the observed difference from lock occurs when other lock requests are waiting.

### Q159. If the simulator accepts an assertion, how do I know it actually checks it?

That assumption is unsafe. [Property pattern examples](../examples/local-sva-patterns/README.md) found forms that the pinned Verilator accepted but failed to flag on violation, as well as forms that reported false violations. For each property, use a passing case, a violation, and a vacuous pass. Compare the direct assertion against a version with auxiliary registers. Random trace comparisons also exposed differences that the three fixed tests missed. See [Example of tracking a single data item](../examples/local-formal-data-integrity/README.md) for a proof technique that checks for lost and duplicated data.

### Q160. Does an X-free simulation immediately after reset establish correct initialization? Does a reduced-width counter test cover the full width?

Neither conclusion follows. In [Post-reset value determination example](../examples/local-reset-x-formal/README.md), a simulation that starts from X misses a register whose reset is missing. This happens because `if` and `case` can direct an X into one particular branch. A proof starting from arbitrary initial values exposes this as a counterexample. In [Long-running counter example](../examples/local-long-counter/README.md), the narrower configuration hits every target while missing an upper-bit carry error. A full-width test that loads the counter near the relevant value and an inductive proof both detect it.

<a id="37-通信と信号処理"></a>

## 37. Communications and signal processing

### Q161. Does successful communication between nodes establish protocol correctness?

No. Nodes can communicate when they all share the same error. In [CAN controller example](../examples/local-can/README.md), all nodes in one mutant use the same incorrect CRC and still communicate. Only the check that compares bus bits with an independent bit-level model detects it. Also check error signaling, error counters, and recovery from bus-off against the model. This example does not establish standards conformance or check limiting phase correction to the synchronization jump width (SJW).

### Q162. Does proving decode(encode(x)) = x establish decoder correctness?

No. This property covers only codewords the encoder emits. To check that the decoder rejects codewords the encoder never emits, prove the reverse property or test every possible codeword. [8b/10b encoding example](../examples/local-linecode-8b10b/README.md) proves both directions and tests all 1,024 codewords at both running disparities. About 36% of single-bit errors are initially accepted as another character without a violation and show up later as a disparity violation. [Scrambler and PRBS example](../examples/local-scrambler-prbs/README.md) uses an equivalence proof to compare a parallel implementation that processes several bits per clock with the one-bit implementation.

### Q163. Can a matching readback verify data written with WRAP bursts or narrow transfers?

That check alone cannot establish correctness. Address progression and byte-lane errors can cancel between a write and its readback. [Additional AXI4 features example](../examples/local-axi4-full/README.md) reads the written data using a different transfer shape and checks each beat's address and lanes against a model that derives them independently of the circuit. Random stimulus detects only 13 of the 30 injected errors. Directed scenarios detect the rest.

### Q164. Is a tolerance check enough for an approximate arithmetic unit? Is frequency response enough for a filter?

Neither check is sufficient on its own. Errors that fall inside the tolerance remain invisible. In [CORDIC example](../examples/local-cordic/README.md), a mutant that skips the final iteration passes the tolerance check. Only a bit-exact comparison with the integer model detects it. In [IIR filter example](../examples/local-iir-biquad/README.md), a coefficient error of 1 LSB still passes the frequency-response check. Document the formula that justifies the upper error bound for each tolerance check. Use a bit-exact comparison wherever an exact result is defined. See [CIC decimator example](../examples/local-cic-decimator/README.md) for why the result can remain correct despite integrator overflow.

### Q165. When can I use a binomial confidence interval to assess the bit error rate?

Individual bits are not independent trials in this case. Viterbi decoder errors occur in bursts, so use frames as the unit that can be treated as independent. [Error correction and error-rate example](../examples/local-fec-ber/README.md) defines the trial unit, number of trials, interval, and probability of falsely rejecting a correct circuit in advance, then measures that probability across many seeds. A decoder with the wrong decision depth passes error-free decoding and all patterns with one or two erroneous bits. The error-rate check detects the defect.

<a id="38-アナログミックスドシグナルとspice"></a>

## 38. Analog and mixed-signal verification with SPICE

### Q166. Do digital tests using an analog behavioral model establish that the physical circuit is correct?

No. A behavioral model represents only the effects its author included. In [SAR ADC example](../examples/local-rnm-sar-adc/README.md), a real-number model that omits settling of the capacitive DAC passes even at a fast clock rate. Solving the same inputs with ngspice produces an incorrect code for 63 of 64 inputs. Compare the model with transistor-level analysis. Use equations and sweeps to establish the range of valid clock periods, then record that range.

### Q167. Does exit code 0 from SPICE mean the analysis ran to completion?

The analysis may still be incomplete. In [SPICE regression example](../examples/local-spice-regression/README.md), the pinned ngspice returned zero even when it aborted a transient analysis because the timestep had become too small. Check the final time, messages, vector presence and finiteness, and successful measurements in order. Fail if any required check is missing. On every run, also check that the named corner need not be the worst condition. The slowest rise in this example did not occur at the named `slow` corner.

### Q168. How is a Liberty setup time determined?

Simulate the circuit with different data arrival times, determine whether the data was captured, and use binary search to find the boundary. The measured value depends on what counts as successful capture. In [Liberty and SPICE example](../examples/local-liberty-vs-spice/README.md), a limit of 10% delay degradation gave a setup time of about 3.9 ps. Requiring only that the new value be captured gave about −2.3 ps. Delay increases as the input transition time or load increases. When interpreting STA, check the measurement conditions behind the timing table.

### Q169. Can RTL simulation show a partial reset caused by a brief supply dip?

RTL alone cannot establish this. RTL simulation does not model effects such as a flip-flop's minimum pulse width. [Power-on reset example](../examples/local-por-sequence/README.md) solves the detector circuit with ngspice and checks on the analog side that the shortest reset pulse lasts longer than one clock period. On the digital side, inspect every register directly to check its reset value immediately after the detector output goes low. The analysis still assumes the comparator's reference voltage is valid while the supply is rising.

### Q170. At a higher I2C clock rate, which pull-up resistance and bus capacitance still allow a valid read?

It depends on the rise time constant (pull-up resistance times bus capacitance) and the time between release and sampling. [I2C open-drain example](../examples/local-i2c-open-drain/README.md) solves SDA with ngspice and feeds the threshold-crossing time to the RTL. It checks successful and failed reads at 0.95 and 1.05 times the boundary load. A configuration that samples later reads a load correctly where sampling in the middle produced the wrong value. An excessively strong pull-up can raise the low voltage above the input threshold and cause a read error.

### Q171. Does meeting the SNR specification establish correctness of a delta-sigma ADC?

No. In [Delta-sigma modulator example](../examples/local-sigma-delta/README.md), many modulator errors leave SNR within its limits. Only bit-exact comparison detects them. Conversely, removing one CIC stage from both circuit and model preserves bit-exact agreement while reducing SNR. Check both bit-exact agreement and SNR. Derive the upper and lower SNR limits from the theoretical equation and the envelope of measured results, documenting the margin.

<a id="39-セキュリティと機能安全"></a>

## 39. Security and functional safety

### Q172. Does returning to the initial state through `default` make an FSM robust against invalid state encodings?

No. In [Fault-tolerant FSM example](../examples/local-fsm-hardening/README.md), silently returning an invalid state word to the initial state fails to preserve lockout under a bit flip and allows a privileged state to become reachable. Use state codes separated by a Hamming distance of at least three. Route every invalid codeword to an error state and grant privileges only on an exact match. Use an unconstrained flip mask in the proof to check that a single-bit flip in any state at any clock edge cannot grant privileges. Flips affecting two or more bits are outside the guarantee. Record these cases separately with counterexamples.

### Q173. If production mode blocks key reads, should I still test zeroization?

Yes, it is needed. In [Key information flow example](../examples/local-secret-flow/README.md), a faulty erase leaves a readback copy of the key, yet no production output reveals the error. It is visible only through a development read or an internal check. Comparing the public outputs of two instances whose only difference is their secret values can reveal leakage only where their keys differ. Also check each instance against the model.

### Q174. Does a high fault injection detection rate establish that a safety mechanism is sufficient?

A rate alone is insufficient. The rate depends on the workload and on whether the denominator counts all faults or only faults that had an effect. In [Fault injection campaign example](../examples/local-fault-campaign/README.md), the overall detection rate was 53.0%. At least 80% of the differences occurred in registers outside the comparison, and resynchronization during recovery propagated the error to a healthy core. Some faults raise an alarm and count as detected even though the final value remains wrong. Keep a breakdown by register and a ledger recording why faults were excluded. The value from this example is not ISO 26262 diagnostic coverage.

### Q175. If the circuit and model agree on the cutoff, is a random source health test correct?

No. A circuit and model that share an incorrect cutoff can agree and pass. [Random source health test example](../examples/local-trng-health/README.md) counts alarms from a healthy noise source and compares the count with the acceptance interval derived from the design's false-alarm probability. This statistical check detects the shared error. The example also records that a very low configured false-alarm probability can be unobservable in a practical number of trials.

### Q176. Can random inputs establish that cryptographic processing time is independent of the key and data?

That check alone cannot establish correctness. A data-dependent shortcut may appear only for particular input values. [AES-128 example](../examples/local-aes/README.md) includes a diagnostic on every run showing that random inputs alone miss this defect. Give two instances identical public inputs and different keys and data. Prove for all inputs that their control signals match. Use the same method to check clearing of keys and intermediate state.

### Q177. If the ROM program handles verification results correctly, must hardware still gate execution and access to keys?

Yes. Correct ROM behavior can conceal a defect in the hardware access gates. [Secure boot example](../examples/local-secure-boot/README.md) uses deliberately incorrect ROM behavior to verify that the hardware gates block unauthorized key reads and premature execution of an image, including during interrupt handling. Only the incorrect-ROM cases reveal the defect that enables instruction fetch during verification.

<a id="40-soc再利用試作検証の管理"></a>

## 40. SoCs, reuse, prototyping, and verification management

### Q178. Why check the intent of a passing block test again at SoC level?

Yes, that can happen. In [Reusing test intent example](../examples/local-portable-scenario/README.md), RAM contention and address-mapping errors pass the standalone block tests and are detected only in the SoC. Generate both implementations from one scenario model, and check them against the same expected results under the same scenario ID. This reuses the test intent without rewriting it. This example illustrates Portable Stimulus concepts on a small scale. It does not execute the PSS language.

### Q179. Will a driver that works on a virtual platform also work on RTL?

You can establish agreement on time-independent results. Timing requires additional checks. In [TLM-2.0 and RTL example](../examples/local-tlm-platform/README.md), simultaneous interrupt clear and timer expiry on one edge occur only in RTL. Only RTL reveals the bug that loses the interrupt on that edge. Check wait behavior and durations in RTL as well.

### Q180. Must I adjust every expected cycle count after changing the pipeline depth?

No change is needed. [Latency-independent comparison example](../examples/local-latency-insensitive-compare/README.md) compares the order and contents of the output sequence against an untimed C++ model. Comparing by timestamp produces a mismatch starting at the first result even among the three correct implementations. Counts and sums can agree after reordering, so compare the sequence itself. Check the ready/valid protocol with a separate monitor.

### Q181. How can I turn a defect found on a board into a simulation regression?

Read the on-chip trace and convert it into input that starts at a point where the circuit state is known. In [Trace buffer example](../examples/local-trace-buffer/README.md), the input reconstructed from a field trace reproduces the error at the same position on the old revision and passes on the fixed revision. Replay requires a known state somewhere in the recorded window. Reject a trace if its window is too short to contain one. Some errors remain invisible when only a pass/fail bit is observable. [Synthesizable self-checking testbench example](../examples/local-synth-testbench/README.md) demonstrates the difference. See [Prototyping and post-silicon validation](method/prototyping-and-post-silicon.md) for the procedure.

### Q182. Can passing output comparisons rule out buffer leaks? Is proving a rate bound sufficient?

Neither conclusion follows. A buffer leak can remain invisible at the output until the free pool is exhausted. [Buffer management example](../examples/local-buffer-manager/README.md) checks every clock that each buffer is either free or belongs to exactly one queue, and proves this conservation rule for a four-buffer configuration. In [Token bucket example](../examples/local-rate-limiter/README.md), proving that no interval exceeds the upper limit cannot detect a limiter that admits too little traffic. The upper bound still holds in that faulty implementation.

### Q183. Do 100% coverage and a pass in every job establish verification closure?

No. Some configurations may be absent from the count, defects may remain open, and the same plan may pass on one run and fail on another. [Verification closure trend example](../examples/local-closure-trend/README.md) builds a trend table from a fictional history and independently recounts every figure. See [Verification metrics and closure](method/verification-metrics-and-closure.md) for closure criteria and [Escaped defect analysis template](templates/escape-analysis.md) for reviewing defects found after verification.

<a id="41-割り込みと車載バス"></a>

## 41. Interrupts and automotive buses

### Q184. Does an interrupt line asserting at the expected time establish interrupt controller correctness?

No. Incorrect internal pending state can leave the output looking correct until an interrupt claim many cycles later. Checking only the final value misses a notification that pulses twice when it should pulse once. Compare pending and in-service state every cycle and count pulses. Add directed tests for same-cycle combinations such as an event and clear, or a claim and retrigger. See [Interrupt verification workflow](method/interrupt-verification.md) for the verification procedure and [PLIC-style controller](../examples/local-plic/README.md) for the runnable example.

### Q185. Does hardware verification need to cover the order of 32-bit writes to a 64-bit mtimecmp?

Yes, that can happen. Writing the low half before the high half can temporarily set the compare value below the current time. An interrupt can assert for one cycle even when both the old and final values are in the future. The hardware is behaving as specified, so a hardware-only test may see no error. The RISC-V privileged specification gives a sequence that writes all ones to the low half, then writes the high half, then the final low half. [mtime and mtimecmp example](../examples/local-clint/README.md) runs both sequences and expects an interrupt only for the two-write sequence. For a read, read the high half, then the low half, then the high half again. Retry if the high half changed.

### Q186. Does a valid LIN checksum establish correct header reception?

No. The checksum protects only the response. For the header, check break duration, the sync byte, and the two parity bits of the protected ID separately. A data byte of 0x00 can hold the bus dominant for up to nine bits, so the break threshold must be longer. Checksum type also depends on the ID. Diagnostic frames with IDs 0x3C and 0x3D use the classic checksum. [LIN example](../examples/local-lin/README.md) includes directed tests for the boundary between 10 and 11 dominant bits, parity errors, and an ID belonging to another node. It also checks that reception resumes at the next break after an error.

<a id="42-dramとメモリサブシステム"></a>

## 42. DRAM and memory subsystems

### Q187. Is an expected command sequence the wrong way to verify a DRAM controller?

It works for a circuit that handles one request at a time in a fixed order. The [DRAM command control example](../examples/local-dram/README.md) has this form. For a circuit that looks ahead or reorders, more than one command sequence satisfies the specification. If one of them becomes the expectation, each change of the scheduler changes the expectation too, and the reference model tends to become a copy of the RTL. Judge three things separately: the rules for spacing and state, the data that is read, and progress within a deadline. The [start-up, mode register and burst example](../examples/local-dram-burst/README.md) runs checks of this form.

### Q188. If every written value reads back correctly, is the address map correct?

Not necessarily. If writes and reads use the same wrong map, the values still read back correctly. A self-test of the [start-up, mode register and burst example](../examples/local-dram-burst/README.md) swaps two bank bits and shows that the circuit passes every scenario when only the data is compared. Compare the bank, row and column of each command with the map in the specification, or write the device memory directly and read it through the bus. Formal verification can also show that the map is one to one.

### Q189. Does verification IP for the DRAM take over the verification of the controller?

No. Verification IP checks the rules as the device sees them. Your own address map, the priority between ports, the performance targets, the start-up software and the connections inside the chip need checks of their own. When you bring the IP in, compare its limits with the table in the specification, break each rule that it claims to check, and confirm that it reports each one. Also confirm that its reports count toward the verdict of the environment. See [Bring in external verification IP](method/dram-verification.md#6-bring-in-external-verification-ip).
