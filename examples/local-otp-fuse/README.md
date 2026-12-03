# OTP memory programming, redundancy, and power interruption

[日本語](README.ja.md)

OTP (One-Time Programmable, fuse) is a memory that can be written only once after chip manufacturing. It holds keys, configuration, trimming values, and lifecycle state. Cells change only from 0 to 1 and cannot be reverted. Writing requires a long pulse, and power may be cut during the process. Therefore, the following points, which are not present in ordinary registers, must be verified.

- After writing, it must not be rewritten again (lock).
- Cell defects (failure to become 1, or being 1 from the start) must be absorbed by redundancy.
- Even if power is cut during writing, an incomplete value must not be treated as 'written'.
- Security-related states must not revert to a weaker state even when power is turned off to stop writes.

This example builds an OTP controller that stores three copies of the data and reads by majority vote. The testbench models power loss and defective cells in an array. A small top module is also written in this example to read lifecycle states from the OTP and pass them to [Example of security lifecycle](../local-secure-lifecycle/README.md) register circuitry, and the connection effect is also verified. The lifecycle example files are used without modification.

The cell array is a simplified model of physical behavior. It does not handle the electrical characteristics of actual OTP macros, write voltage, cell degradation, or read margin. The positioning is in [Security verification guide](../../docs/method/security-verification.md) and [Memory verification procedure](../../docs/method/memory-verification.md).

## Specification

The cell array contains four rows for each word of WB bits.

| Row | Description |
| --- | --- |
| 0, 1, 2 | Three copies of the data |
| 3 | Lock row. Bits 0 through 2 are the three copies of the lock; other bits are unused. |

### Cell rules (testbench model)

- Cells change only from 0 to 1. A write pulse results in a 1 in the mask's 1 cells only if it continues for `PROG` cycles with the same row and mask.
- A pulse interrupted midway (power failure) writes nothing.
- Defective cells are of two types: those that do not become 1 (stuck at 0) and those that are 1 from the start (stuck at 1).

### Controller ([`otp_ctrl.sv`](rtl/otp_ctrl.sv))

| Requirement | Behavior | Response |
| --- | --- | --- |
| Read | Read the lock row and three copies | `resp_data` = bitwise majority, `resp_any` = three ORs, `resp_corrected` = copies do not match, `resp_locked` = lock majority |
| Write (locked) | Do not write anything. | `resp_err` and `resp_locked` are 1 |
| Write | Write three copies, one per line, and read them back. If the majority vote matches the written value, write the lock row. | Success: `resp_locked` is 1. If the read-back value differs, set `resp_err` to 1 and do not lock. |

The decisions are as follows

- **Bits cannot be erased**: Writing cannot change a bit that is already 1 to 0. Writing a different value to a partially programmed word causes a readback mismatch. The controller reports `resp_err` and leaves the word unlocked.
- **Locking is last**: The locking row is written only after writing three copies and verifying them via readback. Words that stopped before locking due to power loss remain unlocked and complete if the same value is written again.
- **Reset is asynchronous**: Power loss is also perceived as a reset. Pulses stop at that instant, and cells remain written by the amount written.
- **Number of clocks until response** counts cycles from the rising edge that accepts the request. A read takes 4 cycles, a write to a locked word takes 1, a successful write takes 4×PROG + 4, and a write with mismatching readback takes 3×PROG + 4. A copy row r can be written at (r+1)×PROG+1, and a lock row can be written at 4×PROG+4. The model uses this timing table to determine which rows were written after a power loss.
- **Acceptance**: `req_ready` is 0 during processing. The testbench keeps the next request active during processing and verifies that it is not accepted.

### Lifecycle read ([`otp_lifecycle_top.sv`](rtl/otp_lifecycle_top.sv))

Words 0, 1, and 2 are the lifecycle. Writing word i advances by one stage. Each time the reset is asserted, the read circuit reads three words and holds the register circuit in reset, making the OTP inaccessible to the host.

- **Stage counting method**: If any bit of any copy is 1, that stage is counted as written. Even if only one copy can be written while the power is off, the stage advances. This prevents security-related states from reverting to the less restrictive side when the power is turned off. Word data is read by majority vote and handled differently here.
- **State**: If no stage is written, it is 0 (TEST); if only word 0 is written, it is 1; if words 0 and 1 are written, it is 2; if words 0, 1, and 2 are written, it is 3. Illogical combinations (e.g., word 1 written without word 0) are treated as the most restrictive value, 3.
- **Effect of connection**: In the register circuit, the key (KEY0) can be written only during TEST.

## Configuration

| File | Description |
| --- | --- |
| [`rtl/otp_ctrl.sv`](rtl/otp_ctrl.sv) | OTP controller |
| [`rtl/otp_lifecycle_top.sv`](rtl/otp_lifecycle_top.sv) | Reading the lifecycle and connecting [`secure_lifecycle.sv`](../local-secure-lifecycle/rtl/secure_lifecycle.sv) |
| [`tb/otp_tb.sv`](tb/otp_tb.sv) | Model of the cell array and checking the write rules |
| [`model.py`](model.py) | Expected values. Holding cells as Python integers and applying the specification order and timing chart. No state machine |
| [`run.py`](run.py) | [Shared simulation runner](../local-common/README.md) plugin |
| [`requirements.json`](requirements.json) | 5 requirements and 19 targets |
| [`tests/`](tests/test_example.py) | 13 runner and model self-tests |

The configuration consists of `prog3` (PROG=3) and `prog5` (PROG=5), which differ only in pulse width. Both are 16 words by 8 bits.

## How to run

```sh
python3 examples/local-otp-fuse/run.py --out artifacts/otp-fuse
python3 examples/local-otp-fuse/run.py --profile nightly --out artifacts/otp-fuse-nightly
python3 -m unittest discover -s examples/local-otp-fuse/tests -v
```

## What to check

### Rules for the testbench model to verify without using the model

| Check label | Rules |
| --- | --- |
| `OTP_RESET` | Do not output pulses during reset (power-off) |
| `OTP_PULSE` | Except when power is cut, the pulse lasts exactly PROG cycles. |
| `OTP_LOCKED` | Do not output pulses to rows of locked words |
| `OTP_ORDER` | Pulses to lock rows are written after completing three copies in that write |
| `OTP_MASK` | The lock row pulse writes only the three lock cells |

### Comparison with the model

| Check label | Description |
| --- | --- |
| `OTP_DATA` | Response majority vote and OR |
| `OTP_ERR`, `OTP_FLAG`, and `OTP_STATUS` | Response error, copy mismatch, and lock |
| `OTP_LATENCY` | Number of clocks until response |
| `OTP_READY` and `OTP_RESP` | Not accepted during processing and reading; accepted when available The response lasts for only one cycle |
| `LC_STATE` | Lifecycle after reading |
| `LC_LOAD` | During reading, the register circuit remains reset, and key writes are ignored |
| `LC_ACCESS` | Key write and read permissions and values |
| `OTP_TIMEOUT` and `OTP_X` | Responses or reads that do not complete (labels other than those for checks), or X output |

### Directed scenarios and goals

The fixed scenario consists of 54 lines for both configurations. Includes reading empty words, writes that wait for in-progress requests, writes to locked entries, stuck-at-0 and stuck-at-1 faults on one copy, stuck-at-0 faults on the same bit of two copies (outside the guarantee, with different read-back values), read-back values differing only in the most significant bit, stuck-at-0 and stuck-at-1 faults on lock rows, power-down (during a copy, during a lock pulse, on a locked word), rewrites after power-down, rewrites with different values, progression through power-down in the lifecycle, skipping stages, and key writes at each stage.

[Requirements catalog](requirements.json) has 5 requirements and 19 targets, and the fixed scenario alone reaches all 19 targets in both configurations. Random stimuli place up to three defective cells at the start, and mix reads, writes, power-downs (for any number of clocks), resets, and key operations. The count of completions also cross-checks the number of complete pulses counted by the model, in addition to line counts, reads, writes, rejected writes, power-downs, and resets.

## Seven errors and the tests that find them

| ID | Fault | Checks |
| --- | --- | --- |
| 1 | Writes do not check locks | `OTP_LOCKED` |
| 2 | Reads use only copy 0 | `OTP_DATA` |
| 3 | Determine copy mismatches using only copy 0 and copy 1 | `OTP_FLAG` |
| 4 | Write lock rows before data | `OTP_ORDER` |
| 5 | The pulse is one cycle short | `OTP_PULSE` |
| 6 | During reset, the pulse continues until the next clock rising edge | `OTP_RESET` |
| 7 | Count lifecycle stages by majority vote | `LC_STATE` |

- **Mutation 4** produces the same final value as the correct circuit if the power is not cut. If power loss occurs between the lock and the data, the data remains incomplete when locked and cannot be corrected again. The model rules identify the order itself.
- **Mutation 7** is the correct majority vote for reading the data. Stopping lifecycle writes after one copy prevents the majority vote from advancing, allowing the key to be written in the TEST state. This is the error that power can be turned off to roll back the security state.

`--demo-bug 1`~`7` can introduce an error into the plan for the normal circuit.

## Verification scope and limitations

- **Model simplification**: A pulse either writes everything or nothing. Does not handle the weak write state or read margin of actual cells. Does not handle write voltage, pulse current, or read electrical conditions.
- **Lock response**: After writing the lock row upon successful write, the lock is not read back. If two of the three lock cells are stuck at 0, the response is "locked" but it is not actually locked (not handled in the fixed scenario).
- **Single-bit correction only**: The majority voter absorbs a defect in one copy at one bit position. Faults in two copies at the same bit position are outside the guarantee. Readback verification rejects the write.
- **Lifecycle states**: The stage advances only; there is no backward operation. The register circuit distinguishes only the TEST stage from all other stages. The debug key and tamper mechanisms for the register circuit are not used in this example.
- **Source**: The OTP and lifecycle mechanisms are not copies of specific products or standards; they are specifications of this material.

## Verification record

Confirmed on 2026-11-21 with macOS arm64, Python 3.13, Icarus Verilog 14.0 development version, and Verilator 5.052 (lint only).

- smoke (seeds 17, 3, 100) and nightly (`--timeout 60`) passed. JUnit reports 20 cases for smoke and 24 for nightly. Per configuration, there is one directed case, one random case for smoke or three for nightly, seven mutations, and one verdict covering requirements and goals. Both configurations achieve 19/19 targets.
- All 13 self-tests passed (no skips). Power-down is applied at each write clock (1 to 4×PROG+6), and the self-test also verifies that the model's timing chart and RTL match.
- With `--lint-only --Wall`, neither the standalone controller nor the top-level RTL produced warnings for mutations 0 through 7.

Twelve errors not in the plan were inserted one by one into the copied RTL and applied to the smoke functional cases (fixed scenario and random).

| Result | Count | Description |
| --- | --- | --- |
| The first fixed scenario is detected in both configurations. | 9 | Replace majority voting with the AND of all three copies, OR only two copies, suppress readback-error reporting, suppress read-lock reporting, skip copy 1 during readback, interpret stage 1 as TEST, run the register circuit during loading, accept host requests during loading, or leave the response asserted for more than one cycle. |
| Fixed as a test omission. | 3 | Three mutants tested the lock decision based on copy 0 alone, readback that ignores the most significant bit, and a lock-row pulse that programs extra cells. The exercise added a defective lock-row case, a case differing only in its most significant bit, and a lock-row mask rule in the model, respectively. Inspection of the register circuit during reading was also added before injection. |
| Items that remain passed | 0 | |
