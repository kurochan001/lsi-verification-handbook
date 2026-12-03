# Planning formal verification, proving properties and assessing closure

[日本語](formal-verification.ja.md)

This guide expands Section 9.12 of the [General verification procedure](spec-to-verification-method.md). Break the specification into properties and prove them with explicit environmental assumptions, initial states, abstractions, and target configurations. Distinguish bounds within which no counterexample was found from properties proved without a depth limit. Track requirements left outside the proof.

The following procedure was developed for this repository. The interrupt code is a small explanatory model. It provides no product IP application results. The last section records the checks run on this code and their limits.

See also [FIFO formal verification example using open tools](../../examples/local-fifo-formal/README.md). Install the pinned tools in a temporary virtual environment. Use separate tasks for control proofs, bounded data checks, reachability, and checks for mutants and overly strong assumptions.

<a id="1-何をフォーマル検証で確認するか"></a>

## 1. What formal verification establishes

Formal verification examines stated properties over the inputs and state transitions permitted by a model. Each conclusion is conditional on the model, assumptions, initial states, and configurations used. When reporting coverage of all inputs, state what the assumptions permit and which behavior the proof addresses.

| Method | Question | Scope to record |
| --- | --- | --- |
| Formal property verification (FPV) | Does the assertion derived from the requirement hold? | Target requirement, property, assumptions, initial state, and model |
| Reachability checking | Is there a path to the required state or event sequence? | Cover target, witness trace, and search bounds |
| Equivalence checking | Do the designs before and after a change agree, or do the RTL and netlist agree? | Reference and candidate designs, correspondence points, initialization, modes, and X handling |

A passing equivalence check alone cannot establish whether the reference meets its specification. Distinguish preserving behavior through synthesis or an ECO from establishing that the behavior implements a requirement correctly. The [Official EQY documentation](https://yosyshq.readthedocs.io/projects/eqy/en/latest/) also covers equivalence checking.

Start with a small, well-defined state space and expected behavior, such as register update priority, FIFO boundaries, arbiter mutual exclusion, request/response matching, exceptions, or reset recovery. Plan partitioning and abstraction if data width, memory, or long histories make proof difficult. For open items, retain their priority and any alternative verification.

Assign formal, UVM, and randomized verification responsibilities per requirement. Map each method to the requirements register. For example, prove control invariants formally and use simulation for long scenarios involving a real bus, software, or multiple IP blocks. A UVM test or sequence cannot simply be used as direct input to a formal harness.

<a id="2-要求から証明計画を作る"></a>

## 2. Build a proof plan from requirements

Separate the requirements into at least the following classes.

- **Safety** describes what must never happen. Examples include loss of mutual exclusion, lost or duplicated data, and illegal state updates. A finite counterexample can demonstrate a violation.
- **Bounded response** requires, for example, completion within N cycles after acceptance. A monitor that checks the deadline can express this as a safety property. Derive the acceptance condition and the handling of reset or cancellation from the specification.
- **Liveness** requires eventual completion without specifying a deadline. A bounded search that finds no violation cannot prove it. Use a method that accounts for indefinitely stalled paths, fairness, and assumptions about progress by clocks and peers.
- **Coverage target** include reset release, assertion antecedents, boundary conditions, concurrent operations, and recovery after an error. Pair them with assertions to find out whether the conditions being checked are possible.

Separate the environmental fairness assumption that the peer eventually asserts ready from the DUT guarantee that it eventually responds. Assuming the DUT guarantee itself would make the proof circular. Eventual completion and completion within N cycles are different requirements. Preserve the specified obligation without introducing a convenient bound or fairness condition.

For every proof item, record the requirement ID and revision, configurations and parameters, top and instances, assertion and cover labels, clock, acceptance/completion/cancellation conditions, assumptions, initial states, abstractions, method, and closure criteria. Review which proof item checks each condition in the requirement. Use properties that diagnose reset values, normal operation, races, holding, and notification separately.

<a id="3-環境の仮定と初期状態を管理する"></a>

## 3. Manage environmental assumptions and initial states

### 3.1 Identify the source and owner of every assumption

For each assumption, record its ID, expression, signals, interval, source requirement, rationale, owner, integration check, and reviewer. For example, an IP proof may assume its bus initiator follows the protocol. Check that the connected initiator honors that protocol at SoC integration. An IP-level proof still requires its integration assumptions to be discharged.

Distinguish the following uses of constraints.

- A constraint defining inputs legal under the specification.
- A contract at a proof partition boundary that relies on the result of another proof.
- A restriction to one operating mode. In this case, keep the other modes as separate items.
- A constraint introduced solely to reduce computational complexity. Show that it preserves all legal behavior before using it to support a conclusion for the whole design.

Check that forcing DUT outputs correct, prohibiting concurrent inputs, or assuming a FIFO never fills does not exclude the conditions under test. An environment that excludes input violations cannot check a required error response to them. Plan separate checks that permit those violations.

### 3.2 Specify reset and history

Distinguish power-on states, states before reset, and states reachable after reset. Leave uninitialized registers unconstrained unless the design specifies a value. If the guarantee begins only after reset, state what the environment must do to establish reset and where the guarantee starts.

Map synchronous and asynchronous resets, polarity, width, release, reassertion, partial reset, and warm reset to the target configurations. An initial-reset assumption does not automatically prohibit later resets. If assertions are disabled during reset, check reset values and post-release behavior separately.

When using `$past`, establish that the required history exists. History from before the first cycle is unavailable as a valid observation. The [YosysHQ formal verification syntax](https://yosyshq.readthedocs.io/projects/sby/en/stable/verilog.html) describes assume, assert, cover, and the history functions.

### 3.3 Check for vacuous passes and overconstraint

Under the same configuration, assumptions, and initial states, run covers for reset release, assertion antecedents, required completion paths, boundaries, and races. Look for contradictory constraints, permanent reset, assumptions that prohibit an antecedent, or connections that fix a condition to a constant. Progressively removing assumptions can help diagnose overconstraint.

Reaching some covers alone cannot validate the assumptions. Review each assumption's source and check whether it excludes legal input classes or timing relationships. Failure to reach a cover at the chosen depth alone cannot establish that it is unreachable under the specification.

<a id="4-モデル抽象化証明の分割"></a>

## 4. Models, abstraction, and proof partitioning

### 4.1 Check model elaboration

Save source files, includes, macros, parameters, top, black boxes, and clocks. Inspect the elaborated hierarchy and property list. Check for missing checkers, undriven inputs, constant propagation, and assertions removed or disabled. A run with zero properties cannot count as a successful proof. Check the selected front end's support for SVA and bind.

A single-clock synchronous model cannot establish results for arbitrary cross-clock relationships or asynchronous reset. For multiple clocks, specify how model time steps represent phase, frequency, clock stops, and restarts. Distinguish a proof in a two-state model from checks of X/Z and X propagation. Plan structural and protocol checks of CDC/RDC and physical assessment of metastability alongside Section 14.2 of the general method.

### 4.2 Document the direction and justification of an abstraction

One approach to safety proof uses an abstract model containing all behavior that the implementation permits. If the property holds even with the additional behavior and the implementation-to-model correspondence is established, the result can carry over to the implementation. A trace reached in the abstract model can nevertheless be impossible to reproduce in the implementation. For a liveness property, explain why the transformation preserves it, accounting for additional waiting paths and fairness conditions.

Reducing memory size or counter width, or replacing a datapath, requires justification. For example, when an arbitrary symbolic address represents a memory, document how read/write relationships, same-address conflicts, and data consistency are preserved and why the result generalizes.

When black-box outputs take arbitrary values, check how the model handles their independence and temporal relationships. Replacing signals with constants reduces behavior. Limit conclusions to the restricted scope. Unreachability in an abstract model supports unreachability in the implementation only if the model includes the relevant implementation behaviors.

<a id="43-assume-guaranteeの仮定と保証の依存関係を確認する"></a>

### 4.3 Check dependencies between assumptions and guarantees

Replacing an internal signal with an arbitrary input at a cutpoint can create combinations unreachable in the implementation. If a relationship must be assumed at the cutpoint, register a separate proof of that relationship in the original implementation. For each auxiliary invariant, show that it holds in the initial states and that transitions preserve it.

For each partition, record its assumption A, guarantee G, the ID and revision of the proof that discharges A, and the integration context. A circular dependency in which A's proof assumes G and G's proof assumes A is insufficient to close either obligation. If a dependency is incomplete or obsolete, keep the higher-level result open. Defining several SBY tasks alone does not track whether these proof dependencies are complete. Reconcile dependencies in the proof register or runner.

The [Assume–guarantee example](../../examples/local-compositional-formal/README.md) assumes the sender's hold guarantee to prove the interconnect alone, then uses the resulting guarantee as an assumption when proving the receiver. Form each assumption/guarantee pair by changing the role of the same statement, and check the pairing in the register. Run covers under the same configuration and assumptions as each proof, inspect counterexamples with assumptions removed and results with mutations, and check the dependency register for missing entries, version mismatches, cycles, and undischarged assumptions. A direct proof of the combined implementation provides an independent cross-check alongside the component proofs. The example establishes neither automatic derivation of arbitrary contracts nor a general speedup from partitioning.

<a id="5-実行方式と結果を読み分ける"></a>

## 5. Interpret results by proof method

| Result or method | What it establishes | Further checks |
| --- | --- | --- |
| No counterexample in BMC | No violation was found from the initial conditions through the specified finite depth | Safety beyond that depth remains unproven |
| Completed k-induction proof | The property holds by its base case and induction step | Induction depth, auxiliary invariants, and scope of assumptions |
| Completed proof with PDR/IC3 or a similar engine | The target safety property holds under the model and assumptions | Final engine verdict, target properties, and scope of proof |
| Cover reached | A concrete path reaches the target | Correspondence to the implementation, meaning of the cover target, and assertion results |
| Cover unreached | This run produced no path to the target | Whether a finite search missed the target or unreachability was proved |
| Counterexample or FAIL | The target model has a candidate violation | Whether it is a reachable implementation counterexample or a candidate produced by abstraction or the induction step |
| Unknown, timeout, error, or interruption | The proof is incomplete | Cause, extent of the search, and next action |

A failed induction step can start from a state unreachable from reset. Distinguish it from a base-case counterexample and investigate missing invariants or partition boundaries. Preserve reachable conditions that expose defects instead of assuming them away to make the proof pass.

A PASS has a different meaning in SBY's `bmc`, `prove`, and `cover` modes. When k-induction completes in `prove`, `depth` configures the proof search. The conclusion extends beyond that depth. Increasing the depth of `bmc` alone always leaves a bounded result. [SBY configuration format](https://yosyshq.readthedocs.io/projects/sby/en/stable/reference.html)

Have the runner inspect the task, mode, and final result for each property. When a tool accepts FAIL or another status as the expected result, process exit code 0 alone cannot establish that a property was proved. Before accepting results from multiple engines or partial runs, reconcile the targets, inputs, and assumptions.

### Interpret PASS by method and scope

A passing proof, bounded check, and cover search provide different evidence.

```mermaid
flowchart TD
  accTitle: Interpret PASS by method and scope
  accDescr: A passing proof, bounded check, and cover search provide different evidence.
  R["Check the task result and engine completion"] --> P["prove completes an inductive or other proof"]
  R --> B["BMC finds no counterexample through the chosen depth"]
  R --> C["cover finds a path to the target"]
  P --> S["Report the configuration, assumptions, initial state, and abstraction"]
  B --> S
  C --> S
  U["UNKNOWN, TIMEOUT, or incomplete"] --> N["Retain a distinct status for each incomplete result"]
```

Report only the properties actually proved. A completed prove task alone does not cover the entire specification. Review the target properties and assumptions and check reachability separately.


## 6. Analyze counterexamples and feed them back into verification

1. Inspect the first failing label, time, antecedent, preceding state, inputs, and reset. Check for a one-cycle error in sampling or history.
2. Classify the cause as an RTL defect, property error, missing or incorrect environmental assumption, spurious counterexample from abstraction, or configuration/tool issue. Open a specification issue if the required behavior is undecided.
3. Check for a path from an initial state. Concretize the trace or search further to determine whether a candidate from abstraction or induction corresponds to a product defect.
4. For a counterexample legal in the implementation, retain the inputs and initialization. When appropriate, turn it into a directed simulation test to reproduce it. Check the expected result independently against the specification.
5. After a fix, rerun the original proof, related covers, dependent proofs, and simulation regression. Passing only the counterexample replay leaves the broader checks open.

Justify assumption changes against the specification and review the behavior they exclude and their effect on other verification items. Retain counterexample and cover traces with the RTL, harness, assumptions, and tool revisions.

## 7. Interrupt example: proving and covering concurrent operations

Use the following example specification, consistent with the [Cross coverage](feature-interaction-verification.md) and [SVA](sva-verification.md) guides. An event sets PEND, a W1C operation clears it, and set takes priority if both are accepted together. PEND holds when neither operation occurs. IRQ is the logical AND of PEND and IRQ_EN. Set priority is specific to this example. W1C by itself does not prescribe it.

This example uses a **single-clock, synchronous-reset, two-state model**. Assume reset on the first rising edge and leave subsequent inputs and resets free. PEND has no initial value. Only `past_valid` is initialized for history tracking. Pre-reset output guarantees, asynchronous reset, bus acceptance, and a production CSR implementation are outside the scope.

Save the following as `irq_formal.sv`. For brevity, the RTL and checks share a module. For a product, connect a harness to the actual RTL and independently review the specification-derived properties.

```systemverilog
module irq_formal (
  input wire clk, rst_n, event_accept, clear_accept, irq_en
);
  reg pend;
  wire irq = pend && irq_en;
  always @(posedge clk) begin
    if (!rst_n) pend <= 1'b0;
    else if (event_accept) pend <= 1'b1;
    else if (clear_accept) pend <= 1'b0;
  end

  reg past_valid = 1'b0;
  always @(posedge clk) begin
    past_valid <= 1'b1;
    if (!past_valid) as_initial_reset: assume (!rst_n);
    if (past_valid) begin
      if (!$past(rst_n)) ap_reset: assert (!pend);
      else begin
        if ($past(event_accept && clear_accept))
          ap_set_wins: assert (pend);
        if ($past(event_accept && !clear_accept))
          ap_set_only: assert (pend);
        if ($past(!event_accept && clear_accept))
          ap_clear_only: assert (!pend);
        if ($past(!event_accept && !clear_accept))
          ap_hold: assert (pend == $past(pend));
      end
      ap_irq: assert (irq == (pend && irq_en));
      cp_release: cover (rst_n);
      cp_collision: cover (rst_n && event_accept && clear_accept);
      cp_collision_result: cover ($past(rst_n && event_accept && clear_accept) && pend);
    end
  end
endmodule
```

Compare PEND sampled at each rising edge with operations accepted at the previous rising edge. Even if reset is active now, check the preceding operation's result. `ap_reset` checks the reset update at the next observation. This also covers checks that disabling all assertions during reset would suppress. In this small model, `ap_irq` checks only a wiring expression. A product's notification path needs separate evidence.

Save the following as `irq.sby` in the same directory. With SBY, Yosys, yosys-smtbmc, and Z3 available, run `sby irq.sby bmc`, `sby irq.sby prove`, and `sby irq.sby cover` separately.

```ini
[tasks]
bmc
prove
cover

[options]
bmc: mode bmc
prove: mode prove
cover: mode cover
depth 8

[engines]
smtbmc z3

[script]
read -formal irq_formal.sv
prep -top irq_formal

[files]
irq_formal.sv
```

This example uses Yosys formal immediate assertions and `$past`. Check front-end support before using the concurrent assertions from the [SVA checker](sva-verification.md#5-example-of-event-and-w1c-priority) unchanged.

These three covers check reachability of reset release, the concurrent event, and its result. The covers do not enumerate the [12 cross-verification targets](feature-interaction-verification.md) or the [16 covergroup targets](functional-coverage.md). To check those targets formally, add history and covers for each target's initial PEND, IRQ_EN, and acceptance order. Use the same assumptions as the corresponding assertions.

**Each task asks a different question about the same model**

```mermaid
flowchart TD
  accTitle: Three checks of the formal interrupt model
  accDescr: bmc searches for violations through depth 8, prove attempts an induction proof, and cover seeks paths to three reachability targets.
  M["irq_formal contains RTL, assert, assume, and cover"] --> B["bmc searches for counterexamples through depth 8"]
  M --> P["prove attempts an unbounded safety proof"]
  M --> C["cover searches for paths to three targets"]
  B --> BR["PASS means no counterexample through the specified depth"]
  P --> PR["PASS means both the base case and induction step hold"]
  C --> CR["PASS means all three targets were reached"]
```

The figure shows the SBY configuration from Section 7 and the meaning of PASS for each task. Record FAIL, unknown, and timeout using the classifications in Section 5. Save results obtained with a different search depth or model as separate run configurations.

### Scope of the recorded run

On 2026-10-25, the two code blocks above were saved in a temporary directory and run with YoWASP Yosys 0.70 (`28ba3cb92`, package `yowasp-yosys==0.70.0.0.post1259`), its bundled SBY and smtbmc, and Z3 5.3.1. The temporary environment obtained the then-current Z3 version on that date. The runnable verification example pins a different version, 4.15.3. SBY reported `unknown SBY version`, so the package version is recorded instead. The normal model produced the following results.

- `bmc` found no counterexample through depth 8.
- `prove` passed an unbounded proof of the model's six assertions after both the base case and induction step succeeded.
- `cover` reached all three targets and generated traces.

Temporary copies also exercised a faulty clear-priority implementation, an assumption prohibiting the conflict, and an assumption holding reset active permanently. The checks below use those results. These runs provide no evidence for product IP, multiple clocks, X/Z, liveness, or validity of abstraction and partitioning.

The equivalent commands using YoWASP follow. The native versions of these tools were not tested for this run.

```sh
uv tool run --from yowasp-yosys==0.70.0.0.post1259 yowasp-sby \
  --yosys yowasp-yosys --smtbmc yowasp-yosys-smtbmc \
  --witness yowasp-yosys-witness --sequential irq.sby
```

<a id="8-証明対象の漏れと不具合の検出力を確認する"></a>

## 8. Check for missing proof obligations and assess defect detection

Proving every written property leaves unspecified or unrepresented requirements unverified. Review traceability in both directions, observation points for state, data, and notifications, and applicability by configuration. Tool-provided cones of influence and proof coverage can aid diagnosis. Keep tool-specific percentages distinct from specification requirement coverage.

Inject small faults to check whether the proof detects the intended defects. The interrupt example produced the following results.

- **Change to clear priority**. BMC produced a counterexample for `ap_set_wins`, and `prove` also failed. The checks detected the precedence error.
- **Add an assumption to the faulty design prohibiting a simultaneous event and clear**. BMC and `prove` passed, but the conflict and result covers remained unreached at depth 8, and the `cover` task failed. The assumption excluded a required conflict. The model must remain open.
- **Hold the correct model in permanent reset**. `prove` passed, but all three covers remained unreached at depth 8 and the `cover` task failed. This result provides no evidence that requirements were checked after reset was deasserted.

In each case, the cover search reported an unreached target at finite depth. It produced no unbounded proof of unreachability. For these examples, the added assumption explicitly shows why the behavior was excluded. For an unreached target, examine assumptions, model, and target before deciding its disposition.

When investigating functional coverage gaps formally, map the original bin, cross, and sampling conditions to a reachability target. Use a cover trace to guide directed or random tests. A separate simulation covergroup database requires its own sampled evidence. Excluding an item as unreachable requires justification and review that the model and assumptions cover the intended implementation scope.

## 9. Connect proofs to the requirements register and evidence

The following is an **example plan awaiting execution** for a product IP. It records neither the run from Section 7 nor a format directly accepted by the current matching kit.

```json
{
  "requirement_id": "IRQ-PEND-EVENT-W1C-PRIORITY",
  "requirement_revision": 1,
  "configuration": "irq-base",
  "formal_top": "irq_formal",
  "property": "ap_set_wins",
  "covers": ["cp_release", "cp_collision", "cp_collision_result"],
  "assumption_ids": ["IRQ-ENV-INITIAL-SYNC-RESET"],
  "initial_state": "pend unconstrained; reset at first posedge",
  "clock_model": "single-clock synchronous",
  "abstraction_ids": [],
  "proof_dependencies": [],
  "planned_mode": "prove",
  "engine": "smtbmc z3",
  "induction_depth_limit": 8,
  "run_ids": [],
  "status": "not_run"
}
```

For each run, save the input manifest and hashes, sources and harness, assumption register, configuration, property bindings, tool and solver versions, commands, mode, depth, time and memory limits, final verdict, logs, counterexamples, and cover traces. For partitioned proofs, also link results for dependencies. Reassess the impact of changes to assumptions, resets, abstractions, and tools as well as to requirements or RTL.

## 10. Closure criteria

For each requirement and configuration, check at least the following.

1. Required properties and cover targets address every condition in the requirement, and the relevant checkers are confirmed to be bound and enabled.
2. Assumptions, initial states, clocks and resets, model, abstraction, and partition justifications have been reviewed, and there is a way to verify assumptions at integration.
3. The required proofs completed using the planned methods. Every item requiring an unbounded proof has one. A BMC run with no counterexample leaves this obligation open.
4. Mandatory antecedents, paths, and boundaries are reached under the same assumptions, or the reason for an unreached, unreachable, or inapplicable item is individually justified.
5. Auxiliary invariants and proof dependencies are valid for the same scope, with no unresolved cycles, incomplete results, or obsolete results.
6. Counterexamples, unknowns, timeouts, errors, and unexecuted tasks stay out of the pass count. Each incomplete item identifies the remaining risk, alternative verification, owner, and deadline.
7. Evidence exists for the final revision, and the required contributions from simulation and other analyses are complete.

Report target requirements and configurations, proof methods, assumptions and bounds, finite-search-only results, failures, unexecuted items, and inconclusive results alongside the count of completed proofs. Compute the proportion of properties proved separately from the requirement pass rate. Record accepted exceptions separately from completed technical proofs and link them to the [Sign-off record](../templates/signoff-record.md).

## 11. Primary sources

- [YosysHQ SBY configuration format](https://yosyshq.readthedocs.io/projects/sby/en/stable/reference.html) was used to check modes, depth, engines, expected results, and task configuration.
- [YosysHQ Verilog syntax for formal verification](https://yosyshq.readthedocs.io/projects/sby/en/stable/verilog.html) documents immediate assert, assume, and cover statements, initial state, and history functions.
- [YosysHQ SVA front-end documentation](https://yosyshq.readthedocs.io/projects/sby/en/stable/verific.html) describes supported features by front end.
- [YosysHQ EQY](https://yosyshq.readthedocs.io/projects/eqy/en/latest/) documents equivalence checking.
- [YoWASP](https://yowasp.org/) distributes the tools used in the recorded run.

The proof and assumption registers, procedure, interrupt code, and fault-injection cases were developed for this repository.

## AHB and AXI examples to run locally

The [AHB-Lite and AXI4-Lite formal examples](../../examples/local-bus-formal/README.md) use actual RTL for safety proofs of acceptance, response, and hold behavior, data BMC at default depth 12, normal reachability, counterexamples for four mutations, and diagnosis of an overconstraining permanent-reset assumption. The auxiliary induction invariants are themselves asserted and proved. An arbitrary constant selects the tracked word to express a data check over all registers. The data-value result remains limited to the finite depth.

Each of three AHB configurations and two AXI configurations runs nine tasks. Formal targets and simulation coverage are reported separately. The formal scope is single-clock, two-state, with reset observed at clock edges. Run the examples in a temporary local virtual environment.

The [Additional APB bridge](../../examples/local-bus-bridge/README.md) and the [AXI4 burst and ID example](../../examples/local-axi4/README.md) use different RTL from the 45 tasks above. Limit the cited proofs and BMC results to the circuits actually checked. A [Separate runner](../../examples/local-bus-validation/README.md) checks X behavior, short asynchronous pulses, and performance.

The [New AXI4 formal example](../../examples/local-axi4-formal/README.md) runs 18 tasks under a separate plan. The control proof overapproximates read data. The data BMC uses the actual memory and serialized inputs. The depth-12 data comparison and a witness for concurrent acceptance leave arbitrary concurrent data sequences without an unbounded proof.

The [FIFO equivalence example](../../examples/local-equivalence/README.md) compares the cycle-level contracts of two RTL designs in an SBY miter with common inputs. It also proves the auxiliary invariants as assertions. Equivalence and conformance to a specification are distinct properties. Two implementations can agree when the reference is wrong. Combine equivalence checking with functional verification.

The [Completion deadline example](../../examples/local-progress/README.md) assumes the receiver raises READY within a specified bound, then proves request-acceptance and completion deadlines as unbounded safety properties. Separate tasks prove safety without the READY deadline assumption and demonstrate a deadline violation when READY stalls. This leaves general LTL liveness and unconditional eventual completion outside the proof.

The [Counterexample replay in simulation](../../examples/local-formal-replay/README.md) uses newly generated Yosys witnesses for four FIFO mutations at depths 2 and 4. It checks initial reset, clocks, and input widths, drives only top-level inputs, and leaves internal state unforced. It also compares an independent queue and reference RTL. The mutant must reproduce the same violation and the correct RTL must pass. Replay checks correspondence to simulation within the existing proof scope.

Later formal examples include [Instruction decoder](../../examples/local-riscv-decoder/README.md), [Divider](../../examples/local-divider/README.md), [Top-K selection](../../examples/local-topk/README.md), [Connectivity](../../examples/local-connectivity/README.md), [Constant-time comparison](../../examples/local-constant-time/README.md), [Proving unreachability for coverage gaps](../../examples/local-coverage-unreachable/README.md), [RTL-to-netlist equivalence](../../examples/local-lec-netlist/README.md), [Formal checks of instruction retirement](../../examples/local-riscv-formal/README.md), [Register renaming, free list, and ROB](../../examples/local-rename-rob/README.md), [Floating-point adder](../../examples/local-fp-adder/README.md), [Checking data integrity by tracking a single item](../../examples/local-formal-data-integrity/README.md), [Generating and proving register properties](../../examples/local-register-formal/README.md), [Prove values are defined after reset](../../examples/local-reset-x-formal/README.md), and [Long-running counter](../../examples/local-long-counter/README.md). Check each README for its proof scope, including bounded versus unbounded results and any reduced configuration.

## Verify eventual progress under fairness without a fixed deadline

The [Two-requester arbitration example](../../examples/local-liveness/README.md) checks that request 1 eventually completes in an environment that offers infinitely many enable opportunities, with no limit on the length of an enable stall. It uses a liveness-to-safety transformation that snapshots the entire state and checks for a fair cycle without completion. ABC PDR proves the resulting property without a depth bound. The example also checks an independent finite graph.

It replays three counterexamples from actual inputs: permanent stall without fairness, starvation under fixed priority, and request loss. The proof assumes initial reset, two-state operation, a single clock, and a fixed configuration. The transformation is specific to this property. A cover observing a 16-cycle wait is a separate finite reachability check. Use the example to distinguish the methods and depth guarantees of proof and reachability.
