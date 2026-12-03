# Double buffering across rendering and display clock domains

[日本語](README.ja.md)

Stores RGB images in two RAM banks, drawing with the write clock while displaying the previous image with a separate pixel clock. Passes only the drawn bank to the display at the start of each frame, preventing tearing caused by mixing old and new images mid-frame. An example progressing from [FIFO-type image pipeline](../local-video-async/README.md) to frame-unit accumulation. See also [Entry point for the four lessons](../local-memory-common/README.md).

## Transfers ownership of the two banks.

Initially, input pixels are written sequentially to Bank 0. Upon accepting data up to the end of the frame, fixes that bank and frame number, and inverts the request toggle. The display side receives the request through two-stage synchronization, switches the display bank in the next `x=0, y=0`, and returns the response toggle. This point is the start of a frame of valid pixels, not the VSYNC assertion edge itself.

The write side does not accept the next frame until it confirms the response synchronized through two stages. After the response, the next image is written to the old plane that has finished displaying. The testbench also confirms that the drawing side and the display side do not own the same plane.

If the next image is not ready in time, the completed previous frame is displayed again. The fixed display counter and synchronization signals do not stop. The period immediately after startup with no completed image is black. The fact that an incomplete image is not read for slow input is the pedagogical difference from the pixel-unit FIFO method.

## Packet RAM and reset

The input is one pixel per transfer, RGB888, SOF, EOL, and a 16-bit frame number. Accept on a rising write-clock edge when `in_valid && in_ready` holds. Hold all packets while waiting. SOF is required at the start, EOL at the end of each line, and the frame number must be the same value within the frame. Latch `protocol_error` on mismatch, do not expose the invalid frame, stop accepting subsequent packets, and require a coordinated reset. Normal regression uses correct packets, and self-test also checks for invalid SOF/EOL.

The RAM has two banks of `WIDTH*HEIGHT` pixels, with synchronous write and synchronous read on independent clocks. Register the display RGB, DE, HSYNC, VSYNC, and valid frame information on the same pixel edge to align delays. `frame_id` and `frame_valid` are output signals for instructional judgment and observation. Do not perform encoding on the physical interface.

Assert reset asynchronously to the entire system, and deassert it by synchronizing through two stages in each domain. Synchronize the completion of deassertion on the other side before starting transfer and display timing. Discard partial drawing, unprocessed requests, responses, and the valid state of the display plane, and start from the new SOF. Reset preserves the RAM contents and leaves the previous frame buffer invalid. Continuation with a single-side reset is out of scope.

## Image Size, Timing, and Supply Conditions

The standard example is 8x4 pixels. Horizontal front porch is 2, sync width is 1, back porch is 1; vertical front porch is 1, sync width is 1, back porch is 1. HSYNC/VSYNC are active low, and DE is active high. RGB outside the valid area is black. TB checks all pixel clocks, including blanking.

At the standard pixel period of 20ns, one frame is `(8+2+1+1)*(4+1+1+1)=84` clocks, or 1.68µs. Since there are 32 valid pixels, the average supply rate required for display is `32/1.68µs ≒ 19.05Mpixels/s`. The maximum acceptance capacity at a write cycle of 7 ns is approximately 142.86 M pixels/second, but in practice, waits occur due to image completion, ownership return, and input bubbles. The RAM capacity is `2*8*4*3=192` bytes.

There are three configurations: 8×4 at 7 ns/20 ns, 7×3 at 29 ns/17 ns, and 1×1 at 11 ns/19 ns, and the initial phase of each pixel clock is also shifted. After the second frame completion, an upper-capped input pause of approximately two display frames is inserted. It is confirmed that the previous frame can be repeated and displayed during periods where the average supply is insufficient. This is distinguished from the requirement to always supply a new image every display frame.

Since the input uses a valid/ready scheme that allows stopping, completed frames can be displayed sequentially without being dropped. When connecting devices such as cameras that cannot stop, separate queue capacity and frame discard policies are required. Two frame buffers cannot absorb an arbitrary difference in producer and consumer rates indefinitely.

## Independent judgment and saved images

[model.py](model.py) creates a 4-frame RGB image using Python integer arithmetic. The TB saves the actually accepted inputs to `trace.csv.accepted` and all displayed clocks to `trace.csv`. Python compares the number and order of accepted inputs, packets, DE/HSYNC/VSYNC derived from an independent coordinate counter, and all valid pixels. The DUT's display address is not treated as the correct answer.

Simply swapping frame numbers does not constitute passing. It requires that switching occurs only at the start of a frame, that numbers do not skip or reverse, that the entire image matches the reference image for that number, and that all four frames are displayed. Before the mid-operation reset, use different numbers and images; the four images after the reset are 65–68. Detects the inclusion of old or incomplete images.

Save `expected-65.ppm`–`expected-68.ppm` and `actual-65.ppm`–`actual-68.ppm` for each case. Visual inspection of images is auxiliary; pixel comparison determines pass/fail. Record mismatches, including seed, cycle, frame, coordinates, expected/measured RGB, clock conditions, and size, into `comparison.json`.

The four types of mutations are: switching in the middle of a frame, incorrect row stride, accepting the next frame before the ownership response, and an error where only the switching start reads from the old buffer. In [Requirements and goals](requirements.json), detect separately from normal reachability.

```sh
python3 examples/local-video-double-buffer/run.py --out artifacts/double-buffer-smoke
python3 examples/local-video-double-buffer/run.py --profile nightly --seed 42 --out artifacts/double-buffer-nightly
python3 examples/local-video-double-buffer/run.py --waves --out artifacts/double-buffer-wave
python3 -m unittest discover -s examples/local-video-double-buffer/tests -v
```

smoke runs 3 configurations × 1 seed, and nightly runs 3 configurations × 3 seeds, executing each case for 20 display frames. JUnit reports 12 smoke cases and 18 nightly cases. There are five self-tests. PPM and waveforms are in `fast-writer/seed17/`, etc. In VCD, trace `request_toggle`, `ack_toggle`, `write_bank`, `show_bank`, `x/y`, and display output. There is a delay between drawing completion and display start; do not assume a fixed input-to-output delay.

## Files and verification scope

[video_double_buffer.sv](rtl/video_double_buffer.sv) handles RAM ownership and display control, [video_double_buffer_tb.sv](tb/video_double_buffer_tb.sv) handles input and display recording on a different clock, [model.py](model.py) handles image generation and comparison, and [run.py](run.py) handles regression. Reuse [Component of synchronous-RAM-type FIFO](../local-sync-ram-fifo/rtl/memory_reset_sync.sv) for reset synchronization.

Smoke and nightly were executed on 2026-11-20 with the Icarus Verilog 14.0 development version. Record the exact version and results in [Run record](../../PROVENANCE.md#memory-integration-four). Bank and frame numbers are multi-bit mailboxes that are stabilized from request to response. During implementation, CDC static analysis, handling of synchronizing FFs, arrival and hold constraints for stable data, RAM collision conditions, synthesis results, and STA are verified separately. RTL PASS does not prove metastability tolerance. Execution with DDR, PLL, HDMI, actual RAM macros, and other simulators has not been verified.
