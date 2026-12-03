# Verifying edges, corners, and frame boundaries in a convolution line buffer

[日本語](README.ja.md)

This is a tutorial for a circuit that receives an image pixel by pixel in raster order and extracts a 3x3 convolution window. In CNN inference circuits, window generation and multiply-accumulate operations are often separated; this example handles only window generation. Even if the window values are simple, errors are likely to occur at image edges and corners, with strides, at the end of frame flushing, and at boundaries between consecutive frames.

There is [Sobel IP with line memory](../local-image-sobel/README.md) that reuses the same RTL, and [Image-processing SoC](../local-image-soc/README.md) that is driven from a CPU. Proceed from [Image processing verification](../../docs/method/image-processing-verification.md) in the order of window generation, pixel operation, and SoC integration.

## Generate a window using a line buffer

```mermaid
flowchart LR
  accTitle: Generation of a 3x3 window using a line buffer
  accDescr: Collect a new pixel and pixels W positions ago and 2W positions ago into a single column, and combine them with the previous two columns to form a 3x3 window. Set positions outside the image to 0 and output only the center that matches the stride.
  I["Output 0 while the accepted pixel <br/> is being drained."] --> L["Extract 2W pixels before and 2W pixels before from a 2W-stage shift register <br/>."]
  I --> C["A new column (3 pixels)"]
  L --> C
  C --> P["Combined with the previous 2 columns to form a 3x3 window"]
  P --> M["Set outside the image to 0"]
  M --> S{"The center matches the stride"}
  S -->|Yes| O["Output the window and final flag"]
```

The window centered on pixel k is ready when pixel k+W+1 arrives. Therefore, at most one window is completed per processing cycle. After the last pixel of the frame, the remaining windows are formed from zero padding over W+1 drain operations. During draining, pixels of the next frame are held.

![3x3 windows extracted from an image of width 5 and height 4, with zero padding at the top-left corner](../../docs/figures/image-window-padding.svg)

Coordinates are (row, column). The window centered at (1,2) is ready upon accepting input up to (2,3), and the five elements outside the image at the top-left corner become 0. The left figure shows the overall image coordinates and does not indicate a configuration where the entire frame is placed within the DUT. When waiting occurs, the number of clocks until the window is complete increases.

`w5h4-s1` (width 5, height 4) indicates the center of the window aligned with the arriving pixels for each processing number. Coordinates are (row, column).

| Processing number | Arriving pixels | Center of the aligned window |
| --- | --- | --- |
| 0〜5 | (0,0)〜(1,0) | None |
| 6 | (1,1) | (0,0) |
| 7〜9 | (1,2)〜(1,4) | (0,1)〜(0,3) |
| 10 | (2,0) | (0,4): The rightmost window aligns at the beginning of the next row |
| 11〜19 | (2,1)〜(3,4) | (1,0)〜(2,3) |
| 20〜25 | Ejection (no pixels) | (2,4), (3,0)〜(3,4) |

The last six windows are completed by processing that ejects because pixels do not arrive. Mutation 3 omits one drain step, so the final window at (3,4) is missing.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Edges and corners | Set pixels outside the image to 0 (same padding) | All 9 pixels |
| Stride 2 | Output only the center of rows and columns that are even | Number of windows and final flag |
| End of frame | Drain W+1 times to emit the remaining windows | `in_ready` during drain |
| Continuous frames | Do not mix pixels from the previous frame into the next window | Windows from the second frame onward |
| Waiting for output | Hold the window and also stop draining | Progress during hold and stop |

## Specification

| Configuration | Width W | Height H | stride | one-frame window |
| --- | --- | --- | --- | --- |
| `w5h4-s1` | 5 | 4 | 1 | 20 |
| `w7h5-s2` | 7 | 5 | 2 | 12 (4 columns × 3 rows) |

- Pixels are 8 bits, and `in_valid && in_ready` is accepted.
- The output `out_window` is 72 bits, formed by arranging the left, center, and right pixels of the top, middle, and bottom rows in order. `out_last` is attached to the last window of the frame.
- While the output is stalled, hold the window, accept no input, and suspend draining.
- Reset discards the frame in progress and clears the line buffers to 0.

The stride-2 configuration uses odd width and height so that the center falls at the right edge and bottom edge as well. With even width, the center does not fall at the right edge.

## Independent expected results

Python stores the received frame in an array and directly extracts the 9 pixels at the center (r, c), using 0 for pixels outside the image. The reference model does not copy the shift registers or the logic that assembles columns. The only shared assumption is the timing contract: emit the window centered on pixel k at pixel k+W+1 and drain W+1 times after the frame.

The testbench cross-checks `in_ready`, `out_valid`, the hold between output waits, the 9 pixels of a valid window, and `out_last` every cycle. The testbench counts windows independently, derives the center position, and credits the appropriate edge, corner, or interior coverage goal.

## Directed scenarios and randomized stimulus

The fixed scenario executes in the following order.

1. The first frame immediately after reset
2. The second frame starting after draining (including output wait and input availability)
3. Output wait during draining
4. Three consecutive third frames
5. Reset during the fourth frame
6. Frame after reset

The pixels in each frame have distinct non-zero values, including 255 and 1. This is to ensure that mixed pixels and positional shifts are reflected in the values. Random stimulus combines frames of random pixels with input idle, output wait, and rare resets.

[Requirements catalog](requirements.json) lists four requirements and 17 targets. Both configurations reach 17 targets with fixed scenarios alone.

## Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Do not set the left edge to 0; use the right-edge pixel of the previous row. | CONV_DATA |
| 2 | Do not set the right edge to 0; use the left-edge pixel of the next row. | CONV_DATA |
| 3 | Reduce the number of emissions by one. | CONV_CONTROL |
| 4 | Proceed with emission during output wait. | CONV_HOLD (`w5h4-s1`) / CONV_CONTROL (`w7h5-s2`) |

In mutation 4, the first check to fail differs by configuration even for the same error. With stride 1, emission during output wait overwrites the held window, causing the hold check to stop. With stride 2, most drain steps produce no window. Draining finishes early, `in_ready` goes high too soon, and the control check fails first.

## Undetectable mutants

Even if the zero-padding at the top and bottom edges is removed, the result of this design does not change. Values for the row above the image are zeros introduced by the previous frame’s W+1 drain steps or by reset. Values for the row below the image are also zeros shifted in while draining. In other words, these two zero-paddings are equivalent mutants that do not affect the output. Self-tests verify passing under both fixed scenarios and random stimuli.

Equivalent mutants cannot be detected by any stimulus. If undetected mutations remain, verify whether the mutation can change the output before increasing the stimulus. However, this equivalence depends on design properties such as "driving 0 on drain" and "resetting to 0." Changing either requires zero-padding at the upper and lower bounds.

## Run the example

```sh
python3 examples/local-conv-window/run.py --out artifacts/conv-window
python3 examples/local-conv-window/run.py --profile nightly --out artifacts/conv-window-nightly
python3 -m unittest discover -s examples/local-conv-window/tests -v
```

Use [Shared procedure](../local-common/README.md). `--iterations` is the number of random frames; smoke is 6 frames × 1 seed, nightly is 40 frames × 3 seeds. JUnit has 7/9 cases per configuration, 14/18 cases overall, and 7 cases for self-tests.

## Verification scope

On 2026-10-30 with Python 3.14.7 and Icarus Verilog 14.0 development version, smoke/nightly for both configurations, 17 targets, 4 types of mutations, and 7 self-test cases succeeded. There are no warnings in Verilator 5.052 with `--lint-only -Wall`.

Only window generation is handled; dot products, multiple channels, kernels of 5x5 or larger, non-zero padding such as reflection, and memory usage for large images are not handled. Refer to [Systolic array example](../local-systolic-array/README.md) for matrix dot products.
