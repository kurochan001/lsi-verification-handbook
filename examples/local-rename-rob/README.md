# Proving conservation in a rename table, free list, and reorder buffer

[日本語](README.ja.md)

An out-of-order processor assigns a distinct physical register to the logical register written by each instruction (register renaming). Physical registers are taken from the free list and returned to the free list when no longer needed. If a register is not returned, the available count decreases continuously until the processor stops (leak). If a register is returned twice, the same physical register is shared by two instructions, corrupting the value (double free). In both cases, symptoms appear only after a long time has passed since the error occurred, making them difficult to detect by comparing simulation outputs alone.

In this material, we formally prove the invariant that "each physical register exists in exactly one location" for a small circuit having only a rename table, free list, and reorder buffer, across all input sequences. Additionally, we compare it with a sequential execution model that does not perform renaming using simulation.

The position of this work within the overall processor verification is described in [Processor verification workflow](../../docs/method/processor-verification.md). Execution of the instruction itself is handled in [Compare a processor core with an ISS](../local-riscv-iss/README.md).

## Invariants

A physical register resides in one of the following three locations.

```mermaid
flowchart LR
  accTitle: The three locations of a physical register and the transitions between them
  accDescr: A physical register is located in exactly one of the following: the free list, the latest mapping, or the old mapping stored in the reorder buffer. On allocation, one free entry enters the mapping table, and the entry previously in the mapping table moves to the buffer as an old mapping. On retirement, one old mapping entry returns to the free list. On squashing, in reverse of allocation, one entry from the mapping table returns to the free list, and one old mapping entry returns to the mapping table.
  F["Free list <br/> free"] -->|&quot,Allocation&quot,| M["Latest mapping <br/> logical register points to"]
  M -->|&quot,Allocation: remember previous mapping&quot,| O["Reorder buffer <br/> old mapping"]
  O -->|&quot,Retirement: release old mapping&quot,| F
  M -->|&quot,Undo: revert allocation&quot,| F
  O -->|&quot,Undo: revert to previous mapping&quot,| M
```

| Location | Meaning |
| --- | --- |
| Availability | In the free list |
| Allocated | Pointed to by any logical register in the latest mapping |
| Pending retirement | The instruction in the buffer remembers "the old mapping it replaced". It is freed when the instruction retires |

The conservation law states that each physical register is located in exactly one of these three places. If it is in zero places, it is a leak; if in two or more places, it is a double free or a broken mapping table.

The same physical register can also be viewed from the owner's perspective. The owner is exactly one of the following: the free list, the retired mapping table (committed state), or an instruction in the buffer (the destination to which it writes its result). This second viewpoint is used to prove that executing instructions do not overwrite committed values.

From the conservation law, a relationship regarding the number of free entries also follows. If the number of physical registers is P, the number of logical registers is L, and the number of instructions in the buffer is n, then the number of free entries is always P − L − n. Therefore, the free list becomes empty only when n = P − L. The maximum number of instructions that can be in flight is the smaller of the buffer size and P−L.

## Circuit under test

[`rename_rob.sv`](rtl/rename_rob.sv) allocates one instruction per cycle and retires one instruction. Instructions write only to one logical register.

| Operation | Input | Behavior |
| --- | --- | --- |
| Assignment | `alloc_valid` and `alloc_dst` | Provide the physical register with the smallest index that is free and the buffer tail location (`alloc_tag`). If `alloc_ready` is 0, do not accept. |
| Complete | `done_valid`, `done_tag`, `done_value`, `done_exc` | Write the instruction result to the physical register and mark it as complete. Completion with exceptions also occurs. |
| Flash memory | `flush_valid` and `flush_tag` | Cancel all instructions younger than the instruction in `flush_tag`. Instructions in `flush_tag` remain (branch misprediction) |
| Commit | `commit_en` | If the head instruction has completed, it retires (`retire_valid`) or issues a trap (`trap_valid`) in that cycle |
| Read | `rd_addr` | Committed value (`rd_value`) |

The decisions are as follows

- **Conditions for rejection**: When the buffer is full, when there are no free physical registers, during undo, or in the cycle a flush or exception was received Locations and registers freed by retirement in the same cycle cannot be used for allocation in that cycle
- **Undo method**: Does not maintain checkpoints Return one instruction per cycle from the end of the buffer (rollback). Write back the old mapping to the logical register of the returned instruction, and return the physical register of that instruction to the free list. In the middle, `walking` is 1, and it does not accept allocation, retirement, or new flushes. It accepts completion.
- **Precise exception**: Instructions that complete with an exception do not retire. When it reaches the head, `trap_valid` is asserted, and it rolls back that instruction itself and all younger instructions. When the rollback ends, the latest mapping becomes the same as the retired mapping, and the committed values are in the state immediately before the exception instruction.
- **Ignoring completions**: Completions to locations not in the buffer and second completions to already-completed instructions do not change anything. It is an environmental promise not to send completions for old instructions after the location of a canceled instruction has been reused by the next instruction.
- **Reset**: Synchronous reset. Logical register i corresponds to physical register i, with its value set to 0, leaving the remaining physical registers free.

## Properties to prove formally

[`formal.py`](formal.py) proves the properties written in the `` `ifdef FORMAL`` section of the RTL using [Shared formal verification procedure](../local-formal-common/README.md). No constraints other than applying reset initially are placed on the inputs. Allocation, completion, flush, and commit can arrive with any values, in any order, and simultaneously.

The conservation law is stated for 'any one chosen physical register'. Give the solver a free choice of the register number `f_p` (`anyconst`), then count all locations that contain that one register. Since it is proven to hold regardless of which number is chosen, it becomes a proof for all physical registers. The approach of counting all registers in a loop did not finish the proof in time ([Proof size](#provable-size)).

| Checks | Description |
| --- | --- |
| `ap_no_leak` | The selected physical register is in one of: free, allocated, or waiting for retirement. |
| `ap_no_double` | Cannot be present in more than one location |
| `ap_owner` | The owner is exactly one of: the free list, the retirement mapping, or an instruction in the buffer. |
| `ap_restore` | The latest mapping points to the physical register of the youngest instruction that writes it, for any logical register. If none, it points to the retired mapping. Including that the mapping table is correctly restored after rollback, and that the two mapping tables match when the buffer is empty |
| `ap_stall` | Allocation occurs only when there is space in the buffer and there are free physical registers |
| `ap_trap` | Instructions with exceptions do not retire |
| `ap_flush_keeps` | Instructions explicitly targeted by a flush remain in the buffer until rollback is complete |
| `ap_committed_stable` | While the selected physical register remains committed, its value does not change |

The induction proof required three auxiliary invariants. These are also proven in the same task. They are not specified as assumptions (assume).

| Auxiliary | Description |
| --- | --- |
| `ai_chain` | The old mapping remembered by the instruction is the physical register of the instruction that wrote to the same logical register immediately before. It is the corresponding entry that has been retired |
| `ai_range` | The numbers in the table refer to the physical and logical registers that exist |
| `ai_count` | The number of instructions is less than or equal to the buffer size |

Without `ai_chain`, the correctness of the old entry written back during rollback cannot be shown by one-step induction.

`scenario-cover` checks that five scenarios can occur: a rejected allocation, allocation and retirement in the same cycle, rollback of two instructions writing the same architectural register, an exception with younger instructions in flight, and allocation after rollback.

<a id="証明できた大きさ"></a>

### Provable size

The proof is k-induction (depth 4) using Z3. It is a proof for input sequences of all lengths, not a bounded check.

| Configuration | Logical, physical, and buffer | The upper bound | Proof |
| --- | --- | --- | --- |
| `rob4` | 4, 10, 4 | Buffer (6 entries available) | Proven (approx. 110 seconds) |
| `free3` | 4, 7, 4 | Free list (3 entries available) | Holds (approx. 30 seconds) |

For the eight-entry buffer configuration (4, 7, 8), the local run timed out after 200 seconds. No proof was obtained. The configuration with 8 entries has been verified using simulation only. A passing bounded check is reported as a bounded result, without claiming an unbounded proof.

The proof covers resource conservation, register mappings, acceptance, exception and flush handling, and preservation of committed values. We do not prove that the values of in-flight instructions are correctly retired. We verify this with simulation.

## What simulation checks

[`model.py`](model.py) is a model that does not perform register renaming. It holds only a list of in-flight instructions ordered by program order and the committed values for each logical register. It does not hold physical registers, pointers, or a free list. We determine the number of acceptable instructions from the specification: 'the smaller of the buffer size and P−L'.

The [`rename_rob_tb.sv`](tb/rename_rob_tb.sv) testbench executes one operation per row. Because the implementation chooses `alloc_tag`, the testbench tracks its association with each instruction sequence number. Physical register numbers are not compared against expected values.

| Check label | Description |
| --- | --- |
| `RR_READY` | Whether allocation is accepted or rejected matches the model. |
| `RR_RETIRE` | Instructions retire in the correct order, and cycles where instructions should not retire do not see retirement. |
| `RR_VALUE` | Values that retire. |
| `RR_TRAP` | Exceptional instructions do not retire; they are reported as exceptions, and the buffer empties. |
| `RR_FLUSH` | The number of instructions remaining after a flush. |
| `RR_STATE` | Results of reading committed values from all architectural registers |
| `RR_RESTORE` | Every cycle: the latest mapping points to the youngest instruction or a retired mapping |
| `RR_DOUBLE` and `RR_LEAK` | Every cycle: a physical register exists in two or more locations or in no location |
| `RR_RESET`, `RR_WALK`, and `RR_X` | Empty after reset, unwinding is complete, and there are no Xs in the outputs and the table |

The three checks every cycle involve the testbench recounting the circuit's table (an output port for checking) The same content as the formal properties is viewed using a different notation (a loop over all registers)

### Directed scenarios and goals

The fixed scenario consists of 66 operations and follows the same procedure regardless of configuration The scenarios cover flushing two instructions that write the same architectural register, filling the allocation capacity and rejecting further allocations, a duplicate completion, a flush with no younger instructions, allocation concurrent with retirement (accepted and rejected cases), a precise exception with younger instructions, completion for a cancelled instruction, an exception alone, and reset with instructions still in flight. Random stimuli select these operations with weights.

[Requirements catalog](requirements.json) lists 6 requirements and 17 targets. In either configuration, the fixed scenario alone reaches all 17 targets. The completion count cross-checks five categories: number of operations, accepted allocations, retirements, exceptions, and flushes.

## Six errors and the tests that find them

| ID | Fault | Simulation | Formal counterexamples |
| --- | --- | --- | --- |
| 1 | On rollback, do not return the physical registers of the canceled instructions to the free list (leak). | `RR_LEAK` | `ap_no_leak` |
| 2 | On retirement, free the physical registers just committed in addition to the old mappings (double free). | `RR_DOUBLE` | `ap_no_double` |
| 3 | On rollback, write back the mapping of the retired instruction rather than the one from the previous step. | `RR_RESTORE` | `ap_restore` |
| 4 | Allocation does not check the buffer and remaining free entries. | `RR_READY` | `ap_stall` |
| 5 | The faulty flush also cancels the named instruction. | `RR_FLUSH` | `ap_flush_keeps` |
| 6 | Retires instructions with exceptions as-is. | `RR_TRAP` | `ap_trap` |

- **Mutation 1** does not appear in the output for a long time. Each accepted instruction consumes one free entry. Acceptance stops only when no entries remain. The conservation-law check finds the error in the cycle where it was forgotten to be returned.
- In **Mutation 2**, released physical registers remain in the mapping table. When the next allocation takes it, two logical registers point to the same physical register, and the committed value is overwritten. In formal verification, the owner becomes two, so `ap_owner` also fails simultaneously.
- **Mutation 3** appears only when two instructions writing the same logical register are executing, and only the younger one is squashed. If only one instruction writes the same logical register, the previous mapping and the retired mapping are the same. The fixed scenario creates this sequence.
- **Mutation 4** overwrites the head of a full buffer in configuration `rob4`, and allocates from a free list with no space in configuration `free3-rob8`. Both are detected at the point of receiving an allocation that should have been rejected.

The formal counterexample requires that the test in the table fails under bounded verification (depth 12). Build failures, timeouts, and failures of other tests alone are not counted as detections.

## Run the example

Simulation runs only with Icarus Verilog. The formal method uses the fixed version of [Shared formal verification procedure](../local-formal-common/README.md) with Yosys, SBY, and Z3.

```sh
python3 examples/local-rename-rob/run.py --out artifacts/rename-rob
python3 examples/local-rename-rob/run.py --profile nightly --out artifacts/rename-rob-nightly
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-rename-rob/formal.py --out artifacts/rename-rob-formal
python3 -m unittest discover -s examples/local-rename-rob/tests -v
```

The simulation uses [Shared procedure](../local-common/README.md). The configurations are `rob4` (4 logical, 10 physical, 4 buffers) and `free3-rob8` (4 logical, 7 physical, 8 buffers). Smoke tests use 300 operations × 1 seed, and nightly tests use 3,000 operations × 3 seeds, with fixed scenarios added. `--demo-bug 1..6` introduces mutations into normal verification to cause failures. Formal `--demo-bug` accepts only 1 through 4 due to common procedure constraints. Counterexamples for mutations 5 and 6 are verified using `detect-mutation5` and `detect-mutation6` of the normal plan.

## Evidence

Simulation saves the common workflow’s `manifest.json` and `builds.json`, per-case `vectors.txt`, `simulation.log`, `wave.vcd`, and `result.json`, plus `coverage.json`, `summary.json`, and `junit.xml`. Formal verification retains the SBY working directory per task, a list of compiled properties (`inventory`), waveforms and witness files for counterexamples and reachability examples, `coverage.json`, `summary.json`, `junit.xml`. If the list of properties differs from the plan, the proof is considered failed even if it holds.

## Verification scope

On 2026-11-21, the following succeeded with Python 3.14 on macOS arm64, Icarus Verilog 14.0 development version, YoWASP version of Yosys 0.70 (including SBY), and Z3 4.15.3.

- Simulation: 18 smoke tests and 22 nightly tests (JUnit) for 2 configurations, 17 targets, and detection of 6 mutations (per configuration). Additional seeds 1, 2, 3, and 99 with 2,000 operations also passed.
- Formal: 16 tests (JUnit) for 2 configurations × 8 tasks. 2 proofs, 5 targets × 2 configurations reached, and 6 counterexamples for mutations × 2 configurations. Total time was approximately 4 minutes, with proofs taking approximately 110 seconds (`rob4`) and approximately 30 seconds (`free3`).
- 18 self-tests. `verilator --lint-only -Wall` had 0 warnings with default and 2 configuration parameters. Latch-free with Yosys `synth` in the YoWASP version.

This example has not been run on Linux or with kirimasim.

The following items are outside the scope of this exercise.

- Instruction execution itself is not handled. There is no issue queue, operand waiting, load/store queue, branch prediction, or instruction decode. Instructions only write one logical register; there are no instructions that do not write, nor special handling for the zero register.
- Only one instruction allocation and one instruction retirement per cycle. Simultaneous allocation and retirement of multiple instructions (superscalar) are not handled.
- Rollback is the only form of cancellation. One-cycle restoration via checkpoints and performance during rollback are not handled.
- The formal proofs cover configurations with four logical registers, either ten or seven physical registers, and four buffer entries. The configuration with an eight-entry buffer has not been proved. The values of in-flight instructions and the order of retirement are verified using simulation only.
- The environment is guaranteed not to send stale completions arriving after the location of a cancelled instruction has been reused. In an actual core, it must be verified together with execution-side cancellation.
- Integration into an actual core, area, and operating frequency are not addressed.

## Primary sources

- J. E. Smith and A. R. Pleszkun, "Implementing Precise Interrupts in Pipelined Processors," IEEE Transactions on Computers, vol. 37, no. 5, 1988: The concept of precise exceptions using a reorder buffer. The text and figures are not reproduced here.
- K. C. Yeager, "The MIPS R10000 Superscalar Microprocessor," IEEE Micro, vol. 16, no. 2, 1996: A published explanation of the method that uses a mapping table, a free list, and releases old mappings upon instruction retirement. The circuit in this material is an original design that uses only the concepts of that method.
- [Explanation of the rename stage in BOOM (Berkeley Out-of-Order Machine)](https://docs.boom-core.org/en/latest/sections/rename-stage.html): Configuration of the mapping table and free list in a publicly available out-of-order core.
- [SBY documentation](https://yosyshq.readthedocs.io/projects/sby/en/latest/): Handling of induction on k and `anyconst`.
- [Formal verification procedure](../../docs/method/formal-verification.md): Prove auxiliary invariants without assuming them; distinguish between bounded verification and proof.
