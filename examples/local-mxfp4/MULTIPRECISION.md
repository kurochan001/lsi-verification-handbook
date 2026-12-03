# FP16, MXFP8 and MXFP4 GEMM and quantization

[日本語](MULTIPRECISION.ja.md)

This example implements a three-mode block dot product, GEMM and conversion from FP32, based on proposal A in the upstream project's Appendix B (a private draft). MXFP8 uses E4M3. E5M2, BF16 and sharing a multiplier by partitioning its bits are possible extensions. The original MXFP4 circuit is in [upstream/](upstream/), and the extended RTL is in [rtl/](rtl/).

## Circuit and data layout

```mermaid
flowchart LR
  I["136 bits each for A and B"] --> M{"Mode captured at start"}
  M --> H["FP16. 8 exact products and a three-level FP32 adder tree"]
  M --> E["MXFP8. 16 elements per beat, 2 beats, exact 42-bit sum of products, FP32 rounding"]
  M --> F["MXFP4. 32 elements, exact integer sum of products, extended exponent"]
  H --> A["Shared FP32 adder and accumulator"]
  E --> A
  F --> A
  A --> O["FP32 result held at output"]
```

Each operand supplies 136 bits per beat. The elements occupy `[127:0]` and the header occupies `[135:128]`. Element 0 is at the least significant end.

| Mode | Format | Elements per beat | Beats per 32 elements | Header | Block dot product stages |
| --- | --- | --- | --- | --- | --- |
| `00` | FP16 (IEEE binary16) | 8 | 4 | `0x00` | 8 |
| `01` | MXFP8 (E4M3) | 16 | 2 | Same E8M0 scale on both beats | 8 |
| `10` | MXFP4 (E2M1) | 32 | 1 | E8M0 scale | 6 |
| `11` | Reserved | — | — | — | Reject input and signal an error |

`mp_pkg.sv` implements format conversion and rounding. `mp_add.sv` provides the shared arithmetic using the existing FP32 adder. `mp_bdp.sv` implements the three-mode dot product, `mp_encoder.sv` converts 32 FP32 inputs, and `mp_gemm.sv` implements the matrix buffers and processing-element (PE) array.

The number of multiply-accumulates performed per accepted beat is in the ratio 1:2:4 for FP16, MXFP8 and MXFP4. A complete GEMM also needs LOAD and DRAIN time. This count does not establish a measured speed, area or power ratio. Synthesis and static timing analysis are outside the checks described here.

## Numerical conventions and rounding points

All rounding uses round to nearest, ties to even (RNE). FP32 addition treats denormal inputs as zero (DAZ) and flushes denormal results to zero (FTZ). Overflow produces signed infinity, and NaN is `0x7fc00000`. FP16 and E4M3 subnormal input elements are expanded exactly.

- **MXFP4.** Accumulate 32 products exactly as integers and convert the sum to a term with a 24-bit significand and an extended exponent. Add the term to the FP32 accumulator, then round and check the range. This preserves the original circuit's bit patterns and six-stage latency.
- **MXFP8.** Expand each element as `M × 2^(E−3)` and sum 32 terms of the form `M_a × M_b << (E_a+E_b+12)` in a signed 42-bit accumulator. The least significant bit has weight `2^-18`, and the combined scale is `sa+sb−272`. **Round and check the range once when converting the block result to FP32. Round again when adding that value to the accumulator.** This can produce a different result from rounding the exact sum only once at the end.
- **FP16.** Every finite product is exactly representable in FP32, including the product of two smallest subnormals. Start by pairing adjacent lanes, then reduce the eight products through a balanced `8→4→2→1` adder tree. Round to FP32 at each level. Add the result to the accumulator and round again for each beat. Sequential accumulation starting at lane 0 can give a different result.

An E4M3 NaN element or an E8M0 scale of `0xff` makes the dot product NaN. In FP16, NaN inputs and `Inf×0` produce NaN. The arithmetic handles the sign of infinity and cancellation during addition. Exact cancellation produces `+0`, and adding two `-0` values produces `-0`.

Conversion from FP32 follows these rules.

| Output | Scale and conversion |
| --- | --- |
| MXFP4 | Use the scale and RNE rules from the existing Algorithm 1. If a block contains NaN or infinity, emit scale=`0xff` and zero for every element. |
| MXFP8 | Use `max(amax_exp−8, 0)` as the scale and round to E4M3 with RNE. Saturate at the largest finite magnitude, 448. If the block contains NaN or infinity, emit scale=`0xff` and zero for every element. |
| FP16 | Convert each element with RNE, including subnormal results. Overflow produces infinity, and NaN becomes `0x7e00`. The header is zero on every beat. |

`amax_exp` is the biased FP32 exponent of the value of largest magnitude. For conversion to MX formats, FP32 inputs use DAZ. Rounding in the E4M3 subnormal region uses a fixed step of `2^-9`. At the lowest midpoint, a relative magnitude of exactly `2^-10` rounds to zero. Just above it, the value rounds to the smallest subnormal. This corrects the draft's statement that all values with relative exponent −10 round to zero. At the maximum exponent, clamp the magnitude to 448 if rounding the significand would produce the NaN code.

## Input, output and control

`mp_bdp` accepts an input on `in_valid && in_ready`. Mark the start of a calculation sequence with `first` and the end with `last`. The block captures the mode at the start and permits gaps between input beats. Send all 32 MXFP8 elements in exactly two beats, with `last` on the second.

Input beats can arrive on consecutive cycles within a sequence. The block processes one sequence and waits for its result to be consumed before accepting the next. After accepting the final input, it drives `in_ready=0` and holds the output until `out_valid && out_ready`. An output stall also stalls the pipeline. With no input gaps or output stalls, count the rising edge that accepts the final input as stage 1. The block asserts `out_valid` immediately after the stage 6 rising edge for MXFP4 or the stage 8 rising edge for FP16 and MXFP8.

MXFP8 captures the scale from the **first accepted beat**. Even if there is a gap, it compares the second beat's scale with the stored value. A mismatch asserts `err_scale_mismatch`, and the calculation uses the scale from the first beat. An assertion that uses `$past` to look back just one cycle cannot check this contract. A scale mismatch alone does not turn the result into NaN.

A mode change within a sequence or a nonzero FP16 header asserts `err_protocol`. The computation uses the captured mode and ignores the FP16 header. Diagnostic flags persist after the sequence ends. They clear at the start of the next valid sequence or on reset. Reserved mode is rejected. An invalid `first/last` sequence violates the interface contract. Output generation and automatic recovery are unspecified in that case. Use reset to recover. SVA checks output stability, retention of the captured mode and the diagnostic for each violation.

`mp_encoder` accepts 32 FP32 elements at once and emits 1, 2 or 4 beats according to the captured mode. The first beat becomes valid immediately after the accepting rising edge. The encoder holds `out_mode` and `out_last` along with the data and accepts no new input while producing output. The tests compare its conversion results with the existing `quant_encoder`. This interface has its own latency, independent of the old five-stage encoder.

## GEMM

The defaults for `mp_gemm` are `ROWS=4, COLS=4, KBLK=4`, with dot product length `32×KBLK`. Each of `ROWS, COLS, KBLK` must be at least 1. A single block is supported. Each PE receives one row of A and one column of B.

Write A and B in IDLE. Select A with `wr_sel=0` and B with `1`. The address is `row_or_column_index × BEATS + beat_index`. For one calculation, `BEATS` is `4×KBLK` for FP16, `2×KBLK` for MXFP8 and `KBLK` for MXFP4. The buffer reserves the maximum of `4×KBLK` beats. Write every address required for the selected mode before asserting `start`. Out-of-range writes, writes while busy and restart requests while busy are ignored.

`start` captures the mode. Count the rising edge that accepts the start request as cycle 1. The block asserts `done` in cycle `1+BEATS+LAT`, where `LAT` is 6 for MXFP4 and 8 for the other modes. The result `c_o` is latched at the end of the done cycle. **Read it in the following cycle or later.** Until then, the previous result remains visible. A start in reserved mode returns `done` and `error` without performing the calculation. At completion, `error` also aggregates the PE diagnostics.

Reset cancels an in-flight calculation and initializes the outputs and control state. The A/B buffer contents survive reset, so the same inputs can be reused to restart an interrupted operation. Every address read from the buffers must have been initialized.

## Verification scope and commands

The independent [rational-number model](reference_mp.py) generates expected values. The [SystemVerilog testbenches](tb/) compare bit patterns, accepted input counts, output counts and output timing. The model implements the balanced adder tree and per-beat accumulation for FP16 and both rounding points for MXFP8. In FP4 mode, it also compares results and cycle timing directly with the original block dot product and GEMM, and compares converted values with the original encoder.

| Appendix B requirement | Main checks |
| --- | --- |
| X0, P1 | Direct FP4 comparison, element placement in all three modes and every encoder output beat |
| M1 | Mid-sequence mode changes, scale mismatch across a gap, FP16 headers, output stalls and reset |
| Q1, Q2 | All 256 E4M3 codes, direct comparison of the 42-bit sum of products and all 256×256 element pairs in nightly runs |
| Q3–Q5 | Guard, round and sticky bits and ties, extreme scales, two-stage rounding, NaN, subnormals and random cases |
| H1–H4 | Exact FP16 products, differences between balanced and sequential sums, special values, boundaries and random cases |
| Encoder | Midpoints and both sides of each midpoint between adjacent finite E4M3 values, with both signs. FP16 rounding boundaries. Nightly runs convert all 65,536 FP16 codes via FP32 and check the 31,743 adjacent finite pairs at and on either side of each midpoint, with both signs. |
| GEMM | 4×4 with KBLK=4, 4×4 with KBLK=1, and 2×3 with KBLK=3. Check every output, completion cycle, restart, out-of-range writes and output retention after a rejected start. |

For FP16 midpoint checks, derive the expected value directly from the adjacent codes and the parity of the retained significand. The conversion model is independent of that calculation. Smoke runs cover carry into the next exponent for each exponent and the subnormal/normal boundary. Nightly runs cover all 31,743 pairs. The overflow boundary is checked separately. For GEMM, the runner reconciles the planned comparison count as well as the result count. The comparisons cover retention before completion, the final value, a rejected start and cancellation on reset. The dot-product and encoder runners also check the expected number of cycles during which the output was held under stall. Passing therefore requires that output stalls actually occurred.

For the all-code FP16 conversions, NaNs map to the specified canonical NaN. The tested set covers neither all FP32 inputs nor all pairs of FP16 elements. The mapping in [requirements.json](requirements.json) records requirement coverage. Native covergroup and RTL code coverage are separate metrics. The upstream UVM environment has not been extended with these three modes.

```sh
# Original MXFP4 and extension together, with 26 verdicts
python3 examples/local-mxfp4/run.py
python3 examples/local-mxfp4/run.py --profile nightly

# Extension only (8 checks) or original core only (19 checks)
python3 examples/local-mxfp4/run.py --stage multiprecision
python3 examples/local-mxfp4/run.py --stage core

# Rational-number model and verdict logic, 19 tests
python3 -m unittest discover -s examples/local-mxfp4/tests -v
```

See the [README](README.md) for required tools and evidence files. Control runs supply an incorrect expected value and must fail at the normal comparison point. Build failures and timeouts cannot earn detection credit.
