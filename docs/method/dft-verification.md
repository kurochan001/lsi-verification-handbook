# Verifying DFT: scan, ATPG, MBIST, LBIST and JTAG

[日本語](dft-verification.ja.md)

DFT (Design for Test) is a design that facilitates fault inspection of circuits after manufacturing or during operation. In addition to verifying normal functionality, verify that the test circuit can be started, executed, observed, and terminated with correct operations, that faults can be detected, and that the circuit can return to functional operation.

This repository contains internal scan plus ATPG, transition faults, memory MBIST and repair, logic LBIST, and JTAG digital materials. This is distinct in scope from the results of implementing DFT insertion, physical implementation, and mass production testing for products.

## 1. Select a topic

| Topic | Existing execution examples | Principal checks |
| --- | --- | --- |
| Internal scan and ATPG | [4-bit chain and pattern generation](../../examples/local-scan-atpg/README.md) | Load, capture, and unload operations, serial order, classification of all 14 specified faults, and the 13 detectable faults |
| Transition fault | [Capture of actual speed](../../examples/local-transition-fault/README.md) | Launch-on-capture two-pattern testing and an SDF-based comparison of at-speed and low-speed capture |
| MBIST | [March C−](../../examples/local-mbist/README.md) | Memory read/write order and direction, 10N operations, limited models such as stuck-at and transition, and the first failure location |
| Memory repair | [Spare rows and columns and fuses](../../examples/local-memory-repair/README.md) | Determination of repairability, remapping of addresses after reboot, and retesting after repair |
| LBIST | [PRPG, MISR, and aliasing](../../examples/local-lbist/README.md) | Seed, test length, and signature, eight output stuck-at faults, masking of faults by response compression, start, completion, interruption, and isolation of functional outputs |
| JTAG and boundary scan | [TAP IR/DR, PRELOAD, EXTEST](../../examples/local-jtag-tap/README.md) | TAP state transitions, instructions and data, Capture/Shift/Update, output hold and pin control/observation |

For example, scan provides control and observation paths to internal states, and ATPG is the process of generating inputs to detect faults. LBIST uses stimulus generation and response compression within the circuit, while MBIST executes operation sequences for memory. JTAG is an access path and does not, by itself, provide comprehensive coverage of internal faults. [OpenROAD DFT documentation](https://openroad.readthedocs.io/en/latest/main/src/dft/README.html) is the reference for scan chains and insertion flow. This exercise does not run OpenROAD.

<a id="2-テストモードの契約を要求にする"></a>

## 2. Make test-mode contracts into requirements.

| Point in time | Conditions to plan | Judgment and evidence |
| --- | --- | --- |
| Before entering the test | Functional requirement stoppage and exclusion, clock, reset, power, isolation, access rights | Establishment of execution prerequisites, handling of incomplete items, terminals and outputs in a safe state |
| Setup and start | Seed, pattern count, expected signature, scan configuration, memory range, restart | Input hold, rejection of prohibited settings, busy and accepted count |
| Shift and execute | scan_enable, shift count, capture, clock conditions, memory ready | Actual data, order, operands, response, intermediate waits, reset |
| Completion and failure | Completion within the specified number of times, signature comparison, first failure location, timeout | Separate done from pass/fail, include the final response in comparisons, and do not count incomplete responses as successes |
| Termination and recovery | Mode exit, state retention or discard, reset and re-initialization | Recovery of normal output and function transfer, with no mixing of old test results or responses |

In products, tests may corrupt the functional state. [TI's LBIST documentation](https://software-dl.ti.com/mcu-plus-sdk/esd/AM243X/10_01_00_32/exports/docs/api_guide_am243x/SDL_LBIST_PAGE.html) also explains preparation of the target IP, signature verification after completion, and recovery from test mode. Verify product-specific procedures according to the specifications of the respective IP.

## 3. Separate fault models from detection rates

The fault list fixes the fault type, target nodes/pins/branched points/cells, polarity, single/multiple, execution mode, and constraints. Single stuck-at faults, transition faults, bridge faults, and memory coupling faults are separate sets.

- **Detected**: Activated the fault and actually determined a difference from the fault-free response at allowed observation points.
- **Faults shown to be undetectable**: Under fixed models and constraints, demonstrated that no observation difference occurs with any input. Leave small-scale exhaustive checks and proof target ranges.
- **Undetected and unresolved**: Could not be detected with the selected patterns or resource limits. Do not classify ATPG aborts or timeouts as redundant faults.
- **Unexecuted and out of scope**: Those not executed, or those excluded from the specification/model scope. Record the evidence and the responsible party.

Distinguish between the rate with the total fault count as the denominator and the rate with the count of faults determined as detectable as the denominator. The scan example detects 13 out of 14 total faults, and detects all 13 faults determined to be detectable. The LBIST example provides limited results for the specified eight output faults. Do not reuse these for the product-wide fault detection rate or functional safety diagnostic coverage.

## 4. Signature compression and aliasing

Fix the PRPG seed, polynomial and bit order, number of patterns, response capture location, and MISR initial value and update rules. Compare not only the signature but also the actual response and the number of completed items, so that different settings or mid-way terminations are not grouped into the same "PASS".

The compression of different response sequences into the same signature is called aliasing. [Diagnosis of the LBIST example](../../examples/local-lbist/README.md#3-faults-and-aliasing) demonstrates in RTL a situation where two response inversions cancel each other out, causing the signature comparison to pass. This diagnostic demonstrates that some faults go undetected. Its observations earn no normal functional coverage credit. Detectability is evaluated using fault simulation and observation results for the target faults.

Even when X from the actual circuit enters the MISR, it is not unconditionally replaced with 0 to pass. Record the conditions and ranges of the X source and mask, and the observability lost due to masking. This repository's LBIST example does not implement X masking.

## 5. Items connecting implementation to manufacturing test

| Area | Additional verifications required beyond the instructional materials |
| --- | --- |
| Scan insertion | Functional-mode equivalence, full-chain connectivity and length, excluded cells, clock and reset controllability |
| Test clock | Switching between shift and capture, the on-chip clock controller (OCC), capture pulse count, actual at-speed timing, and whether multiple clocks and lockup elements are needed |
| Compression and observation | Chain reordering, compressor, MISR, X masking, fault detectability after pattern transformation |
| Power and low power | Shift/capture switching activity, concurrent testing, conflicts with clock stop, power domain, isolation, and retention |
| ATE and actual hardware | Pin assignment, waveform and comparison points, electrical conditions, cross-checking of converted patterns, and results from actual devices |
| Operation and protection | Test access permissions, manufacturing and post-shipment modes, state destroyed by testing, and how to restore normal operation |

These are items for additional required verification and are outside the scope already covered in this material. Map requirements, responsibilities, execution stages, evidence, and unresolved items to [Scope](../templates/verification-scope.md), [Completion records](../templates/signoff-record.md), and [DFT items in product development](spec-to-verification-method.md#145-dft-and-production-testing).
