# Formally verifying environment progress assumptions and completion deadlines

[日本語](README.ja.md)

It is a small RTL that accepts two requesters in a round-robin fashion and returns a response after a fixed processing time. It explicitly states the conditions under which the receiver advances and proves the deadlines for acceptance and completion. It is educational material that distinguishes between safety (not breaking even if READY is stalled) and the property of finishing within the deadline.

## Preconditions for safety and completion deadlines

It adds finite advancement conditions for the receiver's READY to a circuit that processes requests and holds responses, and inspects the deadlines.

```mermaid
flowchart LR
  accTitle: Preconditions for safety and completion deadlines
  accDescr: It adds finite advancement conditions for the receiver's READY to a circuit that processes requests and holds responses, and inspects the deadlines.
  Q["Two requesters: held until acceptance"] --> A["Round-robin acceptance"] --> S["Processing in the SERVICE stage"]
  S --> R["Hold owner response until READY"] --> C["Complete"]
  F["Limit consecutive cycles with READY at 0"] -. "Assumption for deadline proof" .-> R
  A --> M["Monitor age of acceptance and completion"]
  C --> M
```

The check proves that the finite deadline is never exceeded. An LTL liveness proof with an unbounded fairness assumption would address a different property.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Normally deadline-proof | Finite READY progress condition exists | Safety and acceptance/completion deadlines |
| unfair-safety-proof | No deadline assumption on READY | Safety for hold, ownership, etc. |
| Diagnosis without progress conditions | Deadline violation expected when READY is stopped | Distinguish environment counterexamples from RTL mutations |

## Contract and deadlines

Requests are held until accepted. Responses are held until READY along with the owner, and the next transaction is selected after the current transaction completes. SERVICE specifies the number of processing stages. READY_GAP constrains how long READY can stay at 0.

For normal tasks, it is assumed that READY does not remain zero for READY_GAP consecutive clocks. Thus there can be at most READY_GAP−1 consecutive zeros. It does not assume that a request will eventually arrive, nor does it assume simultaneous arrival of two requests.

In each interval with no intervening reset, check the following conservative deadline.

- Completion of accepted requests: within `SERVICE+READY_GAP+3` clocks from the acceptance edge.
- Acceptance of waiting requests: within `2×(SERVICE+READY_GAP+3)` clocks from the edge where the request is first observed.

The age of the completion monitor is reset to 0 upon acceptance, and the value before each edge update is checked. Therefore, the implementation's comparison value is completion deadline minus 1. Distinguish the sampling order of SVA and counter updates from the elapsed clock count. This is not the result of determining the minimum and maximum measured latency.

`service1-gap2` is a deadline of 6 clocks for completion and 12 clocks for acceptance; `service2-gap3` is a deadline of 8 clocks for completion and 16 clocks for acceptance. A subsequent reset discards unfulfilled obligations and initializes the state and monitoring counters.

## Task

There are 8 tasks per configuration, totaling 16 JUnit tests.

- `deadline-proof` proves 13 conditions without a depth bound, under the stated assumptions. They cover deadlines, response stability, ownership, mutual exclusion, agreement between the monitor ledger and RTL, grants only to requesting sources, and counter behavior. Auxiliary conditions are also assertions.
- `scenario-cover`: Verify reach of seven goals: contention, response wait, completion per requester, long wait, reset during incompleteness, and recovery.
- Confirm four mutation types—starvation due to fixed priority, response loss during wait, processing halt, and owner error—using counterexamples of planned assertions.
- `unfair-safety-proof`: Prove safety even when removing the READY deadline assumption and the completion deadline assertion.
- `detect-missing-fairness`: Request a counterexample that violates the completion deadline under the assumption that READY is stopped. This is not an RTL mutation, but a diagnosis with environmental conditions removed.

This is not an LTL liveness proof under the general fairness assumption that READY eventually goes high. Prove as a safety property that deadlines are not exceeded, based on finite progress conditions.

## Run the example

Use the fixed version of [Shared formal verification procedure](../local-formal-common/README.md).

```sh
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-progress/run.py
python3 examples/local-progress/run.py --task detect-missing-fairness
python3 -m unittest discover -s examples/local-progress/tests -v
```

The default search depth is 24. Reducing the bound may prevent the search from reaching a required deadline violation or cover goal. Do not treat UNKNOWN, TIMEOUT, or unexpected violations as success. Separately save the source, assumptions, and property list, 14 normal reachability goals, 8 mutation counterexamples, and 2 counterexamples with progress conditions removed. The proof uses a single clock, a two-state model, and synchronous reset. Its conclusions do not extend to fairness on physical hardware or freedom from system-wide deadlock. Plan verification involves 3 tests.
