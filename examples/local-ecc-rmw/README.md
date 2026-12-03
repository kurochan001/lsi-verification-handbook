# Partial writes and read-modify-write in ECC RAM

[日本語](README.ja.md)

Write some bytes using byte enable to SECDED RAM with 32/64-bit data. This lesson combines word-level ECC with byte-level updates, starting from [8-bit ECC memory example](../local-ecc-memory/README.md). Proceed from [Entry point for the four lessons](../local-memory-common/README.md) to related examples.

## Rewriting only the data is insufficient.

For example, if only the first byte of `0x11223344` is updated with `0xAA`, the data becomes `0x1122AA44`. Update the ECC check bits to the values corresponding to this new word as well. In this example, partial writes are implemented as "synchronously read the old word → correct a 1-bit error if necessary → modify the specified byte → recalculate ECC → write back". [OpenTitan SRAM controller](https://opentitan.org/book/hw/ip/sram_ctrl/doc/theory_of_operation.html) also describes partial-write Read-Modify-Write for updating word integrity bits.

The RTL state is `IDLE → READ → DECODE → WRITE → RESPONSE`. Accepting another request in the middle may cause the read old value to become stale, risking loss of the new write. This example makes other requests wait from request to response acceptance. The TB issues a subsequent request to a different byte of the same word and verifies that both updates remain after waiting for the first response.

## Interface and contract

- `DATA_W` is 32 or 64, default 32. The depth is 8 words by default, and the regression also uses a depth of 8. The address is the RAM word number. A 32-bit data word has a 39-bit codeword, and a 64-bit data word has a 72-bit codeword.
- On a rising clock edge with `req_valid && req_ready`, the circuit accepts the direction, address, data, and strobes. `req_strb[0]` selects `req_data[7:0]`. The transmitter holds pending requests.
- If all bytes are valid, it rewrites the entire word and ECC without reading the old value. A write with all strobes low receives a normal response, changes no data, and leaves any fault in place.
- If the old value of a partial write has a 1-bit error, correct it, apply the change, and return `rsp_corrected=1`. If the old value has a 2-bit error, return `rsp_uncorrectable=1` and `rsp_error=1` without modifying the stored value. For a full-word write, the new codeword replaces the old value even if it is uncorrectable.
- Reads return corrected data. After a single-bit error, the circuit writes the corrected value back to memory. Response data for uncorrectable errors is 0. Response data for writes is also 0.
- During `rsp_valid && !rsp_ready`, data and all status are held. The next request is accepted only after the response has been accepted.
- It discards control and pending requests with synchronous active-low reset. It does not reset the RAM array. The initial content is unspecified, so the TB writes each word correctly before using it. A partial write aborted before commit has no effect.

Background scrubbing starts only when idle. The priority at the same edge is: reset → test injection → normal request → scrub start. It does not interrupt an already started operation midway. Since the normal request and repair contend for the same port, proceed to the next only after completing one. The scrubber visits every word and writes back corrected data only for correctable errors.

## Expected values independent of faults

In `inject_valid && inject_ready`, XOR `inject_mask` once into **Actual codeword memory** of the specified word. This method does not apply a temporary mask to the data output. Injection is a verification hook; it is accepted only during idle and is distinguished from normal requests. The SEU model for normal operation is a 0/1 inversion. Persistent stuck-at and arbitrary multiple faults are out of scope for this material.

[model.py](model.py) holds a fault-free byte array and a separately managed set of fault locations. Derive expected values from the contract of correcting 1-bit errors and rejecting 2-bit errors; do not use the RTL syndrome or decoded data as the ground truth. Update the fault set during normal writes and repairs to prevent unintended accumulation of faults.

## Tests and intentional misimplementations

The tests cover every byte lane, zero write strobes, a single-bit flip at every codeword position, representative two-bit flips, repair on read, periodic scrubbing, contention with foreground requests, a subsequent request to the same word, reset during RMW, output backpressure, and seeded random cases. Map requests and mandatory goals to [requirements.json](requirements.json). Isolate single faults via repair or full-word rewrite.

The four mutations are: overwriting non-selected bytes, failing to recalculate ECC, missing correction notifications, and overwriting partial writes with old values when scrubbing is enabled. Detect them separately from normal tests. In self-tests, also verify that diagnostics applying unknown values to internal held values are rejected by four-value comparison. Diagnostics injecting X are not called physical SEUs.

One directed test injects a correctable fault into each of the 8 words, runs one full scrub pass, then reads every word and checks that no correction is reported. After correction writeback, resetting the scrub address to 0, failing to advance it, or skipping an address reduces the number of words repaired in one complete pass. The readback detects these faults. Testbench timeouts are reported with a separate label (`ECC_RMW_TIMEOUT`). Executions where the circuit halts due to a mutation are not counted as expected detections.

```sh
python3 examples/local-ecc-rmw/run.py --out artifacts/ecc-rmw-smoke
python3 examples/local-ecc-rmw/run.py --profile nightly --seed 42 --out artifacts/ecc-rmw-nightly
python3 examples/local-ecc-rmw/run.py --waves --out artifacts/ecc-rmw-wave
python3 -m unittest discover -s examples/local-ecc-rmw/tests -v
```

Smoke uses 2 configurations × 1 seed; nightly uses 2 configurations × 3 seeds. Random operations added to fixed tests are 32/128 sets per seed; JUnit has 10/14 items. There are 7 self-tests. Waveforms include `width32/seed17/trace.vcd`, etc., and trace `state`, `read_word`, `write_word`, request/response, and scrub signals. First confirm injection success and correction notification, then verify that subsequent re-reads are correct without correction.

## Files and verification scope

[ecc_rmw_ram.sv](rtl/ecc_rmw_ram.sv) covers RAM, encoding, decoding, and serialization control; [ecc_rmw_tb.sv](tb/ecc_rmw_tb.sv) covers input and post-NBA judgment; [run.py](run.py) is the regression plan. For the common execution environment and evidence, refer to [Shared procedure](../local-memory-common/README.md).

Smoke and nightly were executed on 2026-11-20 with the Icarus Verilog 14.0 development version. Record the exact version and results in [Run record](../../PROVENANCE.md#memory-integration-four). Execution on other simulators, synthesis to specific SRAM macros, physical timing, ECC failure rates, and scrub cycle design are unverified. For faults affecting three or more bits, neither correction nor detection is guaranteed.

On 2026-11-21, it filled in test gaps found during review. Earlier fixed tests injected only one correctable fault per sweep. The smoke and nightly suites therefore passed even when the circuit incorrectly returned the scrub address to zero after writing back a correction. By adding a procedure to inject faults into all words, we verified that three types of errors—returning the address to 0, not advancing, and skipping one—fail in smoke when using a working copy of the RTL. Every self-test run checks that it detects the fault that incorrectly resets the address to 0. The number of JUnit cases remains unchanged.
