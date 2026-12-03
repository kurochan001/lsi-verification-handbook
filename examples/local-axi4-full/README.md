# AXI4 WRAP and FIXED bursts, narrow and exclusive transfers, and 256-beat bursts

[日本語](README.ja.md)

Verify features excluded from [AXI4 example](../local-axi4/README.md) using a different RTL. WRAP and FIXED bursts, narrow transfers, start addresses not aligned to size, exclusive access, 256-beat bursts, and 4KiB boundaries. The Python model computes the address and byte lane per beat in a different way from the RTL, and the testbench cross-checks all beats. The overall bus verification is in [Bus protocol verification guide](../../docs/method/bus-protocol-verification.md).

## What to compare and where

```mermaid
flowchart LR
  accTitle: The flow of creating expected values from the request row and comparing all beats
  accDescr: The Python plan applies requests in order to create per-beat expected values, and the testbench issues requests and compares all beats of the response.
  P["Python plan: byte array and reserved table"] -->|&quot,Requests and per-beat expectations&quot,| T["Testbench"]
  T -->|&quot,AW, W, AR&quot,| D["AXI4 memory (RTL)"]
  D -->|&quot,B, R&quot,| T
  T --> C["Cross-check ID, response, LAST, data, and lanes"]
```

| Function | Expected behavior | Primary cross-checks |
| --- | --- | --- |
| WRAP | Lengths 2, 4, 8, 16. Wrap from the upper end to the lower end of the container (a range aligned to beat width × beat count) | Read the entire container with INCR after writing. Perform the reverse as well. |
| FIXED | All beats target the same address. The last written beat remains, and the adjacent address is unchanged. | Read with INCR, including the adjacent address. |
| Narrow transfers and misalignment. | Each beat carries data from the beat's address to the end of the container that includes that address. | Reads must have valid values in the active lane and zero in all other lanes |
| 256 beats | Maintain the beat count and LAST position | Values of all beats and LAST |
| 4 KiB boundary | Requests ending exactly at the boundary are executed Requests crossing the boundary return SLVERR and are not written | Responses and read-backs after rejection |
| Exclusive access | Exclusive read creates a reservation per ID, and only exclusive writes of the same form are executed with EXOKAY | Responses, and nothing written on failure |

## Target specification

[`axi4_full_ram.sv`](rtl/axi4_full_ram.sv) is a 32-bit data, 13-bit byte address, 8KiB, 2-bit ID memory. Writes and reads are processed one each. It does not accept the next address during processing ([AXI4 example](../local-axi4/README.md) handles multiple in-flight requests).

- **Bursts**: FIXED (1–16 beats), INCR (1–256 beats), WRAP (2, 4, 8, 16 beats, start address aligned to size). The sizes are 1, 2, and 4 bytes.
- **Beat address**: In an INCR burst, only the first beat uses the starting address as supplied. From the second beat onward, the address is aligned to the start of the transfer-size container. FIXED: The address is the same every time. WRAP: It proceeds within the range of "beat width × beat count" including the start address, and after the upper end, it goes to the lower end.
- **Byte lanes**: A beat carries the bytes from its address through the end of its transfer-size container. A write updates only the bytes where WSTRB is 1 among those lanes. WSTRB outside the lanes is ignored. Reads return zero outside the lane. These two are specifications unique to this educational material.
- **Requests to reject**: Returns SLVERR for sizes of 8 bytes or more, reserved burst types, invalid lengths and unaligned starts for WRAP, 17 or more beats for FIXED, and INCR crossing a 4 KiB boundary. Writes receive and discard all beats; reads return zero for the requested number of beats. The memory end is at a 4 KiB boundary, so requests going out of bounds are rejected as crossing the boundary.
- **WLAST**: Returns SLVERR if the counted beat position does not match WLAST. Beats up to that point are written and are not rolled back.
- **Reset**: Asserts asynchronously and clears memory and reservations. Setting memory to zero is a specification unique to this educational material.

Exclusive access follows the following rules. The ID serves as the master identifier, and there is one reservation per ID.

| Operation | Behavior |
| --- | --- |
| Exclusive read (ARLOCK=1) | If the format meets the criteria of 16 beats or fewer, a total byte count that is a power of two, and a start address aligned to the total byte count, create a reservation and return EXOKAY for all beats. Requests that do not meet the format are treated as normal reads (OKAY), and the reservation for that ID is cleared. |
| Exclusive write (AWLOCK=1) | If the reservation for that ID remains and the address, beat count, size, and burst type match an exclusive read, execute it and return EXOKAY. Otherwise, do not write and return OKAY. The attempt consumes the reservation for that ID whether it succeeds or fails. |
| The executed write. | Regardless of normal or exclusive, clear reservations overlapping the byte range that a write can touch, for all IDs. The range is determined solely by the burst address, regardless of WSTRB. |
| A normal read. | Does not affect the reservation. |

The exclusive-access decision is made when the address is accepted. The reservation is cleared at the final data beat. For simultaneous reads and writes, the RTL gives clear priority. This example's tests never overlap a read and a write, so they do not check that rule.

The basis for the specification is [Arm AMBA AXI and ACE Protocol Specification (IHI 0022E)](https://documentation-service.arm.com/static/5f915b62f86e16515cdc3b1c), specifically the chapters covering burst address structure, byte lanes of data, and exclusive access. Equations and tables are not copied; they are written in my own words. Section numbers and details (WRAP conditions, exclusive access restrictions) have not been cross-checked one-to-one with the standard's text. Responses to rejected requests, handling of out-of-lane cases, and exhausted reservations from failed exclusive writes are decisions made in this material for parts not specified by the standard or left to implementation.

## Independent expected results

The `Plan` of [`run.py`](run.py) has a table of byte arrays and reservations, and applies requests in row order. The RTL determines range overlaps by comparing both endpoints, using the notation 'derive the next address from the previous beat's address' and 'derive lanes with a mask'. The model is written in a different form as follows.

- Compute the address of beat k directly from the start address and k. INCR uses the index of the aligned transfer unit. WRAP uses a remainder within the wrap range.
- The bytes carried by one beat are enumerated as a sequence of byte addresses.
- Overlaps with reservations are determined by the intersection of byte address sets.

The model's addresses and lanes are cross-checked by the self-test against manually calculated values. Since the same person wrote it with the same understanding of the specification, misinterpretations of the standard may be shared.

## Testbench

[`axi4_full_tb.sv`](tb/axi4_full_tb.sv) reads one row of the vector as one request or one beat. Signal observation and protocol checking are all within a single task (`tick`), written so that clock-synchronized blocks and stimuli do not conflict.

- **Response matching**: Compares B's ID and response, and R's ID, LAST, response, and data across all beats. Comparisons use 4-state logic (`!==`); if X is present in a valid beat, it is a failure.
- **Normal-case checking**. B and R must stay stable while held. The interface must not accept another address while busy, accept data outside the data phase, or issue a response before its request.
- **Request in progress**: When a row carries the `chain` marker, keep presenting the next request address throughout the data and response phases of the current request. It is accepted only after the current request finishes.
- **Data beyond the address**: When a row carries the `w_first` marker, present the first data beat early and check that it must wait until the address arrives.
- **Beginning**: Reset during a write burst, while a read response is being held, and while both B and R responses are being held. Read back the memory to check that it was cleared.
- **Timeout**: Limit each wait to 600 clocks and end it with a distinct label (`AXF_TIMEOUT`) so it can be distinguished from a checker failure.

The failure labels are `AXF_DATA` (valid lane value), `AXF_LANE` (lane outside is not 0), `AXF_LAST`, `AXF_ID`, `AXF_RESP` (mismatch between OKAY and SLVERR), `AXF_EXCL` (mismatch involving EXOKAY), `AXF_HANDSHAKE`, `AXF_PROTOCOL`, `AXF_RESET`, `AXF_TIMEOUT`, and `AXF_INPUT`.

## Tests

The fixed scenario (`boundaries`) has 2,556 lines, with 100 write transactions and 107 read transactions, 1,120 write beats and 1,225 read beats. There are 18 SLVERRs and 28 EXOKAYs. The fixed scenario alone reaches all targets.

- **WRAP**: Writes and reads from the middle and top of the container for each of the four lengths. It also performs WRAP for halfwords and bytes. A marker word is placed immediately after the container so that wrap-around errors that exceed the boundary are visible.
- **Read in a different format than written**: After writing with WRAP, FIXED, or narrow transfers, read with word-sized INCR transfers. When read in the same form, errors in the address advancement cancel each other out between writes and reads.
- **Boundary** covers four-beat and 256-beat bursts that end exactly at a 4 KiB boundary, requests that cross by one beat or by a single byte, an unaligned request ending at the last byte, and the end of memory.
- **Rules for rejection**: For each rule, issue one write request and one read request that violate only that rule, and later read to verify that the memory has not changed.
- **Exclusion**: Success, failure on the second attempt, failure after a failed attempt, failure caused by a write with a different ID, persistence in the presence of adjacent writes (upper/lower, byte/FIXED/WRAP/unaligned), clearing by a write overlapping by only 1 byte (upper/lower), failure of a write differing by only one of address, beat count, size, or burst type, attempts with an ID that has no reservation, competition between two IDs, three types of mismatched exclusive reads, multiple beats, exclusive WRAP, persistence in normal reads, and clearing by reset.
- **Handshake** covers idle cycles, holding a new read or write request active while busy, write data arriving before the address, and B and R backpressure.

Random tests mix normal requests, exclusivity attempts (concentrated in a narrow address range to make matches and conflicts likely), rejected requests, idle cycles, and resets. Smoke is 60 operations × 1 seed; nightly is 400 operations × 3 seeds. `checks` is the number of lines.

## Run the example

```sh
python3 examples/local-axi4-full/run.py --out artifacts/local-axi4-full-smoke
python3 examples/local-axi4-full/run.py --profile nightly --out artifacts/local-axi4-full-nightly
python3 -m unittest discover -s examples/local-axi4-full/tests
```

Common options are in [Common runner description](../local-common/README.md). The configuration is one of `full`. JUnit has 10 smoke tests and 12 nightly tests (fixed 1 + random 1/3 + mutation 7 + pass/fail judgment 1).

## Requirements and goals

[Requirements catalog](requirements.json) lists 8 requirements and 64 targets. Targets are simple functional coverage from the `COVER` log, output only after line checks pass.

| Requirement | Description | Goals |
| --- | --- | ---: |
| AXF-BURST | Addresses for all three burst types, all four supported WRAP lengths, and wraparound behavior | 15 |
| AXF-NARROW | Narrow transfers and unaligned lanes, strobes | 8 |
| AXF-LENGTH | 1 beat and 256 beats | 3 |
| AXF-BOUNDARY | Exactly at and crossing 4 KiB boundaries | 5 |
| AXF-ERROR | Responses per rejection rule, and no writes | 11 |
| AXF-EXCLUSIVE | Success and failure conditions for exclusive accesses | 13 |
| AXF-HANDSHAKE | In-flight requests, holds, and data beyond addresses | 6 |
| AXF-RESET | Reset in progress and during hold | 3 |

## Mutation

| ID | Fault | Detection label |
| ---: | --- | --- |
| 1 | WRAP not wrapping | `AXF_DATA` |
| 2 | FIXED advances the address | `AXF_DATA` |
| 3 | Unaligned reads return bytes below the start | `AXF_LANE` |
| 4 | Normal writes do not clear reservations | `AXF_EXCL` |
| 5 | The read beat count comparison is 7 bits wide (256 beats ending at 128) | `AXF_LAST` |
| 6 | No check for 4 KiB boundaries | `AXF_RESP` |
| 7 | Narrow INCR advances the address by 4 | `AXF_DATA` |

For all seven types, the fixed scenario is detected with the expected label `--demo-bug 1..7` injects an error into the normal test path so that the runner itself can be checked for exit code 1.

## Verification scope and limitations

- Only one write or one read can be outstanding in its direction. The example excludes multiple outstanding transfers, response reordering, and R-channel interleaving. There are no tests that temporally overlap reads and writes.
- Exclusive access is limited to the reservation table in this memory. Interconnect-crossing monitoring, multiple slaves, and AXI3 lock transfers are not handled. Software-side usage is handled by [LR/SC and AMO example](../local-riscv-atomic/README.md) in a separate circuit.
- The test does not exercise the 128-byte limit on an exclusive transaction. With 32-bit data and at most 16 beats, the transaction cannot reach that limit.
- In this example, read data outside the selected byte lanes is zero and WSTRB bits outside those lanes are ignored. The standard considers both to be undefined or the responsibility of the requester.
- AxCACHE, AxPROT, AxQOS, AxREGION, and USER ports are omitted. Data widths of 64 bits or more, ACE, and AXI5 are out of scope.
- Clause numbers and details of the standard have not been cross-checked against the main text. This does not demonstrate conformance to AXI4.
- No formal proofs are provided. The verified scope is limited to the range where fixed scenarios and random tests passed.

## Verification record

On 2026-11-21, smoke and nightly (default seeds 17–19), smoke with five other seeds, and 13 self-tests passed on macOS arm64, Python 3.13.15, and the Icarus Verilog 14.0 development version (`ca6b8d3`). `--lint-only --Wall` of Verilator 5.052 produced zero warnings for all mutations 0 through 7. `check_tb_races.py` is a candidate for this testbench: 0 items. This example has not been run on Linux or with kirimasim.

After completion, I injected one small error at a time into a copy of the RTL, separately from existing mutations, and ran smoke tests. Of the 30, the initial fixed scenario detected 27. The remaining 3 were missed by the test, so I added lines to the fixed scenario.

| Remaining errors | Missed scenarios | Added lines |
| --- | --- | --- |
| WRAP wraps one cycle early | Byte-width WRAP (differences occur only when the next address matches the last byte of the container) | Byte WRAP writes and reads |
| Failed exclusive writes do not exhaust reservations | A scenario where a correct exclusive write is issued after a failed attempt | An exclusive write following an exclusive write of a different format |
| A reset does not clear reservations | A request matching the reservation remaining after reset (all fields are 0) | Exclusive read at address 0, 1 byte, FIXED; reset; exclusive write of the same format |

After adding, the fixed scenarios detect all 30. Random smoke alone (60 operations, seed 17) hits only 13 targets. Directed scenarios cover the boundaries and requests that differ in just one field. The error list includes four cases of removing mutual exclusion conditions one by one, both ends of the reserved range, three shape-check conditions, alignment/lane/turnaround positions, a 1-unit offset for 4KiB, 17 beats for FIXED, and three handshake cases.
