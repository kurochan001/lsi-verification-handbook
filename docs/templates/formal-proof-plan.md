# Formal proof plan template

[日本語](formal-proof-plan.ja.md)

Before starting formal verification, record what you intend to prove, under which assumptions and over what scope. Document the assumptions, proof depth and any reduced configuration so that a passing result can be interpreted correctly. See the [formal verification procedure](../method/formal-verification.md). Use the blank fields below for your plan.

## Design under verification

| Field | Entry |
| --- | --- |
| Block, top module and revision |  |
| Configuration and parameters to be proved, and differences from the original configuration |  |
| What the reduced configuration establishes for the original (state explicitly if you make no such claim) |  |
| Clock and reset model (e.g. single clock, synchronous reset, reset only at the start) |  |
| Black-box components and how their outputs are modeled |  |
| Abstractions (e.g. replacing a datapath with an arbitrary value) and their justification |  |

## Properties

| ID | Property in your own words | Type (safety, liveness or equivalence) | Requirement ID | Method |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

Select a method such as bounded model checking, k-induction or PDR. Include the depth for bounded checking and k-induction. A bounded check establishes the property only through the stated depth.

## Assumptions

| ID | Assumption in your own words | Justification (specification revision and section, or guarantee from the connected component) | Effect of removing it |
| --- | --- | --- | --- |
|  |  |  |  |

Justify each assumption. Overconstraining the inputs can make required behavior unreachable and allow a property to pass vacuously. Use the cover targets below to check reachability.

## Reachability targets (cover)

| ID | Scenario that should be reachable | Action if unreachable |
| --- | --- | --- |
|  |  |  |

## Auxiliary invariants

| ID | Invariant | How it is represented | Result when removed |
| --- | --- | --- | --- |
|  |  | Assert it as a property to prove |  |

Assert and prove each auxiliary invariant needed for induction. Remove it in a separate run to check whether induction fails without it.

## Checking detection capability

| Field | Entry |
| --- | --- |
| Planned mutation and property expected to produce a counterexample |  |
| How to recognize a counterexample (count a base-case or bounded-check violation, and distinguish it from an inductive-step failure) |  |
| Overconstraint diagnostic (e.g. holding reset asserted) and expected outcome |  |
| Faults the proof cannot detect, such as errors on signals outside the tracked data |  |
| Whether to replay the counterexample in simulation |  |

## Run conditions and records

| Field | Entry |
| --- | --- |
| Tools and versions (Yosys, SBY and solver) |  |
| Per-task timeout and how to report it (a timeout cannot pass) |  |
| Fixed list of planned tasks and how to compare it with the results |  |
| Names and counts of properties, assumptions and targets included in the proof |  |
| Evidence to keep (configuration, logs, counterexample traces and cover traces) |  |
| Remaining scope (unexamined configurations, liveness, multiple clocks or X states) |  |

## Completed example (excerpt)

This excerpt comes from the [single-data-item tracking example](../../examples/local-formal-data-integrity/README.md).

| Field | Example entry |
| --- | --- |
| Reduced configuration | The FIFO has 3 or 12 entries. For 16 entries, the counterexample search exceeded the time limit. |
| Auxiliary invariants | All are asserted and proved. Removing them causes induction to fail on all three targets. |
| Faults the proof cannot detect | Tracking TDATA alone misses errors in TLAST and TKEEP. |
| Comparison with bounded checking | For the 12-entry FIFO, a bounded check at depth 10 misses the overwrite. A counterexample appears at depth 24. |
