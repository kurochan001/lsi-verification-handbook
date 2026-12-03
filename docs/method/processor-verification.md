# Processor verification

[日本語](processor-verification.ja.md)

Divide processor verification into instruction semantics, pipeline control, exceptions and interrupts, privileges and protection, memory ordering, debug, and performance observation, and organize how to create expected values and detection capabilities for each. The entry point is [Comparison of the RISC-V core and the ISS](../../examples/local-riscv-iss/README.md), and the same core and testbench are expanded to [Branch prediction](../../examples/local-branch-predictor/README.md), [Loads and stores](../../examples/local-load-store/README.md), and [Exceptions and interrupts](../../examples/local-riscv-traps/README.md).

The core in this repository is a small RV32I pipeline written as teaching material. This document explains how to assemble verification; it is not for RISC-V compatibility certification or sign-off procedures for specific product cores.

## Reasons why processor verification is difficult

Buses and peripheral circuits can specify their behavior using interface rules and dozens of registers. The processor takes the instruction sequence as input. The input space equals the number of programs; even with the same instruction, the circuit path varies depending on preceding and succeeding instructions, pipeline congestion, and interrupt timing.

| Difficulty | What occurs | Direction of countermeasures |
| --- | --- | --- |
| Input is an instruction sequence | Instructions can work individually and still fail in sequence, for example with forwarding, a use immediately after a load, or a branch squash. | Generate instruction sequences that create hazard sequences and count reachability |
| The internal time is not visible from the outside | The cycle at which the result appears differs by implementation | Compare in units of retired instructions |
| The specification is large | Exception priority, each bit of CSRs, and privilege combinations | Break the specification into requirements by clause and use an instruction set simulator (ISS) to generate expected results |
| The expected value and the implementation share the same misunderstanding | If the same person writes both the custom ISS and the core, they will make the same misinterpretation | Cross-check with external test programs and other ISSs |

## 1. Define the verification boundary

| Target | What to check | Where to start in this repository |
| --- | --- | --- |
| Instruction decoding | Decoding results for all instruction words, and determination of invalid instructions | [Formal verification of the instruction decoder](../../examples/local-riscv-decoder/README.md) |
| Instruction execution and pipeline | Changes, transfers, stalls, and flushes of registers, PC, and memory | [Compare a processor core with an ISS](../../examples/local-riscv-iss/README.md), [Loads and stores](../../examples/local-load-store/README.md) |
| Branch prediction | Predictions must not alter results, recovery from mispredictions, and performance counters | [Branch predictor](../../examples/local-branch-predictor/README.md) |
| Exceptions and interrupts | Causes, return addresses, CSRs to save, instructions to cancel, and MRET | [Exceptions and interrupts](../../examples/local-riscv-traps/README.md) |
| Interrupt sources and controllers | mtime/mtimecmp comparison and safe 32-bit updates, interrupt priority, claim and completion | [mtime and mtimecmp](../../examples/local-clint/README.md), [PLIC-style controller](../../examples/local-plic/README.md), [Interrupt verification workflow](interrupt-verification.md) |
| Protection and address translation | PMP checks, page table walks, TLB, and invalidation | [PMP checks](../../examples/local-riscv-pmp/README.md), [Sv32 page-table walk](../../examples/local-sv32/README.md), [TLB](../../examples/local-tlb/README.md), and DMA-side translation is [IOMMU-like translation](../../examples/local-iommu/README.md) |
| Memory ordering | Store buffer visibility, FENCE, cache coherency | [Store buffer](../../examples/local-store-buffer/README.md), [Store-buffering litmus test and fences](../../examples/local-rvwmo-litmus/README.md), [Cache coherence](../../examples/local-cache-coherence/README.md) |
| Arithmetic logic unit | Multi-cycle operation start, completion, and cancellation, pipeline depth | [Multicycle divider](../../examples/local-divider/README.md), [Pipelined multiplier](../../examples/local-mul-pipe/README.md) |
| Integration into the SoC | Boot from ROM, bus, interrupt handler | [Image-processing SoC](../../examples/local-image-soc/README.md), [Network SoC](../../examples/local-network-soc/README.md) |
| Redundancy | Comparison of two cores and safe state | [Lockstep monitoring](../../examples/local-lockstep-monitor/README.md) |

List the target instruction set (base instructions, extensions, privileged modes) and implementation-selectable items (reset values, handling of unimplemented CSRs, handling of misaligned accesses) in a table first. Where the specification leaves choices to the implementation, even correct implementations will diverge unless the ISS and core configurations are identical.

<a id="2-退出の単位で比べる"></a>

## 2. Compare at the retirement granularity

Within the pipeline, multiple instructions advance simultaneously. Comparing intermediate signals requires updating the testbench every time the implementation changes. Therefore, extract and compare only the information at the point when an instruction has determined its result (retirement).

```mermaid
flowchart LR
  accTitle: Compare the core and ISS at the granularity of retired instructions
  accDescr: Provide the generated instruction sequence to both the core and the ISS. Each time the core retires an instruction, it outputs the instruction word, PC, next PC, written registers and values, memory accesses, and the presence or absence of exceptions. The ISS advances one instruction at a time and outputs the same items. The comparator compares items in retirement order and also cross-checks the counts.
  G["Instruction sequence generation<br/>Hazard sequences"] --> C["Core (RTL)"]
  G --> I["ISS<br/>Executes one instruction at a time"]
  C --> R["Retirement records<br/>PC, instruction word, rd, memory, exceptions"]
  I --> E["Expected records"]
  R --> S["Sequential comparison and cross-checking of counts"]
  E --> S
  X["Interrupt timing"] --> C
  R -.->|&quot,Retirement point at which the interrupt was taken&quot,| I
```

Record the following fields in the instruction retirement trace. RVFI (RISC-V Formal Interface) defined by [riscv-formal](https://github.com/YosysHQ/riscv-formal) is the published form of this concept.

| Item | Objective |
| --- | --- |
| Retirement-valid signal and sequence number | Detect omissions and duplicates, and order |
| PC and next PC | Branch, jump, and exception targets, and continuity between successive retirements |
| Instruction | The fetched instruction is correct, and the cancelled instruction does not retire |
| The number and value of the read register | Detect transfer errors separately from the result value |
| The number and value of the written register | The result of the instruction. Do not write to x0 |
| Memory address, byte enable, and read/write value | Load/store width and sign extension |
| Presence and cause of exceptions and interrupts | Precise exception. Cause and return address |

The boundary of the core instruction at which an interrupt is taken is determined by the implementation and timing. Use the core trace to tell the ISS that an interrupt was taken immediately before this retirement. Then compare the resulting CSR values and control-flow target. [Exception and interrupt example](../../examples/local-riscv-traps/README.md) is this method. The validity of the position itself at which it is taken (not taken during prohibition, not delayed excessively) is checked by a separate checker.

## 3. Break down the requirements

Map specification sections to verification methods.

| Specification scope | Example requirement | How to verify |
| --- | --- | --- |
| Decoding | Each instruction word determines a single operation. Undefined instruction words are deemed invalid. | Formal verification of all instruction words, or simulation of all of them. |
| Arithmetic and branching | The value of rd and the next PC follow the instruction definition. | Sequential comparison with the ISS, boundary values (maximum, minimum, shift amount 31) |
| Loads and stores | Width, sign extension, byte enable, misaligned accesses | Comparison with the ISS and cross-checking of the final memory state |
| Pipeline | Forwarding, load-use hazards, branch squashing, and holding values during a stall | Instruction sequences targeting hazard sequences and the number of retirements |
| Exceptions | Cause priority, mepc, mcause, mtval, subsequent instructions do not change state | Place instructions with side effects before and after instructions that cause exceptions |
| Interrupts | Interrupt enables and pending state, the instruction boundary at which an interrupt is taken, and return with MRET | Shift interrupt timing to each stage of the instruction |
| CSR | Read/write attributes for each bit, read/write side effects, and unimplemented numbers | Bitwise writes and reads, and permissions per privilege level |
| Privilege and protection | Mode transitions, PMP and paging checks, and MPRV | Both the standalone decision circuit and exceptions integrated into the core |
| Memory ordering | Visibility of own stores, visibility to other harts, FENCE | Lamport test result sets and exhaustive search of the abstract model |
| Debug | [Stop, resume, and single-instruction execution](../../examples/local-riscv-debug/README.md), abstract commands, dcsr and dpc, JTAG-based access | A runnable example is available. Partial implementation for instructional purposes; the implemented scope has been cross-checked against Debug Specification 1.0. Connection to external debuggers is not implemented |
| Performance observation | Retired instructions, mispredictions, and cycles | Cross-check the count of independently counted counter values |

## 4. Priority coverage crosses

Not all combinations can be executed. Make the following overlaps fixed tests first.

| Cross | Errors the test detects |
| --- | --- |
| Registers written by the previous and second-previous instructions × registers read by the current instruction (rs1, rs2) | Missing transfer paths, transfer to x0 |
| Load × immediate use × stall | Use before the load value arrives |
| Branch taken/not taken × prediction × type of instruction immediately after the branch (store, CSR write, exception-causing instruction) | Side effects of instructions that should have been canceled |
| Exception-raising instruction × younger instruction at each pipeline stage | Imprecise exceptions |
| Interrupt arrival × instruction types (branch, load wait, multi-cycle operation, MRET) | Wrong return address or duplicate execution of an instruction |
| Interrupt × simultaneous occurrence of exception | Priority, misidentification of cause |
| Memory wait × flush | Handling responses arriving after cancellation |
| Multi-cycle operation × Cancellation × Next start | Inclusion of old results |

As in [How to select cross conditions](cross-test-selection-walkthrough.md), exclude impossible combinations, such as forwarding to x0, and record the reason.

## 5. Derive expected results independently

| Method | Use cases | Notes |
| --- | --- | --- |
| Custom ISS (Python) | Instruction semantics. Advancing one instruction at a time, with interrupt positions provided externally | If the same person writes it, they share the same misunderstandings. Write it with a different structure, including specification section numbers. |
| External ISS (Spike, Sail model) | Detection of misunderstandings in a custom ISS, wide instruction set | It is necessary to align implementation-dependent items and startup states. |
| Public test programs (riscv-tests, riscv-arch-test) | Basic operation per instruction. Self-judgment or signature comparison | Focuses on single-instruction checks; does not target pipeline overlap or interrupt timing |
| Formal proof of properties (riscv-formal approach) | Per-instruction semantics, register consistency, and PC continuity | Bounded checks up to depth Memory and interrupts depend on model assumptions |
| Exhaustive search of the abstract model | Result set of memory ordering | Limited to small programs and small states |

The ISS in this repository is custom-built. [Instruction decoder](../../examples/local-riscv-decoder/README.md) alone proves all instruction words from a table written separately from the ISS. Cross-checking with the public test program (riscv-tests) is performed using [Another example](../../examples/local-riscv-official-tests/README.md). The execution traces have yet to be compared with an external ISS such as Spike or Sail ([The table below](#examples-added-on-2026-11-21-and-items-with-no-examples-yet)).

## 6. Assess fault detection

Existing cores contain intentionally introduced errors (mutations) with assigned numbers. For each mutant, specify which tests should pass and which checker label should detect it. The observed outcomes must match that plan.

| Types of mutations | Example | Requirements for detection |
| --- | --- | --- |
| Transfer errors | Dropping transfers from two instructions prior | Instruction sequences with distance dependencies |
| Usage immediately after a load | Without stalls | Arrangements where loads and uses are adjacent |
| Branch misprediction recovery | Allow stores of instructions to be squashed | Cross-check stores immediately after the branch with the final memory state |
| Errors dependent on prediction | Occurs only with prediction-enabled configurations | Separate execution for different configurations. Record as a diagnostic that it passes without prediction |
| Exception precision | Subsequent instructions after an exception write to registers | Instructions with side effects immediately after an exception |
| Saving of CSRs | Setting the address of the next instruction in mepc | Comparison of the instruction sequence after returning |

There are also mutations not found by comparison with the ISS. Only [Cross-checking of performance counters](../../examples/local-branch-predictor/README.md) detects the performance defect in which the predictor fails to learn while still producing the correct result. For faults that occur only in instruction sequences the test program never exercises, add a targeted sequence-generation goal or look for the fault with formal verification.

## 7. Related runnable examples

| Item | Runnable example | Scope |
| --- | --- | --- |
| Instruction decoding | [Instruction decoder](../../examples/local-riscv-decoder/README.md) | Formally prove all RV32I instructions. |
| Sequential comparison with the ISS. | [Core and ISS](../../examples/local-riscv-iss/README.md) | Arithmetic, branch, jump, and word-unit load and store. |
| Wide memory accesses. | [Loads and stores](../../examples/local-load-store/README.md) | Byte, halfword, sign extension, and byte enable. |
| Branch prediction | [Branch predictor](../../examples/local-branch-predictor/README.md) | Direction prediction. Branch target prediction is out of scope |
| Exceptions and interrupts | [Exceptions and interrupts](../../examples/local-riscv-traps/README.md) | Four synchronous exceptions in machine mode and one external interrupt |
| PMP | [PMP checks](../../examples/local-riscv-pmp/README.md) | Unit test of a 4-entry decision circuit Integration into the core is covered by the privilege mode example in [The table below](#examples-added-on-2026-11-21-and-items-with-no-examples-yet) |
| Paging | [Sv32 page-table walk](../../examples/local-sv32/README.md), [TLB](../../examples/local-tlb/README.md) | Unit and integrated tests of the walker and TLB Not yet integrated into the core |
| Memory ordering | [Store buffer](../../examples/local-store-buffer/README.md), [Store-buffering litmus test and fences](../../examples/local-rvwmo-litmus/README.md) | Litmus tests for two harts Instructions are not executed. The latter uses k-induction to prove that the fence prevents the forbidden outcomes. |
| Cache | [Cache coherence](../../examples/local-cache-coherence/README.md), [Cache and DMA](../../examples/local-cache-dma/README.md) | Consistency among two clients, visibility with respect to DMA. |
| Divider and multiplier. | [Multicycle divider](../../examples/local-divider/README.md), [Pipelined multiplier](../../examples/local-mul-pipe/README.md) | The divider is simulated for 32-bit and formally verified for 4-bit and 8-bit. The multiplier proves the product and number of stages of 8×8-bit multiplication using k-induction. Neither is incorporated into the core as an M-extension instruction. |
| Interrupt sources. | [mtime and mtimecmp](../../examples/local-clint/README.md), [PLIC-style controller](../../examples/local-plic/README.md) | Reading and writing 64-bit values over a 32-bit bus, unsigned comparison including equality, and spurious interrupts caused by the update sequence. Same priority as request and completion. Not connected to the core. |
| DMA address translation. | [IOMMU-like translation](../../examples/local-iommu/README.md) | TLB hit, walk, permission, and invalidation. Does not support the actual IOMMU specification. |
| Execution on an SoC. | [Image-processing SoC](../../examples/local-image-soc/README.md), [Network SoC](../../examples/local-network-soc/README.md) | ROM program and interrupt handler. Do not perform sequential comparison with the SoC ISS |

The verification environment for open-source projects can be read in the following reference examples None of them execute the full upstream verification

| Reference project | Where to read |
| --- | --- |
| [Ibex DV](../../examples/reference-ibex-dv/README.md) | Instruction sequence generation (riscv-dv), memory response, interrupts, RVFI, and concurrent execution with Spike |
| [CVA6](../../examples/reference-cva6-dv/README.md) | Paths per configuration, comparison with Spike, and mapping between generator and RTL settings |
| [CORE-V-VERIF](../../examples/reference-core-v-verif/README.md) | OBI, interrupts, debugging, RVFI/RVVI, and ISS settings |
| [PicoRV32](../../examples/reference-picorv32/README.md) | Exercise: adding automated judgment to a simple testbench for a small CPU |

<a id="2026-11-21に加えた例とまだ例がない項目"></a>

### Examples added on 2026-11-21 and items with no examples yet

| Item | Description | State |
| --- | --- | --- |
| Formal verification of the nature of retirement | [Checks using signals equivalent to RVFI](../../examples/local-riscv-formal/README.md). Consistency of per-instruction results, memory accesses, registers, and PC linkage | A runnable example is available. All bounded checks, with no induction proofs. Only the configuration of `TRAPS=0` |
| Cross-checking with external references | Execute [40 tests of riscv-tests rv32ui](../../examples/local-riscv-official-tests/README.md) on the core and the custom ISS | A runnable example is available. The environment header is the minimal version (the core lacks `mhartid`, and the ISS cannot execute FENCE) Comparison of execution logs with arch-test, Spike, and Sail is not yet started |
| Integration of privilege and protection | [Integration of M/U modes and PMP](../../examples/local-riscv-priv/README.md). Access faults, timer and software interrupts, vector-style mtvec, interrupt nesting, WFI | A runnable example is available. S mode, paging integration, and Smepmp are not yet started |
| Debug | [Stop, resume, and single-instruction execution](../../examples/local-riscv-debug/README.md), abstract commands, dcsr and dpc, JTAG-based access | A runnable example is available. Partial implementation for instructional purposes; the implemented scope has been cross-checked against Debug Specification 1.0. Connection to external debuggers is not implemented |
| Atomic instructions | [LR/SC and AMO](../../examples/local-riscv-atomic/README.md), reservation invalidation, litmus tests | A runnable example is available. In circuits with an operation port, not yet integrated with the core |
| Out-of-order resource management | Invariants of [Rename table, free list, and reorder buffer](../../examples/local-rename-rob/README.md) | A runnable example is available. Proofs are limited to 4 ROB entries. Issue queue and load/store queue are not yet started |
| Floating-point | Rounding modes, exception flags, subnormals, NaN of [Adder](../../examples/local-fp-adder/README.md) | A runnable example is available. Multiplication/division, FMA, and conversion are not started. [CVFPU reference example](../../examples/reference-cvfpu-uvm/README.md) is read-only |
| Interrupt sources (2026-11-23, 11-29) | Request and completion of [PLIC-style controller](../../examples/local-plic/README.md), comparison and update procedure of [mtime and mtimecmp](../../examples/local-clint/README.md) | A runnable example is available. Not connected to the core's `mip`. CLIC, AIA, and multiple contexts are not yet started |
| Compressed instructions, M extension, and branch target prediction | Boundaries of 16-bit instructions, multiplication and division instructions, BTB, and return address stack | Not started. The multiplier unit is in [Pipelined multiplier](../../examples/local-mul-pipe/README.md), but it is not treated as an instruction |

## 8. Additional checks for a production implementation

| Additional checks | Description |
| --- | --- |
| Compatibility | Check against published criteria such as those in the RISC-V Architectural Test Suite. Specify the target profile and extensions |
| Large programs | OS boot, compiler testing, and benchmarks. Execution on emulation and FPGA, and the procedure to return to simulation upon failure. |
| Convergence of instruction sequence generation. | Coverage (instruction × operand × hazard × privilege × exception) reachability and the progression of new reachability per seed. |
| Scope of formal application. | Proven properties, depth, assumptions on memory and interrupts, and black-boxed portions. |
| Configuration matrix | Regression for each parameter such as presence of extensions, cache, predictor, and number of PMP entries. |
| Debugging and testing. | Debug module, trace, scan-MBIST, and switching to functional mode |
| Low power | WFI, clock gating, and wake-up from state retention ([Low-power verification](low-power-verification.md)) |
| Security | Privilege escalation, information flow via speculative execution, and access via debug ([Security verification](security-verification.md)) |

## 9. Primary sources

- [The RISC-V Instruction Set Manual](https://docs.riscv.org/reference/isa/): Instruction semantics (Volume I), and privilege, CSR, exceptions, PMP, and paging (Volume II). Existing examples list the referenced version and section in each README.
- [riscv-formal](https://github.com/YosysHQ/riscv-formal): Definition of RVFI, and configuration of per-instruction checks, register consistency checks, and PC continuity checks.
- [riscv-dv](https://github.com/chipsalliance/riscv-dv): Instruction stream generator. How to construct instruction sequences that target hazards and interrupts.
- [riscv-arch-test](https://github.com/riscv-non-isa/riscv-arch-test) and [riscv-tests](https://github.com/riscv-software-src/riscv-tests): Public test programs.
- [Spike](https://github.com/riscv-software-src/riscv-isa-sim) and [Sail RISC-V model](https://github.com/riscv/sail-riscv): External ISS and a model written in a form that can execute the specification.
- [RISC-V Debug Specification](https://github.com/riscv/riscv-debug-spec): Definitions of the debug module and debug mode.
- [Ibex verification description](https://ibex-core.readthedocs.io/en/latest/03_reference/verification.html): A public example combining a generator, concurrency, and coverage.
