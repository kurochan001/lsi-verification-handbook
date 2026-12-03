# Prototyping and post-silicon validation with FPGAs, emulators and silicon

[日本語](prototyping-and-post-silicon.ja.md)

Circuits that pass simulation may reveal defects on FPGA prototypes, emulators, or actual chips that did not occur in simulation. Hardware can run quickly for extended periods and connect to real peripherals. Its internal state is harder to observe, and repeating the same event twice is more difficult. This guide explains the differences, what can be observed, and how to turn defects found on hardware into repeatable simulation regression tests.

At the time of this record, no example had been run on a physical FPGA, emulator or fabricated chip. Existing execution examples verify, in simulation, the mechanisms used in prototyping (a synthesizable self-checking testbench and trace buffer). We also provide [iCEBreaker manual exercise](../../examples/manual-fpga-icebreaker/README.md), which covers synthesis for FPGAs through board evaluation. Dedicated CI checks the stages through bitstream generation. Operation on the physical board remains unverified. For resources, constraints, implementation, and signoff when the FPGA itself is the product, see [FPGA verification workflow](fpga-verification.md).

## 1. Differences per environment

| Environment | Speed reference | Appearance within the circuit | Whether the same thing can be reproduced again | Main uses |
| --- | --- | --- | --- | --- |
| RTL simulation | Slow | All signals | Possible (the same result is obtained if the seed and input are fixed) | Functional verification, regression |
| Emulation | Hundreds of times faster than simulation | Can record many signals, but recording depth and settings are limited | Almost possible (if environment inputs are recorded) | Long trials including software, performance |
| FPGA prototyping | Close to real time | Only what the embedded observation circuit captures | Difficult (asynchronous inputs, actual peripheral circuits) | Software development, connection to actual peripherals, long trials |
| Actual chip | Actual time | Only pins, debug paths, and test circuits | Difficult (temperature, power supply, and device variations are also involved) | Final verification, characteristics, and production testing |

Speed estimates vary significantly depending on the environment and circuit size. This table shows trends, not measured values.

## 2. Differences from simulation

### Things that occur only on actual hardware

- **Long trials**: Reaches counts and durations unreachable in simulation (counter wraparounds, communications lasting hours). Rare input sequences appear there for the first time.
- **Asynchronous inputs and initial values**: Clock switching, arrival times of external inputs, and power-on values tend to become fixed values in simulation. Actual hardware varies each time, and results may change due to differences in capture timing.
- **Actual peripheral circuits**: The system now includes memory, communication peers, analog circuitry, and the actual behavior of the software. Misinterpretations of the specification may become apparent here for the first time.

### Prototype circuits are not the same as product circuits.

In FPGA prototyping, it is common to replace part of the product RTL. These include memory macros, clock generation and gating, PLLs, reset circuits, and analog sections. Defects or pass results occurring in the replaced parts are not results for the product circuit. Record which parts were replaced for each prototype version.

### Observation circuits are also part of the circuit.

Embedding trace buffers and self-checking circuits changes area and timing, and the observation circuit itself may also be incorrect. The observation circuit is verified by simulation before use. It is also confirmed that it is not removed by synthesis (circuits that are not observed are removed by synthesis).

## 3. Observation methods

| Method | Visibility | Costs and limitations | Examples in this repository |
| --- | --- | --- | --- |
| Self-checking (stimulus generation and signature) | A single bit for pass/fail and the final signature | It is not known where the error occurred. Multiple errors that cancel each other out may not appear in the signature | [Synthesizable self-checking testbench](../../examples/local-synth-testbench/README.md), [LBIST](../../examples/local-lbist/README.md) |
| Trace buffer | Tens to thousands of clocks of selected signals before and after the trigger | Only memory for the depth and width of the record is required The visible range is determined by where the trigger is placed | [Trace buffer](../../examples/local-trace-buffer/README.md) |
| Scan readout | The values of all flip-flops at the time the clock is stopped | Only one snapshot at the time it was stopped It is necessary to stop the operation | [Internal scan and ATPG](../../examples/local-scan-atpg/README.md) |
| Debug path | CPU registers, memory, stop, resume, and single-step execution | Only the state visible from software. Stopping changes the behavior of surrounding logic | [JTAG TAP](../../examples/local-jtag-tap/README.md), [RISC-V debugging](../../examples/local-riscv-debug/README.md) |
| State registers and counters | Error count, last error type, and performance counters | The metrics to count must be decided during design | Registers in the error state for each example |
| Software logs | Results and timestamps observed by the software | The timing relationships within the hardware are unknown | — |

A single method cannot reveal everything Decide in advance which method to use to observe what for each defect before prototyping For example, if the error state register is connected to the trace buffer trigger, inputs before and after the error can be recorded

## 4. Take the defect back and fix it to prevent regression

```mermaid
flowchart LR
  accTitle: Flow for bringing hardware defects back to fixed regression in simulation
  accDescr: When a defect is observed on hardware, preserve records such as traces and signatures, and retain the versions of the circuit, software, and board. Convert the records into inputs for a simulation starting from a known state, and verify that the same defect is reproduced with the older circuit version. If it passes with the version where the cause was fixed, add that input to the fixed regression and verify again on hardware.
  F["Observe defect on hardware"] --> K["Preserve records and versions<br/>Trace, signature, settings"]
  K --> C["Convert to inputs<br/>Start from a known state"]
  C --> P["Reproduce with older version"]
  P --> X["Fix the cause"]
  X --> R["Add to the fixed regression"]
  R --> B["Verify again on the actual hardware"]
```

1. **Keep records**: Save the trace dump, signature, and error status registers as-is. Do not manually edit after reading out.
2. **Fix the version**: Record the RTL, FPGA bitstream, software, tool versions, board, and conditions (see the section below).
3. **Start from a known state**: The internal circuit state is unknown at the beginning of the capture window. Begin playback immediately after reset or from an event that determines the state (e.g., frame boundaries). If there are no such points within the window, the recording is too short for playback. The number of clocks to reserve before the trigger is a design decision made before prototyping.
4. **Reproduce with an older version**: Simulate the same circuit revision that ran on hardware, using the replayed inputs, and confirm the same failure appears at the same point. If it does not reproduce, the recording is insufficient, or the assumptions of the actual hardware and simulation (initial values, asynchronous inputs, replaced circuits) differ.
5. **Fix the cause and add it to the fixed regression suite**: If the fixed version passes, include that input in every regression run. Verify as a mutation that the old version also fails. This demonstrates that the regression can actually detect the defect.
6. **Verify again on the actual hardware**: A pass in simulation is a pass for the recorded range of inputs. Verify on silicon that it does not reoccur under the same conditions.

Do not close a defect that cannot be reproduced in replay as "no issue in simulation". Record the fact that it is not reproducible, and review the recording methods and conditions. The approach for isolating defects is also described in [Failure analysis](failure-analysis.md).

## 5. Items to record

| Item | Description |
| --- | --- |
| Circuit revision | RTL commit, list of replaced parts in prototyping, and parameters |
| Bitstream and tools | Revision of synthesis and place-and-route tools, constraints, and bitstream hash |
| Software | Firmware and test program versions, configuration values |
| Board and conditions | Board unit, supply voltage, temperature, clock frequency, connected peripherals |
| Observation settings | Trigger conditions, recording depth and position (number of clocks before and after the trigger), recorded signals |
| Observation results | Dumps, signatures, register values, reproduction frequency (how many out of how many times) |
| Playback | How to create replay inputs, points of known state, and whether and where they are reproduced in simulation |

## 6. Integration into the verification plan

- **What to close and where**: Close functional coverage using simulation and formal verification. Prototyping and silicon handle long runs, connections to actual peripherals, performance, and verification of values assumed in simulation (initial values, asynchronous timing). Write which requirements are verified in which environment in the plan table.
- **Meaning of silicon pass**: A hardware pass covers what was observed on that revision, under those conditions, in that trial. Not used for coverage determination.
- **Verification of observation circuits**: Embedded self-checks and trace circuits also need verification requirements and targets. Verify that they remain after synthesis.
- **Sign-off**: Include defects found during prototyping and on hardware, along with the fixed regression cases that reproduce them, in the signoff record ([Sign-off record template](../templates/signoff-record.md)).

## 7. Execution examples of this repository

| Example | Relationship between prototyping and post-silicon evaluation |
| --- | --- |
| [Synthesizable self-checking testbench](../../examples/local-synth-testbench/README.md) | Write stimulus, signature, and pass/fail in RTL, and verify that the same results are obtained with the netlist synthesized by Yosys and that registers remain. Compare the view with only pass/fail against the view with all details |
| [Trace buffer](../../examples/local-trace-buffer/README.md) | Trigger input capture on an error and turn the captured trace into a replay from a known state. Reproduce the failure on the old revision and retain it as a fixed regression case. |
| [LBIST](../../examples/local-lbist/README.md) | Self-test of manufacturing tests A worked example of signature aliasing |
| [Internal scan and ATPG](../../examples/local-scan-atpg/README.md) | Reading and writing states in scan |
| [JTAG TAP](../../examples/local-jtag-tap/README.md), [RISC-V debugging](../../examples/local-riscv-debug/README.md) | Paths for external stop and read/write |
| [Post-synthesis netlist simulation](../../examples/local-gate-sim/README.md) | Find errors that cause behavioral changes during synthesis by simulating the netlist |

The related procedures are in [DFT verification](dft-verification.md), [Gate-level and timing verification](gate-level-and-timing-verification.md), and [Verifying hardware/software integration](hw-sw-integration-verification.md).

This document summarizes the execution examples in this repository and the general approach to prototyping and post-silicon evaluation in my own words. It does not reproduce the procedures of specific products, tools, or standards.
