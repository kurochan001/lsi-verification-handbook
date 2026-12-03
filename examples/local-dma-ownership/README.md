# DMA ring ownership, completion handoff, and reuse

[日本語](README.ja.md)

Connects host publish/reclaim commands, internal descriptor RAM, and the existing [Ring control](../local-descriptor-dma/README.md), [DMA core](../local-dma/README.md), and [AXI4 RAM](../local-axi4/README.md). This material prevents double publishing and double execution in the same slot, and verifies adding descriptors during processing and reusing them after a lap.

## Ownership and host operations

```mermaid
stateDiagram-v2
  accTitle: Descriptor slot ownership
  accDescr: The host publishes, the DMA acquires and completes, and re-publishing is prohibited until the host reclaims.
  FREE --> OWNED: Stores src, dst, and words in publish
  OWNED --> BUSY: Execute the head descriptor
  BUSY --> DONE: Record normal and error completions
  DONE --> FREE: reclaim
```

Depth is 2 or 4; the head starts at 0. Return descriptors to the existing ring control as actual AXI read responses from internal RAM, and pass AXI requests for copies to external RAM. Descriptor reads are distinguished by ID=0 and data reads by ID=1, so copies can be made even if the source of external data overlaps with the internal descriptor address range (6144 to 6144 + 16 × depth − 1). The CPU does not rewrite descriptors on shared DRAM. Cache maintenance, memory barriers and execution of actual CPU instructions are outside the scope.

| host_op | Operation | Rejection conditions and side effects |
| --- | --- | --- |
| 1 | Publish to FREE | Reject if not FREE or out of range; maintain the descriptor |
| 2 | Reclaim DONE | Reject anything other than DONE Return to FREE upon acceptance |
| 3 | doorbell | Enable execution and continuously process OWNED at head |
| 4 | IRQ ACK | Clear notifications Maintain ownership and completion counts |

The host completes the command on an edge where valid and ready are asserted, and checks the error at that point. After enabling via the doorbell, it waits if the head is not yet published, and resumes when it is published. It does not skip the head to process a rear OWNED descriptor first.

`retired` is an 8-bit counter indicating the number of returned descriptors including errors, wrapping at 256. Each slot maintains its own error, and returns DONE even in the presence of errors. It advances to the next descriptor, which can be reused through collection and republishing. The IRQ becomes pending on each return and is held until ACK.

## The difference between completion notification and slot collection

IRQ ACK clears the notification. Reclaim returns the slot to the software. The following is an example of a single slot where other completions and ACKs do not overlap, assuming execution via doorbell is enabled.

```mermaid
sequenceDiagram
  accTitle: From publication to completion notification, recovery, and republishing
  accDescr: After DMA completion the slot remains in the DONE ownership state. Acknowledging the IRQ alone does not make the slot available for publication.
  participant H as Host
  participant R as Ownership ring
  participant D as Existing DMA and RAM
  H->>R: publish(src, dst, words)
  Note over R: FREE → OWNED
  R->>D: Copy start with the head descriptor
  Note over R: From OWNED<br/>to BUSY
  D-->>R: Normal or error completion
  Note over R: From BUSY to DONE<br/>Increment retired<br/>Set IRQ
  H->>R: IRQ ACK
  Note over R: Clear IRQ<br/>Maintain DONE
  H->>R: reclaim
  Note over R: DONE → FREE
  H->>R: Publish the next descriptor
  Note over R: FREE → OWNED
```

| At the time of confirmation | Slot ownership | IRQ | Re-publish |
| --- | --- | --- | --- |
| After initialization | FREE | 0 | Accept |
| After publication and before acquisition | OWNED | 0 | Reject |
| During copy | BUSY | 0 | Reject |
| After completion | DONE | 1 | Reject |
| After IRQ ACK | DONE | 0 | Reject |
| After reclaim | FREE | 0 | Accept |

Even on error completion, return to DONE. Do not determine success or failure based solely on IRQ; cross-check the slot's error and copy results. After enabling execution, merely returning to FREE does not trigger re-execution; acquire the re-published OWNED descriptor.

## Independent verification

Python calculates the final memory checksum from the published src, dst, words, and descriptors that result in errors. SV also compares rejection responses, ownership, head and return counts, per-clock IRQs, actual AXI addresses, lengths, and data, and all 8192 bytes. Do not generate expected values from the DUT's memory. Initial data depends on the high address bits as well, so regions 256 bytes apart have different patterns and a missed copy is visible.

Fixed cases cover reclaiming a slot before publication, an invalid command or slot, duplicate publication or reclamation, adding work while busy, reusing slots across two or three trips around the ring, an invalid source address, IRQ ACK, coordinated reset while active, and overlapping source and internal descriptor address ranges. 11 targets per configuration. Detects four types of mutations: ownership bypass, missing collection, incorrect head update, and data corruption in actual copies.

```sh
python3 examples/local-dma-ownership/run.py --out artifacts/dma-ownership
python3 examples/local-dma-ownership/run.py --profile nightly
python3 -m unittest discover -s examples/local-dma-ownership/tests -v
```

Using [Shared procedure](../local-common/README.md), smoke is fixed at 12 operation sequences, and nightly adds 4 fixed sequences to 60 sequences × 3 seeds. 14/18 JUnit cases and six checks. The copies executed are 1–4 words each in non-overlapping regions, and do not verify any shared memory ownership protocol or dynamic tail pointer.

The 2026-11-21 review found that both the owner state (`owners`) and the completion count used `!=` for comparison, allowing an X value to pass the check. Fixed `!==` to not miss X, and confirmed that smoke, nightly, and self-tests pass. The count does not change.
