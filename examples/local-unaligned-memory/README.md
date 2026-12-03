# Splitting unaligned accesses and converting endianness

[日本語](README.ja.md)

[RAM port comparison](../local-ram-ports/README.md) handles accesses that are not aligned to word boundaries and are rejected. Convert byte address requests to a maximum of two accesses to a 32/64-bit synchronous RAM, and verify data, byte enables, endianness, mid-operation errors, and resets. It is also included in [Entry point for the four lessons](../local-memory-common/README.md).

## Address and data examples

Write a 4-byte value `0x11223344` to address `0x03` in a 32-bit RAM. For little endian, write `44 33 22 11` sequentially to byte addresses `0x03～0x06`. The byte enable for RAM Word 0 is `1000`, and for Word 1 is `0111`. Retain other bytes.

For big endian, write `11 22 33 44` to the same byte address. The big endian setting in this example changes the mapping between the request value and the contiguous byte sequence, without changing the physical lane numbers inside the RAM. Lane 0 of the RAM always holds `[7:0]` of the word data. The lower `8*req_size` bits of the request data represent the value; bits above that are unused.

The Python reference uses a separate byte-addressed array. It does not truncate addresses to word boundaries. In addition to reading back the written size, all words are read again. The checks also detect a lane mix-up shared by the write and read paths, which a simple write-then-read-back test can miss.

## Contracts for requests, responses, and errors

- `DATA_W` is 32/64, default 32, depth is 16 words. The upstream interface uses a 16-bit byte address. The RAM interface uses a word index. The base is 0.
- `req_size` is 1 to the number of bytes in a word. It handles not only 1, 2, 4, and 8 bytes, but also 3 and 7 bytes. It errors out requests for size 0, sizes exceeding the word width, or transfers that do not fit entirely within the RAM before issuing them to the RAM.
- Latch the request on the rising edge of `req_valid && req_ready`. It accepts the response on `rsp_valid && rsp_ready`. Hold data and errors during response pause, and wait for the next request.
- The RAM is single-port with synchronous read. Issue a one-word access at `ISSUE`, collect the read value at `WAIT_DATA`, and process the next word if necessary. Write operations retain unselected bytes via byte enable.
- `fault_second` is a verification-only hook that holds upon acceptance. If enabled, do not issue the second word of a crossing-boundary request to the RAM; instead, return an error. It does not affect requests that complete in one word.
- The two-word write is **It is not atomic**. Even if the second half fails, the successful portion of the first half remains; no rollback occurs. A read error sets the entire response data to 0.
- Synchronous active-low reset discards pending operations and responses. The RAM retains its contents. Resetting after a 1-word write leaves that portion written. No native RAM accesses are issued during reset.

This is a textbook-specific byte-access interface. This is not an example claiming compliance with all unaligned accesses of AXI or AHB. This configuration allows learning transfer splitting and error contracts independently.

## Verification items

Exercise every starting offset and valid size, transfers that stay within or cross a word boundary, both byte orders, 32- and 64-bit words, both address limits, out-of-range and invalid-size requests, an error on the second access, reset after the first access completes, stalled responses, and random accesses. After the upstream request is accepted, change the input values and check that the circuit uses the values it captured at acceptance.

It cross-checks not only data but also the actual number of native RAM accesses. Invalid requests occur 0 times, normal splits occur 2 times, and requests with half errors occur 1 time. The intentional error in the second half is reported as `EXPECTED_LIMITATION`. The test then reads back all RAM to determine which data was retained.

The four mutations ignore the byte offset, ignore big-endian mode, ignore byte enables, or omit the second access of a split transfer. Normal reachability of [Requirements and goals](requirements.json) and mutation detection are counted separately.

```sh
python3 examples/local-unaligned-memory/run.py --out artifacts/unaligned-smoke
python3 examples/local-unaligned-memory/run.py --profile nightly --seed 42 --out artifacts/unaligned-nightly
python3 examples/local-unaligned-memory/run.py --waves --out artifacts/unaligned-wave
python3 -m unittest discover -s examples/local-unaligned-memory/tests -v
```

smoke uses 4 configurations × 1 seed; nightly uses 4 configurations × 3 seeds. Random operations added to fixed tests use 24/96 pairs per seed, and after each write, the target and all words are cross-checked. JUnit reports 14/22 cases. There are 4 self-tests. Waveforms are traced using `w32-little/seed17/trace.vcd`, `base`, `progressed`, `native_address`, `native_strb`, and responses.

## Files and verification scope

[unaligned_memory.sv](rtl/unaligned_memory.sv) splits unaligned accesses, [byte_word_ram.sv](rtl/byte_word_ram.sv) implements synchronous RAM with byte enables, [model.py](model.py) is the independent reference model, [unaligned_memory_tb.sv](tb/unaligned_memory_tb.sv) is the self-checking testbench, and [run.py](run.py) runs the regression.

Smoke and nightly were executed on 2026-11-20 with the Icarus Verilog 14.0 development version. For the exact version and evidence, refer to [Run record](../../PROVENANCE.md#memory-integration-four). Specific RAM macros, AXI bursts, cache coherency, multiple in-flight requests, and atomicity of split writes are out of scope. Execution on other simulators and post-implementation timing are unverified.
