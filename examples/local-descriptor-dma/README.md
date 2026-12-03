# Integrating ring descriptors with an existing DMA engine

[日本語](README.ja.md)

The new ring controller reads descriptors via AXI4, sets [Existing APB DMA](../local-dma/README.md), and performs the copy. Descriptor fetch and copy read operations share the same [AXI4 RAM](../local-axi4/README.md) in series.

## From descriptor fetch to copy completion

Read a 4-word descriptor from the ring position, configure the existing DMA, then advance to the next position based on the result.

```mermaid
flowchart TD
  accTitle: From descriptor fetch to copy completion
  accDescr: Read a 4-word descriptor from the ring position, configure the existing DMA, then advance to the next position based on the result.
  S["start: head, count"] --> F["Fetch descriptor via AXI"] --> V{"Are fetch and flags normal?"}
  V -- "Yes" --> A["Configure and start the existing DMA via APB"] --> D["AXI copy and status read"]
  D --> C{"Normal completion with remaining items?"}
  C -- "Yes" --> N["Advance the ring position"] --> F
  V -- "No" --> E["Notify stop, status, and IRQ"]
  C -- "No" --> E
```

The figure omits pre-checks for zero items and invalid inputs. Abort leaves issued requests in flight. They drain according to the rules described above.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Descriptor acquisition | Acquisition at the correct address and length in the ring | Acquisition order and flags |
| Normal completion of copy | Count only descriptors that completed normally | Completion count and contents of the entire RAM |
| Errors and interruptions | Do not proceed to subsequent items; drain issued requests | Remaining writes, status, and IRQ |

## Scope and stop policy

Ring depth is 2 or 4, each entry is 16 bytes, and the head is 0x1800. The content consists of four words: transfer source, transfer destination, word count, and flags; only flags=1 is executed. Specify the head and count at start, and process sequentially for the specified count. The head is within the ring, the count is 0 to the depth, and a count of 0 completes without transfer. The example omits returning ownership in flags, extending the tail dynamically and linked lists.

The completion count counts only descriptors that completed normally. A descriptor fetch error, invalid flags, or an R/B error during a copy prevents the engine from advancing to the next descriptor. On a B error, writes already applied remain in effect. Earlier successful transfers are not rolled back. An abort does not cancel issued AXI requests; it drains according to current acquisition and copy rules before stopping.

The instructional test copies 1 to 4 words, varying per slot, into non-overlapping regions. Refer to the original example for general boundary and size limits of the existing copy core. Inputs and register placement are unique to this instructional material.

## Checks

Python independently calculates ordering, completions, errors, aborts, fetch counts, and which slots retain writes. The SV testbench checks actual descriptor fetch addresses and lengths, copy destinations, IDs, W data, strobes, and final beats. It also checks the final state, that IRQ stays low until completion and then goes high, and all 8192 bytes of RAM. Changes other than to the descriptor itself or the transfer destination are also considered failures.

Each configuration checks 16 targets, including an empty ring, a full set of descriptors, ring wraparound, four error types, abort at five points, an invalid head or count, and reset followed by restart while active. The 5 abort timings are: during address wait for acquisition, during read address wait for copy, during write of settings to the copy engine, immediately before write of start, and simultaneous with the last beat of acquisition. For an abort arriving before the start write, verify that no copy reads occur by checking the number of read bursts. If abort arrives during descriptor fetch, also check that the copy engine’s configuration registers remain unchanged. Since the latter cannot be distinguished from the pins, the testbench reads and compares the internal register. ring2 has no waits; ring4-stalls periodically stops acceptance of AR/AW/W. The 4 types of mutations are: advancement method of ring position, ignoring flags, missing IRQ, and corruption of copy data.

Holding ARs for stopping reception and abort is created from the testbench's `tick_count` and `fetches`. Updating these values with blocking assignments makes the values sampled by the DUT and RAM on the same edge depend on execution order. The change on 2026-11-07 is documented in [Fix to non-blocking assignment](../../PROVENANCE.md#testbench-race-fix-20261107). Before and after the fix, the smoke generation files and inspection outputs are the same. Inputs where `fetches` contention appears in results are included only in nightly.

```sh
python3 examples/local-descriptor-dma/run.py
python3 examples/local-descriptor-dma/run.py --profile nightly
python3 -m unittest discover -s examples/local-descriptor-dma/tests -v
```

Use [Shared procedure](../local-common/README.md). Add 15 fixed operations to the 20 smoke operations or to the nightly set of 160 operations per seed across three seeds. The two-configuration JUnit has 14/18 items; self-tests have 6 items. This is not verification of a DMA system including cache, CPU, OS, virtual addresses, and an arbitrary number of in-flight requests.

## Advancing to Ownership and Continuous Reuse

[Example of DMA Ownership Binding](../local-dma-ownership/README.md) reuses this control as a core that executes one descriptor at a time. It checks the internal descriptor RAM transitions of FREE→OWNED→BUSY→DONE, as well as the host's publish, retrieve, in-process addition, and IRQ ACK. It does not model CPU caches or memory barriers on shared DRAM.

On 2026-11-21, it filled in test gaps found during review. Until then, aborts had only two cases: address wait for fetch and address wait for copy. At this time, the judgment at the completion of fetch and the judgment just before the write of start complemented each other, allowing circuits that weakened either one to pass. We verify that 7 types of errors, where two of the checks are weakened by one each in the working RTL copy, fail as `SG_ABORT_SETUP` or `SG_COPY_COUNT` in smoke when combined with the three time points and the two checks above. The number of JUnit tests remains unchanged, and the target has increased from 13 to 16. Since the types of aborts in random tests have been expanded to 5, the operation sequence differs from before even with the same seed.
