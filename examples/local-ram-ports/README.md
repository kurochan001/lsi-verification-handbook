# Verifying RAM port configurations and word/byte addressing

[日本語](README.ja.md)

This is a SystemVerilog execution example for single port, 1 Read/1 Write, and true dual port. Not only port usage differentiation, but **Word address and byte address conversion, byte enable, same-address conflicts, synchronous read timing** self-verifies. Can be used together with [Address map](../local-address-map/README.md) and [Loads and stores](../local-load-store/README.md).

The following instructional material, [Four examples: ECC partial write, image double buffer, synchronous RAM-type FIFO, and unaligned access](../local-memory-common/README.md), is provided.

## How to run

Use Python 3, Icarus Verilog, and vvp, and run from the repository root. No external Python packages are required. Use a new output directory for each run.

```sh
python3 examples/local-ram-ports/run.py --out artifacts/ram-ports-smoke
python3 examples/local-ram-ports/run.py --profile nightly --seed 17 --out artifacts/ram-ports-nightly
python3 examples/local-ram-ports/run.py --waves --out artifacts/ram-ports-wave
python3 -m unittest discover -s examples/local-ram-ports/tests -v
```

Smoke tests consist of 38 JUnit assertions, and nightly tests consist of 62 JUnit assertions. Verify the normal tests and target reachability for each of the 12 standard configurations, detection of 12 types of erroneous implementations, and whether the tools and source have been updated. Normal tests include fixed cases and seeded random sequences; nightly increases the random portion from 96 to 384 cycles and the number of seeds from 1 to 3. Fixed cases are not omitted in either case.

## Distinguish between the 3 types of RAMs.

| Configuration | Meaning of this example | Operations possible in 1 clock |
| --- | --- | --- |
| Single port RAM, 1RW | Port A has 1 port for shared read and write | It is either 1 read operation or 1 write operation |
| 1 Read/1 Write RAM, 1R1W, Simple dual port | A is write-only, B is read-only. | One write and one read to different addresses can be performed simultaneously. |
| True dual port RAM, 2RW | Both A and B support read and write operations. | Two reads, two writes to different addresses, and one read plus one write are supported. |

The meanings of "Dual port", "2PRAM", and "2P" vary by project or macro, so **Verify the R/W capability of each port**. This textbook uses them with the meanings in the table above. All initial versions use a single clock. The number of ports and the number of clocks are independent axes; dual port does not necessarily mean asynchronous. For examples using different clocks, refer to [Asynchronous FIFO](../local-async-fifo/README.md) or [Image pipeline](../local-video-async/README.md).

```mermaid
flowchart LR
  accTitle: Convert Word and Byte requests to RAM word numbers.
  accDescr: Check the address units, alignment, and full range of A and B requests, then convert to word numbers. Verify port capabilities and conflicts, then pass to the selected RAM configuration. The reference model uses independent byte arrays.
  A["A/B requests <br/> Word number or byte address"] --> D["Check range and alignment on the full address <br/> Convert to a RAM word index"]
  D --> C["Verify port capabilities and conflicts"]
  C --> S["Single port / 1R1W / 2RW"]
  S --> Q["Synchronous read, response, and error"]
  I["Same request sequence"] --> M["Python independent byte array"]
  M --> V["Cross-check every cycle"]
  Q --> V
```

## Created files

| File | Role |
| --- | --- |
| [ram_sp.sv](rtl/ram_sp.sv) | Single port shared for read and write Holds read output during writes |
| [ram_1r1w.sv](rtl/ram_1r1w.sv) | Has independent write and read ports |
| [ram_tdp.sv](rtl/ram_tdp.sv) | Supports read/write on both ports and rejects valid dual writes to the same word |
| [ram_address_adapter.sv](rtl/ram_address_adapter.sv) | Handles Word/Byte conversion, alignment, range checking, and byte enable |
| [ram_ports_top.sv](rtl/ram_ports_top.sv) | Selects RAM configuration with a common request/response format and rejects unsupported operations |
| [ram_ports_tb.sv](tb/ram_ports_tb.sv) | Checks input/response, read latency, hold, collisions, and data for all cycles |
| [model.py](model.py) | Generates independent byte array models and fixed/random stimuli |
| [run.py](run.py) / [requirements.json](requirements.json) | Tracks four requirements, 22 goals, per-configuration hits, mutations, JUnit results, and evidence |
| [test_ram.py](tests/test_ram.py) | Verify known values, misimplementation, limits of weak readback tests, and detection of X and delays. |

## Interface and initialization

The wrapper has common requests for A and B for comparison. `KIND=0/1/2` are 1RW, 1R1W, and 2RW, respectively. Single-port B, 1R1W A read and B write return only error responses and do not access the RAM. Do not confuse the common wrapper having two requests with the number of ports in the RAM core.

Each request is `valid/write/word/addr/wdata/strb`. Accept `valid && ready` just before the rising edge with `ready=rst_n`, and issue a response with `rsp_valid` after the NBA update at that edge. Read data is also a registered output. Requests can be made in consecutive cycles, and no backpressure is imposed on the response side. The receiver captures the response each cycle.

Read outputs are held during write, error, and idle. `rsp_valid` also asserts for write responses and error responses. `rsp_valid/error/collision` is set to 0 in cycles with no request, and does not retain past errors. Unaligned, out-of-bounds, and access violating port capabilities do not change state.

The reset is synchronous and active-low. The response and read-data outputs return to 0. **The RAM array is not reset**. The contents immediately after power-on are unspecified. The test writes known values to all words and then reads them back, and the Python side also prohibits comparison of uninitialized bytes. Writes overlaid on a reset in progress are invalid, and it is confirmed via re-read that the initialized contents are retained.

<a id="word-byte"></a>

## Map Word and Byte addresses.

For each request, `word=1` is the RAM's native word number, and `word=0` is the byte address. On a normal product bus, the unit is fixed by the interface specification. This flag is a teaching wrapper for testing the same RAM from both perspectives. Only the byte address side uses `BASE_ADDR`.

```text
bytes_per_word = DATA_W / 8
Byte address  = BASE_ADDR + Word index * bytes_per_word
Word index    = (Byte address - BASE_ADDR) / bytes_per_word
```

| Configuration | Number of words / capacity | Word number | Start/end of allowed byte addresses | Immediately after the range |
| --- | --- | --- | --- | --- |
| 32 bit × 16 words | 16 / 64 bytes | 0〜15 | 0x100/0x13C, in 4-byte steps | 0x140 |
| 64 bit × 8 words | 8 / 64 bytes | 0〜7 | 0x100/0x138, in 8-byte steps | 0x140 |
| 32 bit × 13 words | 13 / 52 bytes | 0〜12 | 0x100/0x130, in 4-byte steps | 0x134 |

For example, byte address `0x108` is word number 2 for 32-bit RAM and word number 1 for 64-bit RAM. Applying the correct "always shift right by 2 bits" for 32-bit to 64-bit causes an error.

The byte side of this example is **Transfer aligned to word boundary + Byte enable**. An unaligned address such as `0x101` is neither rounded down nor split into accesses to separate words. Partial writes are specified by the aligned word address and the `strb` within that word. See [Load/store example](../local-load-store/README.md) for byte and halfword operations starting at arbitrary byte addresses.

The little-endian contract maps byte enable bit 0 to `wdata[7:0]` and bit 1 to `wdata[15:8]`. For example, write `0x11223344` to word 2, then apply `wdata=0x00AA0000, strb=0b0100` to the same word. The result is `0x11AA3344`. Unselected bytes are held, and `strb=0` represents a normal unchanged write.

Enable the narrow RAM index only **After checking the entire address range,**. Keeping only the low four address bits before checking the range of a 16-word RAM makes out-of-range word 16 wrap to word 0. In a 13-word configuration, even with 4-bit address lines, Words 13 to 15 are not treated as usable.

When truncating the 32-bit 16-word Word number to 4 bits, forgetting to subtract the base 0x100 may be hidden by wraparound. Add a fixed configuration with base 0x108 and verify to avoid cancellation. The self-test also demonstrates that forgetting to subtract the base survives at base 0x100 and is detected at 0x108.

## Contract for same address and simultaneous access

For 1R1W and 2RW, compare cases where one performs a read and the other performs a valid write to the same word. `RDW_MODE` has the following meaning.

| Value | Read results | Key points of the check |
| --- | --- | --- |
| 0: READ_FIRST | It is the word before the write at that edge | It returns the old value of the target address, not the past output value |
| 1: WRITE_FIRST | It is the word after the update with byte enable applied | Unselected bytes retain their old values, so returning the raw `wdata` gives the wrong result |
| 2: NO_CHANGE | It holds the immediately preceding read output | It uses the immediately preceding value of a different address to detect the difference from READ_FIRST |

Read-write collisions are indicated by `a_read_collision/b_read_collision`. In the case of a NO_CHANGE collision, the response does not contain the new value of the requested address. The user checks the collision flag and mode to perform a re-read, etc. A zero-mask write does not change the value, so it is not counted as a read-write collision.

A double write to the same word in 2RW is handled by **Reject both, return errors to both ports, and retain the content** if both masks are non-zero. Reject even with non-overlapping byte enables. If one side is zero-mask, reflect only the valid side. This is a pedagogical protection contract and does not mean that the actual macro automatically rejects double writes to the same address.

Simultaneous read/write to different addresses, two reads, and two writes are also verified separately. Two reads to the same address are permitted. A single port selects either a read or a write for one operation, so it is not configured to issue independent read and write requests to the same port simultaneously.

## Test for detecting defects

The Python model holds RAM as **Array of bytes**. Convert word indices to byte positions by multiplication. For byte addresses, subtract the base address. This avoids copying the bit slices or right shifts in the RTL. The current DUT content is not used as the expected value.

- Initialize all words with different values from the Word-number side, read the entire range from the Byte side, and also read from the Word side in reverse order. Perform reverse writes and reads from a different port.
- Use pairs where the head, tail, adjacent words, and address bits differ, 32/64 bits, and a non-power-of-two depth of 13.
- Verify all Byte lanes, zero/all masks, unselected bytes, retention of adjacent words, and all-0/all-1/alternating bits.
- Reject unaligned writes, writes below the base, writes immediately after the end, and writes to high addresses, and **In addition to error display, also check for side effects through re-reads**.
- Verify read/write to the same address and three modes, rejection of double writes, simultaneous access to different addresses, and unsupported port operations.
- Change the inputs on the falling edge and check that the response remains stable until the next rising edge. The testbench compares the response 1 ns after the nonblocking assignments settle. It also detects the faulty variant that replaces synchronous reads with combinational reads.
- The tests check that reset suppresses requests and preserves stored data, and that the output holds while idle. They also use seeded random stimulus and finish by reading back the entire address range.

### Read-back through the same path alone may hide errors.

Consider an error where only the Byte side swaps Word numbers 0 and 1. Writing with that incorrect conversion and reading with the same conversion causes data to traverse the same location back and forth, so the data may match. A weak test that initializes and reads all words only via the Byte side demonstrates that this incorrect implementation survives via self-test.

Subsequently, a normal test that initializes with native Word numbers and reads via the Byte side is provided, detecting mismatches. The log's `EXPECTED_LIMITATION symmetric_address_permutation_survives_self_readback` does not mean the RAM is correct; it is the result of confirming the limits of a weak test. Separate from normal mutation detection.

### Deliberate implementation faults

| MUTATION | Faulty implementation | Detection label |
| --- | --- | --- |
| 1 | Use byte addresses without converting them to word numbers. | `RAM_DATA` |
| 2 | Perform word-size conversion twice. | `RAM_DATA` |
| 3 | Always shift right by 2 bits, even for 64-bit values. | `RAM_DATA` |
| 4 | Omit unaligned checks. | `RAM_STATUS` |
| 5 | Wrap out-of-range accesses to narrow indices and accept them. | `RAM_STATUS` |
| 6 | Update the RAM while returning an error. | `RAM_DATA` |
| 7 | Reverse the byte enable lane order | `RAM_DATA` |
| 8 | Ignore byte enables and update all bytes | `RAM_DATA` |
| 9 | Return old values even with WRITE_FIRST | `RAM_DATA` |
| 10 | Do not reject double writes to the same address | `RAM_STATUS` |
| 11 | Swap the word numbers for byte-only access one-to-one | `RAM_DATA` |
| 12 | Omit BASE_ADDR subtraction for the byte side | `RAM_DATA` |

Mutations are hooks to observe the verification detection capability. Use `MUTATION=0` for the normal configuration. Mutations that remain, compile-only failures, timeouts, and exits with a different label are not counted as detection successes. Reads containing X are also treated as mismatches by `!==` to prevent them from slipping through normal comparisons. Self-tests include negative cases for X data and synchronous delays.

## Configuration, evidence, and waveforms

The 12 standard configurations cover 32-bit × 16-word memories (single-port, plus three modes each for 1R1W and 2RW), three 64-bit × 8-word configurations, a 32-bit × 13-word 2RW configuration, and a 2RW configuration with base address 0x108. The read-write conflict mode is not applied to the single port. Aggregate only the required targets for each configuration, and do not count unexecutable two-port operations as single-port misses.

```sh
python3 examples/local-ram-ports/run.py --width 64 --depth 12 --base 0x800 --seed 123 \
  --waves --out artifacts/ram-ports-custom
```

The main configuration width is 32/64, depth is 4 to 256, and base is 0x8 to 0x8000 aligned to 8 bytes. Keep the fixed wide configuration, depth-13 configuration, and base-0x108 configuration. `--help` has all arguments.

Save `trace.vcd` for each case when `vectors.txt`, `manifest.json`, `simulation.log`, `result.json`, and `--waves` are used. Vectors include requests, Python expected values, and test stages. At the top level, save the source hash, tool version, JUnit, and goal reachability for normal cases only. This is a log-based functional goal, not a native covergroup DB, code coverage, or physical RAM fault coverage.

For waveforms, for example, open `tdp-write-first-w32-d16/seed17/trace.vcd` and compare the request's `a/b_word`, `addr`, `strb`, internal `a/b_index`, response's `rsp_valid/error/rdata`, and collision flags. `phase`: 0 is initialization, 1 is Word/Byte support, 2 is Byte enable, 3 is boundary/range, 4 is concurrent access, 5 is reset, 6 is random, 7 is full re-read.

On failure, display `CHECK_FAIL` along with the test name, seed, line number, stage, configuration, width, depth, mode, requests for both ports, mask, expected value, measured value, and flag in English, and exit with a non-zero status. Also cross-check the total number of scheduled lines and the counts for reads/writes, errors, collisions, and resets; do not treat zero comparisons or premature termination as PASS.

## Execution confirmation and exclusions

As of 2026-11-19, Icarus Verilog/vvp 14.0 (devel, `s20260301-411-gca6b8d376`) is used to run 12 configurations, 3 modes for read/write collisions, 12 types of mutations, and smoke/nightly tests. The 10 self-tests include known values, hold, collision, reproducibility, weak read-back tests and their reinforcement, cancellation by base address, and detection of X and asynchronous reads.

This example is an RTL functional model with a common clock. Excluded are arbitrary non-aligned splits of byte addresses, collision windows for independent clocks, asynchronous resets, ECC, MBIST, SRAM cell faults, mapping to actual macros, STA, placement and routing, and silicon. Results of running the TB with other simulators are also not treated as covered.

In actual macros, verify port capabilities, byte enable granularity, read-during-write behavior, same-address prohibition conditions, clock conditions, and initial values in the datasheet. WRITE_FIRST forwarding and rejection of simultaneous writes may require extra logic. Whether this RTL infers the intended SRAM or FPGA memory depends on the target. Also refer to [Altera RAM configuration description](https://docs.altera.com/r/docs/683423/25.1.1/stratix-10-embedded-memory-user-guide/on-chip-memory-ram-and-rom-fpga-ips) and [AMD memory inference description](https://docs.amd.com/r/2022.2-English/ug901-vivado-synthesis/Inference-Capabilities) to verify product-specific specifications and synthesis results.
