# Fault injection plan template

[日本語](fault-injection-plan.ja.md)

Before a fault injection campaign, define the fault model, population, denominator and pass criteria. Choosing categories or a denominator after seeing the results undermines the detection rate. Fill in the fields below. If you report a metric defined by a functional safety standard, such as diagnostic coverage, apply that standard's definitions and procedures.

## Target and purpose

| Field | Entry |
| --- | --- |
| Target block, revision and configuration |  |
| Safety mechanism under test and its specification revision |  |
| Objective (verify that the mechanism detects faults, identify weaknesses or calculate a required metric) |  |
| Observed outputs and safety mechanism notification signal |  |
| Workload (stimulus) and why it is representative |  |

## Fault model

| Field | Entry |
| --- | --- |
| Fault types (single-cycle bit flip, persistent stuck-at-0 or stuck-at-1, or others) |  |
| Target elements (all registers, memories, combinational logic outputs) |  |
| How to extract the list of targets from the circuit |  |
| Injection times (all cycles, a subset, or random selection with a recorded seed) |  |
| Injection method (simulator force, an instrumented copy or another method) and rationale |  |
| How to confirm each injection took effect (e.g. read the value immediately afterward) |  |

## Outcome classification

| Outcome | Definition | How to determine it in this campaign |
| --- | --- | --- |
| No effect | Observed outputs match the fault-free run |  |
| Detected by the safety mechanism | The mechanism signaled the fault within the specified time |  |
| Undetected output mismatch | The observed outputs differ and the mechanism issued no notification |  |
| Timeout | The run did not complete within the stated limit |  |

Decide here whether to count timeouts conservatively as undetected or report them separately. Test the classification code with synthetic cases whose outcomes are known.

## Denominator and exclusions

| Field | Entry |
| --- | --- |
| Population (total number of faults) |  |
| Faults excluded in advance and the justification, such as absence of a structural path to an observed output |  |
| Exclusion register and criteria for expiry, such as a change to the target RTL |  |
| Detection rate denominator (only faults with an effect, or all targeted faults) |  |
| If sampling, sample size and interval construction, such as an exact binomial interval |  |
| Upper bound on the false failure probability and how to verify it |  |

Simulating excluded faults and observing that they have no effect can provide additional evidence for an exclusion.

## Pass criteria and records

| Field | Entry |
| --- | --- |
| Pass criteria (minimum detection rate and treatment of undetected faults) |  |
| Whether to retain breakdowns by register and fault type |  |
| Evidence to retain (fault list, injection records, classification and waveform window) |  |
| Where to record weaknesses discovered in the results |  |
| Residual risks (unmodeled faults and workload bias) |  |

A high detection rate can hide gaps in the set of registers being compared or in recovery behavior. Examine the breakdown and check whether any fault leaves a wrong final value even after the mechanism signals an alarm.

## Completed example (excerpt)

This excerpt comes from the [fault injection campaign example](../../examples/local-fault-campaign/README.md).

| Field | Example entry |
| --- | --- |
| Building the target list | Extract flip-flops from the Yosys netlist. Collecting every `reg` declaration would include combinational signals. |
| Advance exclusions | Forward connectivity analysis identifies two bits with no path to an observed output. Record the result in the exclusion register with the RTL hash. |
| Timeouts | Conservatively count a run that does not finish as a timeout even if it raised an alarm. |
| Out of scope | The campaign makes no claim about metrics defined by a functional safety standard. |
