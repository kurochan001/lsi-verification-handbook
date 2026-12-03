# Comparing a core with integrated privilege modes and PMP against an ISS

[日本語](README.ja.md)

User-mode (U) programs can use only the instructions and addresses permitted by machine mode (M). These boundaries are established by MPP and MRV in mstatus, MRET, PMP (physical memory protection), and interrupt enabling. Each is simple in isolation, but when integrated into the pipeline, errors occur in the handling of fetched instructions, instructions immediately after configuration changes, and ordering when overlapping with interrupts. This example adds M/U modes to the core [Exception and interrupt example](../local-riscv-traps/README.md), incorporates [PMP decision circuit](../local-riscv-pmp/README.md), and compares retired instructions one by one with [ISS](../local-riscv-iss/README.md).

This example extends [Exception and interrupt example](../local-riscv-traps/README.md) to cover user mode, instruction-fetch and data-access faults, timer and software interrupts, vectored mtvec, nested interrupts, and WFI. The verification approach is in [Processor verification workflow](../../docs/method/processor-verification.md).

## Added circuitry and the decision stage

```mermaid
flowchart LR
  accTitle: Where in the pipeline are privilege and PMP checks performed?
  accDescr: In IF, the PMP check circuit examines the program counter address with the current privilege level, if not permitted, it replaces the instruction word with 0 and marks an instruction access fault. In ID, CSR instructions and MRET in user mode, and WFI when TW is set, are treated as illegal instructions, and the cause of ECALL is distinguished by privilege level. In MEM, a second PMP checker checks load and store addresses using the effective privilege level. Traps, MRET, CSR writes, and WFI waits are resolved in MEM. After a write to a PMP CSR, squash the younger instructions and fetch them again.
  F["IF: PMP check for instruction fetch<br/>Current privilege"] --> D["ID: Privilege determines<br/>illegal instruction handling and ECALL cause"]
  D --> X["EX: address not aligned to boundary"]
  X --> M["MEM: PMP check for data accesses<br/>Effective privilege (MPRV)"]
  M -->|Trap| T["MPP ← current privilege, privilege ← M<br/>mtvec (plus 4 × cause in vectored mode)"]
  M -->|MRET| R["Privilege ← MPP, MPP ← U<br/>If returning to U, MPRV ← 0"]
  M -->|Write to PMP CSR| P["Squash younger instructions<br/>and refetch"]
  M -->|WFI| W["Wait until an enabled interrupt<br/>becomes pending"]
```

If the core [`rv32i_core.sv`](../local-riscv-iss/rtl/rv32i_core.sv) `PRIV` parameter is set to 1 (and `TRAPS` is also set to 1), the following is added. The behavior when `PRIV` is 0, port names, and the numbers of existing mutations have not been changed.

- **Privilege**: A one-bit register selects M or U. It raises a trap to M and returns to MPP via MRET. These are the only two cases where privilege changes, and both cancel all subsequent instructions. Therefore, the privilege seen in the ID stage matches the privilege under which the instruction is executed.
- **PMP**: Place two instances of [`pmp.sv`](../local-riscv-pmp/rtl/pmp.sv). One checks the fetch address, and the other checks the data address in MEM. Both receive the same write. There are four entries, and the address is 16 bits (64 KiB).
- **Write to pmpcfg0**: Because the decision circuit receives settings one byte at a time, writing to pmpcfg0 stalls the pipeline for three cycles and writes the four bytes sequentially. The value returned to `rd` is the value read in the first cycle. No interrupts are accepted during the write.
- **Fetch retry after writing to PMP**: Instructions following a write to a PMP CSR have already been fetched under the old configuration. These are canceled, and fetching is retried from the next address.
- **Interrupt line**: The `irq` port is three bits wide. Bit 0 selects the external interrupt, bit 1 the timer interrupt, and bit 2 the software interrupt. When `PRIV` is 0, it remains 1 bit as before.
- **WFI**: The instruction waits in MEM until an interrupt enabled by mie becomes pending. After waiting, WFI retires first. The core takes the interrupt before executing the next instruction, with mepc pointing to the address after WFI.

## Specification (contract)

The source is the RISC-V Privileged Specification (The RISC-V Instruction Set Manual, Volume II). Use the section numbers from the ratified version 20211203. The main text is not copied.

### CSR

| CSR | Implemented fields | Source |
| --- | --- | --- |
| mstatus (0x300) | MIE (3), MPIE (7), MPP (12:11), MPRV (17), TW (21) | 3.1.6 |
| mie (0x304) and mip (0x344) | MSIE / MSIP (3), MTIE / MTIP (7), MEIE / MEIP (11). mip is read-only | 3.1.9 |
| mtvec (0x305) | BASE and bit 0 of MODE (0: direct, 1: vector) | 3.1.7 |
| mscratch, mepc, mcause, and mtval | Same as [Exception and interrupt example](../local-riscv-traps/README.md) | 3.1.13〜3.1.16 |
| pmpcfg0 (0x3a0) | 4-entry configuration (L, A, X, W, R) | 3.7.1 |
| pmpaddr0〜3 (0x3b0〜0x3b3) | Bits 15:2 of the address (14 bits) | 3.7.1 |

### Exceptions and interrupts

| Cause | mcause | mtval | Stage to find |
| --- | --- | --- | --- |
| Instruction access fault | 1 | Fetched address | IF |
| Illegal instruction (CSR instructions and MRET in U mode, WFI in U mode when TW is 1) | 2 | Instruction | ID |
| ECALL from U mode / ECALL from M mode | 8 / 11 | 0 | ID |
| Misaligned load / store | 4 / 6 | Address | EX |
| Load / store access fault | 5 / 7 | Address | MEM |
| Software / timer / external interrupt | 0x80000003 / 0x80000007 / 0x8000000b | 0 | MEM |

The order when overlapping in a single instruction is interrupt, instruction access fault, illegal instruction, ECALL, misaligned address, access fault (priority table in 3.1.15). Interrupts are prioritized in the order of external, software, and timer. In U-mode, machine-mode interrupts are received even when mstatus.MIE is 0 (3.1.6.1).

### Privilege transition

| Operation | Behavior | Source |
| --- | --- | --- |
| Trap | Save the current privilege level into MPP, then transition to M. MPIE←MIE, MIE←0 | 3.1.6.1 |
| MRET | Privilege ← MPP, MPP ← U, MIE ← MPIE, MPIE ← 1. If the return target is not M, set MPRV ← 0. | 3.1.6.1, 3.3.2 |
| MPRV＝1 | Evaluate loads and stores using the privilege level of MPP. This does not apply to fetches. | 3.1.6.3 |
| TW＝1 | Make WFI in U-mode an illegal instruction | 3.1.6.5 |
| PMP | Check entries in ascending numerical order. The first entry to overlap any part of the access decides the outcome. Not allowed if it does not include the entire range. Only locked PMP entries restrict M-mode accesses. If there is no overlap with any entry, M is allowed and U is not allowed. | 3.7.1 |
| PMP locking | The settings and addresses of entries with L set cannot be changed until reset. | 3.7.1 |

### Selection of implementation-defined points

Points left to implementation in the specification are the same between the core and the ISS.

| Item | Selections in this example |
| --- | --- |
| Values that MPP can hold | Only M and U. Writing other values results in them being read as U |
| MODE of mtvec | Holding only bit 0. Bit 1 is read as 0 |
| Unimplemented CSRs | Treated as non-existent. Access is an illegal instruction |
| mtval | Address (PC in fetch) for misaligned addresses and access faults, instruction word for illegal instructions, and 0 otherwise |
| Exception priority for address misalignment versus an access fault | Misaligned addresses first |
| Size of physical memory | 64 KiB. Addresses above this cause access faults in all modes |
| When only W is set in the PMP configuration | Preserve R and W as 0 (selection of the decision circuit) |
| WFI | Wait for an interrupt. Even if mstatus.MIE is 0, proceed if an interrupt enabled by mie is pending |
| After reset | M mode, MPP = M, all PMPs OFF |
| EBREAK | Stop execution in either mode (a testbench convention, not a breakpoint exception) |

## What to verify

[`run.py`](run.py) executes the instruction sequence with [`iss.py`](../local-riscv-iss/iss.py)'s `execute_privileged`, and expects the sequence of retired instructions (PC, instruction word, written registers and values, memory accesses, trap causes and mtval) and all words of the final data memory as expected values. The testbench [`core_tb.sv`](../local-riscv-iss/tb/core_tb.sv) compares the core's retirements in order. The ISS models one instruction at a time in the order specified for this example, handling interrupts, instruction fetch, decoding, and addressing. It implements these steps independently of the core's equations. The PMP decision is written in the ISS based on the rules of the standard, and does not use `pmp.sv` or its example models.

### Interrupt lines and timer

The interrupt line is driven by the value written to the last word of the data memory (`IRQ`). Bit 0 is external, bit 1 is timer, and bit 2 is software. The state of the line is determined before the instruction following the store. Therefore, the position where the interrupt is received is also determined in the ISS, and there is no need to inform the position from the core's trace.

A second word (`TIMER`) makes WFI actually wait. Writing a non-zero byte raises the timer line after that many clock cycles. Instead of tracking time, the ISS imposes the following constraint: the instruction following the timer set must be WFI, with no pending interrupts at that time. Instruction sequences that violate the constraint cause the ISS to report an error (due to divergence from cores that proceed without waiting).

### Handler

The handler runs in M mode; on an exception, it skips the faulting instruction and returns; on an interrupt, it lowers the line and returns. The instruction sequence directs the handler via the following registers.

| Register | Meaning |
| --- | --- |
| x1 | The address to resume after an instruction access fault |
| x17 | If non-zero, return from an ECALL in U mode to M mode (set MPP to M) |
| x23 | The value written to the line before returning from the exception. Trigger an interrupt immediately after returning. |
| x25 | If non-zero, the handler for the next interrupt writes this value to the line and sets MIE (nesting). |

The mcause, mepc, mtval, and mstatus read by the handler are retired as register writes, allowing comparison with the ISS. In vector mode, each entry in the table writes its number to x28 before proceeding to the common handler.

### Fixed instruction sequence.

The fixed instruction sequence is 318 words long, with 871 instructions retired, of which 49 are traps. Verify the following in order.

| Scenario | What to check |
| --- | --- |
| Readback of the PMP CSR | The written value can be read and used in the next instruction |
| Write 2 to MPP | Readable as U |
| MPRV＝1, MPP＝U | M-mode load/store is evaluated with U permissions Allowed accesses pass, and disallowed ones cause an access fault Rejected stores do not modify memory |
| U mode | Read/write to permitted regions, store to read-only regions, load from unauthorized regions, CSR instructions, MRET, execution from data regions (instruction access fault), ECALL |
| Entering U mode with MIE remaining 0 | Receiving a pending interrupt before the first instruction in U mode |
| Three lines | One at a time, three simultaneously (external first), two simultaneously (software first), when external is disabled by mie (timer first) |
| Vector expression | Interrupts go to base + 4 × cause; exceptions go to base. Read-back when writing 3 or 2 to MODE |
| Nested | Receive an external interrupt within the timer handler, restore the outer mepc and mstatus, and return. Both from U-mode and from M-mode |
| WFI | Triggered by the timer, and receive an interrupt after WFI has retired. If MIE is 0, proceed without interrupting. Do not wait if already pending |
| TW | U-mode WFI becomes an illegal instruction |
| Set MPRV and return to U-mode | MPRV becomes 0 |
| Above 64 KiB | Even in M mode, load/store/fetch access faults |
| PMP modification | When a read-only region is made writable, the next U-mode store succeeds. Reverting it is rejected |
| Lock | Lock the region for the one instruction immediately following the write. The prefetched instruction does not execute, and even M mode cannot read or write the locked region. Writes to locked settings and addresses are ignored. |

### Random instruction sequences.

On average, once per 10 instructions, the generator inserts the following events into the random instruction stream from [ISS example](../local-riscv-iss/README.md), which includes byte and halfword accesses: ECALL, illegal instructions, misaligned accesses, CSR reads and writes, entry into U-mode, permitted and denied U-mode accesses, jumps into the data region, return to M-mode, changes on the interrupt lines (including while MIE is clear and just before entry into U-mode), nested interrupts, intervals with MPRV set, switching between vectored and direct trap modes, WFI while waiting for the timer, PMP configuration changes, and accesses above 64 KiB.

Events are designed so that the result is determined regardless of which mode executes them. Operations that cannot be performed in U-mode cause a trap, which the handler handles. Events requiring M-mode return to M-mode using ECALL at the beginning.

### Goals

[Requirements catalog](requirements.json) lists 6 requirements and 25 targets. The goal is the marks attached to the retirement records by the ISS; the testbench outputs the marks of records that passed comparison as `COVER`. Using only fixed instruction sequences, both configurations reach 25 goals.

| Requirement | Goals |
| --- | --- |
| PRIV-MODE | ECALL from U, MRET to U, rejection of CSR instructions and MRET in U, and readback of MPP |
| PRIV-MPRV | Accesses allowed under MPRV and accesses rejected, and clearing when returning to U |
| PRIV-PMP | Fetch, load, and store faults, M-mode faults due to locks, above 64 KiB, ignoring writes after locking, and readback |
| PRIV-INTERRUPT | Timer and software interrupts, priority among pending interrupts, vectored traps, nested interrupts, and U-mode with MIE=0 |
| PRIV-WFI | WFI triggered by timer, interrupts after WFI, and rejection by TW |
| PRIV-RUN | Execute up to EBREAK |

### Two configurations

| Configuration | Description |
| --- | --- |
| `priv` | Without branch prediction |
| `priv-predict` | With dynamic branch prediction. Also check that a jump placed after MRET or a trap never executes, even when the predictor follows it. |

### Deliberate implementation faults

Uses core mutations 18 through 23. `--demo-bug 1..6` selects mutations 18 through 23 in this order.

| ID | Fault | Detected |
| --- | --- | --- |
| 18 | Does not save privileges to MPP on traps. | `ISS_DATA` (mstatus read by the handler) |
| 19 | Ignores MPRV. | `ISS_DATA` (access faults that should occur do not occur) |
| 20 | Stores rejected by PMP reach memory while trapping | `ISS_DATA` (value of the subsequent load) |
| 21 | Interrupt priorities are reversed | `ISS_DATA` (mcause) |
| 22 | Vector instructions also enter the base address | `ISS_FLOW` (PC for the next retirement) |
| 23 | CSR instructions and MRET can be executed in U-mode | `ISS_DATA` (does not trap) |

In addition to the listed mutants, the self-tests alter the core source to check that the comparisons detect eight faults: failure to refetch after a PMP write, WFI failing to wait, taking an interrupt on the waiting WFI, MRET leaving MPRV set, U-mode obeying MIE, ignoring TW, skipping fetch checks, and reporting the wrong mtval for an access fault. All eight fail with a fixed instruction sequence.

## Run the example

It runs only with Icarus Verilog.

```sh
python3 examples/local-riscv-priv/run.py --out artifacts/riscv-priv
python3 examples/local-riscv-priv/run.py --profile nightly --out artifacts/riscv-priv-nightly
python3 examples/local-riscv-priv/run.py --configuration priv --demo-bug 3 --out artifacts/riscv-priv-bug
python3 -m unittest discover -s examples/local-riscv-priv/tests -v
```

Use [Shared procedure](../local-common/README.md). smoke runs one seed of a 300-instruction main sequence; nightly runs three seeds of a 2,000-instruction main sequence. `--iterations` is the main instruction count. JUnit reports 18 smoke cases and 22 nightly cases. There are 15 self-tests.

## Evidence

Leave evidence of common procedures (`manifest.json`, `builds.json`, per-case `vectors.txt`, `simulation.log`, `wave.vcd`, `result.json`, `coverage.json`, `summary.json`, `junit.xml`). `vectors.txt` contains the instruction words, initial data values, expected retirement sequence, and final data memory. The manifest records hashes of the core, decoder, PMP decision circuit, testbench, ISS, and instruction table generator.

## Scope and exclusions

On 2026-11-21, with Python 3.14 on macOS arm64 and Icarus Verilog 14.0 development version, 18 smoke and 22 nightly cases for two configurations, 25 targets, detection of 6 mutations (12 cases across both configurations), and 15 self-tests succeeded. Separately, both configurations executed 1,500 instructions × 3 tests with five seeds, and all matched. The core passes Verilator 5.052 lint (zero warnings across six configurations with and without `PRIV`) and Yosys 0.70 synthesis in the YoWASP version (no latches). After this change, the smoke tests and self-tests also passed for existing examples that use the core or ISS, including ISS comparison, branch prediction, load/store, exceptions and interrupts, PMP checks, the image-processing SoC, and the network SoC. This example has not been run on Linux or with kirimasim.

The following items were not verified in this example.

- The comparison covers the range of the given instruction sequences. This is not a proof for all instruction sequences.
- The ISS and the core were written by the same person using the same specification interpretation. The [Public test program example](../local-riscv-official-tests/README.md) also runs all 40 `rv32ui` tests on the `PRIV=1` core and the privileged ISS. Those tests execute only in machine mode and do not exercise the additional privilege, PMP, or interrupt behavior introduced here. No cross-checking was performed with other ISSs. This is not a verification of RISC-V compatibility.
- This example excludes supervisor mode, paging ([Sv32](../local-sv32/README.md) and the [TLB](../local-tlb/README.md) remain standalone examples), interrupt delegation, extensions such as Smepmp, and configurations beyond four PMP entries or 64 KiB.
- The [Debug example](../local-riscv-debug/README.md) enables debug mode with the core's `DEBUG` parameter. Its combination with `PRIV=1` has not been tested. The core does not implement the EBREAK breakpoint exception, compressed instructions, the M extension, counters such as mcycle, or informational CSRs such as misa and mhartid.
- Sources for timer and software interrupts (circuits with mtime and mtimecmp) are not created. The line is driven by the testbench in sync with stores. Asynchronous lines that rise at any time are not provided. Interrupts are received only immediately after a store or while waiting in WFI.
- WFI in U mode with TW=0 is not tested. In U mode, the core always takes an enabled interrupt. Under this contract, no instruction sequence can reach a U-mode WFI with the interrupt that would wake it still pending.
- [Example of PMP checks](../local-riscv-pmp/README.md) verifies the PMP checker itself, including exhaustive region encodings, priority, and the lower address register while locked. This example verifies the connection to the core and that the check result causes a trap.
- Instruction memory and data memory are separate, both starting at address 0. PMP regions apply to both based solely on address values. Programs that rewrite themselves are not handled.
- Performance is not evaluated, such as the extra three cycles required for writing to pmpcfg0.

## Primary sources

- [The RISC-V Instruction Set Manual, Volume II: Privileged Architecture](https://docs.riscv.org/reference/isa/): The section numbers are from the ratified version 20211203. 3.1.6 (mstatus. 3.1.6.1 on the privilege and interrupt-enable stack, 3.1.6.3 on MPRV, and 3.1.6.5 on TW), 3.1.7 (mtvec), 3.1.9 (mip and mie), 3.1.15 (mcause and priority), 3.1.16 (mtval), 3.3.1 (ECALL), 3.3.2 (MRET), 3.3.3 (WFI), and 3.7 (PMP).
- [riscv-opcodes](https://github.com/riscv/riscv-opcodes): Instruction encoding. [Instruction decoder example](../local-riscv-decoder/README.md) uses a fixed version.
- [Example of RISC-V PMP evaluation](../local-riscv-pmp/README.md): The incorporated evaluation circuit and its standalone verification.
