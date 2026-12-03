# An FDIR subsystem integrating TMR, ECC, and a watchdog

[日本語](README.ja.md)

This is a small-scale device control teaching material that receives write and read commands for measured values from the host controller. Connects TMR-protected upper limits, SECDED RAM, and a watchdog to verify Fault Detection, Isolation, and Recovery (FDIR). The host controller and maintenance operations are driven from the testbench.

Based on [Verification procedures for aerospace and high-reliability systems](../../docs/method/aerospace-verification.md) and [Standalone TMR register](../local-tmr/README.md), cross-checks multiple protection mechanisms and command side effects within the same timeline.

## Connections and functions

```mermaid
flowchart LR
  accTitle: FDIR subsystem that monitors protection memory and control registers
  accDescr: Holds one command from the upper controller in a single slot and writes to or reads corrected data from SECDED memory. Limits the output with a TMR-protected upper limit. Transitions to SAFE and cancels processing upon an uncorrectable ECC error, a continuing TMR mismatch, a watchdog timeout, or an illegal instruction. Recovers through maintenance repair and a full address rescan.
  HOST["Higher-level controller model<br/>valid/ready and sequence numbers"] --> CMD["Holding one command in a single slot"]
  CMD <--> MEM["SECDED RAM<br/>Read repair and background scrubbing"]
  TMR["TMR-protected upper limit"] --> CLAMP["Upper limit constraint for correction data"]
  MEM --> CLAMP --> OUT["actuator"]
  TMR --> FDIR["FDIR control<br/>RUN / SAFE / CHECK"]
  MEM --> FDIR
  WD["Watchdog"] --> FDIR
  CMD --> FDIR
  FDIR -->|Completion / Cancellation / IRQ| HOST
  FDIR -->|Output suppression.| OUT
  MAINT["Maintenance model<br/>Repair and explicit recovery request"] --> FDIR
  MAINT --> MEM
```

Connect [Existing SECDED circuit](../local-ecc/README.md), [Timer / Watchdog](../local-timer-watchdog/README.md), and the new TMR register. Memory arbitration is defined by `protected_store` in this example. An aggregated runner that launches unit examples together is a separate connected RTL.

| Configuration | RAM | Watchdog reset value | TMR mismatch persistence threshold |
| --- | --- | --- | --- |
| depth4-wd5 | 4 words × 8 data bits, each with a 13-bit codeword | 5 | 3 cycles |
| depth8-wd9 | 8 words × 8 data bits, each with a 13-bit codeword | 9 | 2 cycles |

## Instruction acceptance, completion, and cancellation

Accept one instruction on the rising edge of `cmd_valid && cmd_ready` and determine completion on the next edge. Deassert ready while the slot is occupied, in SAFE or CHECK, before startup, or when a fatal fault is already observable. The completion output is a one-cycle pulse of `commit`, serving as a notification to the receiver without ready.

| Item | Contract |
| --- | --- |
| opcode 0 | Write `cmd_data` to the specified RAM word and return the same value to `result`. The actuator is held. |
| opcode 1 | Reflect the smaller value between the ECC-corrected data and the TMR upper limit to `result` and `actuator`. |
| opcode 2 / 3 | Accept as an illegal instruction and transition to SAFE. Do not reflect to RAM or the actuator. |
| Sequential numbers | 8 bits. Execute only instructions matching `expected_seq`, increment by 1 at commit. After 255, it is 0. |
| Invalid sequential numbers | Reject duplicates and skips, transition to SAFE. Expected sequential numbers do not advance |
| Configuration value update | `cfg_write` is valid only before start and in SAFE. Ignored during RUN/CHECK |
| Side effects | Write to RAM and actuator update occur only at commit. Not performed at acceptance |
| Conflict between fatal error and completion | A fatal fault takes priority. Cancel the pending command and assert `cancelled`. Do not perform commit and sequence number update |

`actuator` is 0 outside of RUN. Here, the specification that sets the required output to 0 after a fault is fixed for instructional purposes. System requirements determine the safe output for the actual equipment. Instruction responses and actuators are not treated as general AXI/network interfaces.

In each campaign, cross-check **Accepted count = commit count + abnormal abort count + reset abort count + illegal instruction count**. Exclude operations canceled by reset from the normal completion count. At the end, verify that no pending operations or CHECK work remain.

## Fault detection and IRQ

| Cause bit | Detection conditions during RUN | Response |
| --- | --- | --- |
| bit 0 | TMR mismatch persists across the observation edge of the TRIP pulse | SAFE, output 0, pending cancellation |
| bit 1 | ECC uncorrectable error on instruction fetch, or background scrubbing reports an uncorrectable error | As above |
| bit 2 | Watchdog counter at 1 with no kick | Same as above. Prioritize error even if it conflicts with completion |
| bit 3 | Invalid opcode or sequence number of the accepted instruction | SAFE prohibits side effects of illegal instructions |

In RUN, observed causes on the same edge are ORed and held In SAFE, existing causes are held, and additional causes and IRQ are recorded upon CHECK failure `ack` clears the IRQ only. The cause, SAFE state, and output inhibition remain in effect. If RUN abnormality or CHECK failure competes with ack, IRQ set takes priority

Single-system TMR bit flips are masked and corrected by majority voting ECC single-bit flips are corrected by readout or scrubbing, and are not treated as SAFE causes Repeated bit flips to the same system are transitioned to SAFE as persistent mismatch, even if majority voting is correct The design does not guarantee the correct limit value if two or more channels fail simultaneously or experience a common-cause fault.

Sets the watchdog to WD_LIMIT at start and upon successful recovery; resets it via kick during RUN; decrements by one if no kick occurs. If a kick occurs on the edge when one count remains, reloading the counter takes priority. Otherwise the controller enters SAFE. Stops monitoring in SAFE/CHECK. Since the same clock is used, it is not an independent monitor that detects the stoppage of the clock itself.

## Arbitration and fault injection of ECC memory

Uses a shortened extended Hamming (13,8) codeword. Functional updates follow this priority order: **Normal write > foreground read repair > background scrub > hold**. Maintenance writes are valid only with SAFE. CHECK stops background scrubbing and performs read repair via rescan.

Injection applies XOR to the codeword of the functional update at that edge. If a single-bit fault coincides with a write, flip the bit in the new codeword. The model does not restore the old value. The address range is 4 or 8 words, and the mask is 13 bits. A miscorrection or undetected error affecting three or more bits earns no SECDED protection credit.

<a id="復帰手順"></a>

## Recovery procedure

```mermaid
stateDiagram-v2
  accTitle: FDIR start, abnormal stop, and recovery with inspection
  accDescr: Transition to RUN from OFF via start. Abnormal conditions in RUN transition to SAFE. Remain in SAFE upon ack, and enter CHECK upon explicit recover and TMR agreement. Return to RUN upon successful scanning of all RAM words, return to SAFE upon mismatch or uncorrectable errors. Reset returns to OFF.
  [*] --> OFF
  OFF --> RUN: start
  RUN --> SAFE: Fatal abnormality
  SAFE --> SAFE: ack / maintenance write
  SAFE --> CHECK: recover and TMR match
  CHECK --> SAFE: TMR mismatch / uncorrectable ECC error
  CHECK --> RUN: Successful scan of all words
```

1. The upper layer confirms the IRQ and acknowledges it. Retain SAFE and the cause.
2. If maintenance is required, rewrite the TMR settings and overwrite the uncorrectable word with correct data.
3. Request `recover`. Do not start if there is a TMR mismatch.
4. Read all addresses one word at a time with CHECK, and correct single-bit errors. Return to SAFE on any mismatch or uncorrectable error, and notify IRQ and `recovery_failed`.
5. Only return to RUN if the final word is successfully processed; clear cause/IRQ, reset the watchdog, and notify `recovered`.

Recovery is a process that verifies the health of each address at the time of scanning. It does not guarantee permanent prevention of new faults in already-scanned locations. After recovery, continue read checks, scrubbing, and TMR monitoring. Expected sequence numbers hold the next value after the last commit, and canceled instructions can be retransmitted with the same sequence number.

## Verification plan and execution

Fixed cases include normal full-word access, single-bit inversion at all 13-bit positions, scrubbing, repeated TMR faults, timeouts and kicks, invalid sequences and illegal instructions, failure and maintenance repair during rescan, rejection of recovery due to configuration mismatch, reset during pending/CHECK, write and injection, write and scrubbing, simultaneous causes, and sequence wraparound. Fixed cases also cover the race between pending RAM writes and timeouts, uncorrectable errors found only by scrubbing, TMR inversion during CHECK (mid-scan and last word), opcode 2 and sequence skipping, maintenance writes outside SAFE, and rejection of acceptance at the point where anomalies can be observed. Additionally, data, address, and fault positions with seeds are included.

The Python model determines correction and detection by examining Hamming distances from the ECC codeword set and does not replicate RTL syndrome correction. All outputs, the three TMR systems, all RAM codewords, watchdog, sequence numbers, IRQs, and states are compared across all cycles. Tests that inject faults into memory model cells are separated from mutations used to verify the test's detection capability.

[Requirements catalog](requirements.json) lists 5 requirements and 29 observation targets. All targets are aggregated from normal success cases for each configuration; mutations do not fill in unmet targets. Of the four mutations, `FDIR_CONTAIN` detects an erroneous commit during a fault. `FDIR_STATE` detects invalid recovery, wrong IRQ priority, and recovery on ack.

```sh
python3 examples/local-fdir/run.py --profile smoke --out artifacts/fdir-smoke
python3 examples/local-fdir/run.py --profile nightly --out artifacts/fdir-nightly
```

Use Python 3, Icarus Verilog, and vvp. With two configurations, JUnit has 56 smoke tests and 60 nightly tests. Nightly uses three random seeds instead of one and exercises 48 write/fault/read triples per seed instead of 16.

Save the hashes of source, configuration, seed, and generated inputs, `vectors.txt`, `expected.hex` of all states, VCD, logs, and counts of acceptance, commit, cancellation, recovery, injection, and reset. Cross-check plans and evidence using [Regression runner](../../tools/REGRESSION.md) and [Run record](../../PROVENANCE.md#aerospace-20261101).

## Scope

This is RTL teaching material for single-clock and synchronous reset. Verify logical bit flips such as SEU and responses under specified fault conditions. Actual radiation sensitivity and occurrence rates, SET pulses, SEL, SEFI, TID, placement and routing/electrical characteristics, independent clock monitoring, CPU software, and communication standards are out of scope. Triple modular redundancy does not cover every component of this design, including the FDIR controller, voter, sequence-number registers, and state registers.

Functional coverage consists of procedural observation logs. This exercise provides no native covergroup database or code coverage result, no formal proof of the complete subsystem, and no evidence of conformance to aircraft certification or spacecraft assurance requirements.
