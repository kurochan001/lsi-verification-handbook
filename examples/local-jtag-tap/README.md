# Verifying JTAG TAP, IDCODE, BYPASS, and boundary scan

[日本語](README.ja.md)

This example uses a small circuit to exercise IEEE 1149.1 TAP state transitions, the instruction register (IR), IDCODE, BYPASS, SAMPLE/PRELOAD, and EXTEST. On the rising edge of TCK, states, Capture, and Shift are updated; on the falling edge, IR, the output hold stage, and TDO are updated. LSB-first shifting of IR/DR, Update timing, and driving from the boundary scan register to pins are evaluated separately.

## TAP and data registers

```mermaid
flowchart LR
  accTitle: TAP states and IR/DR
  accDescr: TMS transitions through 16 states, and IR selects the IDCODE, BYPASS, and boundary scan registers.
  T["TCK and TMS"] --> F["16-state TAP FSM"]
  F --> I["IR shift-update"]
  F --> D["DR capture-shift-update"]
  I --> M{"IR"}
  M --> ID["IDCODE 32bit"]
  M --> BP["BYPASS 1bit"]
  M --> BS["Boundary scan 8-bit"]
  BS --> P["pin_out"]
  PI["pin_in"] --> BS
  D --> O["TDO"]
  ID --> O
  BP --> O
```

The figure shows the relationship between the instructions and data registers implemented in the teaching material. It does not reproduce all instructions and all bit lengths of the actual device.

## Specification

| Instruction | IR | DR | Behavior |
| --- | --- | --- | --- |
| IDCODE | 0001 | 32 bits | Default instruction after reset. Read IDCODE in LSB-first order. |
| BYPASS | 1111 | 1 bit | 1-bit delay |
| SAMPLE/PRELOAD | 0010 | 8 bits | Capture `pin_in` and preload to the output hold stage during Update |
| EXTEST | 0011 | 8 bits | Drive the output hold stage to `pin_out` and switch to the new value during Update |

- The TAP has 16 states and transitions via TMS. In Test-Logic-Reset, the IR returns to IDCODE.
- Capture-IR loads `0001`, and Shift-IR shifts 4 bits LSB-first. Update the instruction register on the falling edge of TCK in Update-IR.
- Capture-DR loads the IDCODE, BYPASS, or boundary scan register depending on the instruction. Shift-DR is LSB-first.
- On the falling edge of TCK in Update-DR, SAMPLE/PRELOAD and EXTEST copy the shifted value into a separate output holding stage. For modes other than EXTEST, `pin_in` is output as-is as the pin value for normal functionality.
- `trst_n` is an asynchronous reset. On each falling edge of TCK outside a shift state, drive TDO low.
- TDO is updated at the TCK falling edge, and the testbench compares the value before the rising edge.
- Setting parameter `EXT` (default 0) to 1 places signals for an external data register on top of `pin_in` and `pin_out`. [Debug example](../local-riscv-debug/README.md) is used. The two configurations in this example default to 0, and the behavior and port width remain unchanged.

## Output the PRELOAD value in EXTEST.

By separating the BSR for Capture/Shift from the output hold stage, the output does not change even if the next value is shifted during EXTEST. The instruction numbers are specific to the educational material. Unimplemented IR values select the 1-bit BYPASS.

```mermaid
sequenceDiagram
  accTitle: Output hold for PRELOAD and EXTEST.
  accDescr: Drive the value held by PRELOAD when EXTEST is selected, and maintain the output even if shifting occurs until the next DR update.
  participant H as JTAG host
  participant S as Capture/Shift phase
  participant U as Output hold phase/pins
  H->>S: Shift 0x3C <br/>SAMPLE/PRELOAD
  S->>U: Latch 0x3C on the falling edge of TCK in Update-DR
  Note over U: Output normal value
  H->>U: Select EXTEST on Update-IR falling edge
  Note over U: Drive 0x3C
  H->>S: Shift next 0xA5
  Note over U: The output maintains 0x3C
  S->>U: Update to 0xA5 on the falling edge of TCK in Update-DR
```

| Clock and state | Items to update | Impact on pin outputs |
| --- | --- | --- |
| Rising edge and Capture-DR | Captures input values into the selected DR | Maintains the EXTEST held value |
| Rising edge, Shift-IR/DR | Shift with LSB first | Maintain held value |
| Falling edge, Update-DR | Output hold stage of SAMPLE/EXTEST | Drive new held value during EXTEST |
| Falling edge, Update-IR | Latch IR | Switch to held values in EXTEST selection, otherwise to normal values |
| Falling edge, Shift-IR/DR | Present the TDO to be read next | Do not modify the output hold stage |

Referenced [AMD's IDCODE description](https://docs.amd.com/r/en-US/ug570-ultrascale-configuration/Device-Identification-IDCODE-Register) for IDCODE LSB=1, and [Intel's boundary scan documentation](https://cdrdv2-public.intel.com/820039/ug-ag-jtagbst-820038-820039.pdf) for the PRELOAD and update timing. The two ID values are fictitious test values and do not indicate JEDEC-registered product IDs.

## Independent expected results and testbench structure

Python maintains a 16-state transition table and IR/DR bit sequences as LSB-first lists, and computes Capture, Shift, and Update separately from the RTL. By comparing not only TDO but also internal state numbers and IR, errors in shift direction and Update position can be isolated.

| Configuration | IDCODE |
| --- | --- |
| `id12345679` | 0x12345679 |
| `iddeadbeef` | 0xDEADBEEF |

[Requirements catalog](requirements.json) lists 3 requirements and 16 targets. The fixed scenario includes reading the 32-bit IDCODE, BYPASS, Capture for SAMPLE, driving 8 bits for EXTEST, paths through Pause/Exit2 on both the DR and IR sides (on the IR side, returning from Exit2-IR to Shift-IR to send the remainder), continuous IR updates, and reset recovery.

## Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Inverting 1 bit of IDCODE | JTAG_TDO |
| 2 | Corrupting IR during Update-IR | JTAG_IR |
| 3 | Not driving pin_out during EXTEST Update | JTAG_BOUNDARY |
| 4 | Corrupting the transition from Exit2-DR back to Shift-DR | JTAG_STATE |

State numbers, IR, TDO, and pin outputs are compared separately, allowing mutation effects to be mapped to the corresponding checks. Negative-test observations do not count toward the 16 normal targets.

## Run the example

```sh
python3 examples/local-jtag-tap/run.py --out artifacts/jtag-tap
python3 examples/local-jtag-tap/run.py --profile nightly --out artifacts/jtag-nightly
python3 -m unittest discover -s examples/local-jtag-tap/tests -v
```

Smoke adds 8 random instruction/DR operations × 1 seed to the fixed scenario; nightly adds 20 × 3 seeds. With 7/9 items per configuration and 14/18 items overall in JUnit, self-tests comprise 10 items.

## Verification scope

On 2026-10-28, Python 3.14.7 and Icarus Verilog 14.0 development version, smoke/nightly for both configurations, 12 targets, 4 types of mutations, and 6 checks succeeded.

After review fixes on 2026-10-29, smoke/nightly for both configurations succeeded, and self-tests comprise 9 items. Added recurrence-prevention cases and figures, and cross-checked the executed source hash against the current file.

Filled in the test gaps found in the 2026-11-21 review. The previous fixed scenarios never passed through Pause-IR/Exit2-IR on the IR side, and target `pause/exit2` was covered only on the DR side. A path to pause and resume on the IR side was added, and targets were divided into `pause/dr`, `pause/ir`, and `pause/ir-resume` (from 14 targets to 16 targets). Changing the destination of the transition out of either Pause-IR or Exit2-IR in the working copy makes the smoke test fail with `JTAG_STATE`. The number of JUnit tests remains unchanged, with 10 self-tests.

This material covers the digital operation of the TAP and 8-bit boundary scanning, and is not a conformance proof for all IEEE 1149.1 instructions and all mandatory behaviors. Real JTAG TCK frequency, setup/hold times, TDO routing delay, BSDL, ATPG, scan chains, fault detection rate, and real chip DFT are out of scope.
