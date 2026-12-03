# Verifying an Sv32 page table walk

[日本語](README.ja.md)

The circuit that translates virtual addresses to physical addresses must verify not only address calculation but also the validity, access permissions, and exception distinctions of PTEs (Page Table Entries). This example implements a two-level page-table walker based on [Sv32 of the RISC-V Privileged Specification v20260120](https://docs.riscv.org/reference/isa/v20260120/priv/supervisor.html). This is a separate circuit from the protection of the physical region handled by [PMP checks](../local-riscv-pmp/README.md).

## Circuit and comparison method

```mermaid
flowchart LR
  accTitle: Cross-checking PTE reads and translation results against Sv32 requests
  accDescr: The Python model interprets the page table to determine the read destination and translation results. Provide the same request and PTE to the RTL, and compare the addresses of read requests (including waits) with the physical addresses or exception types.
  I["Virtual address, effective permissions, and root PPN"] --> R["RTL: Upper PTE to lower PTE"]
  I --> M["Python: Interpret page table"]
  R --> C["Compare the PTE read address, translated physical address, and exception"]
  M --> C
```

Virtual address is 32 bits, physical address is 34 bits. All 34 bits of the PTE read destination are used. If the upper PTE is a leaf, translate as a 4 MiB page; if the lower PTE is a leaf, translate as a 4 KiB page. Bare mode zero-extends the virtual address and returns it.

The items to verify are as follows.

- V=0, reserved R=0/W=1, reject the lowest non-leaf, and reject reserved U/A/D in non-leaf entries.
- The physical address of a 4MiB page must be aligned to a 4MiB boundary. Preserve the page offset and the upper bits of the physical address.
- Permissions for U/S mode and R/W/X. S mode must not execute instructions from a U-mode page, even when SUM is enabled. Allow reading of execute-only pages when MXR is set.
- Select the Svade scheme, and treat A=0 and D=0 at write time as page faults. Do not modify PTEs.
- Return PTE read failures as access faults corresponding to the original access, distinguishing them from page faults.

The input `user_mode` represents the effective privilege mode, where 0 is S and 1 is U. `kind` is read 0, write 1, and instruction fetch 2. `fault` is success 0, page fault 1, and PTE read access fault 2, with the physical address being 0 on failure.

The request is captured by `req_valid && req_ready`. The PTE read completes via `mem_valid && mem_ready`, using `mem_data` and `mem_error` in that cycle. Hold the read destination while waiting. Hold the result until `resp_valid && resp_ready`, and do not accept the next request while pending. Reset cancels reads and results.

Successful translations also return the leaf PTE attributes `leaf_flags`, whether it is a 4 MiB page `large_page`, and the G bit from the path `global_mapping`. In bare failure cases, all are zero and held with the response. These are the information used by [TLB integration example](../local-tlb/README.md).

The Python expected values have no clock state and derive the PTE read sequence and final result from the page table stored in a dictionary. The testbench compares not only the results but also each PTE read destination.

## Running the example and detecting implementation faults

Run the commands from the repository root with Python 3.10 or later and Icarus Verilog.

```sh
python3 examples/local-sv32/run.py
python3 examples/local-sv32/run.py --profile nightly
python3 -m unittest discover -s examples/local-sv32/tests -v
```

There are two configurations, `wait0` and `wait2`, with normal memory waits set to 0/2 cycles. Both include a one-cycle stall to verify reset during the wait. Reaches 22 targets with fixed scenarios alone. Both fixed and random scenarios include idle cycles where a request could be accepted but is not issued, and cycles during walks or response holds where additional requests are continuously issued. Delayed requests have different contents, such as Bare or different page tables, from the currently executing request, so that incorrect capture changes the response or read destination. For permissions, writes to pages with W=0 and instruction fetches from pages with X=0 are applied to both 4KiB and 4MiB under conditions where all other bits are permitted. JUnit has 14 smoke and 18 nightly tests; judgments and evidence use [Shared procedure](../local-common/README.md).

The four mutations are: missing alignment check for 4MiB, allowing R=0/W=1, allowing instruction execution of U pages via SUM, and missing D-bit check. All are detected using `VM_RESULT`. `--demo-bug 1..4` also fails in the normal case. The eight self-tests cover 34-bit PTE read addresses and translation results, permission combinations, PTE read errors at both levels, rejection of an incorrect expected read address, leaf attributes, page sizes, and inheritance of the G bit from a nonleaf PTE.

On 2026-10-31, two configurations of smoke/nightly and eight self-tests succeeded with Python 3.14.7 and the Icarus Verilog 14.0 development version. Mutations 0 through 4 are linted with Verilator 5.052.

On 2026-11-21, it filled in test gaps found during review. Previous stimuli were issued only once in the next cycle after the request became acceptable, and rejections of writes and executions determined solely by permission bits were not included in the fixed scenarios. The target has been increased from 17 to 22 (`deny/write`, `deny/execute`, `request/idle`, `request/blocked-by-walk`, `request/blocked-by-response`). We tested a working copy of the RTL with directed scenarios. Using only `req_valid || req_ready` or only `req_valid` as the acceptance condition triggered `VM_HANDSHAKE`. Removing the W permission check for writes or the X permission check for execution triggered `VM_RESULT`. The JUnit count (14/18) and the self-test count (8) remain unchanged.

## Verification scope

This is a standalone Sv32 walker and is not an example that executes a CPU or OS. Speculative walks, hardware updates of PTEs, PMP/PMA judgment circuits, integration into exception CSRs, hypervisor support, and shadow stack extensions are out of scope. PMP/PMA violations during PTE reads are aggregated to `mem_error`, and the final PMP/PMA checks to the translated address are performed by the caller.

[Another binding example](../local-tlb/README.md) verifies integration and invalidation involving the TLB, ASID, and SFENCE.VMA.
