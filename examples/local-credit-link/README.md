# Verifying credit-based communication on two channels

[日本語](README.ja.md)

Each channel has a transmit queue and a credit count corresponding to the number of receive buffers. Inputs are accepted via valid/ready, and only channels with credits are transmitted. If both are transmittable, selection is made via round-robin. The transmit-side queue and the receive-side free slots are managed separately.

## Separate queues and receive slots

Data accepted into the input queue is transmitted only when there are credits corresponding to the free slots on the receive side.

```mermaid
flowchart LR
  accTitle: Separate queues and receive slots
  accDescr: Data accepted into the input queue is transmitted only when there are credits corresponding to the free slots on the receive side.
  I["Input valid/ready"] --> Q["Queues for channels 0 and 1"] --> A["Arbitrate among channels ready to transmit"]
  C["Per-channel credit"] --> A
  A --> S["Transmission and credit decrement"]
  R["Return input from the receiver"] --> V["Check validity against the ledger of outstanding transactions"] --> C
```

A newly transmitted item cannot be credited as returned on that same edge. Transmission becomes possible on the next cycle upon return to zero credit.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Transmission | Subtract 1 from the target channel | Order, data, and remaining credits |
| Valid return | Add the unreturned amount before the edge | Per-channel ledger |
| Excessive return | Ignore and notify bad_return | Boundary between full and simultaneous transmission |

## Contract and Reference Model

Both configurations use 8-bit data. Queue depth and initial credit are both 2 in one configuration and both 4 in the other. If the input is not accepted, hold valid, channel, and data, and the testbench also checks that condition. Python also holds pending inputs while creating the next schedule.

Decrease the credit for the corresponding channel by 1 for each transmission. Returns are accepted only if there are actual unreturned items before that edge. If a return occurs when initial credit is full, ignore it and notify `bad_return`. A credit for a transmission cannot be returned on the same clock edge as that transmission. With a return from zero, a new transmission becomes possible in the next cycle.

Select normal return stimuli from the Python unreturned ledger, varying return latency and channel differences. On the first attempt, explicitly inject invalid returns to verify notifications. Include boundary cases where a full channel returns on the same edge it transmits in the fixed scenario. Reset discards the queue and unreturned items, assuming both ends coordinate to return to initial credit. This is not a recovery method for an asynchronous link where only one side retains state.

## Checks and execution

Cross-check reception, transmission, data, remaining credit, queue count, and invalid return notifications against the Python independent queue, unreturned ledger, and selection order. Each configuration has ten targets covering both channels, credit exhaustion and return, simultaneous transmission, a full queue, and recovery from reset. Also compare the order within the channel and the selection order when transmission is possible, every cycle.

The four types of mutations are: omission of subtraction at transmission, swapping of the return channel, data corruption, and incorrect initial credit.

```sh
python3 examples/local-credit-link/run.py
python3 examples/local-credit-link/run.py --profile nightly
python3 -m unittest discover -s examples/local-credit-link/tests -v
```

Use [Shared procedure](../local-common/README.md). Smoke adds 100 cycles to the directed scenarios. Nightly adds 1,000 cycles for each of three seeds. The test drains the outstanding data at the end. JUnit for 2 configurations has 14/18 items, self-tests have 5 items. Rather than modeling the actual receive memory, physical link, and CDC, treat completion of reception as an external return input.
