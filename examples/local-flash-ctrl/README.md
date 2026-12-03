# Serial flash write enable, erase boundaries, and timeouts

[日本語](README.ja.md)

The controller sends serial commands to a mock device with 16 bytes of NOR memory. Independent checks cover write enable, transmitted bits, status sampling, read data, and the contents visible through the XIP window. The opcodes, address width, and status transfers are specific to this exercise.

## Circuit contract

While idle, the host pulses `go` for one cycle and supplies a command, an eight-bit address, and one data byte. After acceptance, the controller transmits the entire frame even if the input changes during transfer. It reports completion with a one-cycle `done` pulse and rejection or timeout with a one-cycle `err` pulse.

| Command | Bytes transmitted on the serial link, in order | State at completion |
| --- | --- | --- |
| Read `03` | 03, address, 00, 00 | Bit 0 of the third response byte carries status. The fourth byte carries data. Status 1 reports an error. Retain the read value |
| Write enable `06` | 06 | Set `wel` |
| Program `A0` | A0, address, data | Program the specified byte using only 1-to-0 transitions. Consume write enable and, on success, return four busy samples |
| Sector erase `32` | 32, address | Restore all four bytes in the addressed sector to FF and return six busy samples |
| Chip erase `D8` | D8 | Restore all 16 bytes to FF and return six busy samples |
| Clear fault `C7` | C7 | Clear the latched fault. If a fault was present, return four busy samples |

The teaching opcodes differ from commercial serial NOR flash opcodes. Many datasheets use `02` for page program, `20` for 4 KB sector erase, `D8` for 64 KB block erase, `C7` or `60` for chip erase, and `05` for status read (see [W25Q128JV](https://cdn.sparkfun.com/assets/7/2/4/9/e/w25q128jv.pdf) and [S25FL204K](https://www.infineon.com/dgdl/Infineon-S25FL204K_4-Mbit_3.0_V_SPI_Flash_Memory-AdditionalTechnicalInformation-v09_00-EN.pdf)). In this exercise `D8` performs chip erase and `C7` clears a fault. Use the exercise's opcode table when reading these traces. For a real controller, derive opcodes from the target device datasheet or its SFDP (JESD216) data, and maintain an independent opcode table in the reference model.

The controller rejects undefined commands and program or erase operations with `wel=0`, without asserting CS. A successfully transmitted frame other than `06` consumes write enable. A prohibited 0-to-1 program operation or an out-of-range write preserves memory and latches a fault until it is cleared. While idle, the XIP window returns the value at the input address and takes priority over a simultaneous command. Out-of-range reads and host reads during a transfer return FF.

`div1` uses one input clock per SCLK half-period, and `div4` uses four. CS is active low and SCLK idles low. Data is sent MSB first, sampled on rising edges, and advanced to the next bit on falling edges. After a modifying command, the controller deasserts CS for one input clock before selecting the device again. During the wait, SCLK remains low and the controller samples the MISO busy level once per bit period. Six busy samples followed by zero on the seventh indicate success. A seventh busy sample reports an error. Reset aborts the transfer and initializes each mock memory byte to its address XOR A0.

## Expected results and fault detection

[Python reference model](run.py) calculates the byte array, write enable, fault state, serial frame, and permitted wait times for each instruction. [Testbench](tb/flash_tb.sv) checks CS, SCLK, and MOSI on the actual pins every input clock, verifies that MISO remains stable while SCLK is high, and checks the response and write-enable state. [Mock device](rtl/flash_model.sv) acts only on the bits it receives at its pins. After a sector erase, check every address, including neighboring sectors. After chip erase, compare a serial read from every byte.

| Mutation | Observed failure | Label |
| --- | --- | --- |
| 1 | CS asserts for a program operation without write enable | FLASH_CTRL |
| 2 | Erase terminates early on the sixth busy sample | FLASH_CTRL |
| 3 | Only the program data is transmitted LSB first | FLASH_DATA |
| 4 | WIP remains asserted on the sample where busy clears | FLASH_STATE |

[Requirements catalog](requirements.json) has four requirements and 14 goals. In addition to 58 fixed operations, smoke runs 20 random operations for one seed and nightly runs 100 for each of three seeds. Random operations add write enable and XIP reads as needed, so the number of vector rows varies by seed.

## Run the example

```sh
python3 examples/local-flash-ctrl/run.py --out artifacts/flash-ctrl-smoke
python3 examples/local-flash-ctrl/run.py --profile nightly --out artifacts/flash-ctrl-nightly
python3 -m unittest discover -s examples/local-flash-ctrl/tests -v
```

On 2026-11-23, both configurations passed 12 smoke and 16 nightly cases using Python 3.14.7 and Icarus Verilog 14.0 development. Each configuration reached 14/14 goals and detected 4/4 mutants. There are nine self-tests. The scope is one-byte programming per command, two clock divider settings, and the logical behavior of this 16-byte model. Page wraparound, physical nonvolatility and endurance, and device-specific instructions require verification on the target flash.
