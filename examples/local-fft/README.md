# Checking a fixed-point FFT with a bit-exact model and a derived tolerance

[日本語](README.ja.md)

The FFT circuit produces values slightly different from the mathematical discrete Fourier transform due to rounding and word-length limitations. Therefore, there are two meanings of "correct."

1. Whether the circuit performs integer arithmetic as specified (**Bit-exact match**).
2. How close the integer arithmetic result is to the mathematical transform (**Tolerance**).

This material verifies the sequential radix-2 FFT (16-point and 64-point) that computes one butterfly per clock cycle using these two stages. A comparison based only on mathematical values and a tolerance can hide rounding in the wrong direction or a one-unit error in the twiddle-factor table. Conversely, with bit-exact matching alone, you cannot detect if the model and the circuit share the same error. The distinction in judgment criteria lies in [Arithmetic datapath verification guide](../../docs/method/arithmetic-datapath-verification.md), with examples of the same classification method including [CORDIC](../local-cordic/README.md) and [IIR filter](../local-iir-biquad/README.md).

```mermaid
flowchart LR
  accTitle: FFT judgment criteria
  accDescr: Compare the RTL output with a Python model that performs the same integer arithmetic using a different configuration, using bit-exact matching. Compare the same output with a reference obtained by rounding the transformation computed by cmath, within the derived upper-bound range. Compare the sum of squares of the output with the range determined by the sum of squares of the input.
  R["RTL<br/>fft.sv"] -->|&quot,Bit-exact <br/>FFT_DATA&quot,| I["Integer model <br/>model.fft"]
  R -->|&quot,Within upper bound <br/>FFT_TOLERANCE&quot,| F["Mathematical transformation <br/>model.reference"]
  B["Derived upper bound<br/>model.tolerance"] --> F
  R -->|&quot,Sum of squares range <br/>FFT_ENERGY&quot,| E["The input's squared sum <br/>model.energy_window"]
```

## Specification

[`rtl/fft.sv`](rtl/fft.sv) receives N=2^`LOGN` complex-number samples as one frame and outputs N bins. The following are the specifications defined by this material.

| Signal | Width | Meaning |
| --- | --- | --- |
| `in_valid`, `in_ready` | 1 | Accept one sample per clock cycle where both are 1. Samples output when `in_ready` is 0 are ignored. |
| `in_re`, `in_im` | Signed `WIDTH` | The real and imaginary parts of the sample |
| `out_valid` | 1 | 1 on the clock cycle when a bin is output |
| `out_last` | 1 | 1 on the last bin (N−1th) |
| `out_re`, `out_im` | Signed `WIDTH` | The real and imaginary parts of the bins. Output in order from bin 0. |
| `overflow` | 1 | At some point during the computation of this frame, the result did not fit within the range. Meaningful only while `out_valid` is 1. |

- One frame consists of N-clock read-in, `LOGN`×N/2-clock conversion, and N-clock output. There is no signal to wait for in the output; one result is produced every clock cycle. Starting from the clock cycle after the last bin, it accepts the next frame.
- If `SCALE` is not 0, divide the result by 2 at each stage. The output is the transform divided by N. If `SCALE` is 0, no division is performed, the output is the transform itself, and it can be up to N times larger.
- Results that do not fit within the range (signed `WIDTH` bits) clamp to the upper or lower limit, and `overflow` goes high. `overflow` is held until the last bin is output and does not persist to the next frame.
- Reset (synchronous, active low) discards the frame at any point during reading, transformation, or output.

### Circuit configuration

Samples are written to addresses with their bit order reversed. The transformation is performed stage by stage in place. Stage s (counting from 0) produces the next two values from two values a and b separated by 2^s.

```text
t  = b × (cos θ − j sin θ)   Divide the product by 2^14 and round to an integer (fractions ≥ 0.5 round up).
a' = a + t
b' = a − t                   If SCALE is nonzero, divide a' and b' by 2 and round fractions ≥ 0.5 up.
```

The twiddle factor is a table of cosines and sines of angles obtained by dividing a half-cycle into 32 equal parts, multiplied by 2^14 and rounded. The 16-point transform uses every fourth entry in this table.

## The expected values are divided into four groups.

[`model.py`](model.py) holds the following four as separate functions. The runner and testbench also treat these as separate checks.

| Function | Content | Checks to use |
| --- | --- | --- |
| `fft` | Integer arithmetic identical to the RTL. However, the structure is different, recursively dividing into even-indexed and odd-indexed samples. Uses neither a bit-reversal permutation nor address calculations | `FFT_DATA` (bit match) |
| `reference` | Discrete Fourier transform computed with `cmath`, rounded to integers | `FFT_TOLERANCE` |
| `tolerance` | Upper bound of the difference derived from the number of stages, sample size, and number of rounding operations Not a measured value | `FFT_TOLERANCE` |
| `energy_window` | Range into which the sum of squares of the output should fall Determined solely from the sum of squares of the input and the upper bound, without using an integer model | `FFT_ENERGY` |

The integer model uses a recursive structure to make it less likely to share the same errors as the RTL Even if bit-reversal permutation or address/angle calculations are incorrect, the recursive structure does not include those calculations, so differences appear in bit-exact comparisons. The self-test uses a third implementation with the same in-place, stage-by-stage structure as the RTL and checks that it agrees with the integer model. NumPy is not used.

## Upper limit of tolerance and its basis

Measure the error as the distance in the complex plane between the value after the final stage and the exact result. The unit is 1 (LSB) of the output. There are three sources of error.

| Source | Magnitude | Reason |
| --- | --- | --- |
| Quantization of the twiddle factor δ | 2^−14 / √2 ≈ 4.32×10⁻⁵ | Since cosine and sine are rounded separately, the error of each component is at most 0.5 × 2^−14 |
| Rounding of the product ρ | 1 / √2 ≈ 0.707 | Since the real and imaginary parts are rounded separately, the error of each component is at most 0.5 |
| Rounding when dividing by 2 ρ | 1 / √2 ≈ 0.707 | Same as above. If `SCALE` is 0, this rounding does not occur |

Let E_s be the upper bound of the error after stage s; then the following recurrence relation is obtained from the calculation of one stage. B is the maximum absolute value of the samples.

```text
SCALE≠0：  E_s = ( E_{s-1} + (1+δ)·E_{s-1} + (B + E_{s-1})·δ + ρ ) / 2 + ρ
SCALE＝0：  E_s =   E_{s-1} + (1+δ)·E_{s-1} + (2^(s-1)·B + E_{s-1})·δ + ρ
E_0 = 0
```

- The first and second terms are the errors brought by a and b. The magnitude of the quantized twiddle factor is at most 1 + δ.
- The third term is the twiddle-factor error multiplied by the magnitude of b. In the divide-by-2 configuration, the magnitude of the value is kept at or below B each time an average is taken. Without division, the value can grow by up to a factor of two at each stage.
- The first two stages use only the twiddle factors 1 and −j. The table holds these two without error, and no rounding is needed for the product. In these two stages, δ and the product ρ are set to 0.

An individual component's error is at most the distance between the two complex values. Rounding the reference to an integer can add up to 0.5. The tolerance is `ceil(E_LOGN + 0.5)`. The following values are for a frame containing a sine wave at about three quarters of full amplitude, reduced as needed to prevent overflow in the configuration without division.

| Configuration | B | E_s per stage | Tolerance | Measured maximum |
| --- | --- | --- | --- | --- |
| `n16-scaled` | 24575 | 0.71, 1.41, 3.01, 4.60 | 6 | 2 |
| `n64-scaled` | 24575 | 0.71, 1.41, 3.01, 4.60, 6.19, 7.78 | 9 | 3 |
| `n16-unscaled` | 1535 | 0, 0, 0.97, 3.18 | 4 | 2 |

"Measured maximum" is the value obtained by comparing the integer model with the reference across 2,000 random frames within the same amplitude range. The upper limit assumes that all rounding operations produce the maximum error in the same direction, so it is 2 to 3 times the measured value.

### Confirmation that the upper limit is not too loose

The derived upper limit is not reached by the correct circuit. Therefore, we verify that the tolerance check itself is functioning using two additional cases.

- `limit-observed`: For the six specified frames, narrow the tolerance to the maximum difference measured by the integer model. The correct circuit passes.
- `limit-one-less`: Narrow it further by one. The correct circuit fails at `FFT_TOLERANCE`.

The derived upper limit is used for pass/fail determination. Using the measured value as the pass/fail criterion would make the circuit's current behavior the correct answer.

### Verification of the sum of squares

From Parseval's relation, the sum of squares of the output is N times (non-dividing configuration) or 1/N (dividing configuration) of the sum of squares of the input. If every bin lies within E of its exact value, the error in the sum of squares is at most `2·E·√(N·S) + N·E²`, where S is the exact sum of squares. The testbench verifies that, for the last bin, the output squared sum falls within this range (`FFT_ENERGY`).

This check does not depend on the integer model or per-bin references. Doubling the amplitude or losing the largest bin puts the result outside the range, as confirmed by the self-tests. The range is wide, so small errors are not detected.

Mathematical transformation does not apply to overflowed frames. Tolerance and squared-sum checks are not performed; judgment is made solely by bit match.

## What to verify

Every clock, the testbench compares `in_ready`, `out_valid`, `out_last`, `overflow`, and the output data with their expected values. The input sequence is generated by the runner. Consecutive identical clocks are consolidated into a single line with a repetition count (to reduce the size of the input that the common runner maps to `manifest.json`).

| Checks | Description |
| --- | --- |
| `FFT_READY`, `FFT_VALID` | Whether the accepted clock and the output clock are as scheduled. |
| `FFT_UNKNOWN` | Whether there are no X values in the output bins. |
| `FFT_TOLERANCE` | Whether the difference from the mathematical transform is within the derived upper bound. |
| `FFT_DATA` | Whether it matches bit-by-bit with the integer model. |
| `FFT_LAST`, `FFT_OVERFLOW` | Whether the marker for the last bin and the overflow marker are as scheduled. |
| `FFT_ENERGY` | Whether the sum of squares of the output falls within the range determined by the input. |

### Case

| Case | Description |
| --- | --- |
| `boundaries` | Fixed frames (table below). All targets are reached with this case alone. |
| `random-seed*` | Random frames. Mix amplitudes (maximum, medium, very small), waits during readout, samples output during conversion, and mid-conversion resets. |
| `limit-observed`, `limit-one-less` | Verify that tolerance checks are functioning (section above). |
| `detect-mutation*` | Provide a shortened version of the fixed frame to the mutated circuit. |

The fixed frames are as follows.

| Type | Frame |
| --- | --- |
| Impulse | Only samples at index 0, index 1, and the last index are non-zero. All zeros |
| Constant value | Maximum value, most negative value, small value |
| Single frequency | One each in all bins. Fastest alternating, real cosine (two bins) |
| Overflow boundary | The maximum amplitude that does not overflow, and an amplitude one greater than that. The version with inverted sign. In a configuration without division, the same boundary is taken even with alternating constant values. |
| The midpoint of rounding. | An impulse whose product is exactly midway between two integers. |
| Handshake | Gaps while loading inputs, samples continuously offered during transformation and output, and input acceptance immediately after the last output bin |
| Reset | In the middle of reading, conversion, and output, respectively. After the overflow flag is set. |

The overflow boundary amplitude is searched for in the integer model. The frame where the real and imaginary parts take the maximum amplitude in the sign of the sine wave of a certain bin results in the real part of that bin becoming approximately 1.27 times the amplitude, and overflows even with a configuration that divides by 2. In `n16-scaled`, the maximum amplitude that does not overflow is 26,071, and it overflows at 26,072. Without division, 2,047 is the largest constant input that fits: multiplying by 16 gives 32,752. An input of 2,048 overflows.

### Requirements and goals

There are 5 requirements, and the target is 19 ([`requirements.json`](requirements.json)). The target is counted only when observed by the testbench from the DUT's inputs and outputs.

| Requirement | Goals |
| --- | --- |
| Conversion | All-zero, impulse, and constant-value frames. Every bin becomes the maximum bin exactly once |
| Error | Frames matching the reference, frames with non-matching bins |
| Overflow | Inputs with the maximum value and the most negative value Sticking to the upper and lower limits Flag is set, does not carry over to the next frame |
| Handshake | Wait during read, samples during conversion, samples during output, acceptance immediately after the last bin |
| Reset | At each stage of reading, converting, and outputting |

## Deliberate implementation faults

| Mutation | Description | A test that detects using a fixed frame |
| --- | --- | --- |
| 1 | Write samples without reversing the bit order | `FFT_TOLERANCE` |
| 2 | The twiddle-factor angle is doubled at every stage | `FFT_TOLERANCE` |
| 3 | Truncate the product without rounding | `FFT_DATA` |
| 4 | One value in the rotation factor table is 1 unit larger | `FFT_DATA` |
| 5 | Wrap around an overflowing result without pasting | `FFT_DATA` |
| 6 | `overflow` indicates only the result of the final butterfly | `FFT_OVERFLOW` |
| 7 | Write samples issued during transformation and output to memory | `FFT_TOLERANCE` |
| 8 | `out_last` asserts one bin early | `FFT_LAST` |
| 9 | Reset does not reset the sample number to 0 | `FFT_READY` |
| 10 | The lower output of the butterfly becomes addition instead of subtraction | `FFT_TOLERANCE` |

Mutations 3 and 4 have differences from the mathematical transformation within the upper limit The tolerance check passes, and only the bit-exact check detects them. Mutation 5 appears only in overflowed frames That frame has no tolerance check. The bit-exact comparison still detects the defect.

Mutations 1, 2, and 10 pass the bit-for-bit comparison if the integer model contains the same error. Comparison with the mathematical transform guards against cases where the model and RTL share the same error.

## Run the example

Use Python 3.12 or later and Icarus Verilog.

```sh
python3 examples/local-fft/run.py --out artifacts/local-fft
python3 examples/local-fft/run.py --profile nightly --out artifacts/local-fft-nightly
python3 examples/local-fft/run.py --configuration n16-scaled --demo-bug 3 --out artifacts/local-fft-demo
python3 -m unittest discover -s examples/local-fft/tests
```

There are three configurations. `n16-scaled` (16-point, divided by 2 per stage), `n64-scaled` (64-point, same), and `n16-unscaled` (16-point, not divided) are all 16-bit. `--seed` (default 17) determines the random frame. `--iterations` is the number of frames per random case (6 for smoke, 24 for nightly). `--demo-bug 1` to `10` inject mutations into normal cases to verify that the exit code becomes 1.

JUnit has 45 smoke cases and 51 nightly cases across the three configurations (per configuration: 1 fixed, 1/3 random, 2 upper-bound checks, 10 mutations, 1 requirement-and-target judgment).

The output includes `vectors.txt`, `simulation.log`, `result.json`, and `wave.vcd` per case, and `manifest.json`, `coverage.json`, `summary.json`, and `junit.xml` overall. For long cases, the waveform records only the first 8,192 clocks. `manifest.json` is approximately 5 MB for smoke and approximately 8 MB for nightly.

## Verification scope and limitations

- **Derivation of the upper bound** was developed for this example. It has not been checked against published formulas. It is a conservative value obtained by summing each term in the worst-case direction. The self-test verifies that it is not broken by random frames and sine waves in all bins, but it is not a proof for all inputs.
- **Reference precision** is Python's `cmath` (double precision). Near the rounding boundary to integer, the reference may be off by 1. The 0.5 tolerance includes rounding the reference to an integer, but does not account for the double-precision error itself (which is on the order of 10⁻⁹ in this range).
- **Formal methods are not used**. The match between the integer model and the RTL is limited to the range of frames provided in the simulation. The full number of inputs (even with 16 points and 16 bits, there are 2^512 combinations) cannot be executed.
- **The sum-of-squares check is coarse** check. For the sine-wave frame, the interval width is about 0.2–1% of the sum of squares. It does not detect a small error in a single bin.
- The configurations executed are limited to 16-point and 64-point, 16-bit only. `LOGN` accepts 2 through 6, but other values have not been executed. The example excludes window functions, the inverse transform, designs specialized for real-valued inputs, pipelined architectures, and output backpressure.
- The non-dividing configuration can only be used when the input is small (for 16-point, 16-bit, the amplitude is up to approximately 2,000). It does not handle configurations that increase word length per stage.
- On cycles when `out_valid` is 0, the specification leaves `out_re`, `out_im`, `out_last`, and `overflow` unspecified. The checker ignores those values.
- This example has not been run on Linux or with kirimasim.

## Verification record

Executed on 2026-11-21 with macOS arm64, Python 3.13, and Icarus Verilog 14.0 development version (`ca6b8d3`).

- smoke (seeds 17, 3, 100) and nightly (seed 17, `--timeout 60`) passed. JUnit had 45/51 items, 19/19 targets across 3 configurations, mutations detected 30 items across 3 configurations for 10 types, and all 3 `limit-one-less` cases failed with `FFT_TOLERANCE`. The longest case is the fixed frame of `n64-scaled` (26,957 clocks), which is less than 1 second. The entire nightly run took about 7 seconds.
- In each of the three configurations, the fixed-frame cases alone reach all 19 goals. A self-test verifies this.
- 18 self-test cases passed (about 17 seconds). In environments without Icarus, the 5 cases using RTL fail (not skipped).
- For RTL, with `LOGN` as 4 and 6, `SCALE` as 0 and 1, and all combinations of mutations 0–10, there are 0 warnings from Verilator 5.052 with `--lint-only --Wall`. There are zero candidates for `tools/check_tb_races.py`.
- Separately from existing mutations, 20 small errors were introduced into a working copy of the RTL and subjected to smoke testing.
  - The fixed frames in the three configurations exposed 16 faults. These involved a frame one sample short, missing rounding in division by two, an overflow check one bit too narrow, negative overflow clamped to the upper limit, the sign of an imaginary-part product, an address shift, two failures to clear a flag, reversed bin order, accepting input during output, a sine-table entry off by one unit, the sign of a difference, two omissions of a result from the overflow check, truncation of a half-unit product, and ending the final stage one step early. A mutant that omits rounding when dividing by 2 leaves the circuit unchanged in configurations that do not divide.
  - Of these, two initially passed in some configurations. This was a gap in the test, so frames have been added. In the non-dividing configuration, there was no case where only the imaginary part of the lower output of the butterfly overflowed (alternate frames added), and in the 16-point configuration, there was no input where the product was exactly at the midpoint (impulse at the rounding midpoint added).
  - The remaining four do not produce differences in behavior. Errors in generating the angle from the butterfly number result in the upper bits being discarded, yielding the same angle. Errors in not clearing the stage number or butterfly number on reset are the same because they are also cleared at the start of the transformation. Errors in not setting `out_im` to 0 when `out_valid` is 0 only change values that are unspecified by the specification.
