# Integrating CRC, ACK, retransmission, and duplicate suppression

[日本語](README.ja.md)

In addition to [Packet CRC](../local-packet-crc/README.md), this example confirms discarded erroneous data, lost ACKs, retransmissions, duplicate elimination on the receiving side, and retransmission limits. The stop-and-wait method of sending one packet and waiting for an ACK, along with the concept of sequence numbers, were referenced in [RATP of RFC 916](https://www.rfc-editor.org/rfc/rfc916.html). The frame format, CRC, ACK encoding, and interface were defined for this example. It does not implement RATP.

## Even if an ACK is lost, data is not delivered redundantly.

```mermaid
sequenceDiagram
  accTitle: Retransmission and duplicate elimination after ACK loss
  accDescr: The transmitter sends data, and the receiver delivers it to the application only once. If an ACK is lost, the same sequence number is used for retransmission, and the receiver does not deliver the data again but returns only the ACK.
  participant T as Transmitter
  participant R as Receiver
  participant A as Receiving application
  T->>R: seq 0, data, CRC
  R->>A: Deliver data once
  R--xT: ACK 0 is lost
  Note over T: Timeout
  T->>R: Resend the same seq 0, data, CRC
  Note over R: Duplicate frame. Do not deliver it a second time.
  R-->>T: ACK 0
```

A transmitted frame consists of a 1-bit sequence number, 8-bit data, and an 8-bit CRC, totaling 17 bits. The CRC uses polynomial `0x107`, MSB-first, initial value 0, xorout 0, and also protects the sequence number. The Python expected value is calculated using polynomial remainder, separately from the RTL LFSR. Injection values for old ACKs are explicitly specified in the vector and are not derived from the DUT's current value.

ACKs use 4-bit encoding: seq 0 is `0011`, and seq 1 is `1100`. The transmitter accepts only ACKs with valid encoding that match the current sequence number. On success, the sequence number is inverted; on retransmission, the sequence number and data are retained.

The receiver has one output buffer. For a new sequence number, accept the frame and return an ACK only if buffer space is available. It also accepts frames arriving in the same cycle as the held output is accepted, treating them as having space (verified in a fixed scenario). For a duplicate of the previous frame, return an ACK without delivering the payload a second time. While the output is being held, it can still ACK duplicates of already received frames.

Since the ACK is returned upon acceptance into the receive buffer, output to the receiving application may be deferred even after successful transmission.

Transmission requests, output data, and completion notifications are transferred using valid/ready handshakes. After passing the transmission frame to the communication channel `wire_valid && wire_ready`, it begins counting the timeout. The wait before the communication channel receives the frame does not consume retry counts.

## Ambiguity between the retry limit and delivery results

Retries up to `RETRIES` times in addition to the initial transmission. Upon reaching the limit, it returns an error completion notification and `failed=1`, and does not accept new inputs until reset.

An error does not mean that the data was not delivered to the other party. Tests both cases where data was not delivered and where data was delivered but the ACK was completely lost. In the latter case, delivery to the receiving application occurs only once. In this state, do not advance the sequence number to continue communication; instead, synchronize the states of the transmitter, receiver, and communication channel and perform a reset.

Reset cancels pending transmissions, completion notifications, receive buffers, and ACKs. To uniquely identify application re-execution across resets, a separate design such as a transaction ID is required.

## Running the example and detecting implementation faults

Run the commands from the repository root with Python 3.10 or later and Icarus Verilog.

```sh
python3 examples/local-retry-link/run.py
python3 examples/local-retry-link/run.py --profile nightly
python3 -m unittest discover -s examples/local-retry-link/tests -v
```

`timeout3` is TIMEOUT=3, RETRIES=2; `timeout5` is 5, 3. Fixed scenarios alone reach 20 targets. JUnit has 14 smoke tests and 18 nightly tests, and in addition to [Shared procedure](../local-common/README.md), it cross-checks the actual counts of inputs, deliveries, successes, failures, and retries.

| Mutation | Fault | Detection label |
| --- | --- | --- |
| 1 | Invert sequence numbers on retries | `LINK_TX` |
| 2 | Ignore receive CRC mismatches | `LINK_RX` |
| 3 | Deliver duplicate frames as new data | `LINK_RX` |
| 4 | Accept ACKs with different sequence numbers | `LINK_TX` |

`--demo-bug 1..4` also fails in the normal case. The seven self-tests include RTL CRC cross-checking for all 512 messages, single-bit errors at all 17 bit positions, one delivery when ACKs are lost, retransmission limits for both delivered and undelivered messages, and long channel delays.

On 2026-11-07, smoke/nightly tests for both configurations and the seven self-tests passed with Python 3.14.7 and the Icarus Verilog 14.0 development version. Linted all configurations of the transmit/receive circuits and mutations 0 through 4 with Verilator 5.052.

## Verification scope

It is a single-clock, one-byte-unit, unidirectional data link. The channel models frame loss, corruption of specified bits, and loss/corruption of ACKs that return in the next cycle. Injection of old ACKs uses the opposite number from the current one. Does not handle frame delay/reordering older than one sequence number wraparound, one-sided reset, connection establishment, PHY/serialization, multiple unacknowledged frames, or cryptographic authentication. Does not guarantee delivery success for communication outages of any duration.
