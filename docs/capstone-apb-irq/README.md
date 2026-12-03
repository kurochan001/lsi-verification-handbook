# APB interrupt controller verification capstone

[日本語](README.ja.md)

This exercise takes you through extracting requirements, defining verification items and interactions, comparing results, writing SVA, measuring coverage, managing changes, accepting results, and deciding on sign-off. Use [Completed verification plan](verification-plan.md) and [Completed sign-off record](signoff-example.md) to check the basis for your decisions.

<a id="1-対象と仕様課題"></a>

## 1. Design under test and specification questions

The design under test is the [Existing APB and interrupt example](../../examples/local-apb-irq/README.md). It has a 32-bit CONFIG register, four PENDING bits, write-one-to-clear (W1C) behavior, and an IRQ output. Use the single-clock teaching configuration with an active-low synchronous reset and 0, 1, or 3 wait states. The exercise covers neither full APB conformance nor product sign-off for CDC, power, or physical timing.

First, write down how you would resolve the following questions with the specification owner. For this exercise, use the interpretation in the right column.

| What it checks | Specification adopted for the exercise |
| --- | --- |
| What happens to an event that arrives while masked? | Latch it in PENDING.  |
| Which takes priority when a clear and an event coincide? | Revision r1 gives priority to setting the bit. Revision r2 explicitly changes the priority to clearing the bit.  |
| When does W1C act: during SETUP, during a wait state, or on successful completion? | At the rising edge that completes a successful write. An error response leaves the register unchanged.  |
| Which value does a read return if a state update occurs on the same edge? | Return the value from immediately before that edge's update.  |
| What does reset discard? | Clear CONFIG and PENDING, and deassert IRQ.  |

These decisions define the teaching example. In an actual project, record the real specification owner's answer and approval. [Specification for the revision exercise](../../examples/local-spec-change/spec.md) specifies the differences between r1 and r2 and the scope of automated checking.

<a id="2-固定計画で実行する"></a>

## 2. Run a fixed verification plan

Set up Python 3.10 or later, a POSIX environment, Icarus Verilog, Verilator 5.052, a C++20 compiler, and make. The exercise requires neither UVM nor a commercial license.

```sh
mkdir -p artifacts
# Select three entry points. The standalone APB example runs all three wait-state configurations, making five jobs in total.
python3 tools/run_regression.py --profile nightly \
  --example local-apb-irq --example local-apb-irq-coverage --example local-spec-change \
  --command-timeout 60 --build-timeout 600 --out artifacts/capstone \
  --list > artifacts/capstone-plan.json
python3 tools/run_regression.py --profile nightly \
  --example local-apb-irq --example local-apb-irq-coverage --example local-spec-change \
  --command-timeout 60 --build-timeout 600 --out artifacts/capstone
python3 tools/regression_report.py --plan artifacts/capstone-plan.json \
  --campaign artifacts/capstone --out artifacts/capstone-report
```

`--list` saves the plan for the same arguments without executing it. If a run fails, preserve the first result, identify the cause and affected scope, and rerun into a new output directory. See [Reporting instructions](../../tools/REPORTING.md) for specifying multiple attempts.

```mermaid
flowchart TD
  accTitle: From the APB interrupt specification to sign-off
  accDescr: Resolve specification questions, derive requirements, and build a verification plan. After execution, reconcile checker verdicts with coverage hits, assess gaps after the specification change, and decide whether to sign off or defer.
  S["Resolve specification issues"] --> P["Fix requirements, items, configurations, and goals"]
  P --> R["Independent comparisons and SVA<br/>Cross and line coverage"]
  R --> C["Reconcile initial failures, reruns, and accepted results"]
  C --> D["Record scope, outstanding checks, and residual risks"]
  D --> J["Decide whether to sign off or defer"]
  P --> V["Revision r2 specification change"] --> R
```

## 3. Read the results

The original APB and interrupt example compares responses, state, and IRQ on every cycle and checks detection of the predefined mutants. The cross-selection example uses observed results to select additional conditions. It credits hits only in cases that completed the required comparisons successfully. Both target r1.

The specification-change example replays the same input sequence for r1 and r2. Icarus covers 0, 1, and 3 wait states. Native SVA and line coverage are measured with one wait state. Assertions check the four-bit next state and IRQ. Seven cover properties exercise per-bit conflicts, reset, masked events, and enabled events. The line coverage denominator comes from counters in the register RTL compiled for each revision. That measurement covers the register RTL at the selected wait setting. Whole-wrapper and all-configuration coverage need separate runs.

Keep separate denominators for functional crosses, SVA covers, and line coverage. Link hits on required conditions to comparisons that establish the expected results in those same conditions. Discard hits produced when checkers were disabled or a case failed before completing its checks.

## 4. Trace the specification change

First read `r2/wait*/old-checker.log` in the [Specification change example](../../examples/local-spec-change/README.md). This failure exposes an expectation from the old specification. The r2 behavior conforms to the changed requirement. Review the specification and trace the change to the RTL, independent expectations, SVA, requirement IDs, goals, and expected mutation outcomes.

For r2, derive expected values from the per-bit update order and revise the SVA independently using a truth table. The reference model must derive PENDING independently of the DUT's PENDING output. Also verify that the other revision's SVA detects `CAP_PRIORITY`.

`traceability/report.json` reconciles eight conflict coverage goals for the two changed requirements in each revision and wait setting. `stale-evidence.json` rejects stale plan hashes. This does not reapprove the complete r1 requirements catalog or cross-coverage model for r2.

## 5. Decide whether to sign off

[Completed sign-off record](signoff-example.md) distinguishes automated verification of the r1 teaching scope from human approval. For r2, the changed requirements can be verified. Overall sign-off stays on hold pending review of the rest of the catalog and cross-coverage model for the revision. Add the necessary items and complete the decision for your design.

Use the worked solution to check your reasoning. Replace the exercise's source revisions, run IDs, failure reasons, rerun scope, outstanding checks, and approvers with those for your project.
