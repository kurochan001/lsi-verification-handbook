# Comparing a streaming FIR implementation with a C++ reference model

[日本語](README.ja.md)

This example connects a C++ reference model that updates only when input is accepted to the actual FIR RTL on Verilator. The reference model does not reproduce the RTL's clock, registers, or wait counters; it computes results from the accepted sample sequence. Also see [Verification procedure](../../docs/method/cpp-reference-verification.md) and [Existing fixed-point DSP example](../local-dsp/README.md).

## Configuration

```mermaid
flowchart LR
  accTitle: Comparison between the C++ reference model and RTL
  accDescr: Pass the input acceptance event to the C++ reference model, store expected values in a queue, and compare with the RTL output.
  D["C++ driver"] --> R["FIR RTL on Verilator"]
  R -->|Input reception| M["Independent C++ reference model"]
  M --> Q["Queue of expected values and scheduled cycles"]
  R -->|Output / ready/valid| C["Comparison, retention, timestamp, and count checks"]
  Q --> C
  C --> E["VCD, CSV, JUnit, Hash"]
```

| Item | Specification |
| --- | --- |
| Arithmetic | Three-tap FIR, `(3*x[n] - 2*x[n-1] + x[n-2])/4` |
| Numeric representation | Signed 8/12-bit. Round to nearest, ties away from zero, saturate to the same width |
| History | Advance only upon input acceptance, reset to 0 on reset |
| Connections | Ready/valid for both input and output. Hold valid signal and data while waiting |
| Uncompleted count | One item. Output acceptance and next input acceptance are possible simultaneously. |
| Configuration | `w8-lat1` and `w12-lat3`. With LATENCY=3, one operation can be outstanding while processing completes. |
| Reset | Interrupt the unfinished result, and clear the operation history and output. |

Assign cycle numbers to observation points immediately before each rising edge. When an input is accepted in cycle k, the first valid observation point of the output is k+LATENCY. The wait from presenting the output to it being accepted is checked separately. This is not an example of measuring post-implementation latency or maximum operating frequency.

## Independence of the reference model

[`model/reference.cpp`](model/reference.cpp) computes dot products with 64-bit integers and rounds from the quotient and remainder of division. RTL performs operations using sign extension, shifts, and addition/subtraction. The C++ model's API consists of `accept(sample)` and `reset()`, and does not read DUT internal registers.

The model itself cross-checks using rational number calculations with `Fraction` in Python and input sequences of 1,000 or more items per width. Checks are performed separately for expected data, scheduled output presentation cycles, held values during waiting, and counts of accepted, completed, and aborted items.

## Run the example

Uses Python 3.10 or later, Verilator 5.052, a C++17 compiler, and make. You can use the [Common environment](../../tools/ENVIRONMENT.md) Verilator build procedure.

```sh
python3 examples/local-cpp-reference/run.py --profile smoke --out artifacts/cpp-reference-smoke
python3 examples/local-cpp-reference/run.py --profile nightly --out artifacts/cpp-reference-nightly
python3 -m unittest discover -s examples/local-cpp-reference/tests -v
```

`--cxx` and `--verilator` select the executables. `--timeout` sets the run timeout, and `--build-timeout` sets the build timeout. Use a new output directory for each run.

## Pass criteria and evidence

Fixed tests are basic operations, input/output wait, and reset. Reset occurs twice: during output wait and immediately after acceptance. Immediately after acceptance, it is a processing wait in `w12-lat3`, and overlaps with output presentation in `w8-lat1`. The fixed sequence includes three-input cases whose rounded results are exactly maximum + 1, maximum, minimum − 1, or minimum. In addition to the fixed input sequence, smoke runs 64 random inputs with one seed and nightly runs 256 per seed for three seeds. These tests vary data values and ready/valid stalls. The default seed is 17; nightly uses 17/18/19.

Achieve all [3 requirements and 16 targets](requirements.json) for each configuration and require that all output values, the first presentation time, and held values during waiting match. Cross-check that the final acceptance count equals the output acceptance count plus the reset interruption count, and also confirm that there are no extra outputs. `reset/history-clear` counts only resets after accepting non-zero inputs, and does not count resets at startup.

For each configuration, detect four types of errors in the RTL: coefficient, negative rounding, output hold, and reset history, and detect coefficient errors in the C++ reference model. Fault injection into the reference model is a separate category from RTL mutation. Build failures or abnormal terminations under other labels are not counted as detection of the intended defects.

smoke has 22, nightly has 26 judgments. `checks` is the number of outputs for which comparison is complete, and is separate from the clock count. In the `COUNT` record, `accepted`, `retired`, `cancelled`, and `resets` count accepted inputs, accepted outputs, cancelled operations, and resets, respectively.

In addition to `manifest.json`, `summary.json`, `junit.xml`, `coverage.json`, `builds.json`, and `executions.json`, save the input sequence `vectors/configuration/test/vectors.txt` and the `trace.vcd`, `trace.csv`, and logs for each test. The functional goal is the C++ procedural reachability record. Distinguish from the SystemVerilog `covergroup` and RTL code coverage measurements.
