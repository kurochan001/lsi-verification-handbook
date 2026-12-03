# Verification with SVA assertions and cover properties

[日本語](sva-verification.ja.md)

This guide expands section 9.10 of [General verification procedure](spec-to-verification-method.md). Use SystemVerilog Assertions (SVA) to express a requirement in terms of a clock, conditions, timing, and expected results, then check it in simulation and formal verification. The following is a proposed workflow for this repository. The code illustrates checker patterns. It has not been applied to product IP or formally proved as a standalone deliverable.

## From visual checks to regression

[Replacing waveform inspection with assertions](assertion-based-regression.md) explains how to turn pass/fail decisions made by waveform inspection into executable regression checks. State the requirements and timing explicitly. Exercise normal behavior, violations, missing antecedents, disabled checkers, and observations before termination, then connect the verdict to exit status and JUnit. Use [Record template](../templates/assertion-migration.md) together with [Runnable interrupt example](../../examples/local-sva/README.md).

The sections below cover writing properties, sampling, applying checkers, validating detection capability, and deciding when checks are complete.

<a id="1-assertassumecoverの役割"></a>

## 1. Roles of assert, assume, and cover

| Construct | How this procedure uses it | How to interpret the result |
| --- | --- | --- |
| `assert property` | Check a condition or timing relationship the DUT must satisfy | Distinguish a simulation without failures from one that exercised the required conditions |
| `assume property` | Constrain environmental inputs or assumptions in formal verification | The proof holds under its assumptions. Keep DUT guarantees out of environmental assumptions |
| `cover property` | Observe a required event or timing relationship, or search for a formal path that reaches it | A single reachable path does not establish correctness on every path |
| Coverpoints and crosses in a covergroup | Classify and measure values, states, and combinations | Define the time window and association with a given case at the sampling point |

In formal verification, assume constrains the search space. Assert searches for counterexamples and cover searches for a witness of reachability. [YosysHQ explanation of assert, assume, and cover](https://yosyshq.readthedocs.io/projects/sby/en/stable/verilog.html)

Writing an assume property does not automatically constrain random simulation inputs to satisfy it. Add suitable generator constraints and independently check that the actual inputs satisfy the assumption. For each assumption made at standalone IP level, check whether the surrounding SoC guarantees it at integration.

Use immediate assertions for procedural checks at execution time and concurrent assertions for temporal relationships at sampling events. An immediate assertion cannot replace a clocked temporal check without accounting for the different evaluation times.

See [Functional coverage with covergroups](functional-coverage.md) for deriving coverpoints, bins, and crosses from features. SVA can observe a timing relationship while a covergroup classifies attributes of the same case.

## 2. Derive properties from requirements

Define at least the following for each requirement.

1. **Target and applicability**. Give the requirement ID and revision, configuration, checker binding target, and responsibilities for inputs and outputs.
2. **Sampling**. Identify the clock, observed signals, and sampling time of each value.
3. **Antecedent**. State which acceptance, state, or event launches the check.
4. **Consequent**. State the required value, hold, response, or prohibited condition and its deadline.
5. **Disabling and history**. Decide whether reset or mode changes may abort the check and what history operators such as `$past` need.
6. **Coverage target**. Define how to observe the antecedent, required completion paths, boundaries, and crosses.

Associate each requirement with covers for reaching the antecedent and for observing the required behavior through completion. Plan cover properties together with the stimulus needed to reach their scenarios. Writing a property alone generates no stimulus.

For an invariant without an explicit antecedent, check reachability of the states and modes that enable it and the interval during which it was actually evaluated.

For a requirement such as “respond within one to three cycles of acceptance,” first define acceptance, the deadline's starting point, matching IDs for multiple requests, and how reset aborts the check. Prevent one response from incorrectly satisfying multiple requests. Use a scoreboard for complex associations between data and IDs.

<a id="3-サンプリングと時間演算を合わせる"></a>

## 3. Align sampling with temporal operators

In a clocked concurrent assertion, ordinary design signals are sampled in the Preponed region of the clock event. A register's new value after an NBA update on that edge is distinct from its sampled value on the same edge. See also [DVCon paper on SVA](https://dvcon-proceedings.org/wp-content/uploads/asynchronous-behaviors-meet-their-match-with-systemverilog-assertions.pdf) for asynchronous controls and sampling considerations.

| Form | Meaning for a one-cycle antecedent |
| --- | --- |
| `A \|-> B` | Begin checking B at the same sampling point where A is observed |
| `A \|=> B` | Begin checking B at the sampling point after the one where A is observed |
| `A ##1 B` | A sequence requiring B at the sample immediately after A |
| `A \|-> ##[1:3] B` | Require B between one and three cycles after A |

For a multicycle antecedent sequence, the end of the match determines when the consequent starts. Decide whether to trigger only on a rising signal or start a new check on every cycle the signal is high.

Check which samples operators such as `$past`, `$stable`, and `$rose` reference. State how to handle insufficient startup history and whether pre-reset history is valid. Where needed, guard the property until sufficient valid history is available. When reporting values in an error message, distinguish the current signal value from `$sampled`.

Distinguish elapsed simulation time from a number of clock samples. For multiclock relationships, define each event and verify the tool supports the property. A single-clock `##1` cannot be substituted mechanically.

<a id="4-リセットxvacuous-passを管理する"></a>

## 4. Manage reset, X, and vacuous passes

`disable iff` disables evaluation while its condition holds and aborts active attempts. The disable condition acts asynchronously with respect to ordinary signal sampling. Adding “not in reset” only to the antecedent does not abort an evaluation already in progress.

Record aborted evaluations separately from checks that successfully reached their consequents. Adding `disable iff` does not verify outputs, retention during reset, or recovery. Check those behaviors with separate requirements, properties, and tests. Also check reset release relative to the clock, mode changes, and evaluation while the clock is gated.

If an implication's antecedent never holds, it can pass without checking the consequent. A pass in which the antecedent never holds is called a vacuous pass. Use antecedent cover, cover of the completion path, and the interval of checker enablement to establish coverage. Assertion pass counts or zero failures alone cannot establish it. Check for an antecedent that does occur but is aborted on every occurrence by reset.

Also check whether X/Z prevents the antecedent from holding and bypasses the check. When the specification requires known values, add checks such as `$isunknown`, including cases where reset itself might be unknown. Two-state simulation or a two-state formal model alone cannot establish a four-state requirement.

<a id="5-例イベントとw1cの優先順位"></a>

## 5. Example of event and W1C priority

Use the same illustrative specification as [Feature-interaction cross-coverage example](feature-interaction-verification.md#7-example-conflict-between-event-occurrence-and-w1c-clear). If an event and W1C are accepted on the same edge, set wins. An event alone sets the bit, W1C alone clears it, and the bit holds when neither is accepted. `IRQ_EN` does not affect PEND updates. IRQ is the logical AND of PEND and IRQ_EN.

The following checker takes accepted events as its inputs. It assumes a known active-low reset and DUT state updates in the NBA region at each clock edge.

```systemverilog
module irq_sva_checker (
  input logic clk,
  input logic rst_n,
  input logic event_accept,
  input logic clear_accept,
  input logic pend,
  input logic irq_en,
  input logic irq
);
  ap_known: assert property (@(posedge clk) disable iff (!rst_n)
    !$isunknown({event_accept, clear_accept, pend, irq_en, irq}))
    else $error("IRQ_SIGNALS_UNKNOWN");

  ap_set_wins: assert property (@(posedge clk) disable iff (!rst_n)
    (event_accept && clear_accept) |=> pend)
    else $error("IRQ_SET_WINS");

  ap_set_only: assert property (@(posedge clk) disable iff (!rst_n)
    (event_accept && !clear_accept) |=> pend)
    else $error("IRQ_SET_ONLY");

  ap_clear_only: assert property (@(posedge clk) disable iff (!rst_n)
    (!event_accept && clear_accept) |=> !pend)
    else $error("IRQ_CLEAR_ONLY");

  ap_hold: assert property (@(posedge clk) disable iff (!rst_n)
    (!event_accept && !clear_accept) |=> $stable(pend))
    else $error("IRQ_HOLD");

  ap_irq: assert property (@(posedge clk) disable iff (!rst_n)
    irq == (pend && irq_en))
    else $error("IRQ_OUTPUT");

  cp_collision: cover property (@(posedge clk) disable iff (!rst_n)
    event_accept && clear_accept)
    $display("COVER_COLLISION");

  cp_collision_result: cover property (@(posedge clk) disable iff (!rst_n)
    (event_accept && clear_accept) ##1 pend)
    $display("COVER_COLLISION_RESULT");
endmodule
```

When the conflict is sampled at edge k, PEND updates in the NBA region of that edge. The checker observes the result in the sample at edge k+1. The state-update assertion therefore uses `|=>`. Even if the k+1 NBA update changes PEND again, the assertion at k+1 checks the value sampled before that update. The IRQ equation compares PEND, IRQ_EN, and IRQ at the same sample because their relationship is combinational.

**Observation times for a conflict**

```mermaid
sequenceDiagram
  accTitle: Ordering of SVA sampling and NBA updates
  accDescr: At edge k, sample the conflict and pre-update PEND, then set PEND in the NBA region. Evaluate the consequent using the next edge's sample.
  participant S as Sampling
  participant D as DUT register
  participant A as ap_set_wins
  Note over S,A: Edge k
  S->>A: Preponed region samples event=1, clear=1, and pre-update PEND
  D->>D: NBA region updates PEND to 1
  A->>A: Observed region recognizes the antecedent match and waits for the next sample
  Note over S,A: Edge k+1
  S->>A: Preponed region samples PEND=1
  D->>D: NBA region updates according to the inputs at this edge
  A->>A: Observed region evaluates the consequent with the saved PEND=1
```

The diagram shows the main sampling and update steps for a normal conflict uninterrupted by reset. Evaluation in the Observed region uses the stored sample, without rereading the current signal value.

`cp_collision` records arrival at the conflict. `cp_collision_result` records a path that also reaches the set state. A single hit on the completion cover cannot cancel a failure in another conflict case. Map the 12 required targets for initial PEND, time offset, and IRQ_EN to case IDs and crosses separately. These two cover properties alone do not establish all 12 targets.

If reset interrupts an evaluation just after a conflict, separately check whether the requirement permits that cancellation. The code does not check the outputs of reset itself.

The example checks logic values sampled at the clock. It does not cover glitches between samples or physical timing.

### Relationship between the conflict edge and the next sample

In the event-priority example, the pre-update sample at k+1 checks the NBA update caused by the conflict at k.

```mermaid
sequenceDiagram
  accTitle: Relationship between the conflict edge and the next sample
  accDescr: In the event-priority example, the pre-update sample at k+1 checks the NBA update caused by the conflict at k.
  participant I as Input events
  participant A as SVA sample
  participant P as PENDING register
  I->>A: Edge k samples event_accept and clear_accept
  Note over A,P: The sample at k contains pre-update PEND
  I->>P: The NBA update at k gives the event priority
  P->>A: Edge k+1 samples PEND after the previous update
  Note over A: Nonoverlapping implication checks PEND
  Note over A,P: Evaluate in Observed after the NBA update at k+1<br/>Compare using the value saved in Preponed
```

Sampling and evaluation are separate operations. At k+1 the NBA update precedes evaluation in Observed, but the consequent compares the value captured before that update. Handle cancellation by reset and validity of history separately.


## 6. Apply the checker and verify its behavior

Place the checker in a module or interface, or attach it with `bind`. Check the DUT instance, parameters, clock, reset polarity, signal widths, and meaning of acceptance signals. Detect a bind that matches zero targets, binds to an unintended instance, or becomes ineffective after an internal signal is renamed. Save the list of targets reached.

Record compiler options, `ifdef` conditions, assertion control tasks, checker enables, and coverage settings. Even when syntax is accepted, check for missing evaluation caused by unsupported constructs or a black-box implementation. Consult the documentation for the actual release and frontend, such as [Verilator assertion settings](https://verilator.org/guide/latest/exe_verilator.html#cmdoption-no-assert) and [SVA support in SBY](https://yosyshq.readthedocs.io/projects/sby/en/stable/verific.html). The latter describes a commercial configuration with Verific. Other Yosys environments can support a different set of features.

Perform at least the following checks on each checker.

- The intended assert and cover run for correct operation, boundary timing, and back-to-back requests.
- An intentional violation fails with the expected assertion label and message.
- An antecedent that never occurs is identified as insufficient stimulus.
- An evaluation interrupted by reset or termination is not counted as complete.
- A disabled checker or missing bind cannot pass the regression.

Examples of mutants include giving clear priority, allowing IRQ_EN to prevent PEND from being set, and breaking retention. Check X behavior separately in a four-state environment.

## 7. Determine completion in simulation

For every requirement, configuration, and checker instance, link the assert and cover labels to required scenarios and run IDs. Use available reports and explicit cover properties to distinguish tool attempt counts from the number of times the antecedent actually matched.

At minimum, check failures, the enabled interval, antecedent reachability, completion of required consequents and paths, reset aborts, and outstanding checks at termination. If the tool does not explicitly report outstanding checks, keep a ledger of launched operations or evidence that observation continued through the required response interval. When resets make cover counts differ, retain the termination reason for each case.

A consequent without a deadline cannot be marked complete simply because it never failed before simulation ended. When the specification gives a response deadline, write a bounded property. Otherwise define liveness assumptions, verification method, and end-of-run verdict separately. Check strong and weak semantics and how the selected tool handles simulation termination.

When a clock stops, a deadline expressed in its cycles may also stop advancing. Verify the assumption that the clock resumes, the wall-clock timeout, and stop and recovery requirements separately.

Check how a failure reaches the runner. Do not assume the UVM report count includes every SVA failure. Check the simulator exit status, original assertion log, and coverage database.

[Passive UVM migration example](../../examples/local-uvm-migration/README.md) sends a failing synchronous-reset assertion from its action block to `uvm_error` and checks the unique label, UVM report, and nonzero exit. You can also run a diagnostic that corrupts checker input only and a demonstration that fails the entire regression when SVA is disabled.

## 8. Use assume and cover in formal verification

When reusing simulation properties in formal verification, review initial state, reset, assumptions, abstraction, black boxes, clocks, and any model changes. A proof of an output cannot assume that same output is already correct.

Check whether covers for the antecedent and required states are reachable under the same assumptions and configuration. Check whether permanent reset, conflicting assumptions, or excessive constraints have excluded the behavior of interest. Reaching some cover targets does not establish that every assumption is valid. Review the source of each assumption and the evidence that the actual environment satisfies it.

| Result | Meaning to record |
| --- | --- |
| Bounded check with no counterexample | No counterexample was found within the specified depth, model, and assumptions |
| Completed unbounded proof | The property was proved for the recorded model and assumptions |
| Cover reached | At least one path under those assumptions reaches the target |
| Cover not reached at the specified depth | No witness was found within that depth. Unreachability requires its own proof |
| Unknown, timeout, or error | Incomplete. This cannot establish a proof, unreachability, or requirement completion |

Save the mode, depth, engine, assumption and property revisions, run command, results, counterexamples, and cover traces. [Differences among SBY bmc, prove, and cover modes](https://yosyshq.readthedocs.io/projects/sby/en/stable/reference.html)

Use [Formal verification procedure](formal-verification.md) for the assumption ledger, integration responsibilities, initial state, abstraction and proof decomposition, safety and liveness, induction-step counterexamples, and completion criteria. A small synchronous model illustrates an unbounded proof and a faulty implementation that passes under overly strong assumptions.

## 9. Link results to the requirements ledger and sign-off

The following plan is an example that has not been executed. Its format is not an input accepted by the existing matching kit.

```json
{
  "requirement_id": "IRQ-PEND-EVENT-W1C-PRIORITY",
  "requirement_revision": 1,
  "configurations": ["irq-base"],
  "checker": "irq_sva_checker",
  "assertion": "ap_set_wins",
  "trigger_cover": "cp_collision",
  "completion_cover": "cp_collision_result",
  "clock": "posedge clk",
  "disable_condition": "!rst_n",
  "observation_delay_cycles": 1,
  "required_cross_goal_count": 12,
  "run_ids": [],
  "status": "not_run"
}
```

Pass a requirement only after the necessary assertions hold and the mandatory scenarios and configurations have been verified. Zero antecedent hits, a disabled checker, an unreached cover, or an incomplete evaluation cannot pass a requirement. Record formal proofs with their assumptions and proof scope. Keep technical gaps visible even after an exception has been approved.

See [UVM guide](uvm-verification.md) for integration with UVM, [Cross coverage](feature-interaction-verification.md) for stimulus and temporal relationships, and [Randomized verification](constrained-random-verification.md) for search and failure reproduction. Summarize the results in [Sign-off record](../templates/signoff-record.md).

<a id="10-コード例の確認範囲"></a>

## 10. What was verified in the code example

On 2026-10-25, the code in section 5 was connected to a temporary behavioral model and stimulus harness and checked with Verilator 5.052 using `--binary --timing --coverage`. The results appear below. Cover counts here count messages from the example.

| Case checked | Result |
| --- | --- |
| 12 normal cross combinations | No assertion violations. Four conflict hits and four hits on the post-conflict state cover |
| Mutant that gives priority to clear | Fails at `IRQ_SET_WINS` |
| Mutant in which IRQ_EN also inhibits storing the event | Fails at `IRQ_SET_ONLY` |
| Mutant that breaks retention during idle | Fails at `IRQ_HOLD` |
| Neither event nor clear | No assertion violations. Zero hits on both conflict and completion covers |
| Reset after the conflict and before the next evaluation | No assertion violations. One conflict cover hit and zero completion cover hits |
| Simulation ends after the conflict and before the next evaluation | No assertion violations. One conflict cover hit and zero completion cover hits |

The last three cases demonstrate why zero SVA failures alone cannot pass a requirement. This temporary harness was used to check the example. It was neither a product DUT nor an established regression environment. The example was checked in two-state simulation. It does not establish X/Z behavior, support for all SVA syntax and execution environments, or a formal proof.

### Runnable SVA example

[Example of SVA assertions and cover properties](../../examples/local-sva/README.md) connects six concurrent assertions and 12 cover properties to the same illustrative IRQ circuit. It checks state updates, retention, synchronous reset, and IRQ output and demonstrates detection of the intended violation for each assertion. It also checks stimulus that never meets an antecedent, disabled checkers, and observation of the final consequent.

This example runs in two-state Verilator simulation and reconciles native `coverage.dat` with the cover-action log. It does not verify the text's X/Z check using `ap_known`, support for all SVA syntax, or a formal proof. The runnable completion cover uses a history-guarded `$past` expression. The explanatory code uses `##1`. The example records tool versions, verified scope, and CI results.

## 11. Primary sources

- [DVCon 2010: Asynchronous Behaviors Meet Their Match with SystemVerilog Assertions](https://dvcon-proceedings.org/wp-content/uploads/asynchronous-behaviors-meet-their-match-with-systemverilog-assertions.pdf) discusses sampling, NBA updates, and asynchronous disable conditions. The paper uses an earlier standard. Also consult the chosen standard revision and tool documentation.
- [YosysHQ formal verification syntax](https://yosyshq.readthedocs.io/projects/sby/en/stable/verilog.html), [Configuration format](https://yosyshq.readthedocs.io/projects/sby/en/stable/reference.html), and [SVA support](https://yosyshq.readthedocs.io/projects/sby/en/stable/verific.html) document assert, assume, and cover, execution modes, and frontend support.
- See [Verilator command-line options](https://verilator.org/guide/latest/exe_verilator.html) and [Supported languages](https://verilator.org/guide/latest/languages.html) for enabling assertions and coverage and checking supported features.

The repository authors wrote the checker and sample records. The code does not reproduce examples from the standard.

[Property pattern examples](../../examples/local-sva-patterns/README.md) shows how to package reusable properties, attach them with `bind`, and test for differences between tools. The pinned Yosys does not parse concurrent assertions or `bind`. The pinned Verilator accepts some forms that it evaluates incorrectly. The example checks agreement with an auxiliary-register implementation using three directed tests and random traces.
