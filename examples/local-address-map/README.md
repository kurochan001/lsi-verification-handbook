# Address decoding, aliases, byte strobes, and IRQ aggregation

[日本語](README.ja.md)

A small bus with RAM, timer, and GPIO; a teaching material for confirming address decoding, handling of unassigned accesses, alias addresses, byte strobes, interrupt aggregation, and W1C. It separately determines that side effects are not left when the bus returns an error and that IRQ bit mappings do not swap.

## Address map

```mermaid
flowchart LR
  accTitle: Address map and IRQ aggregation
  accDescr: Decodes 12-bit addresses to RAM, timer, and GPIO, and aggregates two IRQs.
  B["psel and pwrite<br/>paddr, pwdata, and pstrb"] --> D["Decoding"]
  D --> R["RAM<br/>0x000-0x0FF"]
  D --> T["Timer<br/>0x100-0x10F"]
  D --> G["GPIO<br/>0x200-0x20F"]
  D --> A["RAM alias<br/>0x400-0x4FF"]
  D --> E["Unassigned <br/>pslverr"]
  T --> I["IRQ[0]"]
  G --> I2["IRQ[1]"]
  I --> O["irq"]
  I2 --> O
```

The figure shows the decoding range for the textbook. It does not reproduce the bus width, wait states, or address translation of a real SoC.

## Specification

| Scope | Description | Main registers |
| --- | --- | --- |
| 0x000–0x0FF | RAM: 64 words | Byte strobe support |
| 0x100–0x10F | Timer | CTRL(0x100), COUNT(0x104), MATCH(0x108), IRQ(0x10C) |
| 0x200–0x20F | GPIO | OUT(0x200), IN(0x204), EDGE(0x208), IRQ(0x20C) |
| 0x400–0x4FF | Alias for RAM (depending on configuration) | RAM with `ALIAS=1`, errors with `ALIAS=0` |
| Others | Unassigned | `pslverr=1`, no side effects |

- `pready` is always 1. This tutorial has no wait states.
- Unaligned accesses, unmapped addresses, partial strobes to control registers, and writes to read-only registers are errors.
- The RAM updates only the byte lanes whose corresponding bits in `pstrb` are set.
- The timer counts with `CTRL[0]`, and when `COUNT` matches `MATCH` and `CTRL[1]=1`, it asserts IRQ[0]. IRQ[0] is W1C.
- GPIO asserts IRQ[1] on a rising edge of any bit enabled in `EDGE`. IRQ[1] is W1C.
- If a new event and W1C occur in the same cycle, the logic clears the pending bit and then sets it for the new event, preserving the event.
- `irq` is a 2-bit field of `{gpio_irq, timer_irq}`.

## Conflict between write side effects and IRQs

An error response stops bus writes. However, timer increments and GPIO rising-edge detection continue, so IRQs may change autonomously during an error.

```mermaid
flowchart TD
  accTitle: Two update paths: bus write and autonomous event
  accDescr: Even if an invalid bus write is blocked, the timer and GPIO continue to operate. New events take priority over W1C.
  B["Bus write"] --> V{"Are address, alignment, and strobe valid?"}
  V -->|Yes| W["Update the addressed register or RAM<br/>Use W1C for an IRQ"]
  V -->|No| E["pslverr=1<br/>No bus write"]
  T["Timer match, GPIO rising edge"] --> I["Set the corresponding IRQ"]
  W --> P["If there is a conflict with the event, <br/> set takes priority"]
  I --> P
```

| Value of the target IRQ bit before update | Valid W1C | New event | Value after update |
| --- | --- | --- | --- |
| 1 | None | None | Maintain 1 |
| 1 | Present | None | Clear to 0 |
| 0 | None | Present | Set to 1 |
| 1 | Present | Present | Maintain 1 and leave the new event |

In the RAM example, writing `0x55667788` to `0x11223344` with `pstrb=0101` equivalent to WSTRB results in `0x11663388`. Zero strobe does not modify the RAM. When aliases are enabled, 0x000 and 0x400, and 0x0FC and 0x4FC are the same word respectively.

The timer COUNT wraps around at 16 bits, and MATCH compares using the lower 16 bits of the stored 32-bit value. GPIO OUT, IN, and EDGE detection use the lower 4 bits. After an error, all 64 words of RAM are read back at the end to prevent missing checks of the final write.

## Independent expected results and testbench structure

Python maintains the states of RAM, timers, GPIOs, and IRQs, and computes decode results and per-cycle read values separately from the RTL. Fixed scenarios include byte writes to RAM, alias accesses, timer expiry, GPIO rising edges, two simultaneous IRQs, W1C, and zero writes to the IRQ register with causes both set and clear. They also check rejection of partial strobes, absence of side effects on unmapped writes, errors at undefined timer/GPIO offsets (0x110 and 0x210) and high addresses (0x900 and 0xA00), and reset recovery. Unassigned addresses such as 0x1FC, 0x2FC, 0x500, 0x800, and 0xFFC are also added to the random operation addresses.

| Configuration | Handling of 0x400–0x4FF |
| --- | --- |
| `alias` | Read/write as RAM aliases |
| `strict` | Error as unassigned |

[Requirements catalog](requirements.json) has four requirements and 14 goals. GPIO outputs are compared with pin values every cycle, not relying solely on subsequent register reads.

## Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Does not return an error for unassigned accesses | MAP_DECODE |
| 2 | Ignore byte strobes during RAM writes | MAP_DATA |
| 3 | Swap the two bits of the IRQ | MAP_IRQ |
| 4 | An unassigned write that results in an error modifies the RAM | MAP_DATA |

Mutations 2 and 4 are detected by subsequent RAM reads Negative test observations do not add to the 14 normal targets

## Run the example

```sh
python3 examples/local-address-map/run.py --out artifacts/address-map
python3 examples/local-address-map/run.py --profile nightly --out artifacts/address-nightly
python3 -m unittest discover -s examples/local-address-map/tests -v
```

In addition to directed scenarios, smoke runs 200 operations with one seed and nightly runs 1,000 operations for each of three seeds. With 7/9 cases per configuration and 14/18 cases overall in JUnit, the self-test consists of 8 cases

## Verification scope

On 2026-10-28, with Python 3.14.7 and Icarus Verilog 14.0 development version, smoke/nightly for both configurations, 13 targets, 4 types of mutations, and 6 confirmed cases succeeded

After review fixes on 2026-10-29, smoke/nightly for both configurations succeeded, and the self-test consists of 8 cases Added recurrence-prevention cases and figures, and cross-checked the executed source hash against the current file.

Gaps in tests identified during a review of the entire repository on 2026-11-21 were filled. The directed scenarios did not write zero to the IRQ register, so a fault that toggled interrupt sources on a zero write passed smoke. Added the procedure of writing 0 and reading back in both the asserted and deasserted cause states, and added the target `irq/zero-write-hold`, bringing the total to 14 targets. Injecting this error into the copy of the RTL causes both configuration fixed scenarios to fail at `MAP_DATA`. The number of JUnit and self-test cases remains unchanged.

This material uses a simple zero-wait bus similar to APB; it does not cover wait/error responses and protection of actual APB, AHB/AXI, MMU, address translation, actual timer accuracy, GPIO electrical characteristics, or interrupt controller priority. Aliases are used to create configuration differences in the material and do not mean that the addresses should be permitted in a product.
