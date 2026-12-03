# Verifying networks and packet processing

[日本語](network-verification.ja.md)

In network circuits, specify the frame content, boundaries, discard, buffer ownership, flow control, and completion timing in the specification. This domain includes Ethernet/ARP/IP/UDP connecting to external networks and packet switches/NoCs within the chip. Common verification techniques can be used, but protocols and 'stoppable points' are defined individually.

## 1. Learning order and verification boundaries

```mermaid
flowchart TD
  accTitle: Progress from packet basics to network IPs and CPUs with SoCs.
  accDescr: Learn holding and ordering with FIFOs and ready-valid, and verify CRCs and packet termination. Proceed to switches and credits for on-chip communication, and to Ethernet and ARP UDP for external network materials. Finally, integrate the DMA ownership protocol with the CPU and check the completion criteria.
  BASE["FIFO and ready/valid<br/>Ordering, stability, and loss"] --> PACKET["Packet boundaries and CRC"]
  PACKET --> NOC["Switches and credits<br/>On-chip packet communication"]
  PACKET --> ETH["Ethernet FCS, ARP, and IPv4/UDP<br/>Non-stallable RX and packet drops"]
  ETH --> SOC["CPU, RAM, NIC, and DMA<br/>Ownership, IRQs, and software responses"]
```

| Stage | Existing and new execution examples | Key points to verify |
| --- | --- | --- |
| Transfer fundamentals | [FIFO](../../examples/local-fifo/README.md) / [ready/valid](../../examples/local-stream/README.md) | Order, empty/full, and pending holds |
| Packet boundaries | [AXI4-Stream](../../examples/local-axis/README.md) / [CRC](../../examples/local-packet-crc/README.md) | TLAST/TKEEP, termination, calculation targets, and known vectors |
| Routing and flow control | [Packet switch](../../examples/local-packet-switch/README.md) / [Credit link](../../examples/local-credit-link/README.md) / [2×2 mesh NoC](../../examples/local-noc-mesh/README.md) | Packet-level ownership, virtual channels, credit returns, XY routing and output stalls, and the deadline for draining accepted packets |
| Retransmission | [Link with CRC, acknowledgments, and retransmission](../../examples/local-retry-link/README.md) | Cases where packets are lost, duplicated, time out, or delivery results are undetermined |
| External network | [Ethernet/ARP/UDP standalone IP](../../examples/local-network-echo/README.md) | Check the FCS, each protocol layer’s length and checksum, and whether out-of-scope traffic is dropped |
| Software integration | [Network SoC](../../examples/local-network-soc/README.md) / [Stream DMA](../../examples/local-stream-dma/README.md) / [DMA ownership](../../examples/local-dma-ownership/README.md) | When data becomes visible in RAM, RX/TX completion, IRQ and return, and CPU response generation |

Existing packet CRC examples use CRC-8; retransmission links use course-specific CRC-8, sequence numbers, and ACKs. Do not interpret the example as implementing the CRC-32 used for Ethernet FCS, TCP, or any particular standardized retransmission protocol. Switch and credit examples are also NoC element technologies and do not serve as examples proving deadlock freedom or reachability of the entire NoC. The 2x2 mesh example uses unidirectional links only to the east and north, and simulation verifies that accepted packets arrive once within the deadline. Deadlock freedom of arbitrary networks is not proven.

## 2. Decompose frames into requests

First, fix what is transferred at the ports. The Ethernet example in this case consists of the byte sequence from DA to FCS, with a minimum of 64 bytes and a maximum of 96 or 128 bytes. Compliance with the entire standard, including preamble, SFD, IFG, PHY, and typical MTU, is out of scope.

Refer to [RFC 826](https://www.rfc-editor.org/rfc/rfc826.html) for ARP fields and byte order, [RFC 791](https://www.rfc-editor.org/rfc/rfc791.html) for IPv4 headers, and [RFC 768](https://www.rfc-editor.org/rfc/rfc768.html) for UDP length, pseudo-header, and checksum. Padding that satisfies the Ethernet minimum length is not included in the IP total length. [RFC 894](https://www.rfc-editor.org/rfc/rfc894.html)

| Layer / Contract | Verification items to be maintained separately | Expected observations |
| --- | --- | --- |
| Byte input/output | Valid, idle, end, link error, and stoppable | Arrived byte count and frame boundaries, hold during stop |
| Ethernet | Destination, EtherType, minimum/maximum length, FCS | Publish only valid complete frames to the next stage |
| ARP | Hardware/protocol type, length, opcode, target IP, source MAC | Correct replies to requests destined for the local IP; discard others |
| IPv4 | IHL, total length, TTL, fragmentation, protocol, destination, header checksum | Distinguish between scope and format; do not transmit invalid packets |
| UDP | UDP length and IP total length, port, odd trailing byte, pseudo-header, 0/0xffff | Preserve payload exactly and generate correct checksum |
| Buffer | Full, empty midway, size overflow, ownership, reset | Discard all frames, no partial publication, protected until explicit return |
| SoC | APB settings, AXI responses, IRQ, CPU processing | Notification after the last RX B, notification after the last TX byte, match between RAM and retired instruction sequence |

FCS and IP/UDP checksums differ in both scope and algorithm. Create inputs with valid FCS but invalid header checksums to check if each checker operates. Test two separate cases: a computed UDP checksum of zero is transmitted as `0xffff`, while a received zero means the checksum was omitted in IPv4 UDP.

## 3. Distinguish between storable transfers and unstorable receptions

Both the TX and bus interfaces support backpressure through ready. In contrast, the RX in this example has no ready. Even when transmission is stopped, do not stop the receive-side stimulus; verify empty capacity and overall discard. Some real Ethernet receive-side FIFOs are configured to discard arriving frames when full. [AMD AXI Ethernet receive FIFO description](https://docs.amd.com/r/en-US/pg138-axi-ethernet/rx_client_fifo)

| Point in time | Input conditions | Required checks |
| --- | --- | --- |
| Frame header | No slot | Discard the entire frame |
| During discard | Free slot generated | Do not start accepting a frame partway through |
| Next header | Slot present | Next frame can be captured normally |
| During capture | Exceeds maximum length | Do not expose incomplete frames |
| TX wait | ready is 0 | Hold valid, data, last, and the number of unsent bytes |
| Reset | RX/DMA/TX in progress | Cancel old processing and do not mix it into the count of new executions |

The method for discarding everything and canceling packets sent midway differs. Both the standalone IP and the SoC validate and buffer an entire frame before transmitting it. An invalid input or TX DMA error produces no partial reply. The queue-wide and frame-wide combinational logic is intended for instruction. Line-rate throughput and physical implementation require separate checks.

## 4. Selection of cross conditions

For each requirement, select combinations that can expose the fault. A Cartesian product of all fields is unnecessary. As with [How to select cross-verification items](cross-test-selection-walkthrough.md), also retain the reasons for invalid combinations.

| Key cross | Cases to secure in advance | Verdict |
| --- | --- | --- |
| Length × UDP checksum | Empty, odd, maximum, checksum 0, calculation result 0 | Correct length, end, checksum, padding |
| FCS × upper header | Invalid FCS, repair only FCS, IP/UDP invalid | Inspection gaps and priority of discard reasons |
| RX arrival × TX stop × queue full | 5 consecutive, empty in the middle of the 4th | IDs, all bytes, and discard counts of surviving frames |
| W1C × unreturned RX × next reception | Clear only the IRQ and wait for the next one | Do not overwrite RAM being read by the CPU |
| DMA response × IRQ | Separate the final W and B, and inject an R error | No early notification for RX, no partial transmission for TX |
| Reset × processing stage | RX accumulation, RX DMA, TX DMA, TX stop | Cancellation, restart, and matching with a new expected queue |

It is not guaranteed that random payloads alone cause full buffers or ownership conflicts. Ensure mandatory boundaries and order with fixed cases; add randomness to length, data, ID, port, and wait. In addition to excluding unsupported IPv4 options and the like from stimuli to increase the success rate of normal processing, also verify that they are discarded as out-of-scope.

## 5. Independent model, assertions, and execution evidence

The model parses completed frames and reassembles responses. It does not mirror the same queue, frame position counter, and CRC state transitions as the RTL. Use known FCS and checksum vectors to also verify the model itself.

The automated checker verifies pending TX, bus hold, end-of-frame, all bytes, discard reasons, counts by discard type, normal completion count, and zero incomplete count. In the SoC, observe each event separately: IRQ deassertion and ownership return, the last RX B-channel response and its notification, and the final TX byte and its notification. Even when proceeding to SVA, it can be created from the same observation contract. See [Procedure for replacing manual visual checks with assertions](assertion-based-regression.md).

The observation goal this time is functional coverage that cross-checks the `COVER` log of passed normal execution against [Requirements catalog](../../examples/local-network-echo/requirements.json). Mutation hits do not cover unmet items. Distinguish from native covergroup DB and code coverage results. From [Functional coverage](functional-coverage.md) and [Code coverage](code-coverage.md), add the measurements required for the product environment.

The run saves hashes of the source, generated inputs, expected values, and ROM, along with the configuration and seed, all frames and their lengths, RX stimulus, TX comparisons, observations by requirement, waveforms, logs, the retired CPU instructions, and RAM readback. Do not rely solely on the end signature; cross-check the number of completed items and the absence of unprocessed transactions. Execution scope can be confirmed from [Integrated regression](../../tools/REGRESSION.md) and [Additional records](../../PROVENANCE.md#network-20261101).
