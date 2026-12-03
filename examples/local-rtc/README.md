# RTC, alarms, slew correction, and capture

[日本語](README.ja.md)

This RTC-style counter includes a seconds counter, a W1C alarm interrupt, slew adjustment of the rate, and asynchronous capture through a two-flop synchronizer. The test compares the seconds and subcounter pins every cycle and uses distinct labels for time, alarm, and adjustment failures.

## Circuit contract

```mermaid
flowchart LR
  accTitle: RTC with alarm, slew adjustment, and capture
  accDescr: While en is asserted, the subcounter wraps every DIV cycles and advances the seconds counter. During slew adjustment the seconds increment is 1+ADJ, clamped to a minimum of zero.
  EN["CTRL bit0 en"] --> PS["Subcounter (0..DIV-1)"]
  PS -->|Wrap| SEC["Seconds counter (16 bits)"]
  ADJ["CTRL[6:4] ADJ(signed)<br/>CTRL bit1 slew"] --> SEC
  SEC --> PINS["sec_pin / sub_pin"]
  SEC --> AM["Alarm comparison<br/>Use seconds before the wrap update"]
  AM --> IRQ["irq(W1C)"]
  CAP["cap (asynchronous)"] --> FF["Two-flop synchronizer → latch"] --> CAPR["CAP read"]
  SET["CTRL bit2 set"] -->|SETSEC write| SEC
```

| Condition | Required behavior |
| --- | --- |
| `en` | The subcounter advances through `0..DIV-1`. The seconds counter advances by `inc` **at the end** of the wrap cycle |
| Slew | While `slew_mode` is active, use `inc = clamp(1+ADJ, 0, 4)`. **Time never moves backward**. For ADJ≤−1 the seconds counter stops, but the subcounter retains its phase |
| Direct time setting | While `set=1` is active the seconds counter stops advancing. Writing SETSEC loads the seconds value and clears the subcounter. Ignore SETSEC writes when `set=0` |
| Alarm | At wrap, if `alarm != 0` and the alarm matches the **low eight bits of the seconds counter before the update**, set `irq`. Readback returns `{irq, alarm[7:1]}` |
| W1C | When `irq` is set, writing one to bit 1 of ALARM clears it. **A new match in the same cycle takes priority**, so the bit remains set |
| Capture | Synchronize `cap` through two flip-flops. Latch `{seconds[7:0], subcounter}` on the edge two cycles after the first stage samples the input. Read the seconds in R3 and observe the subcounter at the `capture_sub` pin. Reads and SETSEC do not change the captured value |
| Reset | Clear all counters, registers, and flags |

## Seconds increment and interrupt state

```mermaid
stateDiagram-v2
  Counting --> Rollover: en asserted with sub==DIV-1
  Rollover --> Counting: Add inc to seconds and clear the subcounter (hold seconds in set mode)
  IrqPending --> Armed: Clear with W1C
  Armed --> IrqPending: Pre-update seconds match the alarm
  IrqPending --> IrqPending: New alarm match in the W1C cycle overrides the clear
```

Time checks run in the order `irq`, subcounter pin, seconds pin, then read data. A seconds mismatch on a slew row reports `RTC_ADJ`, and any other seconds mismatch reports `RTC_TIME`. The input row alone determines this label.

## Independent expected results and testbench structure

Python independently maintains the subcounter, seconds, CTRL, ALARM, capture latch, two synchronizer stages, and `irq`. Every cycle it computes `sec_pin`, `sub_pin`, `irq`, and the read value independently of the RTL. Directed scenarios cover normal wrap, direct time load and hold, capture, alarm match and W1C, faster counting with ADJ=+2/+3, a monotonic stop with ADJ=−1/−2, a new match coincident with W1C, and reset recovery.

| Configuration | DIV (cycles per second) |
| --- | --- |
| `div4` | 4 |
| `div9` | 9 |

[Requirements catalog](requirements.json) has five requirements and 14 goals. Checking the seconds and subcounter pins every cycle catches a missed wrap or backward step without waiting for a register read.

## Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | A subcounter wrap fails to carry into the seconds counter | RTC_TIME |
| 2 | The alarm compares against the updated seconds value, moving the event one second early or late | RTC_IRQ |
| 3 | Slew adjustment allows time to move backward | RTC_ADJ |
| 4 | W1C overrides a new alarm match in the same cycle | RTC_IRQ |

Mutant 3 produces a seconds pin mismatch during `slew_mode`, so it reports `RTC_ADJ`. Other seconds mismatches report `RTC_TIME`, giving deterministic classification.

## Run the example

```sh
python3 examples/local-rtc/run.py --out artifacts/local-rtc-smoke
python3 examples/local-rtc/run.py --profile nightly --out artifacts/local-rtc-nightly
python3 -m unittest discover -s examples/local-rtc/tests -v
```

In addition to directed scenarios, smoke runs 200 operations with one seed and nightly runs 1,000 operations for each of three seeds. Each configuration has six smoke or eight nightly cases. The JUnit totals include all 12 or 16 regression cases plus two per-configuration coverage verdicts.

## Verification scope

On 2026-11-23, both configurations passed smoke (12 regression cases, 14 JUnit cases, 14/14 goals, 4/4 mutants detected per configuration) and nightly (16 regression cases, 18 JUnit cases) with Python 3.14.7 and Icarus Verilog 14.0 development. All 10 self-tests also passed. Each run records verdicts and counts in `summary.json` and per-configuration coverage goals in `coverage.json`.

The exercise models a teaching RTC. The scope excludes carries into minutes and hours, calendars and leap years, behavior near a full 16-bit seconds rollover, multi-bit IRQ masks and status, long-duration operation at a physical 32 kHz, and slew ramp limits on changes per second. The alarm compares only the low eight bits of the seconds count.
