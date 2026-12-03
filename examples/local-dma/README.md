# DMA integration with APB, AXI4, and interrupts

[日本語](README.ja.md)

This is a local exercise in which an AXI4 master performs a memory copy configured via APB and notifies completion via an interrupt. Connect the new DMA RTL and [Existing AXI4 RAM](../local-axi4/README.md) in practice.

## Flow of configuration, copy, and notification

After APB configuration, complete a read burst and then a write burst in order, and finally cross-check the status and interrupt.

```mermaid
flowchart LR
  accTitle: Flow of configuration, copy, and notification
  accDescr: After APB configuration, complete a read burst and then a write burst in order, and finally cross-check the status and interrupt.
  A["Configure src, dst, and length via APB"] --> S["start"] --> R["AXI read: ID 1"]
  R --> W["AXI write: ID 2"] --> B["Accept B response"]
  B --> N{"Remaining?"}
  N -- "Yes" --> R
  N -- "No" --> E["done, IRQ pending"]
```

Overview of normal copy. Handle zero length, invalid requests and R/B errors according to the termination policy specified here. Writes already committed are retained.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Copy near boundary | Split at 4KiB boundaries for both src and dst | AR, AW, beat count |
| Abort during read | Discard the read and do not write the data | Remaining range and end state |
| Abort during write | Complete the current write up to the B response | All RAM and IRQ |

## Specification

Handles **Non-overlapping** regions within 32-bit word alignment, 0 to 32 words, and 8 KiB. An INCR burst consists of up to 4 beats and is split to align with 4 KiB boundaries for both the source and destination. The read ID is 1 and the write ID is 2. Read an entire burst, issue its write, and wait for the B response before proceeding to the next burst. The implementation does not issue multiple bursts concurrently.

APB uses no wait states and has the following relative addresses.

- 0x00/0x04/0x08: source byte address, destination byte address, and word count. Changes during execution are errors.
- 0x0C COMMAND: bit0=start, bit1=abort, bit2=IRQ clear. Asserting start during an operation is an error, as is asserting start and abort together.
- 0x10 STATUS (R/O): bit0=busy, bit1=done, bit2=error, bit3=aborted, bit4=IRQ pending.
- 0x14 IRQ_ENABLE: bit0 masks the output. pending is retained even while masked.

Zero-length transactions complete normally without bus transfers; misaligned, overlapping, out-of-bounds, and oversized transactions do not issue to the bus and complete with an error. Both set done and IRQ pending. The complete, error, and aborted states are retained until the next start and are not cleared by IRQ clear alone.

abort does not cancel accepted AXI transactions. If waiting for AR or reading, the read burst is completed and the transaction ends; the data is not written. If waiting for AW or writing, complete and exit after finishing the current write and B response. Do not revert already written content. On a read error, receive all remaining R beats and exit; on a write error, already reflected writes remain.

## Checks

The testbench performs actual setting, start, status read, abort, and IRQ operations via APB. The independent request model predicts the number of transfers and splits, and the range of writes that should remain. The checker compares accepted AR/AW addresses, IDs and lengths, W data, WSTRB and WLAST, signal stability during stalls, and final status. Read back and confirm that status remains after IRQ clear and that rejected writes do not change set values. Set different patterns for each address in the RAM initial values via backdoor, and cross-check all 8192 bytes after completion. Changes other than the copy destination are also failures.

Fixed cases cover normal copies, zero length, bursts split at source or destination boundaries, R/B errors, abort before a read or write, rejected configuration changes while busy, rejection of simultaneous start and abort, reset and rerun while waiting for AR, and IRQ masking, unmasking, and clearing. Errors are injected by adding SLVERR to the RAM response. Random verification modifies length, address, initial data, error, abort, reset, and IRQ mask.

Two configurations, `no-stall` and `request-stalls`, where the latter periodically stops accepting AR/AW/W. The RAM has gaps between R beats. The DMA applies no backpressure when it is ready to accept an R or B response. The test does not explore arbitrary backpressure from the receivers on the R and B channels.

The stop of acceptance is generated from the testbench counter. Updating this counter with a blocking assignment causes the value observed by the DUT and RAM at the same edge to change depending on execution order. The change on 2026-11-07 is documented in [Fix to non-blocking assignment](../../PROVENANCE.md#testbench-race-fix-20261107). Before and after the fix, the smoke generation files and inspection outputs are the same.

[Requirements catalog](requirements.json) has 4 requirements and 12 goals. Cross-check start, AR/AW bursts, R/W beats, and completion counts. The four types of mutations are missing boundary splitting, W data inversion, missing IRQ pending, and incorrect advancement of the transfer destination. Scheduled labels and non-zero exit are required.

## Run the example

Execute from the root according to [Shared procedure](../local-common/README.md).

```sh
python3 examples/local-dma/run.py
python3 examples/local-dma/run.py --profile nightly
python3 -m unittest discover -s examples/local-dma/tests -v
```

smoke uses 24 commands × 1 seed; nightly uses 200 × 3 seeds. The fixed 18 cases are in a separate category. Includes a maximum length of 32 words, 33 words exceeding the maximum, a setting where the transfer destination is out of bounds, and a setting where only the transfer destination is not aligned to a 4-byte boundary. Each of the six rules for rejecting a start has a directed case that violates that rule alone. The rules cover source and destination boundaries, length, source and destination ranges, and overlap. One vector issues one command, and the reset test issues another start that is discarded. Across both configurations, JUnit reports 14 smoke cases and 18 nightly cases.

CPU and real driver, cache coherency, virtual addresses, overlapping regions, unaligned copies, transfers across clock domains, post-synthesis timing, and formal verification of the entire DMA are out of scope. The APB register behavior, handling of aborted transfers and extent of the effects that remain after an error are specific to this example. The AXI rules refer to [Arm IHI 0022E](https://documentation-service.arm.com/static/5f915b62f86e16515cdc3b1c).

## Next combination examples to try

[Ring descriptor DMA](../local-descriptor-dma/README.md) reuses this DMA core unchanged to verify descriptor fetches from memory, ring traversal, errors, aborted transfers and IRQs. [Cache and DMA](../local-cache-dma/README.md) is another small-scale model that handles visibility via clean/invalidate. The latter is not an example connecting the main AXI DMA or a real CPU cache.

On 2026-11-21, it filled in test gaps found during review. There is no fixed case where only the transfer destination is misaligned to a 4-byte boundary (previously, `dst=4` rows were rejected due to overlap with the transfer source), and smoke and nightly tests passed even on circuits where the destination boundary check was removed. By adding rows for non-overlapping addresses (`dst=258`) and removing this check in a working copy of the RTL, it is confirmed that the fixed case fails with `DMA_COUNT`. The JUnit count and target number remain unchanged.
