# March C− MBIST and digital fault injection

[日本語](README.ja.md)

Use 8 or 16 1-bit memory cells to verify each read/write of March C−, the first mismatch address, test completion, and operation count. Unlike normal ECC functionality, this is instructional material handling faults in memory cells and detection by test algorithms.

## Test circuit and independent model

```mermaid
flowchart TD
  accTitle: Cross-checking March algorithm and fault memory
  accDescr: Compare actual RTL controller operations with the planned sequence, provide fault model reads, and verify results.
  P["Python: Planned March operation sequence and fault model"] --> E["Calculate planned operations and first failure"]
  C["RTL MBIST controller"] --> M["SV fault memory model"] --> C
  C --> V["Compare actual operations, failure locations, and completion"]
  E --> V
```

| Order | Address direction | Operation per cell |
| --- | --- | --- |
| 1 | Ascending order | w0 |
| 2 | Ascending order | r0, w1 |
| 3 | Ascending order | r1, w0 |
| 4 | Descending order | r0, w1 |
| 5 | Descending order | r1, w0 |
| 6 | Ascending order | r0 |

r0/r1 are reads with expected values 0/1, w0/w1 are writes. For 10N operations on N cells, waits due to memory ready are not included in the operation count. Continue all operations after a mismatch and retain the first failure location. Accept start only when idle, and hold done until the next start or reset. The test destroys memory contents.

## Record the first mismatch and continue all operations.

Only one type of fault is injected per trial. The victim represents the target cell, and the aggressor represents the cell targeted for aliasing or causing a coupling fault.

| fault | Injection model | Changed behavior | Content to cross-check |
| --- | --- | --- | --- |
| 0 | No faults | Normal 1-bit read/write | All operations match, failed=0 |
| 1 | 0/1 stuck-at | Fix victim to the value of kind | Discrepancy found by the independent model and the first address |
| 2 | Transition fault | Prevent transition from kind to the opposite value in victim | Read after write of 0→1 or 1→0 |
| 3 | Aliasing | Redirect read/write to victim to aggressor | Interference between addresses and first mismatch |
| 4 | Inverted coupling | Invert victim with 0→1 write to aggressor | Match with independent prediction of specified coupling model |

```mermaid
flowchart TD
  accTitle: MBIST failure record and completion determination
  accDescr: Retain the first read mismatch and continue with the scheduled 10N operations to completion even after fault detection.
  S["start accepted: clear failure record"] --> Q["Present the next March operation"]
  Q --> R{"req_ready=1？"}
  R -->|No: retain the same operation| Q
  R -->|Yes| O["Cross-check operation, address, and write value against the scheduled sequence"]
  O --> M["On the first read mismatch, record failed and fail_addr<br/>If a failure is already recorded, retain the first failure"]
  M --> L{"Is it the scheduled final operation?"}
  L -->|No| Q
  L -->|Yes| D["done: cross-check 10N operations, failed, and fail_addr"]
```

A mismatch occurring in a faulty memory and a verification failure are separate. If fault detection follows the independent model, the normal test passes. Separate negative tests require the checker to reject each faulty RTL variant, including one that suppresses notification.

## Fault model and judgment

The SystemVerilog model injects stuck-at-0 and stuck-at-1 faults in selected cells, blocks transitions in one direction, aliases two addresses, and flips a victim cell when a chosen aggressor is written from 0 to 1. The example models one specific coupling fault. Other forms of coupling fault fall outside its scope. Python also applies faults to the cell array and independently determines the first address that results in a mismatch.

In SV, each accepted operation of the controller is cross-checked against the planned sequence in Python. In addition to error notifications, it also requires 10N operations, direction, address, write value, first-fail, and re-execution from a mid-operation reset. Ignore start during testing, and after completion, keep done asserted while stopping busy and requests; also cross-check that re-starting a failed test without resetting clears the failure record. There are nine targets and four mutation types: suppressing the failure indication, corrupting the failure address, corrupting write data and completing too early. Injected faults are treated as the normal verification target, while mutations are separated to confirm the detection capability of the verification environment.

```sh
python3 examples/local-mbist/run.py --out artifacts/mbist
python3 examples/local-mbist/run.py --profile nightly
python3 -m unittest discover -s examples/local-mbist/tests -v
```

Use [Shared procedure](../local-common/README.md). smoke20 runs, and nightly runs 120 times with 3 seeds, adding 8 fixed runs. 14/18 JUnit cases, five checks. The March C- reference is [Microchip AN1229](https://ww1.microchip.com/downloads/en/AppNotes/01229B.pdf). These examples were written from scratch using standard algorithmic notation. They do not reproduce a product library. It does not include real SRAM, word-oriented conversion, ATPG, detection rates for all manufacturing faults, or evaluation of functional safety certification.
