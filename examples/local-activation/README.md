# Checking a piecewise-linear activation function against an error bound

[日本語](README.ja.md)

This is a teaching example of a circuit that approximates neural network activation functions (sigmoid, tanh) using a lookup table and linear interpolation. The output of the approximation circuit does not match the mathematical value, so it cannot be judged by bit sequence matching. In this example, the specification defines an error upper limit, and it is verified that all 4096 combinations of 12-bit inputs fall within the upper limit. It demonstrates that relaxing the upper limit can cause small errors to be overlooked.

## Approximation using a lookup table and interpolation

```mermaid
flowchart LR
  accTitle: Computation of piecewise linear approximation
  accDescr: Divide the absolute value of the input into 64 intervals, and interpolate the lookup table values at both ends of each interval to generate the positive-side value. Negative inputs are determined from the positive-side value using the symmetry of the function.
  X["x: 12-bit signed"] --> A["Cap |x| at 2047"]
  A --> S["Upper 6 bits: interval <br/> Lower 5 bits: position within the interval"]
  S --> L["Table values at both ends of the interval <br/> 65 points"]
  L --> I["Linear interpolation and rounding"]
  I --> M{"x < 0"}
  M -->|No| Y["y = f(|x|)"]
  M -->|Yes| N["sigmoid: 1024 − f(|x|)<br/>tanh: −f(|x|)"]
  N --> Y
```

The table values are `round(1024 × f(interval endpoint))`. Embed constants calculated in double precision during design into the RTL; the circuit does not compute the exponential function.

| Configuration | Function | Input format and range | Output |
| --- | --- | --- | --- |
| `sigmoid` | 1 / (1 + e^-v) | Q3.8, -8 to less than 8 | 1024 times, 0 to 1024 |
| `tanh` | tanh(v) | Q2.9, -4 to less than 4 | 1024 times, -1024 to 1024 |

## Pass/fail is determined by the error upper limit

The requirement is "for all inputs, the difference between the output and `1024 × f(x)` is 1.25 LSB or less". Python calculates the exact value for each input as a double-precision `math.exp` and `math.tanh`, converts it to an integer in units of 1/256 LSB, and writes it to the vector. Include the tolerance in that row, and the testbench verifies `|256 × y − expected| ≤ tolerance`. The RTL table and interpolation procedure are not ported to Python.

The upper limit is not a value determined by examining the implementation, but a specification requirement. The maximum error of this design was 0.926 LSB (237/256) for sigmoid and 1.063 LSB (272/256) for tanh, based on prior analysis and measurement. The testbench logs the maximum error of normal execution as `OBS max_error`.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| All 4096 inputs | All within 1.25 LSB | Error of each output |
| Negative side | Correctly inverted with an expression symmetric to the positive side | Detected at the upper limit even with a 1 LSB shift |
| Minimum value -2048 | The only input that cannot fit within 12 bits of absolute value | Clamping processing |
| Waiting for output | Holding the value and waiting for the next input | `in_ready` hold |

The output register is one stage. While `out_ready` is 0, the circuit holds the current output and accepts no new input.

## Directed scenarios and randomized stimulus

The fixed scenario sequentially and continuously applies all inputs from -2048 to 2047. Thereafter, it performs waiting for output, reset during waiting for output, and computation after reset. The random stimulus uniformly selects inputs and mixes waiting for output with rare resets.

[Requirements catalog](requirements.json) has four requirements and 14 goals. It includes passing through all intervals, inputs exactly at table points, observation of errors exceeding 0.75 LSB, and errors in both positive and negative directions. Both configurations reach 14 targets with the fixed scenario alone.

## Intentional misimplementation and loose upper-bound diagnosis

| ID | Faulty implementation | Maximum error (sigmoid/tanh) | Expected detection label |
| --- | --- | --- | --- |
| 1 | Inverts the negative side with a 1 LSB error (`1023−f`, `~f`) | 1.914 / 1.914 LSB | ACT_TOLERANCE |
| 2 | Truncates instead of rounding during interpolation | 1.473 / 1.559 LSB | ACT_TOLERANCE |
| 3 | Shifts the position within the interval by 1 bit | 16.0 / 31.9 LSB | ACT_TOLERANCE |
| 4 | Treats the absolute value with 11 bits, turning -2048 into 0 | 511.7 / 1023.3 LSB | ACT_TOLERANCE |

The maximum errors for mutations 1 and 2 are measured values from the diagnosis execution. Mutations 3 and 4 stop at the first violation, so they show pre-analysis values for all inputs.

As diagnostics, we verify that mutations 1 and 2 pass when executed with an upper limit of 2.5 LSB. Relaxing the upper limit causes the errors of mutations 1 and 2 (maximum 1.9 LSB) to be overlooked. Large errors such as those in mutations 3 and 4 can be detected even with a relaxed upper limit. Diagnostic passes do not add to the normal target.

For mutation 4, the input that produces an error is only one out of all 4096 possibilities: -2048. With 300 random stimuli, seed 17 selects this input and detects it, while seeds 18 and 19 do not select it and overlook it. A fixed scenario that inspects all inputs can reliably detect it.

## Run the example

```sh
python3 examples/local-activation/run.py --out artifacts/activation
python3 examples/local-activation/run.py --profile nightly --out artifacts/activation-nightly
python3 -m unittest discover -s examples/local-activation/tests -v
```

Use [Shared procedure](../local-common/README.md). Smoke runs 300 inputs × 1 seed, and nightly runs 3000 inputs × 3 seeds, in addition to the fixed scenario. For each configuration, execute one fixed scenario, one random test (three for nightly), four mutations, two diagnostics, and one coverage pass/fail check. JUnit reports 9/11 tests per configuration and 18/22 overall, with seven self-tests.

## Verification scope

On 2026-10-30, using Python 3.14.7 and a development build of Icarus Verilog 14.0, smoke and nightly runs passed for both configurations. The checks covered 14 targets, 4 types of mutation, 4 diagnostics and 7 self-tests. The warnings produced by Verilator 5.052 `--lint-only -Wall` are limited to width expansion (`WIDTHEXPAND`) and unused bits (`UNUSEDSIGNAL`).

Gaps in tests identified during a review of the entire repository on 2026-11-21 were filled. The tolerance check used only magnitude comparisons. When the output was X, the comparison produced an unknown value and the test incorrectly passed. A check has been added to fail with `ACT_TOLERANCE` when the output is X while `out_valid` is 1. Setting the output to X constantly in the copied RTL causes all normal tests to pass before the addition and causes both configurations' fixed scenarios and random tests to fail after the addition. The number of JUnit, target, and self-test cases does not change.

Python double-precision floating-point is used for expected value calculations. Errors are rounded to steps of 1/256 LSB before comparison. At the exact limit, the verdict therefore has a rounding tolerance of 1/512 LSB. It does not handle softmax, GELU, FP16 input, optimization of approximate interval placement, or the impact on the accuracy of the entire model.
