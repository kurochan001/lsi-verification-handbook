# Verifying RISC-V timer interrupts and 32-bit updates to mtime and mtimecmp

[日本語](README.ja.md)

A RISC-V machine-mode timer interrupt becomes pending when the 64-bit `mtime` is greater than or equal to `mtimecmp`. CPUs with only a 32-bit bus read and write this 64-bit register in two accesses, upper and lower. If a carry or comparison occurs during those two accesses, a non-existent time may be read, or a spurious interrupt may briefly assert. This example is a small circuit with a SiFive CLINT-compatible layout, serving as instructional material to verify hardware behavior as defined and to evaluate the correctness of software update procedures. [RTL](rtl/clint.sv)  /  [Expected-value model](run.py)  /  [Testbench](tb/clint_tb.sv)

## Circuit contract

| Offset | Register | Behavior |
| --- | --- | --- |
| `0x0000 + 4h` | MSIP (hart h) | Retain only bit 0 and output it to `msip[h]`. Other bits can be read as 0 |
| `0x4000 + 8h` and ` + 4` | MTIMECMP (hart h) lower and upper | Read and write in 32-bit units |
| `0xBFF8` and `0xBFFC` | Lower and upper halves of MTIME | Read and write in 32-bit units. Advance by one on each cycle when `tick` is 1 |

- `mtip[h]` compares `mtime` and `mtimecmp[h]` as unsigned values and stays at 1 (level) only during `mtime >= mtimecmp[h]`. Rewriting the comparison value to the future causes it to decrease.
- APB has no wait states. During the access phase, out-of-range addresses, addresses not aligned to 4-byte boundaries, and registers of non-existent harts return `PSLVERR`, the read value is 0, and writes are ignored.
- If a write to either half of MTIME coincides with `tick`, the write takes priority and MTIME does not increment on that cycle. Do not modify the unwritten half.
- On reset, `mtime` and `msip` become 0. Set `mtimecmp` to all bits 1. This is a pedagogical choice; [ACLINT specification](https://github.com/riscv/riscv-aclint/blob/v1.0-rc4/riscv-aclint.adoc) leaves MTIMECMP after reset as undefined. Actual software writes mtimecmp before enabling interrupts.

The register layout follows the SiFive CLINT layout, which the ACLINT specification explicitly states is backward-compatible (MSWI and MTIMER arranged side by side). The comparison is unsigned, and the procedure for updating mtimecmp in RV32 is based on the Machine Timer section of the RISC-V Privileged Specification (Section 3.2.1 in the 20211203 version). [RISC-V ISA Manual](https://docs.riscv.org/reference/isa/)

## What happens with 32-bit accesses

**Read**: If the lower part carries over between reading the lower part and reading the upper part, it constructs `0x1_FFFF_FFFE`, which is neither `0x0_FFFF_FFFE` nor `0x1_0000_0000`. Read high, low, then high again. Retry if the two high words differ. This returns a value that actually existed, as in the unprivileged specification's rdcycle/rdcycleh example.

**Update of the comparison value**: When writing in the order of lower, then upper, the intermediate value `{old_upper, new_lower}` may become smaller than the current time. Even though both the old value and the new value are in the future, `mtip` goes high for only one cycle. The privileged specification indicates a three-step procedure of writing all 1s to the lower part, then the upper part, and finally the lower part again. This is because the intermediate value does not become smaller than the smaller of the old and new values.

```mermaid
sequenceDiagram
  accTitle: Update procedure for mtimecmp and intermediate values
  accDescr: When mtime is 0x1_8000_0000, the old compare value is 0x1_9000_0000, and the new compare value is 0x2_0000_0000, the two-step procedure of writing from the lower bits results in an intermediate value of 0x1_0000_0000 that is smaller than mtime, causing mtip to assert. In the three-step procedure of writing all 1s first, the intermediate value is always larger than mtime.
  participant S as Software
  participant C as mtimecmp
  participant I as mtip
  Note over S,I: mtime = 0x1_8000_0000
  S->>C: Two-step procedure: write 0 to the lower bits
  C->>I: Intermediate value 0x1_0000_0000 ≤ mtime → 1 (spurious)
  S->>C: Write 2 to the upper bits
  C->>I: 0x2_0000_0000 > mtime → 0
  S->>C: Three-step sequence: write 0xFFFF_FFFF to the low half, then 2 to the high half, then 0 to the low half.
  C->>I: Intermediate values are all larger than mtime → remain 0
```

The hardware operates as defined in both procedures: comparing at the current register state. Spurious interrupts are a software procedure issue. Nevertheless, running both procedures in hardware verification allows confirming in a single execution that intermediate values are being compared (no errors in delay or retention) and that interrupts are not raised using the procedure used by the driver. Linux on RV32 fixed the same kind of issue in January 2026 where updating `stimecmp` takes two writes. [Fix patch](https://lists.infradead.org/pipermail/linux-riscv/2026-January/082878.html)

## Expected results and pass criteria

The Python model separately implements address decoding, rewriting of the upper and lower halves, 64-bit addition and wrapping, and unsigned comparison. One line takes one clock cycle, and the APB transfer consists of two lines: setup and access. The testbench compares `PRDATA` and `PSLVERR` at the end of the access phase, and `mtime`, `mtip`, and `msip` after the clock, on each line.

| Decision label | Items to compare |
| --- | --- |
| `CLINT_BUS` | Read value, error response |
| `CLINT_TIME` | Value of `mtime` |
| `CLINT_IRQ` | `mtip` and `msip` |

The fixed scenario covers the upper bits of MSIP, out-of-range and misaligned accesses, and a nonexistent hart. It also exercises ticks and carries from the low half to the high half, coincident writes and ticks, torn reads and retries, unsigned comparison including equality and immediate assertion or deassertion, two- and three-step updates, wraparound at 2^64, and reset during a transfer. Random operations mix values near the current time or comparison values, 0, all-bits-1, and values with only the most significant bit set. For coverage, Python annotates each stimulus row with a target name. That target receives credit only if the testbench comparisons for the row pass. [Requirements catalog](requirements.json) lists 6 requirements and 19 targets.

## Deliberate implementation faults

| ID | Faulty implementation | Detection label |
| --- | --- | --- |
| 1 | Make the comparison signed | `CLINT_IRQ` (treat comparison value of all 1s immediately after reset as -1) |
| 2 | No carry from lower to higher digits | `CLINT_TIME` |
| 3 | Exclude equality (`>`) | `CLINT_IRQ` |
| 4 | Retain all bits of MSIP | `CLINT_BUS` |

The judgment order is `CLINT_BUS`→`CLINT_TIME`→`CLINT_IRQ`, and for each mutation, the first differing line and label are determined.

## Run the example

```sh
python3 examples/local-clint/run.py --out artifacts/clint-smoke
python3 examples/local-clint/run.py --profile nightly --out artifacts/clint-nightly
python3 -m unittest discover -s examples/local-clint/tests -v
```

The configuration is `h1` (1 hart) and `h2` (2 harts). Smoke adds 200 random operations × 1 seed, and nightly adds 1000 operations × 3 seeds to the fixed scenario. The judgment and evidence of the common runner are as per [Shared procedure](../local-common/README.md).

## Verification scope

On 2026-11-29, smoke (12 runs, 14 JUnit cases) and nightly (16 runs) passed for both configurations with Python 3.13.18 and Icarus Verilog 14 series (built from `ca6b8d3`), each configuration reached the target of 19/19, and mutations were detected in a total of 8/8 across both configurations. There are 8 self-tests. With common linting in Verilator 5.052, both configurations have 0 warnings.

This example handles logic for comparison and update. Clock domain crossing for a circuit that counts `mtime` with a different clock (a low-speed clock that always runs), bulk access from a 64-bit bus, delay until `mtip` reaches the CPU's mip.MTIP, acceptance of interrupts, Sstc's `stimecmp`, and ACLINT's SSWI are out of scope. The behavior of the core that received an interrupt is handled by [Privilege mode and PMP example](../local-riscv-priv/README.md), which provides the timer line from the testbench. The overall perspective for interrupt verification lies in [Interrupt verification workflow](../../docs/method/interrupt-verification.md).
