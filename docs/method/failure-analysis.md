# Reproducing a failure and isolating its cause

[日本語](failure-analysis.ja.md)

When a run fails, first preserve the inputs, target revision, configuration, command, and first error. Applying a fix first can make the original failure impossible to reproduce. [Hands-on exercise](../../examples/local-failure-triage/README.md) introduces six problems in an interrupt circuit and reruns the same inputs to check the fixes. See also [Bug report template](../templates/verification-issue.md).

## 1. Distinguish infrastructure failures from design failures

| Symptom | Evidence to inspect first | Next step |
| --- | --- | --- |
| Tool cannot start | Command, executable, PATH, dependency packages, and launch error | Repair the environment and rerun. The design verdict remains unknown |
| Execution exceeds its time limit | Elapsed wall-clock time, timeout, last log message, and simulation time | Distinguish a slow build, process hang, indefinite stall, and violation of a progress requirement |
| Comparison failure | Inputs at acceptance, basis of the expected result, observed value, and first mismatch | Compare the RTL and the reference model separately with the specification |
| Assertion violation | Antecedent, launch and check times, reset and disable conditions, and history validity | Determine whether the design violated the specification or the property or sampling rule is wrong |
| Exit code zero with insufficient observation | Completion marker, native measurement database, and effective checker settings | Check whether mandatory conditions occurred and the checker and measurement instrument actually ran |

A timeout or crash does not establish that the intended checker detected the defect. Zero violations cannot establish a pass if an assertion was disabled, its antecedent never held, or the test ended early.

## 2. Investigate the first mismatch

```mermaid
flowchart TD
  accTitle: Failure analysis and regression testing
  accDescr: Save the original evidence and reproduce the failure, compare the observed values with the specification to isolate the cause, then run identical inputs and related tests after the fix.
  S["Save the original inputs, revision, log, and waveform"] --> R["Reproduce with the same command"]
  R --> D["Compare the first mismatch with the specification"]
  D --> C["Distinguish RTL, expected values, checker settings,<br/>and execution environment"]
  C --> F["Record the cause and fix"]
  F --> T["Reverify with identical inputs<br/>and run related regressions"]
```

Suppose the specification says an event takes priority over a simultaneous W1C clear, and the comparison of `pending` fails. The same comparison failure can reflect either of the following problems.

- Observed 0, expected 1. If an independent calculation from the specification also gives 1, investigate the RTL.
- Observed 1, expected 0. If the specification gives 1, investigate the reference model or comparator.

A comparison can pass if the DUT and reference model both incorrectly give clear priority. [AI proposal review exercise](ai-verification-review.md) also examines this shared defect. For a complex specification, a single point on a waveform may be insufficient to establish the cause. Record any specification question or need for additional observation.

## 3. Minimize the reproducing case

First reproduce the failure with the same seed, configuration, and input sequence. If it does not reproduce, check for unrecorded settings, uninitialized state, races, tool versions, and effects of parallel execution. When shortening the input sequence, check that the same failure label and causal chain remain. See also [Automatic sequence minimization example](../../examples/local-failure-reduction/README.md).

Include the actual waveform and input paths in the reproduction command. When using a command with absolute paths in another environment, update the input and tool locations and recheck the original hashes.

[Random search management](random-search-management.md#4-verify-reproducibility-in-three-stages) distinguishes regeneration from a seed, replay of saved inputs, and replay of a minimized case. [Exercise](random-search-management-walkthrough.md#2-save-the-axi4-stream-failure-and-replay-it-as-a-fixed-input) saves the minimized result in a case collection, then tests the correct RTL and a known mutant in a new build.

## 4. Define when a fix is complete

Check that the same input fails before the fix and passes afterward. Tie the fix rationale to the specification source so the expected result cannot be changed simply to match what the design produced. Select related regressions for nearby conflict conditions, reset recovery, and other configurations.

In the defect report, record confidence in the cause, scope of impact, fix diff, regression tests, and conditions still unverified. Save the original failure and post-fix results separately. When consolidating accepted results from multiple runs, use [Run history report](../../tools/REPORTING.md) to preserve traceability to the initial failure.

See [Glossary](../glossary.md#13-failure-analysis) for terms such as first mismatch, candidate cause, and reproducing case, and [FAQ](../faq.md#14-failure-analysis-and-reproduction) for questions about comparison failures, timeouts, and flaky tests.
