# Verifying aerospace and high-reliability systems

[日本語](aerospace-verification.ja.md)

Aerospace topics cover, in addition to normal functions, fault detection, fault containment, conditions for continued processing, recovery conditions, and tracking of requests and evidence. This document uses [TMR control register](../../examples/local-tmr/README.md) and [FDIR subsystem](../../examples/local-fdir/README.md) as a guide to learning fault responses observable in RTL.

<a id="1-航空と宇宙回路の試験と保証活動"></a>

## 1. Aerospace and space, circuit testing and assurance activities

| Aspect | Distinctions when reading the document |
| --- | --- |
| Common logic verification | ECC, redundancy, mismatch detection, deadlines, output suppression, and recovery. Define tests from the fault models and requirements for each item. |
| Aviation electronic hardware | Organize development assurance, including requirements, development and verification activities, configuration management, and evidence, in accordance with applicable guidelines and project plans. |
| Space ASICs and FPGAs | Define engineering development requirements, product assurance, operating environment, and radiation hardening measures in the project. |
| RTL training materials | Compare digital responses to bit inversions at specified locations and times. Distinguish from results of certification and real-device evaluation. |

In aviation, the FAA's [AC 20-152A](https://www.faa.gov/airports/resources/advisory_circulars/index.cfm/go/document.information/documentID/1041323) references ED-80/DO-254. This AC does not address SEE susceptibility assessment itself. Aircraft development assurance and physical assessment of radiation effects each require their own evidence.

For space applications, [ECSS-E-ST-20-40C](https://ecss.nl/standard/ecss-e-st-20-40c-asic-fpga-and-ip-core-engineering-11-october-2023/) addresses engineering development, and [ECSS-Q-ST-60-03C](https://ecss.nl/standard/ecss-q-st-60-03c-asic-fpga-and-ip-core-product-assurance-11-october-2023/) addresses product assurance. These two 2023 documents split and replace the conventional ECSS-Q-ST-60-02C. See also [Description of ESA development methods](https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Microelectronics/Microelectronics_Development_Methodology). The requirement IDs in this repository are instructional specifications and do not constitute a compliance table covering all standard requirements.

## 2. Proceed from existing examples

```mermaid
flowchart TD
  accTitle: Proceed from unit verification of protection mechanisms to FDIR integrated verification.
  accDescr: Verify ECC, scrub, lockstep, and watchdog individually. Add TMR majority voting and repair, and connect FDIR to instruction acceptance, completion, cancellation, safe output, and check-based recovery. Organize requests, fault models, and evidence separately.
  ECC["ECC and scrub"] --> FDIR["FDIR combined verification"]
  TMR["TMR, majority voting, and repair"] --> FDIR
  WD["Watchdog and timeout"] --> FDIR
  LS["Comparison and containment<br/>Lockstep"] --> FDIR
  FDIR --> CMD["Acceptance, commit, and cancellation <br/> sequence numbers and side effects"]
  FDIR --> REC["SAFE, conservative repair, and <br/> recovery with checks"]
  CMD --> E["Requests, fault models, and evidence"]
  REC --> E
```

| Topic | Runnable example | Principal checks |
| --- | --- | --- |
| Memory protection | [SECDED](../../examples/local-ecc/README.md) / [ECC memory](../../examples/local-ecc-memory/README.md) | Error correction and detection, miscorrection beyond the code’s guarantees, and contention between writeback and scrubbing |
| Comparison and containment | [Lockstep monitoring](../../examples/local-lockstep-monitor/README.md) | Mismatches, safe outputs, and resynchronization after recovery |
| Deadline monitoring | [Timer and watchdog](../../examples/local-timer-watchdog/README.md) | Deadlines, conflicts with kick, notifications, reset requests |
| Redundancy and repair | [TMR register](../../examples/local-tmr/README.md) | Comparison with ordinary registers, SEUs and persistent stuck-at faults, masking a fault in one replica, disagreement and repair, and limits under multi-replica or common-cause faults |
| Device control coupling | [FDIR subsystem](../../examples/local-fdir/README.md) | Conflicts between fatal errors and commit, cancellation, cause retention, maintenance repair, rescan |
| Communication and commands | [Network domain](../../examples/README.md#networking-and-packet-processing) / [Retry link](../../examples/local-retry-link/README.md) | Boundaries, sequence numbers, duplicates, discards, and cancellations. Compliance with specific aerospace standards is planned separately. |

Actual fault-tolerant processors also combine TMR and memory protection. [ESA LEON2-FT](https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Microelectronics/LEON2-FT) is an example of this, but this course material does not mean reproducing the same fault tolerance or implementation. We have not incorporated the circuit source of the same IP.

<a id="3-先に故障モデルを定める"></a>

## 3. Define the fault model first

To make "fault resilience" a verification item, separate the target, type, number of simultaneous faults, occurrence time, duration, and recovery conditions.

| Fault model items | Specification in training materials | Verification when deploying to products |
| --- | --- | --- |
| Target | Each TMR path, RAM parity bits | Scope of protection, including control states, wiring, majority voters, clocks, resets, power supplies, etc. |
| Type | XOR inversion to the updated state | Differences among SEU, MBU, SET, SEL, SEFI, TID, and the rationale for the selected device and environment |
| Redundancy | Single system, single/double bit, simultaneous inversion outside the guarantee | Possibility that one event affects multiple bits/systems, common cause |
| Timing | Concurrence with writes, repairs, instruction processing, deadlines, and recovery scans | Actual observation points, allowable delay, unprotected intervals |
| Continuation | Single inversion, repeated inversions after repair | Transient, intermittent, and permanent faults, and the conditions for entering degraded operation after detection and isolation |
| Reset | Global synchronous reset, pending, and scan cancellation | Individual reset, release order, and stale requests or responses after recovery |

Bit-flip injection does not reproduce the full range of single-event effects (SEE). The selection distribution of injection locations and times is not converted to actual occurrence rates in a radiation environment.

## 4. Decompose into requests and expected results

| Example requirement | Observation points and judgments |
| --- | --- |
| Mask single-point faults | The majority vote output after injection matches the correct value before injection, and mismatches are also notified |
| Fix | Attempt repair at the corresponding edge; if no re-injection occurs, the three systems converge to the correct value |
| Continue with a correctable RAM fault | Use the corrected value; after write-back, no fault remains, and do not enter SAFE unnecessarily |
| Do not adopt an uncorrectable value | Cancel the pending read, set the actuator to 0, and retain the cause and IRQ |
| Do not complete instructions that have exceeded their deadline | If expiration and commit occur at the same edge, prioritize expiration Also suppress the command write to RAM and the sequence-number update. |
| Do not execute illegal instructions | Detect an invalid opcode or sequence number and enter SAFE without side effects. |
| Do not recover solely by IRQ release | Retain SAFE and the cause after ack, and do not accept new instructions |
| Confirm repair and recover | Confirm TMR match and scan all RAM words, and return to RUN only upon success |
| Do not lose simultaneous causes | Hold the OR of TMR errors, timeouts, etc. Retain the IRQ even if it conflicts with ack. |

After inspecting the protection mechanism individually, verify the combinations of mechanisms and their side effects on normal functionality. Use the project requirements to define safe outputs, degraded operation, and recovery. The zero output and complete stop in these exercises are specific to their examples.

## 5. Expected values independent of cross conditions

The focus is on **Fault location × processing stage × mechanism conflict**. Before forming the full signal cross product, select conditions that cause dangerous false completion or false return. Mapped to [Selection procedure for cross items](cross-test-selection-walkthrough.md).

| Key cross | Example of fixed allocation |
| --- | --- |
| RAM fault × read / scrub | 13-bit all positions, 1/2 bits, final address, scan failure and success after repair |
| Write × repair × injection | The new value must not be erased by repair, and inversion must be applied to the updated codeword. |
| TMR inconsistency × presence/absence of repair × continuation | Single repair, post-repair re-inversion, repair stop, configuration rewrite and restoration rejection |
| Timeout × kick × commit × ack | Normal completion with kick priority, cancellation with expiration priority, IRQ set priority on the same edge |
| SAFE × maintenance × recover | ack only, configuration mismatch, uncorrectable word remaining, resumption after full scan |
| reset×pending / CHECK | Do not count old processing as completed, initialize memory, sequential numbers, and output |
| Multiple causes × notification | If the TMR and watchdog events coincide, set both cause bits. |

Also verify that the generated inputs and expected values fit within the port widths. Separate stimuli that do not fit the field width from those that fit but contain an invalid opcode or sequence number. This prevents truncation during comparison from hiding a mismatch.

The TMR model uses per-bit counts, and the ECC model uses the Hamming distance with the codeword. Do not make it an independent model by merely copying the same majority logic or syndrome update as the RTL. Also verify models for known codewords, minimum distance, and all single/double bit errors.

## 6. Separate detection capability, coverage, and evidence.

Fault injection evaluates the DUT's response to anomalies defined in the specification. Mutations intentionally cause failures in implementations such as majority voting, repair, error prioritization, and recovery control, and evaluate whether an automated checker can detect them. They do not share denominators, expected results, or pass/fail criteria.

In TMR multiple-system failures, expected results also include observations of incorrect majority voting, incorrect repair, and undetected common-cause failures. Passing boundary cases is not added to the fault-tolerance guarantee scope.

Functional coverage for the two new examples uses a method of cross-checking the `COVER` logs of passed normal cases against the requirement catalog. The native covergroup DB, code coverage, and formal verification are separate. When reporting fault coverage or diagnostic completeness, separately define the fault set, equivalence, injection validity, and counts and evidence for detection, incorrect correction, undetected, and incomplete cases.

Retain evidence of source/input versions, configurations, seeds, fault locations, masks, edges, expected values, comparisons of all states, counts of acceptance, commit, cancellation, and reset, and evidence of detection, notification, and recovery. Connect to [General verification procedure](spec-to-verification-method.md), [Functional coverage](functional-coverage.md), [Continuous regression](continuous-regression.md), and [Additional records](../../PROVENANCE.md#aerospace-20261101).
