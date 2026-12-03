# Checking two-stage rounding and limits in INT32-to-INT8 requantization

[日本語](README.ja.md)

In INT8 inference, the INT32 accumulation values of matrix operations are converted back to INT8, which serves as the input to the next layer. In this requantization, per-channel scale, shift amount, and zero point are used to round twice and then clamp to the upper and lower limits. In this material, rounding rules are transcribed from the source, and ties (exactly halfway) and their surroundings are checked for all shift amounts. It is also confirmed that changing settings does not affect data currently being processed, and the handling of empty pipeline stages is verified.

## Two-rounding and upper/lower limit clamping

```mermaid
flowchart LR
  accTitle: Requantization calculation order
  accDescr: Multiply the INT32 input by the scale, divide by 2^31, and round using the tie-to-positive-infinity rule. Next, divide by 2^s and round using the tie-away-from-zero rule. Add the zero point and then clamp to the upper and lower limits.
  X["x: INT32 accumulator value"] --> T["t = x×m / 2^31<br/>Round ties toward +∞"]
  T --> Q["q = t / 2^s<br/>Round ties away from zero"]
  Q --> U["u = q + zp<br/>Keep the full width"]
  U --> Y["y = u clamped to the lower and upper limits<br/>out_sat indicates whether clamping occurred"]
  P["Per-channel m, s, and zp<br/>Capture on acceptance"] --> T
  P --> Q
  P --> U
```

The figure shows the order of computation. The RTL has three pipeline stages. A stage accepts the previous stage’s value when it has space.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| 1st stage timing | Negative values also towards +∞ (e.g., -1.5 → -1) | Output at s=0 |
| 2nd stage timing | Away from zero (e.g., -1.5 → -2) | Output for all 32 combinations of s |
| Outside the upper and lower limits | Compare with wide width, then to 8 bits | `out_data` and `out_sat` |
| Setting rewrite | Use the old setting for accepted values | Rewrite during the same edge processing |

## Rounding rules and their sources

```text
t = round(x × m / 2^31)      Round ties toward +∞
q = round(t / 2^s)           Round ties away from zero
u = q + zp
y = min(max(u, ACT_MIN), ACT_MAX)
```

- `x` is signed 32-bit, `m` is 0 to 2^31-1 (Q31 format, 0 or more and less than 1), `s` is 0 to 31, `zp` is signed 8-bit.
- These two rounding methods are the rounding methods for [gemmlowp fixed-point functions](https://github.com/google/gemmlowp/blob/master/fixedpoint/fixedpoint.h), `SaturatingRoundingDoublingHighMul`, and `RoundingDivideByPOT` used in TensorFlow Lite integer quantization.
  - The first stage adds `2^30` (or `1-2^30` if negative) to the product, divides by `2^31`, and truncates toward zero. As a result, ties round toward +∞ in both positive and negative directions.
  - The second stage adds 1 if the remainder exceeds the threshold. The threshold is half the maximum value of the remainder, plus 1 if negative. As a result, ties round away from zero.
- `m` is constrained to be nonnegative, so the original function’s saturating case, where both operands are -2^31, cannot occur.
- This material was not verified by executing and comparing gemmlowp or TensorFlow Lite code. The rule is fixed as the specification for this material, and the RTL and Python are implemented separately.

Because it rounds twice, it may not match the result of rounding the exact value `x×m/2^(31+s)` only once. For example, `x=5, m=2^30, s=1` becomes `2.5→3` in the first step and `1.5→2` in the second step, but rounding the exact value `1.25` once yields 1. The expected value must follow the rounding procedure specified by the specification, not the "mathematically nearest value."

An example of calculation using `m=2^30` (0.5) and `zp=0` is shown. The values were obtained using Python's expected value model.

| x | s | x×m/2^31 | t (first step) | t/2^s | q (second step) | When rounding the exact value once |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | 0 | 1.5 | 2 | 2 | 2 | 2 |
| -3 | 0 | -1.5 | -1 (toward +∞) | -1 | -1 | -2 |
| 5 | 1 | 2.5 | 3 | 1.5 | 2 | 1 (1.25) |
| -12 | 2 | -6 | -6 | -1.5 | -2 (away from 0) | -2 |

Rows 2 and 3 are examples where a model that rounds only once yields incorrect expected values. Rows 1 and 4 yield the same result regardless of the method.

## Input/Output and Control

| Signal | Description |
| --- | --- |
| `cfg_valid`, `cfg_ch`, `cfg_mult`, `cfg_shift`, `cfg_zp` | Specify the channel settings. Always accepted |
| `in_valid`, `in_ch`, `in_x`, `in_ready` | Accepts the value |
| `out_valid`, `out_ready`, `out_data`, `out_sat` | Produces the result. Holds the value while waiting. |

- **Setting capture**: At the accepted edge, captures `m`, `s`, and `zp` of that channel along with the data. Settings written at the same edge are not used for the value accepted at that edge. Rewriting during processing does not affect already accepted values.
- **Utilization of empty stages**: Each of the three stages receives the previous stage's value when it is empty or able to pass to the next stage. Even if the output is waiting, it accepts an input if there is an empty stage ahead; when all three stages are full, `in_ready=0`.
- **Reset**: Discard values being processed and reset the configuration of every channel to 0. Channels with setting 0 output 0.

The configurations are `ch2-full` (2 channels, lower/upper limits -128 to 127) and `ch4-narrow` (4 channels, lower/upper limits -20 to 100).

## Independent expected results

Python calculates rounding using integer arithmetic on rational numbers. `(2a+b)//(2b)` rounds ties toward +∞ and, using the same formula with absolute values, rounds ties away from 0. The Python reference model does not reuse the RTL's sequence of corrections, truncations, masks, and threshold comparisons. The self-test implements the same integer procedure as gemmlowp independently and checks agreement on extreme values and 20,000 random cases.

The testbench cross-checks `in_ready`, `out_valid`, the held value while waiting, the valid output value, and `out_sat` every cycle. The coverage model identifies rounding ties in stages 1 and 2 from the inputs and its own record of the configuration. Addition to the target is performed at the point of cross-checking the result of that value.

## Directed scenarios and randomized stimulus

The fixed scenario executes in the following order.

1. Calculation with setting 0 immediately after reset.
2. In `m=2^30, s=0`, the positive and negative ties of the first stage (±1, ±3, ±5).
3. Example of two-rounding `x=5, m=2^30, s=1`.
4. With all shift amounts in `s=1〜31`, the positive and negative ties of the second stage and their ±1.
5. One outside the upper and lower limits, exactly at the limit, one inside, the maximum and minimum values of 32 bits, and the zero points -128 and 127.
6. Writing of settings at the same edge as acceptance, and rewriting during processing.
7. Continuous injection, acceptance while waiting for output, and stopping when all stages are full
8. Reset during processing

Random stimulus selects settings and inputs using random numbers, mixing output-waiting, setting rewriting, and rare resets. Most inputs are derived from the settings so that their outputs fall near the range limits.

[Requirements catalog](requirements.json) lists 5 requirements and 19 targets. Both configurations reach 19 targets with fixed scenarios alone.

## Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Round the negative tie of the first stage away from zero | REQ_DATA |
| 2 | Round the negative tie of the second stage toward +∞ | REQ_DATA |
| 3 | Add the zero point, reduce the value to 8 bits, and then determine the upper and lower limits | REQ_DATA |
| 4 | In the subsequent stage, read the current setting rather than the captured value | REQ_DATA |

With only 200 random stimuli using seeds 17–19, mutations 3 and 4 are detected for all seeds. Mutation 2 is detected only for some seeds, and mutation 1 is not detected for any seed.

The random stimuli also include 1 to 9 negative ties in the first stage. However, the difference is eliminated by rounding or limits in the second stage and does not appear in the output. The fixed scenario `s=0` outputs the tie directly to the output, so the difference is visible with 18 cases for both configurations. This assumption is verified in the self-test.

## Run the example

```sh
python3 examples/local-requantize/run.py --out artifacts/requantize
python3 examples/local-requantize/run.py --profile nightly --out artifacts/requantize-nightly
python3 -m unittest discover -s examples/local-requantize/tests -v
```

Use [Shared procedure](../local-common/README.md). Smoke runs 200 values × 1 seed, and nightly runs 2000 values × 3 seeds, separately from the fixed scenario. JUnit has 7/9 cases per configuration and 14/18 cases overall, and the self-test has 9 cases.

## Verification scope

On 2026-10-30, with Python 3.14.7 and Icarus Verilog 14.0 development version, smoke/nightly for both configurations, 19 targets, 4 types of mutations, and 9 self-tests succeeded. The warnings issued by Verilator 5.052 with `--lint-only -Wall` are limited to signed width extension and constant truncation (`WIDTHEXPAND`, `WIDTHTRUNC`), and unused upper bits of 64-bit intermediate values (`UNUSEDSIGNAL`).

It does not handle processing that derives scale factor and shift amount from floating-point scale, precision evaluation of asymmetric quantization, or area and operating frequency of implementations with a large number of channels. Left shifts (when the scale factor exceeds 1) are also excluded.
