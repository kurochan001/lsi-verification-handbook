# Verifying a floating-point adder with a rational model, exhaustive tests, and formal checks

[日本語](README.ja.md)

A floating-point adder can produce correct results for most inputs yet fail at rounding midpoints, carry boundaries, subnormals, or signed zero. Uniform random inputs rarely hit these boundaries. This example implements IEEE 754 binary addition and subtraction in a single RTL design and verifies it in three ways.

1. For a small 8-bit format, simulate **Exhaustive** across all operand pairs, rounding modes, and both addition and subtraction.
2. For the same small format, use **Formal verification** to prove equivalence to a reference circuit based on a different approach.
3. Check binary32 using all combinations of boundary values, plus random inputs biased toward the boundaries.

The expected values are rational-number models written in Python using the `fractions` module. See [Arithmetic datapath verification guide](../../docs/method/arithmetic-datapath-verification.md) for when to use each checking method and [Processor verification workflow](../../docs/method/processor-verification.md) for how the datapath fits into a processor.

## Relationship between the three checks and expected values

```mermaid
flowchart LR
  accTitle: Three checks for the floating-point adder
  accDescr: The rational-number model converts operands to rational numbers, computes the exact sum, and rounds once according to the format and rounding mode. This model generates expected values for simulation of all values in small formats, as well as boundary values and random cases for binary32. In formal verification, prove that the RTL matches a reference circuit that rounds the exact integer sum once, for all inputs in small formats.
  M["Rational-number model (model.py)<br/>Rounds the exact sum once"] --> E["All values in small formats<br/>65,536 combinations × 5 modes × 2 operations"]
  M --> B["binary32<br/>All boundary-value combinations and random cases"]
  R["fp_adder.sv<br/>Align, add or subtract, normalize, and round"] --> E
  R --> B
  R --> F["Formal verification<br/>Check agreement with the reference circuit for all inputs"]
  S["Reference circuit (fp_adder_formal.sv)<br/>Round the exact integer sum just once"] --> F
```

## Specification (contract)

[`fp_adder.sv`](rtl/fp_adder.sv) is a combinational circuit. Parameters set the exponent width to `EXP` bits and the fraction width to `FRAC` bits. `EXP=8` and `FRAC=23` for binary32.

| Signal | Direction | Description |
| --- | --- | --- |
| `sub` | Input | 0 for `a + b`, 1 for `a - b` |
| `rm` | Input | Rounding mode (table below) |
| `a` and `b` | Input | Operands. From most significant to least significant: one sign bit, exponent field, fraction field |
| `result` | Output | Result. Same format. |
| `flags` | Output | Exception flags. From the most significant bit: `NV` (invalid), `DZ`, `OF` (overflow), `UF` (underflow), `NX` (inexact). |

The rounding-mode encodings and bit order of `flags` follow `frm` and `fflags` in the RISC-V F extension.

| `rm` | Name | Rounding method. |
| --- | --- | --- |
| 0 | RNE | Round to nearest value. If midway, round to the side with an even least significant bit of the significand. |
| 1 | RTZ | Round toward zero. |
| 2 | RDN | Round toward negative infinity. |
| 3 | RUP | Round toward positive infinity. |
| 4 | RMM | Round to nearest value. If midway, round toward the side with the larger absolute value. |
| 5〜7 | － | Out of contract. The testbench does not drive this case, and the formal assumptions exclude it. |

The points left to implementation choice by the standard and the choices made in this tutorial are as follows.

| Item | Choices made in this tutorial |
| --- | --- |
| NaN results | The result is always a canonical quiet NaN with a zero sign bit, all exponent bits set, and only the highest fraction bit set. The input NaN sign and payload are discarded. |
| Distinction between quiet NaN and signaling NaN | A NaN is quiet when the highest fraction bit is 1 and signaling when it is 0. |
| invalid | When either input is a signaling NaN, or when adding infinities with different signs. A quiet NaN alone does not raise the invalid flag. |
| Sign of zero | When the exact sum is 0 and the signs of the two operands differ, the result is +0, except for RDN, which yields −0. When the signs are the same (including zero operands), the result takes that sign. |
| overflow | When the rounded result exceeds the maximum finite value. Set `OF` and `NX`; the result is determined by the rounding mode and sign. For RNE and RMM, the result is infinity; for RTZ, the maximum finite value; for RDN, the maximum finite value if positive and −∞ if negative; for RUP, +∞ if positive and the negative finite value with the largest magnitude if negative. |
| underflow | When the rounded result is both tiny and inexact (tininess is determined after rounding). However, this does not occur in addition (see below). |
| Exception trapping | None. Only raises flags; does not accumulate. |

**Underflow does not occur in addition.** Both numbers in a pair of operands of the same format are integer multiples of its smallest subnormal. Since the sum is also an integer multiple, any sum that falls within the subnormal range can be represented exactly. For this reason, the RTL keeps `UF` always at 0. The rational-number model defines rounding as specified for any rational number, and also computes `UF`. Self-tests verify that the model's `UF` never occurs in the full enumeration of small formats. Addition never raises `DZ` either.

## Circuit

1. The two operands are divided into the larger absolute value side `x` and the smaller absolute value side `y`. For subnormals, set the exponent to the same value as the minimum normalized number and set the hidden bit to 0.
2. Right-shift the significand of `y` by the difference in exponents. Append three bits—guard, round, and sticky—to the bottom of the significand, and combine all shifted-out bits into sticky.
3. If the signs are the same, add; if they differ, subtract.
4. If there is a carry-out, right-shift by 1 bit; if leading bits are all 0, left-shift to normalize. Left normalization stops when the exponent reaches its minimum (when the result becomes subnormal).
5. Determine whether to add 1 according to the rounding mode, based on the guard bit and bits below it. If the addition result overflows the significand, increment the exponent by one.
6. If the exponent reaches its upper limit, it is an overflow. NaN, infinity, and exact zero are handled separately.

## Independent expected value: rational-number model

[`model.py`](model.py) does not use RTL steps (alignment, guard bit, normalization).

1. Convert finite operands to `Fraction`.
2. Compute the sum exactly as `Fraction`.
3. Determine the two representable values surrounding the sum directly from the exponent, and round according to the mode based on the comparison between the remainder and 1/2.

Determine the signs of infinity, NaN, and exact zero via branching from the specification table. The model itself verifies the following methods.

- Cross-check binary32 RNE against the host's single-precision conversion using Python `struct` (using only pairs where the double-precision sum is exact to avoid double rounding).
- Verify commutativity of addition in small formats, consistency between `a - b` and `a + (-b)`, the sign of `x - x`, and that the result does not decrease when `b` is increased.
- Fix the manually computed results and flags (mode-specific results for midpoint, carry, overflow, NaN, and zero sign) as fixed tests.

## What to verify

### Exhaustive enumeration of small formats

The `small` configuration is 8 bits: 1 sign bit, 4 exponent bits, and 3 mantissa bits. Both smoke and nightly run **All 655,360 cases**, covering 65,536 operand pairs, five rounding modes, and two operations. Cases are divided into one case per mode and operation (e.g., `exhaustive-rne-add`, totaling 10 cases). Cross-check all result bits and all flags.

### binary32

Exhaustive testing is not possible with the `binary32` configuration, so perform the following two:

- **All combinations of boundary values** (`boundaries`): Run every pair of the 62 boundary values in all five rounding modes and both operations (38,440 combinations). The boundary values include ±0, the smallest and largest subnormals, the smallest normal, values around 1.0, 1.5, half an ulp at 1.0 and its neighbors for rounding ties, exponent differences around the significand width, values around the largest finite value, ±∞, two quiet NaNs with different payloads, and two signaling NaNs with opposite signs.
- **Random** (`random-seed<n>`): one line contains 32 operations. Choose the other operand near the negation of the first (to exercise severe cancellation), with an exponent difference just below or above the significand width, at boundary values, or from a uniform random distribution. Smoke is 100 lines × 1 seed; nightly is 1000 lines × 3 seeds.

The small format also runs randomized tests and 60 boundary values constructed by the same method.

### Goals

[Requirements catalog](requirements.json) lists 6 requirements and 25 targets. Goals are based on stimulus types, and the rational number model determines per operation (whether it was a midpoint, whether rounding caused a carry, etc.). The testbench counts a goal when all comparisons for that line pass. In both configurations, all 25 targets are reached using only the full combination of boundary values.

| Requirement | Goals |
| --- | --- |
| Operand types | Zero, subnormal, infinity, quiet NaN, signaling NaN |
| Result types | +0, −0, subnormal results, overflow to infinity or to the largest finite value, and invalid addition of opposite infinities |
| Rounding | Exact, midpoint, round toward larger absolute value, round toward smaller absolute value, rounding carry into exponent |
| Alignment | Large cancellation, or an exponent difference large enough that the entire smaller operand contributes only to the sticky bit |
| Operations and modes | Addition, subtraction, and five modes |

### Formal verification

The reference circuit for [`fp_adder_formal.sv`](fp_adder_formal.sv) has a different structure from the RTL. Convert finite operands to integers with the smallest subnormal as 1, add or subtract exactly, keep the wide integer, truncate at the position of the leading 1, and round only once. There is no alignment shift, guard, round, sticky, or normalization.

[`formal.py`](formal.py) proves that the results and flags match the reference circuit for all operands, two operations, and five modes. Because it is a combinational circuit, a one-step check serves as a proof for all inputs.

| Configuration | Formal | Proof time (local) |
| --- | --- | --- |
| `e4f3` | 8-bit (4-bit exponent, 3-bit mantissa). Same as `small` in simulation | Approximately 37 seconds |
| `e5f4` | 10-bit (5-bit exponent, 4-bit mantissa) | Approximately 150–180 seconds (including values when running concurrently with other processes) |

Proofs for wider formats have not been attempted. Proofs for binary16 and binary32 have not been performed using this method (a single SMT query).

### Intentional errors

| ID | Fault | Simulation detection | Assertions that produce counterexamples in formal verification |
| --- | --- | --- | --- |
| 1 | Do not insert bits shifted out by rounding into sticky | `FP_FLAGS` | `ap_flags` |
| 2 | Round the RNE midpoint always toward the side with the larger absolute value | `FP_VALUE` | `ap_result` |
| 3 | Do not set the exponent of subnormal results to 0 | `FP_VALUE` | `ap_result` |
| 4 | Do not increment the exponent due to rounding carry | `FP_VALUE` | `ap_result` |
| 5 | Set the sign of exact zero to +0 even under RDN | `FP_VALUE` | `ap_result` |
| 6 | Make the overflow result infinity in all modes | `FP_VALUE` | `ap_result` |
| 7 | Determine inexact based solely on the guard bit | `FP_FLAGS` | `ap_flags` |

Mutation 1 also corrupts the value Since the first discrepancy at the boundary value is the flag, the label is `FP_FLAGS` The self-test verifies that removing the flag check is detected by `FP_VALUE` The formal mutation task executes while leaving only the intended assertions, so counterexamples of other assertions are not counted as detections

The testbench also includes `FP_X` to observe X in the output The self-test verifies that `FP_VALUE`, `FP_FLAGS`, and `FP_X` each function correctly by rewriting the expected values and RTL

## Run the example

Simulation runs only with Icarus Verilog. Formal verification requires the pinned versions of Yosys, SBY, and Z3 listed in [Shared formal verification procedure](../local-formal-common/README.md).

```sh
python3 examples/local-fp-adder/run.py --out artifacts/fp-adder
python3 examples/local-fp-adder/run.py --profile nightly --out artifacts/fp-adder-nightly
python3 examples/local-fp-adder/run.py --configuration binary32 --seed 42 --iterations 500 --out artifacts/fp-adder-seed42

. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-fp-adder/formal.py --out artifacts/fp-adder-formal
python3 -m unittest discover -s examples/local-fp-adder/tests -v
```

`run.py` uses [Shared procedure](../local-common/README.md). `--iterations` sets the number of random rows per seed (32 operations per row). It does not reduce the exhaustive or boundary-value tests. `--demo-bug 1..7` injects a mutation into the normal verification run as well, to check that it exits with code 1.

## Evidence

`run.py` saves the common workflow’s evidence: `manifest.json`, `builds.json`, per-case `vectors.txt`, `simulation.log`, `wave.vcd` and `result.json`, plus `coverage.json`, `summary.json`, and `junit.xml`.

- Each vector row contains the operation, mode, `a`, count, list of `b` values, expected results and flags, and target word. Up to 256 operand `b` values are combined in one line.
- From the DUT outputs, the testbench counts additions, subtractions, `NV`, and `NX` and reports those counts in `COUNT`. The runner compares them with the model’s counts.
- The waveform records only the ports. Recording internal signals would make the waveform files large in the exhaustive cases.

`formal.py` leaves formal procedure evidence (SBY logs per task, list of loaded assertions, counterexample and reachability waveforms, `summary.json`, `junit.xml`).

| | smoke | nightly |
| --- | --- | --- |
| `run.py`'s JUnit | 30 items | 34 items |
| Number of operations compared (normal cases) | 736,200 | 921,800 |
| `formal.py`'s JUnit | 18 items (indistinguishable) | Same |

## Scope and exclusions

On 2026-11-21, 2 configurations of 30 smoke tests, 34 nightly tests, all 655,360 combinations of small formats, detection of 7 mutations, 2 configurations of 18 formal tests, and 15 self-tests succeeded with Python 3.14 on macOS arm64, Icarus Verilog 14.0 development version, Verilator 5.052 (lint), YoWASP version Yosys 0.70 and SBY, and Z3 4.15.3. This example has not been run on Linux or with kirimasim.

The following items are outside the scope of this exercise.

- Multiplication, division, square root, fused multiply-add (FMA), conversion to/from integers or other formats, and comparison are not handled.
- binary64, binary16, and decimal formats are not executed. RTL width can be changed via parameters, but only 8-bit, 10-bit (formal only), and binary32 were verified.
- For binary32, the tests cover every combination of the selected boundary values, plus random inputs. Not all inputs are checked, and no formal proofs are provided.
- Cross-checking with public test vectors (such as Berkeley TestFloat) has not been performed. TestFloat has not been obtained, and license conditions have not been verified in this work. When using, verify the fixed version and the distributor's license notice.
- It does not handle exception traps, flag accumulation, rounding mode registers, or NaN payload propagation.
- It is a combinational circuit. It does not handle pipelining, backpressure, operating frequency, or area.
- It is not a certification of compliance with IEEE 754 or RISC-V.

## Primary sources

- IEEE Std 754-2019: binary interchange format encodings (3.4), rounding-direction attributes (4.3), addition and subtraction (5.4.1), operations involving infinity (6.1), NaN handling (6.2), the sign bit (6.3), and invalid operation, overflow, underflow, and inexact exceptions (7.2 and 7.4–7.6). The main text is not copied.
- The F-extension chapter of [The RISC-V Instruction Set Manual, Volume I](https://docs.riscv.org/reference/isa/) covers rounding-mode and exception-flag encodings, the canonical NaN, and detection of tininess after rounding.
- [Berkeley TestFloat](http://www.jhauser.us/arithmetic/TestFloat.html): Public programs for testing floating-point implementations. Mentioned by name only; not used in this material.
- [Python `fractions`](https://docs.python.org/3/library/fractions.html): Standard library used for the rational-number model.
