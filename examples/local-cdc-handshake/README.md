# Checking multi-bit req/ack transfers, pulses, and reset across clock domains

[日本語](README.ja.md)

In circuits with different transmit and receive clocks, verify multi-bit transfer using a four-phase req/ack, pulse synchronization using toggle, and reset synchronization with asynchronous assertion and synchronous deassertion. Separately determine data retention, duplicate or missed acceptance, backpressure, and request discard during reset.

## Relationship between transfer and synchronization

```mermaid
flowchart LR
  accTitle: Four-phase handshake and pulse synchronization
  accDescr: The transmitter holds the request and data, and the receiver accepts them and returns an ack. The pulse restores the toggle by synchronizing it.
  S["Transmitter <br/>src_valid and data"] --> H["req hold <br/>data hold"]
  H --> RS["req synchronization<br/>2 or 3 stages"]
  RS --> D["Receiving side<br/>dst_valid and dst_ready"]
  D --> ACK["ack"]
  ACK --> AS["ack synchronization<br/>2 or 3 stages"]
  AS --> S
  P["src_pulse"] --> T["toggle"] --> PS["toggle synchronous"] --> DP["dst_pulse"]
  R["rst_n"] --> RST["Asynchronous assertion<br/>Synchronous deassertion"] --> D
```

The figure shows a logical CDC path. The example does not establish the physical behavior of metastability or demonstrate that the technique applies to arbitrary CDC schemes.

## Specification

- On the rising edge of the transmit clock, if `src_valid && src_ready`, capture data into `data_reg` and set `req=1`. `src_ready` is 0 during requests and during ack synchronization.
- `req` passes through `SYNC_STAGES` stages of the receive clock and becomes `dst_valid=req_sync_last && !ack`. If `dst_valid && dst_ready` at the rising edge of the receive clock, then `ack=1`.
- When the sender sees the synchronized acknowledgment, it sets `req=0`. When the receiver sees req fall, it sets `ack=0`. Data is held until ack returns.
- If both clocks rise simultaneously, both domains sample the other side's signal before the update.
- `src_pulse` is converted to toggle on the transmit side, making the post-synchronization change on the receive side a one-cycle `dst_pulse`. `src_pulse` is an input that is asserted high for only one rising edge on the transmit side. An interval is required for the receive side to observe each toggle, and unlimited bursts are not guaranteed.
- `rst_n` asserts asynchronously in both domains. In the receiving domain, deassertion passes through `SYNC_STAGES` synchronizer stages. The receiver's state holds the reset value until the synchronous reset is removed. This example excludes synchronization of reset deassertion on the transmit side.
- The data bus is bundled data held by req/ack. This is not a method that synchronizes each bit independently.

## Independent expected values and clock stimuli

Python generates both clocks in ticks and advances each domain on its own rising edges. Alongside a cycle model that represents synchronizer latency, an independent SystemVerilog checker compares transmitted and received data and their respective counts.

| profile | Transmit clock | Receive clock | What it checks |
| --- | --- | --- | --- |
| 0 | Fast | Slow | Transmit-side lead and backpressure |
| 1 | Slow | Fast | Receive-side lead |
| 2 | Same | Same (phase difference) | Near simultaneous rising edge |
| 3 | 2±1 tick | 4±1 tick | Random including half-cycle jitter |

[Requirements catalog](requirements.json) lists 4 requirements and 15 targets. The fixed scenario includes transfers of 0x00, 0xFF, 0x55, and 0xAA, waiting, continuous transfers, reset during a request, continuous pulses and reset, and three clock profiles.

## Four-phase completion and the clock for observation

To accept the next request, ack must return to the sender, and both req and ack must return to 0. Depending on the configuration, synchronization in the diagram has a two- or three-stage delay.

```mermaid
sequenceDiagram
  accTitle: Four-phase handshake including the return of req and ack
  accDescr: The sender holds the data. Before it accepts another request, the receiver captures the data, ack rises, req falls, and ack falls.
  participant S as Transmitting domain
  participant D as Receiving domain
  S->>D: Synchronize data hold and req=1
  Note over D: Assert dst_valid<br/>Wait for dst_ready
  D->>S: Synchronize ack=1 after acceptance
  S->>D: Observe ack and synchronize req=0
  D->>S: Observe req falling edge and synchronize ack=0
  Note over S: src_ready=1<br/>Proceed to the next request
```

| Observation target | Counting point | What it checks |
| --- | --- | --- |
| Transmission acceptance | valid and ready on src_clk rising edge | Save expected data and increment acceptance count |
| Reception acceptance | valid and ready on dst_clk rising edge | Match with saved data and reception count |
| Backpressure | valid is asserted and ready is 0 on the rising edge of dst_clk | Confirm actual reception wait |
| Pulse | Synchronization pulse is 1 on dst_clk rising edge | Count one pulse exactly once |
| Reset and termination | Discard pending items on reset, drain before termination | Transmitted count = Received count + Reset-discarded count, no pending items |

Wait specifications are handled by the number of rising edges of the receive clock. While the transfer waits for reception, the transmitter presents a different next item with valid held high. Check that the data belonging to the pending request stays unchanged. Pulse stimulus waits for 40 ticks after transmission, and flushes the remaining synchronization at the end. It is also confirmed that a single pulse does not reach the continuous pulse target. In the four-phase protocol, consecutive transfers issue the next request after the return handshake. The interface does not accept a transfer on every clock.

The necessity of spacing can also be referenced in [AMD's pulse CDC description](https://docs.amd.com/r/en-US/pg382-xpm-cdc-generator/XPM_CDC_PULSE). The minimum interval and reset conditions of the product macro are not directly applied to this course material.

## Configuration and Intentional Misimplementation

| Configuration | Number of Synchronization Stages |
| --- | --- |
| `sync2` | 2 |
| `sync3` | 3 |

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Invert the LSB of Received Data | CDC_DATA |
| 2 | Do Not Deassert ack After req Falling Edge | CDC_READY |
| 3 | Always Output a Constant High Pulse | CDC_PULSE |
| 4 | Do Not Synchronize Reset Deassertion | CDC_RESET |

Detect mutation 3 by checking for a level in place of a pulse, and mutation 4 by checking the number of receive-side reset synchronizer stages. Negative-test observations do not count toward the 15 normal targets.

## Run the example

```sh
python3 examples/local-cdc-handshake/run.py --out artifacts/cdc-handshake
python3 examples/local-cdc-handshake/run.py --profile nightly --out artifacts/cdc-nightly
python3 -m unittest discover -s examples/local-cdc-handshake/tests -v
```

In addition to the directed scenarios, smoke sends 30 transmissions with one seed and nightly sends 120 transmissions for each of three seeds. With 7/9 cases per configuration and 14/18 cases overall in JUnit, the self-test consists of 8 cases

## Verification scope

On 2026-10-28, both smoke/nightly configurations, 14 targets, 4 types of mutations, and 6 confirmations succeeded with Python 3.14.7 and Icarus Verilog 14.0 development version.

Even after the review fix on 2026-10-29, both smoke/nightly configurations succeeded; the requirement catalog has 15 targets in revision 2, and the self-test has 8 items. Added recurrence-prevention cases and figures, and cross-checked the executed source hash against the current file.

This material confirms digital delay, phase, and reset sequence. The exercise leaves metastability probability, MTBF, physical synchronizer placement, timing constraints, and structural CDC/RDC analysis to separate checks. It cannot establish correctness for arbitrary multibit schemes or substitute for an asynchronous FIFO. Phase and jitter are testbench stimuli, not silicon variation distributions.
