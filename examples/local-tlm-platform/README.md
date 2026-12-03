# Running the same C driver on a TLM-2.0 virtual platform and RTL

[日本語](README.ja.md)

Run the same C driver on both the virtual platform built with SystemC TLM-2.0 and the surrounding RTL (Verilator). Compare the register-access sequences, interrupts, and final memory from the two implementations with each other and with the independently written contract model. Thereby, create a conflict invisible to TLM on the RTL side and demonstrate an error found only there.

**Transcribed**: A loosely timed configuration using TLM-2.0's blocking transfer (`b_transport`) and generic payload. Use only the TLM-2.0 headers included in the fixed version of SystemC 2.3.4. Do not use an instruction set simulator for the CPU; the host thread calls the C driver directly. Quantum keepers, DMI, non-blocking transfers, and approximately timed phases are not used. Commercial virtual platform tools are not used.

[C driver example](../local-c-driver/README.md) directly connects the C driver and RTL. [VCI and SoCLib examples](../local-vci-soclib/README.md) verifies the SystemC cycle-accurate model. This example verifies whether the same software produces the same results on both the "fast but coarse-grained in time model" and the "slow but accurate RTL" in between.

## Configuration

```mermaid
flowchart LR
  accTitle: Configuration for running the same C driver on two platforms
  accDescr: Both the TLM host and the RTL harness call the C driver. Compare their traces with each other and compare each trace with the contract model.
  D["C driver (c/app.c)"] --> T["TLM: host → router → memory/timer"]
  D --> H["RTL: harness → APB → periph_sys"]
  T --> LT["Access, interrupt, and memory recording"]
  H --> LR["Access, interrupt, and memory recording + cycle observation"]
  M["Contract model (model.py)"] --> C["Matching"]
  LT --> C
  LR --> C
```

| Part | TLM side (`tlm/platform.cpp`) | RTL side (`rtl/`, `tb/rtl_harness.cpp`) |
| --- | --- | --- |
| Bus | `b_transport` routed by transaction address Add a one-cycle delay per access, and the host waits for it. | APB-format transfer. One edge for ready, wait while `pready` is low, one edge for access. |
| Memory | An array of 64 words. | `periph_sram.sv` (64 words, zero on reset). |
| Timer | A thread that waits for the expiration time. COUNT is calculated from the time until the next expiration. | `irq_timer.sv` (counter, pending, overrun, EXPIRED) |
| Interrupts | The driver reads the timer's `level()` | The driver reads the output of `irq` |
| Wait | None | With `WAIT` parameter, 0 or 2 cycles per access |

## Peripheral specifications

The memory occupies `0x0000` through `0x00ff` (64 words), and the timer occupies `0x1000` through `0x101f`. An address outside those regions or an address with incorrect alignment returns an error.

| Address | Name | Description |
| --- | --- | --- |
| `0x1000` | LOAD | Reload value (16-bit). The interval until expiration is LOAD + 1 clock cycles |
| `0x1004` | CTRL | Bit 0 is valid, bit 1 is interrupt enable When transitioning from invalid to valid, reload the counter and set EXPIRED to 0 |
| `0x1008` | STATUS | Bit 0 is pending, bit 1 is overrun Only the bits written with 1 are cleared If the next expiration occurs while pending is set, it is an overrun |
| `0x100c` | COUNT | Number of clock cycles until the next expiration (read-only) |
| `0x1010` | EXPIRED | Number of expirations since enable (8-bit, read-only) |

The interrupt line is pending and enabled. **When a write that clears pending and an expiration coincide on the same edge, prioritize the expiration and retain pending**. Prioritizing the clear side causes the expiration to be lost.

## Driver

`c/app.c` operates in the following order. The code is the same on both platforms.

1. Write a table to the first 16 words of memory.
2. Read five vacant address locations (distant address, one word past memory, one word past the timer's last register, one word past the timer range, and an address not aligned to the boundary), and write an error indicator to memory.
3. Run for 40 clock cycles with a short period (LOAD=5) without enabling interrupts. Verify that the line does not go high, stop the timer, then verify reading STATUS and clearing it bit by bit. Since it is read after stopping, the value does not depend on time.
4. Run a long-period timer with interrupts enabled, and process interrupts for the specified number of times. For each processing step, read STATUS and EXPIRED, clear pending, read the table, calculate the cumulative value, and write it to memory.
5. Stop the timer, and write the cumulative value and the re-read values of CTRL and LOAD to memory.

When waiting for an interrupt, monitor the line without reading the bus, waiting one clock at a time. There is an upper limit on the number of waits; if exceeded, return `APP_TIMEOUT`.

## Three cross-checks

`model.py` creates the expected sequence of accesses, events, and final memory from the driver and surrounding contracts. Neither the TLM model nor the RTL is referenced. Only the read value of COUNT depends on time, so it is excluded from the cross-checking.

| Matching | What can be determined |
| --- | --- |
| TLM and the model | Whether the virtual platform behaves according to the contract |
| RTL and the model | Whether the RTL behaves according to the contract |
| RTL and TLM | Whether the same driver produces the same accesses, events, and memory in both (excluding COUNT values) |

Examine differences in the order of events (`PLAT_EVENT`: handled interrupts and line values seen by the driver), accesses (`PLAT_ACCESS`), final memory (`PLAT_MEMORY`), and driver return values (`PLAT_RESULT`), recording the first mismatched category.

The RTL harness separately checks behavior observable only at cycle resolution.

- Ensure that `pready` and `pslverr` do not rise outside of transfers (`PLAT_PROTOCOL`).
- While the timer is untouched, the expiration interval must be LOAD + 1 clock cycles (`PLAT_PERIOD`).
- If it does not finish within the maximum clock count, `PLAT_TIMEOUT`.

RTL registers start with random values, not zero (Verilator's `--x-initial unique` and `randReset(2)` with a seed). To detect states that were not cleared by reset, we check the last memory comparison.

## Competitions invisible in TLM

| Scenario | Handling in RTL | Handling in this TLM | Verification in this example |
| --- | --- | --- | --- |
| Writes that clear pending overlap with expiration on the same edge | The rule to prioritize expiration functions as gate logic | A write is an event at a single time point, and the driver's time estimation does not match RTL, so they do not overlap | Only RTL reaches the overlap in the `race` scenario (`COVER race/clear-set`), so only RTL detects mutation 1, which incorrectly gives clear priority. |
| Bus wait | `pready` goes low, delaying the access | No wait states. One access per cycle | Check that timing-independent results are unchanged in the `wait2` configuration. Adjust the estimate used to create contention scenarios (`lead`) to account for the wait |
| Delay of the interrupt line | The line rises after the expiration edge | Visible immediately after processing the expiration | The processing times differ, but the time-independent results are the same |
| Arrival order of writes | APB transfers complete one by one in sequence | `b_transport` completes in the order called | This configuration has only one initiator, so no difference arises Differences may arise with multiple initiators or buffers that accept writes first (not handled) |
| COUNT value | Decrements every clock cycle | Calculated from the current time | Exclude from matching Used only by the driver to determine wait length |

### Method to create a race scenario in RTL

In the `race` scenario, the driver reads COUNT, waits for a number of cycles equal to the remaining count minus the `lead`, and then clears the pending state. In RTL, the time from the last read edge to the next write effective edge is 2 + WAIT clocks; setting the `lead` to 2 + WAIT causes the write to align exactly with the next deadline edge.

This estimate assumes a specific cycle-counting method for the RTL harness and is constructed for instructional purposes. Since TLM uses one cycle per access, the same estimate causes writes to take effect before expiration, so no conflict occurs. On either side, under correct conditions, the EXPIRED sequence becomes 1, 2, 3, … In RTL that prioritizes the clearing side (mutation 1), overlapping expirations are lost, resulting in 1, 3, 5, …

## Architecture and plan

| Configuration | Description |
| --- | --- |
| `wait0` | RTL with no wait, `lead`=2 |
| `wait2` | RTL with a 2-cycle wait, `lead`=4 |

| Scenario | Interrupts | LOAD | Contention |
| --- | --- | --- | --- |
| `basic` | 8 times | 150 | None |
| `race` | 8 times | 90 | Present |
| `random-seed<N>` | 1 to 16 times | 70〜400 | Determined by seed |

Smoke has one random scenario; nightly has three. Execute each scenario in both TLM and RTL for each configuration.

Execute mutation and diagnosis with `wait0` configuration.

| Name | Description | Scenario | Expected results |
| --- | --- | --- | --- |
| RTL mutation 1 | The write that is cleared wins over the timeout of the same edge | `race` | `PLAT_ACCESS` (EXPIRED fires) |
| RTL mutation 2 | Ignore interrupt enable | `basic` | `PLAT_EVENT` (unenabled line rises) |
| RTL mutation 3 | Drop the most significant bit of the memory address | `basic` | `PLAT_MEMORY` (only words not re-read by the driver are corrupted) |
| RTL mutation 4 | Unassigned addresses do not cause an error | `basic` | `PLAT_ACCESS` |
| RTL mutation 5 | Clearing pending also clears overrun | `basic` | `PLAT_ACCESS` |
| RTL mutation 6 | Even after re-enabling, EXPIRED does not return to 0 | `basic` | `PLAT_ACCESS` |
| RTL mutation 7 | Writes to memory words 48 through 63 are lost | `basic` | `PLAT_MEMORY` |
| Diagnosis: RTL mutation 1 with `basic` | Scenario without contention | `basic` | No difference (invisible) |
| Diagnostic: give clear priority in the TLM model | Make the TLM model follow the same rules as mutation 1 | `race` | No difference (not overlapping in this TLM) |
| TLM mutation | The TLM model ignores interrupt enabling | `basic` | `PLAT_EVENT` |

JUnit reports 28 smoke cases and 36 nightly cases. Breakdown: 1 tool check, 1 build, 3 or 5 scenarios per configuration (TLM and RTL each), 1 coverage, 7 mutations, 3 TLM-side diagnostics and mutations, 1 requirement, 1 input re-check.

## Requirements and goals

[Requirements catalog](requirements.json) lists 6 requirements and 13 targets. Of the goals, 10 are counted from observations actually made during passing RTL execution. `bus/wait-state` is counted using only the configuration of `wait2`. The remaining 3 (`negative/…`) are counted from mutation and diagnosis results.

## Run the example

POSIX, Python 3.10 or later, C/C++ compilers, make, Verilator, and a fixed version of SystemC 2.3.4 (`lsi-systemc-config`. Preparation uses [Execution environment](../../tools/ENVIRONMENT.md#systemc-and-soclib-example)). No additional Python packages are required.

```sh
python3 examples/local-tlm-platform/run.py
python3 examples/local-tlm-platform/run.py --profile nightly
python3 -m unittest discover -s examples/local-tlm-platform/tests -v
```

If `lsi-systemc-config` is not in PATH, pass it with `--systemc-config`. The build consists of one C driver, three TLMs (one correct and two mutated), and nine RTLs (one correct and seven mutated for `wait0`, and one correct for `wait2`). Execute in parallel using `--jobs` (default 4), with a time limit of `--build-timeout` (default 300 seconds). The limit for each simulation is `--timeout` (default 30 seconds).

There are 14 self-tests. The checks cover the model's expected values, rejection of missing, duplicate, or malformed log records, the order in which mismatch types are checked, planned counts and uniqueness, the source of each coverage goal, an actual smoke run, failure when Verilator is missing, and rejection of invalid arguments.

## Evidence

The output directory contains `manifest.json` (input hashes and the plan), `summary.json`, `junit.xml`, `tools.json`, and `systemc-source.json` (hashes of the SystemC core headers and library, which the integration runner rechecks). It also contains `tlm-headers.json` (hashes of 50 TLM-2.0 headers), `build/` (build log), and `runs/` (per-run logs, results, and RTL waveforms). Finally, re-cross-check the inputs and SystemC headers.

## Scope and exclusions

- The TLM model and RTL are written by the same person from the same specification. The contract model is also by the same person. If all three share the same misunderstanding, no cross-checking will find it.
- TLM time is intentionally coarse. An approximate-time model with synchronized cycle counting may reproduce the same race conditions. Even in that case, the order of two events at the same time is determined by the SystemC process execution order, which is separate from RTL gate rules.
- Race-condition scenarios are instructional materials built on the premise that the driver knows the RTL cycle counting. Actual software does not synchronize time in this manner.
- Timing correctness (completion intervals, wait durations) is verified only on the RTL side. TLM-to-RTL comparison considers only time-independent results.
- There is only one initiator. Other initiators such as DMA, write buffers, caches, interrupt controllers, and interrupt exception delivery are not handled.
- CPU instructions are not executed. The driver runs on the host, and interrupts are waited for by monitoring the signal line.
- We have not checked the clause numbers against IEEE 1666-2011 (SystemC and TLM-2.0).

## Primary sources

- IEEE 1666-2011 (SystemC language and TLM-2.0). Referenced generic payloads, blocking transfers, and loose timing concepts. The clause number is unmatched.
- Simple sockets from `tlm_utils` included in the Accellera official SystemC 2.3.4 ([Fixed commit](https://github.com/accellera-official/systemc/tree/5fc1469339775b54b1fcc2020ac744a58be5b50e)). The source is not reproduced.

## Verification record

On 2026-11-21, executed the following with Python 3.13, Apple clang, Verilator 5.052, and SystemC 2.3.4, and passed.

- smoke (seed 17, 3, 100) and nightly (`--timeout 60`). JUnit counts are 28 and 36. The `race` scenario reached a race condition in both `wait0` and `wait2` RTLs, but not in TLM.
- 14 self-tests.
- RTL lint with Verilator 5.052 `--Wall` reported zero warnings for `periph_sys` at `WAIT`=0 and 2, for `irq_timer` and `periph_sram`, and for mutations 1–7.
- Locally, ccache was effective for building Verilator, and the entire smoke test took about 10 seconds. The time in an environment without ccache has not been measured.

**Injection of unplanned errors**: 12 errors were injected into a working copy of the RTL, and the smoke test was run.

| Fault | Checks found |
| --- | --- |
| The overrun condition does not check for clearing on the same edge. | `race` and `PLAT_ACCESS` (STATUS becomes 3) |
| One fewer reload on expiration | Harness `PLAT_PERIOD` |
| When enabled, count EXPIRED starting from 1 | `PLAT_ACCESS` |
| Timer idle (`0x1014`) does not cause an error | `PLAT_ACCESS` |
| Timer range is wide up to `0x103f` | `PLAT_ACCESS` (`0x1020` does not cause an error) |
| Memory range is wide up to `0x01ff` | `PLAT_ACCESS` (`0x0100` does not cause an error) |
| No boundary checks | `PLAT_ACCESS` |
| `pready` does not insert waits | With `wait2`, contention is not reached, and wait coverage is not satisfied (the result itself does not change) |
| Once the interrupt enable is set, it does not clear | `PLAT_ACCESS` (re-reading the last CTRL) |
| Reset clears only half of the memory | `PLAT_MEMORY` (random seed value remains) |
| `pslverr` asserts even outside of transfers | Harness `PLAT_PROTOCOL` |
| Clearing the pending state checks bit 1. | `PLAT_ACCESS` |

In the stage of considering error candidates, there were four cases that were not visible with the initial implementation. The previous tests exercised only unmapped addresses far from the mapped region. We added the first address beyond the region and a misaligned access. Since CTRL was not read back at the end, an error where the permission did not clear remained invisible, so a read-back was added. Errors in the expiration interval and `pslverr` outside the transfer cannot be detected by simply comparing time-independent results, so harness checks were added. Upon performing the first injection, only the reset omission remained as a pass. It was hidden by Verilator's initial value of 0, so the random number seed was changed, and it was confirmed that all 12 cases were found in the second injection. The injection records are in the working directory and have not been included in the repository.

Not executed via Linux and GCC, kirimasim, or the integrated runner.
