# A line-buffered Sobel image processing IP

[日本語](README.ja.md)

Receives an 8-bit grayscale image in raster order, forms a 3×3 window from the history of two lines, and outputs the result of the Sobel operation one pixel at a time. As a unit IP tutorial for the "image processing" field, it handles image edges, operation sign and saturation, waiting, frame boundaries, and reset.

Refer to [Image processing verification](../../docs/method/image-processing-verification.md) for the learning procedure, and [Small image processing SoC](../local-image-soc/README.md) for the example of setting and executing from the CPU.

## Configuration and line memory

```mermaid
flowchart LR
  accTitle: Sobel processing using history of two lines
  accDescr: Forms a zero-padded 3×3 window from the input pixel and the history of two lines, saturates the sum of the absolute values of the horizontal and vertical components of the Sobel to 8 bits, and outputs the result. Output waiting propagates upstream.
  I["8-bit pixel <br/>valid / ready"] --> L["Two lines of history<br/>2W bytes"]
  L --> W["3×3 window<br/>Zero outside the image"]
  W --> S["Gx and Gy<br/>Sum absolute values and saturate"]
  S --> O["8-bit result and last<br/>valid / ready"]
```

Reuse the existing [`conv_window`](../local-conv-window/README.md) for window generation. The line memory uses a 2W-byte shift array. Together with the saved samples from the preceding two columns, it forms the window. The IP does not store a frame buffer for the entire image internally. This is not an example of verifying SRAM macros, FPGA block RAM inference, read/write ports, or read-during-write characteristics.

![Correspondence between image coordinates and the 3×3 window. An interior window and a window at the top-left corner with zero padding outside the image](../../docs/figures/image-window-padding.svg)

Coordinates are (row, column). For an image five pixels wide, the window centered on (1,2) is complete when pixel (2,3) has been accepted. The figure shows the window coordinate correspondence; the output timing of the registered Sobel results is cross-checked according to the acceptance and output order described later.

## Specifications for computation and the stream.

The horizontal and vertical kernels have the following values. Map from top-left to bottom-right.

```text
Gx = [-1  0  1]       Gy = [-1 -2 -1]
     [-2  0  2]            [ 0  0  0]
     [-1  0  1]            [ 1  2  1]

output = min(255, abs(Gx) + abs(Gy))
```

Square root and normalization are not used here. Compute components as signed, calculate the absolute value sum, and then saturate. Both center coefficients are 0. The specification does not treat unknown values as 0.

| Item | Contract |
| --- | --- |
| Input | 8-bit pixels, row-by-row order from the top-left. Accepted by `in_valid && in_ready` |
| Image edge | Pixels outside the image are 0. Output W×H pixels same as input. |
| Output | Same raster order as the input. Only the last pixel has `out_last=1`. |
| Waiting for output | During `out_valid && !out_ready`, hold valid, pixel, and last. |
| Frame boundary. | After the final input, the window generator drains for W+1 steps. Wait until the next frame's input is accepted. |
| Reset | Discard the pixel being processed and its history, and treat the next input as the top-left of the new image. |

There is a delay between the time the window is created and the time the registered Sobel result is output. The scoreboard performs cross-checking in the order of acceptance and output, and does not assume a constant clock delay including wait states.

## Independent expected values and observation targets

[`model.py`](model.py) holds the entire image as an array and directly applies the kernel to the 3x3 neighborhood of each coordinate. The reference model does not reproduce how the RTL implements line memory, column storage, or draining. The expected-value model holds the entire image, not the DUT.

The testbench compares all valid output pixels and last, and checks holds during wait, acceptance count, output count, and frame count. Python also cross-checks the completion count. [Requirements catalog](requirements.json) lists 3 requirements and 14 targets.

- Edges, corners, and interior; zero output, non-saturating output, and saturating output. Since the sum of absolute values is always even, the saturation boundary is 254 (output as-is) and 256 (saturates to 255).
- Input idle, backpressure on the input side, output hold, continuous frames, and the final pixel.
- Resumption after reset during processing.

`COVER` is the observation target recorded by the testbench. Aggregate hits for Normal runs from the log; mutation runs do not contribute to goal achievement. Not the result of measuring the native covergroup DB or code coverage.

## Configuration and testing

| Configuration | Width × height | Primary objective |
| --- | --- | --- |
| `w5h4` | 5×4 | Verify edge, corner, interior, and end-of-line emission with small images |
| `w7h5` | 7×5 | Verify history and frame boundaries with different line lengths and odd pixel counts |

The fixed tests use uniform images, brightness steps, gradients, impulses, position-dependent images, and two impulses whose surrounding absolute-value sums are exactly 254 and 256. The random tests alternate low contrast and the full 8-bit range so that errors are not hidden by saturated values. Input idle and output wait occur independently.

Smoke is a random test with 1 seed and 4 frames each; nightly is a random test with 3 seeds and 12 frames each. Fixed 7 frames, reset, 4 mutations, and target judgments per configuration are included in both. The parent reports 18 smoke and 22 nightly checks in JUnit. Those totals include the tool checks and input-version comparisons. Do not reinterpret as pixel count or request count.

| Mutation | Faulty implementation | Detection label |
| --- | --- | --- |
| 1 | Change the Sobel coefficient 2 to 1. | `IMAGE_DATA` |
| 2 | Remove zero padding on the left edge. | `IMAGE_DATA` |
| 3 | Invert the final pixel flag. | `IMAGE_LAST` |
| 4 | Change pixels while waiting for output. | `IMAGE_HOLD` |

## Run instructions and evidence

Use Python 3.10 or later, Icarus Verilog, and vvp. No additional Python packages or RISC-V compilers are required.

```sh
python3 examples/local-image-sobel/run.py --out artifacts/image-sobel-smoke
python3 examples/local-image-sobel/run.py --profile nightly --out artifacts/image-sobel-nightly
python3 -m unittest discover -s examples/local-image-sobel/tests -v
```

Each run saves the input and expected images, logs, VCD, coverage goals, and JUnit report, together with hashes of the source files and generated inputs. Do not convert build failures, timeouts, or missing records into mutation detection successes. The seven self-tests verify manually calculated images, signed arithmetic and saturation, input conditions, and the number of completed tests. This is a separate aggregation from RTL regression testing.

When using this IP in an SoC, compile the same RTL. Verify the correctness of individual pixels and the correctness of the combined system including memory transfers, CPU, and interrupts separately in [SoC example](../local-image-soc/README.md). RGB, arbitrary pixel widths, variable image size register settings, different padding, multiple clocks, and real camera inputs are not included.
