# Integrating memory and AXI4-Stream DMA

[日本語](README.ja.md)

Connect the new DMA's memory side to the existing [AXI4 RAM](../local-axi4/README.md), and its output side to the existing [Stream FIFO](../local-axis/README.md). Execute one transfer each from memory to stream (MM2S) and from stream to memory (S2MM).

## Data path and transfer contract

```mermaid
flowchart TD
  accTitle: Two-way transfer between memory and stream
  accDescr: Select one direction with a single start, and compare the valid byte count and packet termination.
  M["AXI4 RAM"] -->|&quot,AR·R&quot,| D["DMA: MM2S"] --> F["Existing Stream FIFO"] --> C["Receive and independent comparison"]
  S["Transmitter-side model"] --> R["DMA: S2MM"] -->|&quot,AW, W, B&quot,| M
```

The two paths in the figure do not start simultaneously. 32-bit, word-aligned start address, 0 to 32 bytes. AXI is set to INCR, 1 beat, SIZE=2, read ID=1, write ID=2, with one incomplete memory access. Initialization and reset are performed collectively for the DMA, FIFO, and RAM.

| Scenario | Operation of this textbook | Remaining scope to verify |
| --- | --- | --- |
| End of MM2S | Generate lower contiguous TKEEP and TLAST from remaining byte count | Compare only valid bytes with received data |
| End of S2MM | Check planned TKEEP and TLAST and reflect in WSTRB | Invalid lanes maintain previous values |
| R error | Stop without outputting that beat | Beats previously passed to the FIFO are discarded |
| B error | Error termination | Remains in RAM up to the current write |
| Invalid TKEEP and TLAST | Stops without writing the accepted invalid beat | Only the previous completed portion remains |

S2MM allows only contiguous lower TKEEP corresponding to the length and does not perform repacking of sparse TKEEP. Uncompleted source presentations after an error are held until the next coordinated reset. Incomplete packets are not counted as normal completion packets, and the remaining FIFO beats are cross-checked independently.

Python calculates the number of remaining output/write bytes from the error location and direction. SV compares the actual AR/AW addresses, IDs, and lengths, W data and WSTRB, output KEEP/LAST/valid bytes, status/IRQ, and all RAM. Count AW and W independently. At completion, also check the AR, R, AW, W, and B handshake counts for each direction and the input and output counts on the stream. Abnormal completions that occur without receiving a B response are also detected. R/B errors are injected into the actual RAM responses.

## Examples of a 5-byte transfer and W-first

In a 5-byte transfer with a start address of `A`, two 32-bit beats are used. Only the low byte is valid in the second beat. The table shows values for normal transfers; for MM2S, it cross-checks TKEEP and TLAST, and for S2MM, it cross-checks the input TKEEP and TLAST with the memory-side WSTRB.

| Beat | Memory address | Valid byte lane | TKEEP / WSTRB for S2MM | TLAST |
| --- | --- | --- | --- | --- |
| 0 | A | 0, 1, 2, 3 | `1111` | 0 |
| 1 | A＋4 | Only 0 | `0001` | 1 |

In the second beat of S2MM, do not modify RAM from A+5 to A+7. In MM2S, do not count the data of those three lanes as valid data.

```mermaid
sequenceDiagram
  accTitle: Test that accepts W before AW in S2MM
  accDescr: The test buffer holds W first, passes AW and the held data to the actual RAM, and then returns a B response to the DMA.
  participant D as Stream DMA
  participant A as Test buffer
  participant M as AXI4 RAM
  D->>A: Present and accept W
  Note over A: Hold W data and attributes
  D->>A: Accept AW (after W acceptance)
  A->>M: Transfer and accept AW
  A->>M: Transfer and accept the held W
  M-->>D: Accept B response
  Note over D: If <br/> the final step, complete
```

The figure shows one memory access; the signal assertion start time and wait cycles are omitted. The acceptance of AW and the transfer of AW to RAM represent the same handshake at two boundaries. The DMA presents AW and W independently, and the test buffer creates the acceptance order. An implementation that completes before the B response fails the cross-check of the number of responses during the period when done is asserted (`STREAM_RESPONSE`). In MM2S, the beats output to the Stream are also cross-checked with the same label against the R that has been received. A design that sends `rdata` observed while `rready` is 0 to the stream fails: it emits the beat before accepting the R-channel response. For fixed operations, include transfers that exceed the memory boundary in both directions and verify that they are rejected.

## Run the example

```sh
python3 examples/local-stream-dma/run.py --out artifacts/stream-dma
python3 examples/local-stream-dma/run.py --profile nightly
python3 -m unittest discover -s examples/local-stream-dma/tests -v
```

Use [Shared procedure](../local-common/README.md). There are two configurations: one with a FIFO depth of 2 and no wait, and another with a FIFO depth of 4 and periodic reception stops for AR, AW, and W. In S2MM, accept W first with a one-beat test buffer, and also execute cases where AW and the held W are passed to RAM afterward. B responses are returned from the actual RAM. Add 18 fixed operations to smoke18 operations and nightly120 operations × 3 seeds, requiring 13 targets each. There are four types of mutations: KEEP, LAST, WSTRB, and data. 14/18 JUnit cases and seven checks.

The basic Stream signals refer to [AMD description](https://docs.amd.com/r/2023.1-English/ug1393-vitis-application-acceleration/Streaming-Interfaces), and the memory-side signals refer to [Arm AXI specification](https://documentation-service.arm.com/static/602a9df190ee6824a1e02b98). Compliance with commercial DMA implementations, register placement, all attributes, large bursts, and full-duplex operation is out of scope.

## Verification supplemented during review (2026-11-21)

The testbenches up to that point did not check the correspondence between the `rready` issued by the DMA and the cycles in which the DMA actually fetches data. In a working copy of the RTL, we inverted `rready` so that it was 0 only while waiting for a read. Nightly still passed because the RAM held both `rvalid` and the data. By adding the above cross-checking, we confirmed that the fixed scenario detects this error with `STREAM_RESPONSE`. The error of inverting `bready` is also detected by the existing completion-time cross-checking.

Changes that always set `rready` and `bready` to 1 also pass this test. R and B arrive only after the DMA has passed the request. At that point, the DMA is always in a response-waiting state, so there is no rule violation and the result does not change. No additional checks have been added.

The totals remain 14/18 JUnit cases, 13 goals, and seven self-tests. With the Icarus Verilog 14.0 development version, the smoke tests (seeds 17, 3, and 8) for two configurations and the nightly build passed. Not executed in kirimasim.
