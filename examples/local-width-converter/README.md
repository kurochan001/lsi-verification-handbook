# AXI4-Lite width conversion from 64 to 32 bits

[日本語](README.ja.md)

Connect the new educational adapter to an independent 32-bit AXI4-Lite memory model. Capture upstream AW and W independently and convert each 64-bit read or write into downstream 32-bit accesses. Generate expected values from the Python byte memory, and cross-check lower transfers, upper responses, and the entire memory.

## Splitting 64-bit requests and aggregating responses

Buffer AW and W individually, execute the required 32-bit transfers sequentially from the lower side, and aggregate them into upper responses.

```mermaid
flowchart TD
  accTitle: Splitting 64-bit requests and aggregating responses
  accDescr: Buffer AW and W individually, execute the required 32-bit transfers sequentially from the lower side, and aggregate them into upper responses.
  A["64-bit requests: AW, W / AR"] --> H["Buffering requests and determining alignment"] --> L["Lower 32-bit accesses"] --> U["Upper 32-bit access"]
  U --> R["Aggregate RDATA or errors"] --> B["Reads respond with R, writes respond with B"]
```

The figure handles both halves. A strobe-all-zero aligned write completes without lower transfers. Two accesses are not atomic.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Write | Execute only the half with non-zero WSTRB | No access to the unnecessary half |
| Lower response error on one side | The other side also processes and returns SLVERR | The successful write remains |
| Reset in progress | Discard the pending state, keeping only the completed portion | Re-read of the same region |

## Training material contract

- Little-endian, upper 8-byte aligned, training material memory 64 bytes Reads always take two accesses
- Writes issue only half of the WSTRB as non-zero. If all strobes are zero, OKAY is acceptable without lower accesses. Unaligned accesses result in SLVERR even if the strobe is zero.
- Even if one lower access errors, the other is processed, and SLVERR is returned to the upper layer. Writes on the successful side remain and are not rolled back. Data on the read error side is 0 as specified by this lower model.
- The two downstream accesses are not atomic. The converter processes one upstream operation at a time and gives priority to a write that was already pending. AXI4 bursts, IDs, and multiple in-flight operations are not handled.
- Resets discard pending requests and responses. The contents of the lower memory are preserved. In tests that abort after the first response, it is verified by re-reading that only already-completed writes remain.

These are the scope and policies of this adapter. Refer to [Arm AXI specification](https://documentation-service.arm.com/static/5f915b62f86e16515cdc3b1c) for general rules of the entire bus.

## Checks and execution

Independently delay acceptance on the downstream AW and W channels. Run two configurations with response wait times of zero and two cycles. It requires 19 targets each, including upper AW-first and W-first based on actual acceptance edges, zero/one-side/sparse strobes, B/R holding, errors on both upper and lower sides, misalignment, resets and recovery during read/write, and four types of overlaps where the next request waits during processing (write during write/read, read during write/read). Not a full enumeration of all WSTRB values.

The four types of mutations are data upper/lower swap, strobe ignore, error masking, and RDATA change during stop. Reads require an R response, and writes require a B response. The checks compare the number of downstream transfers and completed responses with their expected counts. Extra accesses or incomplete transfers fail the run.

```sh
python3 examples/local-width-converter/run.py --out artifacts/width-converter
python3 examples/local-width-converter/run.py --profile nightly
python3 -m unittest discover -s examples/local-width-converter/tests -v
```

Use [Common preparation, options, and evidence](../local-common/README.md). Smoke adds 40 operations per seed, and nightly adds 300 operations × 3 seeds, plus a fixed 46 operations in each run. The total JUnit count for the two configurations is 14/18. The Python reference model does not use downstream response data or internal DUT state to generate expected results.

## Checks added during the overall review

Reproduced the issue where an erroneous implementation returning reads on the B channel passes, and added cross-checking between request types and response channels. Also detects errors in the reverse direction. The precedence order of AW/W is measured from the edge where VALID and READY are simultaneously asserted, not from the scheduled start time of the request. The recovery goal requires a preceding actual mid-operation reset and a successful re-read of the same region.

The upper AW, W, and AR change to values with inverted address, data, and strobe after the acceptance edge. Detects erroneous implementations that use inputs directly instead of the values held by the adapter, through cross-checking of lower transfers. Place normal B and R responses immediately before the misaligned SLVERR cases, and a write returning SLVERR immediately before the all-zero-strobe OKAY case. This prevents stale response codes from making a faulty implementation pass.

The expected memory for mid-operation writes updates only the valid strobe side executed first. The checker raises no false positive on the correct RTL even when reset follows an upper-half-only write with zeros in the lower half of WSTRB. There are 9 self-tests including these. We maintain 15 regression targets and 14/18 JUnit plans.

In the 2026-11-03 [Compatibility verification with kirimasim](../../docs/case-study-kirimasim/README.md), the testbench counter update and the `ready` observation conflicted at the same edge, causing `WIDTH_SUBDATA` in the normal circuit. We changed the counter update to a non-blocking assignment so that the DUT and the lower slave can observe the same `ready`. We reconfirmed all 15 targets and 4 types of mutations for both smoke/nightly runs on kirimasim and Icarus, and the existing 9 self-tests also passed.

## Addition of a scenario where the next request waits during processing (2026-11-21)

During review, a test omission was found. The previous testbench issued one request at a time, after the previous response had completed. As a result, it could not detect the error where the adapter received the next request while processing.

It was modified to allow a single vector to hold a second operation to the same address. The testbench issues the second request immediately after receiving the first request from the adapter, and holds it until it is accepted. When the first response is issued, the number and completion count of the first lower-level transfers are cross-checked, and subsequent lower-level transfers are cross-checked against the second request's content. If the second request was never queued, it fails with `WIDTH_OVERLAP`. Add 10 operations to the fixed scenario. In random testing, append a second request to about 40% of the operations.

It was verified that the fixed scenario detects the following error in the working copy of the RTL.

| Fault | Result |
| --- | --- |
| Remove the in-processing condition from `s_wready` (overwrite in-processing data) | `WIDTH_SUBSTRB` |
| Remove the in-processing condition from `s_arready` (discard received AR) | `WIDTH_TIMEOUT` |
| Invert `m_rready` (respond to the upper layer before finishing receiving the lower R) | `WIDTH_SUBCOUNT` |

Both of the following also pass this test. Neither violates AXI rules, and the results from the upper layer's perspective remain unchanged, so no additional checks are added.

- Remove the in-processing condition from `s_awready`: receive and hold only AW first during in-processing. W is not received, so it does not affect in-processing writes.
- Tie `m_bready` high: the downstream B response can arrive only after the AW and W handshakes have both completed. At that point, the adapter is always in a response-waiting state.

The cycles themselves that issue the lower `m_bready` and `m_rready` are not checked. What is verified is the content, count, and completion of the lower transfer, and the upper response. The JUnit count (14/18) and self-test count (9) remain unchanged. The target changed from 15 to 19, and the fixed operations changed from 36 to 46. With the Icarus Verilog 14.0 development version, the two configurations of smoke and nightly (seeds 17 and 5), and smoke seeds 3 and 99 passed. Not executed in kirimasim.
