# Formally checking RISC-V retirement with RVFI-like signals

[日本語](README.ja.md)

[Comparison with the ISS](../local-riscv-iss/README.md) verifies the core within the range of the provided instruction sequence. This material examines the same core (`TRAPS=0` default configuration) without fixing the instruction sequence. Instruction and data memory may return arbitrary values. Bounded model checking (BMC) checks results of retired instructions, memory accesses, register consistency, and PC continuity for every execution from reset through the specified step bound.

This is a simplified version of [riscv-formal](https://github.com/YosysHQ/riscv-formal)'s approach (performing separate checks per instruction, register checks, and PC checks for the retirement signal RVFI). riscv-formal itself is not used. All checks are bounded, with no proofs by induction. Its position within the overall processor verification is described in [Processor verification workflow](../../docs/method/processor-verification.md).

## Test configuration

```mermaid
flowchart LR
  accTitle: Given arbitrary instructions and data, perform four types of checks using the retirement signal.
  accDescr: The solver is free to choose the instruction memory and data memory read values, and data memory waits. The core is unchanged, the wrapper generates RVFI-equivalent signals from the retirement port and data bus. Independent expected results are derived from the instruction word. Separate tasks check the results, memory accesses, register consistency, and PC continuity. Verify reachability and also confirm that counterexamples appear with core mutations.
  A["Arbitrary instruction word <br/> (assumed limited to target instructions)"] --> C["rv32i_core<br/> unchanged"]
  B["Arbitrary read data and waits"] --> C
  C --> W["rvfi_formal.sv<br/> generates <br/> RVFI-equivalent signals from the retirement port and data bus"]
  W --> R["Result <br/> number and value"]
  W --> M["Memory access <br/> address, lane, data"]
  W --> G["Register consistency"]
  W --> P["PC connectivity and halt"]
  W --> V["Reachability check (cover)"]
```

The core [`rv32i_core.sv`](../local-riscv-iss/rtl/rv32i_core.sv) is not modified. The formal wrapper [`rvfi_formal.sv`](rvfi_formal.sv) incorporates the core with named connections and uses only existing ports.

## Specification (contract)

| Item | Description |
| --- | --- |
| Target | `rv32i_core` with `TRAPS=0`. Branch prediction has three `PREDICT` configurations: 0 (none), 1 (static), and 2 (dynamic) |
| Instruction | RV32I: LUI, AUIPC, JAL, JALR, 6 branch types, 5 load types, 3 store types, 9 immediate operations, 10 register operations, and EBREAK. Assume the instruction memory returns only instruction words within this range (`as_legal`). |
| Target address | Assume the target addresses for JAL and branches are multiples of 4. The target address for JALR is determined by the register value, so no restriction is applied. |
| Data memory | Read data is arbitrary. Response waiting is "none" or "arbitrary" depending on the task. |
| Reset | Apply synchronous reset for only the first cycle, then leave it deasserted. |
| Register | Since it is not reset, the initial value is arbitrary. Treat only the registers written by retired instructions as "known values". |
| Stall | After an EBREAK retires, nothing else retires. |

This core's `TRAPS=0` configuration excludes misaligned loads and stores. The configuration in [Exception and interrupt example](../local-riscv-traps/README.md) checks the corresponding exceptions. For misaligned accesses, lane and data checks are not performed.

### RVFI-equivalent signals and how they are generated

The core's retirement port lacks the values of the registers read by the instruction and the next PC. The wrapper supplements these using only what is observable from outside the core.

| Signal | How to create |
| --- | --- |
| `rvfi_valid`, `rvfi_insn`, and `rvfi_pc_rdata` | Retirement port `ret_valid`, `ret_insn`, and `ret_pc`. Excluding the first cycle before reset. |
| `rvfi_order` | The wrapper counts retirements. |
| `rvfi_rd_addr` and `rvfi_rd_wdata` | Retirement port `ret_rd` and `ret_wdata`. |
| `rvfi_rs1_addr` and `rvfi_rs2_addr` | From the instruction word. Zero for unused instructions. |
| `rvfi_mem_addr`, `rvfi_mem_rmask`, `rvfi_mem_wmask`, `rvfi_mem_rdata`, `rvfi_mem_wdata` | From the data bus transfer (address, byte enable, read data, write data) one cycle earlier. The instruction retires in the cycle following the transfer. |
| `rvfi_rs1_rdata` | For loads and stores only, compute by subtracting the immediate from the bus address. |
| `rvfi_rs2_rdata` | For word stores only, compute from the bus write data. |
| `rvfi_pc_wdata` | Cannot be obtained from the core. Calculate the expected next PC from the instruction word and compare it with the PC of the next retired instruction. |
| Stall (equivalent to halt). | The wrapper records the EBREAK retirement. |

Small functions derive the expected result from the instruction fields without copying the core's expressions: `compute` for arithmetic, `branches` for branch conditions, and `legal` for the supported instruction set. For operand values, use the 'last value written at retirement' of the two tracked registers. The register numbers to track are constants freely chosen by the solver (`anyconst`), so every register pair has been checked.

## What to verify

The checks are divided into four groups, with only one group compiled per task. Result checks are further divided by operation type, following the same approach as riscv-formal, which separates execution per instruction.

| Group | Assertion | Description |
| --- | --- | --- |
| Result | `ap_rd_addr` and `ap_rd_value` | The number of the register to write matches the instruction fields, and no write is performed to x0. The value matches the value determined from the latest values of the instruction and operands. |
| Memory access | `ap_bus`, `ap_load`, `ap_store`, `ap_mem_addr` | Bus transfers are only for loads and stores that retire in the next cycle, and loads and stores always forward in one cycle. The load value is extracted from the address's byte lane and sign- or zero-extended. The store's byte enable and data match the instruction's width and address. The address is rs1 plus the immediate value. |
| Register consistency | `ap_reg_rs1` and `ap_reg_rs2` | The value actually read by the instruction appearing on the bus matches the value last written to that register upon retirement. x0 is 0. |
| PC connectivity | `ap_pc_first`, `ap_pc_chain`, and `ap_halt` | The first retirement is PC 0. The PC of each retirement is the next PC determined from the previous retirement. No retirement occurs after an EBREAK. |

"Uniqueness of retirement" is checked with `ap_pc_chain` and `ap_bus`. If the same instruction is retired twice, the PC of the second retirement does not match the next PC of the previous retirement (excluding self-jumping instructions). If a memory access occurs twice, it results in a transfer without a corresponding retirement.

### Depth and its basis

From reset deassertion to the first instruction retiring after passing through the 5-stage pipeline takes 6 steps.

| Task | Smoke depth | Nightly depth | Number of instructions that can retire (when there is no waiting or squashing) |
| --- | --- | --- | --- |
| PC continuity, register consistency | 11 | 12 | smoke 5, nightly 6 |
| Results (5 types), memory access | 10 | 10 | 4 |
| Confirmation of reachability | 16 | 16 | － |

Four instructions suffice to exercise forwarding from one, two, and three instructions earlier, a load-use dependency with a one-cycle stall, and a branch and the flush it causes. The depth is kept shallow for result and memory access checks because exploring a 32-bit data path is time-consuming. At a depth of 11, addition/subtraction and logical operation tasks take 4–10 minutes each, exceeding 17 minutes in total. Errors that first appear beyond this depth are not found by this check.

Data memory waits significantly expand the search space. Most tasks therefore run without waits. Only two separate tasks allow arbitrary waits, checking the addition/subtraction result and PC continuity. Instruction sequence excluding shift and compare instructions).

### Confirmation of reachability

`none-scenario-cover` finds traces for 16 scenarios: LUI, AUIPC, JAL, JALR, a taken branch (the branch target retires immediately after the conditional branch), a branch not taken, a halfword load from lane 2, a byte store to lane 3, an immediate ALU operation, a register ALU operation, forwarding from one or two instructions earlier, a load-use dependency, a store after a memory stall, a read of the tracked register, and a halt after at least three instructions.

As a diagnosis of overconstraint, it also verifies that keeping the core in reset prevents reaching any of the 16 situations (`none-overconstrained`).

### Differences between mutations and comparison with the ISS

For core mutations 1 through 12, it is required that counterexamples appear in the planned assertions. The "Formal" column in the table below shows the results actually executed in this material. The "Comparison with ISS" column contains quotes of the results recorded by the README and runner for each example.

| Mutation | Fault | Comparison with ISS (existing example) | Formal (this example) | Counterexample steps |
| --- | --- | --- | --- | --- |
| 1 | Also forward results to x0 | Detection. Detected with all seeds even with 300 random instructions ([ISS comparison](../local-riscv-iss/README.md)) | Detected (`ap_rd_value`) | 7 |
| 2 | Does not stall for use immediately after a load | Detected (same as above) | Detected (`ap_rd_value`) | 7 |
| 3 | Uses the value before forwarding for JALR branch target | Detected (same as above) | Detected (`ap_pc_chain`) | 10 |
| 4 | Does not hold the forwarded value during memory wait states | Detection. Requires an instruction sequence where waits and forwards overlap; detected in 2 of 3 seeds with 300 random instructions (same as above) | Detected (`ap_rd_value`, task with arbitrary wait states) | 9 |
| 5 | Resume from the target of a branch that was predicted to be taken but was not. | Detected ([Branch predictor](../local-branch-predictor/README.md)) | Detection (`ap_pc_chain`, static prediction) | 9 |
| 6 | Cancel even if the prediction was correct. | Not found in retirement comparison. Detected by performance counters (same as above) | **Not detected** (PC chain passed) | － |
| 7 | Static prediction direction is reversed | Not found in retirement comparison. Detected by performance counters (same as above) | **Not detected** (PC chain passed) | － |
| 8 | IF prediction overwrites the cancellation from EX | Detection. In the 300-instruction static prediction, only 1 seed (same as above) | Detection (`ap_pc_chain`, static prediction) | 9 |
| 9 | Zero-extend LB and LH | Detected ([Loads and stores](../local-load-store/README.md)) | Detected (`ap_load`) | 6 |
| 10 | Stores always write to the lowest lane | Detection. However, the store retirement record is correct and appears when that word is read later (same as above) | Detection (`ap_store`). Identifiable from the bus transfer of the store itself | 6 |
| 11 | Loads ignore the least significant bit of the address | Detected (same as above) | Detected (`ap_load`) | 6 |
| 12 | Forward the load value from WB without extension | Detection. Only when used immediately after the load; 2 out of 3 seeds in the 300-instruction random (same as above) | Detected (`ap_rd_value`) | 8 |

The following can be read.

- **Sequence-dependent errors (mutations 4, 8, 12)** has seeds that hit and seeds that do not hit in random instruction sequences. Formal verification always finds the shortest counterexample within the depth range.
- **Errors that do not change the result (mutations 6, 7)** is not found by either method in checks that examine the retirement value. Performance properties (such as the number of cancellations) must be checked separately. This material does not have performance properties.
- **Store error (mutation 10)** appears only in later reads when compared with the ISS. Directly inspecting bus transfers reveals the issue immediately.
- Mutations 13–17 affect exception and interrupt handling with `TRAPS=1`. They have no effect in this example, which uses `TRAPS=0`. Not executed.
- Mutations 18–27 affect privileged and debug features enabled by `PRIV=1` and `DEBUG=1`. They lie outside this example's scope. Not executed.

Some errors are not found by formal verification. The checks can miss bugs that first manifest beyond the depth bound, bugs in unsupported instructions or misaligned accesses, and performance defects. Comparisons with the ISS can handle long instruction sequences and actual memory contents (reading back written values), so both are used.

## Run the example

Fixed versions of Yosys, SBY, and Z3 are required ([Shared formal verification procedure](../local-formal-common/README.md)).

```sh
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-riscv-formal/run.py --out artifacts/riscv-formal
python3 examples/local-riscv-formal/run.py --profile nightly --out artifacts/riscv-formal-nightly
python3 examples/local-riscv-formal/run.py --demo-bug 3 --out artifacts/riscv-formal-demo   # Exit code 1
python3 -m unittest discover -s examples/local-riscv-formal/tests -v
```

- `--profile nightly` increases the depth of PC connectivity and register consistency checks by one, and performs result and memory access checks in both static and dynamic prediction configurations.
- `--demo-bug 1..12` injects mutations into the core of normal tasks. The relevant checks fail, and the exit code is 1.
- `--jobs` (default 4) sets the number of parallel tasks. `--formal-timeout` (default 900 seconds) limits the time per task. The time varies significantly depending on other loads.

smoke has 28 tasks, and nightly has 40 tasks. JUnit has 32 items/44 items, adding the tool version, reachability goals, requirements, and four input invariants.

## Evidence

- `manifest.json`: Task plan (configuration, depth, and parameters) and SHA-256 hashes of the inputs (wrapper, core, decoder, PMP, and runner).
- `tools.json` and version log.
- Per-task directory: `task.sby`, copied source, SBY logs, VCD and witness files for counterexamples and reachability examples, `result.json` (judgments, elapsed time, and lists of compiled assertions, assumptions, and coverage).
- `coverage.json` (reached goals), `requirements.json` (judgments for 6 requirements), `summary.json`, `junit.xml`.

For each task, cross-check the names of assertions, assumptions, and coverage included in the compiled model against the plan. Passing a model that was not checked is treated as an error. Counterexamples are required to appear with witness files for the expected assertions. Tool errors and timeouts are not counted as either detection or pass.

## Scope and exclusions

- **This is a bounded check.** It covers executions up to 10–12 steps from reset (four to six instructions). Results and memory accesses are limited to 10 steps (4 instructions). This is not a proof for all instruction sequences. Inductive proofs have not been attempted.
- **An operand value is checked only if its register is x0 or is being tracked and has been written by a retired instruction.** For an instruction that uses a value present before reset, only the register number is checked.
- **The next PC cannot be obtained directly from the core.** The check uses the PC of the next instruction to retire, so it cannot check the next PC of the final retired instruction.
- **The effects of source-register reads are observable only through load/store addresses and the write data of word stores.** The register-consistency check covers only these observable reads.
- **The instruction memory may return different instruction words for the same address on each read.** This allows a wider range of behavior than a real memory. The data memory also holds no state, and it does not check that written values can be read back later.
- The scope excludes FENCE, ECALL, CSRs, exceptions and interrupts (`TRAPS=1`), privileged modes, debug, compressed instructions, and the M extension. This example leaves the result unspecified for misaligned loads or stores and for a JALR target that is not a multiple of four.
- Performance (number of rollbacks, prediction accuracy), fairness, and progress in cases where waits persist indefinitely are not checked.
- Upstream checks of riscv-formal (per-instruction generated checks, `liveness`, `causal`, `unique`, etc.) are not executed. Since this is not a cross-check against an external reference, the risk remains that the wrapper and the core share the same misunderstanding. The expectation is written differently for the core, and the self-test verifies that introducing an error in one location of the wrapper's expectation produces a counterexample with an unchanged core.

## Primary sources

- [Explanation of RVFI in riscv-formal](https://github.com/YosysHQ/riscv-formal/blob/main/docs/source/rvfi.rst): Definition of the retirement signal. [Check procedure](https://github.com/YosysHQ/riscv-formal/blob/main/docs/source/procedure.rst): Division of per-instruction checks, register checks, and PC checks. The source is not incorporated.
- [The RISC-V Instruction Set Manual, Volume I](https://docs.riscv.org/reference/isa/) chapter on the RV32I base integer instruction set: results of each instruction, immediate formats, and load extensions. The main text is not copied.
- [SBY documentation](https://yosyshq.readthedocs.io/projects/sby/en/latest/): bounded model checking and cover execution.

## Verification scope

On 2026-11-21, with Python 3.14 on macOS arm64, YoWASP version Yosys 0.70 (including SBY), and Z3 4.15.3, 32 smoke tests, 44 nightly tests, and 14 self-tests succeeded. With no other load and 4 parallel jobs, smoke took about 1 minute and nightly took about 3 minutes. When another heavy process was running on the same machine, the same task sometimes took more than 10 times longer. This example has not been run on Linux.

On the same day, the reachability target condition `cp_taken` was fixed due to review comments. Previously, even after JAL or JALR, the condition of "retirement of arithmetic instructions after PC discontinuity" was satisfied. An additional condition records whether the immediately preceding retirement was a conditional branch. Only a taken conditional branch now counts toward that target. After the fix, 32 smoke tests succeed, and all 16 targets are reached. nightly has not been run after this change.

During the creation of this example, parameters for privilege mode and debugging were added to the core. The above results are from a configuration where those values were set to the default 0.
