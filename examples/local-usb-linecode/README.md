# Verifying full-speed USB NRZI, bit stuffing, and error detection

[日本語](README.ja.md)

The transmitter assembles a token or data packet and sends it over a logical USB link to the receiver. The test compares the transmitter output with a J/K/SE0 sequence calculated in Python and checks the receiver's PID, payload, and error flags. Each clock represents one full-speed bit time. [Transmitter RTL](rtl/usb_linecode.sv)  /  [Receiver RTL](rtl/usb_linecode_rx.sv)  /  [Testbench](tb/usb_tb.sv)

## Two packet types

`tok` sends the PID, an 11-bit token field, and a CRC5. In an ordinary token, the low seven bits are the address and the high four bits are the endpoint. In an SOF packet, the same 11 bits hold the frame number. The receiver reports a length of two bytes, rounding up the 11-bit storage width. `dat` sends a PID, a zero- to eight-byte payload, and a CRC16. Each byte is transmitted LSB first. The receiver determines the length from the position of EOP. A start request for 9–15 bytes leaves the transmitter idle.

The transmitter inserts a zero after six consecutive ones, counting the final one of SYNC. In NRZI, zero changes the line state and one holds it. EOP consists of two bit times of SE0 followed by one bit time of J. J is encoded as `01`, K as `10`, and SE0 as `00`. Reading `line` in `{D−, D+}` order gives the full-speed J state with D+ high. The receiver checks the complementary PID nibbles, stuff-bit positions, CRC residue, and EOP order and duration. The model starts at the synchronized logical bitstream. PHY clock recovery, transaction responses, and host scheduling are outside scope. [USB 2.0 specification, Chapters 7 and 8](https://usb.org/document-library/usb-20-specification)

## Expected results and error injection

Python generates the CRC sequence by binary polynomial division of the payload. The RTL transmitter updates a CRC shift register. After shifting in the received CRC, the receiver checks the residue against `0x06` for CRC5 or `0xb001` for CRC16. The RTL CRC register shifts right with LSB-first input. Its residues are the bit reversals of the USB 2.0 specification values `01100b` and `1000000000001101b`. Unit tests include three CRC5 examples published by USB-IF, a known CRC16 value, and a stuff bit immediately before EOP. [Expected-value model](run.py)  /  [USB-IF CRC calculation examples](https://www.usb.org/sites/default/files/crcdes.pdf)

The testbench first checks the correct transmitted sequence. In the downstream channel it then independently alters a PID complement bit, CRC bit, stuff bit, or the SE0 duration. Verify that the receiver reports completion exactly once and asserts only the error flag for the injected fault. [Requirements catalog](requirements.json) has nine coverage goals for normal reception, zero and nonzero values, bit stuffing, four error types, and recovery from reset during transmission.

| Mutation | First detected failure |
| --- | --- |
| Delay stuffing until the seventh consecutive one | USB_STUFF |
| Initialize the transmit CRC register to zero | USB_CRC |
| Invert the receiver's verdict on the PID complement check | USB_PID |
| Change NRZI to transition on one | USB_LINE |

## Execution and verified results

```sh
python3 examples/local-usb-linecode/run.py --out artifacts/usb-linecode-smoke
python3 examples/local-usb-linecode/run.py --profile nightly --out artifacts/usb-linecode-nightly
python3 -m unittest discover -s examples/local-usb-linecode/tests -v
```

On 2026-11-23, both configurations passed 12 smoke runs and 16 nightly runs in total. Each configuration reached 9/9 goals. The two configurations detected 8/8 mutants in total. All seven unit tests passed. Smoke adds eight random packets to the directed cases. Nightly adds 30 for each of three seeds.
