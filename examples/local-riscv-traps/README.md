# Checking exceptions and interrupts against an ISS

[日本語](README.ja.md)

Exceptions are a mechanism that transfers processing to a trap handler when an instruction cannot be executed. Causes include illegal instructions, ECALL, misaligned loads and stores, and so on. Interrupts similarly transfer processing to a handler via external signals. For precise exceptions, every instruction older than the faulting instruction must complete, and no younger instruction may leave an architectural result. Common error sources include the saved return address (mepc), cause (mcause), interrupt enables (mstatus.MIE and mie.MEIE), and an instruction that immediately consumes a value read from a CSR. This example adds machine-mode traps to the [Example of sequential comparison with the ISS](../local-riscv-iss/README.md) RV32I core and compares the retirement sequence with the ISS one instruction at a time.

## Determining the trap in the MEM stage

```mermaid
flowchart LR
  accTitle: Trap determination in the pipeline
  accDescr: Detect illegal instructions and ECALL in ID and misaligned loads and stores in EX. Carry the cause alongside the instruction through MEM. In MEM, an exception or accepted interrupt produces a retirement-trace record for that instruction. The core squashes younger instructions, updates mepc, mcause, mtval, and mstatus, and redirects execution to mtvec. MRET returns to the address in mepc in MEM.
  I["ID: Illegal instructions and ECALL<br/>(formally verified decoder)"] --> E["EX: Misaligned<br/>loads and stores"]
  E --> M["MEM: Commit exceptions, interrupts,<br/>MRET, and CSR writes"]
  M -->|Trap| T["Squash subsequent instructions<br/>Update mepc, mcause, mtval<br/>Branch to mtvec"]
  M -->|MRET| R["Return to mepc<br/>Restore MIE"]
  T --> H["Handler"]
  H --> R
```

Setting the [`rv32i_core.sv`](../local-riscv-iss/rtl/rv32i_core.sv) `TRAPS` parameter to 1 enables traps. The cause is identified in the ID and EX stages and carried with the instruction, then finalized in the MEM stage. Instructions preceding the instruction in the MEM stage have already completed writes to memory and CSRs. Subsequent instructions have not yet written to memory or CSRs. Therefore, squashing subsequent instructions in the MEM stage ensures precision. CSR writes and MRET are also performed in the MEM stage for the same reason.

| Cause | mcause | mtval | Stage to find |
| --- | --- | --- | --- |
| Illegal instruction | 2 | Instruction | ID |
| ECALL | 11 | 0 | ID |
| Misaligned load | 4 | Address | EX |
| Misaligned store | 6 | Address | EX |
| External interrupt | 0x8000000b | 0 | MEM |

For determining invalid instructions, use `rv32i_decoder`, which was proven for all instruction words in [Example of decoder formal verification](../local-riscv-decoder/README.md). Add CSR instructions and MRET to the implemented CSRs. The ISS also determines validity using the same official instruction table. EBREAK is used for halting as before.

| CSR | Implemented content |
| --- | --- |
| `mstatus` | MIE and MPIE. MPP can always be read as 3 (machine mode). |
| `mie` | Only MEIE (external interrupt enable). |
| `mtvec` | Handler address. Only in direct mode, with the lower two bits being 0. |
| `mscratch` | All 32 bits. |
| `mepc`, `mcause`, and `mtval` | Written during a trap. Can also be written via CSR instructions. The lower 2 bits of `mepc` are 0 |
| `mip` | MEIP indicates the interrupt line. Writes are ignored. |

CSR instructions for addresses other than this are illegal instructions. On a trap, MIE is moved to MPIE and MIE is set to 0. On MRET, MPIE is restored to MIE, and MPIE is set to 1.

## Position where interrupts are accepted

The interrupt line is bit 0 of the last word of the data memory (address `0x3fc`). When the instruction stream stores to this word, the line changes, and the handler writes 0 to lower it. The ISS also monitors the same word.

When the line is asserted and both MIE and MEIE are 1, the core accepts the interrupt before the first instruction that advances to MEM. The ISS accepts it before the next instruction to be executed. In the cycle after the store that asserts the line exits MEM, the next instruction is in MEM, so both are at the same position. The same applies immediately after CSR instructions that set MIE or MEIE to 1, and after MRET. Since this rule determines the acceptance position, the retirement sequence can be compared with the ISS one instruction at a time.

Interrupts are not accepted while accesses issued to the data memory are waiting for a response; they are accepted after the access completes. This is because accesses issued to the bus cannot be withdrawn, and if they were withdrawn, the response would arrive at the next access. In this example, the interrupt line changes upon store completion, so the line does not go high during the wait, and the acceptance position does not change. If an interrupt occurs during the wait, verify with [Small network-on-chip SoC](../local-network-soc/README.md) and [Image SoC](../local-image-soc/README.md). Core mutation 17 omits this wait.

This comparison is possible because the interrupt line is driven by a store in the instruction stream itself, and the acceptance position is fixed by the core's rules. For cores where an interrupt can enter at any arbitrary time from outside and the acceptance position changes depending on the pipeline state, it is necessary to use a method (comparison aligned with the DUT) where the core reports the acceptance position to the ISS and the ISS interrupts there.

## Two configurations

| Configuration | `PREDICT` | Objective |
| --- | --- | --- |
| `traps` | 0 | Traps on a core without branch prediction |
| `traps-predict` | 2 | Combine with dynamic prediction of [Branch predictor example](../local-branch-predictor/README.md). Instructions fetched by prediction must also be canceled by a trap |

## Directed and randomized instruction sequences

Both instruction sequences place the handler at address 4. Three words after each of the handler's two MRET instructions, place a JAL that the predictor will consider. The MRET return address must take precedence even if the predictor follows this JAL. The handler reads mcause, mepc, and mtval into x20 through x22. For an exception, the handler adds 4 to mepc, writes x23 to the interrupt line, and returns to the instruction after the one that caused the exception. If an interrupt occurs, lower the line and return to the interrupted instruction. The instruction sequence starts by setting x23 to 0, then mtvec, mie, and mstatus.

The fixed instruction sequence executes the following.

1. ECALL and five illegal instruction encodings: all zeros, all ones, MUL, an unimplemented CSR, and FENCE.I. Immediately after ECALL, continue with three JALs to verify that prefetched instructions are canceled by the trap.
2. Misaligned LW, LH, SW, and SH. Memory remains unchanged, and no write occurs to rd. Subsequently, immediately use the value of an aligned LW.
3. Read and write mscratch using CSRRW, CSRRS, CSRRC, and CSRRWI, and immediately use the read value. Also use the preceding load or CSR-read result as the value written to the CSR by the next CSR instruction.
4. Assert the interrupt line with a store (interrupt before the next instruction).
5. Set MIE to 0, then assert the line, and restore MIE to 1 two instructions later (not accepted while 0, interrupts immediately after restoring to 1).
6. Assert the line while MIE is 0 and read mip. Set MEIE to 0 and restore MIE to 1 (not accepted yet). When MEIE is restored to 1, interrupt immediately afterward.
7. Make the instruction immediately after asserting the line an ECALL (interrupt occurs first, then the ECALL exception occurs after returning).
8. Issue an ECALL while MIE is 0 (MPIE becomes 0, and after MRET, MIE is 0 and MPIE is 1). Verify by reading mstatus.
9. In separate tests, place an illegal instruction or a misaligned load immediately after the interrupt line asserts. Interrupt mtval must be 0 rather than the trap value for the interrupted instruction.
10. Write to and read from mcause and mtval using CSR instructions. Clear only MPIE using CSRRC and read it. Write all bits other than MEIE in mie and read it (reads as 0).
11. Set x23 to 1 and issue an ECALL. The handler asserts the line while MIE is 0, so an interrupt occurs immediately after MRET.
12. Read mip and mcause, and stop on EBREAK

The random program generator from the ISS comparison example supports byte and halfword accesses. Here it inserts an event between instructions with 8% probability. The events cover ECALL, an illegal instruction encoding, misaligned loads and stores, CSR writes, a CSR read immediately followed by use of its value, a store that asserts the interrupt line, and a sequence that clears MIE, asserts the line, then sets MIE again. Insertions are not performed before the generator initializes registers, nor between AUIPC and JALR (while calculating the address).

The retirement trace includes 8 markers added for this example. Traps are compared as type 3 in the retirement trace (mcause in the address field, mtval in the data field).

| Goals | Description |
| --- | --- |
| `trap/illegal` and `trap/ecall` | Illegal instruction, ECALL exceptions |
| `trap/misaligned-load` and `trap/misaligned-store` | Misaligned load, store exceptions |
| `trap/interrupt` | External interrupt |
| `trap/enabled-by-csr` | Interrupts accepted immediately after a CSR instruction that sets MIE or MEIE to 1, or immediately after MRET |
| `trap/mret` | Returns via MRET |
| `csr/use-at-once` | The instruction immediately after reading a CSR uses that value |

[Requirements catalog](requirements.json) defines three requirements and ten goals. It also includes the immediate use of a load result and the stall checks from the ISS comparison example. In either configuration, the fixed instruction sequence reaches all 10 targets. Squashing speculatively fetched instructions, prediction coinciding with MRET, and the mtval value for interrupts have no dedicated coverage goals. The directed instruction stream exercises all three, and an incorrect result produces an ISS mismatch. The tests hit `trap/enabled-by-csr` both immediately after CSR instructions that update mstatus and mie and immediately after MRET.

## Deliberate implementation faults

These are core mutations 13–16. `--demo-bug 1..4` injects mutations 13–16 into the normal runs.

| ID | Faulty implementation | Detection label | The first mismatch in retirement |
| --- | --- | --- | --- |
| 13 | Save the address of the next instruction to the exception mepc | `ISS_DATA` | Read the mepc CSRRS in the handler. |
| 14 | Do not check mstatus.MIE when accepting interrupts | `ISS_DATA` | At the start of the handler (interrupting again despite MIE being 0). |
| 15 | Write to rd even for misaligned loads | `ISS_DATA` | Misaligned LW. |
| 16 | Do not stall the instruction immediately after reading a CSR | `ISS_DATA` | ADD immediately after reading the CSR. |

Since the CSR value is read in MEM, the subsequent instruction must wait one cycle, just like after a load. Mutation 16 forgets this and passes another value computed in EX.

With random instruction streams alone, each of seeds 17–19 detects mutations 13–16 in 300 instructions in both configurations.

## Run the example

```sh
python3 examples/local-riscv-traps/run.py --out artifacts/riscv-traps
python3 examples/local-riscv-traps/run.py --profile nightly --out artifacts/riscv-traps-nightly
python3 -m unittest discover -s examples/local-riscv-traps/tests -v
```

Using [Shared procedure](../local-common/README.md), the configurations are `traps` and `traps-predict`, totaling two. smoke is 300 instructions × 1 seed, and nightly is 2000 instructions × 3 seeds. JUnit has 7/9 cases per configuration and 14/18 cases overall. The self-tests consist of 11 items, verifying ISS trap records (manually calculated mcause, mepc, mtval), implemented CSR bits, interrupt acceptance locations, consistency between illegal instruction words and the decoder's instruction table, and the premise of random instruction sequences. For fixed instruction sequences, it is also verified that the two reachability scenarios of `trap/enabled-by-csr` are included in the ISS execution records for each of the above scenes 6 through 10.

## Verification scope

On 2026-11-07, both configurations passed smoke and nightly with Python 3.14.7 and an Icarus Verilog 14.0 development build. The checks covered ten goals, detection of mutations 13–16, and 11 self-tests. Both configurations passed even with 2000 instructions using seeds 1 to 12 and 20 to 25. In Verilator 5.052 with `--lint-only -Wall`, there are no warnings for any combination of `PREDICT`0 to 2, `TRAPS`0 to 1, and mutations 0 to 16. After traps were added, regressions and self-tests still passed for the ISS comparison, branch predictor, and load/store examples, all with `TRAPS=0`.

This example covers four synchronous exception types and one external interrupt line in a machine-mode-only core. This example omits misaligned branch and jump target exceptions, instruction-fetch and memory-access violations, EBREAK breakpoint exceptions, timer and software interrupts, vectored mtvec, nested interrupts, user and supervisor modes, and WFI. Among these, instruction fetch and data access faults, timer and software interrupts, vector-mode mtvec, interrupt nesting, user mode, and WFI are handled in [Example of privilege mode and PMP integration](../local-riscv-priv/README.md).
