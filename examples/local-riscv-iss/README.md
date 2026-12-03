# Comparing a RISC-V pipeline against an ISS one instruction at a time

[日本語](README.ja.md)

This is a tutorial for sequential comparison with an instruction set simulator (ISS), widely used in CPU verification. The instructions retired by a 5-stage RV32I core are compared one by one with the record of the same program executed by a Python-written ISS. The ISS implements only the instruction set definition and is unaware of the pipeline. Bugs tend to surface when inter-instruction dependencies, load-use hazards, branch squashes, and data-memory stalls overlap. Both a fixed instruction sequence and a constrained random instruction sequence are used.

## Sequential comparison of retired instructions

```mermaid
flowchart LR
  accTitle: Configuration for sequential comparison with the ISS
  accDescr: Assemble fixed and random instruction sequences, execute them in the ISS, and create a retirement record. The trace includes coverage marks derived from dependencies and the number of wait cycles for each data access. The testbench loads instructions and data into memory to drive the core, then compares the retired instructions in order against the trace.
  G["Fixed instruction sequences<br/>Random instruction sequences"] --> A["Assembler"]
  A --> I["ISS<br/>Retirement trace for each instruction"]
  A --> M["Instruction memory"]
  I --> E["Expected retirement sequence<br/>Coverage markers and wait cycles"]
  M --> C["5-stage pipeline core"]
  E --> T["Testbench<br/>Compare each instruction in retirement order"]
  C --> T
```

At retirement, compare the instruction address and full instruction word, the destination register and value written, and load/store addresses and data. Do not compare pipeline timing, as it differs between the ISS and the target. Instructions fetched after a branch and then squashed never retire, so they do not appear in the trace.

## Target core

[`rv32i_core.sv`](rtl/rv32i_core.sv) is a 5-stage pipeline: IF, ID, EX, MEM, WB. The instruction sequence in this example uses 32 RV32I integer instructions: word-load/store, branch, jump, and arithmetic. It halts on EBREAK. Instruction memory (16384 words) and data memory (256 words) are separate; data memory may delay responses. The core also supports [Branch predictor example](../local-branch-predictor/README.md)'s `PREDICT` parameter and performance counters, byte and halfword accesses for [Load/store example](../local-load-store/README.md), and [Exception and interrupt example](../local-riscv-traps/README.md)'s `TRAPS` parameter for machine-mode CSRs, exceptions, external interrupts, and MRET. [Example of privilege mode and PMP integration](../local-riscv-priv/README.md) uses `PRIV` for M/U modes, PMP, and interrupt extensions. [Debug example](../local-riscv-debug/README.md) uses `DEBUG` for debug mode and single stepping. With `TRAPS=1`, illegal-instruction detection uses the decoder proved in [Instruction decoder example](../local-riscv-decoder/README.md), so the build includes that decoder's RTL. This example runs with default `PREDICT=0`, `TRAPS=0`, `PRIV=0`, `DEBUG=0` settings and does not cross-check counters. Core mutations 5–27 are misimplementations of those examples and the SoC example incorporating the core (mutation 17).

| Status | Handling |
| --- | --- |
| Use the result of the previous instruction | Forward from EX/MEM |
| Use the result of the instruction two cycles ago | Forward from MEM/WB If both are available, use the newer one |
| Use the result of the instruction three cycles ago | The register file passes the value being written in the same cycle directly |
| Immediately after a load, use its result | Insert a one-cycle stall and forward from MEM/WB |
| Branch resolution and jump | Resolve the branch in EX and squash the next two instructions |
| Data memory wait | Stall all stages and insert a bubble into WB |
| Write to x0 | Discard. No forwarding either |

There is one point to be careful about regarding data memory waits. The instruction present in WB during the first wait cycle retires in that cycle, and the forwarding source disappears in the next cycle. Therefore, the instruction in EX retains the forwarded value during the wait.

| Cycle | WB | MEM | EX |
| --- | --- | --- | --- |
| t | `addi x24, x0, 77` (retirement) | `lw x25, 12(x10)` (wait) | `add x26, x24, x4`: Forward x24 from WB |
| t+1 | Availability | `lw x25, 12(x10)` (wait) | `add x26, x24, x4`: Use the value held in t |

## ISS and Retirement Trace

[`iss.py`](iss.py) contains the assembler, ISS, and instruction sequence generator. The ISS executes one instruction at a time according to the RISC-V unprivileged specification and records instruction retirements from address 0 through EBREAK. It has no pipeline stages or forwarding.

If the ISS and assembler are incorrect, the comparison will treat incorrect results as correct. The self-test checks the assembler's instruction words against LLVM's `llvm-mc` output for RV32 and compares the ISS results against values calculated by hand.

The testbench [`core_tb.sv`](tb/core_tb.sv) compares against the next expected trace entry each time a retirement occurs.

| Check label | Description |
| --- | --- |
| `ISS_FLOW` | The instruction address or instruction word differs (the control flow has deviated). |
| `ISS_DATA` | Written register/value, load/store address/data mismatch |
| `ISS_END` | Retirement count differs, does not stop, exceeds cycle limit |
| `ISS_MEM` | Data memory at stop differs from memory left by the ISS Errors in stores not read by subsequent loads are also visible |
| `ISS_X` | Retirement or stop signals are undefined |

## Directed and randomized instruction sequences

The fixed instruction sequence contains all 32 instructions and the following content in order

1. Arithmetic instructions using boundary values (0x80000000, 0xffffffff, 0x7fffffff)
2. Dependencies at distances 1, 2, and 3, and forwarding of the newer write among two writes to the same register
3. Write to x0 and read of x0 immediately after
4. Use immediately after a load, store of the loaded value, round-trip of store and load, branch on the loaded value
5. Forwarding across a pending load/store (scenario in the table above)
6. Taken and not-taken outcomes for each of the six branch instructions, and the instructions squashed after a branch
7. JAL and JALR using a register written immediately before as the base (including cases where the least significant bit of the target address is set to 0)
8. Loop that iterates three times (backward branch is taken twice)
9. Load and store using a register written by the immediately preceding instruction or the instruction two before as the base

Data accesses are delayed by 0 to 3 cycles sequentially, and in scenario 5 above, delayed by 2 or more cycles.

Random instruction sequences are a small-scale reflection of the concept of an instruction generator like [riscv-dv](https://github.com/chipsalliance/riscv-dv). Restrict branches and jumps to forward-only and ensure they always terminate. Fix x10 to the base of the data area, and use x1–x9 for other instructions. With 50% probability, read registers written by the previous three instructions to create many dependencies. Mix in 4% writes to x0. Delay data accesses by 1–3 cycles in 25% of cases.

Attach dependency markers derived from the ISS execution order (distance, use immediately after a load, branch outcome, etc.) to the retirement trace. Determine branch outcomes based on the conditions evaluated by the ISS, not on the address of the next instruction. Mark a transfer with a waiting access only if the transfer source is not a jump and the transferred value differs from the value before the write. The instructions immediately following a jump are squashed, so no forwarding takes place. If the candidate values are equal, incorrect forwarding can also leave the observed result unchanged. The testbench credits a coverage goal for a retirement tag only when the observed retirement matches the trace. The testbench observes data memory waits itself. The [Requirements catalog](requirements.json) defines 4 requirements and 16 goals. The directed instruction stream alone hits all 16.

## Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Also transfer results destined for x0. | `ISS_DATA` |
| 2 | In use immediately after a load, do not leave a cycle empty. | `ISS_DATA` |
| 3 | Calculate the JALR branch target using the register value before the transfer. | `ISS_FLOW` |
| 4 | The EX stage does not re-hold the forwarded value during data memory stalls. | `ISS_DATA` |

Using only randomly generated instruction streams, seeds 17–19 all detect mutations 1–3 with just 300 instructions each. Mutation 4 was detected in 2 of the 3 seeds with 300 instructions, and in all 3 seeds with 2000 instructions. Mutation 4 appears only when stalls and forwarding overlap in the same cycle. If no data access incurs a wait, neither the fixed nor the random instruction sequences can detect the fault. The self-test verifies this premise.

## Run the example

```sh
python3 examples/local-riscv-iss/run.py --out artifacts/riscv-iss
python3 examples/local-riscv-iss/run.py --profile nightly --out artifacts/riscv-iss-nightly
python3 -m unittest discover -s examples/local-riscv-iss/tests -v
```

Use [Shared procedure](../local-common/README.md). The configuration is one of `rv32i`. `--iterations` sets the length of a random instruction stream. Smoke uses 300 instructions with one seed, and nightly uses 2,000 instructions with each of three seeds. JUnit reports 7 smoke cases and 9 nightly cases. The "checked vectors" displayed by the runner is the number of lines read by the testbench. The count of matching retired instructions differs from the total count of initial values for instruction memory and data memory plus expected retirement entries. If the instruction sequence does not fit into the testbench memory (16384 instructions, 16384 retirements), vector generation will result in an error. There are 10 self-tests, and assembler matching requires `llvm-mc` and `llvm-objcopy` such as the Homebrew version of LLVM.

## Verification scope

On 2026-11-07, with Python 3.14.7 and the Icarus Verilog 14.0 development version, smoke/nightly, 16 targets, 4 types of mutations, and 10 self-tests succeeded. Assembler matching used `llvm-mc` of LLVM 23.1.4. In Verilator 5.052 with `--lint-only -Wall`, there are no warnings for any of the mutations 0 through 4.

The target of this example covers word-unit load/store, arithmetic, branch, and jump operations within RV32I. Separate examples cover byte and halfword accesses, branch prediction, exceptions and interrupts (including misaligned addresses, ECALL, and CSRs), user mode and PMP, and debug mode. FENCE, supervisor mode, compressed instructions, M extension, and cache are not handled. Comparisons are performed within the scope of the provided instruction sequences and do not demonstrate correctness for all instruction sequences. One method to demonstrate this formally is [riscv-formal](https://github.com/YosysHQ/riscv-formal). The bounded verification that scales down this approach is in [Formal checks at instruction retirement](../local-riscv-formal/README.md), and the cross-checking with test programs written by third parties is in [Public test program example](../local-riscv-official-tests/README.md).
