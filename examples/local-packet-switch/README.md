# Packet-level arbitration and route retention

[日本語](README.ja.md)

A packet switch with 2 inputs and 2 outputs. In addition to existing [Arbiter](../local-arbiter/README.md) and [Credit-based communication](../local-credit-link/README.md), verify the path selected by the header, output occupation when an input is interrupted mid-packet, and arbitration after the tail is accepted. [gem5 Garnet routing selection and switch arbitration description](https://www.gem5.org/documentation/general_docs/ruby/garnet-2/) is used as a reference in the field, but does not incorporate Garnet's configuration, protocol, or source.

## Rules for routing and occupation

```mermaid
flowchart TD
  accTitle: Output occupation from the packet head to the tail
  accDescr: At the start of a frame, choose the output and its input owner. Retain that assignment across gaps in the input and stalls at the output. Release after the tail is accepted and update the round-robin priority target.
  H["Select the output based on the header destination"] --> A["Select the input owner"]
  A --> L["Occupy the output from the time of presentation"]
  L -- "Wait for output, input blank, body flit" --> L
  L -- "Accept the end" --> R["Release and update the next priority destination"]
  R --> H
```

Each input has `valid/ready`, `data`, `dest`, and `last`. The first flit's `dest` selects output 0 or 1. Once the head flit is accepted, hold the route and ignore `dest` in the body and tail flits. A one-flit packet serves as both the header and the tail.

Requests to the same output are arbitrated using per-packet round-robin. Immediately after reset, input 0 is prioritized, and upon acceptance of the tail, the other input becomes the next priority target. The priority target is not changed per flit. Transfers to different outputs can proceed simultaneously.

The header reserves the output **At the time of presentation**. Do not switch to a later-arriving competing input even if it has not yet been accepted. Once an output is reserved, no other packet may interleave with the current packet, even if its input pauses. Maintain occupation until the end is accepted by `valid && ready`.

The source retains `valid` and all payload until the presented flit is accepted. In a single-clock, bufferless combinational transfer, the output's `ready` propagates to the input. Reset is synchronous and active-low; it cancels occupation, routing, and in-flight packets, and the source resumes from the next header.

## Running the example and interpreting results

Use Python 3.10 or later and Icarus Verilog, and run from the repository root.

```sh
python3 examples/local-packet-switch/run.py
python3 examples/local-packet-switch/run.py --profile nightly
python3 -m unittest discover -s examples/local-packet-switch/tests -v
```

`width8` and `width16` have flit data widths of 8 and 16 bits, respectively. Determine the acceptance destination and transfer order using the software's occupation and arbitration model, and cross-check all valid outputs in the RTL. The testbench also includes a scoreboard that records accepted inputs by header destination and compares the output data and tail. Expected data is not generated from the DUT's internal paths.

Using only fixed scenarios, it reaches 14 targets including simultaneous transfer of both outputs, contention on the same output, waiting at the head and tail, late-arriving contention inputs, blank inputs within a packet, destination change in the body, and mid-stream reset. In random cases, the destination, length, data, and interval of both inputs and the output waiting are varied. Incomplete and unmatched items at the end are also checked.

| Mutation | Fault | Detection label |
| --- | --- | --- |
| 1 | Ignore output occupation by packets | `PACKET_FLOW` |
| 2 | Always prioritize input 0 in simultaneous contention | `PACKET_FLOW` |
| 3 | Change the path based on the body destination | `PACKET_FLOW` |
| 4 | Output all flits as a tail | `PACKET_DATA` |

The seven self-tests include packet-ordered acceptance, contention after header presentation, payload path retention, and mid-packet reset. `--demo-bug 1..4` also fails for the normal case. JUnit has 14 smoke and 18 nightly tests; the evidence format follows [Shared procedure](../local-common/README.md).

On 2026-10-31, smoke/nightly for both configurations, 7 self-tests, Verilator lint for all configurations and mutations 0–4, and read and `proc; opt; check -assert` for both configurations were confirmed.

## Verification scope

The 2×2 switch alone lacks virtual channels, input FIFOs, credits, mesh connections, multicast, CRC, and retransmission. Arbitration advances to the next packet provided that the entire finite packet is supplied and the receiver resumes accepting transfers. This is not an example that proves fairness tolerant of indefinite input stalls or deadlock avoidance across the entire network. For retransmission, refer to [Another link example](../local-retry-link/README.md).

## Native functional coverage

In [Measurement examples using Verilator](../local-functional-coverage/README.md), actual coverpoints, crosses, and the DB can be confirmed. Every configuration must hit all 14 bins, and the hit counts must match an independent count of events. This is a measurement plan separate from the existing `COVER` targets.

```sh
python3 examples/local-functional-coverage/run.py --example packet-switch
```
