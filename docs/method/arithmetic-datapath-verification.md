# Verifying arithmetic datapaths

[日本語](arithmetic-datapath-verification.ja.md)

This guide covers arithmetic circuits such as multipliers, dividers, filters, quantizers, hash functions and CRCs. It explains how to choose a verdict method (bit-exact, tolerance-based or statistical), handle fixed-point rounding and saturation, select inputs (exhaustive, boundary, random or formal) and build an independent model. Start with [Fixed-point FIR filter](../../examples/local-dsp/README.md) and [Multicycle divider](../../examples/local-divider/README.md).

Unlike control circuits, arithmetic circuits have few states and their specifications can be expressed as mathematical formulas. Conversely, the input space is large (2^64 for two 32-bit inputs), and errors appear only for specific values. "Passing 10,000 random cases" says nothing about errors at a single boundary point.

## 1. Decide the judgment method first

Arithmetic specifications fall into three categories. Depending on which category applies, both the method for generating expected values and the pass/fail criteria change.

| Verdict | Usage scenarios | Expected result | Pass/fail criteria |
| --- | --- | --- | --- |
| Bit-exact match | The specification determines the output bit sequence for all inputs (integer arithmetic, fixed-point with specified rounding mode, CRC, hash) | A model that strictly computes the same operation as the specification using a different method | Exact match of all bits |
| Tolerance | The specification determines closeness to a mathematical function (approximate functions, CORDIC, filter characteristics with quantized coefficients) | Mathematically exact value (rational number or floating-point with sufficient precision) | Error is within the upper bound. Write the basis for the upper limit. |
| Statistics | The specification determines the properties over many trials (bit error rate, signal-to-noise ratio, random number bias). | Theoretical values and confidence intervals | Measured values fall within the interval. Determine the number of trials and seed. |

```mermaid
flowchart TD
  accTitle: How to choose the method for judging the arithmetic circuit.
  accDescr: If the specification determines the output bit sequence for all inputs, judge by bit matching. If the closeness to the mathematical function is defined, judge by tolerance and document the upper bound basis. If the properties across many trials are defined, judge by statistics and determine the number of trials and confidence interval.
  Q1{"Whether the output bit sequence is determined by the <br/> specification"} -->|Yes| B["Bit match <br/> exact integer/rational model"]
  Q1 -->|No| Q2{"Can the error in each trial<br/>be bounded?"}
  Q2 -->|Yes| T["Tolerance <br/> upper bound and its basis"]
  Q2 -->|No| S["Statistics <br/> theoretical value, confidence interval, number of trials"]
```

In the implementation, combine these three. For a filter, use two checks. First verify that the RTL matches a bit-accurate model exactly. Then verify that the model’s frequency response is within the allowed tolerance of the ideal response. Comparing the RTL directly with the ideal response using a tolerance can hide a one-bit rounding error.

### Basis for the upper limit of the tolerance

The tolerance value is not expanded to a value that passes. Derive from one of the following:

- **Specification requirements**: Precision required by the upper-level specification.
- **Analysis of the method**: The sum of the upper bound of the error derived from the approximation method (interval width and second derivative for piecewise linear, number of iterations for iterative methods) and the upper bound of the error due to quantization and rounding.
- **Measurement of all cases**: If the input is small, measure the maximum error across all inputs and verify that it is below the analytical upper bound.

[Examples of activation functions](../../examples/local-activation/README.md) places the exact function values and the tolerance width into a vector, and the testbench performs the judgment using the error upper bound. The rounding width at the time of comparison is also included in the judgment criteria.

## 2. Define the verification boundary

| Target | Verdict | Where to start in this repository |
| --- | --- | --- |
| Filter (FIR) | Bit-exact match | [Fixed-point FIR filter](../../examples/local-dsp/README.md), [C++ reference model and FIR](../../examples/local-cpp-reference/README.md) |
| Division | Bitwise match (quotient and remainder) | [Multicycle divider](../../examples/local-divider/README.md) |
| Approximation function | Tolerance | [Activation function](../../examples/local-activation/README.md) |
| Quantization | Bitwise match (rounding defined in two stages) | [Requantization](../../examples/local-requantize/README.md) |
| Floating-point-like format | Bit matching (rational number model) | [FP16 / MXFP8 / MXFP4](../../examples/local-mxfp4/README.md) |
| Multiply-accumulate array | Bit-exact match | [Systolic array](../../examples/local-systolic-array/README.md) |
| Selection and alignment | Bit matching (proof for all inputs) | [Top-K selection](../../examples/local-topk/README.md) |
| Hash | Bit matching (public vector) | [SHA-256](../../examples/local-sha256/README.md) |
| Error detection and correction code | Bit-exact match | [CRC](../../examples/local-packet-crc/README.md), [ECC](../../examples/local-ecc/README.md) |
| Control operations | Bit matching (rational number model) | [Closed-loop control](../../examples/local-motion-control/README.md) |
| Image operations | Bit-exact match | [Sobel filter](../../examples/local-image-sobel/README.md) |

Specify the input and output widths and signedness, binary-point position, rounding method, overflow behavior (saturate or wrap), widths of intermediate results, latency in cycles, and what happens if the operation is cancelled. A specification that merely states 'convert to 8 bits' without specifying rounding and saturation will lead to different interpretations between the implementation and the model.

## 3. Fixed-point rounding and saturation

Rounding methods differ for values exactly at the midpoint and for negative values.

| Method | 2.5 | −2.5 | 3.5 | Features |
| --- | --- | --- | --- | --- |
| Truncation (towards negative infinity) | 2 | −3 | 3 | Discarding only the lower bits. The average is biased negative |
| Truncation towards zero | 2 | −2 | 3 | Processing differs by sign |
| The midpoint is on the side away from zero | 3 | −3 | 4 | Add 0.5 and truncate, requiring negative correction |
| The midpoint is towards positive infinity | 3 | −2 | 4 | Just add 0.5 and truncate. Differs from the above method for negative intermediates. |
| Round the intermediate to even. | 2 | −2 | 4 | No average offset. The circuit area increases slightly. |

In verification, the following values are used as fixed test inputs.

| Input values. | Reason |
| --- | --- |
| Values that result in an exact midpoint (both positive and negative). | Differences in rounding modes only appear here |
| Values that result in exactly the maximum value, maximum value + 1, minimum value, or minimum value - 1 after rounding | Errors in the order of rounding and saturation |
| Values where intermediate calculations use the maximum width (all coefficients and all inputs are at maximum or minimum) | Intermediate overflows |
| 0, ±1, and values that differ only in sign | Errors in sign extension |
| Shift amounts of 0, 1, or the maximum value | Handling of rounding constants at shift amount 0 |

Boundary results differ depending on whether rounding is performed before saturation or saturation is performed before rounding. The specification defines the order, and the model is written in that order. In two-stage rounding ([Example of requantization](../../examples/local-requantize/README.md)), inputs that produce different results from single-rounding are included in fixed tests.

## 4. Input selection method

| Method | Available range | Guarantees obtained | Notes |
| --- | --- | --- | --- |
| Exhaustive | Input sum up to about 20–24 bits | Complete for that width | Exhaustive testing at a reduced width does not establish the property at the implementation width. Circuits dependent on width (carry chains) are examined separately |
| Boundary | At any width | Only at selected points | Select boundaries from both the specification and the model structure (interval endpoints, values that maximize carry propagation, and intermediate values) |
| Random | At any width | Probabilistic. Rare values are not reached | Uniform random stimulus can miss boundary values. Mix in a distribution that thickens the area near boundaries |
| Formal verification | Addition, comparison, selection, and shift up to wide widths. Multiplication and division up to narrow widths | Complete for that width | When comparing multipliers, the solver often does not finish within the available time. Reduce the width or split it. |
| Public vectors | Operations with a standard (hash, cryptography, CRC) | Consistency in standard interpretation | The number of vectors is small. Add intermediate boundaries (such as block boundaries) yourself. |

In practice, combine them as follows.

1. Verify the correctness of the method using full enumeration or formal verification with a reduced width.
2. Test at the actual width using directed boundary cases and random inputs biased toward the boundaries.
3. Target properties dependent on width (longest carry chain, handling of the most significant bit) with actual-width boundary tests.

[Division example](../../examples/local-divider/README.md) simulated 32-bit designs, verified 4-bit and 8-bit designs with formal verification, and recorded that proofs for 16-bit and above did not complete within the time limit. [Top-K example](../../examples/local-topk/README.md) is a circuit consisting only of comparison and selection, so proofs for all inputs complete.

## 5. Create an independent model

A model that writes the same expression in the same order as the RTL will have the same errors. Write the model using a different approach as follows.

| How to build the model | Description | Example |
| --- | --- | --- |
| Arbitrary-precision integers | Calculate the mathematical value without worrying about intermediate widths, then apply rounding and saturation at the end. Do not replicate intermediate width errors from the RTL | [FIR](../../examples/local-dsp/README.md), [Systolic array](../../examples/local-systolic-array/README.md) |
| Rational numbers (Python's `fractions`) | Handle division and intermediate values exactly. Floating-point errors are not factored into the judgment | [MXFP4](../../examples/local-mxfp4/README.md), [Closed-loop control](../../examples/local-motion-control/README.md) |
| Verification by inverse operation | Verify the result in reverse, such as quotient × divisor + remainder = dividend. Judgment can be made based on properties without a model | [Divider](../../examples/local-divider/README.md) |
| Standard library | Compare with widely used implementations such as `hashlib` and `zlib` | [SHA-256](../../examples/local-sha256/README.md) |
| Implementation in another language | C++ model. Verify the model itself using rational arithmetic. | [C++ reference model](../../examples/local-cpp-reference/README.md) |
| Properties | Outputs are sorted, outputs are a permutation of inputs, etc. | [Top-K](../../examples/local-topk/README.md) |

When using double-precision floating-point in the model, document the impact of its error on the judgment. Integer arithmetic within the range exactly representable with a 53-bit significand is fine, but rounding intermediate values to floating-point in bit-exact comparison causes the model to err.

Inspect the model itself. Introduce intentional errors (such as coefficient errors) into the model and verify that they are detected by comparison with the RTL. Classify this separately from RTL mutations.

## 6. Separate the time perspective

The arithmetic circuit also has a control part. Check the correctness of values separately.

| Aspect | Example requirement | How to verify |
| --- | --- | --- |
| Latency | The result is output after the specified number of cycles from acceptance. | Cross-checking the timing of acceptance and completion. |
| Backpressure | While waiting for the output, hold the result. Stop the input | Configuration with wait |
| Cancellation | No old result after an in-progress cancellation | Cancellation during a multi-cycle operation and immediate restart |
| Reset | Clear internal state (e.g., filter history) on an in-progress reset | First output after reset |
| Consecutive inputs | No influence of previous input on the next result | Consistency of results between consecutive inputs and inputs with gaps |
| Time independent of data | Number of processing cycles does not vary depending on the value (if required) | [Prove constant-time behavior](../../examples/local-constant-time/README.md) |

## 7. Assess fault detection

| Mutation | Inputs required for detection |
| --- | --- |
| Do not add rounding constants (results in truncation) | Values with a fractional part of 0.5 or greater |
| Omit negative value rounding correction | Negative, exactly intermediate values |
| Shift the saturation boundary by 1 | A value that results in exactly maximum value + 1 after rounding |
| Use wraparound for saturation | Overflowing values |
| Reduce the intermediate width by 1 bit | A value that maximizes the intermediate calculation |
| Misidentifying a coefficient by one | An input (impulse) where only that coefficient is effective |
| Drop sign extension | Negative inputs |
| Reduce iterations by one | Values where the least significant bit is effective |

In tolerance checks, inject a mutation where the error slightly exceeds the upper limit. If the upper limit is set too wide, this mutation passes. For example, shift the interval by one or change the table value by 1 LSB.

## 8. Related runnable examples

| Item | Runnable example | Checks and inputs |
| --- | --- | --- |
| FIR sign, rounding, and saturation | [Fixed-point FIR filter](../../examples/local-dsp/README.md) | Bit-exact match. Boundaries and randomness |
| Cross-checking with the C++ model | [C++ reference model](../../examples/local-cpp-reference/README.md) | Bit-exact match. The model is cross-checked using rational arithmetic |
| Division | [Multicycle divider](../../examples/local-divider/README.md) | Bit-exact match. 32-bit is simulated; 4-bit and 8-bit are formal |
| Approximation function | [Activation function](../../examples/local-activation/README.md) | Tolerance. With an upper limit |
| Two-stage rounding | [Requantization](../../examples/local-requantize/README.md) | Bit-exact match. Intermediate values |
| Small floating-point formats | [FP16 / MXFP8 / MXFP4](../../examples/local-mxfp4/README.md) | Bit-exact match. Rational-number model All 65,536 element pairs in nightly |
| IEEE 754 adder | [Floating-point adder](../../examples/local-fp-adder/README.md) | Bit-exact match. 8-bit format: all values; 8- and 10-bit formats: all inputs with formal proof; binary32: rational-number model with boundary values and random |
| Pipelining of multiply-accumulate | [Systolic array](../../examples/local-systolic-array/README.md) | Bit-exact match. Cycle-level |
| Selection | [Top-K](../../examples/local-topk/README.md) | Formal verification of all inputs |
| Hash | [SHA-256](../../examples/local-sha256/README.md) | Bit-exact match. `hashlib` and public vectors |
| CRC | [CRC](../../examples/local-packet-crc/README.md), [End-to-end communication protection](../../examples/local-e2e-guard/README.md) | Bit-exact match. Known values |
| ECC | [ECC](../../examples/local-ecc/README.md) | Bit-exact match. Exhaustive 1-bit and 2-bit errors |
| PI control | [Closed-loop control](../../examples/local-motion-control/README.md) | Bit-exact match. Rational number model |
| Image filtering | [Sobel filter](../../examples/local-image-sobel/README.md), [Line buffer](../../examples/local-conv-window/README.md) | Bit-exact match. Edges and corners |
| Comparison with analog | [RC circuits and SPICE](../../examples/local-spice-cosim/README.md), [ADC conversion](../../examples/local-adc-conversion/README.md) | Tolerance (voltage), quantization |

In open-source projects, [CVFPU reference example](../../examples/reference-cvfpu-uvm/README.md) (floating-point) and [NVDLA reference example](../../examples/reference-nvdla/README.md) (comparison of operation traces) are entry points.

### Items without examples

| Item | Verdict | State |
| --- | --- | --- |
| IEEE 754 multiplication | Bit-exact match. Full enumeration of small formats and formal methods; binary32 uses a rational number model | Not started. The adder has [Runnable example](../../examples/local-fp-adder/README.md). |
| CORDIC | Tolerance. Upper bound of error per iteration, full enumeration of 16-bit angles | [Runnable example available](../../examples/local-cordic/README.md). Judged separately from bit-wise agreement with the integer model |
| CIC decimator | Bit-exact match. Bit growth, folding of intermediate stages | [Runnable example available](../../examples/local-cic-decimator/README.md). Configuration to truncate intermediate stages is not yet started |
| IIR (biquad) | Bit matching and two-stage tolerance of frequency characteristics | [Runnable example available](../../examples/local-iir-biquad/README.md). Direct form I only |
| Error correction and bit error rate | Statistics. Theoretical values and confidence intervals, and how to determine the number of trials | [Runnable example available](../../examples/local-fec-ber/README.md). First example of a statistical judgment. The communication channel is binary symmetric only. |
| FFT | Tolerance | [Runnable example available](../../examples/local-fft/README.md). Three stages: bit match, tolerance with derived upper bound, and verification of the sum of squares. Sequential type, 16-point and 64-point only. |
| Delta-sigma modulator | Statistics (lower bound of signal-to-noise ratio). | [Runnable example available](../../examples/local-sigma-delta/README.md). CIC output is a bit match; SNR has upper and lower bounds from the predicted and recorded envelope. First-order and second-order 1-bit only. |
| AES | Bit-exact match. Public vectors | [Runnable example available](../../examples/local-aes/README.md). Independent model that derives the S-box from inverses, and the example from FIPS 197. |

## 9. Additional checks for a production implementation

| Additional checks | Description |
| --- | --- |
| Precision in the system | Impact of arithmetic circuit errors on system performance (image quality, recognition rate, control stability, error rate). Evaluation with actual data |
| Correspondence with the higher-level model | Evaluation of the difference between the model used for algorithm study (floating-point) and the bit-level model |
| Configuration matrix | Regression for each parameter such as width, coefficient, number of stages, and rounding method |
| Post-synthesis | Equivalence after arithmetic unit optimizations (changing multiplier configuration, retiming). Arithmetic units are difficult to verify for equivalence and may require dedicated methods. |
| Timing | Longest carry path and multicycle path constraints ([Gate-level and timing verification](gate-level-and-timing-verification.md)) |
| Compliance with the standard. | Verification by standard tests, such as floating-point (IEEE 754) and cryptography (public test vectors). |

## 10. Primary sources

- IEEE Std 754 (floating-point arithmetic): rounding modes, exceptions, and definitions of special values. The text of the standard is not reproduced here.
- [Berkeley TestFloat](http://www.jhauser.us/arithmetic/TestFloat.html): A publicly available test-vector generator for floating-point implementations. Not used in this repository.
- [FIPS 180-4](https://csrc.nist.gov/pubs/fips/180-4/upd1/final): SHA-2 definition and examples. [CRC RevEng catalog](https://reveng.sourceforge.io/crc-catalogue/all.htm): CRC parameters and known values.
- [Python `fractions`](https://docs.python.org/3/library/fractions.html): Standard library used for rational number modeling.
- [Yosys documentation](https://yosyshq.readthedocs.io/projects/yosys/en/latest/) and [SBY documentation](https://yosyshq.readthedocs.io/projects/sby/en/latest/): Formal execution environment.
- [Formal verification](formal-verification.md), [Verification using a C++ reference model](cpp-reference-verification.md): Relevant procedure documents in this repository.
