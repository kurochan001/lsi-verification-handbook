# Sensor packet reception, lane merging, header ECC, payload CRC, and frame and line ordering

[日本語](README.ja.md)

The image sensor receiver includes a layer that reassembles byte streams arriving across multiple lanes into a single lane, performs error correction on packet headers, verifies pixel rows with CRC, and monitors frame and line ordering. This example is a simplified teaching model of that layer.

**The format is defined uniquely by this teaching material.** This is not an implementation of a specific standard and makes no claims of compatibility with any standard. It does not handle byte synchronization, the physical layer, or electrical states.

Common verification pitfalls include the following points.

- **Lane merging**: Arrival times vary per lane. Determine the range for absorbing skew and the notification method when exceeding that range, and test both sides of the boundary.
- **Header error correction**: Not only report that a 1-bit error has been corrected, but also verify that the corrected value is used. Errors that incorrectly correct 2-bit errors are not visible with normal inputs.
- **Post-error behavior**: Use a separate scenario for each error to check how much incoming data to discard after a packet with an unreliable length and how to terminate an open frame.
- **Ordering rules**: Since there are many rules, maintain one scenario that violates only that rule for each rule.

The positioning is in [Bus protocol verification guide](../../docs/method/bus-protocol-verification.md) and [Image processing verification](../../docs/method/image-processing-verification.md). Other examples handling frame error detection include [Frame reception and retransmission](../local-network-echo/README.md) and [Link with CRC, acknowledgments, and retransmission](../local-retry-link/README.md).

## Specification

[`sensor_packet_rx.sv`](rtl/sensor_packet_rx.sv) is the target. The parameters are the number of lanes `LANES` and the maximum number of words per pixel row `MAX_LINE`.

### Lane

| Signal | Behavior |
| --- | --- |
| `lane_active[i]` | Lane i is in the middle of a burst. One burst, with one interval of 1 per lane |
| `lane_valid[i]` and `lane_data` | If `lane_active` is 1 and `lane_valid` is 1, receive 1 byte. Ignore `lane_valid` while `lane_active` is 0. A single lane does not send faster than 1 byte per `LANES` clock. |

- The first byte sent by each lane in a burst is the synchronization byte `0xB8`.
- The sender places the k-th byte of the byte sequence into lane k mod `LANES`. When the number of bytes is not a multiple of `LANES`, the trailing lanes have one fewer byte.
- All lanes assert `lane_active` to 1 simultaneously for at least one clock.
- The receiver maintains a 4-byte queue per lane and, after all lanes' synchronization bytes are collected, extracts one byte per clock sequentially starting from lane 0. The burst ends when the next lane to be read is empty and `lane_active` is low.
- Do not start the next burst until the receiver sees the end of the burst.

In the following cases, report a lane error (`err[5]`) and discard inputs until all lanes become quiet.

| Cases | Example |
| --- | --- |
| The first byte is not a sync byte | |
| The queue is full | The skew between lanes is too large |
| All lanes became quiet while some lanes did not send a sync byte | Lanes that did not start |
| `lane_active` on a completed lane went high again | The next burst is too early |
| At the end of the burst, there are remaining bytes in other lanes, or there is a lane whose `lane_active` is high | Lane length mismatch |

### Packet

The header is 4 bytes.

| Byte | Description |
| --- | --- |
| 0 | Type. If bit 5 is 1, the payload and CRC follow |
| 1, 2 | 16-bit number (little-endian). Byte count for packets with payload, otherwise the number. |
| 3 | The lower 6 bits are the header check bits. The upper 2 bits are 0. |

| Type | Value | Meaning of the number. |
| --- | --- | --- |
| Frame start. | `0x00` | Frame number. |
| Frame end. | `0x01` | Frame number. |
| Line start | `0x02` | Line number (starting from 0 for each frame) |
| Line end | `0x03` | Line number |
| Pixel row | `0x2A` | Number of pixels. 1 or more and `MAX_LINE` or less |
| Others | | Skip according to length and assert `pkt_ignored` for one clock cycle |

- **Check bits** is a code that corrects 1-bit errors and detects 2-bit errors for 24 bits. Place the 24 data bits in order in the non-power-of-two positions from 1 through 29 of the codeword. Put the Hamming parity bits at positions 1, 2, 4, 8, and 16. The sixth check bit carries overall parity.
- Correct 1-bit errors (including errors in the check bits themselves) and output `hdr_fix`. For all other cases (2-bit errors, errors pointing to non-existent positions, or the upper 2 bits not being 0), notify of a header error (`err[0]`) and discard the remainder of the burst because the length cannot be trusted.
- **Payload CRC** is 16 bits wide and uses the polynomial x^16 + x^12 + x^5 + 1. Process data least significant bit first, initialize to `0xFFFF`, and apply no final inversion. Transmit the least significant byte first. The target is only the payload.

### Output

All outputs are registers and are 0 on meaningless clocks.

| Signal | Behavior |
| --- | --- |
| `pix_valid`, `pix_data`, `pix_first`, `pix_last` | Output one pixel per clock from the received line in the order they arrived. Output without waiting for the CRC. |
| `row_done` and `row_ok` | Output `row_done` on the clock following receipt of the line CRC. `row_ok` indicates that the CRC matches. |
| `frame_start`, `frame_end`, and `evt_num` | Frame start and end. `evt_num` is the frame number. |
| `frame_clean` | Simultaneous with `frame_end`. No error was reported between the start and end of the frame |
| `hdr_fix` and `pkt_ignored` | Corrected the header / skipped unsupported types. |
| `err[5:0]` | From most to least significant bit: lane error, truncated packet, word-count error, ordering error, CRC error, header error |

Pixels are output only on the first line after line start, when the word count is between 1 and `MAX_LINE` inclusive, and matches the word count of the first line accepted in that frame. Lines with word count errors (`err[3]`) or order errors (`err[2]`) are skipped without outputting pixels.

Order errors are as follows:

| Packet | Cases that result in an error | After that |
| --- | --- | --- |
| Frame start. | Received within the frame | Start a new frame (does not become a clean frame) |
| Frame end. | Outside the frame / within the line / number differs from the start | If outside the frame, do nothing. Otherwise, end the frame |
| Line start | Outside the frame / within the line / number is not a continuation | Ignore the previous two. If only the number is incorrect, start the line |
| Line end | Outside a line, no rows present, or incorrect number | Ignore if outside the line. Otherwise, end the line |
| Pixel row | Outside the line / second on the same line | Skip |

If the burst ends in the middle of a packet, it notifies that the packet ended prematurely (`err[4]`). The reset is synchronous and discards all states.

## Independent expected results

[`model.py`](model.py) generates the expected values. The circuit is written as follows.

| Part | Circuit | Model |
| --- | --- | --- |
| Header check bits | XOR with the parity mask (constant) | Generated by examining each position of the codeword one by one |
| Header decoding | Case distinction based on the syndrome and overall parity | Search for a value that becomes a codeword by inverting any one of the 30 bits. Correct if exactly one |
| CRC | Shift by 1 bit | Table of 256 entries |
| Packet | State machine operating one byte at a time | Buffer one packet's bytes and retrieve by position |
| Lane | Queue and round-robin | **Same structure** |

Only the lane layers share the same structure (extracting per-lane queues in order). This is because the timing of the expected output is determined by which clock extracts which byte. Self-tests perform the independent verification of this part. Provide the allowable deviation across all lanes and all clock counts, and verify that the resulting pixel sequence matches the sent frame.

There are two external references. The CRC matches the publicly disclosed check value (`0x6F91` for `123456789`). The header code has minimum Hamming distance four. The exhaustive check examines all 2,324 data words of weight one through three and confirms that every resulting codeword has weight at least four. Self-tests also cross-check that the circuit's mask and position table match the definitions based on position by reading the circuit source.

## Stimulus

Testbench [`sensor_packet_tb.sv`](tb/sensor_packet_tb.sv) reads one vector row per clock and compares all outputs on every clock using `!==`. Indeterminate outputs are failures.

The fixed scenario (`boundaries`) is a collection of scenes. For each scene, write "this output must appear," "types of errors that may be reported," and "outputs that must not appear"; if the model's result does not match, raise an error at the planning stage. The runner verifies each time that the scene produces the intended effect.

| Category | Scenario |
| --- | --- |
| Lane | No skew, with skew, maximum absorbable skew (queue exactly full), skew one clock cycle larger than that (overflow), sync byte error, length mismatch, lane that does not start, strobe without `lane_active`, next burst too early, byte count not a multiple of `LANES`, burst of multiple packets |
| Header | No errors, one-bit error in each of the 24 data bits, one-bit error in each of the 6 check bits, 10 combinations of two-bit errors, two errors pointing to non-existent positions, violation of the upper two bits, header ended prematurely |
| Row | Matching CRC, separate errors in a pixel and in either CRC byte, word counts of zero, one (the minimum), the maximum, and one above the maximum, inconsistent word counts within a frame, and lines ending partway through a pixel or CRC |
| Order | One scene per table rule (13 scenes) |
| Frame | Frames corrupted by CRC errors, frames corrupted by lane, mid-stream termination, and header errors |
| Others | Skipping unsupported types (no payload, with payload, length 0), reset in the middle of a packet |

To find the lane-skew threshold, send one frame of three lines in a single burst and delay only lane 0. Overflow begins with a delay of 8 clocks at `LANES`=2 and 16 clocks at `LANES`=4. The fixed scenario uses the value just before that one and exactly that value.

Random scenes (`random-seedN`) mix bit inversion, packet loss/duplication/reordering, synchronization byte errors, extra bytes, lanes that do not start, intervals that are too short, truncation, and mid-stream resets, based on correct frames.

### Connection to the image pipeline

The first two frames of the fixed scenario stream pixels to the existing [Sobel filter](../local-image-sobel/README.md) ([`sobel_stream.sv`](../local-image-sobel/rtl/sobel_stream.sv)). The testbench connects `pix_valid` and `pix_data` of this layer to the filter inputs. The files of the existing example are unchanged.

- Since this layer cannot stop the sender, if the filter cannot accept pixels at the pixel output clock, it fails with `SP_PIPE`.
- Cross-check the number of filter outputs and the weighted sum by position against the results of the Sobel example model (calculated from the frame array).

## Requirements and goals

There are 7 requirements, and the target is 44 items ([`requirements.json`](requirements.json)). Both configurations reach all targets with only the fixed scenario.

| Requirement | Description | Goals |
| --- | --- | --- |
| SP-LANE | Merging, skew absorption, and lane errors | 12 |
| SP-HEADER | Correction and unusable headers | 6 |
| SP-PACKET | Skipping unsupported types | 2 |
| SP-ROW | Pixel rows, word count, CRC, and mid-stream termination | 7 |
| SP-SEQUENCE | Frame and line ordering, clean frames | 15 |
| SP-RESET | Mid-process reset | 1 |
| SP-PIPELINE | Connection to the Sobel pipeline | 1 |

Of the goals, 42 are scenario labels placed on rows where the plan checks the intended effect. The testbench generates the other two from observed circuit behavior: the queue became full, and the pipeline finished emitting a frame.

## Deliberate implementation faults

| Mutation | Description | Detection label |
| --- | --- | --- |
| 1 | Shift in the position of corrected bits | `SP_FRAME` |
| 2 | Treat as a header that can use a 2-bit error | `SP_ERROR` |
| 3 | The CRC initial value is 0 | `SP_ROW` |
| 4 | At the end of the burst, do not restore the lane extraction order | `SP_ERROR` (2 lanes), `SP_FRAME` (4 lanes) |
| 5 | Accepts a row packet outside an active image line | `SP_ERROR` |
| 6 | Accept a word count of maximum + 1 | `SP_ERROR` |
| 7 | Do not notify of a packet that ended prematurely | `SP_ERROR` |
| 8 | Do not notify of a queue overflow | `SP_ERROR` |
| 9 | Even if there is a CRC error, terminate as a clean frame. | `SP_FRAME` |
| 10 | Do not notice mismatches in the number of words within the frame. | `SP_ERROR` |

For mutation 4, the first differing output varies depending on the number of lanes, so the expected labels are separated by configuration.

## Run the example

```sh
python3 examples/local-sensor-packet/run.py --out artifacts/sensor-packet-smoke
python3 examples/local-sensor-packet/run.py --profile nightly --out artifacts/sensor-packet-nightly
python3 -m unittest discover -s examples/local-sensor-packet/tests
```

The configurations are `lanes2` (2 lanes, maximum 8 pixels, pipeline 5×4) and `lanes4` (4 lanes, maximum 6 pixels, 6×3). Smoke has 40 operations with 1 random seed; nightly has 120 operations with 3 seeds. JUnit has 26 smoke cases and 30 nightly cases (fixed 1 per configuration, 1/3 random, 10 mutations, 1 judgment). `--configuration`, `--seed`, `--iterations`, `--demo-bug 1..10`, `--iverilog`, `--vvp`, and `--timeout` are the same as [Shared runner](../local-common/README.md).

Each vector row packs the input, expected output, and tag into three hexadecimal numbers. The common runner maps inputs for all cases to `manifest.json`, so keeping them in separate columns would make the output too large.

There are 21 self-tests. The tests check the error-correcting code and CRC against their expected properties and the circuit constants. They compare pixels at allowed lane skews, exercise both sides of the skew limit, match scenario labels to coverage goals, and reject scenarios that fail to produce their intended effect. They also verify that the testbench correctly labels wrong expected values and unknown outputs, and that it detects frames the pipeline cannot accept. As in the other Icarus examples, some individual tests skip if Icarus is absent. The full self-test runner treats a skip as a failure.

## Verification scope and limitations

- The format is proprietary. It does not handle compliance with the standard, the physical layer, byte synchronization (finding the sync byte from a bit stream), the electrical state of lanes, or the mechanism to stop the sender.
- The lane layer model has the same structure as the circuit. This design lets the comparison check exactly when data is read out. Any error common to the circuit and model, such as the wrong condition for starting readout, escapes that comparison. A separate self-test verifies that all permitted lane skews produce the same pixel sequence.
- With this burst pattern (one byte per lane every `LANES` clocks), delaying only lane 0 first causes overflow at eight clocks for two lanes and 16 clocks for four lanes. A general formula from queue depth has not been derived.
- With three or more bit errors, the decoder often miscorrects the header into a different valid header. The error-correcting code cannot distinguish these cases. Only two cases pointing to non-existent positions were tested.
- `frame_clean` only indicates that no error was reported. It is not verified that the number of lines or the number of rows is the same for each frame. A frame that ends without a line start is also a clean frame if there are no errors.
- Pixels are output without waiting for the CRC. CRC errors are detected at `row_ok` and `err[1]`, so the user must discard the row. The two frames sent through the pipeline are both error-free.
- Cross-checking with the pipeline is done by the output count and weighted sum. Per-pixel cross-checking is the role of the Sobel example.
- Scene tags are attached to the model output. The fact that the circuit produced the same output is verified by per-clock comparison.
- Formal methods are not used. This example has not been run on Linux or with kirimasim.

## Verification record

Verified on 2026-11-21 with macOS arm64, Python 3.13, and Icarus Verilog 14.0 development version.

- smoke (seeds 17, 3, 99) and nightly (`--timeout 60`, seed 17) passed both configurations, reaching all 44 targets. All 10 mutations were detected in all 20 cases of the 2 configurations with the expected labels.
- 21 self-tests passed.
- For RTL with 2 configurations and 0 to 10 mutations, there were 0 warnings from `--lint-only --Wall` of Verilator 5.052.
- In the first run, the model and circuit matched on all lines of the fixed scenario and random tests.
- **Additional injected faults**: In addition to mutations, 27 small errors were intentionally introduced into the copied RTL and subjected to smoke testing. The initial fixed scenario detected 24 of them; the remaining 3 were gaps in the test. By adding scenarios, all 27 are detected by the fixed scenarios of both configurations.
  - Lane errors not contaminating the frame → Added scenarios where frames are contaminated by lane errors, mid-lane termination, and header errors.
  - Error treating strobes without `lane_active` as bytes → Added a line that asserts a strobe on an ended lane in the middle of a burst.
  - Error counting strobes without `lane_active` as synchronization bytes → Added a line with a strobe for only one lane immediately before the burst.
  - With random scenarios (seed 17, 40 operations), only 14 of the 27 are detected in both configurations. Fixed scenarios find the remaining ones.
- During design, I noticed that the handling of the next burst arriving too early was undefined, so I added the rule: 'If an ended lane starts again, it is an error.' Before adding the rule, the synchronization byte of the next burst was being captured as data.
