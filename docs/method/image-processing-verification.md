# Verifying image processing with line buffers

[日本語](image-processing-verification.ja.md)

In image processing, specifications are divided into not only arithmetic expressions but also pixel positions, row and frame boundaries, held history, and transfer and completion timing. This guide takes you from [Standalone Sobel IP](../../examples/local-image-sobel/README.md) to [Small SoC with CPU](../../examples/local-image-soc/README.md).

Try [Image pipeline with asynchronous FIFOs](../../examples/local-video-async/README.md) to see a pipeline that crosses clock domains during processing. Verify that color key, YCbCr to RGB, alpha compositing, and fixed-timing display are in separate domains, and check bulk transfer of pixels and SOF/EOL, supply speed and prefill, display underflow, and coordinated reset.

## 1. Define the contract for images and streams

First, map the following conditions to requirements and expected values. If the data width or padding differs, the output of the same "Sobel" will differ.

| Contract | Conditions fixed in this material |
| --- | --- |
| Pixel | Unsigned 8-bit grayscale |
| Order | Raster order from top-left: left-to-right, top-to-bottom |
| Out-of-bounds | Zero padding. Output W×H pixels including edges and corners |
| Arithmetic | 3×3 Sobel `min(255, abs(Gx)+abs(Gy))`. No normalization |
| Acceptance | Edge where both valid and ready are 1 |
| Wait | Retain unaccepted inputs and unaccepted outputs. Do not count waits toward pixel progression |
| Frame | The last value of the final pixel matches the output count. Distinguish between drain and reception of the next frame. |
| Reset | Discard incomplete images, initialize history, and restart from the top-left. |

Check that the image size is the same and that the pixel correspondence is correct separately. Because matching only the pixel count can miss row swaps, a one-pixel shift, or mixing in the previous frame.

## 2. Prepare expected values independent of the line memory.

A 3x3 window requires the previous two rows. The Sobel example builds its window from two lines of history and retained columns. The IP does not store a complete frame. This is a digital history/transfer model and does not verify SRAM macro ports or FPGA RAM inference.

![Coordinates of the 3x3 window and positions where out-of-bounds pixels are set to 0 at the top-left corner](../figures/image-window-padding.svg)

The coordinates in the figure are (row, column). Arranging internal windows and corner windows allows verification that out-of-bounds handling differs even with the same nine elements. The left side shows coordinates for the entire image and is not a diagram indicating the physical placement of the RTL retention array or the frame buffer.

Expected values are derived from the image array coordinates. Writing the RTL shift array and dequeue control identically may share row-boundary errors. Verify the model with uniform images, gradients, and impulses that can be calculated by hand.

```mermaid
flowchart TD
  accTitle: From independent pixel comparison to SoC completion determination
  accDescr: Apply the same image to the array model and RTL with line memory, and compare all pixels. In the SoC, drive transfers and interrupts from ROM firmware, and cross-check RAM read-back results against the array model.
  I["Input image"] --> R["Reference neighbors from array model <br/> coordinates"]
  I --> D["Individual IP <br/> line history, window, Sobel"]
  R --> P["Cross-check all pixels, order, and last"]
  D --> P
  P --> S["SoC integration<br/>CPU, bus, DMA, IRQ"]
  R --> M["Read-back cross-check of all RAM words"]
  S --> M
```

Because the Sobel absolute-value sum saturates easily, do not bias the test to only 0/255. Include low-contrast gradients and random numbers so that errors in signed calculations, coefficients, and pre-saturation values are visible.

## 3. Verify boundaries and waits in isolation

Use [Example of window generation only](../../examples/local-conv-window/README.md) to explore the nine pixels in the window, stride, and draining. [Sobel example](../../examples/local-image-sobel/README.md) connects a processing stage to the same window generator and adds output stalls independent of the input.

Divide the observation targets into corners, edges, interiors, zero, non-saturated, saturated, input idle, output hold, continuous frames, and reset during processing. Evaluate holds during wait on every clock, and fail on timeout or insufficient count for pixels that do not appear until the end.

Use mutations that corrupt coefficients, zero-padding, last, and holds during wait, and confirm both that correct images pass and that incorrect circuits are detected. Mutation-test hits do not count toward the observation targets for the unmodified circuit.

## 4. In SoCs, trace transfers and software.

[Image-processing SoC](../../examples/local-image-soc/README.md) initializes RAM by having the CPU execute ROM instructions and configure via AHB–APB. AXI4 DMA processes images in the same RAM, and the CPU performs interrupt clearing and result comparison. This is verification separate from aggregation that launches each example in parallel.

| Stages to verify | Main judgments |
| --- | --- |
| Startup and configuration | Correspondence between ROM instructions and retirements, the address map, APB acceptance, and side effects while changes are prohibited |
| Read | AR range and length, R data, ID, LAST, response, number of accepted inputs |
| Write | Correspondence between AW and W, partial write, short trailing burst, B response and unresolved count |
| Image | Full-pixel comparison with the independent model, and initialization of history across frames |
| Notification | Distinguish between the final W acceptance and the final B response, and verify done/error and IRQ after the B response |
| CPU side | Actual handler and MRET, full-pixel comparison in normal cases, and retention of the upper bytes of the output |
| Failure and recovery | Rejection of DMA start with invalid settings, bus errors, prohibition of success notification when SLVERR occurs, and restart after a global reset |

Even if the processing circuit is correct, there are integration defects such as writing to the wrong output destination, corrupting the upper bytes, and the CPU reading incomplete data due to an IRQ that occurs too early. A SoC pass requires consistent bus observations, per-frame RAM readback and CPU comparison counts in addition to the expected halt and success signature.

<a id="5-実行記録と適用範囲を分ける"></a>

## 5. Separate execution records from scope.

Save the input image, expected image, ROM, RTL version, configuration, seed, injected errors, reset, observation targets, unresolved transfers, and per-pixel results. Fix the hashes of the generated image and ROM, and do not replace them with older results. In [Unified runner](../../tools/REGRESSION.md) you can select the standalone IP and SoC as separate examples. Changes to RTL they depend on feed into [Change-impact selection](../../tools/AFFECTED.md).

This example measures its functional targets from the testbench log. Keep this database distinct from those used for [Native functional coverage](functional-coverage.md) and [Code coverage](code-coverage.md). Passing all pixels is the result of fixing the image size, pixel format, computation, and transfer contract.

For a real project, add the requirements that apply to the design, such as packed-pixel byte order, RGB or multiple planes, pitch, cropping, variable image size, SRAM ports, camera and display timing, cache maintenance, separate clocks, or reset on only one side. A passing result for the teaching SoC does not verify those properties.
