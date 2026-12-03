# Verifying an asynchronous FIFO across clock ratios, phases, and jitter

[日本語](README.ja.md)

Verify an 8-bit FIFO with different write and read clocks using a reference queue. A local exercise that confirms data order, full/empty states, flags including synchronization delay, common reset, and recovery across four configurations: depth 4/8 × synchronization stages 2/3.

When expanding from this example to real-project verification items, refer to [Asynchronous verification: asynchronous FIFO items](../../docs/method/asynchronous-verification.md#async-fifo). The guide explains the relationships among reconvergence, RDC, static analysis and physical constraints, and identifies what this example leaves out.

## Data path and Gray pointer synchronization

Data passes through the FIFO memory, and only the opposite-side pointers required for empty/full determination are synchronized and passed.

```mermaid
flowchart LR
  accTitle: Data path and Gray pointer synchronization
  accDescr: Data passes through the FIFO memory, and only the opposite-side pointers required for empty/full determination are synchronized and passed.
  W["Write side: wclk"] --> M["FIFO memory"] --> R["Read side: rclk"]
  W --> WG["Write Gray pointer"] --> RS["2/3-stage synchronization to the read side"] --> E["Empty determination"]
  R --> RG["Read Gray pointer"] --> WS["2/3-stage synchronization to the write side"] --> F["Full determination"]
```

The figure shows a logical CDC path. Flags with synchronization delay are compared in the reference model, but the figure does not prove the physical characteristics of metastability.

## 1. Circuit specification

- If `wr_en=1` and `full=0` immediately before the edge, accept on the rising edge of wclk.
- If `rd_en=1` and `empty=0` immediately before the edge, read out the head data on the rising edge of rclk and set `rd_valid=1`. On rclk edges where readout is not accepted, valid=0 and the data holds its previous value. valid is held between rclk edges.
- Both domains hold their own binary pointer and its Gray code representation. Pass the peer's Gray pointer through a fixed number of FF stages, compare it with the local next pointer, and register the flag.
- Even after writing, there is a delay in clearing the read-side empty flag due to synchronization and flag registration. The same applies to clearing the full flag after reading; it is not a flag calculated immediately from the actual occupancy count.
- With a common active-low asynchronous reset, the states of both domains are initialized simultaneously, discarding unread data. full=0, empty=1, valid=0, output data=0. The memory array itself is not cleared; it prevents reading old data under new acceptance conditions.

Analog recovery/removal violations during reset deassertion are not modeled. Specifications involving resetting only one side are also not included. The FIFO requires a power-of-two depth. The checks cover depths of 4 and 8 entries and synchronizers with 2 and 3 stages.

<a id="2-独立した期待値とクロック刺激"></a>

## 2. Independent expected values and clock stimuli

Python does not replicate the RTL's circular buffer and Gray encoding, but retains **Reference queue and non-wrapping write/read cumulative counts**. Delay the peer's cumulative count by the history of the receive clock, and derive the full/empty expected values from the difference and match with the next cumulative count. On simultaneous rising edges, both sides sample the peer's cumulative count before the update.

The testbench treats 1 tick as 2 ns, sets inputs 1 ns before the clock transition, and compares 1 ns after the transition. This is the stimulus order for digital simulation. Compare flags, valid, and data at every tick, and verify that the sender's Gray pointer changes by only one bit upon acceptance and is held otherwise. **It does not require that only one bit changes between consecutive samples on the receive side.** The slower side can skip multiple updates between samples.

![The sender's Gray value changes by 1 bit at a time, and the receiver may observe updates skipping from 000 to 011](../../docs/figures/gray-pointer-sampling.svg)

The figure is a logical example of a 3-bit pointer value. The sender's 000→001→011 involves a 1-bit change at each step, but if the receiver observes 000 and 011 consecutively, they differ by 2 bits. The figure omits the number of stages and propagation delay of the synchronizing FFs; the actual flag delay is cross-checked against the aforementioned history model at every tick.

Execute the following four fixed scenarios for each configuration. The unit of half-cycle is tick.

| profile | Write half-cycle | Read half-cycle | What it checks |
| --- | --- | --- | --- |
| 0 | 3 | 5 | Write is faster, with phase difference |
| 1 | 5 | 3 | Read is faster, with phase difference |
| 2 | 4 | 4 | Equal clock periods, including coincident rising edges |
| 3 | 3±1 | 5±1 | Jitter of -1/0/+1 tick per half-cycle |

Each profile attempts a read while empty, writes until full, drains the FIFO, runs continuous reads and writes, wraps the pointers several times, applies a common reset with unread data present, and refills and drains the FIFO. Generate jitter within a range that keeps every half-period positive. The number of flip-flop stages is **Fixed per configuration without switching during execution**. Use profile 3 for the additional random interval, varying requests and data. Provide an ejection interval at the end.

[Requirements catalog](requirements.json) lists four requirements and 17 targets. Also check the accepted and rejected request counts and confirm that the comparison ran on every tick. Since data discarded during reset exists, the total write count and read count over the entire execution do not necessarily match.

## 3. Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Invert the LSB of read data | ASYNC_DATA |
| 2 | Do not notify full. | ASYNC_FLAGS |
| 3 | Accept reads even when empty. | ASYNC_VALID |
| 4 | Expose the write pointer in binary | ASYNC_GRAY |

Mutation 4 is detected as a structural violation of the sender Gray code This simulation does not model corruption caused by physical metastability. Each mutation is verified against the planned label and until a non-zero exit, and is not used for observations that fill the 17 targets of normal verification

## 4. Run the example

Follow [Shared preparation and evidence](../local-common/README.md) and run the commands from the repository root.

```sh
python3 examples/local-async-fifo/run.py --out artifacts/async-smoke
python3 examples/local-async-fifo/run.py --configuration depth8-sync3 --seed 42 --iterations 1000 --out artifacts/async-seed42
python3 examples/local-async-fifo/run.py --profile nightly --out artifacts/async-nightly
python3 -m unittest discover -s examples/local-async-fifo/tests -v
```

The configuration names are `depth4-sync2`, `depth4-sync3`, `depth8-sync2`, and `depth8-sync3`. smoke adds 600 random ticks × 1 seed; nightly adds 5000 × 3 seeds `--iterations` is the length of the random interval and does not reduce fixed scenarios or the tail drain interval `checks` is the number of ticks

JUnit per configuration: smoke **7 items**, nightly **9 items** (fixed 1 + random 1/3 + mutation 4 + pass/fail 1). The total for all 4 configurations is **28/36 items**

```sh
python3 examples/local-async-fifo/run.py --configuration depth4-sync2 --demo-bug 4 --out artifacts/async-intentional-failure
```

This command also mutates the normal DUT, so the expected outcome is exit code 1 and a failure reported by `ASYNC_GRAY`.

## 5. Scope of Verification and Primary Sources

On 2026-10-27, smoke and nightly passed for all 4 configurations with Python 3.14.7 and the Icarus Verilog 14.0 development build. Each configuration met 17 goals and detected 4 types of mutation. All 6 self-tests passed.

RTL verification with added jitter alone cannot confirm the physical safety of CDC, MTBF, Gray bus skew, or reset deassertion safety. Structural CDC/RDC analysis and post-implementation timing constraints and analysis are separately required. Structural analysis uses [Example of structural analysis for CDC/RDC](../local-cdc-structural/README.md), which includes the RTL of this example as one of its targets. [Documentation on Altera DCFIFO timing constraints](https://docs.altera.com/r/docs/683241/25.1.1/agilextm-7-embedded-memory-user-guide/user-configurable-timing-constraint) also explains implementation delays and constraint checks. This example does not reproduce product FIFOs or actual memory macros.
