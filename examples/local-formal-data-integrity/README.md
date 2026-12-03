# An unbounded data integrity proof by tracking an arbitrary item

[日本語](README.ja.md)

For FIFOs and streams, check that every accepted item emerges once, unchanged, and in order. The method of comparing against a reference queue that remembers all entered data is straightforward, but the state space grows large, and formal verification tends to remain bounded-depth checking (bounded verification) up to a finite depth. [FIFO formal example](../local-fifo-formal/README.md) proves control unboundedly, but data is checked with a bounded depth of 10.

This material proves the same property for all input sequences by tracking only one piece of data at a time. The three targets are the existing [Synchronous FIFO](../local-fifo/README.md) and [AXI4-Stream FIFO](../local-axis/README.md), plus a small width converter included in this example. Additionally, errors found and not found by this method are verified using circuits with injected errors.

For the overall formal verification workflow, see [Formal verification procedure](../../docs/method/formal-verification.md).

## Method for tracking a single data item

```mermaid
flowchart LR
  T["Tag: arbitrary constant"] --> S{"The accepted data has the same value as the tag, and is selected"}
  S -- Yes --> A["Start tracking: record the count of items currently being tracked"]
  A --> P{"One data item has been output"}
  P -- "Still tracking items" --> D["Decrement the count by one"] --> P
  P -- "Zero preceding items" --> C["Check whether the output data matches the tag"]
```

The proof wrapper has only the following three items.

- **Tag**: The value of the data to track. With any constant declared in `anyconst`, the tool examines all values.
- **Selection**: Whether to track data that has been accepted when its value matches the tag. With any input declared in `anyseq`, which item to track is also arbitrary when data with the same value arrives consecutively.
- **Position counter**: The number of data items that have been accepted before the tracked data and have not yet emerged. At the start of tracking, it is determined from the number of in-flight items counted by the interface.

Each time data emerges, the position counter is decremented by one, and when it reaches zero, the emerging data is checked to ensure it matches the tag. Since the tag value, the target to track, and the number of items preceding it are all arbitrary, a single proof covers all values and all positions of data. There is no need to remember all data as in a reference queue; the wrapper state consists only of the in-flight count and the counter.

This single check detects the following error.

| Fault | Reason for detection |
| --- | --- |
| Content changes | Data at position 0 differs from the tag |
| Previous data is missing | The tracked item emerges one position too early, so a different item is output at position zero. |
| Previous data is duplicated | At position 0, duplicated data appears |
| Order is swapped | At position 0, different data appears |

Errors where the tracked data itself is missing or duplicated are found in the case of tracking the next data. This is because which data to track is arbitrary.

Since it has a position counter, checks on the number of items counted at the interface are also included.

| Properties | Description |
| --- | --- |
| `ap_content` | When the tracked data is output, its value is the same as the tag. |
| `ap_no_spurious` | When the number of items in the queue is zero, no data is output. |
| `ap_no_overflow` | Data is not accepted beyond the capacity. |
| `ap_available` | If the number of items in the queue is not zero, data is shown at the output. |

`ap_available` is a property distinct from tracking. We verify why it is necessary with [Undetected errors](#errors-found-and-errors-not-found).

## Target circuit

| Target | RTL | Data to track | Location |
| --- | --- | --- | --- |
| Synchronous FIFO | Existing [`sync_fifo.sv`](../local-fifo/rtl/sync_fifo.sv). 3-stage and 12-stage, 8-bit | 1 word | Number of preceding words |
| AXI4-Stream FIFO | Existing [`axis_packet_fifo.sv`](../local-axis/rtl/axis_packet_fifo.sv). 2-beat and 4-beat | 1-beat of 37 bits combining TLAST, TKEEP, and TDATA | Number of preceding beats |
| Width converter | [`width_downsizer.sv`](rtl/width_downsizer.sv) of this material 16 bits to two 8-bit halves | 16-bit 1 word | Number of preceding beats and which half of the word |

The two existing RTLs are loaded as-is without modification. The existing [Example of width conversion](../local-width-converter/README.md) is a circuit that splits one AXI4-Lite transaction into two; since it is not a stream, this material introduces a new stream width converter.

The width conversion specification is as follows.

- The input is 16 bits and the output is 8 bits, both using valid/ready handshaking.
- One word is output in the order of the lower half followed by the upper half.
- Only one word can be held. The next word is accepted in the cycle when the upper half is output.
- The held word is always shown on the output (`m_valid`).

A synchronous FIFO outputs data in the cycle following the accepted read. An AXI4-Stream FIFO accepts one input even when full, provided one output occurs in the same cycle. Both use wrappers whose checks are aligned with the circuit specifications.

## Methods to reach internal states

Inductive proofs require a relationship between the wrapper state and the circuit's internal state (auxiliary invariants). For example, "the tracked data resides at the address advanced by the position counter from the read pointer." Without this, induction fails starting from unreachable states (e.g., tracking while memory contents differ from tags).

SystemVerilog allows viewing internal signals via `bind` or hierarchical references, but the fixed version of open-source Yosys cannot read either. Therefore, the runner processes them in the following order using a Yosys script.

1. Read the design and set parameters.
2. Flatten the hierarchy and expand memories into registers.
3. Connect the wiring starting with `x_` in the wrapper to the internal registers of the circuit using `connect`.

This avoids adding observation ports to the existing RTL. The names of the signals to connect are in [`run.py`](run.py)'s `REGISTERS`, and a self-test verifies that they match the wrapper declaration.

Wiring that is forgotten to be connected becomes an undriven arbitrary input. In that case, the auxiliary invariant does not hold, and the proof fails. With the connections removed, the base case failed for all three targets (see [Verification record](#verification-record) below).

Prove each auxiliary invariant as `assert`. None is introduced as an assumption (`assume`). The only assumption is that the first cycle is reset.

| Target | Auxiliary invariants |
| --- | --- |
| Synchronous FIFO | `ai_count` (occupancy equals the number of outstanding items), `ai_pointer` (relationship between the two pointers and occupancy), and `ai_slot` (address and contents of the tracked item) |
| AXI4-Stream FIFO | The same three |
| Width converter | `ai_state` (remaining beat count from the held state and phase) and `ai_slot` (the tracked word is held and its phase is correct) |

## Task

There is one configuration; targets, depth, and enabled checks are switched via task-level parameters. There are 26 tasks in total.

| Type | Task | Count | Description |
| --- | --- | --- | --- |
| Proof | `fifo3`, `fifo12`, `axis2`, `axis4`, and `width` `-integrity-proof` | 5 | Prove four properties and auxiliary invariants unboundedly using k-induction (depth 4) |
| Reachability | `fifo3`, `axis4`, and `width` `-tracking-cover` | 3 | Reach situations such as starting tracking, waiting for previous data, and outputting tracked data |
| Detection of mutations | `-detect-mutationN` | 14 | Counterexamples to expected properties appear in circuits with injected errors |
| Record what the search did not find | `fifo12-bound10-misses-mutation2` and others | 4 | Record conditions under which a circuit with injected errors passes as passing |

The synchronous FIFO and AXI4-Stream FIFO each have five cover goals, and the width converter has four. In AXI4-Stream, reach is achieved up to tracking beats where TLAST is 1 and TKEEP covers only a portion. Width conversion includes cases where tracking starts in the cycle the last half of the previous word is output, and cases where the upper half is delayed.

<a id="見つかる誤りと見つからない誤り"></a>

## Errors found and errors not found

For mutation detection, auxiliary invariants are removed, and bounded verification (depth 24) is performed using only four properties. The 'Step' in the table is the length of the counterexample.

| Target | Mutation | Fault | Violated properties | Step |
| --- | --- | --- | --- | --- |
| FIFO | 1 | The least significant bit of the read data is inverted | `ap_content` | 4 |
| FIFO | 2 | Writes overwrite old data even when full | `ap_no_overflow` | 6 |
| FIFO | 3 | Reset is ineffective if the occupancy count is not zero | `ap_no_spurious` | 2 |
| AXI4-Stream | 1 | TLAST always becomes 0 | `ap_content` | 3 |
| AXI4-Stream | 2 | TKEEP always becomes all bits 1 | `ap_content` | 3 |
| AXI4-Stream | 3 | The least significant bit of TDATA is inverted | `ap_content` | 3 |
| AXI4-Stream | 4 | Accepts data even when full | `ap_no_overflow` | 6 |
| Width converter | 1 | Output the first half in reverse order | `ap_content` | 3 |
| Width converter | 2 | Accept the next word before the upper half is output | `ap_no_overflow` | 4 |
| Width converter | 3 | Do not advance the phase while the next word is waiting, and output the lower half twice | `ap_content` | 4 |
| Width converter | 4 | Only words whose low half is all ones differ, by one bit in the high half. | `ap_content` | 4 |
| Width converter | 5 | Do not show words where the lower half is 0 in the output | `ap_available` | 3 |
| Width converter | 6 | Discard words with the same value as the word just sent | `ap_available` | 5 |

Mutations 4 and 6 are errors that occur only for specific values. Random data rarely hits this condition. The formal tool can choose any constant tag, so it quickly finds a short counterexample.

Even with `ap_available` removed, mutations 1–4 and 6 of width conversion, and all mutations of FIFO and AXI4-Stream are found in one of the remaining three properties (mutation 6 of width conversion is `ap_no_overflow`, step 5). The only one not found is mutation 5 of width conversion.

The conditions that pass are recorded in the following four tasks. In all cases, the circuit with the error injected passes execution.

| Task | Fault | Reason for passing | Method for finding |
| --- | --- | --- | --- |
| `fifo12-bound10-misses-mutation2` | Overwrite of the 12-stage FIFO | A bounded check of depth 10 cannot fill the 12-stage FIFO | Set the depth sufficiently (`fifo12-detect-mutation2`, step 15). Verify that a circuit without errors is independent of depth (`fifo12-integrity-proof`). |
| `axis4-data-only-misses-mutation1` | TLAST is always 0. | When comparing only TDATA, an unbounded proof holds. | Include TLAST and TKEEP in the data to track (`axis4-detect-mutation1`). |
| `axis4-data-only-misses-mutation2` | TKEEP is always all bits 1. | As above | Same as above (`axis4-detect-mutation2`). |
| `width-tracking-only-misses-mutation5` | Do not output a certain word. | If no data comes out, 'data is correct when it comes out' is not violated. The three properties of the trace can be proven unboundedly. | Add the property `ap_available` that shows the held data (`width-detect-mutation5`). |

The following table summarizes what tracking one data item can establish and what remains unverified.

- **Things that can be determined**: Content, order, duplication, and omission of the data that comes out. This also includes errors depending on values or positions.
- **Things that cannot be determined if they are not included in the scope of tracking**: Errors in fields that are not compared (TLAST, TKEEP, etc.).
- **Things that cannot be determined by tracing alone**: Errors where data does not appear In this material, the circuit presents the held data in the same cycle, so the safety property `ap_available` was verified. Circuits that can stall need properties with a deadline ([Completion deadline example](../local-progress/README.md)) or a proof of liveness ([Example of fairness](../local-liveness/README.md)).
- **Outside the properties checked in this example**: Values of occupancy or full/empty outputs, output hold during cycles with no reads, and outputs immediately after reset. The FIFO formal example proves the control behavior of a synchronous FIFO.

### Comparison with the FIFO formal example

| | Data checking of [FIFO formal example](../local-fifo-formal/README.md) | This material |
| --- | --- | --- |
| Comparison target | Reference queue that stores all data | Tag and position counter for any single data item |
| Scope of checking | Bounded checking up to depth 10 (`data-bmc`) | All input sequences (k-induction) |
| Circuit depth | 1-stage and 3-stage | 3-stage and 12-stage |
| Internal state | Do not observe | Connect memory and pointers with auxiliary invariants |
| Meaning of pass | No counterexample within 10 cycles from reset | No counterexample at any point after reset |

Bounded checking can be written without seeing the internal state and yields counterexamples quickly. On the other hand, it does not find errors that require a sequence longer than the depth. For the overwrite fault in the 12-entry FIFO, the bounded check passes at depth 10. The first counterexample occurs at step 15. As the circuit depth increases, the required depth and execution time also increase (about 33 seconds to search for this counterexample). The single-item tracking and induction proof took only seconds even at 12 stages. The proof does not depend on the pipeline depth. Instead, writing invariants about the internal state is laborious.

## Independent expected results

[`model.py`](model.py) is a Python model written from the specification description without viewing the SystemVerilog, for width conversion and tracking checks. Halving the width to 1 bit allows enumerating all reachable states. The self-test verifies that the following points match the table above.

- A circuit without errors does not violate any property in any reachable state.
- Mutations 1 through 6 violate the properties listed in the table in the shortest sequence.
- Mutation 5 does not violate the three properties excluding `ap_available` in any state.

No such independent model is placed for the synchronous FIFO and the AXI4-Stream FIFO. These two expectations are the names of the properties listed in the table and the verification results of existing examples for each circuit.

## Run the example

Use the fixed version of [Shared formal verification procedure](../local-formal-common/README.md) with Yosys, SBY, and Z3.

```sh
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-formal-data-integrity/run.py --out artifacts/formal-data-integrity
python3 examples/local-formal-data-integrity/run.py --task width-integrity-proof --out artifacts/formal-data-integrity-width
python3 examples/local-formal-data-integrity/model.py
python3 -m unittest discover -s examples/local-formal-data-integrity/tests -v
```

`--bound` (default 24, 8–64) is the depth for mutation detection and reachability. The proof depth (4) and the task for recording at depth 10 remain unchanged. `--timeout` (default 300 seconds) is the per-task upper limit. `--demo-bug 1..4` inserts a mutation into the proof for the four-beat AXI4-Stream FIFO and checks that the proof fails. The self-test does not launch the tool; it verifies consistency among the plan, wrapper, connection scripts, model, and the table in this document.

## Evidence

For each task, it leaves the SBY working directory, a list of actually compiled properties (`inventory`), waveforms of counterexamples and reachability examples, and their witness files. Overall, it leaves `manifest.json` (input hash), `summary.json`, and `junit.xml`. A discrepancy between the plan and the property list or parameter settings fails the run, even when the properties actually checked are proved.

## Requirement

[`requirements.json`](requirements.json) is a requirement for 4, mapping each of the 26 tasks to one requirement.

| Requirement | Description | Task |
| --- | --- | --- |
| `DI-INTEGRITY` | Any accepted item emerges exactly once, unchanged, after all items accepted before it. Expose the held data. | 5 |
| `DI-REACH` | Reachable to the situation targeted by the proof. | 3 |
| `DI-DETECT` | Counterexamples to expected properties appear in circuits with injected errors | 14 |
| `DI-LIMITS` | Record conditions not found as pass for the circuit with errors injected. | 4 |

## Verification scope and limitations

- This is single-clock, two-value verification. X, asynchronous clocks, and metastability are not handled.
- The proven sizes are: 3-deep and 12-deep (8-bit) for the synchronous FIFO, 2-beat and 4-beat for the AXI4-Stream FIFO, and width conversion from 16-bit to 8-bit. Other sizes have not been executed.
- Liveness (that it will eventually occur) has not been proven. Verification was limited to showing the held data in the same cycle. The proof makes no forward-progress guarantee when the output side does not continue to provide ready.
- Acceptance for the synchronous FIFO is determined by the circuit's own full and empty output signals. These properties miss an implementation that keeps full asserted and never accepts data.
- The AXI4-Stream checks track packet boundaries only through the value of TLAST. Packet-level properties (such as not being split mid-stream) are not handled. Not cross-checked against the AXI4-Stream specification.
- The method to connect to internal state depends on the flattened signal names. Changing RTL register names breaks the connection, causing proof failure (not pass). Memory is expanded into registers, so it is not suitable for large memories.
- The width conversion is a small circuit for instructional purposes; no simulation testbench is provided. Verification is performed using formal methods and exhaustive state-space exploration of a model reduced to 1 bit.
- Properties violated during mutation detection are indicated by the solver with the shortest counterexample. There are also mutations where multiple properties are violated at the same length (width conversion mutation 6: `ap_available` and `ap_no_overflow`).

<a id="確認記録"></a>

## Verification record

Executed on 2026-11-21 with macOS arm64, Python 3.14, YoWASP version of Yosys 0.70 and SBY, and Z3 4.15.3.

- All 26 tasks produced the expected results (5 proofs, 3 reachability, 14 mutation detections, 4 non-finding records). The total execution time was approximately 85 seconds, of which approximately 33 seconds were for `fifo12-detect-mutation2`.
- Proofs with auxiliary invariants removed failed at the induction step for all three targets (`fifo3`, `axis4`, `width`), and no conclusion was reached.
- Proofs with internal state connections removed failed at the base case for all three targets because auxiliary invariants were violated.
- Mutation detection for `ap_available` is as described in the previous section.
- All 14 self-tests succeeded. `rtl/width_downsizer.sv` with Verilator 5.052 using `-Wall` produced no warnings for mutations 0 through 6.

The following three items are additional executions not included in the plan. We did not run this example on Linux or with kirimasim. It uses formal verification only and requires no simulator.

## Primary sources

- [SBY documentation (Verilog formal extension)](https://yosyshq.readthedocs.io/projects/sby/en/latest/verilog.html): Meaning of `anyconst` and `anyseq`.
- [Yosys command documentation](https://yosyshq.readthedocs.io/projects/yosys/en/latest/cmd_ref.html): `flatten`, `memory_map`, `connect`.
- [Formal verification procedure](../../docs/method/formal-verification.md): Prove auxiliary invariants without assuming them; distinguish between bounded verification and proof.

The method of tracking any single data item is a widely used approach in formal verification; no specific literature text or figures are cited.
