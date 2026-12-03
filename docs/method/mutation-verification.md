# Using mutation testing to measure a testbench's ability to detect defects

[日本語](mutation-verification.ja.md)

This document expands on Stage F of [General verification procedure](spec-to-verification-method.md). Create mutations by intentionally introducing small errors into the circuit, and investigate whether existing stimuli, scoreboards, SVA, and formal verification properties can detect those errors. A technique also called mutation testing, mutant testing, or mutation coverage. [YosysHQ MCY](https://yosyshq.readthedocs.io/projects/mcy/en/latest/index.html) also provides an implementation for evaluating the verification environment.

The following describes the operational procedures defined in this repository and confirmation examples using the instructional circuit. Alongside manually created mutations, the repository includes [An execution example of automatically generating candidates in MCY](../../examples/local-auto-mutation/README.md). This does not evaluate detection rates in products.

## 1. What to evaluate

| Method and purpose | What is intentionally altered | What is evaluated |
| --- | --- | --- |
| Mutation testing | RTL/netlist conditions, constants, connections, state updates, etc. | Whether the existing verification environment can detect misimplementations |
| Fault injection in safety and security mechanisms | Bit flips, stuck-at, transient signal anomalies, etc. | Whether circuit detection, correction, containment, and recovery are as required |
| Dynamic CDC metastability-effects injection | Timing such as when values become visible after synchronization | Whether transfer and reception processing can withstand uncertain delays |

Even when using the same injection mechanism, separate the purpose, fault/mutation model, denominator, and pass criteria. In mutations, if the checker detects a specification violation caused by the mutation and the test fails, it is considered detected. In safety mechanism fault injection, the circuit may correct, notify, and recover as specified, and the check may pass. Neither adopts the judgment that 'simulation should stop if an anomaly occurs'.

While code and functional coverage measure reachability, this verification checks whether the intended faults reach the decision logic. It is used in conjunction with coverage to find verification environment deficiencies such as missing comparisons, masks that are too broad, or antecedents of assertions that do not hold, even at 100% reachability.

## 2. Select mutations from requirements and assumed faulty implementations

First, link important requirements with errors that are easy to overlook in reviews to create a small number of mutations. As a general rule, apply one change per mutation. When applying multiple changes simultaneously, treat them as a separate plan, as they may cancel each other out or cause confusion about the cause.

- Change the comparison boundary: `<` and `<=`, FIFO full/empty, minimum/maximum values.
- Change the priority: events and clear, reset and update, arbitration of multiple requests.
- Change masks or conditions: enable, permissions, byte enables, error detection conditions.
- Modify the data by dropping high bits or swapping lanes, IDs, or addresses.
- Change state updates: reset values, missing holds, counter increments/decrements, missed or duplicate events.
- Change timing or order: shift responses by one cycle, break data holding during wait states.

A mutation may still be a valid implementation if it changes only a latency allowed by the specification or the data presented while invalid. Register the mutation ID, differences before and after the change, target configuration and requirements, expected behavioral differences, inputs that cause the difference, and expected detection points. Do not simply increase the number of mutations indiscriminately; also check for biases per requirement, hierarchy, and type.

## 3. Run against an original-design baseline

1. Fix the versions of the specification, RTL, verification environment, configuration, assumptions, and tools. Confirm that the planned tests and proofs for the original circuit pass and that the checker is effective.
2. Keep the original circuit and use separate workspaces, builds, and outputs for each mutation. Confirm that the intended changes have entered the model to be executed by checking the diff and build inputs.
3. Execute with the same input conditions and checker as the original circuit. Do not change the verification side's expected values to match the mutated outputs. For random tests, also save the seed, constraints, and actual inputs.
4. Check the failed checker, requirement, timestamp, comparison values, and waveform, and classify whether the intended error was detected. Record the mapping even if a different checker detects the fault.
5. If not detected, examine reachability, propagation, observation, and judgment; improve stimulus, observation points, comparisons, assertions, and assumptions.
6. After improvement, re-execute both the original circuit and the mutation. Verify that the original circuit has not been inadvertently caused to fail, and also check normal regression.

Retain the initial evaluation and the evaluation after improvement based on undetected cases as separate versions/executions. Do not report detection after adding tests tailored to the mutation as if it had been detectable before the addition.

```mermaid
flowchart TD
  accTitle: The flow of comparing with the original design and confirming mutation detection.
  accDescr: Confirm the original design passes, and inspect mutations with the same inputs and checker. Separate checker detection from investigation of undetected or unexecutable cases.
  O["Verify the original design in the existing environment."] --> P{"Did the original design pass?"}
  P -- "No" --> B["Resolve issues with the original design, expected values, and environment first."]
  P -- "Yes" --> M["Mutate one location and execute with the same input and checker."]
  M --> J{"Did the valid checker detect a behavioral difference?"}
  J -- "Yes" --> D["Detection D: Record label, requirement, and timestamp."]
  J -- "No" --> A["Investigate stimulus, propagation, observation, judgment, and execution state."]
  A --> C["Classify as Undetected S, Equivalent E, Inapplicable A, Invalid I, and Incomplete Q"]
  C -- "When the verification environment is improved" --> O
```

Proceed to Detected D only when it can be confirmed that the planned verification detected a specification violation. Leave build failures and real-time timeouts in the investigation and classification step of the diagram.

Distinguish a defect detected by the usual comparison or assertion from a compilation failure, simulator crash, or runner timeout. If a checker enforcing a response deadline defined in the specification detects a violation, it is Detected; do not add mere execution timeouts to Detected. Candidates from formal verification `unknown` or induction steps only are not counted as Detected without confirming a reachable counterexample.

## 4. Analyze Undetected and distinguish mutations that do not change behavior

For undetected mutations, check the following in order.

1. **Whether the change was applied**: Whether a different configuration or a cached model was executed.
2. **Whether it was activated**: Whether the stimulus reached incorrect conditions or boundaries. Whether it was prohibited by excessive assume statements or constraints
3. **Whether the difference propagated**: Whether a difference appeared in the output, state, or notification. Whether it is overwritten by subsequent updates or hidden by a mask.
4. **Whether it was observed**. Did the difference reach a signal that the monitor or checker observes within its observation window? Whether the difference is lost due to width or type conversion.
5. **Whether it was judged**. Look for a missing comparison, excessive tolerance, disabled assertion, or failure that never reaches the runner.

Mutations may exhibit the same behavior as the original circuit in the target configuration. Unused bits, invalid data periods, and the like are examples. However, passing a test alone does not allow a determination of equivalence. Define the observation points, inputs, initial states, and configurations that the specification distinguishes, and provide evidence through equivalence checking or independent analysis as needed. [MCY methodology](https://yosyshq.readthedocs.io/projects/mcy/en/latest/methodology.html) also handles the distinction between mutations that change behavior and those that do not.

If the scope of equivalence determination is too narrow, differences that should be detected may be excluded. Do not treat results where no difference was found at a finite depth as proofs of unbounded equivalence. Additionally, if the testbench fails a mutation judged to be equivalent, review both the premises and observation points of the equivalence and the tolerance range of the testbench.

### Classifying undetected cases and unexecutable cases

Execute mutations with the original circuit's pass as the baseline, and classify them as detected, undetected, suspected equivalent, or unexecutable.

```mermaid
flowchart TD
  accTitle: Classifying undetected cases and unexecutable cases
  accDescr: Execute mutations with the original circuit's pass as the baseline, and classify them as detected, undetected, suspected equivalent, or unexecutable.
  B["The original circuit passes the same verification."] --> M["Apply the mutation and execute."] --> E{"Was the checker enabled and executed successfully?"}
  E -- "No" --> X["Record build failures, timeouts, etc., separately."]
  E -- "Yes" --> C{"Was the intended violation detected?"}
  C -- "Yes" --> D["Detected: Save labels and observations."]
  C -- "No" --> U["Investigate insufficient stimulus, observations, or judgment, and equivalence."]
```

Do not count compilation failures or unrelated crashes as detection successes. Record the reasons for classifying mutants as equivalent, any exclusions, and the denominator separately.


<a id="5-検出率と未完了を集計する"></a>

## 5. Aggregate detection rates and incomplete results

Fix the campaign version and mutation list, and count the following separately.

| Category | Verdict |
| --- | --- |
| Detected D | Mutations that cause specification violations under legal conditions, detected by a valid checker |
| Undetected S | The mutant demonstrably changes specified behavior, yet the planned checks completed without detecting it |
| Equivalent E | There is evidence of no behavioral difference within the recorded conditions and observation scope. |
| Not applicable A | The reasons for not applying to the target configuration and mutation plan have been reviewed. |
| Invalid I | Unable to construct the mutation, or syntax/elaboration fails. |
| Incomplete Q | Not executed, timeout, tool error, undetermined behavioral difference/equivalence, failure with unidentifiable cause, etc. |

Cross-check the total count as `C = D + S + E + A + I + Q`. An undetected mutant needs evidence before it can be classified as E. If both a behavior difference and equivalence remain unresolved, retain Q and investigate. D does not mix existing failures of the original circuit or failures caused by inputs that violate the specification.

If the detection rate for determined non-equivalent mutations is `D / (D + S)`, explicitly state that it is the rate within the determined scope. To show progress across the full target set, including incomplete items, report `D / (C - E - A - I)` and a breakdown of Q. If the denominator is 0, the rate is undefined; show the count instead. This aggregation formula is an operational proposal for this procedure and is not a common definition for external tools.

For example, with C=20, D=12, S=3, E=2, A=0, I=1, and Q=2, the detection rate among resolved nonequivalent mutants is 12/15=80%. The detected fraction when incomplete items are included is 12/17. This is an arithmetic example for explanation, not an execution record. Show both denominators and the reasons for exclusions. Keep incomplete items visible so their omission cannot inflate the apparent detection rate.

Aggregate by type, requirement, hierarchy, and configuration, and do not offset undetected critical requirements with detections of numerous simple mutations. A 100% detection rate does not prove that errors in unselected incorrect implementations, defects not covered by the mutation model, or common errors in the specification or checker have been eliminated. Distinguish from ATPG fault coverage and safety mechanism diagnostic coverage.

## 6. Interrupt example

The existing explanatory model performs the following checks. Expected values such as set priority are provisional specifications for this example.

| Mutation | Conditions that cause differences | Checker expected to detect the mutant |
| --- | --- | --- |
| Prioritize clear when event and W1C are accepted simultaneously | Event and clear are accepted simultaneously | `ap_set_wins` / `IRQ_SET_WINS` |
| Stop saving events to PEND if IRQ_EN is disabled | Event accepted during mask | `ap_set_only` / `IRQ_SET_ONLY` |
| Break PEND retention during no-operation | Neither event nor clear | `ap_hold` / `IRQ_HOLD` |

There are results using Verilator in [Recorded SVA results](sva-verification.md#10-what-was-verified-in-the-code-example). [Formal verification confirmation example](formal-verification.md#8-check-for-missing-proof-obligations-and-assess-defect-detection) detects a clear-priority mutation. Adding an assumption that forbids the conflicting inputs lets the proof pass while leaving the required cover target unhit.

These are neither evaluations of the product DUT nor campaigns using a large number of automatically generated mutations. This is a reference to the confirmation results of existing explanatory code, not something re-executed with additions to this document.

In [Local ECC example](../../examples/local-ecc/README.md), bit error injection into the input codeword and mutation of the correction circuit itself are executed separately. One- or two-bit errors in the normal circuit are stimuli to verify specification-defined correction and detection, not circuit mutations. Record miscorrections and undetected errors caused by three- and four-bit faults separately. They are diagnostic results outside the code’s guarantees. The planned checkers detect five kinds of faulty implementation in [SPI example](../../examples/local-spi/README.md) and four in [Timer watchdog example](../../examples/local-timer-watchdog/README.md). [Asynchronous FIFO](../../examples/local-async-fifo/README.md), [I²C](../../examples/local-i2c/README.md), and [APB, timer, and watchdog](../../examples/local-apb-timer/README.md) each have four types of mutation detection prepared. [AHB-Lite](../../examples/local-ahb/README.md) detects address/data mismatches and one-cycle ERROR; [AXI4-Lite](../../examples/local-axi/README.md) also detects dependency on bus values after acceptance and violations of response retention. These are locally operating teaching materials.

## 7. Evidence and completion determination

For each mutation, record at least the following.

- Campaign ID and version, mutation ID, target requirement, revision, configuration, and hierarchy.
- Version, diff, and hash of the original circuit and the mutation, and version of the mutation generator and settings.
- Expected behavioral difference, expected detection point, basis for behavioral difference and equivalence, and applicable conditions.
- Pass evidence of the original circuit, test seed, constraints, and inputs, and version of the checker, assumptions, and tools.
- Execution ID, classification, first failure, timestamp, comparison values, logs, waveforms, and counterexamples.
- Cause of undetected mutations and countermeasures, versions and results of the verification environment before and after improvement, and review.

Completion is determined by confirming that the classification and evidence of planned mutations are complete, that there is a response to undetected or incomplete requirements, and that the original circuit also passes after improvements. For remaining undetected items, add reasons, impacts, alternative verifications, owners, and deadlines. When removing target mutations or excluding them from the denominator, document the rationale as a plan change.

Connect results to [Sign-off record](../templates/signoff-record.md). If performed in CI, specify targets, resource limits, and plan versions, such as verifying representative mutations on changes with short execution time and running broad mutation sets periodically. Do not confuse normal product regression runs with runs where intentional failures are detected.

The [APB bridge](../../examples/local-bus-bridge/README.md) exercises four mutation classes covering decode, error response, write data, and APB phase. The [AXI4](../../examples/local-axi4/README.md) exercises four covering data, ID, RLAST, and strobes. In AXI4, since identical data before and after a partial write prevents detection of strobe ignoring, construct fixed stimuli with different data. Inject deliberate violations into [Independent protocol checker](../../examples/local-bus-validation/README.md) itself and confirm that each expected check fires.

[System-level exercises](../../examples/local-system-regression/README.md) introduces mutations in DMA boundary splitting and interrupts, request and response routing, missing discards at clock-domain crossings, stale responses after timeout, and low-power isolation and retention. In equivalence examples, use mutation BMC with internal auxiliary conditions removed to verify mismatches on the external interface, ensuring that differences in internal state alone are not mistaken for defects.

In addition to RTL mutations, [Seven additional verification cases](../../examples/local-advanced-regression/README.md) covers incorrect units, state checks, and IRQ handling in C drivers, deliberate corruption of expected values, disagreements between backends, and a missed deadline after a progress condition is removed. Do not include diagnostics that cause normal RTL to fail with incorrect expected values in the RTL defect detection rate. Verify the injection targets, expected labels, and classifications for each case.

## 8. Primary sources

- [YosysHQ MCY](https://yosyshq.readthedocs.io/projects/mcy/en/latest/index.html): An example of a tool that evaluates testbenches with mutations.
- [YosysHQ MCY methodology](https://yosyshq.readthedocs.io/projects/mcy/en/latest/methodology.html): Reference for the approach handling pass/fail of the original circuit, behavioral differences/equivalence, and mismatches with the verification environment.

The mutation selection procedure, classification/aggregation, and recording format are operational plans defined in this repository.

## Additional examples to run locally

The [Failure minimization example](../../examples/local-failure-reduction/README.md) shortens the operation sequence while preserving the mutation's detection label. [New integration and UVM examples](../../examples/local-workflow-regression/README.md) also requires planned labels and non-zero exit codes, and records diagnosis of incorrect expected values separately from the RTL mutation detection rate.

## Compare before and after using automatically generated candidates.

In [MCY example](../../examples/local-auto-mutation/README.md), 32 cases are actually generated for smoke and 96 for nightly. One of these is a design with no changes that MCY always adds; it serves as a control requiring equivalence separately and is not included in the candidate count or denominator. Evaluate the same candidates using weak tests, strong tests that examine all-function state transitions, and unbounded functional equivalence proofs. Equivalence is observed by monitoring pending and irq, excluding unspecified diagnostic outputs.

Save raw SQLite results, generated instructions, RTL, comparison logs, proofs, and counterexamples, then recalculate classifications. Distinguish between equivalent candidates, undetected, detected, contradictory judgments, and incomplete, and do not add compilation failures to the detection rate. The conclusion of 100% detection rate is limited to the finite candidates generated and the comparison scope described.
