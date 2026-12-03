# FPGA verification from RTL through bitstream and board

[日本語](fpga-verification.ja.md)

FPGA verification starts in the same way as LSI verification. Extract requirements from the specification and tie each to stimulus, observations, expected results, coverage, and evidence. When the FPGA is the shipping product, the sign-off decision also covers the chosen device, place and route, constraints, configuration, and board connections. When an FPGA prototypes an ASIC, track any circuits substituted in the prototype and how they differ from the product.

This guide explains how to plan FPGA verification. In [Hands-on iCEBreaker exercise](../../examples/manual-fpga-icebreaker/README.md), connect an existing self-checking ALU circuit to an FPGA top module. Distinguish correct behavior from a deliberate fault in the RTL, the FPGA synthesis netlist, and the board LEDs. Dedicated CI automates the stages before physical board testing. GitHub Actions records the results. The physical board has not been tested.

## 1. Differences between ASIC and FPGA verification

| Aspect | ASIC | FPGA |
| --- | --- | --- |
| Logic implementation | Standard cells, memory macros, and custom circuits | LUTs, flip-flops, carry chains, BRAMs, DSPs, clock resources, and hard IP |
| Initialization | Reset and power sequencing, and macro specifications | Initial values at device configuration and reset behavior after startup are separate contracts |
| Implementation constraints | Physical design, STA, DFT, and manufacturing requirements | Device, package, speed grade, pins, I/O standards, clocks, place and route, and resource use |
| Updates and recovery | Logic is generally fixed after manufacturing | Bitstream updates, programming failure, boot image selection, and recovery procedures can be product requirements |
| Observability | Scan, JTAG, trace, and related facilities | Embedded logic analyzers, JTAG, status registers, and self-checks |
| Manufacturing test | The product may require DFT, ATPG, or other manufacturing tests | Distinguish manufacturing tests of the FPGA device from product tests of the user's configured logic and board |

A passing FPGA prototype leaves ASIC STA, DFT, low power, physical verification, and other ASIC sign-offs to be completed. For an FPGA product, include the actual shipping bitstream and board combination in the verification scope.

## 2. Choose a verification environment for each requirement

| Example requirement | Primary verification environment | Example pass criteria |
| --- | --- | --- |
| AXI, FIFOs, arithmetic, and interrupts | RTL simulation, SVA, and formal verification | Expected results match and required boundary and simultaneous conditions are reached |
| Power-up, reconfiguration, and reset during operation | RTL, the device startup specification, and physical hardware | No uninitialized data is consumed, outputs remain safe until initialization completes, and restart succeeds |
| BRAM and DSP inference and behavior | RTL, synthesis reports, and relevant primitive models | The inferred resources and widths match the specification, including synchronous reads, same-address collisions, rounding, and pipeline behavior |
| CDC and RDC | Structural analysis, SVA, asynchronous tests, and place and route | Synchronizer structure, constraints, and reset deassertion are appropriate. Physical metastability requires analysis beyond RTL |
| Clocks and timing | Constraint review and post-route STA | Required clocks, generated clocks, I/O delays, and exceptions are valid, and required timing checks such as setup and hold pass |
| Pins, I/O, and external equipment | Board schematic, constraints, and physical hardware | Package pins, bank voltages, I/O standards, polarity, and actual interface behavior agree |
| Updates and recovery | Bitstream generation and physical hardware | The board boots the specified image. Recovery after failed updates and image authentication meet applicable product requirements |
| Long-duration continuous operation | Physical hardware with an independent external comparator or counter | Loss, duplication, and errors remain within allowed limits over the specified duration and load |

Resetting the entire RAM in RTL can cause synthesis to use flip-flops instead of the intended BRAM. Successful BRAM inference alone leaves behavior on read/write collisions to be verified. As in [RAM port configurations](../../examples/local-ram-ports/README.md), define initialization, read latency, and collision behavior. Check that the target primitive guarantees every behavior the RTL relies on.

## 3. Record verdicts and evidence for each stage

| Stage | What to check | Evidence to retain |
| --- | --- | --- |
| Specification and RTL | Requirements, lint, functional and formal verification, and CDC/RDC | Requirement-to-case mappings, seeds, logs, waveforms, and coverage |
| FPGA synthesis | LUTs, flip-flops, BRAMs, DSPs, clock resources, warnings, and unintended optimization | Device and tool versions, synthesis scripts, reports, and netlist |
| Place and route | All pin and clock constraints, missing constraints, resource use, timing, and DRC | XDC, SDC, PCF, or equivalent constraints, place-and-route seed, and timing, resource usage, and DRC reports |
| Bitstream | Match to the intended implementation revision and successful generation | Source commit, constraints, artifact SHA-256, and tool versions |
| Board validation | Startup, reset, external connections, performance, continuous operation, and required fault and recovery behavior | Board revision and unit, power, clocks, temperature, connected equipment, inputs, measured values, and verdict |

Post-route timing can pass while paths remain unconstrained or have incorrect false-path or multicycle exceptions. An exception on a failing timing path requires a design justification. Confirm which analyses the tool actually supports. Use [Gate-level and timing verification](gate-level-and-timing-verification.md) together with [Asynchronous verification](asynchronous-verification.md).

### Tools by role

| Stage | AMD FPGA example | Altera FPGA example | Open-source example |
| --- | --- | --- | --- |
| Synthesis and implementation | Vivado | Quartus Prime | Yosys and nextpnr on supported devices |
| Timing | Vivado Timing | Timing Analyzer | nextpnr timing analysis, where applicable |
| Constraints | XDC | SDC and QSF, among others | PCF for iCE40, or device-specific constraints |
| Hardware observation | ILA, VIO | Signal Tap | Synthesizable self-checking and trace logic |

The table groups tools by role. Their feature sets differ. Check device support, hard IP, licenses, and available analyses individually.

## 4. Investigating a board failure

1. Save the bitstream hash, board revision, and reproduction conditions.
2. Observe the design using LEDs, UART, an ILA, trace, or other available instrumentation. A pass requires enough observability to distinguish test start, completion, and failure.
3. Replay the same inputs in RTL from a known state to separate logic issues from constraint, implementation, or board problems.
4. For an RTL issue, add a fixed regression case that fails on the original revision and passes after the fix. For an implementation or board issue, record a negative case that reproduces it at that stage and specify the recheck conditions.
5. Generate the corrected bitstream and recheck every stage from the fix through physical hardware. Track differences between instrumented and shipping builds.

See [Prototyping and post-silicon validation](prototyping-and-post-silicon.md), [Trace buffer](../../examples/local-trace-buffer/README.md), and [Sign-off record](../templates/signoff-record.md).

## 5. Related examples

| Example | Relevance to FPGA verification |
| --- | --- |
| [iCEBreaker implementation and hardware exercise](../../examples/manual-fpga-icebreaker/README.md) | 12 MHz board clock, reset synchronization, self-checks, pin constraints, FPGA synthesis and place and route, and observing a negative case on the LEDs |
| [Synthesizable self-checking testbench](../../examples/local-synth-testbench/README.md) | LFSR and MISR, expected signatures, mutation detection, and observability limits |
| [RAM port configurations](../../examples/local-ram-ports/README.md) | Synchronous access and collision behavior required for BRAM inference |
| [Asynchronous image pipeline](../../examples/local-video-async/README.md) | Video data in different clock domains connected by an asynchronous FIFO |
| [Corundum reference project](../../examples/reference-corundum/README.md) | Public DV environment for an FPGA-based NIC. This reading exercise does not include upstream board validation |

## References

- [Official iCEBreaker FPGA hardware documentation](https://docs.icebreaker-fpga.org/hardware/icebreaker/)
- [Official YosysHQ nextpnr repository](https://github.com/YosysHQ/nextpnr)
- [nextpnr iCE40 constraint format](https://github.com/YosysHQ/nextpnr/blob/main/docs/ice40.md)

This guide connects general design and verification practices to this repository's examples. Product sign-off and conformity on physical hardware require evidence for the specific design and tools.
