# Worked example: deriving verification items from a specification

[日本語](spec-to-test-items-walkthrough.ja.md)

Even after reading a specification, it can be difficult to decide which cases to exercise and what detail makes a usable verification item. This walkthrough develops a short interrupt circuit specification into **Specification questions → six requirements → eight verification items → stimulus, expected results, and observations → run evidence**.

For guidance on preparing the specification, see [Writing an LSI specification that can be verified](lsi-specification-writing.md). Distinguish design intent from requirements and define acceptance, timing, conflicts, errors, and recovery before deriving verification items.

The exercise uses a fictional specification aligned with the repository's [Interrupt SVA example](../../examples/local-sva/README.md). The answers to specification questions are also part of the exercise. They are not product specification approvals. A completed verification table illustrates the method. Later sections distinguish what the existing example checks from the measurements still required. Use [Blank worksheet](../templates/spec-to-test-items.md) to apply the method to your own specification.

```mermaid
flowchart TD
  accTitle: Deriving verification items from a specification paragraph
  accDescr: Record and resolve questions about the specification, then derive a condition table and verification items from confirmed requirements. Link stimulus, expected results, observations, verdicts, and coverage targets, and record the actual results and remaining gaps.
  S["Assign source IDs to specification<br/>paragraphs, figures, and tables"] --> Q["Turn unclear conditions into<br/>specification questions"]
  Q --> R["Apply the answers and derive<br/>observable requirements"]
  R --> C["Expand states, boundaries, simultaneous<br/>operations, and ordering"]
  C --> T["Define verification items with<br/>stimulus, expected results, and observation times"]
  T --> I["Map items to checkers, coverage<br/>targets, and test cases"]
  I --> E["Record run evidence and remaining gaps"]
```

## 1. Read the initial specification

Suppose the specification contains the following paragraph.

> An event sets the interrupt pending bit PEND. Software can clear PEND by writing one to clear it (W1C). The circuit outputs interrupt IRQ when IRQ_EN is 1. Reset clears PEND.

W1C (write one to clear) clears each bit to which software writes a one. This paragraph identifies event, clear, enable, and reset functions. It leaves the priority of simultaneous operations, acceptance conditions, reset type, and observation timing open.

First record the source as `IRQ-SPEC draft §1` and open the following questions. Common design practice or current RTL behavior alone cannot determine the expected result.

| Question ID | What it checks | Decision that depends on the answer |
| --- | --- | --- |
| Q01 | When an event and W1C are accepted together, which takes priority? | Whether PEND should be 0 or 1 after the conflict |
| Q02 | Is an event retained when IRQ_EN=0? | PEND while masked and IRQ after enabling |
| Q03 | What is the reset polarity, is it synchronous or asynchronous, and what priority does it have over other operations? | What to check during reset and immediately after release, and when |
| Q04 | Do “event” and “W1C” refer to raw requests or accepted operations? | Whether a stalled or rejected bus request may count as a state update |
| Q05 | How does IRQ relate to the edge that updates the state? | Which values to compare before and after the update |

Link each question to candidate requirements and mark unresolved items as awaiting specification clarification. Verification design can proceed for independent items whose behavior is settled. Record who answered, when, the applicable revision, and what changed. Define acceptance criteria as each question is resolved.

## 2. Update the specification with the answers

For this exercise, suppose Q01–Q05 are resolved as follows and the specification becomes `IRQ-SPEC r1`. In a project, link to the specification owner's answers and the revision record.

| Source ID | Confirmed specification |
| --- | --- |
| S01 | Inputs and state are one bit wide. `event_accept` and `clear_accept` denote accepted operations sampled on the rising clock edge. Drive inputs stable before the rising edge in the testbench. Generation of the acceptance pulses from bus transactions is outside scope.  |
| S02 | `rst_n` is an active-low synchronous reset. If reset is zero on a rising edge, set PEND to zero regardless of event, clear, or enable. Make no initial-state assumption. Sample reset first.  |
| S03 | With reset deasserted, set PEND to one on a rising edge that accepts an event. An event takes priority over a clear accepted on the same edge.  |
| S04 | With reset deasserted, clear PEND on a rising edge that accepts only a clear and no event.  |
| S05 | With reset deasserted, retain PEND if neither an event nor a clear is accepted.  |
| S06 | IRQ_EN does not inhibit updates to PEND. IRQ is the combinational AND of PEND and IRQ_EN.  |

This priority is **a requirement specific to this example**. The term W1C alone does not imply set priority. Derive separate verification items for writing zero, write strobes, access rejection, and multibit side effects from the bus and register specifications.

## 3. Derive observable requirements

A requirement should state the conditions, what is sampled or accepted, and the resulting behavior. S01 defines the common input conditions. S02 defines the highest-priority rule for state updates. The following IDs match the example's [Requirements catalog](../../examples/local-sva/requirements.json).

| Requirement ID | Source | Conditions and acceptance criteria |
| --- | --- | --- |
| SVA-SET-WINS | S03 and S06 | With reset deasserted, accepting an event and a clear together leaves PEND=1 after the update. Independent of IRQ_EN.  |
| SVA-SET-ONLY | S03 and S06 | With reset deasserted, accepting only an event leaves PEND=1 after the update. Independent of IRQ_EN.  |
| SVA-CLEAR-ONLY | S04 and S06 | With reset deasserted, accepting only a clear leaves PEND=0 after the update. Independent of IRQ_EN.  |
| SVA-HOLD | S05 and S06 | With reset deasserted and neither operation accepted, PEND retains its old value after the update. Independent of IRQ_EN.  |
| SVA-RESET | S02 | Sampling reset leaves PEND=0 after the update regardless of other inputs.  |
| SVA-IRQ | S06 | At a stable observation point, IRQ=PEND AND IRQ_EN.  |

Requirements and verification items can have a many-to-many relationship. For example, one item that retains an event while masked and then checks IRQ after enabling it covers SET-ONLY, HOLD, and IRQ. Use separate IDs for requirements, test cases, and coverage targets so their counts remain distinguishable.

## 4. Find gaps using a condition table

### 4.1 Expand a single state update

For one update with reset deasserted, distinguish four combinations of operations. `P` is PEND before the update. `P_next` is PEND after the update.

| event_accept | clear_accept | P_next | Error to detect |
| --- | --- | --- | --- |
| 0 | 0 | P | Failure to hold or unintended clear |
| 1 | 0 | 1 | Lost event or masking that inhibits retention |
| 0 | 1 | 0 | Failure to clear |
| 1 | 1 | 1 | Incorrect clear priority |

Crossing each row with **Previous PEND=0/1 × IRQ_EN=0/1** gives 4×2×2 = **16 combinations** for normal operation. Because the state has one bit, 0 and 1 are its two endpoints. Testing events only from PEND=0 misses setting an already-pending event. Testing clear only from PEND=1 misses clearing an empty state.

Check reachability as well. In this example, reset establishes PEND=0 and an event establishes PEND=1, so all 16 combinations are reachable. Use input operations to prepare the starting state. Forcing an internal signal would bypass the normal path to that state.

### 4.2 Add sequences over time and reset

A single-update table leaves gaps in unmasking, successive operations, and initialization. Add the following conditions.

| Aspect | Additional conditions for this circuit | Reason for the selection |
| --- | --- | --- |
| Mask changes | For each PEND=0/1, change IRQ_EN from 0→1→0 without an event or clear | Check output enabling separately from retention of state |
| Reset priority | Starting from PEND=1, apply reset with each of the eight combinations of event 0/1 × clear 0/1 × IRQ_EN 0/1 | A reset from 0 to 0 cannot reveal a failure to clear |
| Immediately after reset release | At the first rising edge after the sampled reset, exercise each of the four operations with IRQ_EN 0/1 | Check for loss of the first operation |
| Order | Apply event then clear, and clear then event, on adjacent rising edges | Distinguish consecutive operations from simultaneous ones and check that the later operation takes effect |

This example is small enough to enumerate all combinations. If an actual IP has too many combinations, document [Selecting interactions](feature-interaction-verification.md) and [Rationale for reduction](verification-reduction.md). When the specification leaves an abnormal input undefined, record a specification question or environmental constraint instead of inventing an expected result.

[Worked example of condition selection](cross-test-selection-walkthrough.md) explains how to choose the combinations to retain. It covers higher-order conditions missed by ordinary pairwise coverage, additional high-priority combinations, documenting unselected conditions, and selecting new tests from existing results.

## 5. Complete the verification item table

The common conditions are `IRQ-SPEC r1`, a one-bit configuration, and two-state simulation after reset. Set inputs on the falling edge and sample them on the next rising edge. Check the updated PEND value in the SVA sample at the following rising edge. Record the row that drives an input separately from the row where its result is observed.

An entry of “0/1” in the table calls for both values. For example, TI01 expands to four PEND × IRQ_EN combinations. A single execution of one listed row does not necessarily complete that item.

| Item ID and requirements | Preconditions and stimulus | Expected results and observation | Coverage target |
| --- | --- | --- | --- |
| TI01 — SET-ONLY and IRQ | Prepare PEND=0/1 and IRQ_EN=0/1. Sample event=1 and clear=0 once.  | PEND=1 after the update. At a stable observation point, IRQ=IRQ_EN.  | Check acceptance and the result for all four combinations.  |
| TI02 — CLEAR-ONLY and IRQ | Prepare PEND=0/1 and IRQ_EN=0/1. Sample event=0 and clear=1 once.  | After the update, PEND=0 and IRQ=0.  | Check acceptance and the result for all four combinations.  |
| TI03 — SET-WINS and IRQ | Prepare PEND=0/1 and IRQ_EN=0/1. Accept both operations on the same rising edge.  | PEND=1 after the update. At a stable observation point, IRQ=IRQ_EN.  | Check simultaneous acceptance and its result for all four combinations.  |
| TI04 — HOLD and IRQ | Prepare PEND=0/1 and IRQ_EN=0/1. Hold both operations at zero for at least two clocks.  | PEND remains unchanged at each update. At a stable observation point, IRQ=PEND AND IRQ_EN.  | Check successive hold cycles for all four combinations.  |
| TI05 — SET-ONLY, HOLD, and IRQ | Accept an event with IRQ_EN=0 to establish PEND=1. Stop both operations and change IRQ_EN from 0→1→0. Repeat the enable sequence with PEND=0.  | With PEND=1, IRQ follows 0→1→0 and PEND stays at 1. With PEND=0, IRQ and PEND both stay at 0.  | For both PEND values, observe mask, enable, and mask again in that order.  |
| TI06: RESET | Set PEND=1, then sample rst_n=0 with each combination of event 0/1 × clear 0/1 × IRQ_EN 0/1. Reestablish PEND=1 before each combination.  | PEND=0 after reset is sampled. Also observe PEND=1 before reset.  | For all eight combinations, observe reset while an event is pending and check the result.  |
| TI07 — RESET, the four normal-operation requirements, and IRQ | Clear PEND to 0 with reset, return rst_n to 1, and at the first rising edge exercise each of the four operation combinations with IRQ_EN 0/1.  | PEND=1 if an event was accepted, otherwise 0. Also check the normal relation for IRQ.  | Check the first operation and its result immediately after reset release for all eight combinations.  |
| TI08 — SET-ONLY, CLEAR-ONLY, and IRQ | On adjacent edges, accept event then clear starting from PEND=0, and clear then event starting from PEND=1. Run with IRQ_EN=0 and IRQ_EN=1.  | The first sequence changes PEND from 1→0 and the second from 0→1. Check the intermediate result at its corresponding next sample as well.  | Two orders × two enable states. Include an observation clock for the final operation.  |

Names such as SET-ONLY in the requirements column omit the `SVA-` prefix. TI07 covers RESET, SET-WINS, SET-ONLY, CLEAR-ONLY, HOLD, and IRQ. Review traceability in both directions, from the requirements ledger to the items and from each item back to its source.

During execution, add the owner, due date, run ID, verdict, and evidence to the item table. Distinguish awaiting specification clarification, unimplemented, not run, passed, failed, and inconclusive. Creating an item does not pass it.

<a id="6-期待値と観測時点を具体化する"></a>

## 6. Specify expected results and observation timing

### 6.1 Write expected results before inspecting the waveform

For example, use the following stimulus to check the PEND=1 path of TI05. The IRQ column shows the value after state updates and combinational outputs have settled for each rising edge.

| Rising edge | rst_n, event, clear, IRQ_EN | PEND after update | IRQ after update | Intent |
| --- | --- | --- | --- | --- |
| k0 | 0, 0, 0, 0 | 0 | 0 | Sample synchronous reset |
| k1 | 1, 1, 0, 0 | 1 | 0 | Retain the event while masked |
| k2 | 1, 0, 0, 0 | 1 | 0 | Check retention and the consequent of the SVA launched at k1 |
| k3 | 1, 0, 0, 1 | 1 | 1 | Assert IRQ without a new event |
| k4 | 1, 0, 0, 0 | 1 | 0 | Preserve PEND when masking again |
| k5 | 1, 0, 0, 0 | 1 | 0 | Observe the final SVA consequent, then finish |

The example's state-update assertions use `|=>`. Sample the event at rising edge k1. PEND updates in the NBA region of k1 and is checked in the sample at k2. The RTL state update itself occurs at k1. The IRQ assertion checks PEND, IRQ_EN, and IRQ from the same sample. Keep the table's post-update values separate from the pre-update sample at that same edge.

At the final edge k5, complete outstanding checks without launching another check with a one-cycle consequent. The example uses `launch` to control antecedent launches and leaves the checker enabled through the end.

### 6.2 Map correctness checks and coverage separately

| Requirement | Existing assertions | Existing cover properties |
| --- | --- | --- |
| SET-WINS | `ap_set_wins` | `cp_set_wins_seen` and `cp_set_wins_done` |
| SET-ONLY | `ap_set_only` | `cp_set_only_seen` and `cp_set_only_done` |
| CLEAR-ONLY | `ap_clear_only` | `cp_clear_only_seen` and `cp_clear_only_done` |
| HOLD | `ap_hold` | `cp_hold_seen` and `cp_hold_done` |
| RESET | `ap_reset` | `cp_reset_pending_seen` and `cp_reset_done` |
| IRQ | `ap_irq` | `cp_masked_pending` and `cp_unmasked_pending` |

For normal state updates, separately count whether the antecedent occurred and whether the result was observed in the next sample. For IRQ, count the pending state while masked and enabled. In addition to zero assertion violations, check that each required condition occurred and its result was observed. A normal-operation check interrupted by reset does not count as normally completed. Keep the reset assertion itself active during reset.

**Six requirements, eight verification items, 16 normal-operation combinations, and 12 existing coverage targets are separate counts.** The 12 existing targets have no counters that distinguish all 16 combinations of operation, previous PEND, and IRQ_EN, or all sequences and combinations for TI05–TI08. To determine completion automatically for the entire table, add stimulus, observations, and coverage that distinguish each combination and sequence. Even if directed boundary and random sequences exercise some of these conditions, 12/12 alone does not pass the extended plan.

When measuring combinations, link the sampled pre-update PEND, operation, and IRQ_EN to their corresponding post-update result. Record how often input was generated separately from the combinations that reached a completed check. [Functional coverage procedure](functional-coverage.md) includes an illustrative collector for the 16 normal-operation combinations.

The 12 relative-timing targets in [Interaction verification procedure](feature-interaction-verification.md#7-example-conflict-between-event-occurrence-and-w1c-clear) are a different set from the 12 SVA coverage targets here. Even when counts match, check which conditions each set distinguishes.

## 7. Check the existing runnable example

Install Python 3.10 or later, Verilator, a C++20-capable compiler, and make. Run from the repository root. See [local-sva README](../../examples/local-sva/README.md) for the implementation and evidence format.

```sh
python3 examples/local-sva/run.py --seed 73
python3 examples/local-sva/run.py --profile nightly --seed 73
```

Success requires no assertion violations in correct functional cases, all 12 native cover targets reached, and the planned checker-sensitivity and insufficient-stimulus diagnostics completed. Smoke produces ten JUnit cases and nightly produces 12. Detection of a mutant counts as an expected detection. Exclude those cases from normal functional coverage.

| Evidence | What it checks |
| --- | --- |
| `manifest.json`, `requirements.json`, and `tools.json` | Can you identify the requirement tied to the specification, source hash, seed and input sequence, and tool version? |
| Per-case `vectors.txt`, `simulation.log`, and `wave.vcd` | What was sampled, which label provided the verdict, and was the last consequent observed? |
| Per-case `coverage.dat` and `result.json` | Are all mandatory counters present, and do their counts match the log? Are normal runs distinguished from diagnostics? |
| `coverage.json`, `summary.json`, and `junit.xml` | Are all planned cases present, all targets met, and all runs free of failure or execution errors? Can you identify coverage for each requirement? |

By default, the output is saved under `artifacts/sva-local-timestamp/`. `IRQ-SPEC r1` is an illustrative specification defined here. For product use, also archive the specification revision, sources, and decision records.

Also check that the verification environment detects errors.

```sh
python3 examples/local-sva/run.py --demo-bug 1
python3 examples/local-sva/run.py --checker-off
```

Exit code 1 is the expected result for both commands. The first detects an incorrect clear-priority implementation in a normal functional case. The second fails because the required detections and coverage are missing. An execution error or timeout cannot count as detecting the intended violation.

This example covers two-state, clock-synchronous observation. Passing the six assertions and 12 targets does not cover IRQ at all possible observation points during reset, X/Z, glitches between samples, physical timing, or generation of acceptance pulses from bus activity. Use [Reviewing verification scope](verification-gap-review.md) to create separate items for any of these checks that are needed.

[Verification record from 2026-10-31](../../PROVENANCE.md#completed-example-of-creating-verification-items-from-the-specification-2026-10-31) records the smoke and nightly results when this guide was added and the checks against input sequences derived from the item table.

## 8. Apply the method to your specification

Start with a unit whose shared state is easy to see, such as one register, one FIFO boundary, or one interrupt source. Repeat the following steps for each unit.

1. **Identify the source.** Record its revision, section, paragraph, figure, or table.
2. **Open questions for unresolved conditions.** Confirm priority, acceptance, timing, and reset, then incorporate the answers into the specification.
3. **Derive requirements.** State each condition and its observable acceptance criterion.
4. **Expand the conditions.** Examine state and value boundaries, normal and abnormal cases, simultaneous operations, before/after ordering, interruption, and recovery.
5. **Define verification items.** Write the preconditions, stimulus, expected results, observation time, check, and coverage target.
6. **Connect implementation and results.** Map cases, checkers, counters, and run IDs, and record gaps.

In review, trace each specification requirement to a verification item, then trace each item's expected results back to the source. If you reduced the set of combinations, review the rationale and the high-priority conditions retained.

When using AI, provide the source and open questions as inputs for its proposal. For example, use the following request.

```text
Use only the specified revision of the attached specification. Separate candidate requirements from unresolved specification questions.
For each requirement, give the source ID, preconditions, accepted event, and observable acceptance criterion.
For confirmed requirements, derive verification items from states, boundaries, simultaneous operations, ordering, and reset.
Tabulate the precondition, stimulus, expected result, observation time, check method, and coverage target.
If the specification leaves a priority, response, or time limit open, ask for clarification rather than assigning a value.
Report the number of table rows, expanded combinations, implemented items, and verified items separately.
```

Have a second reviewer check the original specification for omissions and unsupported expectations, then review the implementation and actual results. Agreement between AI models or generation of test ideas alone cannot establish a pass. See [From specification to sign-off](spec-to-verification-method.md) for the overall process, and use [Verification item template](../templates/spec-to-test-items.md) and [Scope record](../templates/verification-scope.md) to record the work.

To check the mapping between the item table and results automatically, see [Automated reconciliation procedure](verification-plan-automation.md) and [Interrupt example](../../examples/local-plan-traceability/README.md). The added runnable example checks six core requirements and six items. It does not determine completion for every combination and sequence in this guide's eight-item table.
