# Deriving block stimulus and an SoC program from one scenario and comparing their results

[日本語](README.ja.md)

This material is written to be reusable regardless of the external shape of the circuit, describing the intent of the test. Write DMA transfer, completion wait, and memory cross-checking as a "scenario" in Python, along with resources (DMA channels, memory regions) and constraints. From the same scenario, create the following two:

- **Block-level implementation**: A row sequence where the verification environment directly writes to DMA registers and also serves as memory.
- **SoC implementation**: Instruction sequence executed by the CPU ([Example of core and ISS comparison](../local-riscv-iss/README.md)'s RV32I core).

The two runs use the same scenario ID and are checked against the same expected results, including the result trace and memory contents.

This is a small translation of Portable Stimulus (the concept of creating multiple implementations for blocks, SoCs, and software from a single intent) into a few hundred lines of Python. This example models four concepts: describing scenarios through actions, resources, and constraints, generating only scenarios that satisfy those constraints, mapping one intent to multiple realizations, and measuring coverage of the scenario space. The example does not parse or execute the language defined by Accellera’s Portable Test and Stimulus Standard (PSS). We have not compared it with PSS tool features (constraint solver, scheduling, type inheritance, etc.). We have not cross-checked against the standard's version and clause numbers.

## Configuration

```mermaid
flowchart LR
  accTitle: Flow of creating two implementations from one scenario
  accDescr: The Python scenario model creates a block-level row sequence and an SoC instruction sequence from scenarios that have passed constraint checking. Both executions are cross-checked against the same expected values.
  G["Generator and fixed scenario"] --> C["Constraint checking (written separately)"]
  C --> E["Expected values: records and memory"]
  C --> B["Block-level line sequences"]
  C --> P["SoC instruction sequence (RV32I)"]
  B --> TB1["Verification environment directly operates DMA"]
  P --> TB2["CPU operates DMA"]
  TB1 --> J["Cross-check with the same expected value"]
  TB2 --> J
  E --> J
```

| File | Description |
| --- | --- |
| [`scenario.py`](scenario.py) | Scenario model: action, constraint check, expected value, generator, fixed scenario, expansion to two realizations, scenario space coverage |
| [`rtl/scn_dma.sv`](rtl/scn_dma.sv) | 2-channel word-unit copy circuit (block-level target, reused within the SoC) |
| [`rtl/scn_soc.sv`](rtl/scn_soc.sv) | SoC with a core, 256-word RAM, and DMA connected. The RAM shares a single port between the core and DMA. |
| [`tb/portable_tb.sv`](tb/portable_tb.sv) | Verification environment that selects a realization in the first row and cross-checks with rows having the same expected value regardless of the choice |
| [`run.py`](run.py) | [Shared simulation runner](../local-common/README.md) plugin |
| [`requirements.json`](requirements.json) | 6 requirements and 25 targets |
| [`tests/`](tests/) | 19 self-test cases |

## Scenario model

### Action

| Action | Meaning | Record results |
| --- | --- | --- |
| `fill(region, values)` | Write values to 16 words of the region | None |
| `copy(ch, src, dst, len)` | In channel `ch`, start copying `len` words from word number `src` to `dst`. Do not wait for completion | None |
| `wait(ch)` | Wait for the channel to complete, clear the completion flag, and read the channel status | Status word containing the error flag and number of words transferred |
| `check(region, len)` | Read `len` words from the beginning of the region and compute the signature (1-bit rotated XOR) | Signature |

The memory has 256 words, with 8 regions of 16 words each starting from word 64. Words 0 to 29 record results, and word 31 is the end marker.

### Resources and constraints

Constraint checking (`check`) is written separately from the generator, replays the scenario from the beginning, and rejects the first violated rule with a reason.

| Reason | Rules |
| --- | --- |
| `channel-busy` | The channel is unavailable for other copies from the start until `wait`. |
| `wait-idle`, `unwaited` | Only active channels wait, and all copies wait until the end. |
| `conflict` | The write destination of an active copy is not read or written by any other action. The source is not written by other actions (concurrent reads are acceptable). |
| `undefined-read` | Words that have not been written are not read. |
| `same-region`, `out-of-range` | Successful copies move 1 to 16 words between two distinct regions. |
| `mailbox-full` | The record holds up to 30 words. |

Copies rejected by the DMA (length 0, length 17 or more, or ending beyond word 255) are treated as completed actions with errors, applying only the channel rules.

### The results are order-independent.

Thanks to the constraints, concurrent copies and copies versus other actions do not contend for the same word. Therefore, the expected value can be calculated as if each copy were performed once at its start time, independent of the actual progression (which channel finishes first, or when the CPU writes). Two implementations can be compared against the same expected value, even if time progresses completely differently.

### Generator

The generator (`generate`) maintains resource state and selects only actions permitted at that moment. The four fixed scenarios (`basic`, `errors`, `both-pending`, `contention`) reach all 18 structural goals. Random scenarios consist of 2 smoke tests and 4 tests each from 3 nightly seeds.

It is verified in two ways that the generator does not create scenarios that violate rules. When creating a plan, the runner subjects all scenarios to constraint checking and does not create a plan if any are rejected. The self-test injects an error into the generator that forgets to acquire a resource (`ignore_locks`), verifies that constraint checking rejects the scenario with `conflict`, and confirms that the plan stops.

## Two implementations

| Action | Block-level (verification environment executes) | SoC (CPU executes) |
| --- | --- | --- |
| `fill` | Write directly to the verification environment's memory (no time consumed) | 16-word `sw` |
| `copy` | Write to four registers. Insert idle clocks in between | Four pairs of `addi` and `sw` |
| `wait` | Read `IRQ_PEND` on every clock. Give up after 1500 clocks and record a timeout mark | Read `IRQ_PEND` repeatedly Give up after 400 iterations and record the same timeout mark |
| `check` | Read the verification environment's memory and create a signature | Create a signature with `lw` and rotation/XOR, and write it to the record word |

The SoC implementation was not made into a C program because this repository's fixed version environment lacks an RV32I C compiler and linker (`llvm-mc` is assembled only, and [C driver example](../local-c-driver/README.md)'s C is compiled for the host) The instruction sequence is created using the assembler of [ISS example](../local-riscv-iss/README.md), specifically `iss.py`. The generated instruction sequence serves the same role as the test written in C.

The memory of the individual block responds after `WAIT` clocks. In the fixed scenario `contention` and the random half, responses are halted once every 3 clocks. In the SoC, while the core uses the RAM port, DMA requests are held.

## Circuit

### DMA (`scn_dma`)

| Offset | Register |
| --- | --- |
| `0x10*c + 0x0` / `0x4` / `0x8` | SRC, DST (word number), and LEN of channel `c` |
| `0x10*c + 0xC` | CTRL (starts when halted when writing 1) / STATUS (bit 0 busy, bit 1 error, bits 12-8 number of words moved) |
| `0x20` | IRQ_PEND (bits of completed channels. Clear the bits written with 1) |

Perform read/write operations one word at a time, alternating control of active channels. The memory port holds requests until `mem_ready` arrives.

### SoC (`scn_soc`)

RAM occupies data addresses `0x2000` through `0x23ff`. The DMA register range starts at `0x40000000`. All data accesses wait for `WAIT` clock cycles. There is one RAM port, and core access takes priority. Instructions are fetched from the ROM provided by the verification environment.

## Running the example and interpreting results

```sh
python3 examples/local-portable-scenario/run.py --out artifacts/portable-smoke
python3 examples/local-portable-scenario/run.py --profile nightly --out artifacts/portable-nightly
```

There are two configurations: `wait0` and `wait2` (number of wait clock cycles for data access).

| Category | smoke | nightly |
| --- | --- | --- |
| Normal case (scenario × 2 implementations) | 12 | 32 |
| Detection of mutations | 10 | 10 |
| Diagnosis (confirmation that block-level testing misses errors specific to the SoC) | 2 | 2 |
| Pass/fail determination | 1 | 1 |
| Total per configuration | 25 | 45 |
| JUnit (2 configurations) | 50 | 90 |

The verification environment labels are as follows:

| Label | Checks |
| --- | --- |
| `SCN_RESULT` | The recorded result differs from the expected value. Block-level testing matches the word count of the record, and SoC-level testing matches the end marker. |
| `SCN_MEMORY` | Memory after completion differs from expected values (checked after trace matching) |
| `SCN_PORT` | In block-level tests, a stalled memory request changed before being accepted |
| `SCN_X` | Outputs contain undefined values |
| `SCN_TIMEOUT` | Time limit of the verification environment A label distinct from the check |

`COUNT` checks both the trace word count and the number of copy starts. At block level the test environment produces the trace words. At SoC level the count is the number of CPU writes to the trace-word address.

## Requirements and goals

[Requirements catalog](requirements.json) lists 6 requirements and 25 targets. There are two types of goals

- **Structural goals (18 items)**: Cards representing scenario shapes (actions, concurrent operations, resource reuse, wait ordering, errors, boundaries) Count only when the scenario execution passes. The model determines which coverage labels apply to each scenario and passes those labels to the testbench in the stimulus rows.
- **Observation objectives (7 items)** records circuit observations: both channels active together, channel 1 finishing first despite starting later, a wait requiring at least two polls, memory stalling the standalone block, CPU and DMA contending for RAM in the SoC, and both implementations being exercised.

Both configurations reach all 25 objectives using only fixed scenarios.

Scenario space coverage is counted separately in `scenario.coverage`. The ratio of reaching 18 structural objectives, and the ratio of reaching combinations of action types that appeared consecutively (`fill`, `copy`, `copy` that results in an error, `wait`, `check`: 5 types, 25 ordered combinations).

| Set of scenarios | Structural goals | Action sets |
| --- | --- | --- |
| smoke (fixed 4 + random 2) | 18 / 18 | 20 / 25 |
| Only the 2 random ones in smoke | 16/18 (missing 2 types of errors) | 13 / 25 |
| nightly (fixed 4 + random 12) | 18 / 18 | 24 / 25 |

The set missing in nightly is "an error copy immediately followed by an error copy".

## Mutation

| ID | Location | Fault | Detection implementation | Label |
| --- | --- | --- | --- | --- |
| 1 | DMA | Finishes one word early | Both | `SCN_RESULT` |
| 2 | DMA | Does not check the end of the write destination | Both | `SCN_RESULT` |
| 3 | DMA | Removing the completion flag also removes the flags of other channels | Both | `SCN_RESULT` |
| 4 | DMA | Channel 1 reads from the write destination | Both | `SCN_RESULT` |
| 5 | SoC | Passes DMA while the core is using RAM, causing DMA writes to be lost | SoC only | `SCN_RESULT` |
| 6 | SoC | Decode the DMA address window without address bit 4, causing accesses intended for channel 1 to reach channel 0. | SoC only | `SCN_RESULT` |

In mutation 3, both the block alone and the SoC give up on the second wait, record a timeout flag, and this record is found via matching.

Mutations 5 and 6 are errors in coupling that are not visible in block-level implementation. Each time, we verify as diagnostic cases (`survive-mutation5-contention`, `survive-mutation6-basic`) that block-level execution of the same scenario passes even with mutations injected. This is an example of reasons for executing the same intent at both the block and SoC levels.

## Verification scope and limitations

- **Scenario language**: The PSS language is not used. Constraints are expressed in a form that the generator must adhere to (configuration-based generation) and in separately written checks; the constraint solver is not used.
- **Usage prohibited by constraints is not tested**: Starting on a busy channel is prohibited by constraints, so it does not appear in any generated scenario. Errors in that handling are not found with this method (see item 6 in 'Additional Errors Introduced' below). Robustness against incorrect usage must be verified separately with negative examples outside the scenario.
- **Values that depend on time are not compared**: Only values that do not depend on order are used as expected values. The STATUS (busy) during copying, and which channel finishes first, are only targets for observation and are not set as expected values.
- **RAM read access**: This RAM returns core reads and DMA reads via separate paths, so reads do not actually collide with each other. The port is contended for by write accesses and DMA read addresses.
- **Scale**: Two channels, word-level copies, and a 256-word RAM. The example polls the status register instead of using interrupts.
- **Unexecuted**: This example has not been run on Linux or with kirimasim.

## Verification record

On 2026-11-21, verified the following on macOS (arm64), Python 3.13, Icarus Verilog 14.0 development version, and Verilator 5.052 (lint).

- smoke (seeds 17, 3, 100) and nightly (`--timeout 60`) passed. JUnit has 50/90 items. `--demo-bug 1` exits with exit code 1.
- 19 self-tests passed. If Icarus is absent, it fails without skipping.
- Lint: With `scn_dma` (mutations 0–4) and `scn_soc` (default, `WAIT=2`, mutations 5 and 6), there are 0 warnings for `--lint-only --Wall`.
- `check_tb_races.py`: There are 0 candidate verification environments for this example.

### Additional injected faults

Separate from existing mutations, 12 small errors were injected into a working copy of the RTL, and a smoke test was run. Five mutants survived the first directed scenario. Two exposed gaps in the tests: channel 0 carried an error forward and channel 1 failed to restart its word count. The same channel had no successful copy after an error or on reuse. That scenario was added to `errors` and `both-pending`. Results after the additions.

| Fault | Result |
| --- | --- |
| Breaking the alternating responsibility of active channels (channel 1 remains stopped) | Detected |
| The rejected copy does not set the completion flag | Detected |
| Channel 0 carries over the previous error | Detection (after adding the scenario) |
| Channel 1 does not reset the word count to 0 on start | Detection (after adding the scenario) |
| Receives the LEN of Channel 0 as 4 bits | Detected |
| Performs a write-back to the source | Detected |
| When clearing the completion flag, only examines bit 0 of the written value | Detected |
| The core does not write the most significant byte of the word | Detection (SoC only) |
| The turn order is not reached | Normal cases pass. The run fails because observation target `observed/ch1-first` is missing and mutation 3 is no longer detected |
| Restart with channel 0 active | Remains passing. A usage prohibited by constraints, not appearing in any scenario |
| Core reads do not take the RAM port | Remains passing. Since reads do not collide in this RAM, there is no difference in behavior. |
| The STATUS of channel 1 does not indicate busy. | Remains passing. STATUS is read only after waiting, so there is no scenario where it is read when busy is 1. |

Among the 3 that remained passing, only 1 shows no difference in behavior. For the remaining 2, I wrote about them as limitations of this approach in the above 'Confirmation scope and remaining restrictions'.
