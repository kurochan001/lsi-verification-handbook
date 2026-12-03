# Randomized verification of a UART

[日本語](README.ja.md)

This example checks an 8-bit UART's transmit and receive behavior using the serial waveform and independent expected values. Using Python and Icarus Verilog, it executes a total of six configurations: 8N1, 8E1, and 8O1, with 8 or 16 clocks per bit. In addition to normal transfers, it handles parity errors, framing errors, false start bits, and resets during transfer.

## 1. Specification of the explanatory circuit

- The frame consists of a start bit of 0, 8 data bits (LSB first), optional parity, and a stop bit, in that order. Idle is high. `PARITY=0/1/2` is no parity, even, or odd.
- `DIVISOR=8/16` specifies the number of clocks per bit. The baud rate is `clk_frequency / DIVISOR`. The test clock period is 10 ns, a setting for execution in a short time.
- If `tx_ready=1`, transmission starts on the rising edge of the clock when `tx_start=1`. `tx_start` is a one-clock start pulse. Start pulses during transmission are ignored and not stored in the queue.
- The receive input passes through a two-stage FF, checks near the center of the start bit, and samples each bit once. A majority-vote scheme is not implemented.
- `rx_valid` is output for one clock at receive completion. Frames with errors are reported with their data. `parity_error` and `framing_error` accompany the corresponding valid pulse. With no parity, `parity_error=0`.
- If the stop bit is low, it is a framing error. After reception, it waits until the input goes high. `rst_n` is an active-low synchronous reset that discards frames in the middle of transmission or reception.

The basic details of frame format and errors refer to Microchip's [Frame Formats](https://onlinedocs.microchip.com/oxy/GUID-173AD72D-41FE-4760-A93C-7078A02BD908-en-US-7.1.1/GUID-585072A2-2328-4EDD-B24F-E2E7672632B5.html) and [Receiver Error Flags](https://onlinedocs.microchip.com/oxy/GUID-173AD72D-41FE-4760-A93C-7078A02BD908-en-US-7.1.1/GUID-7B4385C0-7B06-44CC-B8BC-07E8CDDB8721.html). The timing of start pulses, error notifications, resets, etc., follows specifications unique to this textbook and does not reproduce a specific product's UART.

## 2. Verification Configuration

```mermaid
flowchart LR
  accTitle: Independent verification of UART transmit and receive
  accDescr: Generate fixed cases and seed-based inputs in Python, compare waveforms for transmission using expected frames, cross-check reception using a separate serial generator and a completion monitor.
  P["Python: fixed cases and seed-based inputs"] --> T["TX start and additional pulses during busy"]
  P --> R["RX waveform generation: data, phase, and errors"]
  T --> D["UART DUT"]
  R --> D
  D --> TX["TX: compare each bit across all clocks"]
  D --> RX["RX: cross-check data, valid pulse, and errors"]
  TX --> G["Determination of planned completion count, requirement targets, and mutation detection"]
  RX --> G
```

Transmit and receive data are generated separately. In a simple TX→RX loopback, the same errors in transmit and receive may cancel each other out. Compare the TX output with independently generated expected frames at each clock, verifying bit length, data order, parity, stop bits, and completion. For the RX, against serial input generated with a different time base, use a completion monitor to verify data, error flags, one-clock valid pulses, extra receptions, and incomplete receptions.

## 3. Fixed cases and randomization

For fixed cases, always execute `00/FF/55/01/80`, simultaneous transmit and receive, start pulse during transmission, low stop bits, short false start, reset during transfer, and recovery. After an invalid low stop bit, hold the line low for two more bit periods. Verify that the receiver waits for the line to return high before it will recognize another start bit. When parity is enabled, execute parity inversion and the simultaneous occurrence of parity inversion and low stop bits. In the final two operations, each data and parity bit has its correct value only during the middle half of the bit period (25–75%). The first and last quarters carry the opposite value. Provided once each for the two start phases.

For random cases, select from: transmit/receive data, normal/error/fake-start/reset operations, presence or absence of additional pulses during transmission, wait times of 0 to 2 bits, two receive start phases, and whether to use the waveform where only the central half is valid. Receive start occurs 1 ns or 7 ns after the clock falling edge. The bit period for transmit and receive is the same, with no frequency error applied. Since harness wait times are included between operations, continuous frames with the minimum interval are not treated as verified.

Smoke uses 1 seed × 32 operations; nightly uses 3 consecutive seeds × 128 operations. Add a normal transfer at the end of each seed, and verify recovery even if the last operation is a reset. `--frames` is the number of random operations. Some of these operations do not complete a frame. The fixed case is 11 operations without parity and 13 operations with valid.

## 4. Requirements, coverage, and mutations

[Requirements catalog](requirements.json) defines 9 requirements. With parity disabled, record why the parity requirement is excluded and check eight requirements and 22 targets. With parity enabled, check nine requirements and 24 targets per configuration. Targets include representative data, transmission/reception, simultaneous operation, ignoring start during busy, errors, false start, reset/recovery, idle, start phase, and waveforms where only the middle half is valid. The coverage claim does not extend to all 256 data values or to the full Cartesian product of the conditions.

Coverage is aggregated from testbench observations. Only increment when the entire normal case succeeds; do not increment based on observations from mutation cases or failed cases that were only partially executed. This is not an example of a SystemVerilog covergroup or SVA.

The mutations are the following intentional defects. Only treat as detected if it fails with the expected violation label.

| ID | Defects | Expected violations |
|---|---|---|
| 1 | LSB inversion of transmitted data | `UART_TX_DATA` |
| 2 | LSB inversion of received data | `UART_RX_DATA` |
| 3 | Suppression of framing error notification | `UART_RX_FRAMING` |
| 4 | Suppression of parity error notification | `UART_RX_PARITY` |

Mutation 4 is not run in the configuration without parity. Build failures, timeouts, and unrelated abnormal exits are not counted as detection successes.

## 5. Local execution

Python 3 and `iverilog`/`vvp` are required. Run from the repository root.

```sh
python3 examples/local-uart/run.py --divisor 8 --parity 0
python3 examples/local-uart/run.py --divisor 16 --parity 2 --profile nightly --seed 73
python3 -m unittest discover -s examples/local-uart/tests -v
```

Reproduction uses the configuration, seed, operands, and source version of `manifest.json`. Specify an uncreated directory for `--out`. The default timeout is 10 seconds per tool invocation.

```sh
# Example of introducing defects into normal cases to verify regression failures (exit code 1 is the expected value)
python3 examples/local-uart/run.py --parity 1 --demo-bug 4
```

The success of "expected mutation detected" in a normal regression is separate from this failure demo. `--demo-bug 4` can only be applied when parity is enabled; specifying it in a configuration without parity results in an argument error.

## 6. Counts and evidence to retain

Execute one configuration each with `--divisor` and `--parity` across the six configurations of two divisor values and three parity types. The seed can be changed with `--seed`.

smoke outputs 40 JUnit tests in total: 6 each for the no-parity configurations and 7 each for the parity-enabled configurations. nightly consists of 8 or 9 tests each, totaling 52 tests. Each count includes one pass/fail determination for requirements and coverage, and mutation detection; the runner's self-tests (13 tests) are separate.

Save all inputs, seed, configuration, source hash, tool version, build results, per-case logs, waveforms, and determinations, the requirements catalog, coverage and exclusion reasons, and JUnit to the output destination (default is `artifacts/uart-local-timestamp/`). Cross-check the `METRICS` transmission/reception completion count, reset count, and false start count against the planned inputs, and treat omissions or mismatches as errors. `clocks` is the actual simulation clock count.

## 7. Scope and execution confirmation

This example is a finite simulation of explanatory RTL. FIFO, overrun, BREAK, 5–9-bit switching, 2 stop bits, RTS/CTS, integration with APB registers and interrupts, frequency deviation limits, jitter/noise tolerance, CDC structural analysis, metastability analog behavior, and product UART standard compliance are out of scope. Two synchronizer flip-flops and tests with shifted clock phases alone do not prove CDC safety.

Locally confirmed 6 configurations of smoke, 13 runner self-tests, and 3 seeds × 1000 random operations per configuration.

On 2026-10-26, smoke for 6 configurations also succeeded in the Icarus Verilog 11.0 environment; saved evidence showed 21/21 or 22/22 targets, 3 or 4 types of mutations, completion of all 5/6 planned cases, and verified transmission/reception completion counts.

In the overall review on 2026-10-30, the target for simultaneous occurrence of parity errors and low stop bits was added. The plan at that time targeted 23 with parity enabled, which is distinct from the 22 targets mentioned above.

On 2026-11-21, it filled in test gaps found during review. The previous receive waveforms held each bit constant for its entire period, so a receiver sampling anywhere in the bit would pass. Added fixed and random cases where each data and parity bit has the correct waveform only in the center half, and added target `phase/center-window` (22 targets without parity, 24 targets with parity enabled). The correct circuit samples at a position of half a bit plus 0.4 to 0.8 clocks from the start of the bit. In a working RTL copy, shortening the wait for the first data bit by three clocks moved sampling to 18–23% of the bit interval at divider 8. The old tests missed it even in nightly. After the change, the directed cases detect it with `UART_RX_DATA`.

What is being verified is only that it falls within the center half. A deviation that shortens the wait by 1 to 2 clocks (at the 30–48% position of the bit with a division ratio of 8) falls within the center half, so it also passes this test. The frequency difference between transmission and reception, jitter, and susceptibility to noise due to the lack of a majority-voting scheme remain unverified. The number of JUnit tests (40 smoke tests and 52 nightly tests across 6 configurations) and the number of self-tests (13 tests) remain unchanged. With the Icarus Verilog 14.0 development version, the smoke and nightly tests for the 6 configurations passed. Not executed in kirimasim.

The connection to the APB register and interrupt is handled in a separate [Integration verification example](../local-apb-uart/README.md). Record separately from the scope of the unit test verification.
