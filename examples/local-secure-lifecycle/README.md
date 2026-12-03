# Verifying security lifecycle transitions and debug authentication

[日本語](README.ja.md)

This is a learning material that verifies secure/non-secure access attributes, lifecycle, lock, debug key attempt limits, and key erasure upon tampering using a small register circuit. It separately determines that permission denial leaves no side effects, that the state is readable, and that interrupts after an event can be cleared via W1C.

## Access determination and state

```mermaid
flowchart LR
  accTitle: Security lifecycle determination
  accDescr: Allow read/write based on bus attributes and lifecycle, and update state on failed attempts and tampering.
  B["Bus: addr, we, re, secure"] --> P["Decoding and permission determination"]
  L["Lifecycle <br/>TEST=0 / other=1–3"] --> P
  P --> R["KEY, CFG, and STATUS<br/>SCRATCH, IRQ, LOCK, and DEBUG"]
  D["Debug key"] --> A["Attempt count, lockout"]
  T["tamper"] --> Z["Erase key, record state"]
  A --> I["IRQ(W1C)"]
  Z --> I
```

The figure shows the relationship of determinations. The key allows secure readout for educational verification. It does not reproduce the key management of actual products.

## Specification

| Address | Register | Secure readout | Write conditions |
| --- | --- | --- | --- |
| 0x00 / 0x04 | KEY0 / KEY1 | Allowed | `secure`, TEST, unlocked, non-tampered |
| 0x08 | CFG | Allowed | As above |
| 0x0C | STATUS | Allowed | Writes are errors. |
| 0x10 | SCRATCH | Allowed (non-secure also allowed) | Allowed if tamper input is 0 |
| 0x14 | IRQ | Allowed | `secure`, bit-wise W1C |
| 0x18 | LOCK | Returns 0 | `secure`, TEST, unlocked, lock set with `wdata[0]=1` |
| 0x1C | DEBUG | Returns 0 | `secure`, TEST, unlocked, non-tampered, within attempt limit, authentication not established |

- Reading and writing secure registers with `secure=0` results in an error, and the values do not change.
- Writing to `LOCK` is valid only once; subsequent writes to KEY, CFG, LOCK, and DEBUG are rejected.
- Presenting the correct key to the dedicated input `debug_key` during `DEBUG` access sets `debug_unlocked=1`. Errors increment the attempt count, and at the limit, `debug_lockout=1` and IRQ[1] are asserted.
- On a rising clock edge with `tamper=1`, clear KEY0 and KEY1 to zero and assert `tamper_latched=1` and IRQ[0]. Writes during tamper events are rejected.
- STATUS consists of `[0]=locked`, `[1]=unlocked`, `[2]=tamper`, `[3]=lockout`, and `[7:4]=attempts`.
- Undefined addresses, unaligned accesses, and writes to read-only registers are errors.

## Separate tamper, lock, and authentication history

The figure shows the priority rules while reset is inactive. `lifecycle` is a 2-bit input provided externally, treating only 0 as TEST. The implementation treats values 1 through 3 alike and does not model irreversible lifecycle transitions. `debug_unlocked` is the authentication success history read from STATUS. The bit records the authentication history, which persists after LOCK or tamper. It does not authorize access to a physical debug port.

```mermaid
flowchart TD
  accTitle: Priority relationship between tamper and bus write
  accDescr: Prioritize key erasure when there is a tamper input. Other writes are determined by per-register authority and state.
  E["Clock rising edge"] --> T{"tamper=1？"}
  T -->|Yes| Z["Erase KEY0 and KEY1<br/>Set tamper history<br/>Set IRQ0"]
  T -->|No| W{"Bus write present?"}
  W -->|None| H["Maintain state"]
  W -->|Present| P{"Do the address, attributes, and state conditions hold?"}
  P -->|No| R["Error response, no write"]
  P -->|Yes| C["Update the target register"]
```

| State and inputs | Write access to KEY, CFG, LOCK, and DEBUG | Write access to SCRATCH | W1C for IRQ |
| --- | --- | --- | --- |
| TEST, unlocked, no tamper history | Allowed based on conditions for each register such as secure attributes | Non-secure is also allowed | Allowed if secure |
| After LOCK is set, or non-TEST | Deny | Allow | Allowed if secure |
| Tamper history present, current input is 0 | Deny | Allow | Allowed if secure |
| Current tamper=1 | Deny, prioritizing key erasure | Deny | Deny, setting IRQ0 |

DEBUG is denied after authentication succeeds or after lockout. The device accepts a write of 0 to LOCK when the write is permitted. The lock stays set. IRQ ACK does not clear history or lockout; reset initializes them.

## Independent expected results and testbench structure

Python does not mirror RTL bit assignments; it keeps register values, attempt counts, and permission conditions separately. Compare `rdata`, `error`, and `irq` each cycle, and verify the values after rejection on the next read.

| Configuration | Maximum attempt count | Correct debug key |
| --- | --- | --- |
| `limit3` | 3 | 0xA55A |
| `limit2` | 2 | 0x5AA5 |

[Requirements catalog](requirements.json) lists 4 requirements and 16 targets. The fixed scenario includes secure/insecure reads and writes, lock fixation, debug success/failure/lockout, tamper erase, rejection of writes during tamper, IRQ W1C, key slot erasure by reset, and reset recovery.

## Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Ignore secure attributes on insecure writes | SECURE_ACCESS |
| 2 | Do not increase the number of debug failures | SECURE_DATA |
| 3 | Do not erase keys with tamper | SECURE_DATA |
| 4 | Writes to undefined addresses modify SCRATCH | SECURE_DATA |

Mutation 2 is detected by STATUS attempt count, mutation 3 by key read, and mutation 4 by subsequent SCRATCH read. Negative-test observations do not count toward the 16 normal targets.

## Run the example

```sh
python3 examples/local-secure-lifecycle/run.py --out artifacts/secure-lifecycle
python3 examples/local-secure-lifecycle/run.py --profile nightly --out artifacts/secure-nightly
python3 -m unittest discover -s examples/local-secure-lifecycle/tests -v
```

Smoke adds 120 operations × 1 seed, and nightly adds 600 operations × 3 seed to the fixed scenario. With 7/9 cases per configuration and 14/18 cases overall in JUnit, there are 6 self-tests.

## Verification scope

On 2026-10-28, with Python 3.14.7 and Icarus Verilog 14.0 development version, smoke/nightly for both configurations, 15 targets, 4 types of mutations, and 5 confirmed cases succeeded.

After review fixes on 2026-10-29, smoke/nightly for both configurations succeeded, and there are 6 self-tests. Added recurrence-prevention cases and figures, and cross-checked the executed source hash against the current file.

On 2026-11-21, it filled in test gaps found during review. The fixed scenarios had never exercised a write during tamper. We added a write to SCRATCH, which the other rules would permit, and checked that the device returns an error and leaves the value unchanged. Target `tamper/write-rejected` was added, increasing the target count from 15 to 16. The error of not treating writes during tampering as an error previously passed smoke but will fail in `SECURE_ACCESS`. The number of JUnit cases remains unchanged.

This material confirms digital permission evaluation and state transitions. The scope excludes key authenticity, cryptographic processing, side channels, physical tamper detection, Secure boot, actual OTP, mass-production procedures for lifecycle control, and power/reset isolation via UPF. Reading STATUS and key slots is for test visualization and does not represent protection of product secret information.
