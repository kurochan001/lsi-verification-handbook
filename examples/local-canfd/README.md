# Checking the CAN FD transmit bitstream

[日本語](README.ja.md)

A single transmitter constructs data frames with 11-bit identifiers. Python supplies the expected bit sequence and checks each transmit pin value and its duration in clocks. The model covers Classical CAN and ISO CAN FD. Frame format, length, CRC, bit stuffing, and bit-rate switching can be observed independently. [RTL](rtl/canfd_tx.sv)  /  [Expected-value model](run.py)  /  [Testbench](tb/canfd_tb.sv)

## Inputs and timing

On `start` while idle, latch `identifier`, `fd`, `brs`, the four-bit `dlc`, and the 512-bit `payload`. `payload[511:504]` holds the first byte. For FD, DLC values 0–8 represent that many bytes. DLC values 9–15 represent 12, 16, 20, 24, 32, 48, and 64 bytes, respectively. For Classical CAN, the data length stays at eight bytes when DLC exceeds eight.

`bit_valid` marks the start of each bit and `stuffed` identifies inserted bits. At the nominal rate, a bit lasts three clocks in `x3` and five in `x5`. At the data rate it lasts one clock in both configurations. With BRS enabled, the fast phase begins after the BRS bit and continues through the end of the CRC sequence. The CRC delimiter returns to the nominal rate. The integer clock boundaries approximate switching at the sample points within the BRS bit and CRC delimiter. The transmitter drives a recessive bit during the ACK slot. Arbitration, ACK observation, retransmission, and physical-layer delay are outside scope. [Bosch introduction to CAN FD](https://www.bosch-semiconductors.com/products/ip-modules/can-protocols/can-fd/)

## Expected results and fault detection

Python constructs logical fields in transmission order and computes the CRC by binary polynomial division. The RTL generates the bitstream sequentially and updates the CRC register one bit at a time. Classical CAN CRC15 excludes stuff bits. Dynamic bit stuffing applies from SOF through the end of the CRC sequence. FD uses CRC17 for payloads up to 16 bytes and CRC21 for 20–64 bytes. The FD CRC includes dynamic stuff bits through the data field, the three-bit Gray-coded stuff count, and its even parity. Insert the complement of the preceding bit at the start of the CRC field and after each group of four logical bits. [Bosch paper on CAN FD error detection](https://www.bosch-semiconductors.com/media/ip_modules/pdf_2/papers/icc_2015_mutter_1.pdf)  /  [CiA explanation of the CRC](https://www.can-cia.org/can-knowledge/cyclic-redundancy-check-crc-in-can-frames)

Directed cases include an empty frame, the 16/20-byte CRC boundary, a 64-byte frame, both BRS values, and reset and recovery during transmission. The testbench monitors `tx` and `bit_valid` throughout each nominal-rate bit's hold time. At the end of a frame that passed checking, record the applicable [Ten goals](requirements.json) items. Unit tests also cover all 16 FD DLC values, the six or seven fixed stuff bits, a known CRC15 value, and rejection of an intentionally incorrect expected bitstream.

| Mutation | First detected failure |
| --- | --- |
| Delay dynamic stuffing until six identical bits occur | CANFD_STUFF |
| Select CRC17 even for payloads of 20 bytes or longer | CANFD_CRC |
| Keep the nominal rate when BRS requests the data rate | CANFD_STREAM |
| Transmit the FD format bit FDF as dominant | CANFD_STREAM |

## Execution and verified results

```sh
python3 examples/local-canfd/run.py --out artifacts/canfd-smoke
python3 examples/local-canfd/run.py --profile nightly --out artifacts/canfd-nightly
python3 -m unittest discover -s examples/local-canfd/tests -v
```

On 2026-11-23, both configurations passed 12 smoke runs and 16 nightly runs in total. Each configuration reached 10/10 coverage goals. Across both configurations the checks detected 8/8 mutants. All six unit tests passed. Smoke adds four random frames to the fixed sequence. Nightly runs 12 random frames for each of three seeds.
