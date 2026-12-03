# Verifying store-buffer visibility and FENCE with a litmus test

[日本語](README.ja.md)

[Conflicting accesses to the same region](../local-memory-order/README.md) handles bus reflection timing, [Cache coherence](../local-cache-coherence/README.md) handles copy consistency. This example addresses the difference between the time a store is accepted and the time it becomes visible to other harts. The litmus test concept refers to [RISC-V RVWMO explanation](https://docs.riscv.org/reference/isa/v20260120/unpriv/mm-eplan.html).

## Even if a store is accepted, it is not immediately visible to all.

```mermaid
flowchart LR
  accTitle: Store buffers and shared memory for each hart
  accDescr: Stores enter per-hart FIFOs and are reflected into shared memory via explicit drain operations. If a load finds a write to the same address in its own buffer, it uses the most recent value, otherwise, it reads from shared memory. FENCE completes only after the issuing hart's store buffer is empty.
  H0["Hart 0 operations"] --> B0["Store FIFO 0"] -->|Drain| M["Shared memory"]
  H1["Hart 1 operations"] --> B1["Store FIFO 1"] -->|Drain| M
  B0 -->|Forward its latest store| L0["Load from Hart 0"]
  B1 -->|Forward its latest store| L1["Load from Hart 1"]
  M --> L0
  M --> L1
```

Two harts each have a store FIFO of depth 2 or 3, and access a shared memory of 4 words × 32 bits. The input is a 1-port with a hart number, and accepts one load, one store, and one FENCE operation each. It does not execute CPU instructions.

- A store responds after storing into its own FIFO. If the FIFO is full, it waits; if it can drain one entry in the same cycle, it can store into the freed location.
- A load uses the latest store to the same address within its own FIFO. Buffers of other harts are not visible. Otherwise, it reads from the shared memory.
- Drain operations proceed in order from the oldest store. When draining and loading occur in the same cycle, the interface specification fixes the order to drain before loading.
- A hart accepts FENCE only when its own FIFO is empty. Since preceding loads have already responded, the completion condition equivalent to `FENCE RW,RW` is represented by a small circuit.
- Responses are held until they are received. Store draining continues during this period. Reset discards the FIFO contents and any pending response and clears shared memory to zero.

The Python model maintains a write sequence for each hart and the shared memory. On every cycle it first drains buffered writes, then applies new operations to determine visibility. To avoid missing errors where accepted stores disappear, cross-check not only the responses but also the entire shared memory and the FIFO occupancy.

## Store Buffering (SB) litmus test

Set the initial values to x=y=0, and each hart performs the following operations in order.

| Hart 0 | Hart 1 |
| --- | --- |
| Store 1 to x | Store 1 to y |
| Load y into r0 | Load x into r1 |

If both stores remain in the buffer, `(r0,r1)=(0,0)` occurs. If both harts insert a FENCE between the store and the load, this result is prohibited.

[`litmus.py`](litmus.py) selects the next operation and store eviction for each hart for this small program, and explores all reachable abstract states. Without fences, there are 34 states and 4 results `00/01/10/11`; with fences, there are 31 states and 3 results `01/10/11`. Generate a representative execution trace for each result, provide it to the RTL, and observe the same result from the actual load response. In the sequence with a fence, present FENCE before draining the pending store and check that the fence is not yet accepted. This does not mean that all execution traces of the RTL have been explored.

The testbench `ORDER_FENCE` is a check that fails when `(0,0)` is observed in the execution with fences. In RTL errors, the matching of acceptance and response (`ORDER_FLOW`, `ORDER_DATA`) fails first, so it does not trigger. Checks to prevent errors in Python searches and expected values.

## Running the example and detecting implementation faults

Run the commands from the repository root with Python 3.10 or later and Icarus Verilog.

```sh
python3 examples/local-store-buffer/litmus.py
python3 examples/local-store-buffer/run.py
python3 examples/local-store-buffer/run.py --profile nightly
python3 -m unittest discover -s examples/local-store-buffer/tests -v
```

The configurations are `depth2` and `depth3`. Reaches 18 targets with fixed scenarios alone; JUnit has 14 smoke tests and 18 nightly tests. [Shared procedure](../local-common/README.md) also cross-checks the actual counts of store acceptance, eviction, load, and FENCE.

The four mutations omit forwarding from the issuing hart's buffer, complete FENCE while stores remain, drain data from the tail instead of the head, or hide a same-cycle drain from a load. Detected in order by `ORDER_DATA`, `ORDER_FLOW`, `ORDER_MEMORY`, and `ORDER_DATA`. `--demo-bug 1..4` also fails in the normal case.

The seven self-tests compare outcome sets against the six sequentially consistent interleavings, check forwarding from the newest store to the same address, exercise draining the last store as FENCE is accepted, and reject silent loss of an accepted store.

On 2026-11-07, smoke/nightly tests for both configurations and the seven self-tests passed with Python 3.14.7 and the Icarus Verilog 14.0 development version. Linted both configurations and mutations 0–4 with Verilator 5.052.

## Verification scope

A single-clock tutorial demonstrating store-to-load order relaxation. Does not include load speculation and cancellation, multiple incomplete responses, AMO/LR-SC, I/O, mixed sizes and dependencies, cache hierarchy, or conformance with the overall RVWMO/RVTSO standard and cross-checking with the axiom model. [LR/SC and AMO example](../local-riscv-atomic/README.md) covers AMO and LR/SC. FENCE completion requires buffer drain, and progress is not guaranteed in environments where drain halts permanently. This is a different operation from disabling address translation in [SFENCE.VMA](../local-tlb/README.md).
