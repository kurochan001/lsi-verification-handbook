# Verifying memories

[日本語](memory-verification.ja.md)

Organize verification of the RAM and surrounding circuits into port and collision, byte enable, ECC and scrub, MBIST, cache, DRAM, and FIFO. The entry points are [Example of RAM port configuration](../../examples/local-ram-ports/README.md) and [Four advanced RAM exercises](../../examples/local-memory-common/README.md).

Memory verification has two distinct purposes. This document treats these two separately throughout.

| | Functional verification | Manufacturing fault inspection |
| --- | --- | --- |
| Questions | Whether the design conforms to the specification | Do the memory cells on each manufactured chip work? |
| Target | Logic, control, and interfaces that use memory | Physical defects in memory cells, decoders, and read/write circuits |
| Error models | Design errors (address calculation, handling of concurrent access, initialization) | Fault models (stuck-at, transition, coupling, and address-decoder faults) |
| Method | Simulation, formal verification, and comparison with reference models | MBIST, March tests, repair, and runtime correction by ECC |
| Metric | Requirements and coverage reachability | Detection rate against fault models |
| Examples in this repository | RAM ports, ECC circuits, caches, and FIFOs | [MBIST](../../examples/local-mbist/README.md) (functional verification of the MBIST control circuit and injection of digital faults) |

The MBIST circuit itself is a logic circuit and is therefore subject to functional verification. Whether MBIST can detect memory faults is verified by injecting fault models. These two are not combined into the same pass count.

## 1. Define the verification boundary

| Target | What to check | Where to start in this repository |
| --- | --- | --- |
| RAM ports | Single-port, 1R1W, true dual-port. Concurrent access to the same address | [RAM port configurations](../../examples/local-ram-ports/README.md) |
| Address unit | Conversion between word and byte addresses, base address | As above |
| Partial write | Byte enable, Read-Modify-Write with ECC | [Partial writes with ECC](../../examples/local-ecc-rmw/README.md) |
| Unaligned access | Splitting, endianness | [Unaligned accesses](../../examples/local-unaligned-memory/README.md) |
| Error correction | Encoding, single-bit correction, double-bit detection, and scrubbing | [ECC](../../examples/local-ecc/README.md), [ECC memory](../../examples/local-ecc-memory/README.md) |
| Self-test | March test order, fault detection, result reporting | [MBIST](../../examples/local-mbist/README.md) |
| Cache | Hits and misses, write-back, invalidation, consistency | [Cache and DMA](../../examples/local-cache-dma/README.md), [Cache coherence](../../examples/local-cache-coherence/README.md) |
| DRAM control | Command spacing, row management, refresh, and start-up | [DRAM command control](../../examples/local-dram/README.md), [start-up, mode registers and bursts](../../examples/local-dram-burst/README.md). See [Verifying DRAM controllers](dram-verification.md) for the procedure |
| FIFO | Full and empty states, simultaneous read/write, asynchronous, synchronous read RAM latency | [FIFO](../../examples/local-fifo/README.md), [Asynchronous FIFO](../../examples/local-async-fifo/README.md), [An asynchronous FIFO with synchronous RAM](../../examples/local-sync-ram-fifo/README.md) |
| Multiple users | Order of access by multiple masters to the same address | [Contention at the same address](../../examples/local-memory-order/README.md) |

For a RAM macro, first tabulate its contract. Include read latency and synchronous or asynchronous operation, read-during-write behavior at the same address (old, new or undefined data), the result of both ports writing one address, byte enables, initial values and clock relationships. If the RTL behavioral model and the macro contract differ, the RTL verification results cannot be carried over to the implementation.

## 2. Break down the requirements

| Requirement area | Example requirement | How to verify |
| --- | --- | --- |
| Read and write | The written value can be read. Unwritten addresses remain unchanged. | Comparison with the reference model (dictionary). Cross-checking the final state of all addresses. |
| Address boundaries. | First and last addresses, and out-of-range addresses when the depth is not a power of two | Directed tests at boundary addresses |
| Simultaneous read and write to the same address | In accordance with the chosen policy (use old value, new value, or do not use as undefined) | Configuration per policy, and read/write within the same cycle |
| Simultaneous writes from two ports | Guarantee rejection, priority resolution, or non-occurrence | Test collisions and assert that the higher-level circuit prevents them |
| Byte enable | Only valid bytes change. An all-zero mask writes nothing | Byte-by-byte patterns |
| Read delay | Synchronous read data is in the next cycle. Handling address changes in between | Continuous reads, writes during reads |
| Initialization | Write before reading, or wait for initialization to complete | Checking X in uninitialized reads |
| ECC | Correct and notify for a single-bit error. Detect but do not correct for a two-bit error. The same applies to errors in check bits. | Single-bit errors at all positions, and selected two-bit error pairs. |
| Scrubbing | Write back the corrected value. Do not conflict with functional accesses. | Read/write during scrubbing, and re-read after correction. |
| MBIST | Read and write all addresses in the determined order. Detect faults and report their locations. Return to normal operation after completion. | Observation of order, injection of faults, and access after completion. |
| Cache | The read value is the most recent value at that point in time. Do not overwrite older values with write-backs. | Reference model of visible values, and combinations of eviction and invalidation. |
| FIFO | Missing entries, duplicates, and order. Do not write when full, do not read when empty | Scoreboard, formal |

## 3. Priority coverage crosses

| Cross | Errors the test detects |
| --- | --- |
| Port A operation × Port B operation × address match | Incorrect handling of simultaneous access |
| Read immediately followed by write to the same address | Value mismatch during the delay of synchronous read |
| Byte enable pattern × ECC | Omission of update of check bits in partial writes |
| ECC error location (data/check bits) × read path (functional/scrub) | Correction on only one path |
| Correction × simultaneous write | Overwriting a new value with an old corrected value |
| MBIST execution × functional access × reset | Access during test, state after test interruption |
| FIFO full/empty × simultaneous read/write | One miss/duplicate at the boundary |
| Address unit (Word/Byte) × base address | Unit mismatch, shifted address |

## 4. Derive expected results independently

- **Address-to-value dictionary** stores the last value written at each address. It uses neither the RTL's array indices nor its pipeline stage count. Read delay: record the dictionary value at the time the read was requested, and compare it at the response time.
- **Concurrent access policy**: Store the policy in a table, switching expected values per configuration. **Concurrent access policy** Under the "undefined" policy, do not compare values; verify that the upper layer does not use that value.
- **ECC**: one independent implementation generates codewords from the parity-check matrix. Another exhaustively checks every single-bit and double-bit error independently of the RTL.
- **March test**: Generate the expected access sequence from the algorithm notation (direction of addresses for each element and operations), and compare it with the RTL access sequence.
- **Cache**: Compare with a cache-less reference model (which always returns the latest value). However, for scenarios where old values are visible as per specification (such as DMA writes before invalidation), include that specification in the expected values.

The memory contents are verified by reading all addresses at the end. Intermediate reads alone cannot detect incorrect writes to addresses that were not read.

## 5. Assess fault detection

Separate functional verification mutations from manufacturing fault models.

| Type | Example | Check that detects the fault |
| --- | --- | --- |
| Design mutation | Shift address by 1 bit, ignore byte enable, change concurrent read/write policy | Comparison with reference model, matching of final state |
| Design mutation | Do not update ECC check bits, do not write back corrected values | Read after partial write, re-read after scrub |
| Fault model (MBIST detection capability) | Stuck-at cells, cells unable to change state, coupling between neighboring cells, and incorrect address decoding | MBIST failure report and location |
| Fault model (ECC detection capability) | Single-bit and double-bit flips, and repeated flips in the same word | Check correction and detection notifications. Record faults affecting three or more bits separately as diagnostics outside the guaranteed behavior. |

For the detection rate against the fault model, specify the set of target faults and the denominator. Do not write "March C− detects all faults"; instead, write "M out of N injected fault model types".

## 6. Related runnable examples

| Item | Runnable example | Scope |
| --- | --- | --- |
| Ports and addresses | [RAM port configurations](../../examples/local-ram-ports/README.md) | Functional model of the RTL with a common clock. Collision windows for independent clocks are out of scope |
| Partial writes and ECC | [Partial writes with ECC](../../examples/local-ecc-rmw/README.md) | Read-Modify-Write |
| Unaligned access | [Unaligned accesses](../../examples/local-unaligned-memory/README.md) | Splitting and endianness |
| ECC sign | [ECC](../../examples/local-ecc/README.md) | Combinational logic. Excludes memory |
| ECC memory and scrubbing | [ECC memory](../../examples/local-ecc-memory/README.md) | Behavioral model. Characteristics of real macros are out of scope |
| MBIST | [MBIST](../../examples/local-mbist/README.md) | March C−. Injection of digital faults |
| Memory repair | [Spare rows and columns and fuses](../../examples/local-memory-repair/README.md) | Allocation, determination of irreparability, fuse re-reading, and re-testing after repair |
| Cache | [Cache and DMA](../../examples/local-cache-dma/README.md), [Cache coherence](../../examples/local-cache-coherence/README.md) | Visible values, consistency between two clients |
| DRAM | [DRAM command control](../../examples/local-dram/README.md), [start-up, mode registers and bursts](../../examples/local-dram-burst/README.md) | Cycle-level intervals for instructional material. PHY is out of scope |
| FIFO | [FIFO](../../examples/local-fifo/README.md), [Formal verification of FIFO](../../examples/local-fifo-formal/README.md), [FIFO equivalence](../../examples/local-equivalence/README.md) | Random, proof, and implementation comparison |
| Asynchronous FIFO | [Asynchronous FIFO](../../examples/local-async-fifo/README.md), [An asynchronous FIFO with synchronous RAM](../../examples/local-sync-ram-fifo/README.md) | Clock ratio and phase, synchronous read RAM |
| Image buffer | [Double buffer](../../examples/local-video-double-buffer/README.md), [Line buffer](../../examples/local-conv-window/README.md) | Drawing and display on a separate clock, edges and corners |
| Memory ordering | [Contention at the same address](../../examples/local-memory-order/README.md), [Store buffer](../../examples/local-store-buffer/README.md) | Multiple masters, visibility |
| Address translation | [TLB](../../examples/local-tlb/README.md), [IOMMU-like translation](../../examples/local-iommu/README.md) | TLB as associative memory. DMA-side translation and invalidation by table updates. |
| Serial flash. | [Flash control](../../examples/local-flash-ctrl/README.md) | Write permission, 1-to-0 writes, erase sectors, busy wait, XIP. A 16-byte teaching model with unique instruction numbers. |

In open-source projects, [HPDcache reference example](../../examples/reference-hpdcache/README.md) and [LiteDRAM reference example](../../examples/reference-litedram/README.md) are the entry points.

### Items without examples

| Item | Description | State |
| --- | --- | --- |
| Formal proof of data integrity | Trace any single data item to prove unbounded absence of loss, duplication, order violations, and content corruption | [Runnable example available](../../examples/local-formal-data-integrity/README.md). Covers a synchronous FIFO, an AXI4-Stream FIFO, and a small width converter |
| Buffer management | Invariants of multiple linked-list queues and free list | [Runnable example available](../../examples/local-buffer-manager/README.md). Unbounded proof covers only four buffers |
| Memory writable only once | Lock after write, majority voting, power loss during write | [Runnable example available](../../examples/local-otp-fuse/README.md). Write pulses are all-or-nothing |
| Dual-port with independent clocks | Window of access to the same address across two clocks | Not started |
| DRAM initialization and burst | Constraints on initialization sequence, mode registers, burst, and additional intervals | [Runnable example available](../../examples/local-dram-burst/README.md). [Verifying DRAM controllers](dram-verification.md#items-without-examples) lists what remains, such as the PHY boundary and multiple ports |

## 7. Additional checks for a production implementation

| Additional checks | Description |
| --- | --- |
| Consistency with the macro model | Execution in the simulation model generated by the memory compiler Discrepancy in the contract with the RTL behavioral model |
| After MBIST insertion | Equivalence of the functional path after MBIST insertion, test-mode switching, and at-speed testing |
| Fault detection rate | Correspondence between the target fault model and the algorithm Verification of repair allocation |
| Soft errors | Failure rate, scrubbing period, multi-bit upsets, and interleaving |
| Timing and power supply | Macro setup/hold times, power-on sequence, and retention mode |
| Performance | Bandwidth, latency, and cache hit rate (under actual load) |
| DRAM interface | PHY, training, signal quality, and compliance with the standard (JEDEC) ([Verifying DRAM controllers](dram-verification.md)) |

## 8. Primary sources

- [Microchip AN1229](https://ww1.microchip.com/downloads/en/AppNotes/01229B.pdf): Notation and procedure for March tests (March C−).
- A. J. van de Goor, Testing Semiconductor Memories: Theory and Practice: Memory fault models and the March test taxonomy. Since it is a book, the content is not quoted.
- JEDEC DRAM standard (JESD79 series): Definition of commands and intervals. [DRAM example](../../examples/local-dram/README.md) is a value chosen for this exercise. The exercise does not use the value from the standard.
- [LiteDRAM](https://github.com/enjoy-digital/litedram) and [HPDcache](https://github.com/openhwgroup/cv-hpdcache): A publicly available DRAM controller and cache.
- [DFT verification](dft-verification.md): How to distinguish fault models and their detection rates.
