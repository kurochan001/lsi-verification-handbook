# Testbench design template

[日本語](testbench-architecture.ja.md)

Before building a testbench, decide what it will check, where it will observe behavior and how it will determine the result. Assign the items from the [verification plan](verification-scope.md) to stimulus, observation and checking components. Copy this template for each block. Mark any unresolved field “undecided.”

## Scope and boundaries

| Field | Entry |
| --- | --- |
| Target block, top module and revision |  |
| Specification and requirements register revisions |  |
| Boundaries (DUT ports, connections to the parent block, external models) |  |
| Configurations and parameter combinations, with a rationale for each |  |
| Clock and reset types and relationships (synchronous, asynchronous, multiple clocks) |  |
| Out-of-scope functions, why they are excluded, and where they will be checked |  |

## Components

| Component | Role | Implementation in this design | Independence from the DUT and other components |
| --- | --- | --- | --- |
| Stimulus generator | Produce directed, random, boundary and error cases |  |  |
| Driver | Convert stimulus into port signals and follow the handshake rules |  |  |
| Monitor | Observe ports and reconstruct transactions |  |  |
| Reference model | Derive expected values from the specification independently of the DUT |  |  |
| Scoreboard | Compare expected and observed values at the agreed point |  |  |
| Protocol checker | Check handshake and hold rules independently of the expected payload |  |  |
| Coverage | Count hits on planned targets |  |  |
| End condition | Check all expected values, confirm zero outstanding items and emit the completion marker |  |  |

Derive expected values independently of the RTL equations. If the DUT and model share an error, the comparison can pass. Use at least one external reference, such as a published check value, an example from the standard or an independently formulated calculation.

## Timing and observation

| Field | Entry |
| --- | --- |
| When inputs change, including offset from the clock edge |  |
| When outputs are sampled and why |  |
| Whether comparison takes place every clock or per transaction |  |
| Comparison operators (use four-state `!==` or `===` to catch X values) |  |
| How to handle X on a valid output |  |
| What is observed during reset and immediately after release |  |
| How the check avoids dependence on the order of simultaneous events |  |

## Stimulus scope

| Scenario | Included? | Stimulus and row in the directed scenario |
| --- | --- | --- |
| An idle cycle with the interface ready but no request |  |  |
| The next request held while the current operation is in progress |  |  |
| Stalls (deassert ready or delay the response) |  |  |
| At a boundary and one beyond it |  |  |
| An input violating only one rejection or error rule, for each rule |  |  |
| Reset during an operation |  |  |
| Simultaneous events |  |  |

Use directed scenarios to reach every target. Random stimulus can explore additional behavior. A target reached only by random tests can be missed for some seeds.

## Verdicts and logs

| Field | Entry |
| --- | --- |
| Failure labels and the check corresponding to each |  |
| Timeout label, distinct from checker failures |  |
| Completion marker and the counts it must include |  |
| Exit code convention (0 for a pass, nonzero for failure or incomplete execution) |  |
| Evidence to retain (input, seed, logs, waveform, coverage and hashes) |  |

## Checking detection capability

| Field | Entry |
| --- | --- |
| Planned mutations and the labels of checks expected to catch them |  |
| Faulty testbench configurations (e.g. disable a check or corrupt the reference model) and how to detect them |  |
| Scope of unplanned fault injection and how surviving faults are handled |  |

Examine each unplanned fault that still passes. Determine whether it produces identical behavior or exposes a missing scenario. Add a directed case for each missing scenario. See the [review checklist template](review-checklists.md).

## Completed example (excerpt)

This excerpt uses the [Wishbone-to-APB bridge example](../../examples/local-wishbone-apb/README.md).

| Field | Example entry |
| --- | --- |
| Expected values | A stateless Python model expands one transfer into a sequence of clock cycles. The RTL uses a four-state machine. |
| Protocol checker | On APB, check that SETUP precedes ACCESS and signals remain stable while waiting. On Wishbone, allow ACK only in a cycle with a request. These checks use no reference values. |
| Limits of independent checking | A misrouted response or duplicate transfer can satisfy the rules on both interfaces. Only comparison with the reference model detects these faults. |
