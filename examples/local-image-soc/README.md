# An image processing SoC with a CPU, ROM, RAM, and three buses

[日本語](README.ja.md)

The RV32I CPU boots from ROM, creates an image in RAM, and configures the Sobel IP with line memory via APB. The IP reads and writes the image using AXI4 DMA, and issues an interrupt after the final write response. The CPU returns from the handler and checks all output pixels.

The individual IP connects to [Sobel example in the image processing field](../local-image-sobel/README.md), and the learning and verification plan connects to [Image processing verification](../../docs/method/image-processing-verification.md). Unlike [Aggregation of 7 existing SoC-related examples](../local-soc-regression/README.md), this example is a single SoC with RTL actually connected.

## Connections and the role of buses

```mermaid
flowchart LR
  accTitle: Small-scale SoC with a ROM-boot CPU and an image processing accelerator
  accDescr: The CPU reads ROM via a dedicated instruction port, and uses AHB-Lite for data access. Connects from AHB to shared RAM and APB control registers, and the Sobel IP's DMA also connects to the same RAM via AXI4. Completion of processing is notified to the CPU via an interrupt.
  ROM["4 KiB ROM<br/>Firmware"] -->|Instruction| CPU["RV32I CPU"]
  CPU --> AHB["AHB-Lite<br/>CPU data accesses"]
  AHB --> RAM["4 KiB shared RAM"]
  AHB --> BR["AHB–APB bridge"]
  BR --> CSR["APB control register"]
  CSR --> IP["History for 2 lines<br/>3×3 Sobel"]
  IP <--> DMA["AXI4 DMA<br/>1–4 beat INCR"]
  DMA <--> RAM
  CSR -->|Completion and error IRQ| CPU
```

The CPU reuses [Existing 5-stage RV32I core](../local-riscv-iss/README.md) and [Instruction decoder](../local-riscv-decoder/README.md), and uses `TRAPS=1` for external interrupts and MRET. The instruction fetch uses a Harvard architecture directly connected to ROM. The CPU data port connects from the new adapter to AHB-Lite.

| Connections | Scope executed in this example |
| --- | --- |
| AHB-Lite | 32-bit aligned LW/SW, one NONSEQ/SINGLE each. Address phase and data phase, wait, 2-cycle ERROR |
| APB | setup/access, wait, error response, control register and W1C |
| AXI4 | 32-bit aligned INCR, 1 to 4 beats, ID 0, up to 1 read and 1 write each. Independent handshaking of AW/W/B and AR/R |
| Shared RAM | The CPU and DMA share the same RAM. When an AXI write is accepted, the CPU side is stalled. |

This is a limited configuration of AXI4 that has LEN, SIZE, BURST, ID, and LAST, rather than AXI4-Lite. The example does not cover every burst type, large numbers of outstanding transfers, reordering across IDs or full AMBA conformance. Combine with [Individual bus example](../README.md#buses-registers-and-addressing) for the broad conditions of the standard.

## Address map and pixel layout.

| CPU address. | Description |
| --- | --- |
| `0x0000–0x0fff` | ROM. Instruction fetch and AHB data read are supported. Writes result in ERROR. |
| `0x1000–0x1fff` | Shared RAM. Initialized to 0 on reset. |
| `0x40000000–0x400000ff` | APB image processing registers. Undefined offsets result in ERROR. |
| Others | AHB 2-cycle ERROR. |

Input image uses `0x1000`, output uses `0x1400`, CPU concurrent access uses `0x1800`, and completion signature uses `0x1ffc`. Place in the lower 8 bits of one 32-bit aligned slot per pixel. This is not an example that optimizes actual 8-bit packed transfers.

The CPU initializes the output slot with `0xa5a50000`. Since the DMA rewrites only the pixel with `WSTRB=0001`, the fact that the upper 3 bytes are preserved can be confirmed by RAM readback and CPU LW.

## APB register and start condition

| Offset | Name | Behavior |
| --- | --- | --- |
| `0x00` | CTRL | Write 1 to bit 0 to start. Writes during busy are errors |
| `0x04` | STATUS | bit 0 busy, bit 1 done, bit 2 error. done/error are W1C |
| `0x08` | SRC | Start of the input image. Changes during busy are errors. |
| `0x0c` | DST | Start of the output image. Changes during busy are errors. |
| `0x10` | IRQ_MASK | Allow done/error notification at bit 0. Changes during busy are errors. |
| `0x14` | SHAPE | Read-only. Upper 16 bits are H, lower 16 bits are W. |

At startup, check that SRC and DST are 4-byte aligned, that the entire frame fits in RAM, and that the input and output do not overlap. If invalid, do not start DMA and hold error. If IRQ is enabled, issue an error interrupt. APB illegal accesses do not write to registers.

Because the CPU core data interface has no access fault input, AHB ERROR is not converted to a CPU access fault exception. Hold in the adapter's `bus_fault` and cross-check in the testbench. Distinguish between interrupt and bus error handling.

<a id="ファームウェアと完了の順序"></a>

## Firmware and completion order

[`firmware.py`](firmware.py) creates ROM instruction words with the existing RV32I assembler. A RISC-V C compiler is not required. The testbench initializes only the ROM image; RAM image preparation, register setup, start, release, and result verification are performed using actual CPU instructions.

1. Boot from ROM, read the ROM start address via AHB, and verify the contents.
2. Write the input image and sentinel values for the output to RAM.
3. Set SRC/DST and IRQ enable, and start processing.
4. The CPU continues to read and write to a different RAM area. Even if stalled due to contention with DMA, do not cause duplicates or omissions. The testbench checks both the number of retired stores and the final RAM value for an exact match against their expected values.
5. DMA reads the image and writes back the Sobel results.
6. **Do not complete with only the final W beat; issue done/error and IRQ after accepting the final B response.**
7. The handler saves STATUS, clears it with W1C, and returns with MRET.
8. On normal completion, the CPU reads all pixels with LW, compares them to expected values, writes a success signature, and stops with EBREAK.

The signature is `0x600d600d` during normal operation and `0xbad0bad0` when firmware comparison fails. In addition to the signature, the pass criteria cover every AXI pixel, RAM readback for each frame, CPU comparison and interrupt counts, and the instruction retirement trace for the ROM.

RAM is uncached. CPU data accesses complete one at a time. These results do not verify cache maintenance on a real CPU or general memory consistency.

## Scenarios, observation goals, and intentional misimplementations

| Scenario | Actions to verify |
| --- | --- |
| boot / random | Process two consecutive frames starting from ROM boot. Reconfigure to a different image and compare all pixels. |
| irq-during-read | Read APB SHAPE in a wait loop and receive the completion IRQ while a slow load is on the bus. The handler reads STATUS to return. |
| read-error / write-error | Inject SLVERR into RRESP/BRESP and notify error instead of done. |
| invalid-config | Reject 9 configurations including SRC/DST misalignment, RAM lower/upper bound overflows, and overlaps in both directions, and verify that the DMA count is zero. In the rejection case where IRQ_MASK is set to 0, verify that no IRQ is issued and only STATUS changes. Also verify subsequent normal execution. |
| bus-errors | Reject ROM writes, unassigned addresses, SHAPE writes, reads/writes at undefined offsets, and SRC/DST/IRQ_MASK changes and restarts during busy. Cross-check AHB/APB error counts with exact match, maintaining normal processing and original settings |
| relocated-up / relocated-down | Use nondefault SRC and DST addresses, place the regions next to each other with one ending at the top of RAM, and exercise both region orderings. |
| read-error-mid / -last, write-error-mid / -last | Inject SLVERR in only one instance, either in the middle or at the end, and notify error just like all response errors |
| reset-read / reset-write | Reset the entire system during read or write, cancel the incomplete transfer, and restart from ROM |

Response error injection uses a RAM model that changes the response code while retaining the data. The DMA drains the operations it has already accepted, waits through the final response, and then reports the error. No guarantee is provided that the output is correct during general errors. Write rollback is also not performed. Error firmware does not adopt the output as a success result.

The global reset simultaneously resets the CPU, bridge, DMA, and RAM. Deassertion to the CPU is synchronized in two stages. RAM data is also discarded, and incomplete transactions are not added to normal completion. Resets affecting just one side, reset-domain crossings and multi-clock verification are outside the scope of this example.

[Requirements catalog](requirements.json) lists 5 requirements and 37 observation targets. The testbench checks bus stability, LAST, accepted transfer counts, addresses, pixels, and completion order. Only `COVER` records from normal runs count toward coverage targets. The example collects neither native covergroup database results nor code coverage and does not formally prove the entire SoC.

Between the CPU and the AHB adapter, verify every cycle that an issued access is held until its response arrives (`SOC_CPU_HOLD`). Because the adapter cannot cancel a transfer issued to the bus, when the CPU withdraws an access due to an interrupt, its response reaches the next access. Count the number of times the CPU holds an access while an interrupt is enabled and pending, as `irq/waits-for-access`. If this overlap is left to the seed, mutation 5 survives in seeds where the interrupt arrives between accesses. Therefore, in the execution of `irq-during-read` and mutation 5, the testbench halts the write of the last pixel until the CPU waits for the RAM access. Thereafter, make the CPU wait for one cycle for the interrupt to become pending. Verify the detection missed previously in seeds 21, 777, and 90210 using [Self-tests](tests/test_seed_independent.py).

| Mutation | Faulty implementation | Detection label |
| --- | --- | --- |
| 1 | Shift the CPU's AHB address by one word | `SOC_AHB` |
| 2 | Shift the APB register offset | `SOC_APB` |
| 3 | Introduce errors in the Sobel coefficients | `SOC_PIXEL` |
| 4 | Issue the completion IRQ before the final B response | `SOC_COMPLETION` |
| 5 | The CPU retracts the access issued to the bus via an interrupt | `SOC_CPU_HOLD` |

## Execution, configuration, and evidence

Use Python 3.10 or later, Icarus Verilog, and vvp. No additional packages are required.

```sh
python3 examples/local-image-soc/run.py --out artifacts/image-soc-smoke
python3 examples/local-image-soc/run.py --profile nightly --out artifacts/image-soc-nightly
python3 -m unittest discover -s examples/local-image-soc/tests -v
```

| Configuration | Image | AHB memory wait | APB wait | Final AXI burst |
| --- | --- | --- | --- | --- |
| `w5h5-wait0` | 5×5 | 0 | 1 | 1 beat |
| `w7h5-wait2` | 7×5 | 2 | 3 | 3 beats |

Add per-channel RAM model wait times to this. Delay the B response by at least 5 cycles after the last W acceptance, and verify the notification order. A complete frame transfer includes both a 4-beat normal burst and a short tail.

Smoke uses 1 seed, nightly uses 3 seeds of random images. JUnit reports 44 smoke cases and 48 nightly cases. There are 16 self-tests. W1C on the same edge as completion cannot be targeted in firmware, so it is verified with [Block-level testbench](tb/dma_status_tb.sv). done and error take priority over W1C. A mutant that lets W1C win fails with `DMA_STATUS_LOST`. These items do not count toward either the pixel total or the request total.

Filled in the test gaps found in the 2026-11-21 review.

- **Memory-side ready**: The memory accepts only one request per direction. Since the DMA does not output the next address while incomplete, the conditions for lowering `arready`, `awready`, and `wready` had not been checked until then. Added a check (`SOC_AXI_READY`) to the SoC testbench that address ready is 0 while read bursts or write responses are incomplete, and `wready` is 0 outside bursts. Removing any one of the three ready conditions in the working copy causes the smoke test to fail.
- **DMA error conditions**: The memory within the SoC does not return incorrect BIDs or extra R beats. Therefore, the standalone block testbench was augmented with an injection that corrupts the ID of an intermediate or final B response (`+BID_AT`) and an injection that returns one extra apparent correct R beat after the final beat (`+EXTRA_R`). Two self-tests verify that each condition independently signals an error. Removing either condition from the RTL must make the test fail with `DMA_STATUS_LOST`. This verification is performed only by self-tests and is not included in the `run.py` JUnit (44/48 tests).
- **Comparison writing style**: Locations where DUT signals were compared using `!=` were changed to `!==` to avoid missing X values.


Each case saves the input, expected, and ROM images and their hashes, the instruction retirement log, the VCD, RAM readback for every frame, and the verdict. Python independently rechecks every word of RAM and the counts of CPU comparisons, IRQs, and resets. Refer to [Provenance and verification record](../../PROVENANCE.md#image-soc-20261101) for the fixed conditions and verification results of the execution example.

Perform ISS comparison of all CPU instructions in [Existing CPU example](../local-riscv-iss/README.md). The retirement trace in this SoC example checks correspondence with the ROM, external interrupts and MRET. It does not compare execution instruction by instruction with a SoC-specific ISS. OS, MMU, cache, densely packed images, real cameras or displays, FPGA, and real silicon are out of scope.
