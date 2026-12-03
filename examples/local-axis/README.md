# AXI4-Stream packet boundaries and valid bytes

[日本語](README.ja.md)

This is a local tutorial that verifies a 32-bit packet FIFO using an independent queue reference model. `s_*` is the input, `m_*` is the output, and valid/ready, data, keep, and last correspond to TVALID/TREADY, TDATA, TKEEP, and TLAST, respectively.

## Beat and reference queue mapping

Retains accepted data, TKEEP, and TLAST as a set, and cross-checks the output valid bytes and order.

```mermaid
flowchart LR
  accTitle: Beat and reference queue mapping
  accDescr: Retains accepted data, TKEEP, and TLAST as a set, and cross-checks the output valid bytes and order.
  S["Source"] -->|&quot,Input VALID·READY&quot,| F["Packet FIFO"]
  F -->|&quot,Output VALID·READY&quot,| D["Destination"]
  S -. "Accepted beats" .-> Q["Independent reference queue"]
  Q --> C["Compare order, valid bytes, and TLAST"]
  D --> C
```

The dotted lines in the figure indicate acceptance information on the expected value side. The observed output is never fed back into the reference queue to form the expected value.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Waiting for output | Retain VALID and valid payload | data, keep, last |
| Full and simultaneous input/output | Input also accepted on the same edge as output acceptance | Occupancy count and order |
| Reset in progress | Discard pending beats | Resume after discard |

## Contract and verification scope

Two configurations with depths of 2 and 4 TKEEP identifies the valid lanes among the four bytes, and TLAST marks the last beat of a packet. The FIFO holds data, TKEEP, and TLAST together, and does not perform lane packing. If it accepts output on the same edge when full, it also accepts input, and does not perform combinational bypass from empty.

At each clock, check the order of accepted beats, every enabled byte, TLAST, and signal stability while stalled. Data values of invalid lanes are excluded from the output comparison target. It also counts the number of beats per packet, and compares the number of output beats, number of packets, and number of valid bytes with the plan.

Fixed cases include 1-beat/multi-beat, full/partial/sparse TKEEP, TKEEP=0 beats in the middle, input and output stalls, and simultaneous input/output at full capacity. Random tests vary data, length from 1 to 10, valid lanes, and stalls. The last beat's TKEEP must be non-zero, and plans for empty packets are excluded.

Discard the FIFO with a common reset, and also initialize the packet assembly intermediate states on both the stimulus and receive sides. Even if the queue is empty, packets that have already had some data output are subject to discard. The contract is to send new packets from the beginning after reset; it is not a circuit that automatically resynchronizes from the remaining beats. Bytes already output before discard remain in COUNT, and incomplete packets are not added to the completed count.

[Requirements catalog](requirements.json) lists 3 requirements and 11 targets. The four mutations omit TLAST, force all TKEEP bits active, invert the data, or assert input READY when the buffer is full and the output cannot transfer. It requires planned labels and non-zero termination, and mutation observations are not added to the normal run coverage.

## Run the example

Follow [Shared procedure](../local-common/README.md).

```sh
python3 examples/local-axis/run.py
python3 examples/local-axis/run.py --profile nightly
python3 -m unittest discover -s examples/local-axis/tests -v
```

Configuration is `depth2`/`depth4`. Smoke tests use 32 packets × 1 seed; nightly tests use 300 × 3 seeds. Fixed tests and mid-stream packet drops are handled separately. The checks count is the number of per-cycle vectors. JUnit reports 14/18 cases across all configurations.

The example does not cover TID, TDEST, TUSER, TSTRB, width conversion, CDC, or Stream DMA. It does not establish full AXI4-Stream conformance. Refer to [AMD Streaming Interfaces](https://docs.amd.com/r/2023.1-English/ug1393-vitis-application-acceleration/Streaming-Interfaces) for basic signal details; handling of capacity and reset is specified in the course materials.

## Also verify transfers with memory.

[Memory-to-stream and stream-to-memory DMA](../local-stream-dma/README.md) connects this FIFO to the existing AXI4 RAM and cross-checks valid bytes, TLAST, and the residual range on error. [CRC example](../local-packet-crc/README.md) can verify CRC calculation for valid lanes only, received CRC comparison, and packet boundaries and initialization.
