# Finding gaps in a verification plan and turning them into tests

[日本語](verification-gap-review.ja.md)

This guide expands sections 4.4 and 9.13 of [General verification procedure](spec-to-verification-method.md) and the product development topics in section 14. Along with selecting verification methods, check the plan for missing behavior in initialization, transfers, errors, recovery, load, power, and integration.

The 2026-10-25 review found that the existing guides introduced clocks and resets, low power, performance, safety, and security, but often lacked concrete test conditions, observation points, and acceptance criteria. The additions below also cover lint, X propagation, and analysis of code coverage gaps. This is a proposed workflow for this repository. It is not a record of product verification.

Additional exercises include [Multiple outstanding requests and out-of-order responses in UVM](../../examples/local-uvm-outstanding/README.md), [Unbounded progress under fairness assumptions](../../examples/local-liveness/README.md), and [Automated mutation testing and detection capability](../../examples/local-auto-mutation/README.md). [Change-based test selection](../../tools/AFFECTED.md) selects which tests to run. It cannot automatically supply a missing requirement.

<a id="1-適用する検証領域を先に決める"></a>

## 1. Determine applicable verification areas first

Review the following list for each IP, SoC, and configuration. Applicable checks vary by product. When a feature such as an asynchronous boundary or power shutoff is absent, document the architecture or specification that makes it inapplicable and distinguish that decision from an unverified item. Use [Scope record](../templates/verification-scope.md) to register owners, required stages, requirements, and evidence.

| Domain ID | Area to review | Main tests or analyses and the results to check |
| --- | --- | --- |
| SCOPE-STATIC | Static checks and elaboration | Widths, signedness, latches, drivers, connectivity, loading each configuration, and resolving warnings |
| SCOPE-RESET-X | Reset, initialization, and X propagation | Startup, in-service and partial resets, retained and canceled operations, and uninitialized values reaching outputs |
| SCOPE-CDC-RDC | [Asynchronous behavior and crossings between clock or reset domains](asynchronous-verification.md) | Structural analysis, reconvergence, multibit transfers, pulses, asynchronous FIFOs, phase, frequency, release order, and recovery after a clock stops |
| SCOPE-PROTOCOL-DATA | Protocols and data integrity | Stalls, simultaneous transfers, loss, duplication, ordering, width conversion, boundaries, and memory |
| SCOPE-FAULT-RECOVERY | Errors, faults, and recovery | Invalid operations, errors, timeouts, fault injection, containment, and recovery |
| SCOPE-PERFORMANCE | Performance, load, and progress | Bandwidth, latency, saturation and recovery, arbitration, fairness, deadlock, and starvation |
| SCOPE-POWER | Low power and power transitions | Power states and transitions, shutdown, retention, restoration, clock stopping, and wake-up |
| SCOPE-SECURITY | Permissions, security, and safety mechanisms | Allowed and denied operations, state transitions, secrets, and the response when a protection mechanism fails |
| SCOPE-CODE-COVERAGE | Code coverage gaps | Paths present only in the implementation, plus analysis of unreachable and excluded items |
| SCOPE-EQUIVALENCE | Equivalence and implementation changes | Mapping before and after synthesis, DFT insertion, low-power changes, and ECOs, including partitions and modes that remain unproven |
| SCOPE-SYSTEM-SW | System and software integration | Connectivity, addresses, interrupts, DMA, drivers, and real workloads |
| SCOPE-PHYSICAL | Timing, physical design, manufacturing, and measurement | STA, DFT/ATPG, DRC/LVS, power, reliability, AMS, and silicon characterization |

The following guides describe the procedure for each discipline.

| Domain ID | Guides by discipline |
| --- | --- |
| SCOPE-CDC-RDC | [Asynchronous verification](asynchronous-verification.md) |
| SCOPE-PROTOCOL-DATA | [Bus protocols](bus-protocol-verification.md), [Memory](memory-verification.md), [Arithmetic datapaths](arithmetic-datapath-verification.md) |
| SCOPE-POWER | [Low-power design](low-power-verification.md) |
| SCOPE-SECURITY | [Security](security-verification.md) |
| SCOPE-EQUIVALENCE / PHYSICAL | [Gate-level verification and timing](gate-level-and-timing-verification.md), [DFT and manufacturing test](dft-verification.md) |
| SCOPE-SYSTEM-SW | [Hardware/software integration](hw-sw-integration-verification.md), [Processors](processor-verification.md) |

The scope of a specification can extend beyond these categories. Cross-check the block diagram, external pins, clocks, resets, power supplies, registers, memories, error paths, and operating and manufacturing modes independently. Look for functions, connections, and requirements that map to no row.

The local examples added on 2026-10-28 cover digital behavior in the following areas. Product sign-off and guarantees about physical characteristics are outside their scope.

| Domain ID | Additional example | What the example checks |
| --- | --- | --- |
| SCOPE-RESET-X / CDC-RDC | [CDC handshake](../../examples/local-cdc-handshake/README.md) | Multibit req/ack transfers, pulse synchronization, and resets with asynchronous assertion and synchronous deassertion |
| SCOPE-PERFORMANCE | [Performance monitor](../../examples/local-performance-monitor/README.md) | Outstanding transactions, maximum latency, measurement windows, completions, and elapsed cycles |
| SCOPE-FAULT-RECOVERY | [Lockstep monitoring](../../examples/local-lockstep-monitor/README.md) | Comparing two cores, injecting a single-bit fault, entering the safe state, resynchronizing during recovery, and handling illegal instructions |
| SCOPE-SECURITY | [Security lifecycle](../../examples/local-secure-lifecycle/README.md) | Secure attributes, locking, debug authentication, attempt limits, and key erasure on tamper detection |
| SCOPE-SYSTEM-SW | [Address map](../../examples/local-address-map/README.md) | Address decoding, aliases, unmapped addresses, byte strobes, and interrupt aggregation |
| SCOPE-PHYSICAL (digital behavior of the DFT access path) | [JTAG TAP](../../examples/local-jtag-tap/README.md) | TAP state transitions, IR/DR, IDCODE, BYPASS, SAMPLE, and EXTEST |

The existing [Bus verification examples](../../examples/local-bus-validation/README.md) cover static checks, code coverage, and X propagation. The six new examples supplement the results of those runs.

Three examples added on 2026-10-31 address the following gaps.

| Domain ID | Additional example | Checks and scope |
| --- | --- | --- |
| SCOPE-SECURITY / SYSTEM-SW | [RISC-V PMP checks](../../examples/local-riscv-pmp/README.md) | A reduced four-entry model checks regions, priority, whether a region contains the entire access, permissions, and locking. Integration with the core's CSRs and exception handling is outside the scope. |
| SCOPE-PROTOCOL-DATA / SYSTEM-SW | [Cache coherence](../../examples/local-cache-coherence/README.md) | Checks the latest value across two clients, invalidation, transfer of dirty data, and eviction. A central controller processes one request at a time. Distributed communication and the CPU memory consistency model are outside the scope. |
| SCOPE-PHYSICAL (digital aspects of DFT) | [Internal scan and ATPG](../../examples/local-scan-atpg/README.md) | Checks shift and capture, classifies 14 specified single stuck-at faults, and observes the 13 detectable faults. Physical scan insertion and manufacturing test sign-off are outside the scope. |
| SCOPE-PHYSICAL (digital aspects of logic built-in self-test) | [LBIST](../../examples/local-lbist/README.md) | Checks the PRPG and MISR, specified pattern count and signature, eight output stuck-at faults, aliasing, interruption, and isolation of the functional outputs. Physical scan, an on-chip clock controller (OCC), at-speed testing, and test power are outside the scope. |

Additional examples from the same day cover virtual memory, information flow, timing analysis, ordering, and retransmission.

| Domain ID | Additional example | Checks and scope |
| --- | --- | --- |
| SCOPE-SYSTEM-SW / SECURITY | [Sv32 page-table walk](../../examples/local-sv32/README.md) | Checks 4 KiB and 4 MiB translations, PTE read addresses, SUM/MXR and A/D bits, and exception types. CPU, OS, and TLB integration are outside the scope. |
| SCOPE-SECURITY | [Constant-time comparison](../../examples/local-constant-time/README.md) | Proves that public signals and timing agree across two executions, and that latency is fixed. The comparison result is explicitly public. Physical leakage is outside the scope. |
| SCOPE-PHYSICAL (STA fundamentals) | [OpenSTA example](../../examples/local-sta/README.md) | Runs STA with a synthetic Liberty library to detect setup and hold violations, missing constraints, and missing required paths. Interconnect parasitics, a real PDK, and post-route STA are outside the scope. |
| SCOPE-SYSTEM-SW / SECURITY | [TLB＋Sv32](../../examples/local-tlb/README.md) | Checks ASIDs, global translations, permissions, selective invalidation, and a fence that drains pending work. CPU and OS integration and TLB shootdown across harts are outside the scope. |
| SCOPE-PROTOCOL-DATA / SYSTEM-SW | [Store buffer and FENCE](../../examples/local-store-buffer/README.md) | Checks store forwarding to the issuing hart, visibility to other harts, and the set of outcomes for bounded litmus tests. Full RVWMO conformance is outside the scope. |
| SCOPE-FAULT-RECOVERY / PROTOCOL-DATA | [Link with CRC, acknowledgments, and retransmission](../../examples/local-retry-link/README.md) | Checks loss, corruption, duplicate suppression, retry-limit exhaustion, and failure with uncertain delivery. The PHY and reappearance of arbitrarily old packets are outside the scope. |

The examples added on 2026-11-20 address topics that this guide and individual example READMEs identified as requiring separate checks. They use small teaching circuits and synthetic libraries. Commercial tooling and product sign-off require separate work.

| Domain ID | Additional example | Checks and scope |
| --- | --- | --- |
| SCOPE-CDC-RDC | [Structural CDC/RDC analysis](../../examples/local-cdc-structural/README.md) | Enumerates and classifies netlist crossings, then checks the results against the expected inventory and exclusions. Recognizes a synchronizer only when it consists of at least two directly connected flip-flops. Commercial static CDC/RDC analysis remains a separate task. |
| SCOPE-EQUIVALENCE | [RTL-to-netlist equivalence](../../examples/local-lec-netlist/README.md) | Checks equivalence after synthesis, scan insertion, and ECOs, with explicit functional-mode assumptions. Mapping uses names only. Retiming and re-encoding are outside the scope. |
| SCOPE-POWER | [Multiple power domains](../../examples/local-power-domains/README.md), [Clock gating](../../examples/local-clock-gating/README.md), [Estimate power from switching activity](../../examples/local-power-estimate/README.md) | Checks X injection and isolation against a power-intent table, short pulses during clock gating and switching, and the effect of clock gating with a synthetic library. UPF, production cells, and actual power consumption are outside the scope. |
| SCOPE-CODE-COVERAGE | [Proving unreachability for coverage gaps](../../examples/local-coverage-unreachable/README.md) | Classifies items using reachability witnesses and inductive proofs and audits the exclusion register. Uncovered expressions and toggles are outside this classification. |
| SCOPE-PHYSICAL (DFT and STA) | [Transition fault](../../examples/local-transition-fault/README.md), [Memory repair](../../examples/local-memory-repair/README.md), [STA across modes and corners](../../examples/local-sta-modes/README.md) | Checks launch-on-capture and at-speed capture, spare-row and spare-column allocation and fuse settings, and analysis of functional and scan modes at slow and fast corners. Production ATPG, production macros, and a real PDK are outside the scope. |

The examples added on 2026-11-21 extend processor verification. See [Processor verification workflow](processor-verification.md) for their role in the verification flow.

| Domain ID | Additional example | Checks and scope |
| --- | --- | --- |
| SCOPE-SYSTEM-SW | [Formal checks at instruction retirement](../../examples/local-riscv-formal/README.md), [Public test programs](../../examples/local-riscv-official-tests/README.md) | Performs bounded checks on RVFI-equivalent signals and runs 40 rv32ui tests from riscv-tests. Inductive proof, arch-test, and comparison with an external ISS are outside the scope. |
| SCOPE-SECURITY / SYSTEM-SW | [Privilege mode and PMP integration](../../examples/local-riscv-priv/README.md), [Debug](../../examples/local-riscv-debug/README.md) | Covers M/U modes, access faults, additional interrupts, halt and resume, and single-stepping. S-mode, paging integration, and debug specification conformance are outside the scope. |
| SCOPE-PROTOCOL-DATA | [LR/SC and AMO](../../examples/local-riscv-atomic/README.md), [Register renaming and ROB](../../examples/local-rename-rob/README.md), [Floating-point adder](../../examples/local-fp-adder/README.md) | Checks reservations and litmus tests, conservation of physical registers, rounding, and exception flags. Core integration, forward progress, multiplication, and division are outside the scope. |

Further examples added that day cover testbench techniques.

| Domain ID | Additional example | Checks and scope |
| --- | --- | --- |
| SCOPE-SYSTEM-SW | [Connecting a C reference model through DPI-C](../../examples/local-dpi-model/README.md) | Checks imports and exports, type mappings, open arrays, and state held on the C side. The DPI example runs on Verilator only. Passing X values in a four-state simulator is outside the scope. |
| SCOPE-PROTOCOL-DATA | [UVM responder agent](../../examples/local-uvm-reactive/README.md), [Built-in register sequences](../../examples/local-uvm-reg-sequences/README.md), [Sequence hierarchies](../../examples/local-uvm-layering/README.md) | Checks response injection and factory overrides, exclusions and errors missed by built-in tests, and arbitration with lock and grab. HDL-path backdoor access and operation on other simulators are outside the scope. |
| SCOPE-PROTOCOL-DATA | [Reusable property patterns](../../examples/local-sva-patterns/README.md), [Single-item tracking](../../examples/local-formal-data-integrity/README.md) | Checks agreement across three tests and two formats, examines tool differences, and uses unbounded proofs for data loss, duplication, and ordering. Liveness and unbounded proofs for part of the property set are outside the scope. |
| SCOPE-CONFIG-REG / RESET | [Generating and proving register properties](../../examples/local-register-formal/README.md), [Prove values are defined after reset](../../examples/local-reset-x-formal/README.md), [Accelerating long-running counter tests](../../examples/local-long-counter/README.md) | Proves behavior by field attribute, cross-checks the generator, proves properties from arbitrary initial values, and compares the detection capability of three simulation speedup methods. Asynchronous resets and registers with read side effects are outside the scope. |

Additional examples cover communications and signal processing.

| Domain ID | Additional example | Checks and scope |
| --- | --- | --- |
| SCOPE-PROTOCOL-DATA | [CAN 2.0A](../../examples/local-can/README.md), [8b/10b encoding](../../examples/local-linecode-8b10b/README.md), [Scrambler and PRBS](../../examples/local-scrambler-prbs/README.md), [Additional AXI4 features](../../examples/local-axi4-full/README.md) | Checks frame and error handling, exhaustive enumeration and proof of the codes, synchronization and equivalence of the parallel implementation, byte lanes, and exclusive access. Standards compliance, the physical layer, CAN FD, and checking truncation at the synchronization jump width (SJW) are outside the scope. |
| SCOPE-PROTOCOL-DATA (arithmetic) | [CORDIC](../../examples/local-cordic/README.md), [CIC decimator](../../examples/local-cic-decimator/README.md), [IIR filter](../../examples/local-iir-biquad/README.md), [Error correction and error rate](../../examples/local-fec-ber/README.md) | Checks bit-exact results, justified error tolerances, and statistical acceptance intervals. Proof for arbitrary parameters and comparison with equations in the literature are outside the scope. |
| SCOPE-PROTOCOL-DATA | [I2S](../../examples/local-i2s-audio/README.md), [Fixed-point FFT](../../examples/local-fft/README.md), [Sensor packet receiver](../../examples/local-sensor-packet/README.md), [Wishbone-to-APB bridge](../../examples/local-wishbone-apb/README.md) | Checks bitstream formats, tolerances and sums of squares, lane merging and error correction, and bridge timing and monitoring. Left- and right-justified formats, standardized sensor formats, and pipelined Wishbone are outside the scope. |

Additional examples cover analog and mixed-signal verification.

| Domain ID | Additional example | Checks and scope |
| --- | --- | --- |
| SCOPE-PHYSICAL (AMS) | [Real-number model of a SAR ADC](../../examples/local-rnm-sar-adc/README.md), [Automated pass/fail checks for SPICE regressions](../../examples/local-spice-regression/README.md), [Relating Liberty timing to SPICE](../../examples/local-liberty-vs-spice/README.md) | Checks the operating range of behavioral models, automated analysis verdicts, corner and Monte Carlo runs, and the provenance of Liberty values. Production PDKs, noise, leakage, metastability, and chip-to-chip variation are outside the scope. |
| SCOPE-PHYSICAL (AMS) | [I²C open-drain signaling](../../examples/local-i2c-open-drain/README.md), [Delta-sigma modulator and CIC](../../examples/local-sigma-delta/README.md) | Checks boundaries on rise and sampling times, upper and lower SNR limits, and bit-exact results. SCL delays, thermal noise, jitter, and finite gain are outside the scope. |
| SCOPE-POWER / RESET | [Supply ramp and power-on reset](../../examples/local-por-sequence/README.md) | Checks supply ramps, momentary dips, and power cycling, together with synchronous reset release. Comparator reference-voltage startup, minimum pulse width, and recovery/removal timing are outside the scope. |

[Combined regression for 12 domains](../../examples/local-domain-expansion/README.md) covers the following areas.

| Domain ID | Additional example | Checks and scope |
| --- | --- | --- |
| SCOPE-SYSTEM-SW / SECURITY | [PLIC](../../examples/local-plic/README.md), [IOMMU](../../examples/local-iommu/README.md), [Semaphore](../../examples/local-hw-semaphore/README.md) | Interrupt claim and completion, translation caching and invalidation, ownership, and notification |
| SCOPE-PROTOCOL-DATA | [Multiplier](../../examples/local-mul-pipe/README.md), [RVWMO store-buffering (SB) pattern](../../examples/local-rvwmo-litmus/README.md), [NoC](../../examples/local-noc-mesh/README.md) | Pipeline latency, ordering across a fence, eastbound and northbound packet transfers, and stalls |
| SCOPE-PROTOCOL-DATA / FAULT-RECOVERY | [CAN FD](../../examples/local-canfd/README.md), [USB](../../examples/local-usb-linecode/README.md), [Flash memory](../../examples/local-flash-ctrl/README.md), [JTAG–APB](../../examples/local-jtag-apb/README.md) | Bitstreams and errors, write enables and busy-state boundaries, and wait states and errors on a model APB interface |
| SCOPE-POWER / CDC-RDC | [Clock switching](../../examples/local-clock-switch/README.md), [RTC](../../examples/local-rtc/README.md) | Digital clock switching and division, and timestamp capture after synchronization. Physical cell delays and metastability are outside the scope. |

Examples and guides added on 2026-11-29 cover interrupt paths and automotive buses.

| Domain ID | Additional example | Checks and scope |
| --- | --- | --- |
| SCOPE-SYSTEM-SW | [mtime and mtimecmp](../../examples/local-clint/README.md), [Interrupt verification workflow](interrupt-verification.md) | Checks 64-bit reads and writes over a 32-bit bus, unsigned comparison including equality, and spurious interrupts caused by the update sequence. Delivery to the core, CLIC, and AIA are outside the scope. |
| SCOPE-PROTOCOL-DATA / FAULT-RECOVERY | [LIN responder node](../../examples/local-lin/README.md) | Checks break-length boundaries, protected-ID parity, classic and enhanced checksums, and release and reacquisition after a bit error. The physical layer, baud-rate correction, and ISO 17987 compliance are outside the scope. |

Additional examples cover security and functional safety.

| Domain ID | Additional example | Checks and scope |
| --- | --- | --- |
| SCOPE-SECURITY | [Fault-tolerant state machines](../../examples/local-fsm-hardening/README.md), [Trace key information flow](../../examples/local-secret-flow/README.md), [AES-128](../../examples/local-aes/README.md), [Secure boot](../../examples/local-secure-boot/README.md) | Proves a single-bit flip cannot grant privilege, checks noninterference against a policy table, proves timing and erasure properties, and exercises a hardware gate that opens only after verification. Side channels, signature verification, certification, and conformance claims are outside the scope. |
| SCOPE-SECURITY (safety mechanisms) | [Fault injection campaign](../../examples/local-fault-campaign/README.md), [Entropy source health tests](../../examples/local-trng-health/README.md) | Checks detection rates with an explicit denominator and exact intervals, a register of structural exclusions, and acceptance regions derived from the false-alarm probability. ISO 26262 metrics and entropy assessment are outside the scope. |

Additional examples and documents cover SoCs, reuse, prototyping, and verification management.

| Domain ID | Additional example | Checks and scope |
| --- | --- | --- |
| SCOPE-SYSTEM-SW | [Reusing test intent](../../examples/local-portable-scenario/README.md), [TLM-2.0 and RTL](../../examples/local-tlm-platform/README.md), [Latency-insensitive comparison](../../examples/local-latency-insensitive-compare/README.md) | Two implementations of the same design intent, comparison and contention between the virtual platform and RTL, and comparison with an untimed reference. The PSS language and high-level synthesis tools are outside the scope. |
| SCOPE-PROTOCOL-DATA | [Buffer management](../../examples/local-buffer-manager/README.md), [OTP](../../examples/local-otp-fuse/README.md), [Token bucket](../../examples/local-rate-limiter/README.md), [Downscaling and upscaling](../../examples/local-image-scaler/README.md) | Proves conservation properties, checks power loss and majority voting, proves an upper bound over an interval, and compares bit-exact results with a rational-number model. Proof for large configurations and cell electrical margins are outside the scope. |
| SCOPE-PHYSICAL (prototyping and hardware) | [Synthesizable self-checking testbench](../../examples/local-synth-testbench/README.md), [Trace buffer](../../examples/local-trace-buffer/README.md), [Prototyping and post-silicon validation](prototyping-and-post-silicon.md) | Determines the result where only pass/fail is visible, retrieves records, and replays them in a fixed regression. The example has yet to run on an FPGA or physical product. |
| Management | [Verification metrics and closure](verification-metrics-and-closure.md), [Simulation performance](simulation-performance.md), [Verification closure trends](../../examples/local-closure-trend/README.md) | Checks a trend table with an independent recount and describes how to measure performance. The history is fictional and provides no benchmark for real projects. |

Additional examples cover interactions between datapaths, external memory, and communications.

| Domain ID | Additional example | Checks and scope |
| --- | --- | --- |
| SCOPE-PROTOCOL-DATA / PERFORMANCE | [DRAM command control](../../examples/local-dram/README.md) | Checks row management, command spacing, write recovery, and refresh while waiting for a response. The cycle constraints are for teaching. Conformance to a particular DDR device or PHY is outside the scope. |
| SCOPE-PROTOCOL-DATA / PERFORMANCE | [DRAM start-up, mode registers and bursts](../../examples/local-dram-burst/README.md) | Checks the start-up sequence, limits that depend on the bank group, lookahead, masks, and a refresh whose delay does not add up. Judges rules, data and progress. The PHY, training and multiple ports are outside the scope. The [DRAM controller verification guide](dram-verification.md) lists the remaining items. |
| SCOPE-PROTOCOL-DATA / SECURITY | [SHA-256](../../examples/local-sha256/README.md) | Checks padding for messages of 0–119 bytes and block chaining, and compares the digest with hashlib. HMAC, key management, physical leakage, and cryptographic certification are outside the scope. |
| SCOPE-PROTOCOL-DATA / PERFORMANCE | [Packet switch](../../examples/local-packet-switch/README.md) | Checks how headers establish the route, packet-level arbitration and ownership, gaps at the input, and output stalls. Network-wide deadlock avoidance is outside the scope. |

The domain examples extend IP-level checks through connectivity, software, and fault response. See also the procedures for [Image processing](image-processing-verification.md), [Networking](network-verification.md), [Aerospace](aerospace-verification.md), [Robotics](robotics-verification.md), and [Automotive systems](automotive-verification.md).

| Domain ID | Additional example | Checks and scope |
| --- | --- | --- |
| SCOPE-PROTOCOL-DATA / PERFORMANCE | [Sobel filter with line buffers](../../examples/local-image-sobel/README.md) | Checks pixel position, image boundaries, line history, and output stalls. Independent comparison of every pixel |
| SCOPE-SYSTEM-SW / FAULT-RECOVERY | [CPU-based image-processing SoC](../../examples/local-image-soc/README.md) | ROM boot, shared RAM, bus, DMA, errors, interrupts, and CPU checks of every pixel |
| SCOPE-PROTOCOL-DATA / PERFORMANCE | [ARP and UDP echo IP](../../examples/local-network-echo/README.md) | Checks an RX interface that cannot stall, frame drops, FCS and checksum handling, and transmit stalls. The PHY and full standards compliance are outside the scope. |
| SCOPE-SYSTEM-SW / PROTOCOL-DATA | [CPU-based network SoC](../../examples/local-network-soc/README.md) | DMA ownership, memory ordering, interrupts, and CPU-generated replies |
| SCOPE-FAULT-RECOVERY | [TMR control register](../../examples/local-tmr/README.md) | Majority voting and repair after a single fault, and limits of protection against double and common-mode faults |
| SCOPE-FAULT-RECOVERY / SYSTEM-SW | [FDIR subsystem](../../examples/local-fdir/README.md) | Checks ECC and progress monitoring, concurrent fault and commit, cancellation, retention of the cause, and checked recovery. Hardware certification is outside the scope. |
| SCOPE-PROTOCOL-DATA / PERFORMANCE | [PWM and quadrature encoder](../../examples/local-motion-io/README.md) | Complementary outputs, dead time, configuration updates, noise, invalid transitions, and position wraparound |
| SCOPE-PERFORMANCE / FAULT-RECOVERY | [Single-axis closed-loop control](../../examples/local-motion-control/README.md) | Checks a plant driven by PI control and actual PWM, tracking windows, load, computation deadlines, and stop/restart. The normalized model excludes braking tests on physical equipment. |
| SCOPE-PROTOCOL-DATA / FAULT-RECOVERY | [End-to-end communication protection](../../examples/local-e2e-guard/README.md) | Checks CRC, Data ID, ordering, waits, and initialization. CAN controller and AUTOSAR profile conformance are outside the scope. |
| SCOPE-FAULT-RECOVERY / PERFORMANCE | [Small ECU](../../examples/local-automotive-ecu/README.md) | Windowed watchdog, command refresh deadlines, prevention of deadline extensions by invalid frames, cancellation, output suppression, and authorized recovery |

These examples leave open STA on a real process and routed design, physical CDC/RDC feasibility, DFT implementation constraints, DRC/LVS, AMS with real devices, and silicon characterization. Where the product has such requirements, extend the plan as described below and collect product-specific evidence.

<a id="2-静的検査と構成ごとの読み込み"></a>

## 2. Static checks and elaboration across configurations

Include testbenches, checkers, generated code, and RTL. Use the selected rules to check width truncation, signedness, implicit nets, undriven or unconnected signals, multiple drivers, unintended latches, combinational loops, and unreachable branches. For example, Verilator provides a [Lint-only mode](https://verilator.org/guide/latest/verilating.html). Determine which issues a particular tool, version, and configuration can detect.

Elaborate minimum and maximum parameter values, width one, optional features both enabled and disabled, and each required macro setting and product variant. Specify the legal values of restricted parameters such as FIFO depth. Check the diagnostic produced when a prohibited setting is supplied. Passing representative configurations establishes results for those configurations only.

Review warnings individually. Record the rule, location, rationale, impact, approval, and expiration conditions for each suppression. Check the exit code, analyzed top, sources and configuration, unresolved findings, and new and existing exclusions. Assess lint results and conformance to behavioral requirements separately.

[Shared DUT lint checks and warning management](lint-and-waivers.md) covers the scope register for all examples, known findings, waivers, and expiration after source or configuration changes. The [Runnable example](../../examples/local-lint/README.md) also checks negative cases such as latches and implicit nets, new or resolved warnings, missing tools, and timeouts.

## 3. Reset, initialization, and X propagation

Exercise reset at initial startup and in each of the following states.

- Idle, immediately before, during, and after request acceptance, while awaiting a response, and just before completion.
- With the FIFO empty or full, an interrupt pending, error handling in progress, or the clock stopped.
- During partial or warm reset with state retained by a peer or a retention domain.

Derive state and output reset values, retained values, canceled operations, required responses, and restart conditions from the specification. Apply the same rules in the scoreboard to distinguish completed transactions, cancellations permitted by the specification, and unresolved transactions. Keep enough information about unmatched transactions at reset to detect losses. Clearing the entire register could hide them. After release, check that the first valid transaction completes correctly and that no stale response or interrupt reappears.

Use four-state simulation or an available X-propagation mode to determine whether unknowns from uninitialized memory or registers, an invalid selection, or reset-release control reach valid outputs or affect decisions. Specify when the value is required and the applicable valid condition. Restrict known-value checks on a data bus to the intervals in which the value matters. Detect unknowns before a conversion such as a cast to `bit` can discard X/Z values.

Record the method and scope of ordinary four-state simulation, simulator-specific X propagation, and two-state randomization of initial values separately. Replacing X with 0 or 1 alone does not establish X-propagation coverage. Record hierarchy and constructs for which X propagation is unsupported or disabled.

For closure, collect every required reset type × in-flight operation × retain/cancel target and the post-release comparison results. For X checks, record the valid observation window, where unknowns arose or propagated, and when the checker was enabled.

For multi-bit transfers and reset deassertion order, use [CDC handshake](../../examples/local-cdc-handshake/README.md) to check how long the request is held, the acknowledgment round trip, and the number of synchronizer stages on the receiving side’s reset. The exercises alone cannot establish physical metastability characteristics or reset-release timing compliance.

<a id="4-cdcrdcとクロック制御"></a>

## 4. CDC/RDC and clock control

[Asynchronous verification guide](asynchronous-verification.md) turns the crossing inventory, types of reconvergence, asynchronous FIFO Gray pointers, flags and resets, RDC, and closure decisions into verification items. This section examines synchronization-delay models and the conditions for injecting delay.

### 4.1 Structures and clock/reset conditions

List the clock and reset domains and their relationships, then reconcile IP boundaries with their SoC connections. Static CDC/RDC analysis covers synchronizers, pulses, multi-bit transfers, asynchronous FIFOs, handshakes, reconvergence, and reset deassertion. Keep unclassified crossings and incomplete clock or reset definitions visible until resolved.

In dynamic verification, exercise legal frequency ratios and phase differences, a source faster or slower than the destination, consecutive events, unilateral reset, and clock stop/restart. Associate acceptance at the source with completion at the destination. Check for lost or duplicated events, inconsistent multibit values, and deadlock as the specification requires. If the environment must guarantee a minimum pulse width or input hold interval, record the assumption and identify who checks it.

For acceptance, connect the review of crossings, constraints, structures, and exclusions to the results of the required functional protocol checks. Changing clock phase in RTL tests alone cannot demonstrate that physical metastability resolves. See [Section 14.2 of the general method](spec-to-verification-method.md#142-clocks-resets-and-asynchronous-boundaries) for placement, cells, constraints, MTBF, and related considerations. [Accellera CDC/RDC material](https://www.accellera.org/downloads/standards/clock-domain-crossing) provides a reference for carrying analysis information from IP into SoC integration.

<a id="42-同期化遅延のランダム化とメタスタビリティ影響注入"></a>

### 4.2 Randomizing synchronization latency and injecting metastability effects

Dynamic CDC and metastability-effects modeling or injection vary when synchronized values become visible to test whether the receiving logic tolerates uncertain delay. Commercial CDC products also use this technique. [Siemens overview of CDC-FX](https://resources.sw.siemens.com/en-US/white-paper-questa-cdc-fx-metastability-effects-delay-modeling/) explains how RTL simulation can model nondeterministic delays caused by metastability.

Some models vary the delay by −1, 0, or +1 receiving clock cycle relative to the baseline synchronization latency. [semify's public Dynamic CDC model](https://github.com/semify-eda/dynamic_cdc) shows how resolution to the old or new value after a setup/hold violation can produce an observation earlier or later than usual. These three offsets and their probability distribution do not constitute a universal physical model for synchronizers. Determine the permitted behavior for the circuit, capture conditions, and time reference in question.

When describing jitter injection, record which of the following methods you used.

| Method | What it changes | What the method checks |
| --- | --- | --- |
| Clock phase or period jitter | Timing of clock edges | Relationship between an input transition and the receiving edge. Ordinary RTL alone does not represent capture uncertainty caused by metastability. |
| Varying the number of synchronizer flip-flop stages or the modeled delay between runs | Fixed latency of each synchronizer | Tolerance of delay differences between configurations or fixed differences in arrival time between paths |
| Injecting uncertain delay for each transfer or capture | Observation times that can vary even for a single synchronizer | Changes in relative ordering due to metastability effects, reconvergence, and protocol tolerance |

Varying the number of flip-flop stages or the selected delay tap in a verification model is one way to perturb latency. Distinguish the scope of tests that fix the number of stages for an entire run from those that vary the capture outcome on each transition within a run. State which method was used in both the plan and the evidence.

<a id="43-注入モデルを作るときの条件"></a>

### 4.3 Conditions for an injection model

Distinguish the synchronizer structure used for synthesis from the behavioral model used for verification. This test cannot establish that reducing the number of flip-flop stages is safe in the implementation. Record where the model applies and when it is enabled. Also check the original structure and normal behavior with injection disabled.

Review at least the following aspects of the model.

- **Time reference**. Define the receiving clock and capture event from which the baseline delay N and the −1/0/+1 cycle offsets are measured. An offset of −1 means earlier observation than in the baseline model. The model must still respect causality.
- **Injection conditions**. Define when capture is uncertain, such as near a setup/hold boundary, and how the model chooses between the old and new values. Record the window width, time unit, and timeprecision. If broader stress tests vary delay unconditionally, identify those runs separately from injection intended to model the physical circuit.
- **Transition consistency**. Check whether switching delay taps unconditionally every cycle makes the model repeat an old value or generate extra pulses. Exercise the model itself with known inputs, short and long pulses, consecutive transitions, and reset.
- **Correlation and independence**. Vary the relative delay between control signals that pass through separate synchronizers, targeting conditions in which the signals reconverge at the receiver. Use independent random choices for branches sharing a synchronizer output only if there is a physical basis for doing so. For multibit and Gray-coded signals, preserve the relationships allowed by the transfer scheme.
- **Synchronization scheme**. Distinguish single-bit synchronization, toggle or pulse transfer, req/ack, bundled data, and asynchronous FIFOs. Independently varying the synchronizer depth on each data-bus bit alone cannot establish that a multibit CDC is correct.
- **Initialization and release**. Define the injection state and history during and just after reset and when the clock stops or restarts. Retain separate checks of RDC structures and reset-release conditions.

Before system-level runs, use known inputs to check the permitted delays and output sequences of the model in isolation. Confirm that the correct circuit passes without injection and that the checker catches a small faulty circuit deliberately made sensitive to relative delay. This identifies how the model, stimulus, and checker contribute to detection.

<a id="44-観測目標と完了判定"></a>

### 4.4 Observation targets and closure criteria

In addition to the injection count, collect the **Actual observed latency**, 0→1 and 1→0 transitions, capture conditions, relative arrival order, and state at reconvergence for each synchronizer. A random choice of −1, 0, or +1 provides no observation of that delay unless the target signal changes.

If outputs from separate synchronizers A and B reconverge, ΔA × ΔB gives 3 × 3 = 9 candidate pairs. Identify the combinations permitted by the model and injection conditions before setting mandatory targets. Exercise A first, simultaneous arrival, and B first as well as equal delays on both paths. Check loss, duplication, incorrect combinations, and deadlock against the specification. For req/ack, check how each receiving clock relates to data hold and response behavior.

Track acceptance, identifier, order, and data so the scoreboard can accommodate legal delay variation without false failures from a fixed baseline latency. Continue to enforce requirements such as response deadlines and minimum pulse widths. Evaluate behavior within the limits allowed by the specification and environment.

Retain the model and version, replaced or injected instances, baseline and permitted delay, selection per run or per transition, injection conditions, window and probability, per-instance seeds and correlations, clock conditions, injection and observation coverage, and checker results. The random distribution used in the exercise does not estimate the failure probability in silicon. Assess the results alongside static CDC/RDC, physical design, and MTBF analysis. This test alone cannot close CDC sign-off.

The [IRQ and CDC examples](../../examples/local-irq-cdc/README.md) uses a limited two-path model that selects 1, 2, or 3 receiving cycles per path for each transfer. It observes nine combinations in both polarities for 18 targets and uses them to evaluate requirements and coverage. Reproducing a setup/hold window or physical resolution and covering every synchronization scheme are outside this example's scope. The same example checks reset during operation and propagation and detection of an X from state to IRQ.

The [CDC handshake](../../examples/local-cdc-handshake/README.md) checks four-phase req/ack and pulse synchronization with two- and three-stage synchronizers, source-to-destination clock ratios, phase, jitter, and reset during a request. The transfer uses bundled data held by req/ack. It provides no evidence for synchronizing each data bit independently.

**Where the example varies relative delay**

```mermaid
flowchart LR
  accTitle: Two paths and reconvergence in the teaching CDC model
  accDescr: Feed a source toggle, held until completion, into two delay models. Observe arrival on each path and acceptance by the receiver.
  S["Source toggle<br/>Hold until completion"] --> A["Path A delay model<br/>1, 2, or 3 receiving cycles"]
  S --> B["Path B delay model<br/>1, 2, or 3 receiving cycles"]
  A --> R["Receiver<br/>Wait for both paths to agree"]
  B --> R
  R --> O["Observe the acceptance pulse and toggle"]
```

The diagram shows how the digital delay model in this exercise is organized. It is a verification model. The figure does not prescribe replacing a hardware synchronizer with this circuit.

For example, suppose the input changes from its initial value of 0 to 1, with a one-cycle delay on A and a three-cycle delay on B. Events occur in the following order. The source holds 1 throughout and reset stays inactive. Edge 1 is the first receiving edge after the source changes. Observe every table value after the nonblocking assignment (NBA) updates at that edge.

| Receiving edge | Path A | Path B | Acceptance pulse | What to check |
| --- | --- | --- | --- | --- |
| 1 | 1 | 0 | 0 | Arrival on A alone must not trigger early acceptance |
| 2 | 1 | 0 | 0 | Wait while the paths disagree |
| 3 | 1 | 1 | 0 | B updates. On that edge, the receiver samples the value from before the update |
| 4 | 1 | 1 | 1 | The receiver samples matching paths and accepts the toggle once |
| 5 | 1 | 1 | 0 | No duplicate acceptance of the same toggle |

The one-cycle acceptance timing follows from the clocked receiver in this example. Other CDC schemes have their own latency requirements.

### Distinct questions in CDC verification

Plan separate checks of structure, digital behavior, and physical feasibility, and establish the evidence each requires.

```mermaid
flowchart TD
  accTitle: Distinct questions in CDC verification
  accDescr: Plan separate checks of structure, digital behavior, and physical feasibility, and establish the evidence each requires.
  B["Clock and reset domain boundaries"] --> S["Static CDC/RDC analyzes structures, constraints, and convergence"]
  B --> D["Dynamic verification exercises delay, phase, jitter, and reconvergence"]
  B --> P["Physical checks cover MTBF, timing, and implementation conditions"]
  S --> E["Map assumptions and scope to findings and supporting evidence"]
  D --> E
  P --> E
```

Randomizing synchronization delay does not verify analog metastability waveforms or physical reliability.


## 5. Protocols and data integrity

Provide both protocol checks and end-to-end comparisons of transferred contents. Detect incorrect destinations, IDs, or data even for protocol-compliant transfers.

- No stalls, one-cycle, extended or intermittent backpressure, back-to-back transfers, and simultaneous transmission and reception.
- Maximum outstanding transactions, ID reuse boundaries, completion order across IDs and channels, cancellation, and retry.
- Width conversion, byte enables, alignment, burst and address boundaries, sign extension, and endianness.
- First and last memory or FIFO entries, wraparound, conflicts at the same address, read-during-write, and concurrent configuration and data transfer.

Follow the selected protocol's requirements for holding data during stalls and ordering responses. Accept permitted reordering while detecting prohibited loss, duplication, and misdelivery. Track ID, address, byte mask, and data. Reconcile accepted, completed, legitimately canceled, and unresolved transactions.

Use patterns that identify individual bit positions and address-dependent data alongside all-zero and all-one patterns to detect swapped lanes, missing high bits, and address aliasing. Fix the memory macro model and its definition of read/write conflicts. MBIST and ATPG address manufacturing faults and require separate evidence.

Closure requires evidence that each mandatory boundary, ordering condition, and conflict was reached and that the contents and side effects of the same transaction were compared. Keep timed-out transactions visible as unresolved. Matching response counts alone cannot establish a pass.

The [Store-buffer example](../../examples/local-store-buffer/README.md) distinguishes acceptance of a store from its visibility to another hart and compares the sets of load outcomes with and without FENCE. The abstract model exhaustively explores the states of a finite litmus test. RTL runs are compared against a representative execution for each outcome. Cache coherence alone cannot establish processor memory ordering.

The [Address map](../../examples/local-address-map/README.md) checks address decoding, aliases, unmapped accesses, byte strobes, and IRQ bit assignments. It uses a simple zero-wait-state bus. Wait and error responses on a real APB and address translation in a product SoC are outside its scope.

## 6. Errors, faults, and recovery

This section plans checks of the circuit's response to abnormal conditions and its tolerance of faults. When deliberately changing the implementation to evaluate the detection capability of tests or SVA, treat that work as [Mutation testing](mutation-verification.md) and record its objectives, expected outcomes, and totals separately.

Select abnormal paths found in the product, such as invalid addresses, permissions or lengths, reserved values, protocol violations, delayed or stalled responses, and ECC or parity errors. For each item, record the fault site and activating conditions, detection point, error response and notification, permitted side effects, containment, recovery procedure, and deadline. Leave unspecified behavior open for clarification instead of inventing an expected value.

The [Retry link](../../examples/local-retry-link/README.md) distinguishes lost data from a lost ACK and checks that retransmission with the same sequence number causes no duplicate delivery. A retry-limit error can occur even after the peer has received the data. Specify whether operation may continue after failure, how the two ends resynchronize, and how to handle transactions spanning reset.

For ECC, use the fault model guaranteed by the chosen code to distinguish correctable faults, detectable-only faults, and faults beyond its guarantees. Check the corrected data, writeback or scrubbing, error counters, interrupts, and continued operation of unaffected channels as specified, along with the notification. Also check for side effects such as duplicate writes on retry.

For fault injection, retain the target bit, signal, or component, fault type, injection time and duration, release, and observation window. Observe separately that the fault reached the target and that detection, notification, containment, and recovery took place. Identify artifacts of the test itself, such as a force held so long that the circuit cannot recover.

Group the fault-free control, injected-fault case, and fault-free post-recovery case together. Distinguish faults that go undetected, late responses after detection, miscorrections, failures to recover, and effects on other functions. Claims about diagnostic coverage or safety levels require a fault model and denominator grounded in the specification and safety analysis. Revisit both the analysis and the tests whenever conditions for a safety mechanism change.

For comparison-based fault detection and containment, the [Lockstep monitoring](../../examples/local-lockstep-monitor/README.md) checks single-bit fault injection, entry to a safe state, resynchronization on recovery, and illegal instructions. Lockstep on a production CPU, common-cause faults, and safety certification are outside the scope.

<a id="7-性能負荷進行性"></a>

## 7. Performance, load, and progress

In addition to checking individual responses, exercise isolated, competing, and skewed loads, maximum queue depth, prolonged backpressure, saturation, and recovery after load subsides. For arbitration, check all requesters contending, sustained requests from a subset, priority changes, and progress for low-priority requesters. Specify fairness and maximum wait together with the conditions under which the environment responds.

Define the metric and measurement interval before running the test.

- Measure latency from request acceptance to completion of the corresponding response. Define the completion event, including whether it occurs on the final beat.
- Measure bandwidth as valid payload completed during the interval divided by elapsed time. Report offered load and total bus traffic separately.
- Assess progress per requester using completion count, maximum wait, and unresolved requests. Aggregate bandwidth can hide starvation of an individual requester.

Fix the rules for requests that span a measurement boundary, warm-up, drain, cancellation, and clock stops. Check whether the requester or response model limits offered bandwidth so that the intended load never reaches the DUT. Use worst-case observations to assess a maximum-latency requirement. Distinguish a finite run that did not stall from a [Formal proof of progress](formal-verification.md#2-build-a-proof-plan-from-requirements).

Record configuration, clock, load, measurement interval, threshold, measured value, and unresolved count with the verdict. Assess cycle-level performance separately from STA and silicon measurements used to establish operating frequency.

The [Arbiter example](../../examples/local-arbiter/README.md) checks mutual exclusion among 2, 3, or 4 requesters, selection held through stalls, round-robin order, and fairness measured in acceptance opportunities. Record acceptances, maximum wait, and cancellations on reset for each requester. The example also diagnoses a stalled receiver and tests starvation detection independently of the ordering checker. The simulation is finite and cannot prove progress for every infinite request sequence.

The [UART example](../../examples/local-uart/README.md) independently compares transmission and reception and checks 8N1, 8E1, 8O1, parity and framing errors, short false starts, and mid-transfer reset in six configurations. The two starting phases vary the digital stimulus. Frequency-error tolerance limits and metastability require separate evidence.

The [Integrated APB, UART, and interrupt example](../../examples/local-apb-uart/README.md) combines bus operations with interrupts generated by actual serial transmission and reception. Nine configurations check W1C against a real event, reading the receive holding register during a new arrival, and write errors while transmitting. A CPU, a real driver, and integration across separate clocks are outside the scope.

The [Performance monitor](../../examples/local-performance-monitor/README.md) checks outstanding transactions, maximum latency, completions and elapsed cycles in the measurement interval, and invalid responses. This teaching example counts simulation clock cycles. Bandwidth at an actual operating frequency and STA require separate evidence.

<a id="8-低電力電源状態の遷移"></a>

## 8. Low power and power-state transitions

Pin the versions of the RTL and power-intent description, such as UPF, along with the affected domains and hierarchy. Include power states, allowed and prohibited transitions, retained state, isolation, wake-up sources, and clock/reset sequencing in the verification plan. Consult [Accellera UPF resources](https://accellera.org/resources/videos/introduction-of-ieee-1801-2024-upf-4-0) and record the chosen revision of the standard and the versions supported by the tool.

Exercise shutdown and restoration while idle, during an operation, with an interrupt pending, and during error handling. Check drainage or cancellation of requests, output clamps around power-off, values in retained and nonretained domains, reinitialization after restoration, and missed or duplicated wake-ups. Relate tests that deliberately alter retention control or restoration order to the abnormal response required by the specification.

Use a power-aware environment capable of modeling power-off effects to check state transitions and boundary behavior. Toggling power-control signals in ordinary RTL alone cannot demonstrate state loss or isolation. For X checks, distinguish the powered-off region from the always-on boundary where the value is specified.

Closure requires results for the required power states, transitions, retained data, and concurrent operations, together with static power-structure checks. For power consumption, IR drop, and electromigration, follow the analysis and measurements in [Section 14.3](spec-to-verification-method.md#143-low-power-design-and-power-integrity).

Runnable examples include [Low-power control](../../examples/local-power/README.md), [Multiple power domains](../../examples/local-power-domains/README.md), [Clock gating](../../examples/local-clock-gating/README.md), and [Estimate power from switching activity](../../examples/local-power-estimate/README.md). All use digital models without UPF-aware simulation. Their power figures come from a synthetic library.

<a id="9-権限セキュリティ安全機構"></a>

## 9. Permissions, security, and safety mechanisms

First define the assets, threat and fault models, permitted operations, privilege and lifecycle states, and protection mechanisms. Create a control case where an authorized operation succeeds and a case where changing one permission, state, or address causes rejection. Also exercise combinations involving debug and test modes, changes after locking, partial reset, and low-power recovery.

In addition to the rejection response, check that data, keys, memory, and registers have no side effects, that aliases and alternative paths enforce the same restriction, and that notification and auditing follow the specification. For key erasure, define the deadline from trigger to completion and identify every accessible copy within scope.

Map the fault injection from Section 6 to protection mechanisms and check detection, safe response, and recovery. [OpenTitan countermeasure verification](https://opentitan.org/book/doc/contributing/dv/sec_cm_dv_framework/index.html) illustrates checks that rely on shared primitives. Determine applicability separately for designs using different mechanisms.

The [Security lifecycle](../../examples/local-secure-lifecycle/README.md) checks secure and nonsecure access attributes, locking, a debug-key attempt limit, key erasure on tamper detection, and W1C handling of the interrupt. The teaching example permits reading the key for checking purposes. Production key management, cryptography, physical tampering, and side channels are outside the scope.

To check whether outputs or timing depend on a secret, define the preconditions and observations for the executions being compared. Functional tests alone cannot establish resistance to physical side channels or fault attacks on a device. Relate the results to the necessary specialist safety and security evaluations and [Section 14.8](spec-to-verification-method.md#148-functional-safety-and-security).

The [Constant-time comparison](../../examples/local-constant-time/README.md) uses two copies of a circuit with identical public inputs and independent secret inputs in a formal proof. The comparison result may be made public. The secret must not affect ready, busy, result_valid, or public state signals. Define the permitted disclosures and observable outputs in the specification before checking them.

<a id="10-コードカバレッジの未達を分析し対応する"></a>

## 10. Analyze and resolve code coverage gaps

In addition to [Functional coverage with covergroups](functional-coverage.md), select the required tool metrics for RTL lines, branches, conditions or expressions, toggles, FSM states and transitions, and other relevant items. Definitions can vary even when metrics share a name. Save the tool version, measurement settings, hierarchy, enabled interval, and denominators before and after exclusions. If reset intervals are excluded, retain separate measurements and checks of reset behavior.

Investigate the following possible explanations for each uncovered item.

1. Specified behavior missing from the requirements, functional model, or tests.
2. Insufficient stimulus, assumptions, configurations, sampling, or measurement settings.
3. An RTL issue such as dead code or an incorrect branch condition.
4. Code unused in this configuration or demonstrably unreachable.

Follow up with additional tests, corrections to checkers, coverage, or RTL, [Reachability analysis](formal-verification.md#8-check-for-missing-proof-obligations-and-assess-defect-detection), or a justified exclusion. Credit a functional requirement only when the test both reaches the target and checks the result. Review any RTL branch removal intended to close a coverage gap as a specification and implementation change.

For each exclusion, record location, revision, metric, configuration, reason, proof or design decision, approval, and expiration conditions. Safety and security protection paths that normal inputs cannot reach may still require fault injection. A path that is unreachable in the normal regression still needs a separate decision about its verification obligations.

Before merging coverage databases, compare their inputs, configurations, metric definitions, and exclusions, and retain the original run IDs. Report gaps by metric, hierarchy, and configuration so an overall average or a single 100% figure cannot hide them. Assess the project targets together with the justification for exclusions. See also [OpenTitan coverage measurement and review](https://opentitan.org/book/doc/contributing/dv/methodology/index.html) and [Verilator coverage documentation](https://verilator.org/guide/latest/simulating.html#coverage-analysis).

[Code coverage techniques](code-coverage.md) covers metric selection, gap classification, database merging, and recordkeeping. The [New runnable example](../../examples/local-code-coverage/README.md) measures lines, branches, expressions, toggles, and extracted FSMs. It adds tests, merges databases, annotates the source including gaps from the original run, and demonstrates that a functional comparison can fail even after reaching a coverage target.

For code coverage and analysis of uncovered items, the existing [Bus verification examples](../../examples/local-bus-validation/README.md) treat line and toggle coverage separately from four-state checks. The six examples added on 2026-10-28 record reached targets in `COVER` logs. They add no RTL line, branch, or FSM coverage.

## 11. Equivalence and system/software integration

The [CPU-based image-processing SoC](../../examples/local-image-soc/README.md) connects ROM boot, shared RAM, AHB-Lite/APB/AXI4, image DMA, an interrupt handler, and CPU checks of every pixel. Study checking the arithmetic and line history in the [Standalone Sobel IP](../../examples/local-image-sobel/README.md) separately from integration checks covering data transfer and notification. This integration is distinct from running several examples as a group.

For equivalence checking, fix the reference and candidate designs, configuration, normal/test/low-power modes, state mappings, initialization, libraries and black boxes, partitions, and exclusions. Run the required comparisons after synthesis, DFT insertion, low-power changes, and ECOs. Report unproven partitions and unmapped points separately from passes. For an ECO involving a specification change, identify which behavior should change and which should be preserved. See [Formal verification](formal-verification.md#1-what-formal-verification-establishes) for how equivalence relates to checking the reference design against its specification. Runnable examples include [RTL-to-netlist equivalence](../../examples/local-lec-netlist/README.md) and [FIFO equivalence](../../examples/local-equivalence/README.md), which compares two RTL designs.

For comparison, containment, and recovery, the [Lockstep monitoring](../../examples/local-lockstep-monitor/README.md) checks two-core mismatches, single-bit fault injection, safe state, resynchronization on recovery, and illegal instructions. Production CPU lockstep and safety certification are outside the scope.

Alongside standalone IP results, check integration connectivity, address decoding, interrupt numbers and polarities, clocks, resets, power, and configuration values. Check overlapping and unmapped addresses, width and endian conversion, external IP assumptions, and bus contention. Even when generated RTL, headers, and the RAL model agree, independently compare their source description with the system specification.

For digital DFT access, the [JTAG TAP](../../examples/local-jtag-tap/README.md) checks TAP states, IR/DR, IDCODE, BYPASS, SAMPLE, EXTEST, and an eight-bit boundary scan. JTAG electrical characteristics, BSDL, ATPG, scan chains, fault coverage, and DFT in silicon are outside the scope.

Use real drivers and firmware to exercise boot, register operations, DMA, interrupt handling, error recovery, and suspend/resume. Follow the chosen architecture when judging races between interrupt masking or clearing and incoming events, concurrent CPU and DMA access, and visibility in configurations with caches or ordering constraints. Check transferred data, side effects, notifications, and unresolved counts in addition to successful software exit.

The [Sv32 page-table walk](../../examples/local-sv32/README.md) provides a starting point for verifying a virtual memory unit in isolation. Compare PTE read addresses, translation results, page faults, and access faults. The [TLB integration example](../../examples/local-tlb/README.md) covers ASIDs, SFENCE.VMA, page sizes, the global attribute, and permission checks on hits. For integration with a real CPU and OS, also check exception CSRs, invalidation across harts, races with page-table updates, and ordering between normal memory accesses and fences.

When using emulation, FPGA, or silicon, identify which requirements each environment can assess given its speed and visibility. Include input data, IP/RTL/software versions, board and device conditions, and model limitations in the evidence.

## 12. Handoff to physical design, manufacturing, and measurement

The functional verification plan should identify the owner, decision stage, and evidence for each of the following activities. Set acceptance thresholds and required corners for the product, PDK, libraries, contracts, and applicable standards.

The [OpenSTA example](../../examples/local-sta/README.md) distinguishes missing constraints, loss of mandatory paths, and negative slack. It uses a synthetic Liberty library. For a product, validate the actual libraries, modes, corners, interconnect parasitics, and exceptions, and establish product-specific thresholds.

- [Timing and constraints](spec-to-verification-method.md#144-timing-design-and-constraints) covers unconstrained paths and exceptions, modes and corners, and STA after the final ECO.
- [DFT and production test](spec-to-verification-method.md#145-dft-and-production-testing) covers scan, MBIST, ATPG, fault classification, results after conversion for the ATE, and interference between test modes and functional behavior.
- [Logic implementation, physical design, and manufacturability](spec-to-verification-method.md#146-logic-implementation-physical-design-and-manufacturability) covers the final netlist, DRC/LVS, power, reliability, and manufacturing data.
- [AMS, I/O, and packaging](spec-to-verification-method.md#147-analog-mixed-signal-io-and-package-verification) covers model validity, PVT, analog boundaries, and implementation and board conditions.
- [Silicon and system evaluation](spec-to-verification-method.md#149-software-and-system-integration-and-post-silicon-validation) covers devices, lots, voltage, temperature, frequency, correlation with pre-silicon results, errata, and regression.

Distinguish analysis required before tape-out from measurements made after silicon is available. A planned measurement remains open until completed and assessed.

## 13. Additional tests for a small IP block

The following example adds separate requirements and plans to the existing 12 interrupt cross targets and 16 functional targets. Use this plan as a starting point for a product specification. It requires adaptation before use with the target RTL. Derive reset values, cancellation rules, acceptance conditions, and other expected results from the product specification.

For the teaching IRQ, the [IRQ and CDC examples](../../examples/local-irq-cdc/README.md) implements and runs in-service reset and recovery, a CDC delay model, and X injection. A separate [APB register verification example](../../examples/local-apb/README.md) implements wait states, reads and writes, error responses, and W1C. The product-wide CSR bus permission and performance tests proposed below are outside the implemented examples.

| Proposed test | Stimulus and conditions | Observations and verdict |
| --- | --- | --- |
| IRQ-RESET-RECOVERY-EXAMPLE | Assert and release reset with PEND set, while the IRQ is masked, and near event acceptance | Specified reset or retained values, the first event and notification after release, and any reappearance of an old notification |
| IRQ-BUS-STALL-EXAMPLE | Insert waits on CSR access and make an incoming event coincide with W1C | Distinguish a presented request from one actually accepted. Check update priority, response, and side effects relative to acceptance |
| IRQ-ACCESS-DENY-EXAMPLE | Apply the same CSR operation in an authorized and a prohibited state | Check the update for the authorized case and the response and absence of side effects for the prohibited case. If there is no permission mechanism, record the rationale for marking the item inapplicable |
| IRQ-LOAD-PROGRESS-EXAMPLE | Sustain events and CSR accesses at the legal maximum rate, then remove the load | Check guaranteed recording, notification and access latency, and recovery under the specification. Require a sticky bit to retain an event count only if the specification says so |

For each test, document configuration, initialization, acceptance and completion, checker, observation targets, and termination conditions. Relate these to [Cross coverage between features](feature-interaction-verification.md). Where low-power states or asynchronous boundaries exist, add combinations with state transitions, stops, and releases.

## 14. Records and closure criteria

Trace each domain's applicability decision through requirements, tests or analysis, checkers, observation targets, run evidence, and outstanding issues. Record unverified items in the [Verification scope template](../templates/verification-scope.md) and consolidate them in the [Sign-off record](../templates/signoff-record.md).

Closure requires agreement on mandatory configurations and applicable domains, results from the required tests and analyses, comparisons and verdicts, and review of gaps, exclusions, and residual risks. Keep unimplemented, unexecuted, and inconclusive items in their actual states. Reassess the list and its dependent evidence when features, configurations, connections, power or reset behavior, fault models, or software change.

## 15. Primary sources

- [OpenTitan verification methodology](https://opentitan.org/book/doc/contributing/dv/methodology/index.html) and the [Sign-off checklist](https://opentitan.org/book/doc/project_governance/checklist/index.html) illustrate how to connect static checks, planning, X propagation, code coverage, and reviews at successive stages. Their project-specific targets are examples. This method does not prescribe those values.
- Consult [Verilator lint modes](https://verilator.org/guide/latest/verilating.html) and the [Coverage documentation](https://verilator.org/guide/latest/simulating.html#coverage-analysis) for the supported checks and measurements.
- [Accellera CDC/RDC integration resources](https://www.accellera.org/downloads/standards/clock-domain-crossing) describes how to carry analysis information from IP to SoC integration.
- [Siemens overview of CDC-FX metastability-effects modeling](https://resources.sw.siemens.com/en-US/white-paper-questa-cdc-fx-metastability-effects-delay-modeling/) and the [Introduction by the authors](https://verificationacademy.com/topics/clock-domain-crossing/questa-cdc-fx-metastability-effects-delay-modeling/) describe how dynamic verification handles nondeterministic synchronization delays.
- The [semify Dynamic CDC model](https://github.com/semify-eda/dynamic_cdc) is a public implementation that models capture uncertainty and changes in synchronization latency. The repository does not incorporate or reproduce its code, and the implementation was not run here.
- [Accellera overview of IEEE 1801-2024](https://accellera.org/resources/videos/introduction-of-ieee-1801-2024-upf-4-0) discusses power-intent and retention modeling and verification.
- The [OpenTitan Security Countermeasure Verification Framework](https://opentitan.org/book/doc/contributing/dv/sec_cm_dv_framework/index.html) illustrates fault injection into countermeasure primitives and verification of their responses.

The domain classification, test selection, closure criteria, and proposed interrupt tests are procedures developed for this repository.

The [MBIST example](../../examples/local-mbist/README.md) checks the March C− operation sequence, notification, and failure location for a small bit-cell array with digital fault models. Results for production SRAM, manufacturing tests, and overall fault coverage require separate evidence. The [64-bit counter](../../examples/local-counter-snapshot/README.md) checks split accesses on a 32-bit bus and carry propagation.
