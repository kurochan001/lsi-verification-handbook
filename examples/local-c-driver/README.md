# Verifying a C driver and DMA RTL together

[日本語](README.ja.md)

Configure and start [Existing DMA RTL](../local-dma/README.md) via APB from the driver compiled with C11, and verify completion, interrupt, error, and recovery. Do not include C code as mere description; link the generated object file to the Verilator executable.

## Execution path from C to RTL

The host-executed C MMIO callback drives APB signals and connects the DMA's AXI requests to the C++ memory model.

```mermaid
flowchart LR
  accTitle: Execution path from C to RTL
  accDescr: The host-executed C MMIO callback drives APB signals and connects the DMA's AXI requests to the C++ memory model.
  C["C driver"] --> H["read32, write32"] --> A["APB signals"] --> U["DMA RTL"]
  U -->|&quot,AXI4&quot,| M["C++ byte memory"]
  U --> S["Cross-check status and IRQs"]
  M --> S
```

Not configured to execute CPU instructions or interrupt exceptions. Link C objects to the Verilator executable.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| submit and wait | Set word count and distinguish termination type | APB operations and STATUS |
| Abort after timeout | Drain issued requests before copying the next one | abort, re-execution, and all memory |
| IRQ ACK | Check and clear pending | Pending and IRQ output |

## Configuration and contract

`dma_submit` sets the source and destination byte addresses and **Word count**. `dma_wait` polls STATUS and distinguishes between normal, hardware error, abort, and software timeout. max_poll is the number of state reads, not real time or clock counts.

`dma_abort` issues a command, `dma_irq_enable` masks the output, and `dma_ack_irq` checks and clears pending. Cross-check the interrupt output and pending to call the C ACK function, but this is not a test that enters a CPU interrupt exception.

C++ converts MMIO to actual APB cycles and drives an 8 KiB reference memory that receives AXI requests. The initial values are patterns per address. Cross-check the request address, ID, boundary, W data/strobe/LAST, copied word count, and all memory after completion. Do not read the DUT internal state to create expected values.

## Tests

The fixed tests cover normal copies, 4 KiB boundaries at the source and destination, zero length, misaligned requests, R errors, interrupt masking, and ACK. In the timeout test, AR acceptance is stopped, C-side timeout is confirmed, and an abort is issued. After that, AR acceptance is resumed, pending requests are completed and drained, and then the next copy is performed on the same circuit. This is not recovery by replacing the state with success via reset.

The random test varies copy length, address, initial value, and requester-side waiting. [Requirements catalog](requirements.json) lists 3 requirements and 8 targets. In the four types of negative tests, **C code side** is subjected to errors such as wrong unit for word count, misreading busy as done, wrong IRQ clear destination, and returning an error as success. This is a separate plan from the four types of mutations in the DMA RTL.

## Run the example

Use POSIX, Python 3.10 or later, a C/C++ compiler, make, and Verilator. No additional Python packages are required.

```sh
python3 examples/local-c-driver/run.py
python3 examples/local-c-driver/run.py --profile nightly
python3 -m unittest discover -s examples/local-c-driver/tests -v
```

The configuration is `host-c`. smoke runs 8 fixed scenarios plus 24 copies × 1 seed in a normal run; nightly runs 8 fixed plus 200 × 3 seeds in a normal run. The fixed timeout, abort, and resume scenarios have start twice. checks is the number of scenarios; JUnit has 7 or 9 items.

[Common host runner](../local-host-common/README.md) saves the C compilation command and object file, Verilator build, inputs, VCD, counts, requirement coverage, and results. Including tests of the C standalone API, there are 4 self-tests.

Does not include verification of CPU instructions, OS, real MMIO memory attributes and barriers, cache coherency, delivery of interrupts and exceptions, or real hardware drivers. An example of executing C on the host to cross-check the access procedure to the RTL.
