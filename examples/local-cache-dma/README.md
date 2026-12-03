# Data visibility in a small cache and DMA system

[日本語](README.ja.md)

The example connects a direct-mapped write-back cache with one word per line to DMA accesses that bypass the cache. The configurations have one or two cache lines. A simple request model stands in for the CPU. It does not execute CPU instructions or an OS. The memory holds 16 words, and the data width is 32 bits.

## Visibility before and after maintenance operations

CPU writes update the cache, and DMA writes update the memory. Distinguish the visible values before and after clean and invalidate operations.

```mermaid
sequenceDiagram
  accTitle: Visibility before and after maintenance operations
  accDescr: CPU writes update the cache, and DMA writes update the memory. Distinguish the visible values before and after clean and invalidate operations.
  participant C as CPU request model
  participant K as Cache
  participant M as Memory
  participant D as DMA request model
  C->>K: Write value A (dirty)
  D->>M: Read
  M-->>D: Before clean, the old value
  C->>K: clean
  K->>M: Write back value A
  D->>M: Write value B
  C->>K: Read
  K-->>C: Before invalidate, value A
  C->>K: invalidate
  C->>K: Re-read
  K->>M: Obtain value B
  K-->>C: Value B
```

Arrows indicate the logical operation order. CPU and DMA requests are accepted serially through a shared request port. The model excludes physical concurrency and barrier instructions.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| DMA read after CPU write | Before clean: old memory value; after clean: write-back value | DMA response |
| CPU read after DMA write | Before invalidate: old hit value; after invalidate: re-fetch | CPU response |
| Invalidation of dirty lines | Held due to error | Response and memory |

## Operations and visibility

Requests are of six types: CPU read/write, clean (writeback), invalidate, and DMA read/write. CPU and DMA requests are accepted serially from the same request port. Compare including the latency of each operation and response holding. CPU and DMA writes have a four-bit byte strobe. Bytes in disabled lanes retain their previous values.

A CPU write marks only the cache dirty. DMA reads before clean return stale memory values. Even if DMA rewrites memory, the cache does not update automatically, and CPU hits before invalidation return stale cache values. After observing the difference in the fixed scenario, cross-check reads performed after clean/invalidate. Also verify that even if a clean stale line at an address rewritten by DMA is cleaned or evicted, memory is not overwritten with the old value. Cases where old values are returned as specified are not treated as DUT defects.

Invalidating a dirty line is an error, and data is retained. When evicting a dirty line, write it back before fetching the new line. A strobe-0 CPU write also performs line allocation and dirtying, but does not change the values of individual bytes. Reset clears pending operations and initializes the cache and memory to zero.

The typical usage procedure is to clean the CPU's dirty data, have the DMA read it, invalidate the area updated by the DMA, and then have the CPU read it. This material compares the visibility before and after those operations. This is not an implementation or guarantee of memory barrier instructions or cache coherence protocols.

## Independent judgment

Python maintains the correspondence between the memory array and the cache separately, and cross-checks responses, errors, and debug reads of all memory. Debug observations are not used to generate expected values. Verify 15 targets per configuration: CPU/DMA, maintenance operations, dirty line invalidation rejection, eviction, hold, mid-operation reset and recovery, stale values before maintenance, and partial/zero strobes.

The four mutations are write-back omission, invalidation omission, tag comparison ignore, and DMA write omission. Normal runs pass, including specifications where stale data may be visible; incorrect implementations fail via output or memory comparison.

```sh
python3 examples/local-cache-dma/run.py
python3 examples/local-cache-dma/run.py --profile nightly
python3 -m unittest discover -s examples/local-cache-dma/tests -v
```

Use [Shared procedure](../local-common/README.md). The processing delay is 1 cycle in one-line and 3 in two-lines. Add the fixed scenarios to 40 random operations for smoke and 250 operations for each of three nightly seeds. JUnit for 2 configurations has 14/18 items, self-tests have 5 items. AXI bus, multiple-beat transfers of cache lines, multiple CPUs, and physical memory characteristics are out of scope.
