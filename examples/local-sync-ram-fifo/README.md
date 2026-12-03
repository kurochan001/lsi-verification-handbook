# An asynchronous FIFO built with synchronous-read RAM

[日本語](README.ja.md)

The [Asynchronous image pipeline](../local-video-async/README.md) FIFO provides combinational output of the head data. The example manages outstanding prefetch data and data waiting for output with RAM configurations having one or two cycles of read latency. This is an advanced example that adds valid/ready output holding to the Gray pointer synchronization of [Existing asynchronous FIFO](../local-async-fifo/README.md). It is also included in [Entry point for the four lessons](../local-memory-common/README.md).

## Separate read requests from transfers to the outside.

Even if a RAM read is requested, the data is not returned immediately. Furthermore, the receiving side does not necessarily accept the returned data immediately. This example maintains the following three separately.

- `fetch_bin`: The next position to issue a read request to the RAM.
- `reserved`: The total number of requests already issued to the RAM but not yet passed to the external side. Includes both the RAM read wait and the output queue.
- `rbin/rgray`: **The position already accepted by the external side**. Synchronization with the write side is performed here.

Publishing the read pointer at prefetch time can let the writer reuse a slot before its data is delivered to the external consumer. In this example, the public pointer is advanced only by the external `rd_valid && rd_ready`, and the total FIFO capacity is maintained at `DEPTH` entries. The capacity does not include the portion for the look-ahead register.

The output queue has `READ_LATENCY+2` entries. Count not only queue space but also read-wait reservations, secure space for data that will return in the future, and then issue requests. During continuous transfer, one pixel can be passed per read clock. Latency varies with synchronization when the FIFO leaves empty and with prefetch delays, so the testbench does not assume a fixed latency.

## RAM, FIFO, and reset contracts

The RAM has one write port and one read port, and updates them on separate clocks. `READ_LATENCY=1/2` is the number of register stages from the read request to the RAM output. The FIFO takes its output into the output queue at the next read edge. From the requirement being met until the FIFO asserts valid, one additional stage of this queue ingestion is added. The RAM data array and data pipeline are not reset; instead, valid, pointers, and counts are initialized to invalidate old data.

`WIDTH` defaults to 32, `DEPTH` defaults to 8, and depth is assumed to be a power of two of 4 or greater. Regression tests verify widths of 1/8/32, depths of 4/8, and read stages of 1/2.

A write occurs on a rising write-clock edge when `wr_valid && wr_ready` holds. A read occurs on a rising read-clock edge when `rd_valid && rd_ready` holds. When full, the memory is not written. During output suspension, valid and data are held. Data during periods without valid is unspecified and not compared. Deassertion of full and empty involves synchronization delay of the peer pointer, so it does not exactly match the instantaneous occupancy of the testbench.

Reset is asserted asynchronously in coordination across the entire design, and deasserted with two-stage synchronization in each domain. Furthermore, it allows transfer and prefetch after two-stage synchronization of the deassertion completion on the peer side. The valid pipeline of the RAM is also discarded by the common reset. Even if reset is released at different times in the two domains, neither side can resume transfers from the FIFO's pre-reset state on its own. The interface contract requires coordinated reset. It does not support continued operation after resetting only one side.

## Tests and waveforms

Six configurations: fast write, fast read, simultaneous edges at the same frequency and phase, same frequency with phase difference, width 8, and width 1. First, create full unread data, perform a coordinated reset, and resume with data from a different generation. After resuming, stop reading for a certain period and verify full, lookahead, output stop, resume, empty, and multiple pointer wraps. Reproduce input bubbles and output stalls with a seed.

The expected value is the array saved by **Accepted write data**. Compare the data immediately before the read valid edge in that order. Even if clocks rise simultaneously, new writes at that edge do not immediately become readable; compare with past accepted data after synchronization and lookahead. The checker requires at most one Gray-code bit to change at the source. The destination may skip intermediate updates.

The four types of incorrect implementations are output bit inversion, consumption ignoring receiver-side backpressure, missing RAM read values, and writes ignoring full. Record reachability of [Requirements and goals](requirements.json) and mutation detection separately.

```sh
python3 examples/local-sync-ram-fifo/run.py --out artifacts/sync-ram-fifo-smoke
python3 examples/local-sync-ram-fifo/run.py --profile nightly --seed 42 --out artifacts/sync-ram-fifo-nightly
python3 examples/local-sync-ram-fifo/run.py --waves --out artifacts/sync-ram-fifo-wave
python3 -m unittest discover -s examples/local-sync-ram-fifo/tests -v
```

smoke is 6 configurations × 1 seed × 128 transfers; nightly is 6 configurations × 3 seeds × 512 transfers. Transfers discarded before reset are treated separately. JUnit reports 18/30 cases. There are 4 self-tests. In waveforms such as `fast-write-lat1/seed17/trace.vcd`, trace `issue`, the RAM's `valid_pipe`, `reserved` and `count`, the external valid/ready handshake, the published pointer, and the prefetch pointer.

For each case's `trace.csv`, record the instantaneous occupancy counted by the TB after the read edge's NBA, the reservation count and queue count on the read side, and valid/ready. `time_ps` is in ps. The instantaneous occupancy is a TB observation value and is not a value usable in the actual circuit without passing through CDC. The write-side full signal has synchronization delay due to read consumption, and the write pointer used for prefetch also has synchronization delay.

## Files and verification scope

[sync_ram_async_fifo.sv](rtl/sync_ram_async_fifo.sv) implements the FIFO and prefetch logic, [sync_dual_clock_ram.sv](rtl/sync_dual_clock_ram.sv) the synchronous RAM, and [memory_reset_sync.sv](rtl/memory_reset_sync.sv) the reset-release synchronizer. [sync_ram_fifo_tb.sv](tb/sync_ram_fifo_tb.sv) is the self-checking testbench, and [run.py](run.py) contains the regression plan.

Smoke and nightly were executed on 2026-11-20 with the Icarus Verilog 14.0 development version. [Run record](../../PROVENANCE.md#memory-integration-four) records the version and results. RTL simulation does not reproduce metastability. Separate checks are required for static CDC/RDC analysis, synchronizer flip-flop attributes and placement, Gray-bus delay and skew constraints, the physical macro's collision window, synthesis results, and STA. Collision conditions for the asynchronous RAM are also described in [AMD memory documentation](https://docs.amd.com/r/en-US/pg326-embedded-memory-generator/Collision-Behavior). The FIFO avoids collisions by reusing a buffer location only after its data has been consumed. This behavior has not been verified on a particular device or with other simulators.
