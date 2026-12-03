# CRC generation, receive checks, and packet boundaries

[日本語](README.ja.md)

This is a teaching material that incorporates valid bytes of a 32-bit input into the CRC and returns an 8-bit CRC field and check result at the end of the packet. The CRC value is notified via a separate output; it is not a circuit that retransmits the payload and serially inserts the CRC byte. The example checks that the same engine can generate the transmit CRC and compare its result with the received CRC.

## Calculation and handshake

```mermaid
flowchart LR
  accTitle: CRC engine that incorporates valid bytes
  accDescr: Compute the CRC over the valid bytes of accepted beats (VALID and READY). Latch the CRC and comparison result on LAST.
  I["Accepted data and keep"] --> B["Extract valid bytes from the lower lanes"] --> C["Update CRC"]
  C --> L["Finalize CRC field with LAST"] --> O["Hold result until READY"]
  E["Received CRC and check enable"] --> O
```

Use an 8-bit CRC with polynomial 0x07, no input or output reflection, and no final XOR. Test initial values 0 and 0xFF in separate configurations. Within a beat, capture from the least significant byte lane; within each byte, compute from the MSB. Handle empty packets and TKEEP=0.

| Condition | Behavior | Independent cross-checking |
| --- | --- | --- |
| Partial and sparse TKEEP | Calculate only for valid lanes | Polynomial division of the extracted byte sequence |
| Check enable = 1 | Compare the calculated value with the received CRC | Normal CRC and 1-bit corrupted CRC |
| Waiting for output | Hold CRC, error, and VALID | Comparison every clock cycle |
| Packet end and reset | Start the next calculation from the initial value | Continuous packets, mid-packet discard, and recovery |

Python treats the entire message as one integer and uses polynomial division. It implements the calculation independently of the RTL's sequential byte and bit updates. Also verify that the CRC for `123456789` is 0xF4 with an initial value of 0 ([CRC RevEng CRC-8/SMBUS definition](https://reveng.sourceforge.io/crc-catalogue/all.htm#crc.cat.crc-8-smbus)). An initial value of 0xFF is a comparison setting for this textbook and does not represent the result of verifying the entire SMBus.

## Byte lane ordering and retention of results

The fixed case of `123456789` is input over the following 3 beats. Reconstruct the string starting at the lowest byte lane to distinguish the processing order from the printed hexadecimal order.

| Beat | s_data | s_keep | Byte order to be absorbed into the CRC | s_last |
| --- | --- | --- | --- | --- |
| 0 | `0x34333231` | `1111` | `31 32 33 34` (1234) | 0 |
| 1 | `0x38373635` | `1111` | `35 36 37 38` (5678) | 0 |
| 2 | `0xEEEEEE39` | `0001` | `39` (9). The upper 3 bytes are excluded | 1 |

With INIT=0, accepting the last beat results in the CRC field being `0xF4`. For the configuration with INIT=0xFF, use a different expected value calculated from that initial value.

```mermaid
sequenceDiagram
  accTitle: CRC packet calculation and output retention
  accDescr: Upon accepting LAST, finalize the result and hold the CRC and error while stopping input until the result is accepted.
  participant S as Input side
  participant C as CRC engine
  participant R as Result receiver side
  S->>C: Accept LAST=0<br/>Update CRC
  S->>C: Accept LAST=1<br/>Finalize CRC
  C-->>R: m_valid=1, present CRC and error
  Note over C,R: Hold the result while m_ready=0<br/>Stop input with s_ready=0
  R->>C: Accept the result when m_ready=1
  Note over C: From the next clock<br/>Resume accepting input
  S->>C: Calculate the next packet from INIT
```

During computation, `s_ready=1` allows the circuit to accept input. While holding the result, the circuit maintains the CRC and error with `m_valid=1` and `s_ready=0`. The input side stops even on the clock when the result is accepted, and can resume from the next clock interval. Reset discards data in the middle of calculation and unaccepted results. The ready/valid values shown here apply while reset is inactive.

## Run the example

```sh
python3 examples/local-packet-crc/run.py --out artifacts/packet-crc
python3 examples/local-packet-crc/run.py --profile nightly
python3 -m unittest discover -s examples/local-packet-crc/tests -v
```

Use [Shared procedure](../local-common/README.md). Each configuration has eight coverage goals. Four mutations affect the polynomial, handling of TKEEP, initialization between packets, and the reported check result. Alongside the fixed cases, smoke runs 30 packets and nightly runs 200 packets per seed for three seeds. 14/18 JUnit cases, five checks. The example does not estimate the probability of an undetected error, assess CRC detection for arbitrary error patterns, or verify a complete Ethernet frame.
