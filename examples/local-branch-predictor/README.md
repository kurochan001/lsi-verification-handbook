# Checking branch prediction with architectural results and performance counters

[日本語](README.ja.md)

Branch prediction is a mechanism that speculatively fetches instructions by predicting branch targets, thereby reducing pipeline stalls. Prediction affects only performance and must not alter the execution results of instructions. Conversely, if the recovery procedure upon a misprediction is incorrect, the results will change. If the count of prediction hits and misses is incorrect, the results remain correct but execution becomes slower. This example adds a predictor to the [Example of sequential comparison with the ISS](../local-riscv-iss/README.md) RV32I core and verifies it using two methods. For any predictor, the retirement sequence matches that of the ISS, and the performance counter values are as expected.

## Predict, and if mispredicted, recover.

```mermaid
flowchart LR
  accTitle: Branch prediction and recovery from misprediction
  accDescr: If IF fetches a branch or JAL and the predictor predicts taken, fetch from the target address next. Compare the actual outcome with the prediction in EX, if they differ, re-fetch from the correct address and invalidate the subsequent two instructions. The performance counters record resolved branches and jumps and the number of pipeline flushes.
  F["IF: Fetch instruction <br/> If branch or JAL, predict"] -->|Predict success| T["Fetch the target next"]
  F -->|Predict failure| N["Fetch pc+4 next"]
  T --> E["EX: Compare with actual success/failure"]
  N --> E
  E -->|Match| C["Proceed as is"]
  E -->|Mismatch| R["Refetch from the correct address<br/>Cancel the subsequent two instructions"]
  E --> P["Performance counters<br/>Branches and jumps resolved, pipeline flushes"]
```

Select the predictor with the core[`rv32i_core.sv`](../local-riscv-iss/rtl/rv32i_core.sv)'s`PREDICT` parameter.

| Configuration | `PREDICT` | Prediction method |
| --- | --- | --- |
| `none` | 0 | Do not predict (always fetch pc+4). Same as the example of comparison with the ISS |
| `static` | 1 | Predict JAL and backward branches as taken |
| `dynamic` | 2 | JAL is taken. Predict branches using 16 2-bit saturating counters selected by bits 5:2 of the PC |

Prediction accuracy is determined by whether the prediction of taken matches the actual outcome. The branch and JAL targets are calculated as PC plus the immediate value from the fetched instruction word, so they are always the same as the targets calculated in the EX stage. JALR and EBREAK are not predicted. The counters are updated in the EX stage using the branch result.

There are two performance counters. `perf_ctrl` is the number of branches, JALs, and JALRs resolved in EX; `perf_flush` is the number of misprediction flushes (excluding EBREAK flushes).

## Two cross-checks

1. **Result**: Run the same instruction sequence in three configurations. Compare the retirement trace with the ISS trace one instruction at a time. Regardless of what the predictor does, the retirement sequence must be identical.
2. **Performance**: Calculate the number of branches and jumps and the number of mispredictions from the ISS execution record, and compare them with the counters at stop (`ISS_PERF`). For configurations with no prediction and static prediction, since the prediction is determined solely by the instruction, the number of flushes can be calculated accurately for any instruction sequence. For dynamic prediction, the prediction also depends on the instruction fetch timing. Branches sharing the same counter may have the next branch read in IF before the previous branch updates the counter in EX if the interval is less than 3 instructions. With dynamic prediction, the fixed and random instruction streams check only the number of branches and jumps. Only the `counters` stream, which spaces branches at least three instructions apart, also checks the flush count.

The testbench, ISS, and vector generation method are common with the example of comparison with the ISS. The expected counter values are provided in the last row of the vector (type 4).

## Directed and randomized instruction sequences

The fixed instruction sequence includes the following.

1. A loop that iterates 6 times, and a 3x3 nested loop (where the taken prediction fails at the loop exit)
2. Forward branches that are taken and branches that are not taken
3. A scenario where a JAL or a backward branch predicted as taken is located two instructions after (pc+8) a mispredicted branch
4. Branches where outcomes alternate, branches where the decision is made immediately using a loaded value, JAL, and JALR using a register written in the previous cycle as the base

Case 3 is a scenario in a configuration with prediction where IF makes a different prediction in the same cycle that EX returns a misprediction. If priority is assigned incorrectly, execution proceeds down a path that should have been canceled.

Only `dynamic` also runs a second fixed instruction sequence, `counters`. Set the interval between branches sharing the same counter to three or more instructions, and include the following.

- Runs of taken branches and runs of not-taken branches saturate the counter in each direction. One opposite outcome then does not reverse the prediction.
- Branches separated by 64 bytes where bits 5:2 of the PC are the same (sharing a counter)
- Branches separated by 4 bytes and 32 bytes with opposite results (not sharing a counter)

The Python counter model (`dynamic_flushes`) computes the expected number of cancellations. This model errors on branches with an interval of less than 3 instructions. Counter errors do not change the retirement sequence, so they are visible only in `ISS_PERF` for this instruction sequence. In the self-test, seven errors are injected into the RTL: no saturation, different index bits (`pc[3:0]`, `pc[4:2]`, `pc[6:3]`), no learning, reverse learning, no branch prediction, and all are verified to be detected by `ISS_PERF`.

The random instruction sequence adds a loop that counts iterations (counting `x11` and looping back with `bne`) to the example generator for comparison with the ISS. Without the loop, all branches jump forward, so differences in prediction are hardly visible. With no loops added, the default generator output matches the ISS comparison example word for word.

[Requirements catalog](requirements.json) has three requirements and 10 goals. The two targets added in this example are the loop exit (where the backward branch is not taken) and `branch/shadowed-predictable` (where a JAL or backward branch exists two instructions after a taken forward branch). The latter is determined solely by the instruction format, so it is reached even with `none`. Whether IF actually predicts that instruction depends on the configuration. With any configuration, the fixed instruction sequence alone reaches the target of 10.

## Deliberate implementation faults

Core mutations 5–8 (1–4 are pipeline errors in the example comparison with the ISS). `--demo-bug 1..4` injects mutations 5–8 into the normal runs.

| ID | Faulty implementation | `none` | `static` | `dynamic` |
| --- | --- | --- | --- | --- |
| 5 | Resume from the branch target instead of pc+4 for a mispredicted branch that was predicted to be taken. | No effect | `ISS_FLOW` | `ISS_FLOW` |
| 6 | Cancel subsequent instructions even if the taken prediction was correct. | No effect | `ISS_PERF` | `ISS_PERF` (detected by `counters`) |
| 7 | In static prediction, predict forward branches as taken and backward branches as not taken. | No effect | `ISS_PERF` | No effect |
| 8 | Prioritize IF prediction over EX refetch. | No effect | `ISS_FLOW` | `ISS_FLOW` |

Execute combinations of "no effect" as checks that must pass even with mutations injected. In configurations without prediction, errors related to prediction do not change anything. Mutations 6 and 7 leave the results unchanged. Comparing retired instructions alone misses them. Only the performance counters reveal them. With dynamic prediction, only the `counters` instruction stream detects mutation 6 because it checks the flush count. To verify performance errors, instruction sequences that can produce exact expected values are required.

When executed only with random instruction sequences for seeds 17 to 19, mutations 5, 6, and 7 can be detected in all seeds even with 300 instructions in static prediction. With static prediction and 300 instructions, only one seed detected mutation 8. At 2,000 instructions, all three seeds detected it. For dynamic prediction, mutations 5 and 8 were detected with all seeds even for 300 instructions.

## Performance per configuration

| Instruction sequence | Configuration | Cycle count | Branches and jumps | Cancellation |
| --- | --- | --- | --- | --- |
| Fix the reproduction case | `none` | 166 | 41 | 30 |
| Fix the reproduction case | `static` | 136 | 41 | 15 |
| Fix the reproduction case | `dynamic` | 150 | 41 | 22 |
| Random 2000 instructions (seed 17) | `none` | 3437 | 541 | 355 |
| Random 2000 instructions (seed 17) | `static` | 3143 | 541 | 208 |
| Random 2000 instructions (seed 17) | `dynamic` | 3277 | 541 | 275 |
| `counters` | `dynamic` | 223 | 52 | 14 |

Static prediction was the fastest for both fixed and random instruction sequences. The dynamic prediction counters start from weakly not-taken, so the first taken outcome for each counter always misses. Static prediction initially predicts backward branches as taken.

When recording and counting predictions and results per branch in EX, among 39 branch outcomes for a fixed instruction sequence, all 14 static prediction misses were also misses in dynamic prediction, and there were 7 cases where only dynamic prediction missed. In 3 cases, these are the first taken outcomes of backward branches in the three loops. The remaining 4 cases are forward branches where taken and not-taken outcomes alternate. Dynamic prediction misses all 8 outcomes for this branch. This is because the counter oscillates between 1 and 2, causing the prediction to always match the immediately preceding result. Static prediction always predicts this branch as not-taken, missing only the 4 taken outcomes. The flush count in the table includes these mispredictions plus one flush for JALR. Of the 464 branches in the random instruction stream, only the static predictor missed 46, only the dynamic predictor missed 113, and both missed 119. From these two instruction sequences, it cannot be said that dynamic prediction is faster. `counters` is a verification instruction sequence, executed only with `dynamic`.

## Run the example

```sh
python3 examples/local-branch-predictor/run.py --out artifacts/branch-predictor
python3 examples/local-branch-predictor/run.py --profile nightly --out artifacts/branch-predictor-nightly
python3 -m unittest discover -s examples/local-branch-predictor/tests -v
```

Use [Shared procedure](../local-common/README.md) with three configurations: `none`, `static`, and `dynamic`. smoke is 300 instructions × 1 seed, and nightly is 2000 instructions × 3 seeds. JUnit has 7/9 cases each for `none` and `static`, 8/10 cases for `dynamic`, and 22/28 cases in total; self-tests have 8 cases. When the testbench stops, it logs the cycle count and counter values as a row in `PERF`.

## Verification scope

On 2026-11-07, smoke and nightly passed for three configurations with Python 3.14.7 and the Icarus Verilog 14.0 development build. The runs met all 10 goals and detected and diagnosed mutations 5 through 8. All eight self-tests passed. In Verilator 5.052 `--lint-only -Wall`, there are no warnings for any combination of `PREDICT`0 to 2 and mutations 0 to 8. Even after adding the predictor, regression of the comparison example with the ISS (`PREDICT=0`) and self-tests have succeeded.

Only branch direction prediction is handled. Target address prediction (BTB), return address stack, JALR prediction, global branch history, and predictor area and operating frequency are not handled.
