# Verifying RISC-V PMP priorities, access ranges, and locking

[日本語](README.ja.md)

RISC-V Physical Memory Protection (PMP) sets read, write, and execute permissions for regions of physical address space. It is insufficient to merely check whether the starting address falls within the region. If the entry with the smallest index partially matches the access, that entry determines whether the entire access is permitted. Remediation by a later, broader region or permitting boundary violations due to M-mode allows protection to be bypassed.

This example is a teaching material that implements the [PMP section of the RISC-V Privileged Specification v20260120](https://docs.riscv.org/reference/isa/v20260120/priv/machine.html#_physical_memory_protection) decision rules by reducing them to four entries. The specification allows implementation counts of 0, 16, or 64; this circuit with four entries is not a compliant implementation of the entire PMP. Unlike [APB access protection](../local-access-control/README.md), it handles region encoding and inclusion of the entire memory access.

## Circuit and expected results

```mermaid
flowchart LR
  accTitle: PMP RTL and byte-level expected values
  accDescr: Apply the same configuration write and access to the RTL and the Python model. The RTL checks for region overlaps, and the model checks the membership of each accessed byte, comparing allow/deny, match entries, and configuration states.
  I["Configuration write and physical access"] --> R["RTL: Determine region overlaps"]
  I --> P["Python: Determine whether each byte is within the region"]
  R --> C["Cross-check allow/deny, match entries, and configuration states"]
  P --> C
```

- Handles OFF, TOR, NA4, and NAPOT, a 4-byte configuration granularity, and 16/18-bit physical addresses. Accesses are 1, 2, or 4 bytes, and unaligned accesses are checked as a single indivisible request.
- TOR uses the preceding entry's address register as its lower bound, even if the preceding entry is OFF. Regions where the lower bound is greater than or equal to the upper bound do not match.
- Determination is made based on R/W/X and the effective privilege mode. Non-matches are denied in U mode and permitted in M mode. In unlocked regions, M mode permission checks are skipped, but inclusion of the entire access is required.
- The L bit fixes the setting and address until reset. Locked TORs also fix the previous address register. Locking is effective even for OFF entries.
- For the reserved combination R=0, W=1, this implementation chooses WARL behavior in which W reads back as 0. Unimplemented physical address bits and reserved configuration bits are 0. Requests exceeding the address space and unsupported size/access types are rejected by the tutorial interface.

A configuration write takes effect at the clock edge. An access on that edge uses the old configuration. Reset sets all configurations to OFF and 0. The [`run.py`](run.py) reference uses Python integers and `range` to represent regions, then determines the verdict from the region containing each byte of the access. The checker also compares configuration and address readback every cycle, so it catches a state change after a denied access.

## Running the example and the faults it detects

At the repository root, use Python 3.10 or later and Icarus Verilog.

```sh
python3 examples/local-riscv-pmp/run.py
python3 examples/local-riscv-pmp/run.py --profile nightly
python3 -m unittest discover -s examples/local-riscv-pmp/tests -v
```

The configurations are `pa16` and `pa18`. Run fixed scenarios, random scenarios, and 4 mutations for each configuration; JUnit covers 14 smoke tests and 18 nightly tests. The target requirements for normal cases are 16. The fixed scenarios also cover writes to reserved configuration bits and unimplemented physical address bits, a NAPOT region wider than the address space (where only requests extending outside that space are rejected), and an access spanning a TOR entry with equal bounds. The tests also check that only a locked TOR entry makes the preceding address register read-only. They exercise an unlocked TOR entry and locked OFF, NA4, and NAPOT entries. Use [Shared procedure](../local-common/README.md) to determine the output, exit, COUNT, coverage, and source Hash.

| Mutation | Fault | Detection label |
| --- | --- | --- |
| 1 | Prioritize entries with higher numbers. | `PMP_DECISION` |
| 2 | Allow access if only part of it matches. | `PMP_DECISION` |
| 3 | Ignores M-mode permissions even in locked regions | `PMP_DECISION` |
| 4 | The address immediately preceding a locked TOR can be rewritten | `PMP_STATE` |

`--demo-bug 1..4` is an option that introduces mutations into normal cases and verifies that the exit code becomes 1. The eight self-tests cover an access whose start is outside the highest-priority region but whose extent overlaps it, locking an OFF entry, the largest NAPOT range, an inverted TOR range, and an access that spans a TOR entry with equal bounds. They also check that removing the `hi>lo` test causes failure, incorrect expectations are rejected, and the fixed scenarios detect all five faults in the conditions that lock the previous address.

On 2026-11-07, two configurations of smoke/nightly tests and eight self-tests succeeded with Python 3.14.7 and the Icarus Verilog 14.0 development version. Linting all RTL configurations and mutations 0–4 with Verilator 5.052.

## Verification scope

This is a simulation of an independent PMP decision circuit. This example excludes the processor's CSR instructions and exception handling, effective-privilege calculation with MPRV, physical memory attributes, paging, a PMP cache, and Smepmp. `machine` provides the effective privilege mode. Integration into the core and formal verification are not performed in this example. Integration into the core is handled in [Example of privilege mode and PMP integration](../local-riscv-priv/README.md).
