# Checking CORDIC with a bit-exact reference and a derived error bound

[日本語](README.ja.md)

CORDIC is an iterative method that computes rotation, trigonometric functions, magnitude, and angle using only shifts and additions/subtractions. Because the results are approximations of mathematical values, there are two meanings of "correct."

1. Whether the circuit performs integer arithmetic as specified (**Bit-exact match**).
2. How close the result of that integer arithmetic is to the mathematical value (**Tolerance**).

This tutorial verifies a pipelined CORDIC (rotation and vectoring) that accepts one operation per clock cycle using these two stages. Comparing the circuit only against mathematical values and tolerance hides errors such as a one-bit rounding error or an error from skipping one iteration. Conversely, bit-exact matching alone does not reveal whether the integer arithmetic itself achieves the target precision. The distinction in judgment lies in [Arithmetic datapath verification guide](../../docs/method/arithmetic-datapath-verification.md).

```mermaid
flowchart LR
  accTitle: Two-stage verification of CORDIC
  accDescr: Compare the RTL output with a Python model performing the same integer arithmetic using bit-exact matching. Compare the same output against a reference obtained by rounding the mathematical value, within a derived upper-bound range. Calculate the upper bound from the number of iterations and bit width, and keep it separate from the measured maximum error.
  R["RTL<br/>cordic.sv"] -->|&quot,Bit-exact match <br/>CORDIC_DATA&quot,| I["Integer model <br/>model.cordic"]
  R -->|&quot,Within upper bound <br/>CORDIC_TOLERANCE&quot,| F["Mathematical value <br/>model.reference"]
  B["Derived upper bound<br/>model.tolerance"] --> F
```

## Specification

[`rtl/cordic.sv`](rtl/cordic.sv) accepts the input on any clock when `in_valid` is 1. After `ITER + 2` clocks, it outputs the result and asserts `out_valid` for one clock. There is no ready signal to stall; it accepts inputs every clock. Reset discards computations in the middle of the pipeline.

| Signal | Width | Meaning |
| --- | --- | --- |
| `mode` | 1 | 0: rotation, 1: vectoring |
| `x_in`, `y_in` | Signed `WIDTH` | Input vector |
| `z_in` | 16 | Rotation angle. One revolution is 65,536 (`16'h4000` is 90 degrees). Ignored in vectoring. |
| `x_out`, `y_out` | Signed `WIDTH + 1` | Rotation: the vector after rotation. Vectoring: `x_out` is the magnitude, `y_out` is the residual component left by iterations (close to 0). |
| `z_out` | 16 | Rotation: the angle that iterations could not complete (close to 0). Vectoring: the angle from the x-axis. |

- **Rotation**: `(x_out, y_out)` is `(x_in, y_in)` rotated counterclockwise by `z_in`.
- **Vectoring**: `x_out` is `sqrt(x_in² + y_in²)` and `z_out` is `atan2(y_in, x_in)`. The angle of a vector with magnitude 0 is unspecified.
- **Output width**: A component of the rotated vector can reach √2 times the maximum input component magnitude. The output is widened by 1 bit, so there is no saturation.

### Circuit configuration

| Stage | Description |
| --- | --- |
| Stage 0 (folding) | Convergence of iteration occurs up to approximately ±99.9 degrees. In rotation, if the angle is outside [−90 degrees, 90 degrees), rotate the vector by 180 degrees first (invert the signs of x and y) and subtract 180 degrees from the angle. In vectoring, if `x_in` is negative, rotate the vector by 180 degrees and set the initial angle value to 180 degrees. |
| Stage 1 to `ITER` (iteration) | Iteration i rotates the vector by `atan(2^-i)` in a direction that approaches the angle (rotation) or `y` (vectoring) toward zero. Ensure `x`, `y`, and the angle have `GUARD` bits of guard room at the lower end. Shifts are arithmetic shifts with truncation. |
| Final stage (gain correction) | The iteration expands the vector by approximately 1.6468 times, so multiply by `K = round(2^17 / gain)`, round (towards positive infinity for midpoints), and discard excess bits. Angles are also rounded to 16 bits. |

The angle table (`atan(2^-i)` expressed as a ratio to one full cycle, multiplied by 2³² and rounded) and `K` are written as constants in the RTL. The self-test cross-checks the RTL constants against values calculated by Python from `math.atan` and `math.sqrt`.

## Expected values are divided into three parts.

[`model.py`](model.py) keeps three separate components with distinct roles.

| Function | Something | What to compare against |
| --- | --- | --- |
| `cordic` | Integer arithmetic follows the RTL's steps: wraparound, truncating shifts, lookup-table values, and rounding for gain compensation. | Bitwise match with the RTL output |
| `reference` | Mathematical values computed using `math.sin`, `math.cos`, `math.hypot`, and `math.atan2`, rounded to integers | Match with the RTL output within the upper bound range |
| `tolerance` | Upper bound of the difference between `cordic` and `reference`, derived from the number of iterations and bit width | Computed from the formula below, not measured |

`cordic` and the RTL were written by the same author following the same procedure, so they can share errors in the table or the direction of angle folding. Comparing with `reference` is how to find them. On the other hand, comparison with `reference` alone causes errors within the tolerance to be missed. Both examples are in the "intentional incorrect implementation" below.

## Upper limit of tolerance and its basis

The symbols are as follows. n is the number of iterations (`ITER`), G is the number of guard bits (`GUARD`), R is the length of the input vector, and A is the gain (1.6467602… at n = 16). The internal unit of angle is `2^-(16+G)` of a full revolution.

### Rotation

The error of each output component does not exceed the sum of the following four terms.

| Terms | Expression | Reason |
| --- | --- | --- |
| Angle residual | `R × (z_left + n/2) × 2π / 2^(16+G)` | Accumulation of the angle left by the iteration `z_left` and the table values deviating by up to 0.5 units from `atan(2^-i)` (n iterations result in `n/2` units) |
| Shift truncation | `E_shift / (2^G × A)` | Iteration j (j ≥ 1) discards less than 1 unit from each component (less than √2 in vector length). Subsequent iterations expand it by a factor of `√(1 + 4^-k)` each, resulting in `E_shift = √2 × Σ_{j=1}^{n-1} Π_{k=j+1}^{n-1} √(1 + 4^-k)` |
| Quantization of `K` | `(A × R + E_shift / 2^G) × 2^-18` | `K / 2^17` deviates from `1 / A` by at most `2^-18` |
| Rounding | `0.5 + 0.5` | Rounding of the output and rounding the reference to an integer |

`z_left` is derived from the table's integer values using a recurrence relation. The angle after folding is within 90 degrees. Iteration i brings the angle closer to 0 by the table value `step(i)`, so the absolute value after iteration does not exceed `max(limit − step(i), step(i))`. This upper bound is calculated per iteration, and the testbench compares the angle of each stage of the RTL against this upper bound (`CORDIC_RESIDUAL`).

| Configuration | n | G | Angle residual | Shifts | `K` | Rounding | Total | Upper bound (ceiling) | Maximum measured over all angles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `w16-i16-g4` (R = 32767) | 16 | 4 | 2.75 | 0.81 | 0.21 | 1.00 | 4.76 | 5 | 2 |
| `w12-i12-g2` (R = 2047) | 12 | 2 | 1.32 | 2.37 | 0.01 | 1.00 | 4.71 | 5 | 2 |

The "maximum measured over all angles" is the maximum difference between the integer model and the mathematical value when the vector `(R, 0)` of length R is rotated through all 65,536 possible 16-bit angles. The upper limit is 2.5 times the measured value, which is a typical looseness for this type of upper limit. The bound assumes that every error term points in the same worst-case direction. When both input components are at their maximum (R = 46340), the same formula yields an upper limit of 6. The upper limit is calculated per input, evaluating the term proportional to the vector length using that input's length.

The upper limit on the angle remaining after rotation for `z_out` is `ceil((z_left + 2^(G-1)) / 2^G)` (1 for `w16-i16-g4`, 6 for `w12-i12-g2`).

### Vectoring

In vectoring mode, the sign of `y` determines the direction of rotation. Truncating shifts can yield the wrong sign for `y` only when the magnitude of the true `y` is less than the truncation error `E_shift / 2^G`. At this time, the remaining vector direction `ψ` is within `asin(E_shift / (2^G × R))`. Combining this with the convergence condition (`atan(2^-i)` does not exceed the sum of angles of subsequent iterations and the final angle), the remaining direction at the end does not exceed the following value.

`ψ_max = atan(2^-(n-1)) + asin(E_shift / (2^G × R))`

| Output | Upper limit |
| --- | --- |
| Magnitude `x_out` | `R × (1 − cos ψ_max)` + shift + `K` + rounding |
| Remainder `y_out` | `R × sin ψ_max` + shift + `K` + rounding |
| Angle `z_out` | `(ψ_max in internal units + n/2) / 2^G + 1` (rounding to 16 bits and rounding in the reference) |

The angular error bound grows as the vector gets shorter. For vectors of length `E_shift / 2^G` or less (up to 1.33 for `w16-i16-g4` and 3.91 for `w12-i12-g2`), truncation error obscures the direction. The angular error bound is therefore half a revolution, which imposes no angular check. Vectors with a magnitude of 0 are also included here.

| Configuration | R | Magnitude | Remaining work | Angle | Maximum (magnitude / remainder / angle) measured by sweeping on the circumference |
| --- | --- | --- | --- | --- | --- |
| `w16-i16-g4` | 32767 | 3 | 5 | 3 | 1 / 1 / 1 |
| `w12-i12-g2` | 2047 | 4 | 9 | 28 | 1 / 1 / 8 |

### Confirmation that the upper limit is not too loose

The derived upper bound is on the safe side, so by itself it does not demonstrate that the testbench's tolerance check is actually effective. Therefore, the following two points are verified separately.

- **The upper bound is not violated**: The self-test verifies that the integer model's error is within the upper bound for all 65,536 rotation angles and random inputs in both modes. Also check that three times the measured maximum is at least the bound, to ensure the bound is not orders of magnitude too loose.
- **The check is effective at 1 unit**: Case `limit-observed` executes with the tolerance narrowed to the maximum error measured over 4,096 angle pairs (2 for both configurations) and passes. Case `limit-one-less` requires executing with it narrowed by 1 further, resulting in failure in `CORDIC_TOLERANCE`. The target is a correct circuit.

That is, the upper limit used for pass/fail is the value derived from the equation, the measured maximum is smaller than that, and the testbench comparison can distinguish by one unit. The measured maximum is not adopted as the upper limit.

## What to verify

[`tb/cordic_tb.sv`](tb/cordic_tb.sv) reads one line of the vector file as one clock cycle and checks the following in order for lines where the output is valid.

| Label | Checks |
| --- | --- |
| `CORDIC_VALID` | `out_valid` is high only on the expected clock cycles. Check for early, late, extra, or missing assertions. |
| `CORDIC_UNKNOWN` | No X or Z in valid outputs. |
| `CORDIC_TOLERANCE` | `x_out`, `y_out`, and `z_out` are within the upper limit from the mathematical value (angle is the distance on the circumference). |
| `CORDIC_DATA` | The three outputs match the integer model bit by bit. |
| `CORDIC_RESIDUAL` | The angles at each stage through which the rotation operation passes are within the upper limit of that stage (refer to the RTL internals). |

The testbench has no blocking wait for a handshake, so it has no internal timeout. Timeouts are determined by the runner's command limit.

### Case

| Case | Description |
| --- | --- |
| `boundaries` | Fixed 55 operations. Rotation covers combinations of the four quadrants, the exact boundaries of folding (`4000` and `c000`), one unit before and after, zero and half a revolution, and the maximum and minimum component values. Vectoring covers vectors on the axes, in the four quadrants, with magnitude zero, short vectors with undefined direction, and the maximum and minimum component values. Alternately switch modes continuously and reset while the pipeline is full. |
| `sweep-rotation` | Sweep of the `(R, 0)` rotation angle. Smoke runs every 16 (4,096 angles, starting position varies by seed); nightly runs **All 65,536 angles for 16-bit values** |
| `sweep-vectoring` | Vectorization of points on the circumference of a circle with radius R. Smoke runs every 16; nightly runs every 4 (16,384 points) |
| `random-seedN` | Both modes: full-range inputs, 15% short vectors, idle clocks between operations, mid-operation resets. Smoke: 200 operations × 1 seed; nightly: 2,000 operations × 3 seeds |
| `limit-observed` and `limit-one-less` | The two cases from the above 'checks work in units of 1' |
| `detect-mutationN` | Execute the six types of erroneous implementations below with `boundaries` inputs |

For clocks where `in_valid` is 0, provide values independent of the input. Values that must not be accepted.

### Requirements and goals

[`requirements.json`](requirements.json) lists five requirements and 27 targets. All targets are reached with fixed inputs from `boundaries` and `limit-observed` (does not rely on randomness).

| Requirement | Goals |
| --- | --- |
| `CORDIC-ROTATE` | Four quadrants, angle 0, half rotation, minimum of components, both components at maximum |
| `CORDIC-VECTOR` | Four quadrants, positive and negative x-axis, y-axis, magnitude 0, short vectors |
| `CORDIC-FOLD` | Rotation wraparound, exactly at boundaries and 1 unit inside, vectoring wraparound |
| `CORDIC-ERROR` | Outputs where the integer model and mathematical values differ (`error/inexact`), and errors that exactly reach the tolerance limit (`error/at-limit`) |
| `CORDIC-CONTROL` | Continuous acceptance, idle between operations, alternating modes, and reset while operations remain |

Only `limit-observed` reaches `error/at-limit`. The derived upper bound is not reached by the correct circuit.

## Deliberate implementation faults

| Mutation | Description | Checks that detect `boundaries` |
| --- | --- | --- |
| 1 | The final iteration does nothing | `CORDIC_DATA` |
| 2 | At the fold, invert only the sign of x. | `CORDIC_TOLERANCE` |
| 3 | The table value for the angle in iteration 3 is one unit larger for a 16-bit angle | `CORDIC_DATA` |
| 4 | Gain correction uses truncation rather than rounding | `CORDIC_DATA` |
| 5 | Vectoring is reversed | `CORDIC_TOLERANCE` |
| 6 | `out_valid` is one clock early | `CORDIC_VALID` |

Mutations 1, 3, and 4 have differences from the mathematical value within the upper bound. The tolerance check passes, and only the bit-exact check detects them. Skipping one iteration (mutation 1) is an error that reduces precision, but the contribution of the last of the 16 iterations is smaller than the margin of the derived upper bound. If judged solely by tolerance, these three pass.

Mutations 2 and 5 pass the bit-exact check if the same error is introduced into the integer model. Comparison with the mathematical value is a safeguard for cases where the model and RTL share the same error.

## Run the example

Use Python 3.12 or later and Icarus Verilog.

```sh
python3 examples/local-cordic/run.py --out artifacts/local-cordic
python3 examples/local-cordic/run.py --profile nightly --out artifacts/local-cordic-nightly
python3 examples/local-cordic/run.py --configuration w12-i12-g2 --demo-bug 3 --out artifacts/local-cordic-demo
python3 -m unittest discover -s examples/local-cordic/tests
```

`--seed` (default 17) determines the random input and the starting position of the smoke sweep. `--iterations` is the number of random operations. `--timeout` limits each command separately. The default for this example is 60 seconds because the nightly sweep runs 65,536 operations in one case. `--demo-bug 1` to `6` inject mutations into normal cases to verify that the exit code becomes 1.

JUnit covers 26 smoke cases and 30 nightly cases across 2 configurations (per configuration: 1 fixed, 2 sweep, 1/3 random, 2 limit checks, 6 mutations, 1 requirement-and-target judgment).

The output includes `vectors.txt`, `simulation.log`, `result.json`, and `wave.vcd` per case, and `manifest.json`, `coverage.json`, `summary.json`, and `junit.xml` overall. For long sweeps, the waveform records only the first 4,096 lines. The common runner copies the inputs for every case into `manifest.json`, so the nightly `manifest.json` is about 55 MB.

## Verification scope and limitations

- **Derivation of the upper bound** was developed for this example. It has not been checked against published formulas. The rotation upper bound is a conservative value obtained by summing each term in the worst direction. The derivation of `ψ_max` for vectoring relies on the argument that the wrong direction of rotation can be selected only when the magnitude of the true `y` is smaller than the truncation error. The self-test verifies that it is not broken by random inputs and sweeps along the unit circle, but this is not a proof for all inputs.
- **All numbers are angles only**. Rotation rotates `(R, 0)` at all 65,536 angles. We did not run all 2⁴⁸ combinations of `x`, `y`, and angle. Vectorization sweeping is limited to a single radius circumference.
- **Reference precision** is Python's `math` (double precision). Near the rounding boundary to integer, the reference may be off by 1. The rounding term in the upper bound includes rounding the reference to an integer. It excludes double-precision arithmetic error, which is about 10⁻¹⁰ over the value range for `w16-i16-g4`.
- **Formal methods are not used**. The match between the integer model and RTL is limited to the input range provided by simulation.
- Hyperbolic and linear modes, reuse of iterations in a sequential architecture, handshaking (ready), and saturation are not handled. `GUARD` must be 1 or greater. `ITER` has tables up to 20, but only 12 and 16 were executed.
- Verification of `CORDIC_RESIDUAL` involves the testbench reading the RTL's internal arrays (`dut.z`, `dut.valid`, `dut.m`).
- This example has not been run on Linux or with kirimasim.


## kirimasim runs

In Kirimasim latest (kirimasim `cd1bdfafc49e`) dated 2026-11-21, this example stopped at the build stage. This was because kirimasim's internal verification (SIR verifier) issued an internal error stating that it was writing outside the set of writes for `always_ff` of the iteration stage. Inside the generate loop, a process writes to an array element selected by a genvar. The problem occurred when the process contained an `if` branch whose condition is a constant false (`MUTATION == 1 && i == ITER - 1` in this example). This form is permitted by the standard, and Icarus Verilog 14.0 and Verilator 5.052 work correctly. A minimal example was created and reproduced with the latest `main`, and reported as [kirimasim #144](https://github.com/kurochan001/kirimasim/issues/144). The RTL has not been modified, so this example was the only one that failed in Kirimasim latest until #144 was fixed. On 2026-12-06, kirimasim 0.5.0 (`88ce928ca991`) still stopped with the same error. #144 was closed on 2026-12-15, and on 2026-12-26 this example passed with the release 0.7.3.

## Verification record

Executed on 2026-11-21 with macOS arm64, Python 3.13, and Icarus Verilog 14.0 development version (`ca6b8d3`).

- smoke (seeds 17, 3, 100) and nightly (seed 17) passed. JUnit reports 26/30 cases. Both configurations met all 27 goals and detected all six mutation types, for 12 detections total. Both `limit-one-less` cases failed with `CORDIC_TOLERANCE`. The longest case in nightly is approximately 7–15 seconds for a sweep of all angles (values under overlapping execution conditions).
- All 14 self-tests passed in about 40 seconds. This includes checking every rotation angle and the residual at each iteration against the Python model for both configurations.
- The RTL has zero `--lint-only --Wall` warnings from Verilator 5.052 for the two configurations and mutations 0 through 6.
- In addition to existing mutations, 11 small errors were introduced into a working copy of the RTL and subjected to smoke testing. Ten of these faults caused ordinary test cases to fail. They changed the wraparound condition, sign, or angle, reversed the rotation direction, replaced an arithmetic shift with a logical shift, increased `K` by 1, shifted a table entry by one unit, left `valid` uncleared on reset, removed angle rounding, or failed to propagate the mode through every stage. The error of increasing `K` by 1 showed no output change for fixed `boundaries` inputs, and was found by sweep and random testing. The remaining one case changed only the lower digits of the angle table values, resulting in no change to the rounded value and no difference in behavior.
