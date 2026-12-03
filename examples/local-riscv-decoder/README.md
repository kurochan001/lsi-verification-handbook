# Formally verifying a RISC-V instruction decoder across all instruction words

[日本語](README.ja.md)

The instruction decoder is a circuit that determines the instruction type, immediate value, and registers used from a 32-bit instruction word. Errors lurk in instruction words that rarely appear. Examples include a reserved shift amount in RV32, an M-extension multiply, FENCE with reserved fields, and the immediate of a long-distance branch. There are 2^32 possible 32-bit instruction words. The example generates an expected-value circuit from the official machine-readable RISC-V instruction tables and compares it against a handwritten decoder. Prove agreement on legality for every instruction word. For every legal encoding, also prove agreement on instruction type, immediate value, and which registers the instruction uses.

## Generate expected values from the official instruction table

```mermaid
flowchart LR
  accTitle: Generation of expected values from the instruction table and proof
  accDescr: Import the instruction table from riscv-opcodes, convert each instruction into a mask and match value, and generate the specification-side circuit. Give the handwritten decoder and the specification-derived circuit the same unconstrained instruction word. Prove agreement on legality, instruction ID, immediate, and register use.
  T["riscv-opcodes tables<br/>rv_i and rv32_i"] --> G["generate.py<br/>Convert to masks and match values"]
  G --> S["Specification-side circuit<br/>spec_decode.sv"]
  W["Arbitrary 32-bit instruction words"] --> D["Handwritten decoder<br/>rv32i_decoder.sv"]
  W --> S
  D --> A["Cross-checking with five assertions"]
  S --> A
```

The source of the expected values is the table from RISC-V International's [riscv-opcodes](https://github.com/riscv/riscv-opcodes). `extensions/rv_i` and `extensions/rv32_i` from commit `f24ac23` were copied unchanged into [`upstream/`](upstream/) with their BSD-3-Clause license. [`upstream.json`](upstream.json) records their origin and SHA-256 hashes.

The RV32I set used here comprises 40 instructions: 37 non-pseudo-instruction entries in `rv_i` and three shifts in the RV32 encodings defined by `rv32_i`. Each row of the table arranges fixed bit values and operand fields.

```text
add     rd rs1 rs2 31..25=0  14..12=0 6..2=0x0C 1..0=3
```

[`generate.py`](generate.py) converts each row into a mask and match value, generating [`spec_decode.sv`](spec_decode.sv). During generation, it is verified that all bits of the instruction word are covered by either a fixed value or an operand, and that no two instructions map to the same instruction word. Immediate values are assembled according to the immediate diagrams in the ISA manual for each instruction format (I, S, B, U, J, and shift amount).

Under [ISA manual](https://github.com/riscv/riscv-isa-manual/blob/main/src/unpriv/rv32.adoc), implementations ignore the `rs1` and `rd` fields of FENCE. Reserved combinations of `fm`, pred, and succ are also treated as normal FENCE instructions. Therefore, FENCE is treated as an instruction that does not read or write registers, and is considered a valid instruction regardless of the values of these fields.

## Handling of reserved instruction words

The ISA manual does not specify the behavior when a reserved instruction word is read. However, some platforms require an illegal instruction exception. The decoder in this example treats all instruction words not in the table as illegal (`legal=0`). This decoder also rejects 16-bit compressed instructions, M-extension and CSR instructions, and instructions defined only for RV64.

## Properties to prove

The harness [`decoder_formal.sv`](decoder_formal.sv) treats the instruction word as a free input and provides the same value to both the decoder and the specification-side circuit. Since the decoder has no state, all 2^32 combinations can be handled in a single problem.

For invalid instruction words, confirm that `legal=0`. The instruction number, immediate value, and register usage signal values at that time are not included in the proof target of this example.

| assert | Description |
| --- | --- |
| `ap_unique` | There is no instruction word that corresponds to two or more instructions (property in the table). |
| `ap_legal` | An instruction word that the decoder considers a valid instruction must completely match an instruction word corresponding to one in the table. |
| `ap_op` | For valid instructions, the instruction number must match the order in the table. |
| `ap_imm` | For valid instructions, the immediate value must match according to the instruction format. |
| `ap_regs` | For valid instructions, the presence or absence of writes to `rd` matches the presence or absence of reads from `rs1` and `rs2`. |

Six cover targets exercise a compressed instruction, FENCE with reserved fields, an RV64 shift encoding, an M-extension multiply, a CSR instruction, and a branch whose immediate bit 11 differs from its sign bit. Verify that the compared instruction types can actually be generated.

## Deliberate implementation faults

| ID | Faulty implementation | Number of erroneous instructions. | Counterexample instructions. | Formal counterexamples |
| --- | --- | --- | --- | --- |
| 1 | Determine the shift amount in RV64 form, and do not check bit 25 as reserved in RV32. | 98,304 (2.3×10^-5) | `0x02405013` (SRLI with shift amount 36). | `ap_legal` |
| 2 | Make `rd` and `rs1` of FENCE invalid if they are not zero. | 4,190,208 (9.8×10^-4) | `0x4135000f` | `ap_legal` |
| 3 | Examine only bit 30 of funct7 for arithmetic operations, incorrectly accepting instruction encodings such as those from the M extension. | 20,643,840 (4.8×10^-3) | `0x20044033` (with funct7=`0010000` as XOR) | `ap_legal` |
| 4 | Take bit 11 of the branch immediate from the sign bit, not `insn[7]` | 12,582,912 (2.9×10^-3) | `0x80006063` | `ap_imm` |

The values in parentheses represent the proportion of the total instruction word. Mutations 1 through 3 are errors that either treat invalid instruction words as valid or valid instruction words as invalid. Mutation 4 is an error in the immediate field of a valid instruction.

The formal proof identifies counterexamples for all four errors within seconds. In simulation, the results vary significantly depending on how the instruction word is constructed.

| Stimulus | Mutation 1 | Mutation 2 | Mutation 3 | Mutation 4 |
| --- | --- | --- | --- | --- |
| Instruction sequence [Example of comparison with an ISS](../local-riscv-iss/README.md) (fixed, 2000 instructions with seeds 17–19, totaling 6098 words) | 0 | 0 | 0 | 0 |
| 100,000 uniformly random instruction words (seeds 17, 18, and 19) | 1 / 2 / 0 | 109 / 90 / 84 | 485 / 506 / 484 | 272 / 301 / 289 |

The table values are the counts of instruction words where the decoder output deviated from the expected value. The ISS comparison example generates only legal RV32I instructions and uses nearby branch targets, so it misses all four mutations. In verification that executes and compares instructions, errors in determining illegal instruction words are not visible. With uniformly random instruction words, mutation 1, which has a small proportion of erroneous instruction words, was not found at all with seed 19.

## Run the example

Use the fixed version of [Shared formal verification procedure](../local-formal-common/README.md).

```sh
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-riscv-decoder/run.py
python3 examples/local-riscv-decoder/generate.py --check
python3 -m unittest discover -s examples/local-riscv-decoder/tests -v
```

The tasks consist of 6 items: proof (k-induction with depth 1), cover reachability, and counterexamples for 4 types of mutations (BMC with depth 8); JUnit also has 6 items. `run.py` stops without starting the proof if the generated `spec_decode.sv` does not match the imported table. `--demo-bug 1..4` introduces mutations into proof tasks and verifies that proofs fail.

There are nine self-tests.
- SHA-256 of the imported table, mapping of 40 instructions to decoder numbers, ensuring the artifact is up-to-date, and the generator rejecting duplicate, uncovered, or unknown operands.
- Check that the table decodes the machine words emitted by LLVM's `llvm-mc` for the 40 instructions and for `fence.tso` and `pause` as intended.
- In Icarus Verilog, check that the decoder matches the expected values for an encoding of every instruction in the table and for 20,000 random words. Each mutation differs in the counterexample instruction word. In the example instruction sequence compared with the ISS, no mutations are visible.

## Verification scope

On 2026-10-31, the YoWASP Yosys, SBY, and Z3 versions pinned in [Shared formal verification procedure](../local-formal-common/README.md) were installed in the dedicated Python 3.14.7 environment `artifacts/toolchains/formal-venv`. All six tasks passed, taking about 18 seconds of SBY time in total. Introducing four types of mutations into proof tasks caused all of them to fail. The 9 self-tests also succeeded (Icarus Verilog 14.0 development version, LLVM 23.1.4's `llvm-mc`). In Verilator 5.052 with `--lint-only -Wall`, there are no warnings for any of the mutations 0 through 4.

The target is the classification of RV32I base instructions. Compressed instructions (C), multiply/divide (M), CSR (Zicsr), FENCE.I (Zifencei), privileged instructions, and RV64 are all treated as invalid. For instruction execution and use in a pipeline, see [Example of comparison with an ISS](../local-riscv-iss/README.md). The decoder in this example was written separately from the decode portion of the core in that example. In the `TRAPS=1` configuration used by [Exception and interrupt example](../local-riscv-traps/README.md), the core uses the decoder's `legal` output to identify illegal instructions.
