# Deriving verification scenarios from a digital LSI specification

[日本語](spec-to-verification-method.ja.md)

This guide adapts [Extracting requirements from the IEEE 1800-2023 PDF and verifying them with tests](../case-study-ieee1800/requirements-to-tests-method.md) to digital LSI product specifications, IP specifications, register maps, and protocol specifications.
It brings together established semiconductor verification practices into a workflow for deriving tests from a specification. It also draws on practical experience applying the original method to a standards test suite, including full requirements extraction, matching, new test development, independent verification, and measurement.
This repository adds product-development checks and rules for measurement and evaluation. [Provenance and revision history](../../PROVENANCE.md) records the sources and identifies material added here.

If you are writing the specification, start with [Writing an LSI specification](lsi-specification-writing.md) and [Fill-in template](../templates/lsi-specification.md). Document design intent, binding requirements, assumptions, the section structure, boundaries, competing operations, and observation times before extracting requirements with this guide. Before implementing the design, also consult [Synthesizable RTL guidelines](synthesizable-rtl-guidelines.md).

Scope of this procedure

- **Target** covers verification of logical functionality. This includes pre-silicon RTL verification and functional aspects of post-silicon validation. It also includes response latency in cycles and timeouts under specified loads and configurations.
- **Out of scope** includes electrical characteristics such as AC/DC behavior, setup and hold timing, and quantitative voltage or power measurements. Use STA, characterization, and automated test equipment for those measurements. ATPG patterns for production test are generated from netlist fault models. They are outside the requirements coverage measured by this workflow. Product teams should track these activities separately under Section 14.

## 1. Principles

- **Derive expected results from the specification before running the test.** Copying the result of the RTL or simulator into the expected output would defeat the comparison. Use a reference model built from the specification or calculate the expected value directly from the specification.
- **Write requirements in observable terms.** Give every requirement an observation point that can establish whether it holds, such as a port, register, interrupt, transaction, or assertion on an internal signal.
- **Use checks that can detect an implementation fault as evidence.** For each check, identify the observation that would change if the behavior were implemented incorrectly and state how it would change.
- **Assign independent reviewers.** A verifier other than the author reviews how each test maps to its requirement, checking for errors and omissions. Enter only approved mappings in the register. Reject uncertain mappings.
- **Record the revision covered by each piece of evidence.** For each passing result, retain the requirement revision, design and verification inputs, configuration, tool versions, and run conditions. Use only evidence whose conditions can be traced and match the configuration being evaluated (Section 9.6).
- **Keep the original specification text in its source document.** Restate requirements in the register and tests in your own words, citing the specification revision and paragraph. For confidential specifications, first establish the permitted AI environment and scope of use.
- **Prioritize accurate counts, even if a previously reported figure must change.** Withdraw incorrect mappings and record the reason.

## 2. How the original procedure maps to this workflow

| Original procedure (IEEE 1800-2023) | Generalized procedure |
| --- | --- |
| Standard in PDF and source blocks | Specification revision and paragraph IDs, including figures, tables, timing diagrams, and register tables |
| Requirements register (`behaviors.json`) | Requirements register in JSON, YAML, or a requirements management tool |
| `kind` classifications for legal, illegal, and boundary cases | Functionality, illegal inputs, boundaries, reset and initialization, configurations, timing, and performance |
| Test references to standard sections using `:lrm:` | Requirement IDs attached to tests, checkers, and coverage items |
| Expected output files | Reference models, scoreboards, and assertions |
| Cross-check between Icarus 13.0 and Verilator 5.052 (`:oracle:`) | Cross-check results against reference models, multiple simulators, formal verification, and FPGA prototypes |
| Generated tests for header constants and reserved words | Tests generated from register maps, opcode tables, pin multiplexing tables, and error code tables |
| Interpretation pending | Issue reports for specification ambiguities and contradictions. Ask the author for clarification |
| Input and runner hashes | Test inputs, RTL revision, tool versions, and seed |
| Provisional design coverage and execution-confirmed coverage | Requirements coverage, including mapping and pass rates. Break results down by configuration, criticality, and type |

## 3. Workflow overview

```mermaid
flowchart TD
  accTitle: Verification stages and paths for rework
  accDescr: Import the specification, extract its requirements, resolve ambiguities, map existing assets or create new ones, then use independent review before integration.
  S["Specification"] --> A["A. Import revision, paragraph IDs, and hash"]
  A --> B["B. Extract requirements, observation points, and pass criteria"]
  B -- "Unclear or contradictory" --> C["C. Record a specification issue"]
  C --> O["Ask the specification author"]
  O -- "Record the rationale and extract again" --> B
  B -- "Requirement with an agreed interpretation" --> D["D. Match against existing assets"]
  B -- "Develop a new asset" --> E["E. Create verification patterns"]
  D --> F["F. Have an independent verifier review fault detection"]
  E --> F
  F -- "Revise the mapping" --> D
  F -- "Revise stimulus or checks" --> E
  F -- "Approved mapping" --> G["G. Integrate, run regressions, and measure results"]
  G -- "Unmet goals or impact of a change" --> B
```

| Stage | Main records to retain | Criteria for moving on |
| --- | --- | --- |
| A. Import | Specification revision, paragraph and figure/table IDs, and hash | The documents and scope to review are fixed |
| B. Extract | Requirement ID, assumptions, observation points, and pass criteria | Review against the source for omissions and duplication |
| C. Manage ambiguity | Issue, rationale for resolution, and applicable revision | Resolve open requirements before approving a mapping |
| D. Match | Map the stimulus and check locations in existing assets to the requirements | Inspect the implementation of the test and checker; a name or citation alone is insufficient |
| E. Create | Stimulus, expected results, checkers, and coverage goals | Demonstrate that the test distinguishes correct and faulty implementations |
| F. Verify independently | Independent review results, acceptance decisions, and revisions of the inputs reviewed | An independent verifier checks the rationale and fault detection |
| G. Integrate, run regressions, and measure results | Run ID, results, coverage, unmet goals, and residual risks | Check each mandatory item against valid evidence |

<a id="4-準備"></a>

## 4. Preparation

### 4.1 Inputs

| Input | Treatment |
| --- | --- |
| Product and IP specifications | Pin the revision and its change history. Assign stable paragraph IDs |
| Register map | Prefer the machine-readable source, such as IP-XACT, SystemRDL, or a spreadsheet. It is less prone to misreading than a table extracted from a PDF |
| Protocol specification (standard or internal) | Pin the revision. Distinguish conformance requirements from optional features |
| Timing diagrams and state diagrams | Give each figure an ID and link it to a textual description of the relevant behavior |
| Errata and design decision records | Treat these as sources alongside the specification |
| RTL, testbench, and existing tests, assertions, and coverage | These are the assets to match. Pin the commit |

### 4.2 Tools

- Use at least two independent sources of verification, such as a reference model in C, Python, or SystemC, multiple simulators, or formal tools.
- Provide a checker for the requirements register and proposed mappings. Like [Matching kit](../../tools/matching_kit/README.md) in the original workflow, it should automatically verify that requirement IDs, observation points, and evidence actually exist.
- Store regression results with the RTL commit, test input hashes, tool versions, and seeds.

### 4.3 Requirements register format

Include at least the following fields in each requirement row. See Appendix A for an example.

| Item | Description |
| --- | --- |
| `id` / `revision` | Stable ID and requirement revision. Increment the revision when pass criteria change. For splits or merges, retain links to the old IDs |
| `source` | Specification name, revision, section, and paragraph or figure/table ID |
| `kind` | Function, illegal input, boundary, reset and initialization, configuration, timing, or performance |
| `priority` | Development priority. Track any safety classification in a separate field. A safety class should not be converted into a numerical weight |
| `behavior` / `acceptance` | Requirement and observable pass criteria |
| `observation_point` | What to observe and where |
| `configuration` | Applicable configuration, parameters, and product variants |
| `issue` | Open ambiguities, which must be resolved before a mapping is approved |
| `checks` | Mapped verification assets and evidence. An empty field means there is no mapping |

<a id="44-検証計画と完了条件"></a>

### 4.4 Verification plan and completion criteria

Before creating tests, agree on specification and design revisions, required configurations and modes, verification method for each requirement, owners, and who approves the results. Define the targets and exclusion rules for requirement mapping and pass rates, code coverage, and functional coverage. Passing many low-priority requirements cannot compensate for an unmet mandatory requirement.

For closure, show execution of mandatory inputs and scenarios, checker verdicts, and evidence of a pass in the required configurations. Record open defects, specification issues, and unexecuted items separately from approved exceptions. Link these records to the product development decisions in Section 14. Use [Sign-off record template](../templates/signoff-record.md) to start recording decisions at the beginning of the project.

As well as selecting verification methods, review the plan for gaps in static checks, reset and X propagation, CDC/RDC, transfers, error handling and recovery, performance, low power, security, implementation, and integration. Use [Verification scope review by domain](verification-gap-review.md) and [Scope record](../templates/verification-scope.md) to record applicability, exclusions, unresolved scope, owners, required stages, and evidence for each mandatory configuration.

When reducing the verification workload, identify whether you are removing values, combinations, configurations, tests, seeds, or states. Follow [Reduction workflow](verification-reduction.md) to justify representative cases, record checks and proofs supporting the omissions, and identify residual scope. A budget cutoff or prioritization decision leaves any unverified mandatory goals open.

## 5. Stage A — Import the specification

1. Pin the specification revision and record the file hash.
2. Assign stable IDs to sections, paragraphs, figures, and tables. Record the hash of each paragraph. Keep the original text in the specification.
3. Classify every paragraph as a requirement, explanation, example, reference, or heading. Link each requirement paragraph to its requirement rows and link those rows back to the paragraph. These two-way links allow automatic detection of unclassified paragraphs and requirements without a source. Review against the source to catch wrong classifications or requirements omitted when only part of a paragraph was extracted.
4. After a specification change, start with added, deleted, or changed paragraph hashes. Follow incoming and outgoing references, shared definitions, figures and tables, and register aliases to assess the impact. Recheck a requirement with unchanged wording if a definition it relies on changed. Record which requirements, checks, expected results, configurations, and evidence need reevaluation. Remove superseded approvals and passing evidence from the current totals.

What to check for each kind of specification

- **Register map**. Create a requirement row for each field, covering its offset, width, reset value, access type, and reserved-bit behavior. Extract from the machine-readable source and raise an issue for discrepancies with the PDF.
- **Protocol specifications**. Separate transaction types, handshake rules, ordering rules, error responses, and timeouts. Distinguish optional features (“may”) from mandatory behavior (“shall”).
- **Internal IP specifications**. Distinguish descriptions of the internal microarchitecture from requirements for externally observable behavior. Exclude internal implementation descriptions from functional requirements, or track them separately as targets for internal assertions.

<a id="6-段階b要求の抽出"></a>

## 6. Stage B — Extract requirements

### 6.1 Granularity

Each register row describes one requirement, including its preconditions, the triggering event, and observable pass criteria. Separate requirements whose pass/fail outcomes can be evaluated independently. Keep each condition together with the outcome it governs.

### 6.2 Writing requirements

These rules draw on the review of the original requirements register.

- **Express the requirement in observable terms.** For example, if writes to a reserved bit must be ignored and reads must return zero, check both the zero readback after a write and the absence of changes to other fields. Derive the expected value and response for reserved bits from the specification.
- **Put valid and illegal behavior in separate rows.** Split “X is accepted and Y receives an error response” into two rows.
- **State the range of behaviors the specification permits.** Examples include permitted latency ranges, flexible response ordering, and arbitration policies. Require a single expected value only where the specification fixes that value.
- **Make configuration and implementation assumptions explicit in the pass criteria.** Examples include “for a FIFO configured with depth N” and “when a maximum burst length is configured.”
- **Distinguish usage rules for software or the system from behavior the device must implement.** For instance, “software must wait for initialization to complete before writing” specifies a software obligation.
- **Avoid duplicate requirements with the same meaning.** If several sections specify the same requirement, use a single row and cite all relevant sources.
- **Include the requirements for reset and initialization.** Cover reset values, outputs during reset, and the first operation after reset release.
- **Capture interactions between features as requirements.** Identify shared state and resources, priorities, simultaneous operations, ordering, interruption, and recovery. Link relevant component requirements to their sources. If the specification leaves combined behavior undefined, open a specification issue (Section 9.8).

### 6.3 Derive verification items from one specification paragraph

The [Worked interrupt controller example](spec-to-test-items-walkthrough.md) shows how to clarify a short specification and turn six source-linked requirements into a conditions table and eight verification items. It identifies 16 normal-operation combinations as well as reset, mask changes, and back-to-back operations. Each is tied to stimulus, expected results, observation times, checkers, and coverage goals. The example also distinguishes what the 12 existing SVA covers establish from what needs additional measurement. Copy [Worksheet](../templates/spec-to-test-items.md) and apply it to your own specification.

[Automatically matching verification items with run evidence](verification-plan-automation.md) shows how to check the mappings and revisions once the verification items have been implemented. Link each source, item, configuration, comparison, checker, and goal to original run evidence. Reject missing mappings, missing runs, and stale revisions. An independent reviewer assesses whether requirements were extracted correctly and whether each mapping is meaningful.

## 7. Stage C — Manage ambiguity

- Open an issue for contradictory statements, unspecified cases, or conflicts between diagrams and text. Mark each affected requirement row with `issue`. Keep the row open for mapping until the issue is resolved.
- Use one of the following sources to justify a resolution.
  - An answer from the specification author
  - A documented design decision
  - Decisive evidence within the specification, such as a machine-readable register definition, grammar rule, or table
- Keep an issue open when its proposed resolution rests on guesswork.
- Once the issue is resolved, rewrite the requirement to express the agreed interpretation and record the rationale. Track whether a specification revision or erratum incorporates the resolution.
- For internal specifications, establish a route to the author and a process for carrying the answer into a revision or erratum. Record the revision and the scope covered by the answer. Confirm applicability before extending a verbal answer to related requirements. The issue register can also help assess specification quality.

<a id="8-段階d既存の検証資産との照合"></a>

## 8. Stage D — Match existing verification assets

### 8.1 Assets to match

Map requirements to existing tests, checkers and scoreboards, assertions, functional coverage items, and formal properties.

### 8.2 Matching criteria

1. Read the requirement's `behavior` and `acceptance` and the corresponding specification paragraphs, figures, and tables.
2. Inspect the stimulus, checker comparisons, assertion expressions, and coverage definitions in each asset.
3. Register the mapping only when all the following hold.
   - The asset actually triggers and observes every condition in the requirement.
   - An implementation that violates the requirement changes the outcome of a comparison, assertion, or other pass/fail check. The reviewer can explain which check catches which fault.
4. The following are insufficient evidence.
   - A test name or description alone
   - Signal activity alone
   - Assertions that are tautologies or pass vacuously because their antecedents never hold
   - A comparison exercised only with inputs that make it true
   - Checking counts without verifying the identity of the items counted
   - A comparison that relies on an ordering the specification leaves open
5. When an asset covers only some conditions, register an AND set if several assets together cover every condition. Otherwise defer the mapping and record why.
6. Identify both the stimulus location (test or sequence) and the check location (checker comparison, assertion name, or coverage item) in the evidence using stable text or identifiers.

Functional coverage and `cover` show that the required event was observed. A hit alone cannot establish that the response was correct. Associate each hit with a checker or assertion and inspect both results. Collect coverage from transfers and states the monitor observed, rather than transfers the driver intended to send (see the UVM references in Appendix C).

### 8.3 Experience from the original case study

In the original workflow, review accepted mappings to existing tests for approximately 6–15% of previously unmapped requirements. The main reason is that no existing test exercises the required conditions.
Time-box the initial search for matches in existing tests and plan new verification patterns for the remaining requirements.

## 9. Stage E — Design verification patterns

### 9.1 Selecting a method

| Type of requirement | Method |
| --- | --- |
| Values enumerated in tables, such as register reset values and access types, opcodes, error codes, and pin multiplexing | Generate tests for every entry (Section 9.4) |
| Behavior triggered by a particular sequence, such as initialization, a command sequence, or error recovery | Directed tests |
| Behavior with many possible combinations, such as data widths, bursts, and concurrent transactions | Use constrained-random stimulus and functional coverage linked to requirement IDs |
| Invariants such as handshake rules, mutual exclusion, and FIFO overflow prevention | Use SVA assertions. Where possible, prove them formally |
| Responses to illegal inputs, such as invalid addresses, protocol violations, or writes of reserved values | Use directed tests with checkers for the response |
| Timing, including cycle counts and timeouts | Use checkers and assertions that allow the specified range |
| Reset and initialization, X propagation to outputs, faults, and recovery | Use directed and random tests targeting active states, four-state or X-propagation checks where needed, and explicit verdicts for fault injection and recovery (Section 9.13) |
| Clock, reset, and power domain boundaries | Analyze CDC/RDC and power structures. Verify functional behavior during shutdown, release, and recovery. Use power-aware models where needed (Section 9.13) |
| Bandwidth, latency, arbitration, and forward progress | Control the load and define the measurement interval. Use formal verification to check progress where needed (Sections 9.12–9.13) |

### 9.2 Reference models

- Develop the reference model from the specification, independently of the RTL. Assign different authors to the reference model and RTL.
- Review the reference model itself. Trace its behavior to specification paragraphs.
- Use transaction-level abstraction when the requirement does not need cycle accuracy.
- Before treating agreement between reference implementations or simulators as corroboration, check whether they share a frontend, library, or source model. Agreement on shared components does not supply independent evidence about those components. In the original case study, two additional simulators shared a frontend and produced the same errors, including incorrect operator precedence.

### 9.3 Checkers and expected results

- Accept the latency ranges and ordering flexibility allowed by the specification.
- Define how to handle X (an unknown logic value), behavior during reset, and configuration differences. Use a four-state-capable method for requirements concerning four-state behavior. A two-state simulation alone is insufficient. Distinguish an unknown logic value from behavior the specification leaves unspecified.
- At end of test, check the number of comparisons actually performed, outstanding requests, and unmatched scoreboard entries. Treat disabled checkers, early termination, and timeouts as incomplete or failing runs, as appropriate.
- Write the expected results before running the simulation. If the results disagree, recheck the specification and expectations first. If the RTL is wrong, record a defect. Change an expected result only when the specification justifies it.

For illegal inputs, check the device behavior required by the specification, such as returning an error, ignoring the input, or recovering. If the specification prohibits an input without defining the outcome, do not invent an expected error response. Record avoidance of that input as an assumption on the system. The original case study checked compile-time diagnostics. Device tests require separate checks of run-time responses.

### 9.4 Generate tests for tabular specifications

This generalizes the method used to check header constants and reserved words in the original case study.

- Construct the generator's reference model from the specification tables, using the machine-readable source where available. Check consistency between tables in the generator. For example, ensure field widths sum to register width, offsets do not overlap, and additions across revisions reconcile with the overall total.
- For registers, cover the following properties.
  - Reset values
  - Write and readback behavior for each access type (RW, RO, WO, W1C, W1S, RC)
  - Handling of reserved bits
  - Response to accesses at undefined addresses
  - Byte enables
- Also generate illegal cases, such as writes to read-only fields and accesses outside the valid address range. Derive the expected error response, ignored access, or interrupt from the specification.
- Have the generator determine expected results and the location of error responses automatically. Make corrections in the source or generator, keeping generated outputs reproducible.
- If the RTL and checker use the same register definition, agreement between them will miss errors in the common source. Have an independent reviewer check the source against the specification. Test side effects, concurrent accesses, and reset conflicts separately from table values.

<a id="95-構成とバリアント"></a>

### 9.5 Configurations and variants

- Map requirements to mandatory configurations and modes. Run regressions for each configuration. When using a representative configuration, record why its verdict applies to the others and who approved the substitution.
- Retain all requirements in the register. For each configuration, mark applicability as applicable, out of scope, or unresolved. Document the rationale and approval for exclusions and report the number removed from each configuration's denominator. Keep unimplemented, unmapped, unexecuted, and unresolved requirements in the denominator unless there is an approved basis for exclusion.
- A product-level requirement passes only when all mandatory configurations to which it applies satisfy the criteria. For example, if FIFO depths 4 and 16 are mandatory, a pass at depth 4 covers only that configuration. Reevaluate the denominator and completion decision when adding a configuration.

### 9.6 Reproducibility

Link each run ID to the requirement revision, specification, RTL and testbench versions, input hashes, top module, parameters, macros, reference model, checker, constraints, runner, and tool and library versions. For simulation, record the seed, command, time and resource limits, and reason for termination. Save each seed as a separate run with its conditions clearly identified.

For a formal run, record the property, assumptions, initial state and reset, abstraction, proof boundary, search depth, engine, and result. A bounded search with no counterexample differs from an unbounded proof over all reachable states under the assumptions. Reaching `cover` supplies a witness. Check whether overly restrictive assumptions exclude required events. `unknown`, timeouts, and errors are incomplete results (see the SBY references in Appendix C).

<a id="97-uvmでの実装"></a>

### 9.7 UVM implementation

In UVM (Universal Verification Methodology), map requirement stimulus to tests and sequences, observations to monitors, correctness checks to scoreboards and assertions, and reachability to functional coverage. Executing a sequence or hitting a bin alone cannot establish that a requirement passed.

Use RAL for registers. Distinguish accesses over the bus, register model prediction, and comparison with actual data. Include UVM library and VIP versions, configuration, factory overrides, and checker enable settings in the run evidence.

See [Connecting requirements to verification assets in UVM](uvm-verification.md) for architecture, requirement ID mapping, RAL, a UART example, test termination, and regression pass criteria. The UART records and product-level application in the text illustrate proposed workflows. [APB and RAL](../../examples/local-uvm/README.md), [Child environments and top-level RAL](../../examples/local-uvm-hierarchy/README.md), and [Multiple clocks and independent resets](../../examples/local-uvm-multiclock/README.md) provide runnable examples. Each README records what was verified. The current matching kit requires a separately built UVM environment and a separate process to import its results.

When migrating an existing environment, follow [Step-by-step migration guide](uvm-migration-guide.md) to map the original requirements, tests, reference models, checks, and coverage. Running both old and new environments successfully is an initial check. Verify that the migration preserves mandatory conditions and fault detection, and record differences and gaps in [Migration plan](../templates/uvm-migration-plan.md).

### 9.8 Feature interactions and cross coverage

Tabulate dependencies and identify required interactions arising from shared state or resources, control or data dependencies, and interruptions caused by reset or power changes. Passing individual tests for features A and B leaves concurrent operation and conflicts to be checked separately.

For each interaction, specify the starting state, actual acceptance conditions, order, timing differences or overlap, expected state, data and notifications, and recovery conditions. Tie coverage of the cross and checking of the result to the same scenario. Target critical boundaries directly and test combinations of three or more features where needed. Pairwise coverage and instantaneous covergroup crosses leave ordering, interruption, and higher-order interactions to be tested.

Model related domains in terms of factors, levels, and constraints. Select ordinary pairwise crosses, higher-order crosses for priority areas, and temporal relationships. Derive the required interaction strength from the specification and risks, while retaining all existing mandatory goals. Map the observations and checks in existing tests, then add stimulus for unmet goals. Report planned coverage, observed hits, and checked pass rates separately.

[Verifying feature interactions with cross coverage](feature-interaction-verification.md) explains how to identify interactions, choose a model and interaction strength, reuse tests, observe timing, and assess completion. It includes 12 goals for an event coincident with W1C. Record the model, evidence, and measured cost in [Cross-coverage model and results record](../templates/interaction-coverage-plan.md).

When there are too many conditions to exercise, follow [Worked example of selecting cross-coverage conditions](cross-test-selection-walkthrough.md). First preserve mandatory higher-order interactions, timing relationships, and retained tests. Then choose representative ordinary cases and add tests to close observed gaps. Record omitted legal combinations and the residual risks.

### 9.9 Constrained-random verification

Randomized verification explores values, ordering, timing, and load within the legal input and operation conditions defined by the specification. Distinguish specification constraints from search policies that favor particular states. Review constraints to make sure they still permit hard-to-generate legal inputs. Check what the DUT actually accepts and whether the result is compared. Count more than successful stimulus generation.

Build a regression plan that records the test, scenario, configuration, seed, and constraint revision. Preserve the environment and stimulus needed to reproduce a failure. Use coverage gaps to revise constraints, weights, and scenarios. Add directed tests for important boundaries and rare conflicts. The number of seeds and prolonged execution without a failure do not establish closure by themselves.

[Planning, running and closing constrained-random verification](constrained-random-verification.md) covers constraint layers, generation failures, seeds and reproducibility, regression operation, shrinking failures, and a nine-run interrupt verification plan.

### 9.10 SVA assertions and cover properties

Express the requirement in terms of its sampling clock, antecedent, expected consequent and deadline, and disabling conditions such as reset. Use assertions to check correctness. Cover the antecedent and required completion paths to verify that the intended conditions were exercised. Manage assumptions as environment obligations. Keep DUT guarantees in the properties being checked.

Review sampling and NBA updates, vacuous passes, reset interruptions, insufficient history, unfinished attempts at the end of a test, and tool support and enable settings. Record simulation with no assertion violations, bounded formal checks, unbounded proofs, and cover hits separately, with their scope and meaning.

[Verification with SVA assertions and cover properties](sva-verification.md) provides assert and cover checker examples, integration with UVM, cross coverage and random tests, and completion criteria.

Turn a visual pass/fail decision into an assertion by specifying the requirement and observation time, then retain it in regression. [Moving checks into continuous regression](assertion-based-regression.md) covers recording the original visual criterion, checking correct behavior, violations, unreached conditions and disabled checks, and reporting results through exit codes and JUnit.

### 9.11 Functional coverage with covergroups

Functional coverage records whether tests reached conditions derived from the specification. Code coverage records execution of implementation elements such as lines and branches. Scoreboards and assertions check results and properties. Link these complementary results.

Turn the requirements and feature list into observation goals for operations, states, values and boundaries, transitions, responses, faults and recovery, and configurations. Connect coverpoints, bins, and crosses to requirement IDs and checkers. Review in both directions to verify that each requirement has a goal and that the model has no omissions.

Collect data from the same accepted and completed case so a coverage hit can be linked to its check result. Check cross coverage in addition to individual coverpoint coverage, even if each coverpoint reaches 100%. Report type and instance coverage separately. Track bin granularity, exclusions, required hit counts, weights, and merging so that changes to the denominator or meaning are visible.

[Organizing functional coverage with covergroups](functional-coverage.md) covers functional model design, the role of SVA cover, a collector classifying 16 basic-operation goals, aggregation, and closure criteria.

[DRAM, SHA-256, and switch examples](../../examples/local-functional-coverage/README.md) generates a native covergroup database with Verilator and checks the bin set, total hits, expected hits per bin, and functional comparison results. It also checks that insufficient stimulus and disabled sampling are rejected. When aggregating `COVER` in the Icarus examples, likewise specify sampling conditions, mandatory goals, and how to detect missing hits.

### 9.12 Formal verification

Classify requirements as safety properties, bounded responses, liveness properties, or reachability goals. Define the configuration, clocks, initial states, and proof method. Document the source of each environment assumption and the component responsible for satisfying it. Review assumptions and run covers under the same assumptions to ensure required conflicts or faults remain reachable. Plan how to check block-level assumptions after SoC integration.

State which properties the abstraction preserves and where it applies. Track dependencies among assumptions, guarantees, and auxiliary invariants in decomposed proofs. Report bounded checks with no counterexample, unbounded proofs, cover hits, candidate counterexamples from induction, unknown results, and timeouts separately. An equivalence result establishes agreement with the reference implementation. Specification conformance of that reference requires separate evidence.

[Planning formal verification, proving properties and assessing closure](formal-verification.md) covers assumptions and initial states, modeling and abstraction, assume–guarantee reasoning, counterexample analysis, an interrupt proof, and closure criteria.

### 9.13 Turn verification gaps into tests

Alongside normal operation, check initialization, interruption and recovery, transfer contents and ordering, stalls, saturation and progress, faults and privilege violations, and clock and power boundaries. For each domain, use the specification to define stimulus, initial state, acceptance and completion, observation points, checkers, deadlines, and thresholds. Assign checks to static analysis, simulation, formal methods, or measurement.

Review functional goals alongside uncovered code. Classify gaps as missing stimulus, model omissions, RTL issues, justified exclusions, or unreachable behavior. Check that exclusions do not obscure required error handling or protection paths. Carry these checks into configuration and connectivity review, equivalence after software or implementation changes, and integration testing.

[Finding gaps in a verification plan and turning them into tests](verification-gap-review.md) provides domain-specific tests and pass criteria, with proposed additional interrupt tests. Use [Verification scope template](../templates/verification-scope.md) to trace scope to requirements, plans, and evidence. Follow Section 14 for product-specific analyses and sign-off stages.

See [Code coverage workflow](code-coverage.md) for differences among metrics, missing measurements versus unreached cases, denominators before and after exclusions, merging passing coverage databases, and using functional comparisons in closure. [Command execution circuit example](../../examples/local-code-coverage/README.md) demonstrates measurement, additional tests, merging, and source annotation.

### 9.14 Reducing the verification workload

Partition inputs into equivalence classes and boundary values. Combine t-way testing for dependent factors with exhaustive combinations in critical areas. Justify why symmetry or representative configurations preserve the property. Check connections, asymmetric behavior, and boundaries separately. Confirm that reductions preserve ordering, history, and load as well as event values.

Select a smaller regression or seed set by tracing its ability to exercise requirements, goals, checkers, known bugs, and mutants. Use a targeted regression for a change and broader regressions periodically and before sign-off. For formal abstractions and representative faults or mutants, retain the mapping to the original targets and the scope of the proof.

[Reducing verification combinations, configurations and runs](verification-reduction.md) gives examples, applicability criteria, and ways to verify and document a reduction. Retain the register of mandatory configurations and requirements. An item omitted by reduction still needs evidence before it can pass.

<a id="10-段階f独立した検証"></a>

## 10. Stage F — Independent verification

- **Review the test pattern**. Have the reviewer derive the expected output and checker criteria independently from the specification and compare them with the proposed test. Check that the stimulus is legal, the result is deterministic where required, and the assumed configuration is correct. A pattern with expected results that cannot be derived from the specification is defective.
- **Review the mapping**. Accept a mapping only when the stimulus exercises every condition and the checks distinguish a faulty implementation. Reject a mapping if the evidence is inconclusive.
- **Review the formal result**. Check that the property expresses the requirement, the assumptions retain legal behavior, and the initial states, abstractions, proof decomposition, and dependencies are justified and current. Distinguish reachable counterexamples from candidates produced by induction or abstraction. A bounded search with no counterexample and a cover hit both have narrower meanings than an unbounded proof.
- **Mutation testing with deliberate implementation faults**. First establish that the original design passes. Then introduce one incorrect RTL operator, constant, or condition at a time and check whether the intended checker or assertion detects it. Distinguish undetected mutants, justified equivalent mutants, inapplicable cases, compilation failures, timeouts, and execution errors. Investigate stimulus, reachability, assumptions, and weak checks before classifying an undetected mutant as equivalent. Report the population counted and the count in each category alongside the detection rate. Keep mutation testing separate from fault injection that evaluates detection and recovery by a safety mechanism. Each needs its own purpose, denominator, and pass criteria. [Mutation testing](mutation-verification.md) describes the full procedure.
- **Large batches of generated proposals**. Batch approval may be based on comparison with independently extracted values, for example a machine-readable register map and a separate reading of the PDF table.
- **Check for the same issue across accepted items**. When a reviewer finds a class of defect, inspect all previously accepted items for the same problem. In the original workflow, three tests rejected for a declaration error prompted a broader review. The same error appeared in one previously accepted test and seven existing tests.

In that study, independent review found defects in 30 of 624 new tests (about 5%) and rejected 166 of 2,215 proposed mappings (about 7%).
Only four defective tests had an incorrect expected value itself. Most defects concerned expectations for unspecified values, illegal stimulus, where a violation was detected, or incorrect metadata.
Ask reviewers to check these issues in addition to independently recalculating expected results.

The RTL mutation detection rate measures how well the verification assets detect bugs. It cannot be substituted directly for ATPG fault coverage under physical fault models or for diagnostic coverage of a safety mechanism.

The following checklist reflects missed checks and checker weaknesses found in the original case study.

| Verification gap or flaw | Corrective action |
| --- | --- |
| A comparison masks errors by discarding type or width information, such as truncation or ignoring signedness | Compare full-width values and detect out-of-range results |
| The stimulus exercises only one side of a condition, such as true only, increasing values only, or one direction | Add a contrasting case |
| The check compares counts without identifying which items were observed | Match the identity and value of each item |
| An undefined name or value silently resolves to a default, allowing a check to pass | Check that the name or value is defined |
| A test relies on unspecified behavior such as ordering, implementation-dependent widths, or naming conventions | Accept the specified range or leave the unspecified behavior unobserved |
| A negative test accepts any rejection without matching the diagnostic location and reason to the intended violation | Match both diagnostic location and reason. Ignore rejections from unrelated errors when counting evidence |
| A negative case unintentionally introduces a second violation | Introduce one violation and verify that removing it leaves a legal input |
| A test annotation, comment, or marker itself violates the specification | Check where the specification allows annotations |
| An implicit language or specification default makes the stimulus illegal, for example declaration types, reset values, or reserved fields | Specify the intended behavior explicitly |
| Metadata about four-state dependencies, nondeterminism, or configuration is inaccurate and leads to the wrong runtime or checking method | Check metadata against actual behavior automatically |
| An assertion passes vacuously because its antecedent never holds | Use coverage to confirm the antecedent occurred |
| A test depends on undefined or implementation-specific behavior | Defer the mapping |
| The check overlooks structures such as unions, guards, or overlapping registers | Add a check that observes the structure directly |

## 11. Stage G — Integrate, run regressions, and measure

1. Remove defective patterns and patterns without a verdict.
2. Integrate accepted mappings into the register. Retain the requirement revision, asset version, observation point, and review decision. Link run evidence to the full inputs listed in Section 9.6.
3. Run regressions and save results by revision. Keep partial-run results separate from full-run totals. An AND set passes only when every member passes in the same run.
   Set per-pattern memory and time limits in regression. A deliberately invalid pattern can cause a verification tool to exhaust resources and stop the entire regression. In the original case study, a simulator recursed indefinitely on one illegal design, exhausted the host's 16 GB of memory, and halted that night's regression.
4. Measure and report the following.

| Metric | Meaning |
| --- | --- |
| Requirements mapping rate | For each configuration, the fraction of applicable requirements mapped to verification assets that check all their conditions (design-side measure) |
| Requirements pass rate | Within the same applicable requirements, the fraction with valid passing evidence under all required run conditions (execution-side measure) |
| Hit and pass rates for feature interactions | Using all approved mandatory goals as the denominator, report the number of interactions observed in the same scenario and the number whose result also passed its check |
| Random regression progress | For each plan revision, scenario, and configuration, report planned, passed, failed, unexecuted, and inconclusive cases along with counts of generated, accepted, and compared inputs |
| SVA evaluation, coverage, and proof status | For each requirement, configuration, and binding, report assertion failures, coverage of antecedents and completion paths, aborted and unfinished attempts, assumptions, and proof scope |
| Functional coverage from covergroups | For each feature, requirement, configuration, and instance, report hits on required bins and crosses, coverage from cases that passed their checkers, required hit counts, gaps, and exclusions |
| Formal verification completion | For each requirement and configuration, distinguish unbounded proofs, bounded-only results, counterexamples, unexecuted checks, and inconclusive results. Attach assumptions, proof boundaries, proof dependencies, and required cover results |
| Status by verification domain | For each domain, configuration, and stage, report unresolved applicability, mandatory checks, unmet goals, failures, missing runs, inconclusive results, static findings, and exceptions |
| Code coverage gaps | By metric, hierarchy, and configuration, report numerator and denominator, reasons for gaps, additional tests, RTL changes, exclusion rationale, and original run IDs |
| Performance and forward progress results | Include configuration, load, clock, measurement interval, and thresholds. Report throughput and latency of completed operations, wait times by requester, and outstanding counts |
| Breakdown by criticality | Requirements mapping and pass rates by safety classification and criticality |
| Open issues | Number of ambiguities and days to resolution |
| Mutation detection rate | The fraction of evaluated, non-equivalent mutants detected. Also give the fraction detected across the entire target population, including incomplete cases, with counts and reasons for equivalent, inapplicable, invalid, and incomplete cases ([Classification and reporting](mutation-verification.md#5-aggregate-detection-rates-and-incomplete-results)) |

- Derive denominators from the fixed requirements register and the applicability matrix in Section 9.5. Report actual numerators and denominators together with counts of exclusions and unresolved applicability. Display a zero denominator as “no applicable items.” Exclude unmapped, failed, unexecuted, inconclusive, stale, and interpretation-pending results from the success count. An approved exception leaves the unmet requirement's pass status unchanged.
- When all requirements have equal weight, large numbers of rows generated from a table can disproportionately affect the overall percentage. Also give the breakdown by configuration, criticality, and type. If using weighted metrics as supplemental information, fix the weights and their rationale and keep unmet mandatory requirements visible. Keep safety classifications distinct rather than summing them as numeric weights.
- Requirements coverage complements code and functional coverage. Use all three together when reviewing sign-off.
- For feature crosses, show actual counts and gaps for each required goal and configuration from Section 9.8. An interaction requirement passes only when every mandatory goal has valid passing evidence. Keep reachability-only hits and approved exclusions or unreachability findings out of the pass count.
- Generate traceability matrices required by applicable standards or contracts from the bidirectional mapping between requirements and verification. A traceability matrix alone cannot establish compliance.

### 11.1 Continuous regression

Plan short per-change runs, main-branch integration, periodic exploration across configurations, and mandatory sign-off regressions. Pin the inputs and planned cases in a manifest. Reconcile distributed results, unstarted or missing cases, and reruns against the plan for that same regression campaign. In addition to CI status, inspect checker verdicts, comparison counts, coverage, incomplete cases, and evidence.

Dedicated verification management tools such as Cadence vManager or Verisium Manager can work alongside GitHub Actions or GitLab CI. Choose which handles verification management and which schedules, runs, and presents jobs. Estimate the cost of contracts, EDA licenses, compute, storage, and engineering effort to implement and operate verdict and coverage management.

[Planning and running continuous regression and managing the results](continuous-regression.md) covers staged operation, distribution, resource control, reporting failures to CI, reproduction and reruns, coverage, and long-term evidence. Preserve original failures and partial results. A passing result from a different revision or regression belongs in its own record.

### Dependencies to reassess after a change

When a requirement, configuration, or verification asset changes, follow its mappings to reevaluate the validity of the evidence.

```mermaid
flowchart TD
  accTitle: Dependencies to reassess after a change
  accDescr: When a requirement, configuration, or verification asset changes, follow its mappings to reevaluate the validity of the evidence.
  C["Changes to specification, RTL, configuration, or verification environment"] --> I["Identify affected requirements and assumptions"]
  I --> T["Review stimulus, comparisons, and coverage"] --> R["Rerun required verification on the target revision"]
  I --> O["Identify affected evidence from earlier revisions"]
  R --> E["Reassess closure using consistent revisions and configurations"]
  O --> E
```

A new revision requires evidence beyond the previous run's pass indicator. When reusing unaffected evidence, document why it remains applicable.


<a id="12-並列化とaiの使い方"></a>

## 12. Parallel work and AI assistance

Use AI to assist the engineering work that turns specifications into verification assets. Define the input specification revision, scope, and expected deliverable first. Trace proposals to requirement IDs, sources, verification assets, and run evidence.

| Task | Proposals AI can help prepare | What to check in review and execution |
| --- | --- | --- |
| Extract requirements and match them to existing tests | Candidate conditions, expected results, observation points, and mappings to existing stimulus and checks | Alignment with the source, applicable configurations, omissions and duplicates, and whether the asset can actually check the requirement |
| Create tests, reference models, and assertions | Proposed stimulus, expected values, and timing checks for boundaries, simultaneous operations, and errors | Specification basis for expected values, acceptance and observation times, reset and termination behavior, and fault detection |
| Analyze coverage gaps and failures | Possible causes, additional stimulus, and candidate fixes | Compare against input, logs, waveforms, and coverage from the same revision. Reproduce and rerun the case. |
| Organize results | Proposed summaries of verification status by requirement, unmet goals, exceptions, and residual risks | Reconcile planned and completed runs, configuration and input revisions, and traceability to original evidence |

Assign different people to creation and review. The reviewer should directly inspect the specification and verification assets. Even with multiple AI systems, independently derive expectations from the specification and run tests that detect deliberate faults and disabled measurements. Agreement between proposals alone is insufficient. Human owners and approvers review the rationale and evidence, decide which proposals to accept and which risks to carry, and record the verification closure decision.

### Try a small example

Start with [Reviewing AI-generated verification proposals](ai-verification-review.md) and [Request and decision template](../templates/ai-verification-request.md). [An exercise with saved flawed proposals](../../examples/local-ai-review/README.md) exercises missing requirements, incorrect `$past`, an unreachable antecedent, and correlated DUT and expected-value errors without an external API. [Failure analysis exercise](../../examples/local-failure-triage/README.md) distinguishes RTL and reference-model faults causing the same comparison error by checking each against an independently derived result from the specification.

Use [Synchronous FIFO specification](../../examples/local-fifo/README.md#1-fifo-specification) to practice asking AI for conditions, expected results, observation points, and stimulus for empty, full, simultaneous requests, and reset. Have a different reviewer check the proposal against the specification and compare it with [Existing verification environment](../../examples/local-fifo/README.md#2-scoreboard-and-coverage). In the run results, check data value and order comparisons, mandatory goals by configuration, and detection of implementation faults.

For assertion proposals, continue with [Migrating from visual checks to automated verdicts](assertion-based-regression.md) and [Interrupt SVA example](../../examples/local-sva/README.md). Alongside the prompts and proposals, record what was accepted or revised, its specification basis, the review outcome, and the run ID.

### Parallel work in the case study

The original workflow assigned separate AI agents to create and review assets, working on several ranges in parallel.

- Divide the specification into consecutive ranges of roughly a few hundred requirements, keeping each section intact.
- For each range, pair a creator responsible for matching and pattern development with a reviewer. Reviewers should directly inspect the specification and verification assets as well as the creator's explanation.
- Keep proposed mappings, decisions, and lists of new patterns in append-only files. This allows interrupted work to resume.
- In the original case study, a creator–reviewer pair used about 500,000–650,000 tokens, and an individual reviewer used about 150,000–400,000. One review-only pass over 13 ranges used approximately 5.6 million tokens, or about 430,000 per range. Start with a small number of ranges, since parallel execution concentrates usage into a shorter time.
- For confidential specifications, confirm the approved AI environment in advance, including internal hosting, data retention, and training policies.

## 13. Introducing the workflow

1. **Pilot**. Run the complete workflow on one IP block. A small IP block with a register block and one bus interface is a suitable starting point. Extract requirements, match existing assets, generate tests, review independently, then measure results.
2. **Evaluation**. Check the following measures.
   - Missed requirements and whether paragraph classification detected them
   - Acceptance rate for proposed mappings
   - Number of defects and specification issues found by new patterns
   - Mutation detection rate and breakdown of undetected and incomplete cases
   - Human effort and AI workload
3. **Rollout**. Standardize the register format, checklists, and generators, then extend the workflow to other IP.
4. **Feedback into the specification**. Use issue reports and the list of unobservable requirements to improve specification writing.

<a id="14-実際の半導体設計で併せて必要な項目"></a>

## 14. Additional checks for semiconductor product development

This section brings together design, verification, and manufacturing checks needed in product development beyond the original case study. Requirements coverage alone cannot establish readiness for tape-out or volume production. Determine applicability for each product. Record the rationale and approver for every exclusion.

For each item, record the decision stage, target configuration, mode and corner, targets and acceptance criteria, input data revision, results, open issues and approved exceptions, owner, and approver. Record tool completion and satisfaction of the acceptance criteria separately. A waiver documents an authorized person's acceptance of the impact and residual risk of an unmet criterion. Keep it distinct from a technical pass.

Use [Verification scope review by domain](verification-gap-review.md) to plan tests and handoffs between functional verification and specialized analyses. Trace even items owned by another team from [Scope record](../templates/verification-scope.md) to the associated sign-off item.

### 14.1 Product requirements and architecture

- Specify use cases, operating modes, external interfaces, boot and initialization, interrupts, debug, and error handling.
- Define targets and measurement conditions for process, voltage, temperature, frequency, throughput, latency, power consumption, area, and cost.
- Catalog product variants, parameters, feature enables, and post-manufacturing configuration. Identify applicable requirements and verification scope for each.
- For external IP, review the revision, configuration, integration requirements, known issues, verified scope, and license. Reassess block-level verification evidence in the context of SoC integration.
- Trace the specification, architecture, microarchitecture, and verification plan to each other. Record design decisions and their rationale.

<a id="142-クロックリセット非同期境界"></a>

### 14.2 Clocks, resets, and asynchronous boundaries

See [Asynchronous verification: CDC, RDC, reconvergence and asynchronous FIFOs](asynchronous-verification.md) for a mapping from domain-specific checks to existing examples.

- Inventory clock sources, dividers and multipliers, gating, frequency switching, clock stops, and generated clocks.
- Define reset types, synchronous or asynchronous behavior, polarity, release sequence, minimum width, warm and partial resets, and I/O behavior during reset.
- Perform structural checks for clock domain crossings (CDC) and reset domain crossings (RDC). Review each synchronizer, handshake, FIFO, and other crossing mechanism.
- Check data stability, reconvergence, glitches, and the interaction between reset release and clock stopping. Structural checks still require functional verification of the crossing protocol.
- Use dynamic CDC or metastability-effect injection to vary observation latency after synchronization and check tolerance to relative delays and reconvergence. For a model with delays such as −1, 0, or +1 destination cycles from nominal, choose the allowable range based on capture conditions, causality, and the synchronization scheme. Record the distinct scope of clock jitter, changing the number of synchronizer stages per run, and per-transition injection. Assess physical MTBF separately ([Detailed procedure](verification-gap-review.md#42-randomizing-synchronization-latency-and-injecting-metastability-effects)).
- Ordinary RTL simulation cannot measure physical metastability resolution or failure probability. Evaluate synchronizer structure, placement, constraints, and MTBF using cell or device characteristics. Combine this with protocol verification (see the CDC references in Appendix C).
- Also check clock and reset controller faults, software-controlled switching, and interactions with interrupts.

<a id="143-低電力設計と電源"></a>

### 14.3 Low-power design and power integrity

- Define power and voltage domains, power states and transitions, and power-up and shutdown sequencing.
- Check control and placement of isolation cells, retention elements, level shifters, and power switches against both power intent and implementation.
- Verify loss of power, partial shutdown, retention and restoration, outputs during power-up, and software-initiated transitions.
- Estimate dynamic and static power by operating mode and PVT condition, and track deviations from targets.
- Evaluate IR drop, supply noise, electromigration (EM), inrush current, and thermal distribution. These checks require dedicated analyses in addition to functional simulation.

<a id="144-タイミング設計と制約"></a>

### 14.4 Timing design and constraints

- Maintain constraints such as I/O delays, clocks, generated clocks, and clock relationships in SDC or an equivalent format alongside the design.
- Choose the operating modes, PVT corners, and RC corners required by the product and foundry. Run STA for setup and hold, recovery and removal, minimum pulse width, clock gating, and other applicable checks. Document the rationale for every omitted combination.
- Check for unconstrained paths, missing constraint coverage, and the startpoints and endpoints of exceptions. Require design justification and independent review for false and multicycle paths. Check the functional correctness of transfers removed from timing analysis using CDC analysis or functional verification.
- Include crosstalk, signal integrity, on-chip variation, and clock uncertainty in analyses appropriate to the target process.
- Compare constraints and analysis conditions at RTL, after synthesis, and after place and route. Reverify affected areas after a timing ECO.

<a id="145-dft量産テスト"></a>

### 14.5 DFT and production testing

Use [DFT verification workflow](dft-verification.md) and the [LBIST](../../examples/local-lbist/README.md), [Scan and ATPG](../../examples/local-scan-atpg/README.md), [MBIST](../../examples/local-mbist/README.md), and [JTAG](../../examples/local-jtag-tap/README.md) examples to derive digital verification conditions.

- Design test modes, test access, shared pins, and clock and reset control to coexist with normal operation.
- Check post-scan connectivity, test constraints, ATPG fault coverage, and the classification of undetected faults. Select fault models such as stuck-at or transition according to product requirements.
- Retain the fault model, total fault count, classifications such as detected, undetected, or untestable, and the calculation formula. If coverage rises after changing constraints or fault exclusions, document the reason and approval.
- Check memory BIST, repair where needed, logic BIST, boundary scan, and test compression.
- Recheck functional equivalence, timing, and low-power structures before and after DFT insertion.
- Consider ATE pin availability, speed, memory, power supply accuracy, and test time. Verify pattern conversion and operation on silicon.
- For wafer test, final test, and burn-in where required, define measurements, guard bands, acceptance limits, bin definitions, and the yield analysis method.

<a id="146-論理実装物理設計製造適合性"></a>

### 14.6 Logic implementation, physical design, and manufacturability

- During synthesis, check for unintended latches, multiple drivers, disconnected signals, and unintended removal by optimization.
- Verify equivalence across the RTL, synthesized netlist, and routed netlist. Repeat the check after adding low-power elements or DFT.
- Iterate the floorplan, congestion, clock tree, timing, power, and area until the design meets its targets.
- Complete LVS, DRC, antenna, density, and other physical checks with the flows and decks required for the target process.
- Evaluate signal and power electromigration, ESD, latch-up, and reliability across voltage and temperature.
- Check DFM, lithography, manufacturing variation, and yield impacts against foundry requirements.
- Pin revisions of design data, standard cells, memory, IP, PDK, tools, and scripts. Link the final netlist and release data such as GDSII to the same revision.

<a id="147-アナログミックスドシグナルioパッケージ"></a>

### 14.7 Analog, mixed-signal, I/O, and package verification

- Specify and verify characteristics relevant to each analog circuit, including PVT, mismatch, noise, linearity, and startup time.
- At digital interfaces, check voltage levels, conversion accuracy, timing, power states, and model applicability.
- Check pads, ESD protection, pull-ups and pull-downs, drive strength, slew rate, Schmitt triggers, and input voltage tolerance.
- Evaluate pinout, package, bonding, board escape routing, simultaneous switching noise, and power and ground configuration together with the chip design.
- For high-speed I/O, evaluate the channel, jitter, equalization, and signal and power integrity as needed.

<a id="148-機能安全セキュリティ"></a>

### 14.8 Functional safety and security

- For applicable products, plan hazard analysis, safety goals, safety mechanisms, diagnostic coverage, fault reaction time, and independent monitoring. Align the resulting work products with applicable standards.
- Consider permanent, transient, common-cause, and latent faults, and faults in the safety mechanisms themselves.
- Identify assets and threats. Check secure boot, keys and secrets, debug access, test modes, privilege separation, and tamper detection.
- Distinguish manufacturing, development, and deployed lifecycle states. Check key provisioning and revocation, update and rollback policies, and leakage and access restrictions at scan and debug interfaces.
- Use fault injection and invalid inputs to verify that safety and security mechanisms work. Record residual risks accepted through waivers.

<a id="149-ソフトウェアシステム統合ポストシリコン"></a>

### 14.9 Software and system integration and post-silicon validation

- Align the revisions of register specifications, headers, drivers, firmware, and diagnostic software with the RTL.
- In a system environment, check boot, exceptions, interrupts, DMA, low-power transitions, debug, and real software workloads.
- Assess performance, bandwidth, and latency under contention and backpressure. Use emulation or an FPGA prototype where needed.
- For silicon measurements, record sample, process lot, voltage, temperature, and frequency. Track characterization, shmoo plots, errata, and reproduction procedures.
- Trace post-silicon issues to the specification, RTL, or verification environment and feed them back into regression and the requirements register.
- Feed production failure analysis, RMAs, yield, and field failures back into design and test.

<a id="1410-サインオフと変更管理"></a>

### 14.10 Sign-off and change control

Collect functional, timing, physical, DFT, reliability, and other results in a single sign-off register, distinguishing the decision stage for each. For results available only on silicon, check evaluation plans and readiness before tape-out. Judge the measured results at the appropriate later stage.

| Decision stage | Main checks |
| --- | --- |
| Tape-out decision | Functional verification of the final design, equivalence, CDC/RDC, STA, power and physical verification, DFT, and applicable reliability analyses. Plans and readiness for silicon evaluation and ATE bring-up |
| Completion of first-silicon evaluation | Bring-up, functional and characterization measurements, correlation with pre-silicon results, defects and errata, and validation of ATE patterns and test limits |
| Production and shipment decision | Product qualification and reliability evaluation, production test validity, yield, and approval of open defects and shipping conditions |

Define mandatory items at each stage for each product. At minimum, verify the following conditions before making the decision for that stage.

1. Each item has passed or has a waiver acceptable at that stage. Exclusions have approved justifications and are distinguished from pending decisions or future work.
2. Each result is tied to the applicable RTL, constraints, netlist, layout, IP, PDK, and tool revisions, or to the silicon unit, lot, and evaluation conditions for that stage.
3. The stated conclusion covers only the configurations and corners actually evaluated.
4. Required functional regressions, equivalence, STA, physical verification, and DFT checks were rerun after the final change.
5. Open specification and design issues and manufacturing constraints are explicitly listed as residual risks.

For each waiver, record the requirement, configuration, corner, revision, rationale, impact, alternative measures, residual risk, approver, and expiration date or invalidation condition. Seek renewed approval when the design or applicable conditions change. An approval requires documented evidence. Use [Template](../templates/signoff-record.md) to record these decisions.

For change control, trace the diff to affected requirements, checks, constraints, configurations, and physical data. Record required reruns and the rationale for reusing other results. Hold approval of affected items until all required checks are available for the final revision.

Requirements coverage, code coverage, fault coverage, STA, DRC/LVS, and related metrics each address different risks. Review them together at sign-off. Reaching 100% on one metric leaves the other checks in force.

## 15. Limitations

- Functional verification alone cannot establish electrical characteristics, guaranteed performance at operating frequency, power consumption, or analog behavior. Alongside cycle-level verification, perform the specialized design, analysis, and evaluation activities listed in Section 14.
- State-space explosion can prevent formal verification from completing on large designs. Consider the abstraction and decomposition techniques in Section 9.12. Document the unproven scope and alternative verification. Constrained-random testing and coverage provide supplemental evidence while the unbounded proof remains open.
- An erroneous reference model can miss an error shared by the RTL. Review the reference model independently and trace it to the specification.
- Human approval is required after AI review. Record the responsible reviewer and method in the register and report.
- A requirements mapping rate of 100% cannot establish that all specified behavior has been covered. Assess feature interactions using the goals defined in Section 9.8 together with functional coverage and formal verification. Review the interaction table and specification for omissions in the goals themselves.

## Appendix A — Example records

Requirement row in YAML

```yaml
id: UART-REG-LCR-WLS-RESET
revision: 1
source: {spec: UART IP Spec, version: "2.3", section: "5.4.2", paragraph: "P0412"}
kind: reset
priority: medium
behavior: After reset, LCR.WLS (word length select) reads 2'b11 (8 data bits).
acceptance: After reset deassertion, the first completed APB read of LCR, before any LCR write, returns WLS = 2'b11.
observation_point: APB read data of LCR
configuration: [uart-apb-base, uart-apb-lowpower]
issue: null
checks: []
```

Each configuration ID refers to an applicability matrix that fixes parameters, modes, and assumptions. This example requires a pass for both configurations. Reset values for other fields are checked under their respective requirements.

Proposed mapping in JSON, based on the original `propose.py add` record format

The following illustrates a proposed generalized record. The current matching kit assumes IEEE 1800 requirement IDs, sections, and test layout. The UART record needs adaptation before it can be used with that kit.

```json
{"requirement_id": "UART-REG-LCR-WLS-RESET",
 "requirement_revision": 1,
 "configurations": ["uart-apb-base", "uart-apb-lowpower"],
 "test": "tb/tests/reg_reset_values_test.sv",
 "observation": "At the first completed APB read after reset release and before any write to LCR, the scoreboard checks that WLS=2'b11.",
 "rationale": "If a faulty implementation resets WLS to 2'b00, the comparison fails with REG_RESET_MISMATCH.",
 "evidence": [{"file": "tb/tests/reg_reset_values_test.sv", "contains": "read_reg(LCR, data);"},
              {"file": "tb/env/reg_scoreboard.sv", "contains": "REG_RESET_MISMATCH"}]}
```

<a id="付録b元の手順で使った道具との対応"></a>

## Appendix B — Tools from the original procedure

| Original tool | Role in the generalized workflow |
| --- | --- |
| `tools/requirement_source.py` | Read specification paragraphs with IDs and hashes |
| `coverage/requirement-audit.json` | Classify all paragraphs and map them bidirectionally to requirements |
| `tools/matching_kit/propose.py` | Accept and check proposed mappings immediately, checking cited requirement IDs, observation points, evidence, and existing holds |
| `tools/matching_kit/merge.py` | Integrate only accepted mappings into the register |
| `tools/matching_kit/runsim.py` | Run against multiple simulators or reference models and report agreement |
| `generators/` | Generate tests from tabular specifications |
| `tools/behavior_coverage.py` | Check the register, measure results, retain baselines for detecting regressions, and track history |

## Appendix C — Primary sources consulted

The following sources explain the verification methods used in this guide. The completion criteria and record formats in this guide are proposed working practices informed by these sources. Use the approved product-specific flow and requirements of applicable standards for actual sign-off.

- [Accellera UVM 1.2 User's Guide](https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf): 1.1.4, 1.1.9, 4.9〜4.10. The source describes scoreboard comparisons, monitor observations, and the roles of checking and functional coverage.
- See [Accellera UVM distribution information](https://www.accellera.org/downloads/standards/uvm) and [Official IEEE 1800.2 reference implementation](https://github.com/accellera-official/uvm-core/blob/main/README.md) for revisions and compatibility between the standard and implementation. The detailed guide linked in Section 9.7 also cites the official RAL and phase implementation.
- [NIST combinatorial testing](https://csrc.nist.gov/projects/automated-combinatorial-testing-for-software) and [Testing event sequences](https://csrc.nist.gov/Projects/automated-combinatorial-testing-for-software/combinatorial-methods-in-testing/event-sequence-testing) informed the selection of value combinations and timing- and order-dependent goals in Section 9.8.
- [YosysHQ SBY configuration format](https://yosyshq.readthedocs.io/projects/sby/en/stable/reference.html) and [Formal verification syntax](https://yosyshq.readthedocs.io/projects/sby/en/stable/verilog.html) explain the distinction between `bmc`, `prove`, `cover`, assumptions, and search depth.
- [AMD Vivado synchronizer MTBF analysis](https://docs.amd.com/r/en-US/ug835-vivado-tcl-commands/report_synchronizer_mtbf) provides an example of evaluating synchronizers using device characteristics. It applies to FPGAs. ASIC evaluation needs conditions appropriate to the target cells and process.
- [OpenLane implementation and sign-off flow](https://openlane2.readthedocs.io/en/latest/getting_started/newcomers/index.html#signoff-steps) explains the role of physical and timing verification before manufacturing. Product sign-off includes additional checks beyond this source's scope.
