# Randomized verification of all four SPI modes

[日本語](README.ja.md)

Verify an 8-bit MSB-first SPI master by varying transmitted/received data, transfer intervals, start requests during busy, and resets during transfers. This example independently checks all four CPOL/CPHA modes and two clock-divider settings locally.

## Cross-check transmission and reception at the scheduled times specified in the specification.

Schedule MISO drives independently of the DUT's SCLK using the transfer start time, mode, and clock-divider setting.

```mermaid
flowchart TD
  accTitle: Cross-check transmission and reception at the scheduled times specified in the specification.
  accDescr: Schedule MISO drives independently of the DUT's SCLK using the transfer start time, mode, and clock-divider setting.
  P["Start time, CPOL, CPHA, prescaler"] --> T["Independent scheduled edge times"]
  T --> I["Drive MISO"] --> U["SPI DUT"]
  T --> C["Compare SCLK, CS, MOSI, and completion."]
  U --> C
  C --> D["Also cross-check received data"]
```

The stimulus timing is independent of the DUT clock, so a clock fault in the DUT cannot move the stimulus and hide itself. Evaluate each of the four modes and each of the two clock-divider settings separately.

## 1. Circuit specification

The `spi_master` uses one base clock, `clk`. It drives `SCLK`, active-low `CS`, and `MOSI`, and receives `MISO`. Mode and division ratio are fixed at build time.

| Mode | CPOL | CPHA | Leading edge | Trailing edge |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0 | Sample on rising edge | Output next bit on falling edge |
| 1 | 0 | 1 | Output bit on rising edge | Sample on falling edge |
| 2 | 1 | 0 | Sample on falling edge | Output next bit on rising edge |
| 3 | 1 | 1 | Output bit on falling edge | Sample on rising edge |

This mapping refers to [Microchip SPI Transfer Modes](https://onlinedocs.microchip.com/oxy/GUID-A299F4E7-F38C-4DF5-96C0-A87B9F519156-en-US-4/GUID-8A5B8750-B99E-4176-834E-E44E98F4A098.html). The following start and completion timings are specifications unique to this course material.

- On a rising clock edge while `busy=0`, accept a one-cycle `start` pulse and latch `tx_data`. Simultaneously set `CS=0` and `busy=1`, and preload the most significant bit to MOSI. Even with CPHA=1, early preloading is permitted.
- `HALF_DIV` is the SCLK half-period in base-clock cycles and can be either 2 or 4. The first edge occurs `HALF_DIV` base-clock cycles after acceptance. There are 16 edges in total.
- Keep CS asserted for another half-period after the final edge. `17×HALF_DIV` base-clock cycles after acceptance, `CS=1`, `busy=0`, and `done=1` hold, and the received data is final. `done` has a width of one clock.
- Ignore `start` within `busy=1` and do not leave it in the queue. MOSI holds its last value even during idle. The idle value of SCLK is CPOL.
- The synchronous active-low reset aborts the transfer and restores CS=1, SCLK=CPOL, MOSI=0, receive data=0, and busy=done=0. Do not notify completion of the aborted transfer.

## 2. Independent serial stimulus and cross-checking

Python generates transmit/receive bytes and operation sequences. The testbench drives MISO at **Scheduled time calculated from the start time and the specified clock divider and phase**. The simulated slave does not wait for SCLK from the DUT. Compare SCLK, CS, busy, done, and MOSI on every base clock so the stimulus cannot follow an incorrectly slow or fast SCLK from the DUT. It verifies every clock cycle that MOSI holds its previous value during idle. Transmitted bits are collected separately at the scheduled sample times, and received data is verified for its held value before completion and its value at completion.

The fixed scenario consists of 7 completed transfers plus 1 abortion. Exercise zero, all ones, alternating bits, LSB-only, and MSB-only patterns in both directions. Issue start with different data while busy, then check the idle state after an abort and recovery on the next transfer. Abortion occurs at a fixed position after the 5th edge. Additional random operations vary transmitted and received bytes, the presence or absence of start during busy, and the wait between transfers from 0 to 3, selecting reset during transfer with a probability of approximately 1/10. Add a normal transfer at the end and verify recovery after interruption.

[Requirements catalog](requirements.json) lists 4 requirements and 16 targets. For each configuration, independently check the 10 representative bidirectional data goals, full-duplex transfers, 16 clock edges, idle behavior, ignored requests while busy, reset during a transfer, and recovery. Observations in one mode do not fill gaps in another mode.

## 3. Detection of intentional misimplementation

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Invert the LSB of the transmitted data | SPI_MOSI |
| 2 | Invert the LSB of the received data at completion | SPI_RX |
| 3 | Deassert CS at the first edge | SPI_CS |
| 4 | Shorten the half period by one clock | SPI_CLOCK |
| 5 | Sample MISO on the opposite edge of each bit | SPI_RX |

The testbench holds only until the edge that samples each bit of MISO, then outputs the inverted value. A master reading on the opposite edge receives incorrect data in all modes.

To pass mutation detection, the expected label and a non-zero exit code are required. Distinguish from normal circuit verification; do not include observations of the mutation case in the normal 16 targets.

## 4. Run the example

Follow [Common preparation and evidence description](../local-common/README.md) and run the commands from the repository root.

```sh
python3 examples/local-spi/run.py --out artifacts/spi-smoke
python3 examples/local-spi/run.py --configuration mode3-div4 --seed 42 --iterations 100 --out artifacts/spi-mode3
python3 examples/local-spi/run.py --profile nightly --out artifacts/spi-nightly
python3 -m unittest discover -s examples/local-spi/tests -v
```

The eight configurations, named `mode0-div2` through `mode3-div4`, cover modes 0, 1, 2, and 3 with both divider settings, 2 and 4. Smoke runs 32 random operations plus a final normal transfer per configuration; nightly runs 256 operations plus a final transfer with 3 seeds. Normal-case JUnit counts are **8 items** per configuration for smoke and **10 items** for nightly, totaling **64/80 items** across all 8 configurations (1 fixed + 1 random / 3 + 5 mutations + 1 pass/fail judgment). `checks` counts completed operation checks. Each operation may span multiple base-clock cycles.

```sh
python3 examples/local-spi/run.py --configuration mode0-div2 --demo-bug 4 --out artifacts/spi-intentional-failure
```

This command gives even the unmodified circuit the wrong clock period. The expected result is a `SPI_CLOCK` failure with exit code 1.

## 5. Scope and execution confirmation

On 2026-10-27, local confirmation was performed for all 8 configurations of smoke/nightly (16 targets each), 4 types of mutations each, and 4 self-tests using the Icarus Verilog 14.0 development version and Python 3.14.7.

The example implements single-slave, 8-bit transfers. It excludes multibyte transfers with CS held, multiple slaves, LSB-first transfers, mode or divider changes during a transfer, and an APB connection. It is an educational tool for comparison at specified digital timing and does not guarantee real-device setup/hold times, wiring delays, noise, frequency limits, or standard compliance.
