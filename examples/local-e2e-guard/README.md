# Unit verification of automotive end-to-end communication protection

[日本語](README.ja.md)

Checks CRC, Data ID, and sequence number, and passes only valid requests to the ready/valid output. See [Automotive verification guide](../../docs/method/automotive-verification.md) and [Small ECU](../local-automotive-ecu/README.md), which integrates this block.

## Protected boundary

```mermaid
flowchart LR
  accTitle: Input and output of automotive communication protection
  accDescr: The checker validates each fixed-length frame in CRC, Data ID, and sequence-number order and sends valid payloads to a one-entry output queue.
  F["48-bit received frame"] --> C["Checks CRC, Data ID, and sequence"]
  C -->|&quot,Normal&quot,| Q["A single output queue"]
  C -->|&quot,Unauthorized&quot,| E["Discard and notify reason"]
  Q -->|&quot,ready/valid&quot,| A["Downstream control processing"]
  X["reset/flush"] --> Q
  X --> C
```

Learn payload protection after CAN and other reception processing, **Training material-specific format**. The example implements neither a CAN controller nor CAN CRC, arbitration or bit stuffing. It also does not implement a specific AUTOSAR E2E profile.

| Item | Training material specification |
| --- | --- |
| Input | 48 bits: 16 bits Data ID from the top, 8 bits counter, 16 bits payload, 8 bits CRC |
| CRC | CRC-8/SAE-J1850 uses poly=0x1D, init=0xFF, xorout=0xFF, with no bit reflection. Calculate from the top 5 bytes starting with the most significant byte. |
| Order | Expect 0 after reset/flush, and increment by 1 only on successful acceptance. After 255, it is 0. |
| Acceptance. | Inspect one frame with `in_valid && in_ready`. While waiting, the transmitter holds the frame. |
| Output | Present the normal payload starting from the next cycle. Hold value and valid during output wait |
| Concurrent processing | Output reception and next input reception are simultaneously possible. At most one incomplete normal output |
| Invalid input | Notify reasons 1/2/3 in priority order of CRC→Data ID→sequence, and do not advance the expected counter |
| Initialization | An asynchronous active-low reset or a synchronous flush clears the output and the ordering history. Flush takes priority over a transfer |
| Configuration | Two configurations with Data IDs 0xA12F and 0x35C9 |

`accepted` indicates that an item passed the checks and entered the queue. It is distinct from the number of outputs accepted downstream. `rejected` and `reject_code` notify only for one cycle immediately after the edge that accepted the input.

## Expected values and tests

The RTL computes CRC using bitwise LFSR operations, while Python computes CRC using polynomial remainder calculation. Also test the known `123456789`→0x4B case independently. Model the output queue at transaction level. Derive its expected contents independently of counters inside the DUT.

- Normal continuous transfer, wraparound from 255 to 0, and 0 or maximum payload.
- Single-bit flips at all 48 bit positions within the frame, different Data IDs with correct CRC, and priority of multiple errors (CRC and ID, ID and sequence number).
- Duplicates, omissions, and out-of-order sequence numbers; re-acceptance of valid sequence numbers after invalid input; rejection of non-zero sequence numbers immediately after initialization.
- Input/output backpressure, simultaneous swapping, cancellation of incomplete outputs via reset/flush, and resumption from sequence number 0.
- Add random stimulus to the directed tests: 200 cycles with one seed for smoke and 1,500 cycles with each of three seeds for nightly.

Achieve [4 requirements and 17 targets](requirements.json) completely for each configuration, and cross-check all observations and completion counts. `reset/restart` counts only resumption from reset/flush after accepting a valid frame. The initial reset at startup is not counted. Each configuration detects five mutations. Three omit the CRC, ID, or sequence check, one accepts a frame incorrectly while stalled, and one fails to reset the expected sequence number on flush. Anomalies other than the specified checker and build failures are not counted toward the expected detections.

## Execution and recording

```sh
python3 examples/local-e2e-guard/run.py --out artifacts/e2e-smoke
python3 examples/local-e2e-guard/run.py --profile nightly --out artifacts/e2e-nightly
python3 -m unittest discover -s examples/local-e2e-guard/tests -v
```

Use Python 3.10 or later and [Fixed version Icarus](../../tools/ENVIRONMENT.md). Smoke runs perform 24 checks and nightly runs perform 28. The default seed is 17; nightly is 17/18/19. Use a new output directory for each run.

In addition to `manifest.json`, `summary.json`, JUnit, and reachability goals, save the hashes of generated inputs, expected values, and source, records of compilation and execution, and VCD and `trace.csv` for each test. The counts require `inputs=validated+rejected` and `validated=retired+cancelled`, and also verify that the output queue is empty at the end. `checks` is the number of cycles in which comparisons were completed.

In the 2026-11-21 review, it was found that the checks for output hold (`E2E_HOLD`) and `out_valid` at termination were written in a way that passes when the value is X (using `!=` and boolean evaluation). Fixed `!==` to not miss X, and confirmed that smoke, nightly, and self-tests pass. The count does not change.

After a loss, the link does not resynchronize automatically. The sender and receiver must coordinate initialization to return to sequence number 0. Old frames spanning 8-bit wraparounds or initialization cannot necessarily be identified by sequence number alone. CRC and counters do not substitute for cryptographic sender authentication such as SecOC. AUTOSAR Profile 1 differs in the handling of counter ranges, placement, and CRC.

When evaluating automotive reliability, combine this communication check with evidence such as operating environment, duration, failure and degradation of actual components, and manufacturing quality. Even if this example detects corruption or sequence anomalies, it does not mean that the failure rate or lifespan of actual components has been measured. See [Roles of reliability and functional safety](../../docs/method/automotive-verification.md#reasons-for-prioritizing-reliability-in-in-vehicle-systems).
