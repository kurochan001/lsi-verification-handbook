# Checking lock, grab, and priority in layered UVM sequences

[日本語](README.ja.md)

This is a tutorial that handles sequence layering that converts upper-layer packets into lower-layer bus transfers, and arbitration between sequences competing for the same bus sequencer. Executed with the fixed Verilator 5.052 and Accellera UVM 2020-3.2 (`UVM_NO_DPI`).

There are three things to verify.

- With the method of the lower-layer sequence extracting packets from the upper-layer sequencer one by one to form a bus transfer sequence, frames must not mix.
- Interrupt handling must not interleave a transfer between the two transfers enclosed by `lock`. The interrupt handler uses `grab` and must run ahead of already pending `lock` requests.
- Sequence priority takes effect only when `set_arbitration` is set to strict priority mode.

The virtual sequence of [Example of coordination among multiple agents](../local-uvm-coordination/README.md) starts different sequences simultaneously on multiple sequencers. The hierarchy in this example uses connections where an item of one sequencer is consumed by a sequence of another sequencer, and their roles differ. The differences are summarized in [Section 4](#4-differences-from-a-virtual-sequence). The concept of UVM configuration is in [UVM verification procedure](../../docs/method/uvm-verification.md).

## 1. Target circuit

[`frame_port.sv`](rtl/frame_port.sv) is a fictitious circuit with an 8-bit wide register. `req` performs one transfer in one clock cycle, and returns the read value with `ack` in the next clock cycle. All outputs come from the register.

| Address | Name | Behavior |
| --- | --- | --- |
| 0 | CTRL | Frame start on bit 0 write, frame end on bit 1 write. Reads whether the frame is in progress. |
| 1 | DATA | Adds 1 byte only when the frame is in progress. Reads the current byte count. |
| 2 | INDEX | Indirect read selection (0 to 3). |
| 3 | VALUE | Read-only. If INDEX is 0, the length of the last frame; if 1, the total; if 2, the number of frames; if 3, the number of violations. |
| 4 | STATUS | Interrupt cause. Bit 0 is frame end, bit 1 is `alarm` input, bit 2 is violation. Only the bits set to 1 are cleared |
| 5 | ENABLE | Interrupt enable per cause |

When the frame ends, `frame_valid` is asserted for one clock cycle, and the first byte, length, and total (sum modulo 256) are output. Starting in the middle of a frame, ending when not in the middle, and writing bytes are violations. The read value is the value before the change occurring at that clock cycle. When clearing the same bit as the cause occurrence overlaps in the same clock cycle, the cause remains.

To read VALUE correctly, the write to INDEX and the read of VALUE must continue without being interrupted by writes to other INDEXes. This is what `lock` protects. Frame writes (CTRL and DATA) are independent of INDEX, so interrupt processing in the middle of a frame does not corrupt the data.

## 2. Testbench configuration

```mermaid
flowchart TB
  U["urgent sequence <br/> priority 200"] --> US["Upper sequencer <br/> item is a packet"]
  B["bulk sequence <br/> priority 100"] --> US
  US -->|&quot,get_next_item&quot,| T["Conversion sequence <br/> expands into start, byte, and end"]
  T --> BS["Bus sequencer <br/> item is a single transfer"]
  P["Group sequence <br/> locks to enclose INDEX and VALUE"] --> BS
  I["Interrupt-service sequence<br/>grab"] --> BS
  BS --> D["driver"] --> DUT["frame_port"]
  DUT --> M["monitor"] --> S["scoreboard"]
  D -->|&quot,Which sequence's transfer&quot,| S
```

- **Upper layer**: Each port has one sequence that sends packets containing a port, sequence number, and one to four payload bytes. Do not connect a driver to the upper sequencer.
- **Conversion**: [`layer_seq`](tb/layer_pkg.sv) runs on the bus sequencer. It takes one packet from the higher-level sequencer with `get_next_item` and converts it to transfers for frame start, header byte (port and sequence number), payload, and frame end. Only when these finish does it return `item_done`. Since packets are handled one by one, frames for the two ports do not mix.
- **Group**: [`pair_seq`](tb/layer_pkg.sv) writes INDEX and reads VALUE, enclosing the entire pair in `lock` and `unlock`. Wait clocks can be inserted between two transfers.
- **Interrupt processing**: [`isr_seq`](tb/layer_pkg.sv) waits for `irq`, takes `grab`, reads STATUS, and reads VALUE according to the interrupt cause. It writes the value read back to STATUS to clear the cause, then performs `ungrab`.
- **Scenario**: [`layer_vseq`](tb/layer_pkg.sv) is the virtual sequence. The virtual sequence has no items of its own. It launches sequences on two sequencers and drives the `alarm` input at the designated points.

The driver records a mark indicating which sequence issued each transfer. This mark is not output to pins, so it is used after cross-checking each transfer created by the monitor from the pins one by one.

The testbench both drives and samples signals on falling clock edges. The monitor reads only the DUT register output and the input sampled by the interface on the rising edge (`tap_*`). No other component reads that signal at the same time the driver changes the value.

## 3. Lock, grab, and priority behavior in the fixed version of UVM

Before implementation, we verified with a small prototype that each function works with the fixed version of Verilator and UVM. There were no functions that did not work. The observations below agree with `m_lock_req`, `grant_queued_locks`, and `m_choose_next_request` in `src/seq/uvm_sequencer_base.svh` of the pinned library. Not cross-checked against the clause numbers in the body of IEEE 1800.2-2020 (unmatched).

| Function | Behavior observed in the fixed version |
| --- | --- |
| Arbitration default (`UVM_SEQ_ARB_FIFO`) | Selects in the order requests arrive. Does not consider sequence priorities |
| `UVM_SEQ_ARB_STRICT_FIFO` | Selects the one with the highest priority among pending requests. If priorities are the same, selects in the order they arrived |
| `UVM_SEQ_ARB_WEIGHTED`, `RANDOM`, and `STRICT_RANDOM` | Operates without errors. Selection is random, so do not use this example for judgment |
| Priority argument of `start` | Used by `get_priority` and for strict mode selection Defaults to 100 |
| `lock` | If no other sequence holds a lock, it is acquired immediately even if a normal request is waiting If held, wait at the back of the queue |
| `grab` | Enter the front of the queue Wait while another sequence holds the lock. Once released, gain access ahead of earlier waiting `lock` requests |
| Already-selected transactions | Transactions received by the driver via `get_next_item` are not canceled even if `lock` or `grab` is called later, and are executed to completion. |
| Layering | From a sequence, `get_next_item` and `item_done` of another sequencer can be called. |

In this version, `lock` and `grab` take the same time when no sequence holds the lock. A difference appears only when one sequence holds the lock and other `lock` requests are already waiting. Although you may see explanations stating that `lock` is obtained only after all normally waiting requests have completed, the fixed version's implementation does not work that way. I have not verified this with other simulators or versions.

<a id="4-virtual-sequenceとの違い"></a>

## 4. Differences from a virtual sequence

| | virtual sequence | Layering |
| --- | --- | --- |
| Role | Start sequences on multiple sequencers and synchronize the timing | Convert a higher-level item into a sequence of lower-level items |
| Item flow | Does not hold its own items | Lower-level sequences consume higher-level sequencer items using `get_next_item` |
| Higher-level arbitration | Not performed | The upper sequencer arbitrates in units of packets. |
| Usage in this example | Scenario (`layer_vseq`) | Conversion (`layer_seq`) |

If hierarchy is removed and per-port sequences directly issue frame transfers to the bus sequencer, arbitration occurs in units of transfers, and frames from the two ports mix. In this example, `+FLAT=1` switches to that configuration, and the scoreboard verifies detection of "start in the middle of a frame." Even in a non-hierarchical configuration, wrapping each frame with `lock` should prevent mixing; however, in that case, packet order is determined by the order of waiting for `lock`, and sequence priorities are ineffective. This configuration has not been executed.

## 5. Scenario and expected values

A single execution proceeds through the following stages in order. At the boundaries between stages, wait until all packet, interrupt, and scoreboard waits are empty.

| Stage | Description | What to check |
| --- | --- | --- |
| Synchronization | Both ports simultaneously send all packets to the upper sequencer. | Packets from the higher-priority port all arrive first. |
| An interrupt in the middle of a group. | Leave 6 clocks idle between the two transfers of the group, inserting `alarm` during that time. | Interrupt processing waits until the group finishes. |
| Order of lock and grab | While sequence H is locked and transfers four times, sequence L requests `lock` and then inserts `alarm` | Interrupt processing occurs after H, followed by L |
| Factor being processed | Insert `alarm` immediately after reading STATUS during frame-end processing | The later cause remains pending, survives clearing, and is serviced again |
| Factor simultaneous with clear | Insert `alarm` again on the same clock cycle as writing to STATUS during `alarm` processing | The second cause remains pending and is serviced again |
| Mixed | Stream packets, groups, and `alarm` from the two ports simultaneously at random intervals (smoke runs 3 times, nightly runs 12 times) | All the above rules are maintained |
| Wait (second time) | Once again with a random number of packets | As above |

The input is created from the seed by [`run.py`](run.py) and saved to `plan.txt`. SystemVerilog's `randomize()` is not used.

Expectations are maintained separately from the UVM scoreboard using three methods.

- **Cycle model**: The `Port` of `run.py` is a Python model written from the specifications in Section 1. Apply inputs for all clocks and compare with all DUT outputs on a per-clock basis.
- **Packet plan**: Determine the frames that should arrive at each stage from the plan, and compare them with the frames assembled from bus pins and the DUT's frame outputs. Compare the overall order for synchronization stages, and the per-port order for other stages.
- **Rules for transfer sequences**: After mapping each marker attached by the driver to a pin record one-to-one, check the following.
  - The transfer immediately before reading VALUE is a write at INDEX of the same sequence.
  - While `irq` is high, at most five consecutive transfers may belong to work other than interrupt handling.
  - In the sequence of lock and grab, the transfer initiator is H, interrupt processing, L in that order.
  - At the stage of the in-progress cause and the simultaneous clear, STATUS is read twice, and `alarm` remains at the second read.

"5 or fewer" is the count obtained by adding one already-selected transfer to the longest lock in this example (4 transfers). The maximum observed in the local execution was 3.

The scoreboard also checks the same rules within UVM. When a violation is found, it stops after printing the next label.

| Label | Meaning |
| --- | --- |
| `LAYER_BUS` | The driver's transfer and pin observation differ, or `ack` is absent |
| `LAYER_FRAME` | On the bus, a start occurred in the middle of a frame, or there was an end without a start or a byte |
| `LAYER_DATA` | The DUT's frame output differs from the value derived from the bus bytes |
| `LAYER_TRANSLATE` | The frame differs from the upper-layer packet |
| `LAYER_PRIORITY` | A lower-priority packet arrived before a higher-priority packet that was waiting |
| `LAYER_ATOMIC` | Another sequence wrote to INDEX before reading VALUE |
| `LAYER_VALUE` | The read value of VALUE differs from the value derived from the frame seen on the bus |
| `LAYER_LATENCY` | Interrupts were asserted, yet other transfers continued for six or more cycles |
| `LAYER_IRQ` | The number of factors does not match the number of processed items, or factors remained pending until timeouts expired |
| `LAYER_COUNTS` | One of the packet, group, or `alarm` was not executed, or the plan had surplus items |

## 6. Requirements and goals

[`requirements.json`](requirements.json) lists 6 requirements and 12 targets. The targets are determined by `run.py` from the log All executions must reach all twelve targets

| Requirement | Description | Goals |
| --- | --- | --- |
| LAYER-001 | Packets form frames while preserving order and content, without mixing | Frames from both ports operate concurrently during the mixed phase |
| LAYER-002 | When there is waiting, the higher-priority port goes first | At the waiting stage, both ports have waiting |
| LAYER-003 | The pair of INDEX and VALUE cannot be separated | While an interrupt is pending, there is a locked transfer; pairs with gaps are preserved |
| LAYER-004 | Interrupt processing occurs before the waiting lock, with a delay of 5 or fewer Execution is possible even in the middle of a frame | A grab overtakes a lock; interrupt processing in the middle of a frame |
| LAYER-005 | Causes are not lost | Processing of `alarm`, frame-end processing, in-progress causes, and causes simultaneous with clear |
| LAYER-006 | All DUT outputs match the cycle model | Comparison of all clocks |

## 7. Verify detection capability with intentional errors

RTL mutations are four types of `MUTATION` parameters. Include five variants in a single build and select with `+MUTATION`.

| Mutation | Description | Detection label | Stopping stage |
| --- | --- | --- | --- |
| 1 | Do not reset the total to zero at frame start | `LAYER_DATA` | Synchronization |
| 2 | Clear all bits on writes to STATUS, regardless of the written value | `LAYER_IRQ` | Factor being processed |
| 3 | Indirect reads of entries 2 and 3 are swapped | `LAYER_VALUE` | An interrupt in the middle of a group. |
| 4 | When the occurrence and clearing of a factor overlap, the factor is cleared | `LAYER_IRQ` | Factor simultaneous with clear |

The testbench also executes four types of incorrect configurations. All of them are normal RTL.

| Name | Switching configuration | Detection label | Stopping stage |
| --- | --- | --- | --- |
| `lock-off` | The sequence pair does not use `lock` (`+LOCK_OFF=1`) | `LAYER_ATOMIC` | An interrupt in the middle of a group. |
| `isr-uses-lock` | Interrupt processing uses `lock` instead of `grab` (`+ISR_LOCK=1`) | `LAYER_LATENCY` | Order of lock and grab |
| `fifo-arbitration` | Leave the upper sequencer in its default mode (`+ARB_FIFO=1`) | `LAYER_PRIORITY` | Synchronization |
| `no-layering` | Stop hierarchical structuring and output frames directly per port (`+FLAT=1`) | `LAYER_FRAME` | Synchronization |

`isr-uses-lock` cannot be distinguished from `grab` when there are no other requests waiting for the lock, as per the operation in Section 3. Only at the stage of the lock and grab order does interrupt processing occur after L and get detected.

## 8. Run the example

Pass the location of the UVM library prepared using [Preparation of the verification environment](../../tools/ENVIRONMENT.md) to `--uvm-home`.

```sh
python3 examples/local-uvm-layering/run.py \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2
python3 examples/local-uvm-layering/run.py --profile nightly \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2
python3 -m unittest discover -s examples/local-uvm-layering/tests -v
```

There is one configuration. smoke has 3 mixed stages with 1 seed, and JUnit has 11 items (Build 1, Normal 1, Mutation 4, Testbench Misconfiguration 4, Requirement and Target 1). nightly has 12 mixed stages with 3 seeds each, and JUnit has 13 items. `--seed` allows changing the first seed. `--demo-bug 1` to `4` replace the RTL for normal execution with their mutations; the expected overall exit code is 1. `--out` specifies a new directory.

The evidence to be saved includes the manifest (input hash, seed, plan), tool version, per-file hash of the UVM library, build log, per-execution `plan.txt`, log, waveform, `result.json`, `coverage.json` (requirements and targets), `summary.json`, and `junit.xml`.

There are 16 self-tests, which do not use a simulator. The checks cover plan reproducibility, the cycle model (frame assembly, violations, interrupt sources coinciding with clears, and read timing), and acceptance of logs derived from a hand-written schedule. They reject edited logs with inverted priorities, split pairs, interrupt service delayed behind a lock, lost interrupt sources, or altered outputs, stages, counts, or markers. They also check UVM errors and versions, requirement-to-goal mappings, and runner arguments.

## 9. Verification scope and limitations

- The behaviors of lock, grab, and arbitration were observed with fixed versions of Verilator 5.052 and Accellera UVM 2020-3.2. They have not been executed with other simulators or versions. The table in Section 3 is based on implementation observations and has not been cross-checked against the body of IEEE 1800.2-2020.
- Ordering is limited to scenarios where requests are clocked at the time they enter the queue. The order of requests arriving at the same time relies only on the 'two ports output simultaneously' case at the synchronization stage, and in strict priority mode, it utilizes the fact that results do not depend on that order. The ordering in default mode (`fifo-arbitration`) depends on the start order.
- The arbitration mode using random numbers has only been verified to run without errors in the prototype; the distribution has not been confirmed. The example excludes `UVM_SEQ_ARB_USER`, `is_relevant` and `wait_for_relevant`, and lock release when a sequence is interrupted by `kill`.
- The hierarchy has two levels, with one upper and one lower. The path for returning lower-level responses to the upper level, distribution to multiple lower levels, and reconstruction of the upper-level monitor (a component that assembles packets from lower-level transfers and outputs them to the upper-level analysis port) are substituted with assembly within the scoreboard.
- Delays in interrupt processing are counted by the number of transfers. The upper limit of time (clock counts) has not been verified.
- The DUT is a fictional circuit for educational purposes. The example excludes reset during execution, a bus that delays `ack`, and multiple interrupt lines. The frame length is 8 bits, and frames exceeding 255 bytes have not been tested.
- Functional coverage consists of 12 targets judged from logs rather than covergroup.
- Because UVM is used, this example is not included in the automatic selection of examples that run solely on Icarus. A trial on 2026-12-26 with kirimasim 0.7.3 passed every check with UVM 2020.3.1. It has not been run there with the pinned library ([status](../../docs/case-study-kirimasim/README.md#when-kirimasim-supports-uvm)).

## 10. Verification record

Executed on 2026-11-21 with macOS arm64, Python 3.13.15, Verilator 5.052, and Accellera UVM 2020-3.2 (`UVM_NO_DPI`).

- smoke (seed 17): 11 JUnit tests passed. Normal execution: 9 stages, 846 clocks, 399 transfers, 29 frames, `alarm` 12 times, interrupt handling 40 times, group 80 times.
- Nightly (seeds 17–19): 13 JUnit tests passed. Normal execution: 18 stages each, 1,970–2,317 clocks, 920–1,101 transfers.
- Nightly runs with other seeds (0, 1, 100, 5000, 99999, 2147483000) also passed.
- All four mutations and four incorrect testbench configurations stopped at the stages in the table in Section 7 with the expected labels.
- `--demo-bug 1` resulted in failed normal execution and requirement checks, with exit code 1.
- 16 self-tests passed. RTL with `verilator --lint-only -Wall`: all mutations 0–4 had zero warnings. `tools/check_tb_races.py` has 0 candidates.

The build runs once; locally, the first run takes about 40 seconds, and subsequent runs take only a few seconds.
