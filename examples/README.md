# Verification examples

[日本語](README.ja.md)

The tables summarize each design and verification approach, including scope, main checks, and required tools. Each example's README gives its run instructions, acceptance criteria, and evidence.

See [Verification workflow](../README.md#the-verification-workflow) for the verification methodology and [Handbook home](../README.md#setup-and-execution) for common setup and run instructions.

See [Glossary](../docs/glossary.md) for definitions and [FAQ](../docs/faq.md) for questions about tool setup, lint verdicts, failure analysis, AI proposals, UVM reuse at subsystem level, and accepting results. Count examples, configurations, parent verdicts, child JUnit cases, and requirements separately.

- [Buses, registers, and addressing](#buses-registers-and-addressing)
- [FIFOs, communications, and arbitration](#fifos-communications-and-arbitration)
- [Interrupts, timers, and peripheral integration](#interrupts-timers-and-peripheral-integration)
- [DMA, memory, and ordering](#dma-memory-and-ordering)
- [CDC, clocks, resets, and low power](#cdc-clocks-resets-and-low-power)
- [Arithmetic, fault injection, protection, performance, and DFT](#arithmetic-fault-injection-protection-performance-and-dft)
- [FPGA implementation and board verification (dedicated CI)](#fpga-implementation-and-board-verification-dedicated-ci)
- [AI accelerator circuits](#ai-accelerator-circuits)
- [Networking and packet processing](#networking-and-packet-processing)
- [Aerospace and high-reliability systems](#aerospace-and-high-reliability-systems)
- [Robotics and motion control](#robotics-and-motion-control)
- [Automotive systems](#automotive-systems)
- [Analog/digital co-simulation](#analogdigital-co-simulation)
- [Image processing](#image-processing)
- [Processors](#processors)
- [Static timing analysis](#static-timing-analysis)
- [Formal verification, equivalence, and counterexample replay](#formal-verification-equivalence-and-counterexample-replay)
- [SVA, UVM, specification-driven generation, software integration, and verification efficiency](#sva-uvm-specification-driven-generation-software-integration-and-verification-efficiency)
- [Shared utilities and aggregate runners](#shared-utilities-and-aggregate-runners)
- [External open-source DV environments (reference examples)](#external-open-source-dv-environments-reference-examples)

The main tools column lists requirements in addition to Python. Icarus means Icarus Verilog. Formal uses Yosys, SymbiYosys (SBY), and Z3. UVM uses Verilator, a C++20 environment, and external Accellera UVM. Building and running examples with Verilator also requires a C++ compiler and make. Lint-only examples do not require those build tools. See each procedure for versions, additional packages, and setup.

<a id="バスレジスタアドレス"></a>

## Buses, registers, and addressing

[Bus protocol verification guide](../docs/method/bus-protocol-verification.md) summarizes protocol-independent checks and identifies the features each example covers and excludes.

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [APB registers](local-apb/README.md) | Reads and writes, wait states, errors, and W1C versus a simultaneous event | Icarus |
| [AHB-Lite](local-ahb/README.md) | Address/data pipelining, byte lanes, two-cycle ERROR responses, and random transfers | Icarus |
| [AXI4-Lite](local-axi/README.md) | Independent AW/W acceptance, WSTRB, response stability, read/write conflicts, and random transfers | Icarus |
| [AXI4 bursts and IDs](local-axi4/README.md) | INCR bursts, multiple outstanding transfers, IDs, RLAST, and the 4 KiB boundary | Icarus |
| [Additional AXI4 burst modes, narrow transfers, and exclusive access](local-axi4-full/README.md) | WRAP and FIXED, byte lanes for narrow transfers and unaligned starting addresses, exclusive access, 256 beats, and the 4 KiB boundary. Checks each beat's address and lanes against an independently implemented model | Icarus |
| [AHB / AXI-Lite → APB](local-bus-bridge/README.md) | Response conversion, connection to registers and a timer, IRQ, and reset | Icarus |
| [Wishbone-to-APB bridge](local-wishbone-apb/README.md) | Wishbone Classic slave interface to APB master interface. Waits, errors, byte enables, and a master that abandons a transfer. A model that explicitly enumerates the timing and a protocol monitor independent of expected results | Icarus |
| [AXI4-Lite width conversion](local-width-converter/README.md) | 64 to 32 bits, partial writes, response aggregation, and mid-transfer reset | Icarus |
| [Address map](local-address-map/README.md) | Decoding RAM, timer, and GPIO addresses, aliases, unmapped accesses, byte strobes, and IRQ aggregation | Icarus |
| [AHB and AXI verification techniques](local-bus-validation/README.md) | Protocol checkers, SVA, crosses, X and reset, performance, lint, and code coverage | Icarus＋Verilator |
| [VCI and SoCLib CABA RAM](local-vci-soclib/README.md) | 32- and 64-bit configurations, partial writes, packets, holding signals during stalls, IDs, errors, mid-transfer reset, and reproducing the upstream bug | C++17＋SystemC 2.3.4 |
| [JTAG → APB](local-jtag-apb/README.md) | Uses the exercise TAP scan to initiate APB SETUP and ACCESS, then reads the latched wait and error status and its clearing on the next scan. Includes IDCODE and BYPASS with a teaching-specific instruction map | Icarus |

<a id="fifo通信仲裁"></a>

## FIFOs, communications, and arbitration

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [Randomized synchronous FIFO verification](local-fifo/README.md) | Reference queue, empty/full, simultaneous requests, data ordering, and configurable depth and width | Icarus |
| [Randomized ready/valid verification](local-stream/README.md) | Backpressure, holding valid and data stable, loss, duplication, ordering, and draining | Icarus |
| [Round-robin arbiter](local-arbiter/README.md) | Mutual exclusion, holding the selected request during a stall, acceptance order, and conditional fairness | Icarus |
| [Randomized UART verification](local-uart/README.md) | 8N1/8E1/8O1, independent transmit and receive checks, errors, false starts, and reset recovery | Icarus |
| [Randomized SPI verification](local-spi/README.md) | All four CPOL/CPHA modes, independent transmit and receive timing, and start requests while busy | Icarus |
| [Randomized I²C verification](local-i2c/README.md) | ACK/NACK, repeated START, clock stretching, and mid-transfer reset | Icarus |
| [I²S transmitter and receiver](local-i2s-audio/README.md) | Word select and the one-bit delay, left and right channels, word and slot lengths, external-clock sampling, and unequal slot lengths. Checks against a bitstream model | Icarus |
| [AXI4-Stream](local-axis/README.md) | Packet boundaries, TKEEP and TLAST, data order, and discarding incomplete packets | Icarus |
| [Packet switch](local-packet-switch/README.md) | 2×2 routing and packet-level arbitration, ownership from initial presentation, input gaps and output stalls, and release at the end of a packet | Icarus |
| [Token bucket rate limiter](local-rate-limiter/README.md) | An unbounded proof checks the derived transfer bound for every starting time and interval length. A simulation independently counts transfers in every interval. An upper bound alone misses a limiter that passes too little traffic | Icarus and formal verification |
| [Link with CRC, acknowledgments, and retransmission](local-retry-link/README.md) | Lost or corrupted frames and ACKs, retransmission and duplicate suppression, uncertain delivery at the retry limit, stalls, and reset at both endpoints | Icarus |
| [CAN 2.0A controller](local-can/README.md) | Three nodes with clocks at different frequencies. Bit stuffing, CRC-15, ACK, arbitration and retransmission, five error types and error frames, error counters and error-passive/bus-off states, and resynchronization | Icarus |
| [CAN FD transmit bitstream](local-canfd/README.md) | Classical CAN and CAN FD, DLC and payload length, CRC-15/17/21, dynamic and fixed stuffing and stuff count, rate switching with BRS, and reset during transmission | Icarus |
| [LIN responder node](local-lin/README.md) | Break detection at the 11-bit threshold, synchronization, protected ID parity, classic and enhanced checksums, response space, interbyte gaps, releasing the bus on a bit error, and resuming reception after an error | Icarus |
| [USB full-speed line coding](local-usb-linecode/README.md) | NRZI, bit stuffing after six consecutive ones, CRC5 and CRC16, EOP, PID complement checks, and separate receive error verdicts | Icarus |
| [8b/10b encoding](local-linecode-8b10b/README.md) | Exhaustive checks for all characters at both running disparities and all 1,024 codewords, run length, comma detection and word alignment, code violations, and disparity violations. Proofs of decode(encode(x)) = x and the reverse property | Icarus and formal verification |
| [Scrambler and PRBS](local-scrambler-prbs/README.md) | PRBS generator, a checker that acquires synchronization without a supplied seed, and a self-synchronizing scrambler. Lock acquisition and reacquisition, error counts and multiplication, all-zero lockup, and equivalence proofs for serial and parallel implementations | Icarus and formal verification |
| [Credit-based flow control](local-credit-link/README.md) | Acceptance, transmission, credit returns, holding state, and reset for two virtual channels | Icarus |

<a id="割り込みタイマー周辺機能の結合"></a>

## Interrupts, timers, and peripheral integration

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [Interrupts, CDC, and continuous regression](local-irq-cdc/README.md) | Event retention, W1C, reset, a CDC delay model, and requirement and coverage verdicts | Icarus |
| [Structural CDC/RDC analysis](local-cdc-structural/README.md) | Enumerates crossings from a Yosys netlist and classifies missing synchronizers, multibit crossings, reconvergence, and reset release | YoWASP Yosys |
| [APB and interrupts](local-apb-irq/README.md) | Retaining events while masked, W1C with a recurring event, simultaneous mask updates, and cross coverage between functions | Icarus |
| [APB, UART, and interrupts](local-apb-uart/README.md) | Integration from register access through actual transmission, reception, error detection, and IRQ notification, including conflicts between simultaneous operations | Icarus |
| [Timer and watchdog](local-timer-watchdog/README.md) | One-shot, periodic, and stopped modes, kick or IRQ clear coincident with expiry, and simultaneous expiry | Icarus |
| [APB, timer, and watchdog](local-apb-timer/README.md) | Bus completion coincident with expiry, kick, or clear, IRQ masking, and reset requests | Icarus |
| [Interrupt priorities](local-priority-irq/README.md) | Priority and ties, claim/complete, and conflicts with events | Icarus |
| [64-bit counter](local-counter-snapshot/README.md) | Coherent reads over 32-bit APB, snapshots, carry propagation, and atomic application of staged values | Icarus |
| [PLIC-style interrupt controller](local-plic/README.md) | Priority strictly above threshold, ties, claim and completion, retrigger in the same cycle as claim, and invalid completion | Icarus |
| [mtime and mtimecmp (CLINT-compatible address map)](local-clint/README.md) | 64-bit reads and writes over 32-bit APB, carry, unsigned comparison including equality, torn reads and retry, two- and three-write sequences for mtimecmp, and wrap at 2^64 | Icarus |
| [RTC](local-rtc/README.md) | Seconds and subsecond counters, alarm versus W1C, slew correction without moving time backward, and capture through a two-stage synchronizer | Icarus |
| [Hardware semaphore](local-hw-semaphore/README.md) | Competing acquire and release operations, an 8-bit saturating counting fence, and the interrupt acceptance window and limit | Icarus |

<a id="dmaメモリ順序制御"></a>

## DMA, memory, and ordering

[Memory verification procedure](../docs/method/memory-verification.md) distinguishes functional verification from manufacturing fault tests for RAM, ECC, MBIST, caches, DRAM, and FIFOs. The [DRAM controller verification guide](../docs/method/dram-verification.md) covers DRAM controllers and memory subsystems with a PHY and start-up software.

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [Single-port, 1R1W, and true dual-port RAM](local-ram-ports/README.md) | 32 and 64 bits, word and byte addressing, byte enables, range and alignment, synchronous reads, three read/write collision modes, rejection of simultaneous writes, and detection of 12 mutants | Icarus |
| [Memory repair](local-memory-repair/README.md) | Spare row and column allocation, unrepairable faults, fuse reload, and retest after repair | Icarus＋Python |
| [Unaligned accesses and endianness](local-unaligned-memory/README.md) | 32 and 64 bits, both byte orders, splitting at word boundaries, byte enables, the portion committed when the second access fails, and mid-transfer reset | Icarus＋Python |
| [Partial writes in ECC RAM](local-ecc-rmw/README.md) | Word-level ECC and byte enables, read-modify-write after correction, conflicts with the next request or scrubbing, and preservation on uncorrectable errors | Icarus＋Python |
| [DMA with APB, AXI4, and interrupts](local-dma/README.md) | From configuration to copy and completion notification, including boundary splits, aborts, and errors | Icarus |
| [Multiple-master interconnect](local-interconnect/README.md) | Response routing, IDs, arbitration, and contention in a 2×2 AXI4 interconnect | Icarus |
| [Conflicting accesses to the same region](local-memory-order/README.md) | Checks competing reads and writes and simultaneous writes from multiple masters against the times at which writes commit and reads sample data | Icarus |
| [Ring descriptor DMA](local-descriptor-dma/README.md) | Integration with existing DMA, ring wraparound, descriptor fetch errors, abort, and IRQ | Icarus |
| [DMA ring ownership](local-dma-ownership/README.md) | Publication, execution, completion handoff, reclamation, adding work while active, and reuse | Icarus |
| [Memory-to-stream and stream-to-memory DMA](local-stream-dma/README.md) | Valid bytes, packet ends, stalls, and the portion remaining after an error | Icarus |
| [DRAM command control](local-dram/README.md) | Row hits and conflicts, command spacing, write recovery, refresh, holding responses, and checking memory through actual commands | Icarus |
| [DRAM start-up, mode registers and bursts](local-dram-burst/README.md) | Start-up sequence, limits that depend on the bank group, lookahead over four requests, write masks, and a refresh that does not accumulate delay. Judges rules, data and progress instead of a command sequence, and finds an address map error that the data does not show | Icarus |
| [Linked-list buffer management](local-buffer-manager/README.md) | Multiple queues and a free list. Checks every clock that each buffer is free or belongs to exactly one queue, and proves that conservation rule without a depth bound for four buffers. Leaks, double frees, and broken links | Icarus and formal verification |
| [Small cache and DMA](local-cache-dma/README.md) | Write-back, partial writes, clean/invalidate operations, and data visibility | Icarus |
| [Store buffer and FENCE](local-store-buffer/README.md) | Store acceptance and visibility, forwarding from the latest local store, sets of litmus test outcomes, and outcomes forbidden by FENCE | Icarus＋Python |
| [Two-client cache coherence](local-cache-coherence/README.md) | Checks invalidation, dirty data transfer, and eviction in a simplified MSI design against a cacheless memory model | Icarus |
| [AXI4 response reordering](local-axi-reorder/README.md) | Reordering across IDs, ordering within an ID, and holding B and R responses | Icarus |
| [IOMMU-style address translation](local-iommu/README.md) | TLB hits and page walks, write-permission faults, invalidation after a table update taking priority over a same-edge refill, and holding requests during a walk | Icarus |
| [Serial flash controller](local-flash-ctrl/README.md) | Write enable, 1-to-0 programming, sector and chip erase, busy waits and timeouts, and XIP reads. Opcode assignments are specific to the exercise | Icarus |
| [Store-buffering litmus test and fences](local-rvwmo-litmus/README.md) | A k-induction proof that a fence equivalent to `fence w,r` forbids both harts from reading zero with store buffers, and a reachability check for that outcome without a fence | Icarus and formal verification |

<a id="cdcクロックリセット低電力"></a>

## CDC, clocks, resets, and low power

[Low-power design verification procedure](../docs/method/low-power-verification.md) covers power domains, isolation, retention, and clock gating and identifies what cannot be checked without executing UPF.

See [Verifying asynchronous crossings](../docs/method/asynchronous-verification.md) for the full set of verification concerns in this area. The guide distinguishes [Reconvergence](../docs/method/asynchronous-verification.md#reconvergence), [Asynchronous FIFO](../docs/method/asynchronous-verification.md#async-fifo), multibit and pulse transfers, RDC, static analysis, delay injection, and physical evaluation, and maps them to the checks the examples perform.

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [IRQ and CDC reconvergence](local-irq-cdc/README.md) | Nine relative delay combinations for two paths at both polarities, early acceptance, loss and duplication at reconvergence, reset during operation, and X detection | Icarus |
| [Asynchronous FIFO](local-async-fifo/README.md) | Clock ratios, phase, jitter, synchronizer stages, a reference queue, and flags that account for synchronization latency | Icarus |
| [Asynchronous FIFO with synchronous RAM](local-sync-ram-fifo/README.md) | One- or two-stage reads, reservations for prefetch and holding outputs stable, releasing space after consumption, widths of 1/8/32, coincident edges, and coordinated reset | Icarus |
| [Asynchronous APB bridge](local-cdc-bridge/README.md) | Request and response FIFOs connected to APB, with a full flush when either side resets | Icarus |
| [CDC handshake](local-cdc-handshake/README.md) | Four-phase request/acknowledge for multibit transfers, pulse synchronization, and asynchronous assertion with synchronous reset release | Icarus |
| [Clock stoppage and reset](local-clock-reset/README.md) | Draining pending work, stopping and resuming, reset while stopped, and synchronized release | Icarus |
| [Clock gating, clock switching, and odd-ratio division](local-clock-gating/README.md) | Uses actual edge timestamps to detect short pulses and extra edges and to check duty cycle for odd clock divisors | Icarus＋Python |
| [Glitch-free clock switching and divider updates](local-clock-switch/README.md) | Checks freeze windows, switching while both clocks are low, accepting updates only while idle, and applying the divisor in a safe window against the exact number of consumed edges | Icarus |
| [PLL lock wait, clock stop detection, and recovery](local-pll-recovery/README.md) | Monitoring from an independent always-on clock, short lock pulses, loss of lock, clock stoppage, and reset release through two synchronizer stages | Icarus |
| [PLL output period, pulse width, and jitter](local-pll-clock-quality/README.md) | Measured edge times, minimum high and low pulse widths, period error, TIE, cycle-to-cycle period differences, and detecting anomalies while locked | Icarus |
| [Low-power control](local-power/README.md) | Behavioral RTL model for draining, isolation, state retention, and recovery, excluding UPF execution | Icarus |
| [Multiple power domain verification](local-power-domains/README.md) | X injection and isolation checkers generated from a power intent table, retention, and recovery order | Icarus＋Python |
| [Estimate power from switching activity](local-power-estimate/README.md) | Uses VCD activity to compare clock enables with clock gating | Icarus＋OpenSTA |
| [Subsystem-level UVM with multiple clocks and separate resets](local-uvm-multiclock/README.md) | One-sided resets, release order, timestamp-ordered observation, cancellation, stale responses, recovery, and three clock configurations | UVM |

<a id="演算故障注入保護性能dft"></a>

## Arithmetic, fault injection, protection, performance, and DFT

See [Arithmetic datapath verification guide](../docs/method/arithmetic-datapath-verification.md) for arithmetic checkers and input selection, and [Security verification guide](../docs/method/security-verification.md) for protection and lifecycle checks.

[Scan, ATPG, MBIST, LBIST, and JTAG verification procedures](../docs/method/dft-verification.md) compares fault models, test modes, observation, recovery, and additional checks needed for a product.

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [C++ reference model and FIR](local-cpp-reference/README.md) | Three-tap FIR, 8/12 bits, rounding and saturation, input acceptance, output presentation time, stalls and reset, and fault injection into the reference model | Verilator＋C++17 |
| [Fixed-point DSP](local-dsp/README.md) | Sign, rounding, upper and lower limits, saturation, and history in a two-tap FIR | Icarus |
| [Pipelined multiplier](local-mul-pipe/README.md) | Partitioning partial products across stages, valid-bit latency, gaps and back-to-back inputs, comparison with product history, and a k-induction proof that each output equals the product from STAGES cycles earlier | Icarus and formal verification |
| [CORDIC](local-cordic/README.md) | Rotation and vectoring modes. Two checks cover bit-exact agreement with an integer model and error tolerance within a derived bound. Exhaustive 16-bit angles, residual at each iteration, gain compensation, and quadrant folding | Icarus |
| [CIC decimator](local-cic-decimator/README.md) | An exact moving-sum integer model checks bit growth, wraparound in intermediate stages, and decimation phase. How the effects differ when a mutant removes one bit of width | Icarus |
| [IIR filter (biquad)](local-iir-biquad/README.md) | Coefficient quantization, oscillation from saturation and wraparound, and limit cycles under different rounding rules. Checks bit-exact results separately from a frequency-response tolerance with a mathematically derived bound | Icarus |
| [Error correction and error rate](local-fec-ber/README.md) | Convolutional coding and Viterbi decoding. Checks bit-exact results and uses an acceptance interval for the error rate in noise. Specifies the trial unit, number of trials, and false-rejection probability. First example in this collection with a statistical verdict | Icarus |
| [Fixed-point FFT](local-fft/README.md) | Sequential 16-point and 64-point implementations. Bit-exact comparison with a recursive integer model, error tolerance with a derived upper bound, and a cross-check using Parseval's relation. Saturation, bit reversal, and scaling by stage | Icarus |
| [ECC fault injection](local-ecc/README.md) | Exhaustive SECDED checks for zero, one, and two bit errors, correction and detection, and diagnostics outside the guaranteed range | Icarus |
| [ECC memory](local-ecc-memory/README.md) | Read repair, scrubbing, and conflicts with normal writes | Icarus |
| [SHA-256](local-sha256/README.md) | Padding for messages up to 119 bytes, one- and two-block chaining, iterative computation, comparison against hashlib, and holding the result | Icarus |
| [Packet CRC](local-packet-crc/README.md) | Checks generation and received values against independent polynomial division and known vectors | Icarus |
| [MBIST and March C−](local-mbist/README.md) | Bit-cell fault models, 10N operations, first failing location, and restart | Icarus |
| [JTAG TAP and boundary scan](local-jtag-tap/README.md) | 16 states, IR and DR, IDCODE, BYPASS, SAMPLE/PRELOAD, and EXTEST | Icarus |
| [Internal scan and ATPG](local-scan-atpg/README.md) | Load, capture, and unload, classification of 14 single stuck-at faults, and observation of the 13 detectable faults using generated patterns | Icarus＋Python |
| [Transition faults and at-speed capture](local-transition-fault/README.md) | Launch-on-capture pattern pairs, SDF delays, and differences in fault detection at speed and under slow capture | Icarus, YoWASP Yosys, and OpenSTA |
| [LBIST, PRPG, and MISR](local-lbist/README.md) | 16 or 32 patterns, eight output stuck-at faults, signature aliasing, start, abort, recovery, and output isolation | Icarus＋Python |
| [Synthesizable self-checking testbench](local-synth-testbench/README.md) | Implements LFSR stimulus, MISR signature, and pass/fail logic in RTL and checks both the RTL and Yosys netlist. Differences between observing only the verdict and observing all responses, plus signature aliasing | Icarus＋Yosys |
| [On-chip trace buffer](local-trace-buffer/README.md) | Trigger, pre- and post-trigger windows, ring buffer, and readout. Converts a field trace into a fixed regression by reconstructing inputs from a point with known state | Icarus |
| [Access control](local-access-control/README.md) | PPROT, configuration locking, error responses to prohibited accesses, and preserving state on rejected accesses | Icarus |
| [Security lifecycle](local-secure-lifecycle/README.md) | Secure attributes, locking, debug key attempt limits, and key erasure on tamper | Icarus |
| [Fault-tolerant state machines](local-fsm-hardening/README.md) | State codes with a Hamming distance of at least three and a counter with a complemented copy. Exhaustive simulation and proof check that any single-bit flip in any state enters ERROR without granting privileges. The example compares counterexamples for binary state encoding and flips of two or more bits. | Icarus and formal verification |
| [Trace key information flow](local-secret-flow/README.md) | Two instances differing only in their keys prove the policy table's required key independence for scan, debug readback, error records, and outputs after erasure. An internal check detects residual data that is invisible at production outputs | Icarus and formal verification |
| [One-time programmable memory (OTP)](local-otp-fuse/README.md) | Majority voting across three copies, lock rows, loss of power during programming, stuck-at faults, and loading lifecycle state. A cell model checks the programming rules | Icarus |
| [Entropy source health tests](local-trng-health/README.md) | Repetition count and adaptive proportion tests, startup testing, output inhibition, and restart. Checks the number of alarms from a healthy noise source against an acceptance interval derived from the designed false-alarm probability | Icarus |
| [AES-128 encryption core](local-aes/README.md) | FIPS 197 examples, an independently implemented model, cycle-by-cycle comparison against a schedule independent of key and data, and two-instance proofs of timing and erasure | Icarus and formal verification |
| [Secure boot](local-secure-boot/README.md) | SoC whose ROM verifies an image's magic, length, version, and SHA-256 before transferring execution. Hardware checks gate execution and access to keys, lifecycle state, and debug, including tests with faulty ROM behavior | Icarus |
| [Lockstep monitoring](local-lockstep-monitor/README.md) | Comparison of two small compute cores, fault injection, safe state, resynchronization on recovery, and illegal instructions | Icarus |
| [Fault injection campaign](local-fault-campaign/README.md) | Fault list extracted from lockstep monitor RTL, registry of structural exclusions, injection into RTL and model with four outcome classes, and detection rates with explicit denominators and exact intervals. The results do not claim an ISO 26262 metric | Icarus＋Yosys |
| [Performance monitor](local-performance-monitor/README.md) | Outstanding count, maximum latency, completions and elapsed cycles in the measurement window, and invalid responses | Icarus |
| [Timeout recovery](local-recovery/README.md) | Discarding stale responses, deadline versus response conflicts, tag exhaustion, and reset including the downstream circuit | Icarus |

<a id="fpgaの実装実機検証専用ci"></a>

## FPGA implementation and board verification (dedicated CI)

[FPGA verification workflow](../docs/method/fpga-verification.md) links functional RTL checks to target resources, constraints, place and route, bitstream generation, and board evaluation. Board-specific [FPGA CI](../.github/workflows/fpga.yml) automatically checks the path from RTL to bitstream. Programming a physical board is manual. These results are counted separately from registrations and completed runs for common regression and lint.

| Example | Verification scope | Main tools |
| --- | --- | --- |
| [Self-checking ALU on iCEBreaker](manual-fpga-icebreaker/README.md) | Reset synchronization, LED verdict, correct and mutated designs, FPGA synthesis netlist, 12 MHz constraint, place and route, and board evaluation | Icarus, Yosys, nextpnr-ice40, and IceStorm, with optional hardware |

<a id="ai用回路"></a>

## AI accelerator circuits

These circuits are building blocks of an inference accelerator. Each example focuses on one common source of inference errors, such as alignment, rounding rules, approximation error, image edges, or correct selection. See also [Run examples together](local-ai-regression/README.md).

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [INT8 systolic array](local-systolic-array/README.md) | Skewing and realigning inputs, a global stall, conflicts between weight updates and in-flight data, and accumulation beyond 16 bits | Icarus |
| [INT32-to-INT8 requantization](local-requantize/README.md) | Two-stage rounding derived from the source specification, ties for all 32 shifts, limits, configuration sampling time, and use of empty pipeline stages | Icarus |
| [Piecewise-linear activation function](local-activation/README.md) | Error-bound checking, all 4,096 inputs, and a diagnostic for mutants missed by a loose bound | Icarus |
| [Convolution line buffer](local-conv-window/README.md) | Edges and corners of a 3×3 window, stride, end-of-frame draining, back-to-back frames, and an equivalent mutant | Icarus |
| [Top-K selection](local-topk/README.md) | Formal proof that the sorting network returns the stable top K for every input | Formal tools and Icarus |
| [GEMM and quantization for FP16, MXFP8, and MXFP4](local-mxfp4/README.md) | Importing the design specification and RTL, extending precision, bit-exact checks using rational arithmetic, RNE, FTZ, NaN, GEMM completion timing, FIFO, near/far paths, and gradual underflow | Verilator＋Z3 |

<a id="ネットワークパケット処理"></a>

## Networking and packet processing

[Verification procedure](../docs/method/network-verification.md) distinguishes headers by layer, frame boundaries, where traffic can stall, drops, ownership, and completion notification. Check the applicable protocols and scope separately for Ethernet on the wire and on-chip packet links.

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [Ethernet FCS, ARP, and IPv4/UDP echo IP](local-network-echo/README.md) | RX without backpressure, two-frame queue, dropping whole frames on overflow or oversize, FCS, lengths and checksums, and TX stalls | Icarus |
| [CPU-based network SoC](local-network-soc/README.md) | ROM boot, CPU generation of replies, checksums and FCS, shared RAM, AHB-Lite/APB/AXI4 DMA, ownership and IRQ, errors and restart | Icarus |
| [Packet switch](local-packet-switch/README.md) | Packet-level routing, ownership, arbitration, and release | Icarus |
| [Credit-based link](local-credit-link/README.md) | Virtual channels, permission to transmit, credit return, stalls, and recovery | Icarus |
| [2×2 mesh NoC](local-noc-mesh/README.md) | XY routing (east and north), input FIFO depth 1 or 2, egress stalls and stability, round-robin arbitration, exactly-once delivery of accepted packets, and the drain deadline | Icarus |
| [Link with CRC, acknowledgments, and retransmission](local-retry-link/README.md) | Exercise-specific retransmission and duplicate suppression, loss, corruption, and retry limits | Icarus |
| [Packet CRC](local-packet-crc/README.md) | Independent CRC-8 model and known vectors. Ethernet FCS uses a different CRC-32 | Icarus |
| [AXI4-Stream](local-axis/README.md) / [Stream DMA](local-stream-dma/README.md) | Packet ends, valid bytes, stalls, and transfers to and from memory | Icarus |

<a id="航空宇宙高信頼システム"></a>

## Aerospace and high-reliability systems

Use [Verification procedure](../docs/method/aerospace-verification.md) to specify the fault model, detection, correction, containment, recovery, and side effects on normal operation. The guide distinguishes aviation development assurance from space engineering and product assurance. Results from these RTL exercises are separate from hardware evaluation or certification evidence.

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [TMR control register](local-tmr/README.md) | Conventional register, voting alone, and automatic repair, comparing SEU and persistent stuck-at faults across every replica and bit position, including the limits of a wrong majority | Icarus |
| [FDIR subsystem](local-fdir/README.md) | Integration of a TMR-protected limit, SECDED RAM, and watchdog, command cancellation, output inhibition, OR aggregation of causes, and recovery after maintenance repair and a full scan | Icarus |
| [ECC fault injection](local-ecc/README.md) / [ECC memory](local-ecc-memory/README.md) | SECDED correction, detection, cases outside the guarantee, and conflicts with scrubbing | Icarus |
| [Lockstep monitoring](local-lockstep-monitor/README.md) | Comparison, containment, and resynchronization | Icarus |
| [Timer and watchdog](local-timer-watchdog/README.md) | Deadlines, kick, notification, and reset request | Icarus |

<a id="ロボティクスモーション制御"></a>

## Robotics and motion control

[Verification procedure](../docs/method/robotics-verification.md) distinguishes when sensors are sampled, control is computed, outputs take effect, the plant responds, and fault handling stops the system. This area links fixed-point DSP, image processing, communication, and monitoring to timing in a closed loop.

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [PWM and quadrature encoder](local-motion-io/README.md) | Complementary outputs, dead time, atomic updates on period boundaries, Gray decoding, filtering, invalid transitions, and position wraparound | Icarus |
| [Single-axis closed-loop control](local-motion-control/README.md) | Fixed-point PI, anti-windup, a simplified plant driven by the actual PWM, tracking, reversal, load changes, deadlines, stopping, and restarting | Icarus |
| [C++ reference model and FIR](local-cpp-reference/README.md) | Three-tap FIR, 8/12 bits, rounding and saturation, input acceptance, output presentation time, stalls and reset, and fault injection into the reference model | Verilator＋C++17 |
| [Fixed-point DSP](local-dsp/README.md) | Sign, rounding, saturation, and history | Icarus |
| [SPI](local-spi/README.md) / [I²C](local-i2c/README.md) | Communication modes, responses, and errors for sensors and similar devices | Icarus |
| [Image processing](#image-processing) / [FDIR](local-fdir/README.md) | Extends to measurement processing, monitoring, cancellation, and recovery | Icarus |

<a id="オートモーティブ"></a>

## Automotive systems

[Verification procedure](../docs/method/automotive-verification.md) covers communication integrity, order, update deadlines, the CPU service window, command cancellation on faults, output inhibition, and recovery. The logic checks in these exercises do not establish conformance to an automotive bus or AUTOSAR profile.

Automotive designs need reliability throughout the operating environment and service life, as well as functional safety to limit hazards when faults occur. The guide opens with [Differences among reliability, quality, availability, and functional safety](../docs/method/automotive-verification.md#separate-reliability-quality-availability-and-functional-safety) and the roles of AEC-Q100 component qualification, ISO 16750 environmental evaluation, and RTL verification.

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [End-to-end communication protection](local-e2e-guard/README.md) | CRC-8/SAE-J1850, Data ID, sequence numbers, duplicates, gaps, wraparound, output stalls, and initialization | Icarus |
| [CAN FD transmission](local-canfd/README.md) / [LIN responder node](local-lin/README.md) | Data link layer of an automotive bus. CRC, bit stuffing, and BRS. Break, protected ID, checksum types, and bit errors | Icarus |
| [Small ECU](local-automotive-ecu/README.md) | Integrated communication protection RTL, windowed watchdog, command freshness and range, cancellation and output inhibition, and recovery with permission | Icarus |
| [Lockstep monitoring](local-lockstep-monitor/README.md) / [ECC memory](local-ecc-memory/README.md) | Mismatch containment, resynchronization, correction and detection, and scrubbing | Icarus |
| [Motion I/O](local-motion-io/README.md) / [Closed-loop control](local-motion-control/README.md) | Sensors, fixed-point arithmetic, PWM, stop, and restart | Icarus |
| [SPICE co-simulation](local-spice-cosim/README.md) | Timing, conversion, and response of a linear RC circuit solved with ngspice and controlled digitally | Verilator＋C++17＋ngspice |

<a id="アナログデジタル協調"></a>

## Analog/digital co-simulation

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [RC voltage control and SPICE](local-spice-cosim/README.md) | Linear RC circuit solved by ngspice in closed loop with RTL, ADC/DAC interfaces, time synchronization, analytical solution, and faults in circuit parameters, connections, and control | Verilator, C++17, and the ngspice shared library |
| [ADC sampling, quantization, and conversion completion](local-adc-conversion/README.md) | Every transition boundary for 8-bit output, sampling time, conversion latency, repeated requests, result retention, and reset | Icarus＋Python |
| [ADC triggering from center-aligned PWM](local-pwm-adc/README.md) | Triggers only at the compare point on the rising count, applies settings at the period boundary, and checks 0% and 100% duty, waits for ADC results, and overrun | Icarus＋Python |
| [PWM, the RC filter, and ADC sampling time](local-pwm-spice/README.md) | Charging and discharging under the same PWM, comparing ngspice against the analytical solution, sampling the ADC at different times, and checking voltages and output codes | Icarus＋Python＋ngspice |
| [Validating a real-number model of a SAR ADC](local-rnm-sar-adc/README.md) | SAR control RTL with real-number models of the capacitive DAC and comparator. Compares with exact calculations and ngspice to establish valid clock periods. Only ngspice reveals missing codes from capacitor mismatch and incomplete settling at fast clock rates | Icarus＋Python＋ngspice |
| [Closing a SAR ADC through a SPICE circuit with kirimasim-ams](local-ams-sar-adc/README.md) | The SAR control RTL closed through a kirimaspice circuit by a VPI bridge in one HDL run. Every code and threshold at a settled clock, the recorded voltages against closed forms, the codes predicted at a clock too fast to settle, and the same results bit for bit on kirimasim and Icarus | kirimasim / Icarus＋kirimasim-ams＋kirimaspice |
| [Automated pass/fail checks for SPICE regressions](local-spice-regression/README.md) | Checks an RC circuit, inverter, and ring oscillator using analytical values, recorded ranges, corner ordering, and an acceptance interval for fixed-seed Monte Carlo runs. Convergence failure, timeout, or a missing measurement fails the check | Python＋ngspice |
| [Relating Liberty timing to SPICE](local-liberty-vs-spice/README.md) | Measures clock-to-Q delay, setup, and hold for a transistor-level D flip-flop using binary search and shows how the Liberty tables depend on transition time and load | Python＋ngspice |
| [Supply ramp and power-on reset](local-por-sequence/README.md) | Solves supply ramps, brief dips, and power cycling with ngspice, then passes detector output events to RTL to check synchronized reset release and initialization order | Icarus＋Python＋ngspice |
| [I²C open-drain signaling and sampling time](local-i2c-open-drain/README.md) | Solves the pull-up and bus-capacitance rise in ngspice, passes threshold crossing times to RTL, and checks the sampling deadline boundary using the RC equation and actual runs | Icarus＋Python＋ngspice |
| [Delta-sigma modulator and CIC](local-sigma-delta/README.md) | Checks first- and second-order real-number models and CIC outputs bit for bit. SNR limits come from a prediction and the envelope of recorded results. Idle tones, overload, and insufficient filter stages | Icarus＋Python |

Run the three PLL, ADC, and PWM exercises together. Each case saves `wave.vcd` and its verdict.

```sh
python3 tools/run_regression.py --example local-pll-recovery --example local-adc-conversion --example local-pwm-adc --profile nightly --jobs 3 --out artifacts/pll-adc-pwm-nightly
```

<a id="画像処理"></a>

## Image processing

These examples progress from a standalone window generator with line memory, through pixel-processing IP, to an SoC operated by a CPU. [Image processing verification](../docs/method/image-processing-verification.md) covers coordinates, edges, saturation, stalls, frame boundaries, and the contracts for transfers and notifications. Generating convolution windows is also used in the AI hardware examples.

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [Convolution line buffer](local-conv-window/README.md) | Two lines of history, 3×3 windows, edges and corners, stride, and frame draining | Icarus |
| [Sobel IP with line memory](local-image-sobel/README.md) | Zero padding, signed arithmetic and saturation, comparison of every pixel, stalls, successive frames, and reset during processing | Icarus |
| [Sensor packet receiver](local-sensor-packet/README.md) | Custom format. Lane merging and deskew, header error correction, payload CRC, and frame and line order. Connects to the Sobel pipeline | Icarus |
| [Image pipeline with asynchronous FIFOs](local-video-async/README.md) | Four clocks for color keying, YCbCr-to-RGB conversion, alpha blending, and display. Checks every pixel and SOF/EOL, prefill, supply rate differences, underflow, and coordinated reset | Icarus |
| [Rational-ratio image scaling](local-image-scaler/README.md) | Checks center-aligned nearest-neighbor scaling bit for bit against a rational-arithmetic model. Exact boundaries, repeated and skipped samples, edges, size changes, and backpressure. Table of accumulated fixed-point phase error | Icarus |
| [Double buffering for images](local-video-double-buffer/README.md) | Render and display ownership of two RAM buffers, switching at the first pixel of a frame, repeating the previous frame, mid-frame reset, and comparison of the PPM image and all sync signals | Icarus＋Python |
| [CPU-based image-processing SoC](local-image-soc/README.md) | Boot from ROM, shared RAM, AHB-Lite/APB/AXI4, DMA, errors and restart, final B response and IRQ, and CPU result verification | Icarus |

<a id="プロセッサ"></a>

## Processors

[Processor verification workflow](../docs/method/processor-verification.md) covers comparison at retirement, hazard coverage, precise exceptions, and topics without a worked example.

These 23 examples cover RISC-V instructions and protection mechanisms, processor building blocks, interrupt sources, and software-driven SoCs. [Interrupt verification workflow](../docs/method/interrupt-verification.md) covers the entire interrupt path.

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [Instruction-by-instruction comparison of a RISC-V core and ISS](local-riscv-iss/README.md) | Compares retired instructions from a five-stage pipeline with an ISS one at a time, exercising forwarding, load-use hazards, branch flushes, and memory stalls together with fixed and random instruction sequences | Icarus |
| [CPU-based image-processing SoC](local-image-soc/README.md) | The CPU boots from ROM, configures image DMA, returns from an interrupt, and checks every pixel in RAM | Icarus |
| [CPU-based network SoC](local-network-soc/README.md) | After an RX interrupt, the CPU constructs ARP/UDP replies, checksums, and FCS, transmits through DMA, and returns buffer ownership | Icarus |
| [Branch predictor](local-branch-predictor/README.md) | Compares retirement streams against the ISS for no prediction, static prediction, and dynamic prediction. Checks performance counters, misprediction recovery, and performance defects that preserve functional results | Icarus |
| [Byte and halfword loads and stores](local-load-store/README.md) | Checks every access size and byte lane, sign and zero extension, subword store placement, and forwarding of loaded values against the ISS | Icarus |
| [Exceptions and interrupts](local-riscv-traps/README.md) | Compares precise exceptions for illegal instructions, ECALL, and misaligned loads and stores, external interrupt acceptance, MRET, and CSR reads and writes with an ISS, including predictor configurations | Icarus |
| [RISC-V PMP checks](local-riscv-pmp/README.md) | TOR, NA4, and NAPOT, coverage of the whole access by the highest-priority matching entry, M-mode, locking, and protection of the TOR lower bound in a reduced four-entry model | Icarus |
| [Sv32 page-table walk](local-sv32/README.md) | 34-bit PTE read and physical addresses, 4 KiB and 4 MiB pages, SUM/MXR and A/D, and distinguishing PTE access errors from page faults | Icarus |
| [TLB and Sv32 walker](local-tlb/README.md) | ASIDs, 4 KiB and 4 MiB tags and permissions, global translations, SFENCE.VMA after draining in-flight work, and invalidation of stale translations | Icarus |
| [RISC-V instruction decoder](local-riscv-decoder/README.md) | Uses the official riscv-opcodes tables to prove instruction legality for all 2^32 words, and checks the type, immediate, and register-use signals for every legal instruction | Formal tools and Icarus |
| [Formal retirement checks using an RVFI-style interface](local-riscv-formal/README.md) | Maps retirement signals to an RVFI-style interface and performs bounded checks of instruction results, memory accesses, register consistency, and PC continuity. Counterexamples for existing mutants and comparison with ISS-based checks | Formal verification |
| [Public riscv-tests programs](local-riscv-official-tests/README.md) | Fetches a pinned revision, verifies its hash, and runs 40 rv32ui programs on three core configurations and the local ISS. Checks program self-verdicts and retirement stream agreement and explains the two excluded programs | Icarus＋LLVM (`llvm-mc`) |
| [Privilege mode and PMP integration](local-riscv-priv/README.md) | Checks M/U modes, MPP and MPRV, PMP access faults, timer and software interrupts, vectored mtvec, nested interrupts, and WFI against the ISS | Icarus |
| [Debug halt, resume, and single-step](local-riscv-debug/README.md) | JTAG halt requests, resume and single-step, register reads and writes via abstract commands, dcsr and dpc, debug entry on EBREAK, and interactions with exceptions, interrupts, and branch flushes | Icarus |
| [LR/SC and AMO](local-riscv-atomic/README.md) | Two harts and shared memory. Reservation invalidation, preventing spurious SC success, AMO atomicity, and spinlock litmus outcomes checked against exhaustive exploration | Icarus |
| [Rename table, free list, and reorder buffer](local-rename-rob/README.md) | Inductive proof of physical register conservation with a four-entry ROB, recovery after flush and exception, stalling on exhaustion, and detection of leaks and double frees | Icarus and formal verification |
| [Floating-point adder](local-fp-adder/README.md) | Five rounding modes, exception flags, subnormals, and NaNs. Exhaustive inputs and formal checks for the 8-bit format, plus a rational model with boundary and random cases for binary32 | Icarus and formal verification |
| [Multicycle divider](local-divider/README.md) | Divide by zero, overflow, remainder sign, fast-path boundaries, and cancellation priority, with 32-bit simulation, proofs over every 4- and 8-bit input, auxiliary invariants, and induction depth | Icarus and formal verification |
| [Pipelined multiplier](local-mul-pipe/README.md) | An 8×8-bit product in two or three stages, valid/data alignment, and a k-induction proof | Icarus and formal verification |
| [mtime and mtimecmp](local-clint/README.md) | Machine timer interrupt source. Reading, writing, and updating 64-bit values over a 32-bit interface, and unsigned comparison | Icarus |
| [PLIC-style interrupt controller](local-plic/README.md) | External interrupt priorities, claim, and completion | Icarus |
| [Store-buffering litmus test and fences](local-rvwmo-litmus/README.md) | Proof that a fence forbids an outcome and a witness showing it is reachable without the fence | Icarus and formal verification |
| [IOMMU-style address translation](local-iommu/README.md) | DMA address translation, TLB invalidation, and permissions | Icarus |

<a id="静的タイミング解析"></a>

## Static timing analysis

[Gate-level and timing verification procedure](../docs/method/gate-level-and-timing-verification.md) explains the roles of lint, equivalence checking, gate-level simulation, and STA.

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [Static timing analysis with OpenSTA](local-sta/README.md) | Setup and hold analysis with illustrative Liberty and SDC, comparison with hand calculations, and detection of missing constraints and paths hidden by overly broad false paths | OpenSTA |
| [STA across modes and corners](local-sta-modes/README.md) | Four combinations of functional/scan mode and slow/fast corner, setup and hold, mode confusion, and missing constraints | OpenSTA |

<a id="フォーマル検証等価性反例再現"></a>

## Formal verification, equivalence, and counterexample replay

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [Fairness and eventual completion](local-liveness/README.md) | Progress without a deadline, liveness-to-safety conversion and unbounded PDR, and replay of a counterexample showing indefinite waiting | Pinned OSS CAD Suite |
| [Formal FIFO verification](local-fifo-formal/README.md) | Unbounded control proofs, bounded data checks, reachability, and detection of deliberately incorrect implementations and overly strong assumptions | Formal verification |
| [Formal AHB-Lite and AXI4-Lite verification](local-bus-formal/README.md) | Unbounded safety proofs, data BMC to depth 12, reachability, and mutant detection | Formal verification |
| [Formal AXI4 verification](local-axi4-formal/README.md) | Control proofs for a small memory configuration, data BMC under limited conditions, and reachability | Formal verification |
| [FIFO equivalence checking](local-equivalence/README.md) | Miter comparison before and after optimization, counterexamples for deliberately incorrect implementations, and assumption checks | Formal verification |
| [RTL-to-netlist equivalence](local-lec-netlist/README.md) | Comparison after synthesis, scan insertion, and ECO, functional-mode assumptions, and locating the faulty flip-flop | YoWASP Yosys |
| [Progress conditions and completion deadlines](local-progress/README.md) | Verifies a deadline under explicit assumptions about environmental progress and generates a counterexample when those conditions are removed | Formal verification |
| [Replaying formal counterexamples](local-formal-replay/README.md) | Converts a Yosys Witness to external inputs for simulation replay without forcing internal state | Formal tools and Icarus |
| [Constant-time comparison and information flow](local-constant-time/README.md) | Two runs with independent secrets must match on public signals and timing, with fixed latency and explicit disclosure of the comparison outcome | Formal tools and Icarus |
| [SoC connectivity](local-connectivity/README.md) | A checker generated from a connection table proves the top-level wiring with black-box blocks, including table completeness and widths, interrupt numbering, pin multiplexing, and debug signal isolation | Formal verification |
| [Assume-guarantee reasoning and compositional proofs](local-compositional-formal/README.md) | Contracts for the sender, receiver, and wiring, an independent proof of the integrated implementation, and checks for dependencies, missing proofs, versions, and cycles | Formal verification |
| [Checking data integrity by tracking a single item](local-formal-data-integrity/README.md) | Tracks one arbitrarily chosen item with a tag and position counter to prove conservation, ordering, and data integrity without a depth bound for FIFO, AXI4-Stream, and width conversion. Comparison with bounded checking and errors that tracking one item alone cannot detect | Formal verification |
| [Generating and proving register properties](local-register-formal/README.md) | Generates and proves properties from SystemRDL for RO, RW, W1C, reserved fields, reset values, and absence of address aliases. A handwritten expected-value table catches generator errors | SystemRDL and formal tools |
| [Prove values are defined after reset](local-reset-x-formal/README.md) | Compares two instances with arbitrary initial values to prove that reset determines the outputs and register values. Contrasts this with defects that simulation misses through X optimism | Icarus and formal verification |

<a id="svauvm仕様生成ソフトウェア連携検証効率"></a>

## SVA, UVM, specification-driven generation, software integration, and verification efficiency

See [Hardware/software integration verification guide](../docs/method/hw-sw-integration-verification.md) for the path from a register specification to driver and SoC verification.

| Verification example | Main checks | Main tools |
| --- | --- | --- |
| [Out-of-order UVM responses](local-uvm-outstanding/README.md) | Four outstanding requests, IDs and tokens, responses overtaking one another, reuse, reset cancellation, and an independent ledger | UVM |
| [UVM responder agent](local-uvm-reactive/README.md) | A sequence uses a memory model to respond to requests observed by the monitor. Callbacks inject delays, errors, missing responses, and violations, and a factory override substitutes an error-injecting item | UVM |
| [Built-in UVM register sequences](local-uvm-reg-sequences/README.md) | Reset values, bit bash, access checks, memory walk, exclusions and their rationale, and RAL coverage. Dedicated checks for side effects, aliases, and W1C defects that the built-in sequences miss | UVM |
| [UVM sequence layering](local-uvm-layering/README.md) | Translation from packets to bus transfers, lock and grab for interrupt handling, priorities, arbitration modes, and differences from a virtual sequence | UVM |
| [Automated mutation testing with MCY](local-auto-mutation/README.md) | Classifies the same automatically generated candidates using weak tests, strong tests, and unbounded equivalence checking | Icarus and pinned OSS CAD Suite |
| [SVA assertions and cover properties](local-sva/README.md) | Assert and cover, diagnosing antecedents that never hold, violation injection, and comparison with native coverage.dat | Verilator |
| [Reusable property patterns](local-sva-patterns/README.md) | Uses `bind` for hold, one-hot, bounded response, no duplication, data order, and multiclock properties. Three tests per property (pass, violation, and vacuous pass), agreement between direct assertions and auxiliary-register forms, and differences between Verilator and SBY | Verilator and formal tools |
| [SystemVerilog UVM and RAL](local-uvm/README.md) | APB agent and monitor, independent scoreboard, RAL, and register operations | UVM |
| [Migration to passive and active UVM](local-uvm-migration/README.md) | Configuration, factory, SVA reporting, replaying identical inputs through a sequence and driver, retaining 14 items and 20/21 targets, and added RAL checks | Icarus＋UVM |
| [Coordination among UVM agents](local-uvm-coordination/README.md) | APB configuration, GAIN, ready, order of monitor arrivals, simultaneous acceptance, hold and cancellation, 23 bins, and four SVA targets | UVM |
| [Reuse of child UVM environments and top-level RAL](local-uvm-hierarchy/README.md) | Shared driver, passive child environments, two remappable submaps, top-level virtual sequence, and independent readback | UVM |
| [Automatically matching verification items to results](local-plan-traceability/README.md) | Links the specification, six requirements, six items, and native SVA. Checks configuration and revision and rejects missing runs, missing results, and stale evidence | Verilator |
| [Reverification after a specification change](local-spec-change/README.md) | Compares r1 and r2 of APB plus interrupts with identical inputs, rejects old expected values, SVA, and evidence, and checks native SVA and line coverage | Icarus＋Verilator |
| [Reporting initial failures and retries](local-regression-report/README.md) | A real FIFO timeout, retry against the same plan, and reconciliation of the full history, final attempt, and unmet jobs | Icarus |
| [Verification closure trends](local-closure-trend/README.md) | Turns 11 fictional regression runs into trends in verdicts, open issues, coverage, flakiness, and escaped defects, then cross-checks the figures using an independent recount and manual counts | Python |
| [Common lint and warning management across all DUTs](local-lint/README.md) | Explicit configurations, shared sources, added or resolved findings, waiver expiration, and negative tests for width, latches, and implicit nets | Verilator |
| [Failure analysis and rerunning after a fix](local-failure-triage/README.md) | Distinguishes RTL bugs, bad expected values, SVA settings, disabled comparisons, missing tools, and timeouts, with regression on identical inputs and a defect report | Verilator |
| [Reviewing incorrect AI proposals](local-ai-review/README.md) | Missing requirements, incorrect `$past`, vacuous passes, and correlated errors between DUT and reference model. No API key required | Verilator |
| [Investigating code coverage gaps](local-code-coverage/README.md) | Line, branch, expression, toggle, and FSM coverage, additional tests, database merging and annotation, and incorrect behavior despite meeting the coverage target | Verilator |
| [Proving unreachability for coverage gaps](local-coverage-unreachable/README.md) | Classifies reachable and unreachable targets and checks the proof, assumptions, and sources behind each exclusion | Verilator and formal tools |
| [Native functional coverage](local-functional-coverage/README.md) | DRAM, SHA-256, and switch coverpoints and crosses, database bin sets and hit counts, and rejection of incomplete measurement | Verilator |
| [Constrained-random verification with UVM](local-uvm-random/README.md) | rand, constraint, randomize, native covergroups, and seed reproducibility | UVM＋Z3 |
| [Specification-driven generation with SystemRDL](local-register-spec/README.md) | Generates RTL, C headers, and RAL, and checks their structure, attributes, and behavior against independently defined expected results | SystemRDL＋Icarus＋UVM＋C |
| [Connecting a C reference model through DPI-C](local-dpi-model/README.md) | Import and export, two-state and four-state types and X handling, open arrays, C state, and multiple instances. Icarus runs the same checks through files without DPI, and a separate Python implementation checks the C model | Verilator＋C＋Icarus |
| [Accelerating long-running counter tests](local-long-counter/README.md) | Compares reduced counter width, test loading, and force. Full-width loading tests and induction detect an upper carry error that disappears when width is reduced | Icarus and formal verification |
| [Integrating generated RTL and UVM RAL](local-generated-ral/README.md) | Frontdoor access, independent scoreboard, and mirror comparison | SystemRDL＋UVM |
| [C driver and DMA RTL](local-c-driver/README.md) | Host C code starts and monitors the real DMA over APB and checks IRQs, errors, and recovery | Verilator＋C |
| [Reusing test intent](local-portable-scenario/README.md) | One scenario defined by actions, resources, and constraints produces stimulus for standalone DMA and a CPU program for the SoC. Both are checked against the same expected results. Coverage of the scenario space. Does not execute the PSS language | Icarus |
| [TLM-2.0 virtual platform and RTL](local-tlm-platform/README.md) | Runs the same C driver on a TLM-2.0 model and peripheral RTL in Verilator, comparing access sequences, interrupts, and final memory. Same-edge conflicts occur only in RTL | SystemC＋Verilator |
| [Latency-independent stream comparison](local-latency-insensitive-compare/README.md) | Uses an untimed C++ reference to check iterative and pipelined RTL. Compares stream sequences independently of timestamps and monitors the ready/valid protocol. Does not run a high-level synthesis tool | Verilator＋C++ |
| [APB verification with cocotb](local-cocotb/README.md) | Python coroutine stimulus, a phase monitor, and an independent register model | Icarus＋cocotb |
| [Differential verification with Icarus and Verilator](local-differential/README.md) | Compares valid observations for identical inputs and distinguishes differential mismatches from X checks | Icarus＋Verilator |
| [Post-synthesis netlist simulation](local-gate-sim/README.md) | Runs the same testbench on RTL and the Yosys synthesis result, including mismatches due to `translate_off`, `parallel_case`, initialization, and blocking assignments, plus how X appears | Icarus＋Yosys |
| [Gate-level simulation with delays](local-gate-timing/README.md) | Runs one testbench on RTL, a zero-delay netlist, and an SDF-annotated netlist. Tests multicycle paths, false paths, and ideal-clock errors using three mutants that pass STA and fail with SDF | Icarus＋Yosys＋OpenSTA |
| [APB and interrupt cross coverage and test selection](local-apb-irq-coverage/README.md) | Observed pairwise, targeted, and timing crosses, retaining existing targets, and comparing selected additional cases with rerun results | Icarus |
| [Reducing regression workloads](local-reduction/README.md) | Compares the full suite, target-only selection, and a selection that retains stress cases by workload, targets, and detection capability | Icarus |
| [Automatically minimizing a failing operation sequence](local-failure-reduction/README.md) | Reproduces failure in the same checker and verifies that removing any single remaining operation stops that reproduction | Icarus |
| [Adjusting stimulus to close coverage gaps](local-coverage-feedback/README.md) | Compares observation-guided stimulus and fixed-distribution random stimulus under the same cycle budget | Icarus |

See [Management procedure](../docs/method/random-search-management.md) and [Exercises using existing examples](../docs/method/random-search-management-walkthrough.md) for classifying duplicate random searches, maintaining reproducibility, and turning failures into fixed regression cases. The exercises classify FIFO generation conditions and inputs, then save a minimized AXI4-Stream sequence and replay it against a fresh RTL build. These exercises add no registered example or integrated nightly job.

Each exercise defines a limited verification scope. For example, the AXI4 exercises do not establish full protocol conformance, and logical CDC simulation does not establish physical metastability behavior or MTBF. Assess coverage target achievement against the requirements catalog, result correctness, and product verification completion separately.

Use [Selection procedure](../tools/AFFECTED.md) to select examples affected by a change. Unknown inputs or dependency changes trigger the full set. The nightly run continues to cover all examples.

<a id="共通処理集約ランナー"></a>

## Shared utilities and aggregate runners

These shared utilities support individual examples, and the aggregate runners launch related examples together. The domain tables above list designs. Shared utilities and aggregate runners appear here. Report aggregate verdicts and individual child results separately to avoid double-counting.

| Directory | Type | Description |
| --- | --- | --- |
| [local-common](local-common/README.md) | Shared utilities | Shared Icarus simulation runner. Per-configuration verdicts, mutant detection, mandatory targets, and evidence |
| [local-native-common](local-native-common/README.md) | Shared utilities | Run support for the C++ reference model and SPICE co-simulation examples. Records compile commands, waveforms, and numerical errors |
| [local-formal-common](local-formal-common/README.md) | Shared utilities | Pinned Yosys, SBY, and Z3 environment and runner for formal examples |
| [local-host-common](local-host-common/README.md) | Shared utilities | Checks results for the C driver, cocotb, and simulator comparisons |
| [local-exploration-common](local-exploration-common/README.md) | Shared utilities | Fixed plans and run records for search, minimization, and UVM |
| [local-memory-common](local-memory-common/README.md) | Shared utilities and aggregation | Shared utilities and regression entry point for four advanced RAM-based examples |
| [local-system-regression](local-system-regression/README.md) | Aggregation | Seven examples covering DMA, multiple masters, asynchronous APB, recovery, low power, formal AXI4 verification, and FIFO equivalence |
| [local-advanced-regression](local-advanced-regression/README.md) | Aggregation | Seven examples covering AXI4-Stream, a C driver, memory contention, DSP, cocotb, differential verification, and completion deadlines |
| [local-workflow-regression](local-workflow-regression/README.md) | Aggregation | Seven examples covering width conversion, access protection, ECC memory, clock and reset, sequence minimization, stimulus adjustment, and UVM |
| [local-soc-regression](local-soc-regression/README.md) | Aggregation | Seven examples covering randomized UVM, SystemRDL, counterexample replay, prioritized interrupts, ring DMA, credit-based links, and cache |
| [local-extension-regression](local-extension-regression/README.md) | Aggregation | Seven examples covering generated RAL, AXI response ordering, DMA ownership, stream DMA, CRC, counters, and MBIST |
| [local-domain-expansion](local-domain-expansion/README.md) | Aggregation | Twelve examples covering PLIC, a multiplier, memory ordering, IOMMU, flash, RTC, clock switching, CAN FD, USB, NoC, JTAG-to-APB, and a semaphore |
| [local-gap-regression](local-gap-regression/README.md) | Aggregation | Six examples covering security, performance monitoring, CDC handshake, JTAG, an address map, and lockstep |
| [local-ai-regression](local-ai-regression/README.md) | Aggregation | Six examples covering a systolic array, requantization, activation, a line buffer, Top-K, and FP16/MXFP8/MXFP4 |

<a id="外部のオープンソースdv環境参照例"></a>

## External open-source DV environments (reference examples)

These 13 references connect the small runnable examples to real project verification environments for CPUs, arithmetic IP, memory, buses, NICs, and security IP. [Reading the references and comparing dependencies and revisions](../docs/method/open-source-dv-environments.md) distinguishes published verification source code from the tools required to run it.

| Reference project | Material and short exercises | Execution requirements and scope checked |
| --- | --- | --- |
| [Ibex DV](reference-ibex-dv/README.md) | Instruction generation, memory responses, IRQs, RVFI, and Spike co-simulation | Reviewed the pinned sources and configuration. Full UVM was not run. The upstream procedure requires a commercial simulator and other tools |
| [CVA6](reference-cva6-dv/README.md) | Configuration-specific flows, Verilator/Spike, generator and RTL settings, and enabling UVM comparison | Reviewed the pinned sources and configuration. RTL/ISS and full UVM were not run. Check dependencies for each selected flow |
| [OpenTitan](reference-opentitan-dv/README.md) | UART plan, common UVM environment, RAL, comparisons, and coverage. Manual exercise using the Python testplan tool | Ran extraction and queries on plan metadata, reproduced a bug, and tried a sample fix. IP and SoC UVM were not run |
| [CV32 family / CORE-V-VERIF](reference-core-v-verif/README.md) | Starts with E40P and covers dedicated E40X/E40S DV and the OBI, IRQ, debug, RVFI/RVVI, and ISS settings | Reviewed the pinned source and configuration. CPU RTL/ISS and full UVM were not run. Check each core together with its model and tool requirements |
| [CVFPU / cvfpu-uvm](reference-cvfpu-uvm/README.md) | Formats, rounding, exception flags, C++ and MPFR models, IDs, flushes, comparisons, and termination conditions | Reviewed the configurations and comparison paths. Model builds, full UVM, and numerical cross-checks were not run |
| [HPDcache](reference-hpdcache/README.md) | Standalone SystemC testbench and UVM subsystem, memory responses, replacement, outstanding requests, and stalls | Reviewed the source for both flows. The SystemC flow also requires SCV and other dependencies. Build and execution remain unverified |
| [Mirafra mBits VIP](reference-mirafra-vip/README.md) | APB and AXI4 BFMs and comparisons, b2b/master/slave modes, and responsibilities when connecting to a DUT | Reviewed sources, regression lists, and configurations. UVM, Verilator, and accelerated execution remain unverified |
| [PicoRV32](reference-picorv32/README.md) | Adds automated checks for values, order, counts, and time limits to a simple testbench for a small CPU and memory | Ran the upstream simple testbench in Icarus with one positive case and two negative cases. The run does not cover the full ISA, ISS comparison, UVM, or formal verification |
| [PULP AXI](reference-pulp-axi/README.md) | SystemVerilog random master and slave, crossbar comparison, IDs, stalls, outstanding requests, and configuration/seed regressions | Reviewed the pinned sources, how to enable comparisons, and requirements such as Questa. The upstream testbench was not run |
| [LiteDRAM](reference-litedram/README.md) | Refresh and ECC, AXI frontend, Python/Migen simulation, and unittest | Ran six refresh and ECC tests. The full suite, generated RTL, PHY, and physical hardware remain unverified |
| [Corundum](reference-corundum/README.md) | cocotb expected packets, NIC/PCIe/DMA/queue integration, configuration matrix, and CI partitioning | Reviewed the pinned source, comparisons, and CI requirements for Python and Icarus. RTL and physical hardware were not run |
| [NVDLA](reference-nvdla/README.md) | AI accelerator traces, inputs, weights, registers, interrupts, and output memory comparison | Reviewed `nvdlav1` and checked the I/O fix under eight standalone C++ conditions. The RTL and computational C model were not run |
| [Caliptra](reference-caliptra/README.md) | Cryptography and key management IP, SHA-512 expected vectors, predictor and comparator, zeroize, and functional coverage | Reviewed the pinned sources, connections, and dependencies including commercial VIP. RTL, UVM, and security evaluation were not run |

The 13 guides to upstream projects are separate from the 230 registry entries and 196 root jobs listed below. The manual exercises cover OpenTitan plan metadata, RTL execution of a limited PicoRV32 program, and six LiteDRAM tests in Migen simulation. For NVDLA, eight standalone C++ conditions also check the I/O fix. These results do not establish success or coverage closure for upstream full DV.

<a id="集計と実行記録"></a>

## Counts and run history

For run counts and historical results, see each example's run record and [PROVENANCE.md](../PROVENANCE.md). The shared simulation runner plans 115 examples and 244 configurations. Counted from these plans, the examples emit a total of 2,202 JUnit cases for smoke and 2,748 for nightly. The total excludes the eight cases that the delta-sigma modulator and CIC example adds after its runs. Separate runners such as formal and UVM, aggregate parent verdicts, and runner self-tests have separate counts.

[Running related examples together](../README.md#run-examples-together) produces a parent verdict and individual child results. Count each run only once.

[Integrated regression runner](../tools/REGRESSION.md) reads the documented configuration matrices and aggregate parent–child relationships from the registry. The UVM migration example launches passive and active modes separately and records the selected scope and its verdicts.

The current integrated regression plan has 230 registry entries and 196 root jobs. In addition to individual examples that support nightly, the plan includes eight aggregates, 27 formal examples, and the fixed common lint and STA checks. By type in [Registry](../tools/regressions.json), `formal` has 28 rows including one child task, and `aggregate` has ten rows including two for common lint. The existing SBY proof examples plan 23 configurations and 182 tasks. Equivalence proofs run by MCY for individual candidates have a separate count.

The table lists examples counted separately from the shared simulation runner, followed by a breakdown of recent additions already included in its totals. JUnit counts are the cases each example emits.

| Verification example | Smoke JUnit cases | Nightly JUnit cases | Runner |
| --- | --- | --- | --- |
| [Sobel filter](local-image-sobel/README.md) (standalone image-processing IP) | 18 | 22 | Original |
| [Image-processing SoC](local-image-soc/README.md) | 44 | 48 | Original |
| [Image pipeline with asynchronous FIFOs](local-video-async/README.md) | 20 | 22 | Dedicated runner, with evidence from [Shared exploration utilities](local-exploration-common/README.md) |
| [Ethernet, ARP, and UDP echo IP](local-network-echo/README.md) (standalone network IP) | 30 | 34 | Original |
| [NIC SoC](local-network-soc/README.md) | 54 | 58 | Original |
| [RAM port comparison](local-ram-ports/README.md) | 38 | 62 | Custom implementation (shared utilities capture search evidence) |
| [Partial writes with ECC](local-ecc-rmw/README.md) | 10 | 14 | [Shared RAM exercise utilities](local-memory-common/README.md) |
| [Unaligned accesses](local-unaligned-memory/README.md) | 14 | 22 | Shared RAM exercise utilities |
| [An asynchronous FIFO with synchronous RAM](local-sync-ram-fifo/README.md) | 18 | 30 | Shared RAM exercise utilities |
| [Image double buffering](local-video-double-buffer/README.md) | 12 | 18 | Shared RAM exercise utilities |
| [TMR](local-tmr/README.md) | 17 | 27 | Original |
| [FDIR](local-fdir/README.md) | 56 | 60 | Original |
| [Motion I/O](local-motion-io/README.md) | 28 | 32 | Original |
| [Closed-loop control](local-motion-control/README.md) | 48 | 52 | Original |
| [VCI and SoCLib](local-vci-soclib/README.md) | 23 | 27 | Custom implementation (shared utilities capture search evidence) |
| [C++ reference model](local-cpp-reference/README.md) | 22 | 26 | [Shared C++ and SPICE utilities](local-native-common/README.md) |
| [SPICE co-simulation](local-spice-cosim/README.md) | 25 | 29 | Shared C++ and SPICE utilities |
| [PWM, the RC filter, and ADC sampling time](local-pwm-spice/README.md) | 15 | 19 | Dedicated runner that reuses `sim.py` from the shared RAM exercise utilities |
| [Real-number model of a SAR ADC](local-rnm-sar-adc/README.md) | 47 | 51 | Dedicated runner that reuses `sim.py` from the shared RAM exercise utilities |
| [SAR ADC closed through a SPICE circuit](local-ams-sar-adc/README.md) | 24 | 26 | Dedicated runner, with evidence from [Shared exploration utilities](local-exploration-common/README.md) |
| [Automated pass/fail checks for SPICE regressions](local-spice-regression/README.md) | 32 | 34 | Custom implementation (shared utilities capture search evidence) |
| [Relating Liberty timing to SPICE](local-liberty-vs-spice/README.md) | 31 | 35 | Custom implementation (shared utilities capture search evidence) |
| [Supply ramp and power-on reset](local-por-sequence/README.md) | 57 | 65 | Custom implementation (shared utilities capture search evidence) |
| [I²C open-drain signaling](local-i2c-open-drain/README.md) | 72 | 84 | Custom implementation (shared utilities capture search evidence) |
| [12 examples covering interrupts, memory ordering, communications, and related topics](local-domain-expansion/README.md) | 168 | 216 | Total for 12 child examples with two configurations each. The parent records 12 additional verdicts |
| Total for the two examples [mtime and mtimecmp](local-clint/README.md) and [LIN](local-lin/README.md) | 28 | 36 | Shared simulation runner (included in the preceding count). 14/18 per example |
| [DRAM start-up, mode registers and bursts](local-dram-burst/README.md) | 26 | 30 | Shared simulation runner (included in the preceding count) |
| [Delta-sigma modulator and CIC](local-sigma-delta/README.md) | 38 | 42 | Shared simulation runner (included in the preceding count). Includes eight post-run SNR checks |
| [End-to-end communication protection](local-e2e-guard/README.md) | 24 | 28 | Original |
| [Small ECU](local-automotive-ecu/README.md) | 30 | 34 | Original |
| Total for three examples, [PLL lock acquisition and recovery](local-pll-recovery/README.md), [ADC conversion](local-adc-conversion/README.md), and [PWM-triggered ADC conversion](local-pwm-adc/README.md) | 44 | 56 | [Shared simulation runner](local-common/README.md) (included in the 2,202/2,748 totals above) |
| [PLL output measurement exercise](local-pll-clock-quality/README.md) | 16 | 20 | Shared simulation runner (as above) |
| Total for four examples, [Multiple power domains](local-power-domains/README.md), [Clock gating](local-clock-gating/README.md), [Memory repair](local-memory-repair/README.md), and [Transition fault](local-transition-fault/README.md) | 69 | 85 | Shared simulation runner (as above). In listed order, 20/24, 16/20, 18/22, and 15/19 |
| [Structural CDC/RDC analysis](local-cdc-structural/README.md) | 29 | 31 | Custom implementation (shared utilities capture search evidence) |
| [Proving unreachability for coverage gaps](local-coverage-unreachable/README.md) | 42 | 52 | Custom implementation (shared utilities capture search evidence) |
| [RTL-to-netlist equivalence](local-lec-netlist/README.md) | 16 | 16 | Dedicated runner with shared exploration evidence utilities. Same plan for smoke and nightly runs |
| [STA across modes and corners](local-sta-modes/README.md) | 31 | 31 | Dedicated runner. Same plan for smoke and nightly runs |
| [Estimate power from switching activity](local-power-estimate/README.md) | 23 | 23 | Dedicated runner. Same plan for smoke and nightly runs |
| Total for five examples, [Privilege modes and PMP](local-riscv-priv/README.md), [Debug](local-riscv-debug/README.md), [LR/SC and AMO](local-riscv-atomic/README.md), [Register renaming and ROB](local-rename-rob/README.md), and [Floating-point adder](local-fp-adder/README.md) | 102 | 122 | Shared simulation runner (included in the preceding count). In listed order, 18/22, 18/22, 18/22, 18/22, and 30/34 |
| [Formal checks at instruction retirement](local-riscv-formal/README.md) | 32 | 44 | Custom implementation (shared utilities capture search evidence) |
| [Public test programs](local-riscv-official-tests/README.md) | 214 | 225 | Custom implementation (shared utilities capture search evidence) |
| Formal checks for register renaming and the ROB (`formal.py`) | 16 | 16 | Shared formal verification runner. Same plan for smoke and nightly runs |
| Formal checks for the floating-point adder (`formal.py`) | 18 | 18 | Shared formal verification runner. Same plan for smoke and nightly runs |
| Total for five examples, [Fault-tolerant state machines](local-fsm-hardening/README.md), [Trace key information flow](local-secret-flow/README.md), [Entropy source health tests](local-trng-health/README.md), [AES-128](local-aes/README.md), and [Secure boot](local-secure-boot/README.md) | 149 | 187 | Shared simulation runner (included in the preceding count). In listed order, 28/32, 18/22, 26/34, 13/15, and 64/84 |
| [Fault injection campaign](local-fault-campaign/README.md) | 26 | 32 | Custom implementation (shared utilities capture search evidence) |
| Formal checks for fault-tolerant FSMs, key information flow, and AES-128 (each using `formal.py`) | 53 | 53 | Shared formal verification runner. In listed order, 28, 18, and 7. Same plan for smoke and nightly runs |
| Total for seven examples, [Reusing test intent](local-portable-scenario/README.md), [Synthesizable self-checking testbench](local-synth-testbench/README.md), [Trace buffer](local-trace-buffer/README.md), [Buffer management](local-buffer-manager/README.md), [OTP](local-otp-fuse/README.md), [Token bucket](local-rate-limiter/README.md), and [Downscaling and upscaling](local-image-scaler/README.md) | 182 | 246 | Shared simulation runner (included in the preceding count). In listed order, 50/90, 26/30, 26/30, 20/24, 20/24, 16/20, and 24/28 |
| [TLM-2.0 virtual platform and RTL](local-tlm-platform/README.md) | 28 | 36 | Custom implementation (shared utilities capture search evidence) |
| [Latency-independent stream comparison](local-latency-insensitive-compare/README.md) | 27 | 33 | [Shared C++ and SPICE utilities](local-native-common/README.md) |
| [Verification closure trends](local-closure-trend/README.md) | 25 | 34 | Custom implementation (shared utilities capture search evidence) |
| Formal checks for buffer management and the token bucket (each using `formal.py`) | 44 | 44 | Shared formal verification runner. In listed order, 18 and 26. Same plan for smoke and nightly runs |
| Total for the two examples [Prove values are defined after reset](local-reset-x-formal/README.md) and [Long-running counter](local-long-counter/README.md) | 69 | 81 | Shared simulation runner (included in the preceding count). In listed order, 32/36 and 37/45 |
| Formal determination of values after reset (`formal.py`) | 22 | 22 | Shared formal verification runner. Same plan for smoke and nightly runs |
| Formal checks for the long-running counter (`formal.py`) | 20 | 20 | Shared formal verification runner. Same plan for smoke and nightly runs |
| [Checking data integrity by tracking a single item](local-formal-data-integrity/README.md) | 26 | 26 | Shared formal verification runner. Same plan for smoke and nightly runs |
| [Generating and proving register properties](local-register-formal/README.md) | 48 | 53 | Custom implementation (shared utilities capture search evidence) |
| [Reusable property patterns](local-sva-patterns/README.md) | 79 | 95 | Dedicated runner with shared exploration evidence utilities. Includes formal tasks |
| [Connecting a C reference model through DPI-C](local-dpi-model/README.md) | 58 | 74 | Custom implementation (shared utilities capture search evidence) |
| [UVM responder agent](local-uvm-reactive/README.md) | 20 | 24 | Dedicated UVM runner |
| [Built-in UVM register sequences](local-uvm-reg-sequences/README.md) | 26 | 28 | Dedicated UVM runner |
| [UVM sequence layering](local-uvm-layering/README.md) | 11 | 13 | Dedicated UVM runner |
| Total for eight examples, [CAN](local-can/README.md), [8b/10b encoding](local-linecode-8b10b/README.md), [Scrambler and PRBS](local-scrambler-prbs/README.md), [Additional AXI4 features](local-axi4-full/README.md), [CORDIC](local-cordic/README.md), [CIC](local-cic-decimator/README.md), [IIR](local-iir-biquad/README.md), and [Error correction](local-fec-ber/README.md) | 272 | 312 | Shared simulation runner (included in the preceding count). In listed order, 28/32, 12/14, 60/68, 10/12, 26/30, 26/30, 80/90, and 30/36. The IIR total includes five frequency-response checks |
| Formal checks for 8b/10b encoding (`formal.py`) | 12 | 12 | Shared formal verification runner. Same plan for smoke and nightly runs |
| Formal checks for the scrambler and PRBS (`formal.py`) | 30 | 30 | Shared formal verification runner. Same plan for smoke and nightly runs |
| Total for four examples, [I2S](local-i2s-audio/README.md), [FFT](local-fft/README.md), [Sensor packet receiver](local-sensor-packet/README.md), and [Wishbone-to-APB bridge](local-wishbone-apb/README.md) | 133 | 151 | Shared simulation runner (included in the preceding count). In listed order, 20/24, 45/51, 26/30, and 42/46 |

The four advanced RAM examples also provide [Aggregate regression entry point](local-memory-common/README.md).

The common lint checks cover 254 RTL files, 255 modules and 605 configurations. The two configurations for [DRAM start-up, mode registers and bursts](local-dram-burst/README.md) added on 2026-12-26 produced zero warnings. The four configurations for [mtime and mtimecmp](local-clint/README.md) and [LIN](local-lin/README.md) added on 2026-11-29 produced zero warnings. The 29 configurations for the 12 examples added on 2026-11-23 also produced zero warnings. The additions of 2026-11-21 produced zero warnings across 41 configurations for 12 communication and signal-processing examples, eight for two analog and mixed-signal examples, 11 for five security and functional-safety examples, 32 for nine SoC, reuse, and prototyping examples, and five for two F-5 examples. The 17 configurations for nine testbench technique examples added on 2026-11-21 produced zero warnings. Of the 20 processor-related configurations added on 2026-11-21, four that include JTAG TAP each produced one known warning. The others produced zero warnings. The 28 RTL configurations in [Exercises added during review](../PROVENANCE.md#review-additions-20261120) on 2026-11-20, the 22 configurations for four advanced RAM examples, and the six for PLL, ADC, and PWM produced zero warnings. The 27 RAM port comparison configurations and 21 asynchronous image pipeline configurations produced zero warnings. The 15 network IP and SoC configurations produced zero warnings, as did the 17 earlier image-processing configurations. The 14 TMR and FDIR configurations and 12 motion control configurations also produced zero warnings. The four C++ and SPICE configurations and four new automotive configurations also produced zero warnings. The baseline retains 487 existing findings, comprising 439 unresolved findings and 48 scoped waivers. Passing with no change from that baseline is distinct from zero warnings.

Each default plan includes normal behavior, mutants, and diagnostics. Finding an expected counterexample or identifying an expected unreachable condition counts as success. Each proof applies to its example's model and assumptions. BMC covers the configured depth. See [Latest review and verification record](../PROVENANCE.md#verification-gaps-20261107) for counts of individual results, parent verdicts, lint, and self-tests, along with configurations and remaining limitations.

<a id="初期の11例の構成"></a>

## Configurations of the first 11 examples

The first 11 examples predate the shared runner and each have a dedicated runner. Like the other examples, they run in a local checkout of this repository.

The table lists configurations and counts for all 11 examples. [Integrated example run record](local-apb-uart/README.md#7-scope-and-execution-confirmation) records the reconciliation of targets, mutants, and completion for the nine APB, UART, and interrupt integration configurations.

| Runnable example | Configuration and scope | Smoke JUnit cases | Nightly JUnit cases |
| --- | --- | --- | --- |
| [IRQ and CDC](local-irq-cdc/README.md) | One configuration, eight requirements, and 50 targets | 38 | 41 |
| [Randomized FIFO verification](local-fifo/README.md) | Six configurations, depths 1/3/8 × widths 8/16 | 36 (6 each) | 48 (8 each) |
| [Formal FIFO verification](local-fifo-formal/README.md) | Two configurations, width 8 and depths 1/3 | 16 (8 each) | 16 (8 each) |
| [APB register verification](local-apb/README.md) | Three configurations with 0/1/3 wait states | 18 (6 each) | 24 (8 each) |
| [APB and interrupt integration verification](local-apb-irq/README.md) | Three configurations with 0/1/3 wait states | 18 (6 each) | 24 (8 each) |
| [Randomized ready/valid verification](local-stream/README.md) | Four configurations, depths 1/3 × widths 8/16 | 24 (6 each) | 32 (8 each) |
| [SVA assertions and cover properties](local-sva/README.md) | One configuration, six requirements, and 12 coverage targets | 10 | 12 |
| [Regression reduction comparison](local-reduction/README.md) | One configuration comparing the full suite, a selected subset, and a stress-preserving subset | 18 (aggregate verdicts) | 18 (aggregate verdicts) |
| [Round-robin arbiter](local-arbiter/README.md) | Three configurations with 2/3/4 requesters | 21 (7 each) | 27 (9 each) |
| [Randomized UART verification](local-uart/README.md) | Six configurations, divisors 8/16 × none/even/odd parity | 40 (6 or 7 each) | 52 (8 or 9 each) |
| [APB, UART, and interrupt integration verification](local-apb-uart/README.md) | Nine configurations, 0/1/3 wait states × none/even/odd parity | 72 (8 each) | 90 (10 each) |
| Total | 39 configurations | 311 | 384 |

Runner self-tests total 136, separate from the JUnit cases above. The counts are IRQ 18, FIFO 10, formal 8, APB 12, APB and interrupts 12, ready/valid 13, SVA 12, regression reduction 11, arbiter 13, UART 13, and APB/UART/interrupt integration 14. In nightly runs, the ten simulation and regression reduction examples use more random operations. Formal verification runs the same tasks as a normal run.
