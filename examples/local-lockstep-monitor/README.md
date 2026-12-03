# Verifying lockstep comparison, fault injection, and recovery from a safe state

[日本語](README.ja.md)

This is a teaching example that compares two small arithmetic cores receiving the same operations, detects mismatches, and transitions to a safe state. It separately verifies 1-bit fault injection, retention of comparison results, output locking, resynchronization upon recovery, and detection of illegal instructions.

## Detection of mismatches and transition to a safe state

```mermaid
flowchart LR
  accTitle: Lockstep comparison and recovery
  accDescr: Apply the same operation to both cores and compare the results. If a mismatch occurs, transition to a safe state and resynchronize via recover.
  O["op, operand"] --> C0["Core 0"]
  O --> C1["Core 1"]
  F["fault_inject<br/>Flip one bit"] --> C1
  C0 --> M{"Comparison"}
  C1 --> M
  M -->|Match| R["result, done"]
  M -->|Mismatch| S["safe and error_code=1<br/>result=0"]
  I["Illegal instruction"] --> E["error_code=2"]
  S --> V["recover"]
  E --> V
  V --> C1
```

The figure illustrates the relationship between monitoring and recovery in the teaching material. This does not reproduce lockstep operation or safety certification of a real CPU.

## Specification

| Operation | `op` | Behavior |
| --- | --- | --- |
| ADD | 00 | `acc + operand` |
| XOR | 01 | `acc ^ operand` |
| LOAD | 10 | `operand` |
| ILLEGAL | 11 | Transition to a safe state as an illegal instruction |

- The two cores receive the same `op` and `operand` and have an 8-bit accumulator.
- When `fault_inject=1`, invert the next-state `FAULT_BIT` of core 1. If the comparison results in a mismatch, set `error=1`, `safe=1`, `error_code=1`, and `result=0`.
- Do not accept new operations while `safe=1`. `done` is 1 for only one cycle immediately after the edge that accepted the operation.
- If `recover=1` and `error=1`, resynchronize core 1 to core 0 and clear `error`, `safe`, and `error_code`. Even if an operation occurs in the same cycle, prioritize recovery.
- Detect illegal instructions via monitoring before comparison and set `error_code=2`. Do not update the core state.
- `FAULT_BIT` is a configuration parameter that switches between 0 and 7.

## Do not commit mismatches; revert to the last valid value.

If the cores disagree on an operation, neither core commits its proposed next accumulator value. Maintain the last valid value and align core 1 to core 0 upon recovery.

```mermaid
stateDiagram-v2
  accTitle: Lockstep normal operation, safe state, and recovery.
  accDescr: Fix the output to 0 on a mismatch or illegal instruction, and do not execute operations on the recovery edge, return to the last valid value.
  direction LR
  [*] --> Normal: Reset
  state "Normal state." as Normal
  state "Safe state: result=0" as Safe
  Normal --> Normal: Match
  Normal --> Safe: Error detection
  Safe --> Safe: Ignore operation
  Safe --> Normal: recover
```

| Input, time point | Accumulator to hold | result | error / safe / code | done |
| --- | --- | --- | --- | --- |
| Fault injection from normal value 0xAA to ADD 1 | Maintain 0xAA | 0 | 1 / 1 / 1 | 1 |
| Present LOAD in safe state | Maintain 0xAA | 0 | 1 / 1 / 1 | 0 |
| Present recover and operation simultaneously | Resynchronize to 0xAA, operation not executed | 0xAA | 0 / 0 / 0 | 0 |
| Subsequent normal ADD 1 | Update to 0xAB | 0xAB | 0 / 0 / 0 | 1 |

The table shows values after each edge. Compare error_code on every cycle. Credit the coverage goal only after observing the recovered state. Asserting recover alone does not count. Place observation cycles even after the final operation, and compare the last result, done, and error.

## Independent expected results and testbench structure

Python implements two accumulators, bit-flip faults, comparison, safe state, and recovery separately from the RTL. Compare `result`, `error`, `safe`, `error_code`, and `done` each cycle.

| Configuration | Fault injection bit |
| --- | --- |
| `bit0` | Bit 0 |
| `bit7` | Bit 7 |

[Requirements catalog](requirements.json) lists 3 requirements and 12 targets. The fixed scenario includes ADD, XOR, LOAD, fault detection, ignoring operations in the safe state, normal operation after recovery, re-detection if the fault persists, illegal instructions, and reset recovery.

## Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Ignore `FAULT_BIT` in comparison | LOCKSTEP_COMPARE |
| 2 | Do not raise `safe` or fix the output even on mismatch | LOCKSTEP_CONTAIN |
| 3 | Produces the wrong result on recovery | LOCKSTEP_RESULT |
| 4 | Treats an illegal instruction as a normal instruction | LOCKSTEP_ILLEGAL |

Mutation 1 is detected by `error` on the fault-injected operation, mutation 2 by `safe`, mutation 3 by `result` on the recovery cycle, and mutation 4 by `error_code` after an illegal instruction. Negative test observations do not add to the 12 normal targets.

## Run the example

```sh
python3 examples/local-lockstep-monitor/run.py --out artifacts/lockstep-monitor
python3 examples/local-lockstep-monitor/run.py --profile nightly --out artifacts/lockstep-nightly
python3 -m unittest discover -s examples/local-lockstep-monitor/tests -v
```

Smoke adds 120 operations × 1 seed, and nightly adds 600 operations × 3 seed to the fixed scenario. JUnit reports seven smoke and nine nightly cases per configuration, for totals of 14 and 18. There are seven self-tests.

## Verification scope

On 2026-10-28, with Python 3.14.7 and Icarus Verilog 14.0 development version, smoke/nightly for both configurations, 12 targets, 4 types of mutations, and 5 confirmed items succeeded.

After the review fix on 2026-10-29, smoke/nightly for both configurations succeeded, and the self-test consists of 7 items. Added recurrence-prevention cases and figures, and cross-checked the executed source hash against the current file.

This material demonstrates digital monitoring behavior with an 8-bit arithmetic core and 1-bit fault injection. The example does not establish lockstep behavior on a physical CPU or address delay, clock, power, or common-cause faults or the physical implementation of fault injection. It provides no guarantee of a safety integrity level, diagnostic coverage, or certification such as ISO 26262. `recover` is a resynchronization operation for the material, not the product's safety recovery procedure itself.
