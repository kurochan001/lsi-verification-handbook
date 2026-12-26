# LSI verification glossary

[日本語](glossary.ja.md)

This glossary groups the terms used in the handbook and its runnable examples by verification task. The references in each section show where a term applies, what to record and how it appears in code. For practical questions, consult [FAQ](faq.md). Start at [README](../README.md) for the rest of the handbook.

Design coverage, execution-confirmed coverage and AND sets have specific definitions in this repository and its case study. A similarly named metric in a tool may use a different denominator or aggregation rule.

The Japanese edition uses familiar Japanese forms of verification terms such as checker, monitor and scoreboard. Its term column also includes English names so readers can look them up in either language. Language keywords such as `covergroup` and `assert property`, API names and code identifiers retain their original spelling.

When reading a new example, also consult [Static checks and warning management](#12-static-checks-and-warning-management), [Failure analysis](#13-failure-analysis) and [AI-assisted verification](#14-ai-assisted-verification). For terminology on subsystem reuse and multiple clock domains in UVM, see [UVM](#4-uvm-and-the-verification-environment) and [Clocks and resets](#8-clocks-resets-and-cdc).

## Where each term fits in the verification workflow

Map each requirement to stimulus, observations, verdicts and coverage. Decide whether to close verification using evidence from matching versions and configurations.

```mermaid
flowchart TD
  accTitle: Where each term fits in the verification workflow
  accDescr: Map each requirement to stimulus, observations, verdicts and coverage. Decide whether to close verification using evidence from matching versions and configurations.
  R["Requirement: what must hold"] --> S["Stimulus: create the required conditions"] --> M["Monitor: observe actual acceptance and completion"]
  M --> C["Checker: compare with the expected results"]
  M --> V["Coverage: observe the required conditions"]
  C --> E["Evidence: version, configuration and run results"]
  V --> E
  E --> D["Closure: review gaps, exceptions and residual risks"]
```

Hitting a coverage target and passing its checker are two different observations. The tables below explain what each term means and when to use it.

## Contents

- [Fundamentals](#1-fundamentals)
- [Requirements, matching and evidence](#2-requirements-matching-and-evidence)
- [Coverage and closure](#3-coverage-and-closure)
- [UVM and the verification environment](#4-uvm-and-the-verification-environment)
- [Randomized verification](#5-randomized-verification)
- [SVA and observation timing](#6-sva-and-observation-timing)
- [Formal verification](#7-formal-verification)
- [Clocks, resets and CDC](#8-clocks-resets-and-cdc)
- [Detection capability and test reduction](#9-detection-capability-and-test-reduction)
- [Continuous regression](#10-continuous-regression)
- [Verification for implementation and manufacturing](#11-verification-for-implementation-and-manufacturing)
- [Static checks and warning management](#12-static-checks-and-warning-management)
- [Failure analysis](#13-failure-analysis)
- [AI-assisted verification](#14-ai-assisted-verification)
- [Image processing and line buffers](#15-image-processing-and-line-buffers)
- [Networks and packets](#16-networks-and-packets)
- [Aerospace and high-reliability systems](#17-aerospace-and-high-reliability-systems)
- [Robotics and motion control](#18-robotics-and-motion-control)
- [VCI, SoCLib and SystemC](#19-vci-soclib-and-systemc)
- [C++ reference models and SPICE co-simulation](#20-c-reference-models-and-spice-co-simulation)
- [Automotive systems](#21-automotive-systems)
- [External DV environments](#22-external-dv-environments)
- [Processors](#23-processors)
- [Line coding and signal processing](#24-line-coding-and-signal-processing)
- [Security and functional safety](#25-security-and-functional-safety)
- [Reuse, prototyping and verification management](#26-reuse-prototyping-and-verification-management)
- [DRAM and memory subsystems](#27-dram-and-memory-subsystems)
- [Terminology references](#terminology-references)

<a id="1-基本用語"></a>

## 1. Fundamentals

| Term | Meaning and use in this handbook |
| --- | --- |
| LSI (large-scale integration) | A semiconductor device that integrates many circuits. This handbook focuses on verification of digital logic. |
| RTL (register-transfer level) | A circuit description in terms of register updates and the operations and transfers between registers. |
| FF (flip-flop) | A sequential element that stores a value, typically at a clock edge. The number of physical synchronizer stages and an observation delay inserted by a testbench are separate quantities. |
| DUT (design under test) | The design being verified. Define its boundary, for example an IP block, subsystem or entire SoC. |
| Testbench (TB) | An environment that drives the DUT, observes its behavior, checks results and records evidence. |
| IP (intellectual property) | A reusable design asset. Examples here include UARTs, FIFOs and register blocks. |
| SoC (system on chip) | A chip that integrates IP blocks, processors and other components. Its connections, configuration and software require checks beyond those performed on each IP block. |
| VIP (verification IP) | A reusable component that drives, monitors or checks a bus or protocol. Record the features, version and configuration used. |
| BFM (bus functional model) | A model that converts bus operations into signal-level activity. It can be called by a UVM driver or a procedural testbench. |
| Top module / configuration | The top module is the starting point for elaboration or execution. A configuration fixes its parameters, defines, modes and connections. Establish results separately for each top and configuration. |
| Elaboration | Resolving parameters and generate constructs to determine the static module and interface hierarchy and its connections. UVM class construction in `build_phase` is a separate step. Successful elaboration alone does not establish behavioral correctness. |
| IRQ / PEND / W1C | IRQ denotes an interrupt request and PEND the pending state in these examples. Writing a 1 to a W1C bit clears that bit. The individual specification defines what takes priority if an event arrives on the same edge. |
| FIFO (first in, first out) | Storage or a transfer structure that returns items in insertion order. Check empty and full conditions, simultaneous reads and writes, and pointer wraparound. |
| Ready/valid handshake | Valid indicates that data is available and ready indicates that the receiver can accept it. A transfer occurs on the specified edge when both are asserted. Count accepted transfers separately from cycles with valid asserted. |
| Backpressure | Flow control that lets a receiver delay acceptance. Check the protocol's rules for holding valid and keeping data stable during a stall. |
| Latency / throughput | Latency is the delay between a defined start and completion. Throughput is the amount transferred or the number of completions per unit time. Hardware cycles from acceptance to response and simulator wall-clock runtime measure different things. |
| Beat / burst / ID / tag | A beat is one transfer, a burst groups related transfers, and an ID or tag associates a response with its request. Check the last beat, ordering within an ID, and the rules for reuse and cancellation. |
| FSM (finite-state machine) | A model whose current state and inputs determine its next state and outputs. Check which states are reachable and also check the transitions and outputs. |
| CSR / UART / APB | A control and status register, a universal asynchronous receiver/transmitter and the Advanced Peripheral Bus, respectively. One example accesses UART registers over APB. |

See [General verification procedure](method/spec-to-verification-method.md) and [Interrupt example](../examples/local-irq-cdc/README.md).

<a id="2-要求照合証跡"></a>

## 2. Requirements, matching and evidence

| Term | Meaning and what to check |
| --- | --- |
| Requirement / requirement ID | A requirement specifies an observable condition and result. Give each requirement a stable ID. A single specification clause can contain several requirements. |
| Design intent / rationale | Design intent records the problem to solve or property to preserve. The rationale records the reasons for a decision, its alternatives and assumptions. Link both to the relevant requirements and state acceptance criteria explicitly. [Writing a specification](method/lsi-specification-writing.md#2-distinguish-design-intent-requirements-and-assumptions) |
| Normative requirements / informative text | Normative text defines the conditions and results the implementation must satisfy. Informative text provides background and examples. Label figures and waveforms accordingly and resolve contradictions with the specification owner. |
| Environmental assumptions | A condition required of external inputs, ordering, frequencies or other environmental behavior. Identify who must satisfy it, who checks it and which guarantees apply if it is violated. |
| Implementation constraints | A restriction on implementation, such as the permissible cell, memory or circuit structure. Record why the restriction is needed, which configurations it applies to and how it will be checked. Identify incidental details of the current implementation separately. |
| Verification item / test case | A verification item specifies the conditions, expected results and observations used to check a requirement. A test case supplies concrete inputs and steps. One requirement may need several items, and one test case can exercise several items. |
| Specification issue / change impact analysis | A specification issue records ambiguity, a contradiction or an open decision. Impact analysis traces a change through requirements, expected results, stimulus, checkers, targets, configurations and evidence. Resolve the intended behavior with the specification owner. |
| Observation point | The value and time at which a requirement is checked, such as request acceptance, a state update or a response. Logging that stimulus was sent only establishes what the testbench drove. |
| Pass criterion | Define in advance what to compare and what constitutes a pass, including values, ordering, deadlines and behavior during reset or cancellation. |
| Traceability | The ability to follow the links in both directions among the source specification, requirements, configuration, stimulus, checkers, targets and run evidence. |
| Match / proposed match | A match identifies the stimulus, observation and verdict in an existing test that check a particular requirement condition. A proposed match awaits review. |
| Conjunctive evidence (AND set) | A group of tests that collectively covers one requirement. Here all members must pass in the same run. In the case study's `check_groups`, members within a group are ANDed and alternative groups are ORed. |
| Independent verification | A verifier other than the author examines the specification, stimulus, expected results and observations for mistakes and gaps. Running the same test with another tool is a separate check. |
| Evidence | Records that show what ran, which inputs, versions and configuration it used, and how the verdict was reached. Link logs, waveforms, comparison results and proof results to the run ID. |
| Hash / snapshot at approval | A hash identifies a particular input. An approval snapshot records hashes of the proposal, test inputs and related requirements at review time. The content itself requires a separate review. |

See [Matching and independent verification](method/spec-to-verification-method.md), [Matching kit](../tools/matching_kit/README.md) and [Case study measurement rules](case-study-ieee1800/coverage-rules.md).

<a id="3-カバレッジと完了判断"></a>

## 3. Coverage and closure

| Term | Meaning and important distinctions |
| --- | --- |
| Requirements coverage | The mapping and pass status of a fixed set of requirements, assessed for each required configuration. Test counts and bin counts have different denominators. |
| Design coverage | In the case study, the number of registered behaviors mapped to tests with reviewed observation points, divided by the number of registered behaviors. RTL code coverage and execution-confirmed coverage are measured separately. |
| Execution-confirmed coverage | In the case study, the number of registered behaviors with passing evidence for the current inputs and runner, divided by the number of registered behaviors. A union of results across environments cannot be reported as a single tool's conformance rate. |
| Provisional / confirmed value | The case study distinguishes a count based on registered rows from a count whose interpretation, duplicates and denominator have been reviewed and approved. Finishing the document review alone does not fix the denominator. |
| Functional coverage | Measures whether the features, states, values, transitions or combinations in a specification-based plan were exercised. State the requirement mapping, sampling point, configuration and denominator. Use checkers to determine correctness. |
| Code coverage | A family of implementation metrics covering lines, branches, conditions, toggles and FSMs. Check how the selected tool and configuration define each metric. Assess compliance with the specification separately. |
| Function coverage | An implementation metric such as whether each function was called. Check the tool's unit and scope. Functional coverage instead tracks specified features. |
| Line / branch coverage | Line coverage records execution of statements or basic blocks. Branch coverage records the alternatives taken for constructs such as if and case. Use the generated coverage points to establish the denominator because source lines and counters need not correspond one-to-one. |
| Condition and expression coverage / MC/DC | Condition and expression metrics measure values of logic conditions or the contribution of individual terms. MC/DC establishes that each condition independently affects the decision. Check what a tool measures before using expression coverage as MC/DC evidence. |
| Toggle coverage | Measures changes on signal bits. Check which directions count, how initialization and reset are treated, and which bits are excluded. Use separate comparisons to check transfers and arithmetic. |
| FSM state / transition coverage | Measures the states and the transitions reached in an extracted FSM. Check the extraction scope and how the tool handles reset, self-transitions and default paths. |
| Covergroup / coverpoint / bin / cross | A covergroup organizes samples. A coverpoint observes an expression, bins classify values or transitions, and a cross records combinations across coverpoints. Each coverpoint can reach 100% while combinations in the cross remain unhit. |
| Hit count | The number of samples assigned to a bin. Sampling on every stalled cycle can count a single transfer several times. Check the sampling condition before interpreting hits as accepted or completed transfers. |
| Procedural functional targets / native functional coverage | Procedural coverage can aggregate target hits logged by a monitor. Native functional coverage records coverpoints and crosses in a simulator database. Choose according to the plan and observation conditions, and state the method, denominator and evidence. |
| Coverage hits / hits in checker-passing cases | A coverage hit shows that the required condition occurred. A checker pass shows that the necessary checks completed successfully in that same case. Track hits in failed cases separately when assessing requirement pass status. |
| Coverage closure | Investigate unhit targets, run additional checks and document justified applicability or exclusion decisions. Removing a target from the denominator requires a reason beyond raising the percentage. |
| Sign-off / waiver approval | Sign-off authorizes completion of a project stage based on required evidence and residual risk. A waiver records an authorized person's acceptance of the impact and risk of an unmet item. The `waived` classification in a lint ledger does not by itself establish that approval. |

See [Code coverage techniques](method/code-coverage.md), [Runnable example](../examples/local-code-coverage/README.md), [Functional coverage with covergroups](method/functional-coverage.md), [Native coverage measurement example](../examples/local-functional-coverage/README.md), [Functional coverage FAQ](faq.md#10-measuring-functional-coverage), [Coverage measurement rules](case-study-ieee1800/coverage-rules.md) and [Sign-off record](templates/signoff-record.md).

<a id="4-uvmと検証環境"></a>

## 4. UVM and the verification environment

| Term | Meaning and role |
| --- | --- |
| UVM (Universal Verification Methodology) | A methodology for reusing verification components through a SystemVerilog class library and a common architecture. IEEE 1800.2 defines the API. Track the edition of the standard and the release of the reference implementation separately. |
| Transaction / sequence item | Data describing an operation such as a read, write or transfer. Signal timing and the sequence of drives required to carry it out belong at the driver level. |
| Sequence / sequencer | A sequence creates an ordered set of operations. A sequencer arbitrates among sequences and coordinates the transfer of items to the driver. |
| Driver | A component that converts items into signal-level activity. Distinguish the start of a transfer from its acceptance by the DUT. |
| Monitor | A component that observes actual signals to determine which requests were accepted, which responses occurred and what state was reached. Publish the observations taken at the interface, independently of the intended stimulus. |
| Agent / environment | An agent groups the verification components for an interface. An environment combines agents, scoreboards and other components. A passive agent provides observation. |
| Active / passive agent | An active agent includes components that drive the interface. A passive agent observes it. When migrating, assign one driver per signal so the old environment and the active agent do not drive it simultaneously. |
| Virtual interface | A handle through which class-based code accesses a statically instantiated SystemVerilog interface. Check which interface each agent receives and which component drives it. |
| Virtual sequence / virtual sequencer | A virtual sequence coordinates multiple sequences or agents. An optional virtual sequencer collects handles to their sequencers. The coordination example calls `start(null)` on the virtual sequence and uses no dedicated virtual sequencer. |
| Analysis port / subscriber | An analysis port broadcasts observations to one or more subscribers. The order of `write()` callbacks can differ from the order in which the circuit accepted the corresponding transfers. |
| Handle / observation snapshot | A handle refers to an object. A snapshot preserves the value observed at a particular time. Passing a handle does not copy the object. Preserve sampled values so later reuse cannot rewrite the observation history. |
| ID reuse / token | After completion or cancellation, a new request may reuse an ID. An additional token distinguishes successive requests with the same ID. Specify the conditions for reuse and what happens when the token wraps. [UVM example](../examples/local-uvm-outstanding/README.md) |
| Outstanding transaction count | The number of accepted transactions whose response or transfer has yet to complete. Use the interface specification's definitions of a valid tag and completion. |
| Reference model / oracle | A reference model derives expected results from the specification. An oracle supplies the basis for a verdict. Copying the RTL algorithm can reproduce its errors in the expected results. |
| Checker / scoreboard | A checker tests a condition or result. A scoreboard associates actual observations with their expected results and compares them. Account for response IDs, ordering and operations still outstanding. |
| Coverage collector | A component that classifies observations and collects coverage. Associate each recorded hit with the checks that determine correctness. |
| RAL (Register Abstraction Layer) | Models registers and fields, performs accesses and tracks their expected state. Checking the mirror value alone establishes only what the model believes about the hardware. |
| Frontdoor / backdoor | Frontdoor access uses the normal bus interface. Backdoor access directly reads or updates internal state and cannot exercise bus address decoding, wait states or error responses. |
| Mirror / prediction / `UVM_CHECK` | The mirror is the state predicted by RAL. Prediction updates it from observed accesses or specified state changes. `UVM_CHECK` requests comparison of the read value with the prediction. Calling the register model's `reset()` does not drive the DUT reset signal. |
| Submap / register map | A submap places a child address map within a parent. The register map associates registers with addresses and access properties. Check the child offset, parent base address, access width and attributes. |
| Phase / objection | Phases organize construction, connection, execution and checking. Objections control when a phase may end. Before ending, also verify that every outstanding response has been compared. |
| Factory override / `uvm_config_db` | A factory override substitutes a type or instance. The configuration database passes settings between components. Verify the type actually built, the scope of each setting and whether retrieval succeeded. |
| Reactive agent / responder | A reactive agent observes requests from the DUT and returns responses. Its monitor passes a request to a sequence that uses a memory model or other logic to construct the response. In this example the model commits a write after the response has been sent. [Runnable example](../examples/local-uvm-reactive/README.md) |
| Callback (`uvm_callback`) | Hooks in a driver or another component allow additional behavior to be installed later, such as delay, error responses or protocol violations. Verify that the callback was registered and actually invoked. |
| Bit bash / built-in register sequence | Bit bash writes and reads back 0 and 1 on individual bits. UVM's built-in sequences exercise reset values, bit behavior, accesses and memory walks. Record the reason for excluding any field. Add targeted tests for side effects and address aliases. [Runnable example](../examples/local-uvm-reg-sequences/README.md) |
| Sequence layering | A lower-level sequence consumes higher-level items, such as packets, and turns them into bus transfers. A virtual sequence serves a different purpose by coordinating multiple sequencers. [Runnable example](../examples/local-uvm-layering/README.md) |
| Lock / grab / arbitration mode | Both operations request exclusive use of a sequencer. A grab enters at the front of the pending queue and a lock at the back. The arbitration mode selects the next waiting sequence. Choose the appropriate behavior for urgent work such as interrupt handling. |

See [Applying UVM](method/uvm-verification.md), [UVM fundamentals and reading guide](method/uvm-basics.md) and [Practical testbench design](method/uvm-practical-design.md). For the basic architecture, see [Accellera UVM resources](https://www.accellera.org/downloads/standards/uvm). Runnable examples include [APB and RAL](../examples/local-uvm/README.md), [Register model reuse at subsystem level](../examples/local-uvm-hierarchy/README.md) and [Multiple clocks and independent resets](../examples/local-uvm-multiclock/README.md).

<a id="5-ランダム検証"></a>

## 5. Randomized verification

| Term | Meaning and what to record |
| --- | --- |
| Directed test | A test that explicitly specifies the target conditions and sequence of operations. Use it for boundaries, known defects and scenarios that must be exercised. |
| Constrained-random verification | Generates stimulus subject to legality constraints and exploration goals. Confirm acceptance, completion and successful comparison separately from successful generation. |
| Constraint / distribution / weight | A constraint defines permitted values and relationships. Distributions and weights change the likelihood of particular permitted values. Separate legality rules from sampling preferences and record generation failures. |
| Seed | One input used to select a pseudorandom sequence. A seed need not produce the same stimulus after changes to tools, versions or the testbench structure. |
| Coverage-driven tuning | Analyze unhit targets and adjust constraints, weights, sequences or directed tests. Collecting coverage alone does not change the stimulus. |
| Reproduction / failure minimization | Reproduction triggers the original failure under the same conditions. Minimization reduces operations, values or configuration complexity while preserving that failure. A smaller case that triggers a different failure is a different reproducer. |
| Deduplication of search runs | Specify what constitutes a duplicate: the seed, generation settings, concrete inputs, observed behavior or set of bins hit. Suppress accidental duplicate work while retaining intentional retries and required regression runs. |
| Input fingerprint | A hash or similar identifier computed from the actual input together with its format, configuration, initialization and timing semantics. A fingerprint that omits waits or resets cannot establish that two inputs were identical. |
| Novelty | Additional inputs, states, orderings or goals observed relative to a fixed model, configuration and existing set of runs. A test can add defect-detection capability without hitting a new bin. |
| Failure signature | An identifier that provisionally groups failures by checker, instance, error class or similar attributes. Retain evidence for each attempt because a shared signature can have several causes. |
| Reproducer corpus | A collection of inputs, configurations, replay conditions, expected results and links to the original failures. Track registration in the fixed regression plan separately from execution on the current revision. |
| Changing test frequency / retiring a test | Changing cadence keeps the test runnable at a different interval. Retirement removes it from the active plan. Consider requirements, substitute checks, detection capability and the reason for the change before retiring a past pass. |

See [Constrained-random verification](method/constrained-random-verification.md), [Deduplication, replay and regression for random stimulus](method/random-search-management.md) and [Hands-on exercise](method/random-search-management-walkthrough.md).

<a id="6-svaと観測時点"></a>

## 6. SVA and observation timing

| Term | Meaning and checks |
| --- | --- |
| SVA (SystemVerilog Assertions) | SystemVerilog constructs for checking conditions and temporal relationships. Simulation and formal verification can both use SVA. Check the supported syntax and evaluation semantics of the chosen tool. |
| Assertion-based verification (ABV) | Express requirements as executable assertions and check them in simulation or formal verification. Alongside passing cases, check reachability, defect detection, enablement and the termination criteria. |
| `assert` | Checks that a stated property holds. Zero assertion failures in simulation can occur even when the required antecedent was never exercised. |
| `assume` | Restricts the behavior considered in a formal proof, for example by specifying environmental conditions. Keep the conclusion the DUT must guarantee out of the assumptions. |
| `cover property` | Observes an event or temporal relationship, or asks the formal tool to find a path that reaches it. One such path establishes reachability. Correctness on every path requires a separate property. |
| Immediate / concurrent assertion | An immediate assertion checks its condition when the procedural statement executes. A concurrent assertion evaluates a property relative to its sampling events. Account for the evaluation times when converting between them. |
| Antecedent / consequent / vacuous pass | The antecedent starts an implication check and the consequent states its required result. A vacuous pass can occur when the antecedent never matches. Cover the antecedent and the path through completion. |
| `bind` / property library | The `bind` construct attaches a checking module to RTL. A property library packages recurring checks such as stability, one-hot encoding and bounded responses. Verify that the tool supports binding and that the attached checks actually run. [Runnable example](../examples/local-sva-patterns/README.md) |
| Rewriting an assertion using auxiliary registers | Rewrites a concurrent assertion as registers holding history plus a simpler condition. It can replace syntax a tool cannot parse or evaluate correctly. Test that the original and rewritten checks produce the same verdicts. |
| Sampling / Preponed / NBA | Sampling captures values for a check. Ordinary clocked concurrent assertions sample design signals in Preponed. Nonblocking assignments update them in NBA. The value sampled at an edge can differ from the value after the NBA update on that edge. |
| `$past` / `$sampled` | `$past` refers to a previous sampled value. `$sampled` refers to the value sampled for the current evaluation. Check that history is valid and distinguish a sampled value from the live signal. |
| `disable iff` | Disables or aborts a property evaluation while the condition holds. It normally acts asynchronously. Separate assertions are needed to check reset behavior itself. |
| X / Z and two-state / four-state logic | X denotes an unknown value and Z high impedance. Two-state and four-state models represent and evaluate different states. Converting X/Z to 0/1 discards information needed for unknown-value checks. |

See [Verification with SVA](method/sva-verification.md) and [Moving from visual checks to assertions](method/assertion-based-regression.md).

<a id="7-フォーマル検証"></a>

## 7. Formal verification

| Term | Meaning and scope of the result |
| --- | --- |
| Formal property verification (FPV) | Formal methods check properties of a mathematical model. FPV stands for formal property verification. State the model, assumptions, initial state and configuration alongside the conclusion. |
| Harness | A verification wrapper that connects the DUT to environmental assumptions, initialization and checking logic. |
| BMC (bounded model checking) | Searches for a counterexample up to a specified finite depth. If none is found, behavior beyond that depth remains open. |
| Unbounded safety proof / k-induction / PDR | An unbounded proof establishes safety beyond any fixed finite search depth. Techniques include k-induction and property-directed reachability (PDR). For k-induction, both the base case and the inductive step must hold. |
| Fairness | An environmental condition on infinite executions, such as infinitely many opportunities for progress. It differs from a bounded deadline. Avoid assuming the DUT's eventual completion when that is the property to be proved. |
| Liveness-to-safety / lasso | Reduces an infinite violation to a finite check for a reachable prefix and repeatable loop. The resulting counterexample is a lasso. Justify how the reduction preserves the relevant state and fairness conditions. [Unbounded proof example](../examples/local-liveness/README.md) |
| Safety / liveness | Safety rules out a forbidden event. Liveness requires eventual progress or completion. A response within N cycles is a bounded requirement with a deadline and differs from unbounded eventual response. |
| Counterexample | A trace showing a possible property violation. Determine whether it indicates an implementation defect, an incorrect assumption or property, or a behavior introduced by abstraction. |
| Abstraction / assume-guarantee reasoning | Abstraction simplifies a model while retaining the properties needed for the proof. Assume-guarantee reasoning divides it into contracts. Record the correspondence with the implementation and the proof that the supplying component meets each assumption. |
| Equivalence checking | Checks that corresponding behaviors agree, for example before and after a change or between RTL and a netlist. The reference design's compliance with the specification is a separate question. |
| Overconstraint | Assumptions can exclude legal behavior and thereby remove paths to a counterexample or cover target. Review the source and necessity of each assumption and check that normal operation remains reachable. |
| Proof dependencies / checking contract assumptions | Identify the proofs on which a guarantee depends. Check that upstream logic and actual wiring satisfy conditions assumed by a child block. Passing block-level proofs alone does not establish the composed result. |
| Black box | A model exposing ports and necessary constraints while excluding internal behavior. Leaving an IP's outputs unconstrained in a connectivity proof provides no evidence about its internal correctness. |
| Single-item tracking with a tag and position counter | Track one arbitrarily chosen data item with a tag and position counter to prove its contents and ordering and rule out loss or duplication. This avoids storing an entire reference queue and can make unbounded proof practical. Errors on signals omitted from the tracked item remain outside its scope. [Runnable example](../examples/local-formal-data-integrity/README.md) |
| Unconstrained initial state / two-copy comparison | Allow register initial values to be arbitrary. Give two copies of the same circuit different initial values and prove that their outputs agree after reset. This establishes independence from the initial values. Check the required output values separately. [Runnable example](../examples/local-reset-x-formal/README.md) |
| X optimism | An `if` or `case` in simulation can choose a branch for an X-valued condition and make the uncertainty disappear from the result. A missing reset can go undetected. |

See [Formal verification](method/formal-verification.md) and [Assumptions, guarantees and proof dependencies](../examples/local-compositional-formal/README.md). See [YosysHQ configuration documentation](https://yosyshq.readthedocs.io/projects/sby/en/stable/reference.html) for SBY modes, depth and result meanings, and [Formal verification syntax](https://yosyshq.readthedocs.io/projects/sby/en/stable/verilog.html) for assert, assume and cover.

<a id="8-クロックリセットcdc"></a>

## 8. Clocks, resets and CDC

| Term | Meaning and verification considerations |
| --- | --- |
| Clock domain / reset domain | A clock domain groups sequential logic with a defined clock relationship. A reset domain groups logic with the same reset conditions. Equal frequencies alone do not establish clock synchrony, and reset domains may differ even within one clock domain. |
| CDC (clock domain crossing) | A signal transfer between clock domains. Check the synchronization structure and receiver protocol, including possible lost or duplicate transfers. |
| RDC (reset domain crossing) | A transfer between regions with different reset conditions. It can cause problems even with a shared clock. Analyze reset conditions alongside the clock-domain analysis. |
| Metastability | When a flip-flop samples an asynchronous input, its output may take time to settle to a stable logic level. A conventional 0/1 RTL delay model does not reproduce that physical behavior. |
| Synchronizer | A circuit that brings an asynchronous signal into the receiving clock domain. Cascaded flip-flops reduce the risk that later logic observes metastability. They alone cannot guarantee short-pulse capture or a coherent multibit word. |
| Synchronization latency | The delay before a transfer becomes observable at the receiver. Define the source transition or capture used as the start, the observation point, the units (such as receiver cycles) and the permitted range. |
| Dynamic CDC / metastability effect injection | Dynamically models uncertainty such as when a synchronized change becomes visible and tests how the receiver behaves. Specify injection conditions, causal relationships and correlations across paths. Physical metastability and MTBF require separate evaluation. |
| Clock jitter | Variation in the times of clock edges. Changing the synchronizer's modeled delay or its number of stages exercises a different effect. |
| Reconvergence | Signals split onto different paths and later feed common logic. Independently synchronized paths can arrive at different times, briefly disagree or mix different transfers. Distinguish repeated copies of one signal, related control and data, and reset release. Check when the downstream logic consumes the result. [Examples and remedies](faq.md#async-reconvergence) |
| Multiple synchronizers for one signal | Independent synchronizers sample the same source signal in the same receiving domain. Their outputs may update at different times. Compare this topology with fanout from one already-synchronized signal and with two flip-flops connected in series. |
| Data coherency | The control and data bits used together must belong to the same transfer or state. Even when each bit is a stable 0 or 1, a word can be wrong if it mixes values from before and after an update. |
| Pulse stretching | Extends the time an event remains asserted so the receiver can capture it. Check minimum width, event spacing and whether successive events merge. Determine the supported frequency ratios and event rates. |
| Toggle transfer | Each event toggles a signal. The receiver detects a change after synchronization. Check for lost events if two toggles occur before reception, and for spurious events if the sides start with different reset values. |
| Request/acknowledge handshake | A request and an acknowledgment coordinate a transfer. Check how long data must remain stable, how the receiver stalls, and when another request is allowed. A four-phase protocol includes the return of both req and ack to their inactive levels. |
| Asynchronous FIFO (dual-clock FIFO) | A FIFO with different write and read clocks. Check data ordering, empty/full flags, pointer wraparound, synchronization delay for the remote pointer, and discarding data and resuming on reset. |
| Gray-coded pointer | A Gray-coded FIFO pointer changes one bit in each adjacent source update. The receiver can skip intermediate updates, so successive receiver samples may differ in more than one bit. Check physical path delay and skew separately. |
| Bus skew | The variation in arrival times of related signals caused by their physical paths. For a Gray pointer, check when transitions from successive updates could overlap. Distinguish bus skew from total path delay and logical synchronization latency. |
| STA timing exception | Changes the paths or conditions subject to ordinary static timing analysis, for example by declaring a false path. It adds no synchronizer and establishes no CDC or RDC safety property. Check required delay and skew constraints and justify any CDC analysis exclusion separately. |
| MTBF (mean time between failures) | The average interval between failures. For a synchronizer, metastability-related estimates depend on cell characteristics and operating conditions. Varying a logical delay in a test does not directly measure MTBF. |
| Asynchronous assertion / synchronous deassertion | Assert reset without waiting for a clock edge, then release it synchronously in the target domain. Check each domain's release order and conditions for resuming operation. |
| Bundled-data transfer | Synchronize the control while holding the accompanying data stable for transfer. In addition to logical checks on the control, verify data arrival and hold constraints in the implementation. |
| Mailbox (example circuit) | In this example, a small req/ack channel transfers data held by the sender and allows at most one outstanding request. Here “mailbox” names a circuit, distinct from the SystemVerilog `mailbox` class. |
| Observation time / notification time | Observation time records when the circuit accepted or completed an operation. Notification time records when a monitor published that observation. Notifications from several monitors can arrive in a different order from the underlying events. |
| Reset epoch | The testbench tracks epochs to distinguish requests and state from before and after a reset. In this example, asserting a reset that discards the channel starts a new epoch. It is a verification convention rather than an RTL signal or a SystemVerilog feature. |
| Stale response | A response belonging to a canceled request or an earlier reset epoch. Check it against the contract for discarding responses and reusing response IDs. |
| Cancellation / draining | Cancellation removes outstanding requests from the set expected to complete. Draining lets remaining requests finish. Clearing an outstanding queue does not by itself count as successful completion. |

See [Asynchronous verification FAQ](faq.md#asynchronous-faq), [Asynchronous verification guide](method/asynchronous-verification.md), [Reviewing CDC and RDC coverage](method/verification-gap-review.md#4-cdcrdc-and-clock-control) and [Multiclock UVM example](../examples/local-uvm-multiclock/README.md).

<a id="9-検出力と削減"></a>

## 9. Detection capability and test reduction

| Term | Meaning and supporting evidence |
| --- | --- |
| Mutation verification / mutant | Mutation testing deliberately introduces incorrect implementations to measure the testbench's ability to detect them. A mutant is a modified design. Check that the original passes and that the designated checker detects the intended defect. |
| Mutation detection rate | The fraction of non-equivalent candidates with completed verdicts for which the target tests detected a mismatch. Report equivalent candidates, incomplete runs and contradictory verdicts separately. The measured rate applies to this finite candidate set. [MCY example](../examples/local-auto-mutation/README.md) |
| Equivalent mutant | A mutant for which evidence shows no behavioral difference under the recorded conditions and observations. An undetected mutant still requires analysis before it can be classified as equivalent. |
| Fault injection | Models a fault to assess a safety mechanism's detection, correction, notification or recovery behavior. Specify the objectives, denominator and pass conditions independently of mutation tests used to evaluate a testbench. |
| Test reduction / equivalence partitioning / boundary values | Reduce configurations or runs while showing how the verification objectives are preserved. Equivalence partitioning selects representative and boundary values from input classes. ATPG fault collapsing operates on a different population. |
| Pairwise / t-way coverage | Combinatorial testing that covers legal combinations across two selected factors, or t factors. Higher-order interactions and operation sequences need their own targets. |
| Factor / level | A factor is an aspect varied by a combinatorial model. Levels are its selected values or categories. Include prior state, operations and relative timing as well as settings. Document the reasons for the levels and where they are observed. |
| Variable strength | Uses different interaction strengths for different groups of factors. For example, cover pairs in the general space and triples or higher-order combinations in priority groups, retaining mandatory higher-order targets. |
| Planned combination coverage | The fraction of applicable targets that the selected cases and operation sequences are planned to exercise. Record actual hits on the DUT and checked passes separately. |
| Representative configuration / change-based selection | Choose representative configurations on a justified equivalence basis, or select requirements and tests affected by a change. Omitting a required configuration or reusing earlier evidence needs its own justification. |
| Shortening simulation time (width reduction, preload, force) | Three methods for shortening long-counter tests. Reducing the width can hide upper-bit carry defects. An incorrectly placed force can make a correct circuit fail. Record which defects each method can detect. [Runnable example](../examples/local-long-counter/README.md) |

See [Mutation testing](method/mutation-verification.md) and [Reducing the verification space](method/verification-reduction.md).

<a id="10-継続的リグレッション"></a>

## 10. Continuous regression

| Term | Meaning and operational checks |
| --- | --- |
| Change-based regression selection | Select runs from the change and reviewed dependencies. Fall back to the full suite for unknown inputs or dependency changes. Save the reason for the selection and whether the selected tests actually ran. [Selection procedure](../tools/AFFECTED.md) |
| Regression testing | Recheck existing requirements after modifications. Define the tests to run on changes, on a schedule and before sign-off. |
| Normal run / negative test | A normal run uses the intended RTL and verification configuration and includes specified error responses. A negative test deliberately introduces a design defect or invalid verification condition and checks that the checker detects or rejects it. |
| Verification environment self-test | Tests the runner, reference model, checkers and result aggregation. The self-test count for an example refers to these tests. MBIST is performed on the DUT's memory. |
| Aggregate runner / individual runner | The parent starts individual regressions and aggregates results. Each child runs a verification environment. Count a JUnit result only once when reporting parent and child totals. |
| Aggregated pass/fail decision | Reconciles child-run results, completion counts and coverage to decide an aggregate verdict. This is a software check on results, distinct from a logic gate or clock gate. |
| Smoke / nightly | Smoke is a short basic regression. A nightly regression periodically broadens the search. In these examples they name profiles. A separate scheduler determines when each runs. |
| venv (Python virtual environment) | Isolates a project's Python packages. The repository provides environments for simulation and documentation and for formal verification. Specify which Python interpreter should run the command. |
| Lockfile | Records resolved package versions, sources and integrity data. Documentation uses package-lock.json and npm ci for Node dependencies. The lockfile does not fix the entire operating system or compiler. |
| Dependency diagnostics | Checks the required executables and versions, Python package imports and compilation capabilities before execution. Circuit requirements, detection capability and required coverage require separate verification. [Environment setup](../tools/ENVIRONMENT.md) |
| Automated documentation checks | Checks internal links, headings, table structure and diagram syntax programmatically. Review technical accuracy, wording and the readability of rendered figures separately. [Checking the documentation](../tools/QUALITY.md) |
| CI/CD / pipeline / job / runner | CI/CD automates integration, delivery and related tasks. A pipeline groups jobs, a job is an individual unit of work, and a runner provides the execution environment. |
| MR (merge request) / PR (pull request) | A request to review and integrate changes. GitHub calls it a pull request. Relate the pipeline results shown on the request to the project's actual merge settings. |
| Manifest (run plan and inputs) | Records planned cases, configurations, seeds and input versions. Reconcile it with the results to detect unexecuted or missing cases. |
| JUnit XML / artifact | JUnit XML conveys case-level results to CI. Artifacts retain logs, waveforms, databases and other outputs. Check both the displayed JUnit results and the job exit code. |
| Retry / flaky test | A retry runs a case again. A flaky test produces different outcomes under apparently identical conditions. Preserve the initial failure alongside any later pass. |
| Timeout / inconclusive result | A timeout reaches an execution limit. An inconclusive result means a verdict could not be reached. Distinguish a runner's wall-clock timeout, a missed response deadline in the design and an unfinished formal proof. |
| Campaign / attempt | A campaign is the set of runs against a fixed plan. An attempt is one execution of a particular job. Link partial reruns to the original plan, first failure and individual attempts. |
| Accepted result | The run result used in a report. This repository's history report checks the last attempt in the declared order. If that attempt failed or is incomplete, it does not fall back to an earlier pass. |
| `complete` / `success` | These fields record completion and pass/fail separately. In the history report, `complete` means that the final attempt for every job has a result record. Check each runner's definition and inspect `success` for the verdict. |
| Stale evidence | Run evidence that no longer matches the current version, configuration or plan. Assess the impact and rerun the necessary checks. Replacing stored hashes does not make an old run current. |

See [Continuous regression](method/continuous-regression.md), [Running all examples together](../tools/REGRESSION.md) and [Run history report](../tools/REPORTING.md). For the relationship between JUnit results and job status in this repository, see [CI guide](../tools/CI.md).

<a id="11-実装製造に関わる検証"></a>

## 11. Verification for implementation and manufacturing

Assign responsibility and review evidence in these areas alongside functional verification. Choose the applicable development stage and pass criteria for each product and process.

| Term | Meaning and relationship to functional verification |
| --- | --- |
| Lint | Static analysis for suspicious constructs and coding issues. Track fixes and the reasons for exclusions, and use functional verification to check behavior. |
| Synthesizable RTL | RTL that the chosen synthesis flow can turn into hardware. Verify it on the selected target technology, language subset and parameter values. Simulation can execute constructs outside that subset. [RTL coding guidelines](method/synthesizable-rtl-guidelines.md) |
| Single-port RAM / 1RW | RAM with one port shared for reads and writes. Specify the acceptance edge and the output behavior during a write. [Comparison example](../examples/local-ram-ports/README.md) |
| 1R1W RAM / simple dual-port RAM | RAM with a dedicated read port and a dedicated write port. Check same-address access, byte enables and clock conditions. A name such as “2PRAM” alone does not specify these capabilities. |
| True dual-port RAM / 2RW | RAM that allows reads and writes on both ports. Specify collisions for a simultaneous read and write and for two writes. Port count and clock count are independent attributes. |
| Word address / byte address | A word address counts words and a byte address counts bytes. Reconcile the word width, region base, alignment, range and number of conversions. [Defect detection example](../examples/local-ram-ports/README.md#word-byte) |
| Byte enable / byte strobe | A mask selecting the bytes to update within a word. Verify lane order, data placement, preservation of unselected bytes and the all-zero mask. |
| Read-during-write (RDW) | A read and write target the same word. READ_FIRST returns the old contents of the address, WRITE_FIRST returns the updated contents and NO_CHANGE retains the previous output. Check which cases the actual memory macro permits. |
| STA (static timing analysis) | Static analysis of timing under constraints for clocks, I/O paths and exceptions. Passing a functional simulation does not establish this timing result. |
| DFT (design for test) | Design features that make circuit faults easier to test after manufacturing, including scan, memory tests and test modes. |
| LBIST (logic built-in self-test) | On-chip self-test for logic. The example uses a simplified parallel pattern generator (PRPG) and response compactor (MISR) without scan insertion. [Runnable example](../examples/local-lbist/README.md) |
| LFSR / PRPG | A linear feedback shift register and a pseudorandom pattern generator. Fix the polynomial, bit order, seed, period and pattern count. Check prohibited conditions such as the all-zero state. |
| MISR (multiple-input signature register) | Compacts multiple response bits into a signature using a linear update. Check the initial state, input bit positions, number of updates and comparison point, including the final response. |
| Aliasing in signature compaction | Different response sequences can produce the same signature. Assess actual detections for the target fault set and observations before compaction when interpreting a matching signature. |
| ATPG / MBIST / ATE | Automatic test pattern generation, memory built-in self-test and automatic test equipment. Coverage for a specified fault model and test conditions has a different denominator from requirements coverage. |
| Structural CDC analysis | Static analysis that identifies each flip-flop's clock and asynchronous reset from the netlist and classifies paths across domains. It can identify missing synchronizers, logic before synchronization and reconvergence. Verify functional behavior separately. [Teaching example](../examples/local-cdc-structural/README.md) |
| LEC (logic equivalence checking) | Proves equivalence at corresponding comparison points for RTL and a netlist, or for netlists before and after a change. For scan insertion, constrain functional mode and check that removing that assumption can produce a counterexample. [Runnable example](../examples/local-lec-netlist/README.md) |
| Power domain / isolation / retention | A power domain can be switched off independently. Isolation clamps its outputs to specified values. Retention preserves selected register values across power-off. Tabulate and verify the domains, clamp values and retention targets. The example uses an RTL behavioral model without running UPF. [Runnable example](../examples/local-power-domains/README.md) |
| Integrated clock gate (ICG) | Stops the clock to reduce dynamic power. The example latches the enable while the clock is low and ANDs it with the clock to avoid short pulses. [Runnable example](../examples/local-clock-gating/README.md) |
| Transition fault / launch-on-capture | A transition fault models a slow rising or falling transition. In launch-on-capture testing, a scan load is followed by two functional clock pulses to launch and capture the transition. Detection requires an at-speed capture. [Runnable example](../examples/local-transition-fault/README.md) |
| Memory repair (BIRA, spare rows and columns) | Replaces faulty cells with spare rows or columns. Verify the spare allocation (built-in redundancy analysis), the unrepairable verdict, fuse programming and the post-repair test. [Runnable example](../examples/local-memory-repair/README.md) |
| STA modes and corners | A combination of an operating mode, such as functional or scan, and a delay corner, such as slow or fast. The slow corner stresses setup and the fast corner stresses hold in this example. Combining incompatible modes can create false violations or hide paths. [Runnable example](../examples/local-sta-modes/README.md) |
| Coverage exclusions for unreachable targets | Removes an uncovered target from the denominator after proving it unreachable. A bounded search that found no path or a proof with excessively restrictive assumptions is insufficient justification. [Runnable example](../examples/local-coverage-unreachable/README.md) |
| Switching activity for power estimation | The frequency with which a signal changes. Combine switching activity from simulation waveforms with cell energy data to estimate average power. The example uses a fictitious library. [Runnable example](../examples/local-power-estimate/README.md) |
| DRC / LVS | Design rule checking checks layout geometry against manufacturing rules. Layout versus schematic checks extracted connectivity against the circuit. Both address different questions from functional verification. |
| ECO (engineering change order) | A design change. Identify which behavior must be preserved and which requirements change, then assess the impact on regression, equivalence and physical implementation. |

See [DFT procedure and examples](method/dft-verification.md), [Additional checks for product development](method/spec-to-verification-method.md#14-additional-checks-for-semiconductor-product-development) and [Review of verification gaps](method/verification-gap-review.md).

<a id="12-静的検査と警告管理"></a>

## 12. Static checks and warning management

The shared lint flow analyzes the specified DUT tops, configurations and source dependencies. Use separate checks to compare behavior with expected results and to cover additional configurations.

| Term | Meaning and considerations |
| --- | --- |
| Width extension / truncation / signedness | Width changes in expressions or assignments and their interpretation as signed or unsigned. Use boundary values and the expression's actual sizing rules to verify that rounding or truncation was intended. |
| Implicit net | A net created without an explicit declaration. A misspelled signal can silently create a new net, so check declarations and connectivity. |
| Unconnected / undriven | An unconnected port lacks a connection. An undriven signal lacks a source supplying its value. Distinguish connection errors from intentionally unused outputs and unconstrained values in a formal model. |
| Multiple drivers | More than one source drives a signal. Distinguish legal connections on a resolved net from competing assignments to a variable. |
| Latch inference | Incomplete assignment in combinational logic can infer storage that retains the previous value. Check whether a latch was intended. |
| Warning baseline | A saved set of findings used for comparison. This lint entry point fixes each rule, location, message and count together with the target sources, configuration and tool version. Each accepted finding has a specific scope. |
| `known-debt` | A known finding that remains unresolved in the shared lint ledger. This classification makes no claim that it has been fixed or shown to be safe. |
| Waiver / `waived` | A waiver excludes a specific finding within a documented scope. Record the rationale, impact, owner, method, expiration conditions and whether a person approved it. The shared ledger uses `waived` as a classification. |
| Finding expiration criteria | The conditions that require reconsideration of a waiver or known finding. Here they include changes to sources, dependencies, the top or configuration, tool version, diagnostic text or counts. |
| `clean` / pass or fail on warning changes | `clean` records whether lint ran without diagnostics or execution errors. The comparison verdict records whether the findings match the ledger. An unchanged set of known warnings can pass the comparison with `clean=false`. |

See [Lint and warning management](method/lint-and-waivers.md), [Shared lint exercise](../examples/local-lint/README.md) and [Verilator diagnostic rules](https://verilator.org/guide/latest/warnings.html).

<a id="13-失敗解析"></a>

## 13. Failure analysis

| Term | Meaning and evidence to retain |
| --- | --- |
| Triage | Classify potential problems in the environment, RTL, specification, expected results, checker, observation or measurement. Similar logs can have different root causes. |
| First mismatch | The first observed divergence between expected and actual results. Examine the acceptance event, state and inputs immediately before it before investigating downstream errors. |
| Suspected cause / root cause | A suspected cause is a hypothesis. Use reproduction and observations that support or challenge it to establish the root cause. The point of failure can be downstream from the defect. |
| Reproducer / fix verification | A reproducer retains the inputs and configuration that trigger the original failure. Verify that the same input fails before the fix and passes afterward. Select related configurations for regression as a separate step. |
| Failure label | Identifies the comparison or check that detected a failure. For an expected mutation detection, verify the required label and exit status. An unrelated crash supplies different evidence. |
| Bug report | Links the observed behavior, specification, reproduction conditions, versions, evidence, confidence in the cause, fix, prevention measures and open issues. Preserve the original failure when adding the post-fix pass. |

See [Failure analysis procedure](method/failure-analysis.md), [Hands-on exercise](../examples/local-failure-triage/README.md) and [Bug report template](templates/verification-issue.md).

<a id="14-aiを使う検証"></a>

## 14. AI-assisted verification

| Term | Meaning and review questions |
| --- | --- |
| AI proposal / acceptance decision | AI can propose requirements, stimulus, expected results or SVA. Decide whether to accept each proposal by checking it against the specification and execution evidence. Fluent wording or agreement between AI systems is insufficient evidence. |
| Correlated error | The DUT and reference model can agree on a wrong answer if they share an implementation or interpretation error. Independent reasoning about the specification is still needed when they use different languages or AI systems. |
| Exercise using saved proposals | An exercise using fixed proposals and negative examples to practice review without calling an API. Its samples are illustrative and make no performance claim about a particular model. |
| Unexecuted / executed / approved | These stages record that a proposal exists, that it was checked with actual inputs and tools, and that an authorized person approved it under the applicable procedure. Advancing a stage requires evidence beyond an AI report. |

See [Reviewing AI-generated verification proposals](method/ai-verification-review.md), [Runnable example](../examples/local-ai-review/README.md) and [Recording requests and acceptance decisions](templates/ai-verification-request.md).

<a id="15-画像処理とラインメモリ"></a>

## 15. Image processing and line buffers

| Term | Meaning and verification checks |
| --- | --- |
| Raster order | Pixels travel from left to right and top to bottom, starting at the upper-left corner. Count accepted pixels only and check alignment with the ends of lines and frames. |
| Line memory / line buffer | Stores earlier image rows for neighborhood operations. Check the required depth, read/write positions, stalling and history across frame boundaries or reset. The example's shift array and a physical SRAM have different port characteristics. |
| Frame buffer | Storage for an entire image. An independent array-based reference model may retain a complete frame even if the DUT does not contain a frame buffer. |
| Zero padding | Treat pixels outside the image as zero for neighborhood operations. Check expected values at edges and corners, output dimensions and draining after the last input. |
| Sobel filter | Computes horizontal and vertical components from weighted neighborhood differences. The exercise specifies 3×3 coefficients, the sum of absolute component values, eight-bit saturation and zero padding. |
| Image pitch | The number of bytes between the starts of adjacent image rows in memory. Distinguish tightly packed pixels, padding at row ends and the computational stride between outputs. |

See [Image processing verification](method/image-processing-verification.md), [Standalone Sobel IP](../examples/local-image-sobel/README.md) and [SoC with a CPU](../examples/local-image-soc/README.md).

<a id="16-ネットワークとパケット"></a>

## 16. Networks and packets

| Term | Meaning and verification checks |
| --- | --- |
| Ethernet frame / FCS | An Ethernet frame is a link-layer unit containing fields such as MAC addresses. Its FCS is a CRC-32 for error detection. Specify whether the interface includes preamble and FCS, which bits enter the calculation, initialization, reflection or inversion, and transmission order. |
| ARP (Address Resolution Protocol) | Resolves an IPv4 address to a MAC address on the same link. Check requests, replies, target IP, source information and byte order. |
| IPv4 / UDP / pseudo-header | IPv4 carries network-layer packets. UDP carries datagrams. The UDP checksum includes a pseudo-header with the source and destination IP addresses, protocol and UDP length. Distinguish IP total length, UDP length, odd trailing bytes and the meaning of a zero checksum. |
| Ethernet padding | Filler added to meet the Ethernet minimum frame length. Exclude it from IP total length and the UDP payload. |
| NIC (network interface controller) | Connects the network interface to a CPU and memory. Check receive and transmit paths, DMA, completion notifications, and the transfer and return of buffer ownership. |
| Whole-frame drop | When capacity or validity rules reject a frame, reject it in full. Neither accept its tail as a new frame nor expose a partial frame. |
| Buffer ownership | The contract specifying whether hardware or software may modify or reuse a buffer. Clearing an interrupt with W1C and explicitly returning the buffer are distinct operations. |
| NoC (network on chip) / virtual channel | A NoC carries packets within a chip. Virtual channels share a physical link. Check on-chip routing, arbitration and credits separately from external Ethernet protocol behavior. |

See [Network verification guide](method/network-verification.md), [Standalone IP](../examples/local-network-echo/README.md) and [CPU-based NIC](../examples/local-network-soc/README.md).

<a id="17-航空宇宙高信頼システム"></a>

## 17. Aerospace and high-reliability systems

| Term | Meaning and verification checks |
| --- | --- |
| TMR (triple modular redundancy) | Uses majority voting across three redundant channels. Identify protected state, the voter and shared signals. Evaluate single-channel and multichannel faults separately. |
| Majority voter / repair | A voter selects an output from the channels. Repair brings their states back into agreement. Check when an incorrect majority could drive repair and how repair is prioritized against normal updates. |
| SEE (single-event effects) | Effects arising from a single particle or comparable event. An RTL bit-flip model represents only part of this physical fault space. |
| SEU (single-event upset) / MBU (multiple-bit upset) | An SEU changes stored state. An MBU changes multiple bits. Specify upset locations, the count within one codeword, possible effects across redundant channels and accumulation before correction. |
| SET (single-event transient) | A temporary signal disturbance characterized by its pulse width, propagation and capture conditions. It behaves differently from applying XOR to flip stored state. |
| SEL / SEFI | Single-event latchup and single-event functional interrupt. Correcting a logic value may not restore operation. State which recovery behavior the RTL exercise covers. |
| TID (total ionizing dose) | The cumulative effects of ionizing radiation. Evaluate cumulative exposure separately from single-event effects and RTL bit-flip injection. |
| FDIR (fault detection, isolation and recovery) | Fault detection, isolation and recovery. Check containment of side effects, cancellation of work, retention of the fault cause and the conditions for resuming operation, as well as notification. |
| Safe mode / degraded operation | Safe mode implements the behavior required after a fault. Degraded operation continues with limited function or performance. A product's requirements determine whether zero output or a full stop is appropriate. |
| Common-cause failure | One cause affects multiple redundant channels. Testing independent single-channel faults supplies no evidence about simultaneous failures across channels. |
| Maintenance repair / recovery scan | Maintenance restores correct configuration or data. A recovery scan inspects the applicable region before restart. Distinguish clearing an IRQ from permission to resume and keep faults found during a scan separate from new faults that occur afterward. |

See [Verifying aerospace and high-reliability systems](method/aerospace-verification.md), [Standalone TMR example](../examples/local-tmr/README.md) and [Integrated FDIR example](../examples/local-fdir/README.md).

<a id="18-ロボティクスモーション制御"></a>

## 18. Robotics and motion control

| Term | Meaning and verification checks |
| --- | --- |
| PWM (pulse-width modulation) / carrier period | Pulse-width modulation represents output through pulse width. The carrier period is its repetition interval. Distinguish the configured value, the actual active duration and the control sampling period. |
| Complementary PWM / dead time | Complementary outputs drive opposite polarities. Dead time disables both during a changeover. Check mutual exclusion at the pins, the length of the gap and whether it suppresses short pulses. |
| Shadow configuration / atomic update | Shadow registers hold settings until a defined update boundary, where the active values change together. Check writes during the period and the priority of a write coincident with that boundary. |
| Quadrature encoder / QEI | A quadrature encoder supplies phase-shifted A and B inputs for deriving position and direction. Specify the state sequence, polarity, filtering and counting convention for the quadrature encoder interface. |
| Gray-code transition / invalid transition | Adjacent valid encoder states differ by one bit. A simultaneous two-bit change is an example of an invalid transition. Specify whether to flag it without counting and how to establish the next reference state. |
| PI control / fixed-point gain | A proportional-integral controller uses proportional and integral terms. Fixed-point gains encode coefficients as integers with scale factors. Check widths for errors, integrals and intermediates, rounding, and the relationship to the update period. |
| Anti-windup | Limits excessive accumulation in the integral term while the output is saturated. Check the integrator's update conditions and the response after saturation ends. |
| Plant / closed loop | The plant is the system being controlled. A closed loop feeds measured output back into the controller. Verify assumptions in the plant model, its connection to actual DUT outputs and feedback delay. |
| Control deadline / progress timeout | A deadline can require computation and update to finish before the next period. A progress monitor can time out if measurements stay unchanged under a given command. That observation alone may not distinguish a stopped or jammed mechanism from a sensor fault. |
| Neutral command / output inhibit | A neutral command gives zero average drive in the model. An output inhibit disables drive pins. Check the initial command on resumption and evaluate physical braking or standstill separately. |

See [Robotics verification guide](method/robotics-verification.md), [PWM and encoder](../examples/local-motion-io/README.md) and [Single-axis closed loop](../examples/local-motion-control/README.md).

<a id="19-vcisoclibsystemc"></a>

## 19. VCI, SoCLib and SystemC

| Term | Meaning and verification checks |
| --- | --- |
| VCI (Virtual Component Interface) | An interface with separate command and response channels. The example follows SoCLib's implementation conventions and checks acceptance, the last cell of a packet and returned IDs. |
| CABA (cycle accurate / bit accurate) | A model that represents values at bit precision and timing at cycle precision. It lets a checker follow signal acceptance and updates. Synthesis and implementation delay require different checks. |
| SystemC | A C++ simulation environment for concurrency, signals and time. Align the C++ language standard, versions and build options for the model and library. |
| SoCLib | A library of SystemC SoC models. The example includes an upstream CABA RAM and VCI signals and records their source version, modifications and external license. |
| Command cell / response cell | A unit accepted in one transfer on the command or response channel. Reads and writes can produce different numbers of command and response cells per packet. |
| eop / reop | Signals marking the end of a command packet and a response packet, respectively. Recognize completion when the final cell is accepted, and check that the signals are held appropriately during stalls. |
| SRCID / TRDID / PKTID | VCI identifiers that associate a response with its request. The example checks every returned ID. Its scope excludes reordering among multiple outstanding packets. |

See [VCI verification guide](method/vci-soclib-verification.md) and [SoCLib example](../examples/local-vci-soclib/README.md).

<a id="20-c参照モデルspice協調"></a>

## 20. C++ reference models and SPICE co-simulation

| Term | Meaning and verification checks |
| --- | --- |
| C++ reference model | A C++ model that computes expected values from the specified operations and state. Update it when an input is accepted and avoid dependence on implementation-specific RTL state or branches. |
| Transaction-level model | Updates once per accepted operation or data item. Verify per-cycle behavior and the time at which an output is presented with separate checks. |
| Expected-value queue / reset interruption | A queue holds expected results until comparison. Reset may cancel outstanding comparisons. Reconcile the counts of accepted, completed and aborted operations. |
| DPI-C (import / export) | SystemVerilog and C functions can call each other through the direct programming interface. Check types, treatment of X, state on the C side and isolation between instances. In a two-state simulator X information is lost at the boundary. [Runnable example](../examples/local-dpi-model/README.md) |
| Co-simulation | Connects distinct models or simulators. Verify time, values, units and update order, including the feedback path that returns one model's result to the other. |
| SPICE / ngspice shared library | SPICE simulators numerically solve circuit equations. The shared library lets a host program call ngspice. Record the circuit, analysis conditions, actual API and version. |
| Adaptive time step / accepted solution point | An adaptive solver adjusts its time steps according to error and convergence. Advance the RTL at accepted solution points. Rejected iterations and individual voltage-source queries must not advance the digital model. |
| Simulation time breakpoint | A simulation time the solver must reach. The example registers digital sampling boundaries and checks both the times reached and their count. |
| RC time constant / piecewise analytical solution | The RC time constant is resistance times capacitance. The piecewise analytical solution describes voltage over an interval with constant input. Align units, initial voltage and interval input before comparing with the numerical solution. |
| Ideal ADC/DAC interface | Simplified models map analog voltage to an integer code and digital output to a voltage. Specify the reference voltage, quantization, clamping, holding behavior and update times. |
| Hysteresis control | Uses different upward and downward switching thresholds and retains the previous state between them. Check equality at the thresholds and the priority of stop and reset. |
| Real-number model (RNM) / scope of a behavioral model | An RNM represents analog behavior using real-valued calculations. Define the input, frequency and time ranges over which its results are trustworthy. Compare it with transistor-level analysis and check agreement within the range and discrepancies outside it. [Runnable example](../examples/local-rnm-sar-adc/README.md) |
| Missing code | An ADC code that never appears for any input, for example because of capacitor mismatch. Sweep the full input range to check code presence and monotonicity. |
| SPICE corners / Monte Carlo analysis | Corners combine selected extremes of process, temperature and supply. Monte Carlo analysis samples component variation across many runs. A corner's name does not always identify the worst case. Evaluate the pass count against the sample size and acceptance region. [Runnable example](../examples/local-spice-regression/README.md) |
| Characterization / setup and hold criteria | Characterization measures cell properties such as delay by circuit simulation and records them in Liberty tables. Setup and hold measurements require a capture criterion, for example a limit on propagation-delay degradation. Changing the criterion changes the reported value. [Runnable example](../examples/local-liberty-vs-spice/README.md) |
| Power-on reset (POR) / brownout | A power-on reset initializes the circuit as the supply rises. A brownout is a temporary supply drop. Check thresholds, hysteresis and delays, including which combinations of dip depth and duration trigger reset. [Runnable example](../examples/local-por-sequence/README.md) |
| Open drain / pull-up and RC rise time | An open-drain output only pulls the line low. A resistor pulls it high when released. The pull-up resistance and bus capacitance set the RC rise time. Check which combinations reach the receiver threshold by the sampling instant. [Runnable example](../examples/local-i2c-open-drain/README.md) |
| Delta-sigma modulation / idle tone | Feedback and coarse quantization shape noise toward higher frequencies. Oversampling yields resolution in the band of interest. An idle tone is a periodic component that can occur for a DC input. Judge SNR against bounds derived from predictions and recorded results. [Runnable example](../examples/local-sigma-delta/README.md) |

See [C++ reference model verification guide](method/cpp-reference-verification.md) and [SPICE co-simulation verification guide](method/spice-cosimulation.md).

<a id="19-オートモーティブ"></a>

<a id="21-オートモーティブ"></a>

## 21. Automotive systems

| Term | Meaning and use in this handbook |
| --- | --- |
| Reliability | The ability to maintain the required function for a specified period under stated conditions. Identify the operating conditions, time interval, failure modes and item under evaluation. |
| Quality | The degree to which a product or process meets its requirements, including those that must continue to hold through manufacturing and changes as well as its functional specifications. |
| Quality assurance | Activities that support confidence that quality requirements are met. Connect reviews, verification, process controls, inspections and change tracking to their evidence. |
| Availability | The ability to provide the required function when needed. Detection, recovery, repair and maintenance times affect availability alongside failure frequency. |
| Functional safety | Safety concerned with controlling hazards arising from malfunctioning safety-related systems. The automotive example relates the work to the scope, requirements and activities of ISO 26262. |
| Failure rate | A measure of failures per unit time. Specify operating conditions, time interval, failure modes and population. A fraction of failing test cases measures something different. |
| Mission profile | A description of operating environments and modes, the time spent in each and their repetition. Relate temperatures, voltages, operating time and startup counts to reliability or lifetime evaluation. |
| Qualification | Uses evidence from testing and analysis to establish conformity for a defined item, set of conditions and pass criteria. Relate component qualification evidence to the requirements of the complete product. |
| AEC-Q100 | A qualification framework based on stress tests for IC failure mechanisms. It addresses a different scope from functional safety development and verification or the safety of a complete ECU. |
| Environmental testing | Evaluates tolerance of electrical, mechanical, climatic and other loads in the intended environment. Separate physical environmental testing from varying inputs in RTL. |
| ECU (electronic control unit) | An electronic unit controlling a vehicle function. The teaching model combines protected commands with progress monitoring. It omits the CPU and the full vehicle bus. |
| E2E protection (end-to-end protection) | The transmitting and receiving ends use a CRC, identifier, sequence number, update deadline or other checks to detect corruption, misdelivery, duplication and loss. Assess conformance to a specific E2E profile separately. |
| Data ID | An identifier for the protected data. It can differ from the CAN arbitration ID. The example includes a 16-bit Data ID in the CRC input. |
| Alive counter | A number that advances on updates, allowing the receiver to check repetition and ordering. Specify wraparound, initialization and the treatment of missing updates. |
| Window watchdog | Checks for service that occurs too early as well as too late. Define the opening and closing boundaries and how to handle requests coincident with them. |
| Command freshness | A valid command must be refreshed within a specified deadline. The example renews the deadline when a checked command actually takes effect. Frame arrival alone is insufficient. |
| HARA (hazard analysis and risk assessment) | Identifies hazardous events and assesses their risks. Vehicle-level requirements cannot be determined from an isolated IP's test results alone. |
| ASIL (automotive safety integrity level) | An automotive functional safety integrity level. Mutants detected and functional targets hit in an exercise do not establish achievement of an ASIL. |
| FMEDA (failure modes, effects and diagnostic analysis) | Analyzes failure modes, their effects and diagnostics. It requires assumptions about failure rates, the fault population and diagnostic mechanisms. A simple test detection rate does not supply these inputs. |
| FTTI (fault tolerant time interval) | The minimum time from the occurrence of a fault until a hazardous event could arise if the safety mechanism did not intervene. Use it when assessing the time available for detection and the required fault response. |

See [Automotive verification guide](method/automotive-verification.md), [ISO 26262 overview](https://www.iso.org/publication/PUB200262.html) and [Faults and timing relationships](https://documentation.infineon.com/aurixtc3xx/docs/owq1745576218449). The exercise implements a command-update deadline. SecOC cryptographic freshness values use a different mechanism.

<a id="22-外部のdv環境"></a>

## 22. External DV environments

| Term | Meaning and verification checks |
| --- | --- |
| ISS (instruction set simulator) | Models instruction set behavior. For comparison with RTL, align the ISA, XLEN, CSR, exception, interrupt and memory assumptions, and record the model version and fork. |
| RVFI (RISC-V Formal Interface) | Exposes retired instructions and changes to register and memory state. It supports formal verification and simulation-based ISS comparison. Check implementation-specific extensions and comparison order. The example arranges retirement signals in this form for formal checking. [Small-scale runnable example](../examples/local-riscv-formal/README.md) |
| RISCV-DV | A framework for generating RISC-V instruction streams, including a SystemVerilog generator and Python run control. Check the selected generator's requirements separately from the tools that execute CPU RTL. |
| Tandem verification | Compares RTL instruction retirement with execution of a reference model. Specify the state being compared and how exceptions and interrupts are synchronized. Matching architectural effects does not require identical implementation cycles. |
| DVSim | Runs EDA flows and aggregates their results in projects such as OpenTitan. Its configuration selects tests, seeds and tools. Testplantool serves a separate role querying test plan metadata. |
| Testpoint (verification plan item) | An entry in OpenTitan's Hjson verification plan describing a feature, what to check and the associated tests. It is distinct from an SV coverpoint and from an executed test. Listing a testpoint does not establish that its requirement was met. |
| RVVI | Connects RISC-V instruction and state information to a reference model or another verification component. Check the RVFI signal conversion, API and libraries, and the conditions for enabling the model and comparison separately. |
| MPFR | A floating-point library supporting selectable precision and rounding. When using it as a reference, cross-check conversion to the target bit format, special values and exception flags. |
| MSHR | Tracks outstanding cache misses. Follow the request ID, destination, response and cancellation. Check for loss or mismatched responses when entries are reused or requests contend. |
| AVIP (accelerated VIP) | A name used by Mirafra and others. Examine the division between HDL-side BFMs and HVL-side classes, the modes supported, the component's role relative to the DUT and its run requirements. Measure acceleration separately. |
| PCPI (Pico Co-Processor Interface) | PicoRV32's coprocessor interface. Check the chosen configuration, request, wait, result and completion. Tests confined to the native memory interface do not cover PCPI. |

See [Reading public CPU, IP and VIP environments](method/open-source-dv-environments.md) and [RVFI specification](https://yosyshq.readthedocs.io/projects/riscv-formal/en/latest/rvfi.html). Follow a pinned revision of the source to see how configuration enables comparison, how TLM components connect and which reference model supplies expected results.

<a id="23-プロセッサ"></a>

## 23. Processors

These terms cover processor privilege, debug, memory ordering and arithmetic. For comparison methods including ISS, RVFI and tandem verification, see [Section 22](#22-external-dv-environments).

| Term | Meaning and verification checks |
| --- | --- |
| Public RISC-V test programs (riscv-tests) | Self-checking assembly programs exercise instruction behavior. External tests can reveal an interpretation error shared by a custom ISS and core. The example retrieves a pinned revision of the programs rather than bundling a copy. [Runnable example](../examples/local-riscv-official-tests/README.md) |
| Privilege mode / PMP | Privilege modes, such as machine and user mode, set the authority of an instruction. PMP provides physical memory protection. Check mode transitions, access faults and effective privilege under MPRV. [Core integration example](../examples/local-riscv-priv/README.md) |
| Debug mode / dcsr and dpc | Debug mode lets an external debugger halt the core and read or write state. The debug registers record the cause and configuration and the address for resumption. Check coincident halt requests, exceptions and interrupts. The example implements a teaching subset. [Runnable example](../examples/local-riscv-debug/README.md) |
| LR/SC / AMO | A load-reserved creates a reservation. A store-conditional can succeed only when the reservation remains valid. An AMO performs an indivisible memory read-modify-write. Verify what invalidates a reservation and rule out spurious SC success. [Runnable example](../examples/local-riscv-atomic/README.md) |
| Register renaming / free list / ROB | The rename map associates architectural registers with physical registers. The free list holds available physical registers and the reorder buffer holds instructions in retirement order. Check the conservation invariant that each physical register belongs to exactly one place. [Runnable example](../examples/local-rename-rob/README.md) |
| Floating-point rounding mode / exception flags | The rounding mode selects a representable result when the exact value cannot be represented. Exception flags identify invalid operations, overflow, underflow and inexact results. Test halfway cases, subnormals, NaNs and the sign of zero. [Runnable example](../examples/local-fp-adder/README.md) |
| mtime / mtimecmp / MTIP | RISC-V machine time and its compare value are 64-bit quantities. The machine timer interrupt is pending while the unsigned condition `mtime >= mtimecmp` holds. On a 32-bit bus, test the two accesses to each value, including torn reads and intermediate compare values during writes. [Runnable example](../examples/local-clint/README.md) |
| CLINT / ACLINT (MTIMER / MSWI) | Memory-mapped timer and machine software interrupt (MSIP) registers. ACLINT separates MTIMER and MSWI into two devices and defines compatibility with the SiFive CLINT layout. MTIMECMP has an unspecified value after reset. |
| Spurious interrupt | An unintended interrupt. It can arise from an intermediate value in a software update sequence even when the circuit is correct. Include the actual update sequence in the stimulus. [Interrupt verification workflow](method/interrupt-verification.md) |
| Interrupt claim / completion | A claim read returns the ID of the interrupt to service. A completion write reports the end of service. Check a source retriggering in the claim cycle and completion writes for out-of-range or non-in-service IDs. [Runnable example](../examples/local-plic/README.md) |
| Store buffering (SB) litmus test | A litmus test examines the allowed outcomes of a short program. In the store buffering test, two harts each store to one address and then load from the other's address. Both may read zero under RVWMO. A `fence w,r` or a stronger fence forbids this outcome. [Runnable example](../examples/local-rvwmo-litmus/README.md) |

See [Processor verification workflow](method/processor-verification.md) and [Arithmetic verification guide](method/arithmetic-datapath-verification.md).

<a id="24-通信の符号と信号処理"></a>

## 24. Line coding and signal processing

These terms cover communication line codes and signal-processing checks based on approximation or statistics. For guidance on choosing checks for arithmetic results, see [Arithmetic datapath verification guide](method/arithmetic-datapath-verification.md).

| Term | Meaning and verification checks |
| --- | --- |
| CAN arbitration / bit stuffing / error states | Multiple nodes share a bus. Bitwise arbitration on the identifier determines who transmits. Bit stuffing inserts a bit of opposite polarity after a specified run. Error counts drive transitions to error passive and bus-off. Check the bus bitstream, error signaling and counters. [Runnable example](../examples/local-can/README.md) |
| CAN FD (BRS / stuff count) | CAN FD carries up to 64 data bytes and BRS selects the faster bit rate. ISO CAN FD uses CRC17 up to 16 bytes and CRC21 for longer payloads. It includes the Gray-coded dynamic stuff count and parity in the CRC calculation and inserts fixed stuff bits in the CRC field. [Runnable example](../examples/local-canfd/README.md) |
| LIN break / protected ID / classic and enhanced checksums | A single-wire bus in which one node responds to the commander's header. The fields include a dominant break of at least 13 bits, a 0x55 sync byte, a six-bit ID with two parity bits, data and checksum. The classic checksum covers data alone. The enhanced checksum includes the protected ID. Both use end-around carry followed by inversion. [Runnable example](../examples/local-lin/README.md) |
| USB NRZI / bit stuffing | NRZI toggles the line state for 0 and holds it for 1. USB inserts a 0 after six consecutive ones, counting the last 1 of SYNC. Check stuffing violations, the CRC remainder and end-of-packet length independently at the receiver. [Runnable example](../examples/local-usb-linecode/README.md) |
| 8b/10b encoding / running disparity / comma | Encodes eight bits as ten to balance zeros and ones. Running disparity tracks the accumulated difference. A comma is a bit pattern used to locate a word boundary. Exhaustively check the codes at both disparities and the set accepted by the decoder. [Runnable example](../examples/local-linecode-8b10b/README.md) |
| PRBS / self-synchronizing scrambler | A PRBS is a pseudorandom bit sequence. A self-synchronizing scrambler advances state with transmitted data so the receiver can synchronize without the seed. Check acquisition, resynchronization, error propagation, the all-zero state and agreement between parallel and bit-serial implementations. [Runnable example](../examples/local-scrambler-prbs/README.md) |
| CORDIC / guard bits | CORDIC computes rotations or angles using iterative shifts and additions or subtractions. Extra low-order guard bits limit rounding error. Derive the error bound from the iteration count and width and check it separately from bit-exact agreement with the integer model. [Runnable example](../examples/local-cordic/README.md) |
| CIC filter / bit growth | A decimation filter built from cascaded integrator and comb sections. Its gain determines required word length. With sufficient final-stage width, intermediate stages can wrap and still produce the correct result. [Runnable example](../examples/local-cic-decimator/README.md) |
| Limit cycles / overflow oscillation | Rounding can sustain a small oscillation at zero input. Wraparound overflow can produce a large oscillation. Both depend on the rounding rule and whether arithmetic saturates or wraps. [Runnable example](../examples/local-iir-biquad/README.md) |
| Statistical pass/fail criteria (acceptance region) | Tests a quantity that varies from run to run, such as an error rate, against a predefined acceptance region. Decide the unit of independent trials, trial count and probability of falsely rejecting a correct circuit before running the test. [Runnable example](../examples/local-fec-ber/README.md) |

See [Arithmetic datapath verification guide](method/arithmetic-datapath-verification.md), [Bus protocol verification guide](method/bus-protocol-verification.md) and [Automotive verification guide](method/automotive-verification.md).

<a id="25-セキュリティと機能安全"></a>

## 25. Security and functional safety

These terms cover the verification of protection circuits and safety mechanisms for handling faults. For identifying assets and threats, see [Security verification guide](method/security-verification.md).

| Term | Meaning and verification checks |
| --- | --- |
| Code distance in state encoding / complemented copy | Code distance is the minimum number of differing bits between valid state encodings. Complementary duplication stores a counter alongside its bitwise inverse. With a minimum state-code distance of at least 3, a one-bit flip cannot produce a different valid state and can be detected. The exercise excludes faults of two or more bits from its guarantee. [Runnable example](../examples/local-fsm-hardening/README.md) |
| Noninterference / declassification policy table | For two runs that differ only in secret values, noninterference requires equal public observations. The policy table states which outputs may depend on a secret and in which states. This check does not quantify leakage from an explicitly permitted output. [Runnable example](../examples/local-secret-flow/README.md) |
| Fault injection campaign (population, exclusions and denominator) | Inject faults from a defined list, classify the outcomes and calculate detection rates. State the population, justify exclusions for structurally ineffective faults and give the denominator used. [Runnable example](../examples/local-fault-campaign/README.md) |
| Health tests (repetition count / adaptive proportion) | Online health checks monitor runs of identical values and the count of one value within a window. Suppress output when a cutoff is exceeded. Choose cutoffs from the required false-alarm probability. [Runnable example](../examples/local-trng-health/README.md) |
| Zeroization / data-independent timing | Erase keys and intermediate state. Check that the execution time and sequence of control signals are independent of keys and data. A two-copy comparison can prove the property and detect shortcuts possible only for particular values. [Runnable example](../examples/local-aes/README.md) |
| Secure boot / hardware gating | Verify the image before execution. Hardware gates release instruction fetch, key access and debug according to the verification result. Test with an incorrect ROM as well as a correct one, because correct software can conceal a gating defect. [Runnable example](../examples/local-secure-boot/README.md) |

See [Security verification guide](method/security-verification.md), [Automotive verification guide](method/automotive-verification.md) and [Aerospace verification guide](method/aerospace-verification.md).

<a id="26-再利用試作検証の管理"></a>

## 26. Reuse, prototyping and verification management

These terms cover reuse of test intent, observation on prototypes and silicon, and verification closure decisions.

| Term | Meaning and verification checks |
| --- | --- |
| Scenario model (actions, resources and constraints) | Models test intent as actions, shared resources and ordering constraints. Generate block-level stimulus and a SoC test from the same model and compare both against the same expected result. [Runnable example](../examples/local-portable-scenario/README.md) |
| Virtual platform (TLM-2.0) | A fast transaction-level circuit model that can run software early. Events coinciding on one clock edge and cycle-level waits may be absent from the model. [Runnable example](../examples/local-tlm-platform/README.md) |
| Latency-insensitive stream comparison | Compare the order and contents of output items independently of their precise clock cycles. Implementations with different pipeline depths can share a reference stream. Monitor ready/valid protocol rules separately. [Runnable example](../examples/local-latency-insensitive-compare/README.md) |
| Synthesizable self-checking testbench / on-chip observability | Implements stimulus, signature generation and the verdict in hardware so the test can run on the chip. If only a pass/fail bit is externally visible, its detection capability differs from a simulation that can inspect all signals. [Runnable example](../examples/local-synth-testbench/README.md) |
| Trace buffer (pre-trigger and post-trigger windows) | Records internal signals on chip over windows before and after a trigger. Read out the trace and convert it into simulation inputs starting from a point with known state. [Runnable example](../examples/local-trace-buffer/README.md) |
| Conservation invariant for buffer management | Every buffer is free or belongs to exactly one queue. Checking this invariant detects leaks and double frees. [Runnable example](../examples/local-buffer-manager/README.md) |
| OTP (one-time programmable memory) | Once programmed, a bit cannot be restored. Verify programming order (data before lock), majority voting and interruption of programming by power loss. [Runnable example](../examples/local-otp-fuse/README.md) |
| Token bucket / interval bound | A token bucket limits admission using a balance replenished at a fixed rate. An interval bound limits how much may pass in any interval. It detects excessive admission. Additional checks are needed to detect too little traffic. [Runnable example](../examples/local-rate-limiter/README.md) |
| Closure metrics / flaky results / escaped defects | Closure metrics track progress toward finishing verification. Flakiness means the same plan alternates between passing and failing. An escape is a defect discovered after verification. [Procedure](method/verification-metrics-and-closure.md) |

See [Hardware/software integration verification guide](method/hw-sw-integration-verification.md), [Prototyping and post-silicon validation](method/prototyping-and-post-silicon.md) and [Verification metrics and closure](method/verification-metrics-and-closure.md).

<a id="27-dramとメモリサブシステム"></a>

## 27. DRAM and memory subsystems

These terms cover DRAM controllers and memory subsystems with a PHY and start-up software. The names of the limits are those commonly used for DDR SDRAM. The device specification defines their values.

| Term | Meaning and verification checks |
| --- | --- |
| Bank / row / row hit and row conflict | An independent part of a DRAM / the line of storage of which each bank can open one at a time / access to the row that is open, or to another row, which requires closing the first. Check the bank state at each command. [Runnable example](../examples/local-dram/README.md) |
| ACT / PRE / REF | Commands that open a row, close it, and periodically restore the stored data. ACT needs a closed bank. REF needs all banks closed. [Runnable example](../examples/local-dram/README.md) |
| Bank group (tCCD_S, tCCD_L and others) | A set of banks. The spacing of consecutive commands is shorter between different groups (_S) and longer within one group (_L). Test both combinations down to the exact limit. [Runnable example](../examples/local-dram-burst/README.md) |
| tRCD, tRP, tRAS, tFAW and others | The minimum spacing between two commands. tFAW runs from an ACT to the fourth ACT after it. Judge by differences of absolute time, and test the check with a sequence that breaks the limit by one clock. [Runnable example](../examples/local-dram-burst/README.md) |
| Mode register / CL and CWL | Settings written to the device during start-up / the clocks from a read or write command to the first data. If the device model obeys its own values, a mismatch with the controller becomes a data error. [Runnable example](../examples/local-dram-burst/README.md) |
| DFI / PHY / training | The interface specification between controller and PHY / the circuit that produces the signals at the pins / the procedure that aligns the time at which data is captured. This repository has no runnable example. [Guide](method/dram-verification.md#1-define-the-verification-boundary) |
| Address map | The rule that divides a bus address into bank, row and column. If writes and reads use the same wrong map, the data still looks correct, so compare the location of each command with the specification. [Runnable example](../examples/local-dram-burst/README.md) |
| Judging rules, data and progress | A way to check a circuit for which more than one command sequence is correct. It separates the rules for spacing and state, the values read, and completion within a deadline. [Guide](method/dram-verification.md#2-judge-rules-data-and-progress-separately) |

See [Verifying DRAM controllers and memory subsystems](method/dram-verification.md) and [Verifying memories](method/memory-verification.md).

<a id="表記の参考資料"></a>

## Terminology references

The Japanese edition uses トランザクション for a bus transaction and リグレッション for regression testing after a change. The terminology also draws on [Japanese guide to transactions and performance verification](https://www.cadence.com/ja_JP/home/for-testing-only/newsoc/2021/may/volume34/issue2.html) and [Japanese guide to verification environments and regression](https://www.cadence.com/ja_JP/home/soc/2020/oct/volume33/issue1.html) from Cadence and [Japanese materials on verification, debug and coverage](https://www.synopsys.com/ja-jp/verification/debug.html) from Synopsys.
