# Image processing and fixed-timing display connected through an asynchronous FIFO

[日本語](README.ja.md)

This example runs color keying, YCbCr-to-RGB conversion, alpha blending, and display on **Four actually different clocks**. Verify the correctness of pixel operations, the correspondence/order/count of pixels and control information, and the supply rate that meets display timing, separately. Use this alongside [Existing example of an asynchronous FIFO alone](../local-async-fifo/README.md), [Verifying asynchronous crossings](../../docs/method/asynchronous-verification.md), and [Image processing verification](../../docs/method/image-processing-verification.md).

## Execute first

Prepare Python 3, Icarus Verilog, and vvp, and execute from the repository root. No external Python packages are required. Specify an unused directory as the output destination.

```sh
python3 examples/local-video-async/run.py --profile smoke --out artifacts/video-async-smoke
python3 examples/local-video-async/run.py --profile nightly --seed 17 --out artifacts/video-async-nightly
```

smoke has 20 JUnit assertions, nightly has 22. Verify operations, 5 FIFO conditions, streams, display, error/recovery, mapping to requests, and whether input files are updated. In nightly, increase random tests to seeds 17, 18, and 19, and determine the clock period from the seed for additional seeds. Timeouts, incomplete results, zero comparisons, X/Z, and unexpected errors cause a non-zero exit.

To generate images, waveforms, and resource usage for representative cases, use the following.

```sh
python3 examples/local-video-async/run.py --case display-slow --waves --out artifacts/video-async-wave
python3 examples/local-video-async/run.py --case display-starve --waves --out artifacts/video-async-error
```

## Configuration and files

```mermaid
flowchart LR
  accTitle: Image pipeline operating with four independent clocks
  accDescr: Connect color key, color conversion, alpha compositing, and display using an Asynchronous FIFO (dual-clock FIFO). Pass pixels, SOF, and EOL in the same entry, and choose either a waitable receiver or fixed-timing display at the end.
  I["YCbCr, alpha, and background<br/>SOF and EOL"] --> K["clk_key<br/>Color keying"]
  K --> F0["FIFO 0<br/>58 bit × 16"]
  F0 --> C["clk_csc<br/>YCbCr → RGB"]
  C --> F1["FIFO 1<br/>58 bit × 16"]
  F1 --> B["clk_blend<br/>Straight-alpha blending"]
  B --> F2["FIFO 2<br/>26 bit × 128"]
  F2 --> P["clk_pix<br/>Fixed display timing"]
  F2 --> S["Verification-only<br/>valid/ready receiver"]
  P --> O["RGB, DE, HSYNC, VSYNC"]
```

| File | Role |
| --- | --- |
| [video_key.sv](rtl/video_key.sv) | Set alpha to 0 only on a complete match of the YCbCr key. |
| [video_csc.sv](rtl/video_csc.sv) | Convert to RGB with signed integer arithmetic, rounding, and saturation |
| [video_blend.sv](rtl/video_blend.sv) | Composite with the background in the same packet |
| [video_async_fifo.sv](rtl/video_async_fifo.sv) | An asynchronous valid/ready FIFO with configurable width and depth, Gray-coded pointers, and a two-flop synchronizer in each direction |
| [video_reset_sync.sv](rtl/video_reset_sync.sv) | Assert reset asynchronously and deassert it through a two-stage synchronizer in each domain |
| [video_display.sv](rtl/video_display.sv) | Perform abnormal processing for prefill, fixed display timing, and black display |
| [video_async_pipeline.sv](rtl/video_async_pipeline.sv) | Connect all stages, three FIFOs, and reset resume conditions |
| [arithmetic_tb.sv](tb/arithmetic_tb.sv) | Check each of the three operations individually and also verify hold during output stop |
| [fifo_tb.sv](tb/fifo_tb.sv) / [video_fifo_checker.sv](tb/video_fifo_checker.sv) | Save accepted writes to the expected-value queue, read them out, and check hold and local Gray |
| [pipeline_tb.sv](tb/pipeline_tb.sv) | Verify independent clocks, input bubbles, output stalls, display, period changes, and resets. |
| [model.py](model.py) / [compare.py](compare.py) | Use an independent integer model, generate images, cross-check saved pixels, and generate PPM files. |
| [run.py](run.py) / [requirements.json](requirements.json) | Record regression of one command and mapping to 4 requests and 15 targets. |

The existing FIFO has a fixed eight-bit width and registered reads. This example uses a separate variable-width FIFO that presents the head word directly, leaving the existing module unchanged. The DUT FIFO uses RTL memory, and the TB queue is used only for comparison.

## Contracts for packets and transfers.

After input and key processing, and after color conversion, the width is 58 bits. `[57]` is SOF, `[56]` is EOL, `[55:32]` is YCbCr or RGB, `[31:24]` is alpha, and `[23:0]` is background RGB. After synthesis, it is 26 bits, `[25]` is SOF, `[24]` is EOL, and `[23:0]` is RGB.

One pixel is accepted at each clock rising edge of `valid && ready`. The transmitter presents valid without waiting for ready, and holds valid and all packets during pauses. Each processing stage has one output hold register and accepts the next pixel when space is available or when the held pixel can be sent out at the same edge. The maximum throughput is one pixel per clock per stage.

Neither transparent pixels nor SOF/EOL are removed. The background is mapped to the foreground at the input time and placed into the same packet. SOF/EOL are not sent to separate 2FFs, nor are blanking dummy pixels stored in the FIFO. The input starts with SOF for each frame and asserts EOL only at the end of each line.

### Pixel operation

Fix the key to `Y=81, Cb=144, Cr=90`. If there is a complete match, set alpha to 0; if any component differs, retain the input alpha. Do not change settings during the test.

YCbCr is 8-bit 4:4:4. Based on BT.601 limited-range, the integer specification for this material is as follows.

```text
C = Y - 16; D = Cb - 128; E = Cr - 128
R = sat8(floor((298*C + 409*E         + 128) / 256))
G = sat8(floor((298*C - 100*D - 208*E + 128) / 256))
B = sat8(floor((298*C + 516*D         + 128) / 256))
```

Extend the input to a positive integer, perform subtraction, and use a 32-bit signed intermediate value. Map the RTL `>>> 8` and Python `// 256`, saturating only the last value to 0–255. Define input 0/255 with the same expression. The composition of each RGB component is as follows.

```text
out = floor((alpha*foreground + (255-alpha)*background + 127) / 255)
```

alpha=0 matches the background, and 255 matches the foreground exactly. Use straight alpha and directly operate on 8-bit code values. No gamma conversion is performed. The RTL function is not called from Python; calculations are performed independently using Python's arbitrary-precision integers.

## FIFO read and synchronous delay

The depth is a power of two, with a minimum of 4. The memory is referenced by a local binary pointer, and only the Gray pointer is sent to the other side's 2FF. full is a flag on the write side, and empty is a flag on the read side. No writes occur while full, and the read pointer is not advanced while empty.

The memory uses asynchronous reads to present the head item immediately (first-word fall-through). If `rd_valid=1`, the current head entry appears on the combinational output and is consumed on the valid edge with `rd_ready=1`. The pointer advances on the NBA update after consumption, switching to the next data. While stopped, the head pointer does not advance, and the data is held. There is a multi-clock delay due to the 2FF and registered empty updates before writes become visible to the read side. Replacing with a synchronous RAM macro requires a separate design that includes read latency.

`valid && !ready` is normal backpressure. A state where only ready is 1 and valid is 0 is also normal for a typical receiver. These are not treated as overflow/underflow errors. A display underflow occurs only when the required pixels cannot be prepared for fixed display.

The testbench compares the count, order, and contents of accepted writes and reads. Because pointer synchronization takes time, it allows full and empty to lag instantaneous occupancy. Check that Gray code changes by at most one bit in **The local domain of the generator**. The destination can skip intermediate pointer values during synchronization, so successive destination samples may differ in more than one bit.

## Fixed timing display and reset

The standard specifies 64x32 valid pixels. Horizontally, there are 64 valid pixels, 8 front porch, 4 sync, and 4 back porch, totaling 80 clocks; vertically, there are 32 valid pixels, 3 front porch, 2 sync, and 3 back porch, totaling 40 lines. HSYNC/VSYNC are active low. DE, RGB, sync signals, and observation coordinates are registered on the same pixel clock edge.

Buffer pixels up to `FILL = min(PREFILL, twice the FIFO depth, active pixels per frame)` and check for SOF at the head of the FIFO before starting display at coordinate (0,0). The standard PREFILL is 64. There is also a 2×2 pixel, depth-4 test to confirm that it does not keep waiting for accumulation exceeding capacity with small images. While waiting for startup, the display outputs black with DE=0 and the sync signals inactive.

During normal display, the counter advances every pixel clock, and it reads one pixel at a time during the valid period. In case of pixel shortage, it outputs black from that coordinate and latches `underflow` and `video_error`. It also latches `marker_error` and `video_error` even if SOF/EOL do not match the coordinates. **Even after an error, it maintains the periods and widths of DE, HSYNC, and VSYNC, and the progression of coordinates.** Do not send a late pixel to the next display coordinate. Stop reading the FIFO and continue displaying black.

Restoration requires `arst_n=0` across the entire pipeline. Reset asserts asynchronously and deasserts synchronously through two flip-flops in each clock domain. Wait for local deassertion completion in all four domains, synchronize that condition in each domain, and then enable processing. The FIFO does not accept new inputs until all endpoints have finished initialization. If any domain's clock has stopped, wait for it to resume.

During an intermediate reset, discard the FIFO, processing stages, and in-progress frames. Continuing operation after resetting only one side of the FIFO lies outside the contract. The testbench also switches generations and records the discard count in `RESET_DISCARD`. After resuming, input a new SOF with a different background, image, and seed-derived value, and detect the mixing of old pixels.

## Calculate the bandwidth and depth.

The standard period and phase are 10 ns / 0 ns for key, 13 ns / 1 ns for csc, 17 ns / 3 ns for blend, and 20 ns / 7 ns for pix. The phase is the wait time for clock generation start, and the first rising edge occurs half a cycle later.

| Item | Calculation of standard settings |
| --- | --- |
| Valid pixels | `64×32 = 2048` pixels per frame |
| Including blanking | `80×40 = 3200`pixel clock / frame |
| Frame time | `3200×20 ns = 64 µs`. For educational purposes, the frame frequency is 15625 Hz |
| Average display requirement | `2048 / 64 µs = 32.000 Mpixels/s` |
| Consumption during the active display period | `1 / 20 ns = 50.000 Mpixels/s` |
| Key maximum throughput | `1 / 10 ns = 100.000 Mpixels/s` |
| CSC maximum throughput | `1 / 13 ns = 76.923 Mpixels/s` |
| Blend maximum throughput | `1 / 17 ns = 58.824 Mpixels/s` |
| Buffer | FIFO 0/1 has 16 entries, FIFO 2 has 128 entries, and prefill has 64 pixels. |

Normal display does not insert input bubbles and presents inputs continuously. Waiting when the FIFO is full is normal operation, and by default, even the slowest blend exceeds 50 M pixels/s during the active period. This is not a value that guarantees timing convergence of the arithmetic circuit; it is the upper limit in functional simulation assuming one pixel per cycle.

`display-slow` slows csc to 22 ns. Since the maximum is 45.455 M pixels/s, it is slower than the pixel clock but exceeds the average requirement of 32 M pixels/s. During the 1280 ns active period of one line, only about 58.18 pixels can be produced, and the difference from the consumption of 64 pixels is about 5.82 pixels. About 14.55 pixels can be replenished during the 320 ns horizontal blanking interval, and about 72.73 pixels can be supplied over the entire 1,600 ns line. Prefill with 64 and depth 128 to absorb this difference and synchronization delay. Confirm not only the average bandwidth but also the maximum deficit during the valid period and the margin for synchronization delay.

In the first two frames of the execution log, the estimated occupancy of the read side of FIFO 2 was 65–128 by default and 59–128 at 22 ns for the normal case. Since the input ends in the last frame, the last pixel is correctly read out and the occupancy decreases to 1. The low occupancy at the end of the final frame reflects the end of input. It is not a measurement of steady-state margin.

Since the stream test does not connect the display, the output can be arbitrarily stalled. At the start, a stop of 1000 pixel clocks creates a full buffer; thereafter, up to three consecutive random stalls are applied, and up to two consecutive random bubbles are applied to the input. Holding during ready wait is distinct from a bubble. This stop condition is not directly applied to the fixed-display normal case.

The error cases involve long-term input stops or slowing down the csc to 80 ns. At an 80 ns period the source supplies only 12.5 million pixels/s, consistently below the required 32 million pixels/s. Increasing the depth of a finite FIFO only extends the time until underflow. After confirming the error, restore the supply, verify that the black display is not cleared and synchronization is maintained, and then perform a coordinated reset.

## Verification hierarchy and cases

The unit operation uses 746 vectors. Check exact color-key matches and colors differing by one unit in each component, black, white, gray, representative colors, inputs 0 and 255, saturation, signed intermediate values, rounding, alpha values 0/1/127/128/254/255, and distinct foreground and background colors. The color conversion unit bypasses the color key, and the blending unit takes arbitrary RGB as direct input.

| Case | Objective and expected results |
| --- | --- |
| `fifo-fast/slow/phase/fractional/same-edge` | Perform 512 transfers each at depths 4 and 8. Verify fast/slow writes, phase differences at the same frequency, 13:17, simultaneous-edge events, empty/full and release, multiple wraps, and stop-hold. |
| `stream-random-*` | Cross-check all packets across all stages using 3 standard-size frames, and verify input bubbles and output stalls. |
| `stream-small` | At 13×5, frequently create full conditions and backpressure at depths 4, 4, and 8. |
| `stream-ratios` | At 17×9, verify order with periods of 19, 11, 27, and 13 ns and different phases. |
| `stream-reset` | Perform a coordinated reset while FIFO retains data, switch generations, and resume. |
| `display-normal` | Cross-check 64×32 3-frame full-pixel, SOF/EOL, coordinates, and DE/HSYNC/VSYNC. |
| `display-slow` | With csc=22 ns and prefill, absorb the supply rate difference during the valid period. |
| `display-clock-change` | Change csc from 13→22→13 ns, maintaining pixels and synchronization. |
| `display-starve` | Stop the input to trigger underflow, then check black output, continued display sync, status latching, and recovery after reset. |
| `display-clock-underflow` | Change csc from 13→80→13 ns, and confirm the same recovery contract as insufficient supply capacity. |
| `display-reset` | Confirm discarding during a display frame and resuming with a new image. |
| `display-tiny` | Confirm upper limit adjustment of prefill with 2×2 pixels and depth 4. |

Place transparent pixels at the beginning of the frame and at the end of each row, and confirm in the overall test that the pixel count and SOF/EOL do not change. To compare the read contents of each FIFO with the Python expected values of that stage, it also detects misidentification of intermediate stages of alpha, background, and control information.

The transfer monitor compares data immediately before the edge, and for Gray updates and display output only, it waits 1 ns after NBA before making a determination. The TB queue holds separate monotonically increasing indices for the write and read sides, and makes writes to the queue part of NBA. The read side cannot see new data until the synchronized pointer arrives. This makes the check independent of the order in which the testbench handles coincident edges. It does not associate input and output pixels with a fixed latency.

Record underflow tests as `EXPECTED_ERROR` and reset discard as `RESET_DISCARD`. Pass only when the assumed error and countermeasure have been verified. Aggregate the requirement targets using evidence from successful scenarios, and distinguish this from native covergroups, code coverage, and CDC sign-off.

## Verify settings, images, waveforms, and resource usage.

```sh
# User-selected clocks and dimensions apply to the first random seed.
python3 examples/local-video-async/run.py --case stream-random --width 23 --height 11 \
  --depth0 4 --depth1 8 --depth2 16 --key-ns 11 --csc-ns 17 --blend-ns 23 --pix-ns 13 \
  --key-phase 0.5 --csc-phase 3 --blend-phase 1 --pix-phase 2 --seed 123 \
  --out artifacts/video-async-custom
```

`--frames`, `--prefill`, `--h-fp/--h-sync/--h-bp`, and `--v-fp/--v-sync/--v-bp` can also be specified. `--help` has all arguments. Each generation may contain at most 65,536 pixels. Clock periods must be at least 4 ns, and porches and sync widths must be positive integers. The dedicated small/tiny/ratios cases use fixed dimensions, depths, and ratios corresponding to their names. Changing these settings can invalidate the fixed display timing. Recalculate the average bandwidth, maximum stall duration, prefill, and buffer depth.

Save the following in each case directory.

- `expected-e0-f0.ppm` and `actual-e0-f0.ppm` are the reference image and the measured image, respectively. After reset release, `e1` is used. Convert only the measured image of the complete frame to PPM. For normal cases, compare RGB codes for all pixels; use visual inspection as a supplement.
- Record generation, frame, coordinates, RGB, and error status in `pixels.csv`. Record position even during black display, and re-cross-check pixel matches before errors, black after errors, and all pixels of the final generation using Python. Save the count in `image-summary.json`.
- Generate `trace.vcd` using `--waves`. Trace `clk_key/csc/blend/pix`, valid/ready and Gray pointers of each FIFO, `display_level`, `started/video_error/underflow` of display, RGB, DE, synchronization, and coordinates.
- Record the occupancy seen on the read side of FIFO 2 for each pixel clock in `occupancy.csv`. Mapping validity periods and blanking from `de` to `x/y`.
- Saving `manifest.json`, input/expected hex, logs, `result.json` with seed, period/phase, depth, and hashes of source and generated inputs. Saving JUnit, requirement targets, and tool versions at the top level.

The `time_ns` field in `occupancy.csv` records the timestamp (1 ns after the rising edge). `read_level` is the conservative estimate of the read side's delayed visibility at `gray_to_bin(wsync2)-rbin` just before that edge. `accepted_balance` is the difference between accepted writes and accepted reads in the testbench just before the same edge; it is not a CDC signal in the actual circuit. These two values need not match exactly. `csc_ns` is the requested processing cycle; the clock generator selects the next low/high pair. `fifo0_level` is the csc-side estimate, `fifo1_level` is the blend-side estimate, and these are not mixed in this CSV.

With the same profile, arguments, and seed, the input image, bubble, stall, and clock conditions can be reproduced. seed=0 can also be used, and the TB's xorshift initial value is mapped to `0x6d2b79f5`. Period change is an ideal model of the TB that generates a pair of low/high at the same half-period before switching to the next period. Pulse width is also checked. This does not model PLL re-locking or the actual device's clock switching procedure.

On failure, the test name, seed, generation, frame, coordinates, expected value, measured value, period, phase, and depth are investigated in the log and result JSON. FIFO-only failures use the read/write sequence numbers. In `tests/test_video.py`, provide an operation coefficient, Gray code, removal of transparent SOF, and erroneous X data implementation, and also confirm that the checker exits with a non-zero status.

## Confirmation remaining at execution verification and implementation

Smoke and nightly runs were performed on 2026-11-18 to 19 with Icarus Verilog/vvp 14.0 (devel, `s20260301-411-gca6b8d376`). Among the 13 self-tests, confirm complete reproduction of images, pixel CSVs, and occupancy CSVs for the same seed, images from different generations, detection of modifications in saved images, and detection of erroneous implementations. Verilator 5.052 is used for common RTL linting and is distinguished from execution verification of SystemVerilog testbenches.

What is confirmed in this material are discrete pixel operations, transfer conventions, display timing, and fault handling on the RTL. Physical interfaces such as HDMI, DDR frame buffers, chroma subsampling, PLL circuits, gamma conversion, and analog behavior of metastability are out of scope. TB execution with other simulators, synthesis, placement and routing, actual memory macros, and actual hardware operation are unverified.

During implementation, separately verify CDC/RDC static analysis, synchronous FF setup/hold and placement, MTBF, delay and skew constraints for bidirectional Gray buses, dual-port memory inference, reset distribution, and constraints during dynamic clock changes. Do not guarantee physical safety based solely on `ASYNC_REG` attributes or RTL simulation PASS. Refer to [AMD Gray bus constraint example](https://docs.amd.com/r/en-US/ug903-vivado-using-constraints/set_bus_skew-Example-Two) and [Altera Dual Clock FIFO Timing Constraints](https://docs.altera.com/r/docs/683082/25.1/quartus-prime-pro-edition-user-guide/dual-clock-fifo-timing-constraints), and align with the target technology and clock conditions. Do not treat Gray bus constraints as satisfied merely by timing exceptions.
