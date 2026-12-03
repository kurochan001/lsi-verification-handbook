# Integrating a TLB and an Sv32 walker to verify ASIDs, permissions, and SFENCE.VMA

[日本語](README.ja.md)

Connect a fully associative TLB to [Sv32 page-table walk](../local-sv32/README.md). When caching address translations, check the same virtual address with different ASIDs, changes in permissions, and invalidating a cached translation after a PTE update. This example references [RISC-V Privileged Specification v20260120](https://docs.riscv.org/reference/isa/v20260120/priv/supervisor.html) for ASID, global translations, and SFENCE.VMA.

## Circuit and expected results

```mermaid
flowchart LR
  accTitle: Connect the TLB to the existing Sv32 walker.
  accDescr: Search for the request's virtual page and ASID in the TLB, if hit, re-evaluate permissions from the stored PTE attributes. If miss, translate using the existing walker and refill on success. SFENCE waits for pending walks and response completions before invalidating the target translations.
  Q["Virtual address, ASID, access type"] --> T["TLB: cross-check tags and permissions"]
  T -->|Hit| R["Physical address / page fault"]
  T -->|Miss| W["Existing Sv32 walker"] --> P["PTE read"]
  W --> R
  W --> F["Refill only successful translations"] --> T
  S["SFENCE: Drain pending operations"] --> I["Disable the target"] --> T
```

The TLB supports 2 or 4 entries, 4KiB and 4MiB pages, and 9-bit ASIDs. Refill only successful translations in a round-robin manner, and do not advance the replacement position on a hit. In Bare mode, the TLB is not used, and 32-bit virtual addresses are zero-extended to 34 bits.

What is stored is the physical page number and PTE attributes, not the permission result for a specific request. On every hit, check the U/S privilege mode, SUM, MXR, the R/W/X permissions, and the A/D bits. For example, a write to a page with D=0 that was refilled by a read results in a page fault even on a hit.

Added `leaf_flags`, `large_page`, and `global_mapping` to the existing walker. Global attributes are also inherited by non-leaf PTEs in the path, not just leaf PTEs. Even in tests of the walker alone, these metadata are cross-checked.

The Python model holds the translation range as an integer `range` and searches by the associated address and ASID. On a miss, the existing page table interpretation model is used to compare the PTE read destination, hit/miss status, response, and translation result with the RTL. The hit/miss cross-check also includes the refill and replacement rules selected in this material.

## Fence acceptance and invalidation

The fence completes when `fence_valid && fence_ready`. If there are pending walks and responses, wait until they are completed and consumed. While waiting, it does not accept new requests and prioritizes the fence over concurrently presented normal requests. This non-speculative implementation ensures that no outstanding walk can refill the invalidated translation after the fence completes.

| address_valid | asid_valid | Conversions invalidated in this material |
| --- | --- | --- |
| 0 | 0 | All entries including global conversions |
| 0 | 1 | Non-global conversions for the specified ASID |
| 1 | 0 | Conversions for all ASIDs including the specified address. Including global conversions |
| 1 | 1 | Non-global address translations for the specified ASID whose mapped region contains the specified address |

The valid flag indicates whether `x0` was specified for rs1/rs2 in the ISA. **Choosing ASID value 0 is different from selecting all ASIDs.** For a 4 MiB page, specifying any address within the page invalidates the entire page.

The ISA also permits invalidation over a wide range. This material fixes the implementation policy to selective invalidation and retention of global translations, and also cross-checks hit rates. Implementations that invalidate more broadly are not considered ISA violations.

## Running the example and detecting implementation faults

Run the commands from the repository root with Python 3.10 or later and Icarus Verilog.

```sh
python3 examples/local-tlb/run.py
python3 examples/local-tlb/run.py --profile nightly
python3 -m unittest discover -s examples/local-tlb/tests -v
```

The configurations are `entries2` and `entries4`. Directed scenarios alone reach all 21 goals. Each configuration runs directed and random cases, four mutations, and a coverage check, for 14 JUnit cases in smoke and 18 in nightly. Use [Shared procedure](../local-common/README.md) for judgment and evidence. The fixed scenarios also include pages with U=0 (`0xcf`), read-only pages (`0xd3`), and execute-only pages (`0xd9`). For hits after replenishment, pass the U, R, W, X, and MXR checks respectively. For each fence format, verify in a fixed scenario that only the target is removed. Read from the remaining expected translations first to confirm reachability to another page within the same 4 MiB, a different ASID, ASID value 0, all 9 bits of the ASID, the adjacent 4 MiB page, and all entries. Also verify that the replacement position does not advance on a hit.

The four mutations are: a search that ignores the ASID, a search that matches a 4 KiB page against a 4 MiB tag width, an error that evaluates a superpage fence with a fully matching 4 KiB tag, and a missing permission check on a hit. The first three are detected by `TLB_FLOW`, and the permission error is detected by `TLB_RESULT`. `--demo-bug 1..4` also fails in the normal case.

There are 8 self-tests. Cross-check in the real RTL: differences in the upper bits of the ASID, a global translation inherited from a non-leaf, a fence specifying within a superpage, a re-translation after PTE update, a permission change on a hit, and a fence during walk/response wait. Furthermore, verify that 10 types of errors in the fence target and replacement position result in `TLB_FLOW` for both configurations using only fixed scenarios.

On 2026-11-07, smoke/nightly tests and 8 self-tests for both configurations succeeded with Python 3.14.7 and the Icarus Verilog 14.0 development version. Linted both configurations and mutations 0–4 with Verilator 5.052.

## Verification scope

Does not include integration with CPU/OS, multiple in-flight requests, speculation/rollback, TLB shootdowns for multiple harts, or hardware updates to PTEs. The TLB key does not include the root PPN; the caller issues fences required for ASID reuse or PTE updates. Global translations are assumed to be configured identically across address spaces. Differs from [Store buffer FENCE](../local-store-buffer/README.md), which handles the ordering of normal memory accesses.
