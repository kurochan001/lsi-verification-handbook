# Comparing rational-ratio image scaling with an exact rational model

[日本語](README.ja.md)

This is a teaching circuit that scales images down and up by rational ratios such as 3/4 or 5/3. Interpolation is limited to **Nearest neighbor (center-aligned)**. Bilinear interpolation causes expected values to vary depending on how weights are rounded, mixing bit-exact comparison with tolerance-based comparison. With nearest neighbor, it is uniquely determined which source pixel each output pixel comes from, allowing judgment by bit-exact comparison.

Errors are likely to occur when the center of an output pixel falls exactly on a boundary of a source pixel, at positions that repeat or skip depending on the ratio, at the right and bottom edges, when the frame size changes, and when output is stalled. This example places each case into a fixed scenario and compares it with an exact model written in Python's `fractions.Fraction`, one pixel at a time.

As in the other image examples ([Sobel IP](../local-image-sobel/README.md) and [Convolution window](../local-conv-window/README.md)), the interfaces carry streams of 8-bit pixels. Inputs use `in_valid`, `in_pixel`, and `in_ready`. Outputs use `out_valid`, `out_pixel`, `out_last`, and `out_ready`.

## Specification

[`image_scaler.sv`](rtl/image_scaler.sv) converts the source image of `in_w` × `in_h` to `out_w` × `out_h`. The output pixel (x, y) takes the following source pixel.

```text
column = floor((x + 1/2) × in_w ÷ out_w)      row = floor((y + 1/2) × in_h ÷ out_h)
```

This means mapping the center of the output pixel (x + 1/2) to the coordinates of the source image and selecting the source pixel containing that point. When the center falls exactly on a boundary, take the pixel to the right (below).

The circuit does not perform division. Compare two integers for each column.

| Value | Meaning |
| --- | --- |
| `ax` ＝ (2x＋1)×`in_w` | The position of the output center (in units multiplied by 2 × `out_w`) |
| `bx` ＝ 2×`out_w`×(p＋1) | The position of the right end of the original column p (in the same units) |

If `ax < bx`, output x takes column p and adds 2×`in_w` to `ax`. Otherwise, advance p by one and add 2×`out_w` to `bx`. Integer dimensions prevent accumulated phase drift. After every `out_w`÷g output samples, the phase returns exactly to its initial value, where g is the greatest common divisor of the two sizes. Compare `ay` and `by` for rows using the same rule.

The flow of the stream is as follows.

1. During standby, capture `cfg_in_w`, `cfg_in_h`, `cfg_out_w`, and `cfg_out_h` when the first pixel of the frame is received, and hold them until the end of the frame. Ignore any changes in input that occur midway.
2. Receive one row of the source image into the row buffer (during which `in_ready` is 1).
3. Output all output rows generated from that row (during which `in_ready` is 0). In downscaling, there are source rows that do not produce an output row.
4. Proceed to the next source row. Upon finishing the last source row, return to the idle state.

When the size is 0 or exceeds the upper limit (`MAX_W`, `MAX_H`), set `cfg_error` to 1 and `in_ready` to 0 during idle, and do not receive pixels. `out_last` applies only to the last output pixel of the frame.

| Configuration | Upper limit | Number of rows in the fixed scenario | Frames and output pixels in the fixed scenarios |
| --- | --- | --- | --- |
| `max12` | 12×12 | 509 | 10 frames, 173 pixels |
| `max24h6` | 24×6 (width not a power of two) | 665 | 10 frames, 269 pixels |

## Expected values and cumulative phase error

The expected value is the [`model.py`](model.py) of `resize`. The original coordinates are obtained directly by truncating `Fraction(2x+1, 2) × Fraction(in, out)`; the circuit's accumulator is not used. The self-test also verifies that the Python implementation of the same comparison method as the circuit matches `resize` for all size combinations from 1 to 24.

Many image processing circuits repeatedly add a fixed-point ratio representing the phase step size per pixel. Rounding errors in the step size accumulate per pixel, shifting the source pixel selected midway through a row. In `model.py`'s `first_drift`, the position was counted (the output index where drift first occurs, for each number of fractional bits).

| Ratio (source to output) | 4 bits | 6 bits | 8 bits | 10 bits |
| --- | --- | --- | --- | --- |
| 3 → 4 | No drift | No drift | No drift | No drift |
| 5 → 3 | 9 | 33 | 129 | 513 |
| 7 → 5 | 6 | 18 | 66 | 258 |
| 2 → 3 | 17 | 65 | 257 | 1025 |
| 4 → 3 | 1 | 1 | 1 | 1 |

The 3-to-4 conversion has no drift because the stride of 0.75 has an exact binary representation. For 4→3, the center of output 1 aligns exactly with the original boundary, so the rounded step size is slightly smaller, causing the first few pixels to take the left pixel. Positions that align exactly with boundaries are the most susceptible to rounding errors. Since this circuit uses integer comparison, there is no shift for any ratio.

## Requirements and goals

Both configurations satisfy the 6 requirements and 28 targets using only fixed scenarios ([`requirements.json`](requirements.json)). The 25 targets are labels attached to rows in the Python plan, and the testbench outputs them only when the corresponding row passes inspection. The remaining 3 targets (input gaps, input waiting during output, and output backpressure) are observed and output by the testbench itself.

| Requirement | Goals |
| --- | --- |
| `SCALE-MAP` | Exact column and row boundaries, repeats or skips of source pixels along either axis, and positions where the phase returns to its starting value |
| `SCALE-EDGE` | Right and bottom edges are the last source pixel; source image and output are 1 pixel wide; downsampling and upsampling to the maximum width |
| `SCALE-RATIO` | Downsampling, upsampling, and 1:1 scaling |
| `SCALE-SIZE` | Processing frames of different sizes consecutively; ignoring size changes in the middle of a frame |
| `SCALE-CONFIG` | For each of the four dimensions, reject zero and a value one above its upper limit. This gives eight rows. Each row violates exactly one rule. |
| `SCALE-STREAM` | Gaps in input, input backpressure while output is being emitted, output stability under backpressure, and `out_last` |

Fixed-scenario frames: 3/4 (boundary exactly in both directions), 5/3 (repeating The original width is odd, so it does not align with the boundary), 1:1 scaling, 1-pixel width, strong downsampling (skipping), two cases of maximum width, mid-stream size change, 8 rows of rejection, correct size after rejection, and downsampling from the maximum size to 1 pixel.

## Testbench

[Testbench](tb/image_scaler_tb.sv) reads all lines, then drives the input and output sides with the same clock repetition. There are three line types.

| Type | Column | Meaning |
| --- | --- | --- |
| Magnitude | `in_w` `in_h` `out_w` `out_h` flags | Outputs to the input upon reading. For a rejection case, accept all preceding output and wait for the circuit to return to idle before checking `cfg_error` and `in_ready`. |
| Pixel | Value, wait, head, and preceding output count | Lowers `in_valid` only during wait clocks before outputting. The first pixel of a frame carries the count of outputs from the preceding frame. |
| Expectation | Value, `last`, number to wait | When the output appears, lower `out_ready` for the determined number of clocks, then receive and compare |

Failure labels are as follows: A testbench timeout (`SCALE_TIMEOUT`) is never the expected diagnostic for a mutation.

| Label | Checks |
| --- | --- |
| `SCALE_DATA` and `SCALE_LAST` | Received pixel and `out_last` differ from expectation (including X) |
| `SCALE_HOLD` | While waiting, the output disappeared or changed |
| `SCALE_CONFIG` | For a size that should be rejected, `cfg_error` is not 1, or `in_ready` is 1 |
| `SCALE_FRAME` | The design accepted the first pixel of the next frame too early. At most one output pixel from the preceding frame may still be waiting for acceptance. |
| `SCALE_EXTRA` | Output was produced when no expectation remained (verify after waiting a sufficient time after all rows) |
| `SCALE_UNKNOWN` | Control output is X |
| `SCALE_TIMEOUT` | A fixed amount of time passed without progress |

## Deliberate implementation faults

| Mutation | Description | Detected |
| --- | --- | --- |
| 1 | Set column comparison to `ax <= bx` (left pixel at the exact boundary) | `SCALE_DATA` |
| 2 | Align columns to the top-left (`floor(x × in_w ÷ out_w)`) | `SCALE_DATA` |
| 3 | Do not reset the column phase to the beginning in output rows from the second row onward | `SCALE_DATA` |
| 4 | Set row comparison to `ay <= by` (upper pixel at the exact boundary) | `SCALE_DATA` |
| 5 | Make the accumulator one bit narrower than the width required for the maximum size | `SCALE_DATA` |
| 6 | Append `out_last` at the end of each line | `SCALE_LAST` |
| 7 | Overwrite the output without checking `out_ready` | `SCALE_HOLD` |
| 8 | Read the size from the input even in the middle of a frame | `SCALE_DATA` |
| 9 | Do not verify the upper limit of the size | `SCALE_CONFIG` |

Both configurations detect 9 types using fixed scenarios (18 items).

Mutations 1 and 4 are not found unless they land exactly on a boundary. If the original size is odd, (2x+1)×`in` is odd and does not equal 2×`out`×(p+1), so it never lands on a boundary. Frames with a 5/3 size ratio alone miss these mutations. The 3/4 frames expose them.

Mutation 5 appears only with frames of size close to the upper limit. In `max12`, the accumulator becomes 8 bits from 9 bits, and in the self-test calculation, only the size pairs (11, 12), (12, 11), and (12, 12) are incorrect. Among them, (11, 12) and (12, 12) wrap around the original column numbers and time out. To avoid counting timeouts as found, the fixed scenario places the frame producing incorrect pixels (12, 11) before the one that stops (12, 12). In `max24h6`, incorrect pixels appear with width pairs of 22 to 24 for the original and output.

## How to run

```sh
python3 examples/local-image-scaler/run.py --profile smoke --out artifacts/image-scaler-smoke
python3 examples/local-image-scaler/run.py --profile nightly --out artifacts/image-scaler-nightly
python3 -m unittest discover -s examples/local-image-scaler/tests
```

Use [Shared simulation runner](../local-common/README.md). Random testing runs 4 frames with 1 seed for smoke and 12 frames with 3 seeds for nightly, where frame size, pixels, input gaps, and output waits are determined by random numbers. JUnit has 24 smoke cases and 28 nightly cases (1 fixed per configuration, 1/3 random, 9 mutations, and 1 requirement judgment).

## Verification scope and limitations

- Only nearest-neighbor. Does not handle bilinear or other interpolation, color images, or simultaneous reception and output using two line buffers. Does not output while receiving the original line, and does not receive while outputting, so processing speed is not optimal.
- Size is an 8-bit input, with upper limits of `MAX_W` and `MAX_H`. Reset is verified only outside the frame; reset during the frame is not verified.
- The table of phase accumulation error is based on the model's fixed-point calculation. This example does not implement a circuit with a fixed-point step size.
- Has not cross-checked against interpolation definitions in image processing standards or literature. The centering formula is defined in this material.
- It has not been executed via Linux, kirimasim, or the integrated runner.

## Verification record

Verified on 2026-11-21 with Python 3.13, Icarus Verilog 14.0 development version, and Verilator 5.052.

- smoke (seeds 17, 3, 100) and nightly (`--timeout 60`, seeds 17–19) passed, and both configurations reached all 28 targets. The nightly `manifest.json` is approximately 1.9 MB.
- All 11 self-tests passed, including the runs with Icarus. These tests fail if Icarus is unavailable.
- Verilator `--lint-only --Wall` reported no RTL lint warnings in either configuration for any mutant setting from 0 through 9.

We introduced 10 faults outside the original plan into a working copy of the RTL and ran the fixed scenarios in both configurations. Nine failed. Initially a timeout was the only indication that the circuit incorrectly entered line capture for a one-pixel-wide source image. The added `SCALE_FRAME` check counts the preceding frame's outputs at the first pixel of the next frame and catches the fault directly.

| Fault | Result |
| --- | --- |
| Mutants set the initial row phase to 0, increase the column stride by one, end a row one step early, leave output valid asserted after acceptance, or write the pixel one address too early. | `SCALE_DATA` |
| Advance the determination of the last source line by one. | `SCALE_LAST` |
| A 1-pixel-wide source image still starts line capture; input is accepted during output. | `SCALE_FRAME` |
| Remove output height from checks with size 0. | `SCALE_CONFIG` |
| Do not reset `out_pixel` to 0 on reset. | Pass (values while `out_valid` is 0, unused). |
