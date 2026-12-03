# Quantization, saturation, and limit cycles in a second-order IIR filter

[日本語](README.ja.md)

This is a tutorial that uses a second-order IIR filter (biquad) to verify four phenomena that occur in fixed-point recursive filters. Coefficient quantization, saturation and wraparound, limit cycles, and state reset. The checks are divided into two types.

- **Bit-exact match**: Every clock cycle, verify that the output values and flags do not differ by even one bit from the model written using only Python integers.
- **Tolerance**: Since the frequency response involves real-number calculations, verify it within the allowable error derived by formula.

See [Arithmetic verification guide](../../docs/method/arithmetic-datapath-verification.md) for their role in the verification flow. Filters without recursion are handled by [Fixed-point FIR example](../local-dsp/README.md).

## Divide the checks into two.

```mermaid
flowchart LR
  accTitle: The two checks are bit-accurate matching and allowable error.
  accDescr: Compare the integer model and RTL outputs for bit-level match, and compare the frequency response derived from the impulse response captured in simulation with the real-valued reference using a tolerance.
  V["Stimulus and coefficients"] --> R["RTL"]
  V --> I["Integer model"]
  R --> B{"Bit-level match per clock cycle"}
  I --> B
  R --> H["Impulse response (log)"] --> D["Discrete Fourier transform"]
  D --> T{"Tolerance-based judgment"}
  Q["Response of quantized coefficients (real)"] --> T
```

Items that can be determined by bit matching must be determined by bit matching. Tolerance-based determination is used only for questions that an integer model cannot answer (whether quantized coefficients maintain the designed frequency response).

| Scenario to check | Expected behavior | Verdict |
| --- | --- | --- |
| Rounding midpoints and negative remainders | The three rounding methods round according to their respective rules | Bit-exact match |
| Exactly at the limits and one step beyond | Pass exactly at the limit; set a flag when one step beyond | Bit-exact match |
| Zero input after a large amplitude | In wraparound, large oscillations continue; in saturation, they settle | Bit match and the count of the trailing interval |
| Zero input after small amplitude | Whether oscillation remains or converges to zero depends on the rounding method | Bit match and the count of the trailing interval |
| State clearing and reset | The response after clearing is the same as the initial response | Bit-exact match |
| Frequency response | The response agrees with the quantized-coefficient reference within the derived error bound. | Tolerance |

## Numerical and cycle specifications

Inputs and outputs are signed 24-bit, coefficients are signed 16-bit, with `FRAC` fractional bits. The structure is Direct Form I.

```text
A = b0·x[n] + b1·x[n-1] + b2·x[n-2] − a1·y[n-1] − a2·y[n-2]   (48-bit integer, no rounding)
Q = round(A / 2^FRAC)
      ROUND=0: toward negative infinity (floor)
      ROUND=1: nearest, ties toward positive infinity
      ROUND=2: toward zero (truncate the magnitude)
y[n] = clamp(Q, −2^23, 2^23−1) if SAT=1, or the low 24 bits of Q (wraparound) if SAT=0
ovf_pos = Q > 2^23−1, ovf_neg = Q < −2^23   (flag overflow in both saturating and wraparound modes)
```

What enters the history is `y[n]` after saturation or wraparound. Because it is recursive, a 1-bit difference here persists in all subsequent outputs.

The control is as follows.

- **Acceptance**: `in_ready = !clear && (!out_valid || out_ready)`. It accepts one sample per clock as long as the result is accepted. `out_valid` and the result are output on the next clock after acceptance.
- **Hold**. While `out_ready` is zero, the circuit holds the result and both flags and accepts no new sample. Samples that are not accepted do not enter the history.
- **Coefficients**: Write to `cfg_addr` 0–4 (b0, b1, b2, a1, a2) via `cfg_we`. Writes to 5–7 are ignored. The written value is used starting from the next accepted sample. For samples accepted on the same clock, the value before the write is used. Writing coefficients does not clear the history.
- **Erasure**: `clear` is synchronous. It clears all four history values to 0 and discards any pending result. Keep the coefficients. A sample presented on a clock cycle with `clear` asserted is not accepted.
- **Reset**: `rst_n` is asynchronous and clears all history, coefficients, results, and flags to 0.

## Configuration

| Configuration | `SAT` | `ROUND` | `FRAC` | Objective |
| --- | --- | --- | --- | --- |
| `sat-nearest` | 1 | 1 | 14 | Reference |
| `wrap-nearest` | 0 | 1 | 14 | Oscillation due to wraparound |
| `sat-floor` | 1 | 0 | 14 | Limit cycles due to truncation |
| `sat-zero` | 1 | 2 | 14 | Limit cycles are eliminated by absolute-value truncation |
| `coarse` | 1 | 1 | 6 | Quantization of coefficients is coarse, exceeding the design tolerance |

Two sets of coefficients are used. Both are low-pass filters designed using the bilinear transform.

| Name | Design | Coefficients quantized to 14 bits (b0, b1, b2, a1, a2) | Pole radius |
| --- | --- | --- | --- |
| Low-pass | Cutoff 0.1 (sampling frequency ratio), Q 0.7071 | 1105・2210・1105・−18727・6763 | 0.6425 |
| Resonance | Cutoff 0.2, Q 12 | 5445・10890・5445・−9740・15135 | 0.9611 |

Measure the frequency response with low-pass coefficients. Lightly damped resonant coefficients produce saturation, wraparound, and limit cycles in these tests.

## Folding and saturation

With resonance coefficients, apply a large input for 4 samples (4194303, −8388608, −4194304, 0), then set the input to 0. The zero input is 520 samples, counting the last 64 samples.

| Configuration | Count of samples among the last 64 whose magnitude is at least 2^20 | The maximum absolute value |
| --- | --- | --- |
| `wrap-nearest` | 64 | 6662255 (approximately 0.79 of full scale) |
| `sat-nearest` | 0 | 5 |

In folding, oscillation near full scale continues even after the input becomes zero. The recurrence overflows, and the wrapped result feeds back and causes another overflow. In saturation, the amplitude decays even with the same input, leaving only the small limit cycle described later. The integer model supplies the expected counts (`PHENOMENA`). Verify the comparison by checking that the RTL produces the same counts. Saturation in the second-order direct form preventing overflow oscillation is a known result in the literature, but the source section number has not been cross-checked. This example shows observations for these coefficients and this input.

## Limit cycles

Apply a small input of 3 samples (1000, -700, 300) with the same resonance coefficients, then set the input to 0 for 300 samples. For a linear filter, the output converges to 0. The last 64 samples are as follows.

| Configuration | Rounding method. | Number of non-zero samples | Value range | Form of repetition |
| --- | --- | --- | --- | --- |
| `sat-nearest` | Nearest | 51 | −4〜4 | 5-sample period of -4, -2, 3, 4, 0 |
| `sat-floor` | Truncation | 64 | −7〜6 | 5-sample period of -7, -4, 4, 6, -1 |
| `sat-zero` | Direction of zero | 0 | 0 | Converges to zero |
| `coarse` | Nearest (6-bit coefficient) | 51 | −5〜5 | 5-sample period of −5, −3, 3, 5, 0 |

With rounding to nearest or truncation, the filter's feedback preserves the rounding error. An oscillation of several LSBs persists even with zero input. With truncation, not a single sample settles at 0. Rounding toward 0 reduces the absolute value each time, so it converges to 0 under this condition. Rounding toward 0 does not always eliminate limit cycles; what is described here is the result for these coefficients and input.

## Basis for frequency response and tolerance

Load the low-pass coefficients, apply a single impulse of amplitude `A = 2^20`, and collect `N = 128` output samples. The runner reads these 128 samples from the simulation log, performs a discrete-time Fourier transform using only the Python standard library, and divides by `A`. The frequency has 64 points from 0 up to just before the Nyquist frequency. NumPy is not used (it is not included in the fixed environment).

There are two comparison targets, and the basis for the tolerance differs.

### The measured response and the response of the quantized coefficients

Let the real-valued transfer function of the quantized coefficients be `H_q = B_q/A_q`. The RTL output is `A·h_q[n]` with rounding error added. The single-rounding error `e` is at most 0.5 LSB for round-to-nearest and strictly less than 1 LSB for rounding down or toward zero. This error persists in subsequent outputs through the recursion, so the output error is `e` passed through `1/A_q(z)`. If the impulse response of `1/A_q(z)` is `g[k]`, `G = Σ|g[k]|` (for 128 samples), the following upper bound holds.

```text
error in one output sample  ≤  e_max · G
transform error after summing 128 samples  ≤  N · e_max · G
frequency-response error after division by A  ≤  N · e_max · G / A  +  truncation error
```

The truncation error is the sum of the absolute values of the response from the 129th sample onward, obtained by running the real-number recurrence relation for 1024 samples (not assuming it is zero). With these coefficients, `G = 4.147`, the upper bound and the actual measurement are as follows.

| Configuration | Upper limit | Maximum actual measurement | Truncation error |
| --- | --- | --- | --- |
| `sat-nearest` and `wrap-nearest` | 2.53e-4 | 5.72e-6 | 5.2e-25 |
| `sat-floor` | 5.06e-4 | 5.91e-5 | As above |
| `sat-zero` | 5.06e-4 | 2.98e-5 | As above |
| `coarse` | 2.53e-4 | 5.93e-6 | 1.1e-25 |

The upper bound is a worst-case value assuming all rounding produces the maximum error in the same direction, so it is about 9 to 44 times the actual measurement. This judgment resolution is coarse, **Passes even if the coefficients are off by 1 LSB** (verified in self-test). The role of bit-exact comparison is to detect errors of 1 LSB in the coefficients. This check detects errors that alter the response shape, such as a 0.1% gain error, a 1-sample shift, or a missing sample.

The impulse amplitude was set to 2^20 to keep the upper bound small. The upper bound is inversely proportional to the amplitude. The peak response is about 0.28 times the impulse amplitude, well within the 24-bit range. The self-test verifies that the overflow flag stays clear.

### Response of quantized coefficients and designed response

Let the designed real-valued transfer function be `H = B/A`. When coefficients are rounded to the nearest, the error of one coefficient is less than or equal to `δ = 2^-(FRAC+1)`. The following equation is derived solely from an identity without approximation and the triangle inequality.

```text
H_q − H = (ΔB − H·ΔA) / A_q
|H_q − H| ≤ δ · (3 + 2·|H|) / |A_q|      (three terms in ΔB, two in ΔA; a0 is exactly 1)
```

The design specification of this material is `|H_q − H| ≤ 0.01` on a 64-point grid. If the maximum upper bound is 0.01 or less, the specification is guaranteed to be met by the number of bits in its fractional part.

| Configuration | `FRAC` | Maximum upper bound | Maximum actual measurement | Specification 0.01 |
| --- | --- | --- | --- | --- |
| Other than `coarse` | 14 | 5.68e-4 | 1.74e-4 | Guaranteed from the upper bound |
| `coarse` | 6 | 0.147 | 0.0198 | Not guaranteed, and actually deviates |

The `coarse` configuration works correctly as RTL. The output agrees bit for bit with the integer model and stays within the derived error bound relative to the response of the quantized coefficients. The deviation is the difference from the designed response. The runner fixes this as the expected result that "it deviates from the specification at 6 bits" (`DESIGN_MET`), and marks it as failed if the result changes to one that satisfies the specification.

## Requirements and goals

There are 5 requirements, and the target is 20 items (`requirements.json`). It requires reaching all targets in every configuration.

| Requirement | Goals |
| --- | --- |
| `IIR-ARITH` | Rounding ties, negative fractional values, accepting an input while feedback is active, and measuring the impulse response |
| `IIR-OVERFLOW` | Positive and negative overflows, exactly at the upper and lower limits, and the zero-input interval after large amplitudes |
| `IIR-LIMIT` | Interval of zero input after small amplitude |
| `IIR-STATE` | Erasure in a state with history, sample simultaneous with erasure, reset while results are pending, coefficient rewrite in a state with history, coefficient write simultaneous with acceptance, write to an ignored address |
| `IIR-HANDSHAKE` | Cycles when the receiver is ready but no sample is offered, stalled samples, held results, and consecutive sample acceptances |

The fixed scenario (`boundaries`) reaches 17 targets on its own. The three exceptions concern the zero-input interval and impulse response. Does not rely on random tests.

## How to run

```sh
python3 examples/local-iir-biquad/run.py --out artifacts/local-iir-biquad-smoke
python3 examples/local-iir-biquad/run.py --profile nightly --seed 17 --out artifacts/local-iir-biquad-nightly
python3 -m unittest discover -s examples/local-iir-biquad/tests
```

This example uses [Shared simulation runner](../local-common/README.md) and runs with Icarus Verilog alone. Can be narrowed down to one configuration with `--configuration`. `--demo-bug 1` through `9` are for checking that incorrect implementations fail when introduced into normal tests.

The plan for 1 configuration consists of 4 fixed cases (`boundaries`, `impulse`, `limit-cycle`, `overflow`), 1 random seed (3 seeds for nightly), and 9 misimplementations. Each random seed drives 80 samples in smoke and 600 samples in nightly. Half the coefficient sets implement a stable low-pass filter. The other half use arbitrary integers and frequently cause overflow.

After the common runner finishes, the runner for this example reads the impulse response log and adds one frequency response judgment per configuration. The results are saved in `frequency-response.json` and also appear in the `frequency_response` field of `summary.json` and in the `<configuration>-frequency-response` JUnit case. If the judgment fails, it sets `success` in `summary.json` to false and exits with exit code 1.

JUnit reports 80 smoke cases and 90 nightly cases. The breakdown is 5 configurations × (4 fixed + 1 or 3 random + 9 misimplementations), 5 requirement and target judgments, and 5 frequency responses.

## Faulty implementation

There are nine types of incorrect implementations, and fixed scenarios detect them with the expected labels.

| ID | Fault | Label | Non-functional configuration |
| --- | --- | --- | --- |
| 1 | The a2 term uses the output from one cycle ago instead of two cycles ago | `IIR_DATA` | None |
| 2 | The current input is included in the history of the input from two cycles ago | `IIR_DATA` | None |
| 3 | The negative overflow flag is not set | `IIR_FLAG` | None |
| 4 | Clearing does not clear the output history | `IIR_DATA` | None |
| 5 | Delayed samples are included in the history | `IIR_DATA` | None |
| 6 | The result accepts samples even when it is waiting | `IIR_CONTROL` | None |
| 7 | Wraps without saturating | `IIR_DATA` | `wrap-nearest` (originally wrapping) |
| 8 | Truncates without considering rounding mode | `IIR_DATA` | `sat-floor` (originally truncating) |
| 9 | Writes to addresses 5 through 7 overwrite the coefficient selected by the low two address bits. | `IIR_DATA` | None |

Mutations 7 and 8 each leave the circuit unchanged in one configuration. It does not seek "detection"; instead, it executes `equivalent-mutation7` and `equivalent-mutation8` as diagnostic cases and verifies that they pass and terminate. The total for the 5 configurations is 43 detections and 2 diagnostics.

Do not include execution of the erroneous implementation in the aggregation of requirements and goals.

## Self-tests

27 tests require Icarus Verilog (do not skip).

- **Model** checks tables for three rounding modes, values exactly at and one step beyond both limits, and agreement with rational arithmetic for coefficients that require no rounding. It also checks the coefficient-rounding and measurement error bounds across many randomly generated designs.
- **Plan**: Case ordering, handling of non-functional erroneous implementations, seed reproducibility, and halting simulation before it starts if a fixed phenomenon conflicts with the model.
- **Symptom** compares wraparound with saturation, checks the limit cycle for each rounding mode and the response after clearing, and verifies that coefficients written when a sample is accepted first affect the next sample.
- **Frequency response determination**: Rejecting a 0.1% gain error, a 1-sample shift, and omissions; accepting a 1 LSB coefficient error; and failing if the plan for `coarse` is reversed.
- **Testbench**: Changing the expected value by 1 bit causes failure under the value, flag, and control labels respectively. Fail if the output or flags are X. Hold violations (`IIR_HOLD`) and timeouts (`IIR_TIMEOUT`) must be reported with labels distinct from other checks.
- **Runner**: Check that every planned case passes on the actual RTL with complete evidence, that modifying the impulse-response log fails both result and evidence checks, and that nine kinds of faulty implementation cause the normal tests to fail.

## Verification scope and limitations

- The structure is Direct Form I only. Direct Form II, Transposed Form, Cascade connection, and coefficient scaling are not handled.
- Limit cycles and foldover oscillations are observed with one set of coefficients and one input sequence. No general claims are made such as "this will not occur with this rounding method" or "this will not occur with saturation." Demonstrating conditions under which they do not occur requires exhaustive state examination or proof, which is not present in this example.
- Frequency response evaluation cannot distinguish a 1 LSB error in coefficients. Because the upper limit is the worst case. The frequency-response check cannot replace the bit-exact comparison.
- The measurement upper limit assumes no overflow occurs during the impulse. For low-pass coefficients, it verifies that the integer model does not set flags.
- The design tolerance of 0.01 is a value determined by this material. It is not mapped to actual filter specifications (passband ripple, stopband attenuation).
- The integer model, floating-point reference, and RTL are written by the same person from the same specification. The integer model is cross-checked with an alternative rational-number calculation using coefficients that do not undergo rounding. It has not been cross-checked with external filter design tools.
- For coverage conditions and hit counts, the testbench reads DUT internals through hierarchical references: the multiply-accumulate result, coefficients, and output history. Only terminal values are used for pass/fail comparison.
- The testbench simply applies vectors in sequence and has no loop waiting for a response. The timeout check is a safeguard for cases where vector reading does not progress.
- It uses a single clock. Handling of transients when switching coefficients and data on a different clock (how history is carried over) is merely specified as 'do not clear the history'.
- Synthesis, timing, and the implementation cost of 48-bit multiply-accumulate are out of scope.

## Verification record

Verified on 2026-11-21 with macOS arm64, Python 3.13, and Icarus Verilog 14.0 development version. This example has not been run on Linux, with kirimasim, or through the integrated runner.

- Smoke (seed 17) and nightly (seeds 17, 3, 99) passed. Nightly passes even with a per-command limit of 60 seconds. Total simulation time is approximately 2.4 seconds for smoke and 3.4 seconds for nightly.
- All five configurations reached all 20 goals. The checks caught 43 incorrect implementations at their expected labels. The two mutations with no effect passed as diagnostic cases.
- 27 self-tests passed.
- For all five configurations and all misimplementations 0 through 9, RTL produced zero `--lint-only --Wall` warnings in Verilator 5.052. There are also 0 candidates for `tools/check_tb_races.py`.
- In addition to existing incorrect implementations, 16 small errors were introduced into the working copy of the RTL, and it was subjected to smoke testing. 15 of them failed the normal tests. The faults involve the choice or sign of a multiply-accumulate term (4), rounding (3), comparisons with the upper or lower limit (2), clear and reset (3), the handshake (2), and a flag (1). The one that remained passing had an error where the upper limit of the coefficient address was changed from 5 to 6. There are only five coefficient words. A write to address 5 has no destination even in the original design, so the mutation causes no observable difference.
