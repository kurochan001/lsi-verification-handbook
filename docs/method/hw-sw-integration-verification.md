# Verifying hardware/software integration

[日本語](hw-sw-integration-verification.ja.md)

Organize the procedure to connect register specifications, C headers, the UVM register abstraction layer (RAL), drivers, and the SoC booted from ROM, to verify that hardware and software operate under the same agreement. The entry points are [Generation and cross-checking from SystemRDL](../../examples/local-register-spec/README.md), [Integration of C drivers and DMA](../../examples/local-c-driver/README.md), and [APB verification using cocotb](../../examples/local-cocotb/README.md).

Block-level verification involves the testbench operating registers in an ideal sequence. Actual software is written by a different person who read the specification and operates in a different sequence. Integration verification is intended to detect such discrepancies early.

## 1. Where discrepancies occur

| Location | Examples of discrepancies |
| --- | --- |
| Register addresses and bit positions | The specification, RTL, and header are written manually and separately, with only one location being outdated |
| Field attributes | Software considers it RW, but the RTL is write-one-to-clear (W1C) |
| Operation order | Configuration is required before enabling; interrupts are cleared after the cause is removed, etc. |
| Time | Completion without software waiting; pulses shorter than the polling interval |
| Interrupts | Order of interrupt enable, pending, and clear operations, and a new interrupt source arriving while the handler is running |
| Memory visibility | Reading the area written by DMA through cache; endianness; alignment |
| Error | Errors returned by hardware that software has not observed |
| Reset and startup | Initial values assumed by software versus actual reset values |

## 2. Define the verification boundary

| Target | What to check | Where to start in this repository |
| --- | --- | --- |
| Register specifications and artifacts | Generate RTL, header, and RAL from a single specification, ensuring mutual consistency | [Generation from SystemRDL](../../examples/local-register-spec/README.md) |
| Generated RAL and RTL | Read/write consistency via front-door access | [Connection of the generated RAL](../../examples/local-generated-ral/README.md), [UVM and RAL](../../examples/local-uvm/README.md) |
| C driver and block | Actual C code operates on the RTL, and processing completes | [C driver and DMA](../../examples/local-c-driver/README.md) |
| Python testbench | Controlling the bus from cocotb | [cocotb](../../examples/local-cocotb/README.md) |
| C++ reference model | Comparing RTL and the model with the same inputs | [C++ reference model and FIR](../../examples/local-cpp-reference/README.md) |
| SoC booting from ROM | CPU, bus, peripheral circuits, and interrupt handlers | [Image-processing SoC](../../examples/local-image-soc/README.md), [Network SoC](../../examples/local-network-soc/README.md) |
| Address map and wiring | Decoding, aliases, unmapped addresses, interrupt aggregation, and connections | [Address map](../../examples/local-address-map/README.md), [Proof of connectivity](../../examples/local-connectivity/README.md) |
| Memory start-up | Software drives the mode registers, the limits and the start-up procedure | [DRAM controller verification guide](dram-verification.md#7-share-the-start-up-software-between-the-block-and-the-chip-top) |
| DMA and memory visibility | Ownership, completion return, and relationship with cache | [DMA ownership](../../examples/local-dma-ownership/README.md), [Cache and DMA](../../examples/local-cache-dma/README.md) |
| Reading a wide counter | Consistently reading a 64-bit value from a 32-bit bus | [64-bit counter](../../examples/local-counter-snapshot/README.md) |

## 3. Use a single register specification

Place the register definitions in a single machine-readable specification (such as SystemRDL), and generate the following from the same specification.

```mermaid
flowchart LR
  accTitle: Cross-checking with what is generated from the register specification
  accDescr: Generate the RTL register block, C header, UVM register model, and documentation from a single register specification. Detect generator errors by comparing the generated views with each other and checking them against a small, independently written table of expected values. The driver uses the header, and the testbench uses the register model to operate the same RTL.
  S["Register specification <br/> address, fields, attributes, reset values"] --> R["RTL register block"]
  S --> H["C header"]
  S --> M["Register model (RAL)"]
  S --> D["Documentation"]
  X["Independently written expected results table"] --> K["Cross-checking between artifacts"]
  R --> K
  H --> K
  M --> K
  H --> DR["C driver"]
  DR --> SIM["Execution in RTL"]
  M --> TB["Testbench"]
  TB --> SIM
```

Even when using generated content, we verify it separately next.

- **The generator itself**: If the generator misinterprets an attribute, every generated artifact will contain the same error. Comparing the generated artifacts with each other does not reveal these faults. Cross-check with a small manually written expected table (results of reads/writes by address, mask, reset value, and attribute).
- **Unsupported attributes**: Have the generator report an error when it encounters an attribute it cannot handle.
- **Hardware-side connections**: The interface between the register block and the rest of the circuit, including hardware writes and interrupt sources, often lies outside the register specification and needs separate tests.

## 4. Break down the requirements

| Requirement area | Example requirement | How to verify |
| --- | --- | --- |
| Register match | Addresses, masks, reset values, and attributes are identical in the specification, RTL, header, and RAL. | Cross-checking of deliverables, reading reset values, and bit-by-bit writes. |
| Behavior for each attribute. | RO, RW, W1C, clear-on-read, and reserved bits. | Read/write tests for each attribute. Those with side effects are handled individually. |
| Address map | Reaches each block. Unassigned items are errors. No alias | Global scan, connectivity proof |
| Driver procedure | Initialization, start, completion wait, error handling | Execute actual C code against RTL |
| Interrupts | From an interrupt event through handler execution, clearing, and recurrence | Trigger the next interrupt source while the handler is running. Count misses and double processing |
| DMA | Buffer ownership, completion notification, length, and address boundaries | Matching of the final memory state, detection of ownership violations |
| Startup | From reset to ROM execution, initialization, and first processing | Compare the ROM program with the instruction retirement trace |
| Error paths | Bus errors, timeouts, and invalid settings | Hardware notifies and software recovers |
| Concurrent operations | Main processing and the handler operate on the same register | Insert an interrupt between read and write operations |

## 5. Priority coverage crosses

| Cross | Errors the test detects |
| --- | --- |
| Each driver step × interrupt arrival | Handling an interrupt that arrives during configuration |
| Clearing an interrupt × simultaneous new cause | Missing a cause (conflict between W1C and hardware set) |
| DMA completion × next start × stop | Notification of old completion, writing to a reused buffer |
| Bus wait × driver timeout | Wait too short, infinite wait |
| Reset × mid-processing | Hardware initialization unknown to software |
| Read width × counter carry | Values read from upper and lower parts at different times |
| Endianness/alignment × buffer boundary | Byte order swap |

## 6. Execution environment stages

Run the same software sequentially in environments with different speeds and visibility.

| Environment | Speed reference | Visibility | Suitable for | Not suitable for |
| --- | --- | --- | --- | --- |
| C on the host and functions that manipulate the bus | Fast | Register access sequence | Early verification of driver procedures | Accurate timing of CPU instructions and interrupts |
| RTL simulation (SoC including CPU) | Slow | All signals | Startup, interrupts, bus details, and debugging | Long software |
| Virtual platform (transaction-level model) | Fast | Registers and functionality | Write software before hardware | Cycle-level contention, RTL bugs |
| Emulation | Middle | Internal signals (depending on sampling settings) | OS boot, long tests | Preparation and compilation time |
| FPGA prototyping | Close to the actual hardware | Limited observation points | Connection to actual external devices, long-duration execution | Internal observation, ASIC-specific circuits |
| Silicon evaluation | Actual hardware | Pins and embedded observation circuits | Actual speed and electrical characteristics | Cause investigation |

When moving to the next stage, decide the following two items.

- **Items to carry over**: Same driver source, same test scenario, same pass/fail criteria. Rewriting for each environment makes it unclear whether discrepancies are due to environmental differences or rewriting differences.
- **Procedure for reverting**: Explain how to reproduce a failure from the fast environment in an environment with better visibility. Record inputs (bus access sequences, interrupt timings, external inputs) to create a fixed simulation test.

This repository executes the top two stages (C on the host and RTL simulation). For a cycle-accurate SystemC model, see [VCI/SoCLib examples](../../examples/local-vci-soclib/README.md). The tests were not run on a transaction-level virtual platform, an emulator, a physical FPGA or silicon.

## 7. Independent expected values and detection results

- Driver tests derive expected values independently from **Final hardware state** (memory contents, outputs, and registers). The driver's own return value is not the reference. Even if the driver returns "success", it is a failure if the memory contents differ.
- Record and cross-check the **Column** of register accesses. Even if the results are the same, performing operations in a prohibited order is a defect.
- For interrupts, count the number of occurrences and the number processed by the handler separately and cross-check them.

| Mutation | Check that detects the fault |
| --- | --- |
| Shift the header address by one | Cross-check driver execution results and generated artifacts |
| Make W1C a normal write | Interrupt clear test |
| The driver does not wait for completion | Final memory state, access sequence |
| The handler performs the clear before removing the cause | Cross-checking of interrupt counts |
| Change the RTL reset value | Readout of reset value, startup test |
| DMA writes one extra length | Guard values outside the buffer |

## 8. Related runnable examples

| Item | Runnable example | Scope |
| --- | --- | --- |
| Generation and cross-checking from the specification | [Generation from SystemRDL](../../examples/local-register-spec/README.md) | 3 registers, limited attributes. Not a general-purpose generator |
| Generated RAL and RTL | [Connection of the generated RAL](../../examples/local-generated-ral/README.md) | Front-door access |
| Verification using RAL | [UVM and RAL](../../examples/local-uvm/README.md), [Hierarchical RAL](../../examples/local-uvm-hierarchy/README.md) | Hand-written RAL, reusable at higher levels |
| C driver | [C driver and DMA](../../examples/local-c-driver/README.md) | Operating RTL from C on the host |
| cocotb | [cocotb](../../examples/local-cocotb/README.md) | APB registers |
| C++ reference model | [C++ reference model](../../examples/local-cpp-reference/README.md) | Streaming FIR filter |
| Simulator differences | [Comparison between Icarus and Verilator](../../examples/local-differential/README.md) | Two executions with the same input |
| SoC booting from ROM | [Image-processing SoC](../../examples/local-image-soc/README.md), [Network SoC](../../examples/local-network-soc/README.md) | CPU, three types of buses, DMA, and interrupt handler |
| Interrupt binding | [APB and interrupts](../../examples/local-apb-irq/README.md), [Interrupt priorities](../../examples/local-priority-irq/README.md), [PLIC-style controller](../../examples/local-plic/README.md), [mtime and mtimecmp](../../examples/local-clint/README.md) | Cause, enable, clear, claim, and complete. Do unnecessary interrupts assert during the 32-bit driver update procedure? For what to check, see [Interrupt verification workflow](interrupt-verification.md). |
| Exclusive access to shared resources | [Hardware semaphore](../../examples/local-hw-semaphore/README.md) | Acquisition and release contention, count fence, interrupt reception window |
| Bus operations from the debug port | [JTAG → APB](../../examples/local-jtag-apb/README.md) | Set up the transfer in one scan, then read the response and error status in the next. |
| DMA | [DMA](../../examples/local-dma/README.md), [Ring DMA](../../examples/local-descriptor-dma/README.md), [DMA ownership](../../examples/local-dma-ownership/README.md), [Stream DMA](../../examples/local-stream-dma/README.md) | From individual binding to ownership |
| SystemC model | [VCI and SoCLib](../../examples/local-vci-soclib/README.md) | Cycle-accurate model |

### Items without examples

| Item | Description | State |
| --- | --- | --- |
| Connecting the reference model via DPI-C | Connecting the C model directly to the SystemVerilog testbench | [Runnable example available](../../examples/local-dpi-model/README.md). Passing X through a four-state simulator has not been exercised. |
| Formal verification of registers | Generate properties per field attribute from the specification and prove them | [Runnable example available](../../examples/local-register-formal/README.md). Generates properties from SystemRDL and finds generator errors with a hand-written table of expectations |
| Embedded RAL sequences | Tests for reset values, bit-level writes, and accesses, and their exclusions | [Runnable example available](../../examples/local-uvm-reg-sequences/README.md). Separates the defects that the built-in sequences find from those they miss |
| Transaction-level virtual platform | Run the same driver on the TLM model and RTL and compare | [Runnable example available](../../examples/local-tlm-platform/README.md). TLM time is intentionally coarse |
| Scenario reuse | Generate block-level stimuli and SoC-level C tests from a single scenario model | [Runnable example available](../../examples/local-portable-scenario/README.md). The SoC side is an instruction stream, not C. Does not execute the PSS language |
| Secure boot | Verify the image via ROM. | [Runnable example available](../../examples/local-secure-boot/README.md). Confirm that hardware gates stop even an incorrect ROM. |
| Bring-back from prototype and silicon. | Flow to on-chip trace and fixed-input testing. | [Runnable example available](../../examples/local-trace-buffer/README.md). Procedure is [Prototyping and post-silicon validation](prototyping-and-post-silicon.md). Not executed on the actual hardware. |

## 9. Additional checks for a production implementation

| Additional checks | Description |
| --- | --- |
| Actual software | Product drivers, bootloaders, and OS. Execute separately from test code |
| Long-duration execution | Startup, load, and continuous operation on emulation and FPGA |
| Interrupts and timing | Worst-case response time, nesting, and misses under high load |
| Power management | Software save/restore and entry/exit from low power ([Low-power verification](low-power-verification.md)) |
| Recovery from errors | Inject hardware errors and verify that software recovers |
| Version alignment | Mapping table of hardware version, register specification version, and software version |
| Debugging means | Tracing, debugger connection, and information available upon failure |

## 10. Primary sources

- [SystemRDL 2.0](https://www.accellera.org/downloads/standards/systemrdl): Register description language. [PeakRDL-regblock](https://peakrdl-regblock.readthedocs.io/): Public generator that creates RTL from SystemRDL.
- [cocotb documentation](https://docs.cocotb.org/): Python-based testbench.
- IEEE Std 1800.2 (UVM): Register abstraction layer definition. The text of the standard is not reproduced here.
- IEEE Std 1666 (SystemC): SystemC definition including TLM-2.0. The text of the standard is not reproduced here.
- [OpenTitan register generation tool](https://opentitan.org/book/util/reggen/): Public example that creates RTL, headers, documentation, and RAL from a single description.
- [Checking for gaps in the verification plan](verification-gap-review.md): Positioning of system-software integration (SCOPE-SYSTEM-SW).
