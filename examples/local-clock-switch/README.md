# Glitch-free clock switching and DVFS clock division

[日本語](README.ja.md)

This glitch-free clock switch uses `sel` to choose which of two continuously running clocks drives the engine: `clk_a` with an 8 ns period or `clk_b` with a 12 ns period. The output freezes during handover, and the divider ratio (a DVFS-style setting) updates only in a safe window. An exact Python model checks the number of engine clock edges cycle by cycle. Separate diagnostic labels identify an edge that leaks into the freeze window and a divider setting applied too soon.

## Circuit contract

```mermaid
flowchart LR
  accTitle: Clock switch and divider
  accDescr: Accept sel requests only while idle. Freeze when the old clock's high phase ends, then release when both clock samples are low and pass the new clock. Apply a new division ratio only after idle persists through the safe window.
  A["clk_a 8ns"] --> G["Gate and divide"]
  B["clk_b 12ns"] --> G
  S["sel"] --> F["Switch FSM"]
  I["idle"] --> F
  F -->|Run or freeze| G
  D["div+1 (1..8)"] --> W["Wait for safe window"]
  W -->|Idle for two engine cycles| G
  G --> E["engine_clk"]
```

| Condition | Required behavior |
| --- | --- |
| Switch request | Accept only when `idle=1`. While `idle=0`, hold the request pending and assert `busy_hold` |
| Freeze | Assert `switching=1` starting with the cycle when the old clock's high phase ends. `engine_clk` remains low from entry into the freeze window through the following row |
| Release freeze | When both sampled clocks are low, switch `sel_q` to the new source and let it run |
| Division ratio | Hold `div+1` in `div_pend`. Update `ratio` only in a window where `idle=1` holds for two engine cycles. Hold phase at zero while waiting, and issue one edge starting with the cycle when the wait ends |
| Startup | After reset release, pass the source requested by `sel` at the `BOOT` division ratio |

Reset clears state and restores `ratio` and `div_pend` to `BOOT`. `engine_clk` is registered, so the modeled gate delay is one grid step (4 ns).

## Clock switch and freeze states

```mermaid
stateDiagram-v2
  ClockA --> Pending: sel=b while busy
  ClockA --> Frozen: sel=b when the old clock's high phase ends
  Pending --> Frozen: Idle when the old high phase ends
  Frozen --> ClockB: Both samples low
  ClockB --> Frozen: sel=a when the old clock's high phase ends
  Frozen --> ClockA: Both samples low
```

`switching` is asserted only during the freeze window. The registered output can show the previous value for one cycle immediately after the window. On every row, the testbench checks that no output remains on the row following switching=1. An output that stays high across the source change indicates a handover without a freeze and is also flagged as a glitch.

## Independent expected results and testbench structure

The Python Plan models state transitions one for one on a 4 ns grid, with a period of two grid steps for clock a and three for clock b. From the sel/div/idle history it calculates the exact engine edge count for every row, including the testbench's one-edge detection delay at posedge, and compares the `ecount` column. The model independently implements the rules for division, freezing, and pending requests so that expected values are derived independently of the RTL.

| Configuration | Startup division ratio |
| --- | --- |
| `boot1` | `BOOT=1` (operate at divide-by-one after reset) |
| `boot4` | `BOOT=4` (start at divide-by-four, then request divide-by-two after reset recovery and check that it takes effect in the safe window) |

[Requirements catalog](requirements.json) has five requirements and 11 goals. Functional cases in both configurations cover both switch directions, the freeze window, absence of edges, increases and decreases in division, maximum ratio, safe-window updates, busy hold, recovery, and recovery after reset.

## Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Change `sel_q` immediately without freezing, cutting off a high pulse or connecting mid-pulse | CLK_GLITCH |
| 2 | Unfreeze one sample early whenever either clock is low | CLK_SEL |
| 3 | Apply the ratio whenever idle=1 without waiting for the safe window | CLK_DIV |
| 4 | Accept a switch request even when idle=0 | CLK_SEL |

Check glitch invariants first, then divider columns (ratio, phase, idle_run, div_pend), then engine columns (engine, switching, busy_hold, ecount, sel_q). Mutant 1 always reports CLK_GLITCH on the first row where output persists across a source change. Mutants 2 and 4 report CLK_SEL because `switching` or `busy_hold` diverges before the engine output, giving deterministic labels.

## Run the example

```sh
python3 examples/local-clock-switch/run.py --out artifacts/clock-switch
python3 examples/local-clock-switch/run.py --profile nightly --out artifacts/clock-switch-nightly
python3 -m unittest discover -s examples/local-clock-switch/tests -v
```

In addition to directed scenarios, smoke runs 200 operations with one seed and nightly runs 1,000 operations for each of three seeds. Each configuration has six smoke or eight nightly cases. The JUnit totals include all 12 or 16 regression cases plus two per-configuration coverage verdicts.

## Verification scope

On 2026-11-22, both configurations passed smoke (12 regression cases, 14 JUnit cases, 11/11 goals, 8/8 mutants detected) and nightly (16 regression cases, 18 JUnit cases) with Python 3.14.7 and Icarus Verilog 14.0 development. All eight self-tests passed.

This model covers the digital clock-switching contract. Physical clock-gating cells, PLLs, and DVFS protocols need separate verification. The bit-level input clocks have integer periods on a 4 ns grid. Asynchronous phase relationships, metastability, physical glitches due to gate-delay differences, changes in analog voltage, phase-adjusted switching, and spread-spectrum modulation are outside scope.
