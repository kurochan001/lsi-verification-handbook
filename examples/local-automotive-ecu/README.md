# A small ECU with communication protection and a windowed watchdog

[日本語](README.ja.md)

Actually instantiate [E2E guard RTL](../local-e2e-guard/README.md) and verify together the service request from the CPU, the update deadline of normal commands, output inhibition, and recovery. [Automotive verification workflow](../../docs/method/automotive-verification.md) can be expanded from requirements to tests. This is a teaching material for the digital ECU control path, excluding CPU instruction execution, the CAN controller, and physical drive circuits.

## Connections

```mermaid
flowchart TD
  accTitle: Two monitors: communication and execution progress
  accDescr: Separately monitor commands that have passed CRC, ID, and order checks, and the CPU's service request, in case of failure, cancel incomplete commands and inhibit output.
  F["48-bit received frame"] --> G["E2E guard, 1 queue"]
  G --> R["Range check, command reflection"]
  R --> D["Enable, command value"]
  G --> T["Normal command update deadline"]
  CPU["CPU service request"] --> W["Windowed watchdog"]
  T --> S["Latch a fault, cancel the operation, and suppress the output"]
  W --> S
  X["External fault input"] --> S
  S --> D
  S --> G
```

## Time and priority

| Item | Specification |
| --- | --- |
| Command | Reflect normal E2E output at the next edge. Range is 0 to 1000; exceeding the upper limit is a fault. |
| Watchdog | Count the interval d from the ARM/last normal service edge. Allow services where MIN ≤ d ≤ MAX. |
| Early and delayed | Services with d < MIN are early faults. No service at d=MAX is a delayed fault. A service at exactly MAX is normal. |
| Communication deadline. | A valid command must take effect within FRESH_MAX edges of arming or of the last command that took effect. Reflection at exactly the deadline is normal. |
| Invalid frame. | Discard and notify the reason. Retain the previous normal command and do not extend the update deadline. |
| Fault | Retain external, early, delay, communication deadline, and range in cause bits 0 through 4, respectively. Simultaneous causes are ORed. |
| Output suppression. | At the fault edge, enable=0 and command=0. Cancel outstanding commands. Do not commit a result or accept the next input on that edge. |
| IRQ | Set on fault. ack clears only the IRQ; simultaneous fault set takes priority. |
| DISARM | Normally stops and cancels incomplete commands. Faults detected simultaneously take priority over DISARM. |
| Recovery | When the fault input is deasserted and both recover and permit are 1, transition to OFF. Advance to RUN with another ARM operation. |
| Initialization | Clear the guard during reset, OFF, fault, or stop. The first number after resumption is 0. |

Count each edge of `service=1` as one request. Continuously presenting 1 may result in early service. It is not a specification that reproduces edge detection on the WDI terminal of the actual device.

Reception of the input frame and reflection of commands that have passed protection occur on different edges. Receiving an input just before the deadline does not constitute completion of the update. `frame_ok` indicates that a frame passed the guard checks, `applied` that its control command took effect, and `cancelled` that a pending command was cancelled. `pending` indicates the presence or absence of a queue.

```mermaid
stateDiagram-v2
  accTitle: Recovery from stop, execution, and failure
  accDescr: Outputs are suppressed by a failure, and are not resumed by ack. An authorized recovery returns the controller to OFF. A separate ARM command starts execution.
  [*] --> OFF: reset
  OFF --> RUN: ARM
  RUN --> OFF: DISARM
  RUN --> FAULT: External, window, deadline, and scope faults
  OFF --> FAULT: External fault
  FAULT --> FAULT: Ack / recovery without permission
  FAULT --> OFF: Fault clearance, recover, permit
```

## Configuration and inspection

| Configuration | Data ID | MIN | MAX | FRESH_MAX |
| --- | --- | --- | --- | --- |
| `win3-9-fresh13` | 0xA12F | 3 | 9 | 13 |
| `win5-13-fresh19` | 0x35C9 | 5 | 13 | 19 |

The RTL uses an elapsed counter, and Python derives the deadline from the absolute time service history and reflection history. On every cycle, compare readiness to accept, state, command, cause, IRQ, application or cancellation, check pass or discard, and queue contents.

[5 requirements and 23 targets](requirements.json) covers MIN/MAX boundaries, back-to-back servicing, applying a valid command just before its deadline, and deadline behavior under repeated CRC, ID, or sequence errors. It also checks out-of-range values, multiple faults, a fault coinciding with an unfinished command, acknowledgment, unauthorized recovery, simultaneous recovery and ARM, cancellation on reset, and external faults while OFF. The random tests add episodes of normal operation, faults, and recovery. Smoke uses six episodes with one seed. Nightly uses 24 episodes per seed with three seeds.

In both configurations, the designated checkers detect five mutations: disabling early monitoring, shifting the late check by one cycle, letting an invalid frame extend the deadline, applying a command on the same edge as a fault, and allowing ack to clear a fault.

## Execution and completion

```sh
python3 examples/local-automotive-ecu/run.py --out artifacts/automotive-ecu
python3 examples/local-automotive-ecu/run.py --profile nightly --out artifacts/automotive-nightly
python3 -m unittest discover -s examples/local-automotive-ecu/tests -v
```

Use Python 3.10 or later and [Fixed version Icarus](../../tools/ENVIRONMENT.md). Smoke has 30 judgments; nightly has 34 judgments. The default seed is 17; nightly uses 17/18/19.

The completion count requires `inputs=validated+rejected` and `validated=applied+cancelled+reset_cancels`. Distinguish cancellation by reset from normal cancellation. Also verify that the queue is empty, enable=0, and command=0 at the end.

Save the input, expected values, hashes of each source, VCD/CSV, build and execution logs, JUnit, and per-configuration coverage goals. Coverage goals are procedural functional records, distinct from RTL code coverage and diagnostic coverage.

## Scope of reliability and functional safety verification

This example teaches functional safety-related logic operations that detect specified errors, cancel the command within the deadline, and suppress the output. Adding a watchdog with a window does not mean that the physical failure rate or degradation of components has been measured. Mapping is also performed for automotive reliability evaluations, including usage conditions, duration, qualification of actual components, mounting environment, and manufacturing quality. See [Roles of reliability and each evaluation](../../docs/method/automotive-verification.md#reasons-for-prioritizing-reliability-in-in-vehicle-systems).

Output 0 and enable=0 represent the stop policy of this material. This example alone does not establish braking, holding, or degraded-mode behavior in a vehicle, monitoring by an independent clock, a physical response to faults, ISO 26262 compliance, or achievement of the target ASIL.
