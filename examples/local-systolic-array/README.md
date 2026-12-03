# Verifying timing alignment and stalls in an INT8 systolic array

[日本語](README.ja.md)

This is a tutorial on the weight-stationary systolic array, which is central to matrix operations in inference accelerators. Place weights in the N×N multiply-accumulate elements (PEs) and shift the input vector by one cycle at a time. Verify the skew and deskew, the propagation of output stop, the conflict between weight updates and in-flight data, and the accumulation width separately.

## Shift diagonally, align, and output

```mermaid
flowchart LR
  accTitle: Data flow of the weight-stationary systolic array
  accDescr: Delay each input-vector element by its row number before feeding it into the PE array. Pass the partial sums down the array, align the column outputs, and emit a single result vector.
  A["Accepted input a[0..N-1]"] --> S["Delay row r by r cycles"]
  S --> P["PE(r,c): add a×W[r][c] to the partial sum<br/>a moves right and the partial sum moves down"]
  W["Weights W (written only when the pipeline is empty)"] --> P
  P --> D["Delay column c by N-1-c cycles"]
  D --> O["Output c[0..N-1] simultaneously, hold during idle periods"]
```

Each PE passes the input from the left to the right each cycle, adds the product to the partial sum from above, and passes it down. Since elements of row r pass through r registers and results of column c pass through N-1-c registers, all columns align after the same `2N-2` edges from acceptance. The figure shows data flow, not the physical placement of PEs.

A single vector accepted at edge t is processed in the following order when N=2. Generally, PE(r,c) computes using the edge `t+r+c`.

| Elements | Edges to process | Items aligned at that point |
| --- | --- | --- |
| PE(0,0) | t | Input arrives at row 0 without shifting |
| PE(1,0) | t+1 | Input arrives at row 1 shifted by one stage |
| PE(0,1) | t+1 | Input passed right from PE(0,0) |
| PE(1,1) | t+2 | Input passed right from PE(1,0) and the partial sum passed down from PE(0,1) |
| Output of column 0 | t+2 | The sum of PE(1,0) delayed by one stage |
| The output of column 1 | t+2 | The sum of PE(1,1) itself |

Since the next vector continues in the same order after one edge, the diagonal arrangement flows with a shift of one each time. If the shift is insufficient by even one stage, the input and partial sum at a certain PE will belong to different vectors. Mutation 2 introduces this shift.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Continuous injection | Accepts one vector per cycle, filling all slots | Accepted count, result order, and values |
| Output stop | The entire array stops, holding output values and all columns | `c_valid`, `c_data`, and `a_ready` |
| Weight write during processing | Wait until the result being processed is ready | Results with `w_ready` and old weights |
| Accumulation extreme values | Sums exceeding 16 bits are also correctly held in 32 bits | Column-wise sums |

## Specification

`N` is 2 or 4; inputs and weights are signed 8-bit; results are signed 32-bit integers per column.

```text
c[col] = Σ_row a[row] × W[row][col]
```

- **Weights**: Write one row at a time using `w_valid`, `w_row`, and `w_data`. `w_ready` is 1 only when there are no vectors in processing or waiting for output. Wait for writes to prevent new weights from mixing into results currently being processed.
- **Input**: Accepted by `a_valid && a_ready`. `a_ready` is 0 during output pause and while `w_valid` is asserted. If weight writes and inputs are asserted simultaneously, prioritize weights.
- **Output**: `c_valid` asserts `2N-2` edges after the acceptance edge. During `c_valid && !c_ready`, stop the entire array and hold the output. While not stopped, advance every cycle, including empty slots.
- **Reset**: Asynchronous reset discards the vector in progress and clears the weights to 0.

`a_ready` is determined combinatorially from `c_ready` in the same cycle. A simple global stop without a skid buffer is not a recommended timing design.

## Independent expected results

Python directly computes the matrix-vector product with the weights at acceptance and represents only the output time as a queue with `2N-1` slots. The Python model does not reproduce input skew, output deskew, or the arrangement of processing elements. The testbench cross-checks `w_ready`, `a_ready`, and `c_valid`, output hold during stall, and all columns of valid results every cycle. It also requires matching the counts of reception, completion, and weight writes.

The testbench checks at acceptance whether the accepted input and its recorded weights include extreme products or sums exceeding 16 bits. A vector counts toward its coverage goal only after its result has been checked. Vectors discarded by reset are not added.

## Directed scenarios and randomized stimulus

The fixed scenario executes in the following order.

1. Calculation with weight 0 immediately after reset
2. Latency of a single vector
3. Continuous injection of `2N+2` items and 3-cycle stall when all slots are filled
4. Insertion with gaps, weight writing during processing, and simultaneous presentation of weight and input
5. Extreme values using weights and inputs of all elements -128 and 127
6. Reset during processing, and calculation with weight 0 immediately after

Random stimulus uses values mixing extreme values of weights and inputs, output stop, weight rewriting, and rare resets. Keep an offered input unchanged until it is accepted. Drive unrelated values on data lines when no input is being offered.

[Requirements catalog](requirements.json) lists 4 requirements and 18 targets. Both configurations reach 18 targets with fixed scenarios alone.

## Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Calculate the product as unsigned | SA_DATA |
| 2 | Reduce the skew of the last row by one stage | SA_DATA |
| 3 | Advance the deskew registers even during output stop | SA_HOLD |
| 4 | Truncate the partial sum to 16 bits | SA_DATA |

The method for finding mutation 4 varies by configuration. At N=4, even random inputs can produce a sum outside the signed 16-bit range. At N=2, the only result outside the signed 16-bit range is `(-128×-128)×2=32768`, with every element equal to -128. All 96-vector random runs for seeds 17 through 19 miss mutation 4. Only the directed scenario detects it. This assumption is verified in the self-test.

## Run the example

```sh
python3 examples/local-systolic-array/run.py --out artifacts/systolic-array
python3 examples/local-systolic-array/run.py --profile nightly --out artifacts/systolic-nightly
python3 -m unittest discover -s examples/local-systolic-array/tests -v
```

Use [Shared procedure](../local-common/README.md). In addition to the directed scenario, smoke runs 96 vectors with one seed and nightly runs 600 vectors per seed with three seeds. The configurations are `n2` and `n4`. JUnit has 7/9 cases per configuration, 14/18 cases overall, and 7 cases for self-tests.

## Verification scope

On 2026-10-30, with Python 3.14.7 and Icarus Verilog 14.0 development version, smoke/nightly for both configurations, 18 targets, 4 types of mutations, and 7 self-tests succeeded. In Verilator 5.052 with `--lint-only -Wall`, there are no warnings other than `BLKSEQ` regarding assignments to temporary variables in sequential circuits.

This is instructional material limited to INT8 integer arithmetic and cycle-accurate behavior. It does not cover quantization error, output-side requantization, tiling, memory bandwidth, operating frequency, area, or power. See [The following example](../local-requantize/README.md) for requantization.
