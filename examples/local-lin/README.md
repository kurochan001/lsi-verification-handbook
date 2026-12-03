# Verifying a LIN responder with breaks, protected IDs, checksums, and bit errors

[日本語](README.ja.md)

LIN (Local Interconnect Network) is a single-wire serial bus used for low-speed communication in automotive systems. The commander (master) sends the header. Depending on the ID, one responder (slave) either returns the response or receives the response sent by the commander or another node. This example writes the data link layer of the response node in RTL and cross-checks the bus level per bit time and notifications for header, reception, transmission completion, and errors against a Python protocol model. [RTL](rtl/lin_responder.sv)  /  [Expected-value model](run.py)  /  [Testbench](tb/lin_tb.sv)

## Contract between frame and circuit

```mermaid
flowchart LR
  accTitle: LIN frame structure
  accDescr: The commander sends a break, delimiter, synchronization byte 0x55, and protected ID. The node corresponding to the protected ID returns data of 1 to 8 bytes and a checksum.
  B["Break <br/> dominant for 13 bits or more"] --> D["Delimiter <br/> recessive 1 bit or more"]
  D --> S["Synchronization 0x55"]
  S --> P["Protection ID <br/> ID 6 bits + P0, P1"]
  P --> R["Response <br/> 1 to 8 bytes of data + checksum"]
```

| Item | Operation of this example |
| --- | --- |
| Byte | Start (0), 8-bit data (LSB first), stop (1). The bus is a wired-AND with dominant 0. |
| Break | The receiver considers a dominant level of 11 bit times or longer as a break and re-receives the header from any state. Ignore a 10-bit dominant interval. A 0x00 byte can produce at most nine consecutive dominant bits. |
| Synchronization | If not 0x55, it is a synchronization error (1). Do not perform automatic baud rate measurement. |
| Protected ID | P0＝ID0⊕ID1⊕ID2⊕ID4, P1＝¬(ID1⊕ID3⊕ID4⊕ID5). If it does not match, it is a parity error (2). |
| The ID (`pub_id`) that I transmit | After the 1-bit response space, transmit data and checksum without gaps. Read back each transmitted bit from the bus, and if it differs, release the bus with a bit error (5). |
| The ID (`sub_id`) that I receive | Receive allowing gaps between bytes. If the checksum does not match, report an error (3); if the stop bit is 0, report a frame error (4). |
| Checksum | Sum in 8 bits, carry the overflow back to the lower bits, and finally invert. enhanced (LIN 2.x) also includes the protected ID. Diagnostic frames with IDs 0x3C and 0x3D, and `lin13=1` (LIN 1.3 compatible) are classic (data only). |
| Other IDs | Notify only header acceptance and ignore responses. |

The header format, parity equation, usage of IDs 0x3C and 0x3D, and checksum calculation were confirmed using publicly available LIN explanations. [Microchip's explanation of the LIN data link layer](https://developerhelp.microchip.com/xwiki/bin/view/applications/lin/data-link-layer/)  /  [NI's overview of LIN](https://www.ni.com/white-paper/9733/en)  /  [Kvaser's overview of LIN](https://kvaser.com/about-can/can-standards/linbus/). The receive-side break threshold of 11 bits is a setting in this material aligned with [Microchip's explanation of UART LIN support](https://onlinedocs.microchip.com/oxy/GUID-D6315DA4-4399-4D39-80F4-F1F66A173640-en-US-2/GUID-3C5E0112-DE30-4F38-A65C-84B378E658CE.html), which defines a break as "at least 11 bits on receive and 13 bits on transmit." The behavior has not been checked against the text of the LIN standard (ISO 17987).

## Compare one bit time in a single line.

The configurations are `os8`, which sets one bit to 8 clocks, and `os16`, which sets one bit to 16 clocks. The RTL synchronizes the receive line through two flip-flops, aligns its sampling phase to the falling edge of the start bit, and samples at the middle of each bit. The testbench acts as a commander, driving the bus for one bit time per line, and counts the one-clock pulses that occur during that period. At the end of each row, compare the node's transmit level (`LIN_TX`), the header notification and ID (`LIN_HDR`), the error flag and error code (`LIN_ERR`, with `LIN_CSUM` for checksum and `LIN_BIT` for bit errors), and the received data and transmission-complete indication (`LIN_DATA`), in that order.

The Python model has no clock; it only describes the state progression per bit time. The expected values specify what happens on which line and do not depend on the clock count. For coverage, Python annotates each stimulus row with a target name. That target receives credit only if the testbench comparisons for the row pass. [Requirements catalog](requirements.json) lists 5 requirements and 19 targets.

## Fixed scenario

| Scenario | What to check |
| --- | --- |
| Exactly 11-bit break | Received as a header |
| Synchronization and ID after 10-bit dominant | Not a break, so no notification is issued |
| Reception of enhanced, including sum with carry | Receive a valid response, then change one checksum to produce error 3 |
| Transmission of 3 bytes and 8 bytes | Response space, level of each bit, and checksum |
| Gaps of 0 to 3 bits between bytes | Continuing reception |
| ID 0x3C (reception) and 0x3D (transmission) | Diagnostic frames use the classic checksum. |
| `lin13=1` | Normal ID, also classic |
| Synchronization 0x54, parity mismatch, ID of another node | Error 1, Error 2, only acceptance notification |
| Stop bit 0 in the middle of the response | Frame error 4 |
| 13-bit break in the middle of the response | After a frame error, re-receive the next header |
| The commander drives dominant bits during transmission | Report error code 5 on that bit and immediately release the bus |
| Reset during the response | Correctly receive the next frame |

Random tests vary ID, length, data, `lin13`, break length (11, 13, or 16 bits), and gaps. They occasionally corrupt a checksum or parity bit, or force one transmitted bit dominant.

## Deliberate implementation faults

| ID | Faulty implementation | Detection label |
| --- | --- | --- |
| 1 | Do not invert P1 | `LIN_HDR` (failure to receive the correct header) |
| 2 | Do not include the protection ID in the enhanced sum | `LIN_CSUM` |
| 3 | Do not add back the carry | `LIN_CSUM` (carry occurs on the first reception) |
| 4 | Do not re-read transmitted bits | `LIN_BIT` |

In self-tests, verify that the error of setting the break threshold to 10 bits results in `LIN_HDR` in the header after 10 bits of dominant, and that the error of omitting the response space results in `LIN_TX`. Verify that the protected IDs match the published values (0x80, 0xC1, 0x42, 0x03, 0x3C, 0x7D) for IDs 0x00 to 0x03 and 0x3C and 0x3D.

## Run the example

```sh
python3 examples/local-lin/run.py --out artifacts/lin-smoke
python3 examples/local-lin/run.py --profile nightly --out artifacts/lin-nightly
python3 -m unittest discover -s examples/local-lin/tests -v
```

smoke adds 12 random frames × 1 seed to the fixed scenario; nightly adds 40 frames × 3 seeds. The judgment and evidence are as per [Shared procedure](../local-common/README.md).

## Verification scope

On 2026-11-29, smoke (12 runs, 14 JUnit cases) and nightly (16 runs) passed for both configurations with Python 3.13.18 and Icarus Verilog 14 series (built from `ca6b8d3`), each configuration reached the target of 19/19, and mutations were detected in a total of 8/8 across both configurations. There are nine self-tests. With common linting in Verilator 5.052, both configurations have 0 warnings.

The target is the data link layer logic. Does not handle the physical layer (voltage levels, slew rate, transceiver), baud rate correction due to clock skew and synchronization bytes, upper limit of response time (TResponse_Maximum), schedule tables, event-triggered and sporadic frames, diagnostic transport layer, sleep and wake-up, or compliance with ISO 17987. [Automotive verification guide](../../docs/method/automotive-verification.md) links to this example alongside [CAN 2.0A](../local-can/README.md), [CAN FD](../local-canfd/README.md), and [End-to-end communication protection](../local-e2e-guard/README.md).
