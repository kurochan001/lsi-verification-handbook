# Turning visual checks into regression assertions

[日本語](assertion-based-regression.ja.md)

This procedure turns conditions once checked by inspecting waveforms into executable checkers tied to requirements. In assertion-based verification (ABV), document the conditions checked, scope, detection capability, and criteria for completing a run. See [SVA procedure](sva-verification.md) for writing properties and [Continuous regression](continuous-regression.md) for execution, aggregation, and evidence.

The method also applies beyond these examples. It preserves verified behavior and fixed bugs as reusable checks for subsequent regression runs. Use a small example to test the verdict and checker sensitivity before applying them to the target IP.

## 1. Describe the condition previously checked by eye

Descriptions such as “the waveform looks right” or “the stall is fine” can produce different verdicts from one reviewer or run to the next. Separate the condition and expected result. For example, when an event and W1C clear are accepted on the same rising edge, the event must win and leave the pending state at one.

Start by recording the following information.

- Requirement ID and revision, original inspection procedure and waveform, and the bug reproduction case.
- Signals, hierarchy, and configuration, definitions of acceptance and completion, clock, and observation time.
- Antecedent, expected values, hold requirements, timing relationships, and deadline.
- How reset, interruption, mode changes, and history are handled, and what the environment guarantees.
- Stimulus that exercises the condition and control cases that expose an incorrect implementation or observation violation.

Check the specification source so an incidental implementation delay does not become a new requirement. If the specification is unresolved, record the question. Give any provisional verdict a rationale and a condition for review. You can use [Migration record template](../templates/assertion-migration.md).

## 2. Assign checks to assertions and scoreboards

Local value relationships, priority, retention, forbidden states, and bounded response time are candidates for assertions. Examples include holding valid and data stable while ready is low and checking FIFO acceptance conditions. Use an independent reference model and scoreboard for ID matching across requests, long data sequences, and complex arithmetic results.

Waveform inspection still supports initial design understanding, review of specifications and observation points, and diagnosis of failures. Use assertions to check the documented conditions on every run. Map properties requiring other observation or analysis, such as glitches between samples or physical timing, to an appropriate verification method.

## 3. Implement consistent clock and reset semantics

```mermaid
flowchart TD
  accTitle: Turn waveform judgments into repeatable verification checks
  accDescr: Express the observed condition as a requirement with timing, then implement a checker and stimulus. Exercise passing, violating, unreachable, and disabled cases. Add the checks to regression with completion criteria and evidence.
  W["Visual condition, specification, and reproducing case"] --> R["Fix the antecedent, expected result, and observation time"]
  R --> C["Implement assertion and stimulus"]
  C --> T["Check passing, violating, unreached, and disabled cases"]
  T --> G["Check exit code, completion count, cover hits, and evidence"]
  G --> A["Use the same criteria in regression after changes"]
  A -- "Failure or specification change" --> R
```

For clocked concurrent assertions, distinguish the values sampled at an edge from the NBA updates that follow it. Review the choice between `|->` and `|=>`, history references such as `$past`, and interruption through `disable iff`. Allow enough time to observe a consequent launched on the last stimulus sample before ending simulation. See [Sampling and temporal operators](sva-verification.md#3-align-sampling-with-temporal-operators).

The set-priority assertion in [Interrupt example](../../examples/local-sva/README.md) takes the following form. This is an excerpt from the existing checker. See [Source](../../examples/local-sva/irq_checker.sv) for ports, enable logic, and termination control.

```systemverilog
ap_set_wins: assert property (@(posedge clk)
  disable iff (!checker_enabled || !rst_n)
  (launch && event_accept && clear_accept) |=> pend)
  else begin $display("CHECK_FAIL IRQ_SET_WINS"); failed = 1; end
```

Simultaneous acceptance is sampled at edge k. At edge k+1, the assertion checks PEND as updated in the NBA region of k. The specified state update still takes place at k. `launch` is the exercise's end-of-run control. At the end it prevents only new one-cycle consequents from being launched and lets active consequents be observed. A separate assertion that stays enabled during reset checks that synchronous reset clears PEND.

## 4. Check that the checker detects faults

| Checks | Required outcome |
| --- | --- |
| Normal behavior | The condition occurs, the consequent comparison completes, and no violation is reported |
| Known incorrect behavior | The expected assertion name or failure label and a nonzero exit identify the fault |
| Input that never meets the antecedent | Cover identifies insufficient stimulus. Do not count the required behavior as checked |
| Reset or interruption | Distinguish specified cancellation from a completed check whose consequent was observed |
| Disabled or disconnected checker | Regression rejects missing required detections or coverage |
| Immediately before termination | Observe the consequents of checks already launched and report any incomplete checks |

Zero assertion failures can mean the antecedent never held, every attempt was aborted, or the checker was disabled. Check antecedent coverage and required completion paths together with checker connections, enable settings, normal termination, and planned counts. Two-state results do not establish four-state or X/Z behavior.

## 5. Tie assertions to regression verdicts and evidence

If an assertion violation only appears in a log, the aggregate runner can still incorrectly report success. Propagate violation flags and tool results to the process exit code and JUnit. Missing planned cases, early exits, build failures, and timeouts must produce a failed or inconclusive outcome. An unrelated crash cannot count as detection of a deliberately introduced violation.

When aggregating exit codes and counts in Python, keep pass/fail checks independent of `assert` statements that optimization can disable. Use explicit conditions to reject inconsistent results and verify that build failures and missing results fail both with and without optimization. See also [Fix described in the FAQ](../faq.md#q127-can-a-python-runner-rely-on-assert-statements-alone-to-check-exit-codes-and-counts).

Map requirement ID, assertion name and source, failure label, target, configuration, test, seed, RTL and checker revisions, and run ID. Save the waveform, inputs, and sample times so a reviewer can reach them from the failure. Keep failed stimulus as a fixed case or seed and rerun it against the same criteria after the fix. When the specification changes, review assertions and expected results against the revised requirements.

For product use, identify the regression stage, owner, mandatory conditions, and runtime budget. Document which checks are automated, which still require inspection or separate analysis, and the basis for retiring each visual check. Use [Verification plan](../templates/verification-scope.md) and [Sign-off record](../templates/signoff-record.md) for these records.

## 6. Work through an existing example

Use [Interrupt SVA example](../../examples/local-sva/README.md) to check normal verdicts and detection capability without adding a new runner. It covers six requirements, six assertions, and 12 targets. It records normal coverage separately from RTL mutants, checker observation violations, and insufficient stimulus.

```sh
python3 examples/local-sva/run.py
python3 examples/local-sva/run.py --profile nightly
python3 -m unittest discover -s examples/local-sva/tests -v
```

The commands below demonstrate disabling the checker and introducing a defect in a normal case. Both demonstrations should return runner exit code 1.

```sh
python3 examples/local-sva/run.py --checker-off
python3 examples/local-sva/run.py --demo-bug 1
```

An expected counterexample accepted by a diagnostic is different from an unexpected failure of normal regression. The example can exercise both outcomes. Check the SVA syntax used against [Verilator assertion support](https://verilator.org/guide/latest/languages.html#assertions) and [Assertion enable settings](https://verilator.org/guide/latest/exe_verilator.html#cmdoption-assert), and include the tool version and runtime settings in the evidence.
