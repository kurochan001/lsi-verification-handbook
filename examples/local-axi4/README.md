# AXI4 bursts, IDs, and multiple outstanding transfers

[日本語](README.ja.md)

This RTL is separate from [AXI4-Lite example](../local-axi/README.md) and checks bursts, IDs, and up to two outstanding reads and two outstanding writes. This local example uses a byte-addressable Python reference memory to generate expected values and compares them with the actual B and R responses.

## Independent channels and matching paths

Writes map W to AW in reception order; reads cross-check AR and each R beat by ID, LAST, and data.

```mermaid
flowchart LR
  accTitle: Independent channels and matching paths
  accDescr: Writes map W to AW in reception order, reads cross-check AR and each R beat by ID, LAST, and data.
  M["Requester"] -->|&quot,AW and W: independent reception&quot,| U["AXI4 RAM"]
  U -->|&quot,B: write response&quot,| M
  M -->|AR: Read request| U
  U -->|R: Data, ID, LAST| M
  V["Byte-reference memory constructed from inputs"] --> C["Compare actual responses"]
  M --> C
```

Read/write arrows denote logical channels. This example does not implement out-of-order responses or R interleaving.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Multiple in-flight | Retain up to two per direction and respond in acceptance order | Count, ID, and LAST |
| Partial write | Update only valid WSTRB | Expected values for all bytes |
| Wait for RREADY | RDATA held remains unchanged even by subsequent writes | Hold valid responses |

## Target and implementation policy

- 32-bit data, 13-bit relative byte address, 8 KiB memory, 2-bit ID
- 4-byte aligned, AxSIZE=2, INCR, 1 to 4 beats (AxLEN=0 to 3).
- Up to 2 write transactions and 2 read transactions. The outstanding transaction count is measured from address acceptance to final response acceptance.
- Write data is mapped in the order AW is accepted. AXI4 has no WID, and this example does not have one either.
- B and R responses are issued in acceptance order, and read bursts are not interleaved. The same ID is issued repeatedly. Responses for different IDs need not be returned in reverse order. This example implements in-order responses.
- R data is held per beat and does not change even if another write modifies memory while waiting for RREADY. The implementation inserts one clock cycle of idle time between beats.

AW and W are independent channels. Even if WVALID leads, the requester can hold, and this target raises WREADY after accepting AW. Generate the response independently of BREADY and RREADY. When the outstanding count reaches two, the next address is stopped.

Misaligned, unsupported size/burst, and crossing 4KiB boundaries/out-of-range are treated as errors to suppress writes, returning SLVERR on B/R. Crossing a 4 KiB boundary is **Error-case test with invalid requests added**, which is not an example of a normal transfer. The response policy for invalid requests is a specification unique to this course material. The implementation also returns SLVERR for a mismatch between WLAST and the accepted AWLEN, but tests that input such violations are not included in this catalog. It is not a specification that rolls back partially applied writes.

Ports for AxCACHE, AxPROT, AxLOCK, AxQOS, AxREGION, and USER are omitted. WRAP, narrow transfers, anything other than 1 to 4 beats, exclusive accesses, ACE, AXI4-Stream, and R interleaving are not included in the verification targets. It does not guarantee compliance of the entire AXI4, including the omitted attributes.

## Independent expected values and tests

One vector consists of two write bursts and two read bursts to read that region. Python does not model the RTL FIFO or state transitions; it applies strobes to byte arrays to generate expected read values. The testbench waits for two AW handshakes before sending W data. It likewise waits for two AR handshakes before accepting R data. Check ID, RESP, data on every beat, and RLAST. Also check that stalled B/R responses remain stable, count accepted requests, and check for BVALID appearing before the WLAST handshake. Each handshake wait is terminated after 300 clocks, ensuring no stall is missed.

Fixed cases exercise every supported burst length and ID, repeated use of an ID, full, partial, zero, and individual byte strobes, legal requests on either side of a 4 KiB boundary, illegal requests, and recovery after stalling a response for 64 clocks. For partial and zero writes, different values are provided from previous data to detect bugs that ignore strobes. After an illegal request, the write target is verified with a zero-strobe write and read, and it is cross-checked that the write was suppressed on error.

At the beginning of each simulation, in addition to the vectors, also verify the following.

- Reset of multiple accepted requests, writes in progress, and pending R responses.
- Reset while a B or R response is pending, followed by resumption.
- When WVALID precedes AWVALID.
- Overlap of reads and writes, and behavior that protects pending R data from subsequent writes.

After that, re-initialize and then execute the vectors generated by Python. COUNT excludes the initial response. For the vector portion, check the write and read burst counts, their respective beat counts, and the number of error responses. checks are **Number of vectors**, not clock counts. Resetting memory to zero is a pedagogical specification, not an implementation demonstrating the initialization method or synthesis efficiency of actual memory macros.

Random tests vary length, ID, address, data, strobe pattern, spacing between W transfers, and stalls on B and R. [Requirements catalog](requirements.json) lists 9 requirements and 26 targets. Observations use `COVER` logs for simple functional coverage, not covergroup DB or native SVA measurements.

The four mutations are read bit inversion, BID error, RLAST inversion, and WSTRB ignore. It requires the expected DATA/ID/LAST checker labels and non-zero exit.

## Running the example and verification scope

Follow [Shared preparation and evidence](../local-common/README.md) and run the commands from the repository root.

```sh
python3 examples/local-axi4/run.py --out artifacts/axi4-smoke
python3 examples/local-axi4/run.py --seed 42 --iterations 100
python3 examples/local-axi4/run.py --profile nightly --out artifacts/axi4-nightly
python3 -m unittest discover -s examples/local-axi4/tests -v
```

The constituent is `two-outstanding`, a single configuration. Smoke runs 48 vectors with one seed. Nightly runs 500 vectors per seed with three seeds. Each vector contains two writes and two reads. The fixed 14 vectors and the initial tests are separate from iterations. JUnit has 7/9 items (fixed 1 + random 1/3 + mutation 4 + pass/fail judgment 1). On 2026-10-27, smoke/nightly, all 26 targets, 4 types of mutations, and 6 self-tests succeeded with Python 3.14.7 and Icarus Verilog 14.0 development version.

This is a simulation example. The proof target of [Existing formal examples](../local-bus-formal/README.md) is AHB-Lite and AXI4-Lite, not the result of proving this AXI4 circuit (the proof of this circuit is [The section below](#add-control-proof-and-data-bmc-execution)). The VIP for the entire bus, synthesis, timing, CDC checks, and liveness proofs over infinite time are not included.

In the 2026-11-03 [Compatibility verification with kirimasim](../../docs/case-study-kirimasim/README.md), the implicit conversion from the packed array holding the filename to type `string` was rejected. Changed the file name declaration to `string`, and re-verified smoke/nightly runs with both kirimasim and Icarus, all 26 targets, and four types of mutations. The circuit and comparison contents have not been changed.

Bursts, ID and ordering, 4KiB boundaries, and channel independence refer to [Arm AXI IHI 0022E](https://documentation-service.arm.com/static/5f915b62f86e16515cdc3b1c). Restrictions on short bursts, memory configuration, error policies, and response intervals are specifications of this textbook. No excerpts from the standard text or external RTL are included.

<a id="制御証明データbmcを追加で実行する"></a>

## Add control proof and data BMC execution

Prepared [AXI4 formal example](../local-axi4-formal/README.md). Add a memory size parameter to the same RTL and reduce it to 16/32 bytes and 1/2 beats for verification. Control and acceptance counts are handled with unbounded proofs, serialized data comparisons with BMC of depth 12, and concurrent acceptance with standard cover. This does not prove the complete 8 KiB, four-beat configuration used in the simulation above. Abstraction and auxiliary assertions specific to `FORMAL` are disabled in normal simulation, and the original smoke/nightly runs are also re-confirmed.

## Swap the order of responses

In [Example of AXI4 response ordering](../local-axi-reorder/README.md), a response buffer is added before and after this RAM. Preserve shared memory, return different IDs first, and verify the order within the same ID and response holding. Distinguish from the reception-order response of this RAM alone; the scheduling input and corresponding scope are described in the linked page.
