# Randomized verification of ready/valid transfers

[日本語](README.ja.md)

An example of verifying a buffer placed between the transmitter and receiver with wait states (backpressure). Verify valid and data hold during wait, simultaneous transmission and reception, loss, duplication, out-of-order delivery, and discard and recovery during reset. It operates with Python and Icarus Verilog.

## 1. Communication and circuit specifications

| Signal | Direction | Meaning |
| --- | --- | --- |
| `s_valid`, `s_data` | Transmitter to buffer | Data to transmit and valid indication |
| `s_ready` | Buffer to transmitter | State in which input can be accepted |
| `m_valid`, `m_data` | Buffer to receiver | Data and valid signal presented to the receiver |
| `m_ready` | Receiver to buffer | State in which output can be accepted |

At each rising edge of the common clock, the input transfers only if `s_valid && s_ready` holds, and the output transfers only if `m_valid && m_ready` holds. Once the transmitter asserts valid, it holds valid and data until accepted. The receiver may change ready freely. Outputs once each in the order in which data is accepted.

![Example output waveform for ready/valid. E2 and E3 hold A, and E4 accepts A and E5 accepts B](../../docs/figures/ready-valid-hold.svg)

This example shows output-side behavior while reset is inactive. Distinguish the number of rising edges from the number of transfers, and read that the same A is continuously presented while waiting. The diagram is illustrative. It does not plot the saved VCD or specify data values during invalid cycles.

The explanatory circuit defines the following operations.

- The buffer has four configurations: depth 1 or 3, and data width 8 or 16. There is no bypass that passes input from an empty state to the receiver on the same edge.
- Input can be accepted if there is space. Even when full, if output is received on the same edge, input is accepted and swapped.
- While output is valid and the receiver is waiting, m_valid and m_data are held. The value of m_data during invalid periods is unspecified.
- Synchronous reset discards data in the buffer on the rising edge. Input and output on that edge are not counted as transfers. Unaccepted offers from the transmitter can also be canceled by reset.
- `s_ready` has a combinational path from `m_ready`. When connecting upstream and downstream circuits, include this dependency and check for timing and loop presence.

The ready/valid explanation referenced [Charles Eric LaForest's design documentation](https://fpgacpu.ca/fpga/handshake.html). The above specifications—data retention, capacity, replacement when full, and reset—are to be verified in this circuit. This does not cover conformance verification of the entire AXI/AXI4-Stream, nor does it handle additional information such as packet boundaries or IDs.

```mermaid
flowchart LR
  S["Transmitter: Hold valid and data until acceptance"] -- "s_valid / s_data" --> B["ready/valid buffer"]
  B -- "s_ready" --> S
  B -- "m_valid / m_data" --> D["Receiver: Randomize ready"]
  D -- "m_ready" --> B
  I["Data accepted at the input"] --> Q["Independent reference queue"]
  Q --> C["Compare order, values, and transfer counts"]
  O["Data received at the output"] --> C
```

## 2. Stimulus and checker

Ensure boundaries and mandatory goals with fixed tests, and vary transmission intervals, receive waits, data, and reset history with seeded random sequences. The input generator calculates valid and data hold times when the transmitter is stalled, based on the specification's occupancy. Since DUT internal signals and execution results are not used, all clock inputs can be saved before execution.

The SystemVerilog checker holds accepted data in an independent linear queue. It does not reference the DUT's pointer, memory, or occupancy count. It compares ready, valid, presented data, and the transmitter's held data before the rising edge, and compares the output state and held data after NBA updates. It fails immediately if the DUT's ready differs from the specification.

| Checks | Pass criteria |
| --- | --- |
| Missing, duplicate, and ordering | The data received at the output matches the head of the reference queue, and the presence or absence of output matches the expected state. |
| Holding while waiting. | Holds the output valid and data. The transmitter also holds unaccepted data. |
| Simultaneous transmission and reception | Distinguish between data received first and new input, including replacement from a full buffer |
| Continuous transfer | Receive over consecutive clocks and maintain order even when the pointer wraps around |
| Reset | Count discarded data in the buffer toward the discard count and correctly receive new data after release |
| Complete | Make the receiver ready at the end and drain, including unaccepted pending data No remaining data or pending presentations |

At each clock, cross-check **Accepted count equals received count plus reset discard count plus remaining data count**. At termination, request zero remaining data, and cross-check the log's `ACCOUNTING` with the planned value calculated by Python from the input sequence. Distinguish between data accepted before reset and then discarded, and data that the sender presented but the receiver had not yet accepted.

## 3. Mandatory objectives and judgment per configuration

Define the following objectives in `requirements.json`.

| Category | Number of objectives |
| --- | --- |
| Occupied state × s_valid × m_ready | Four objectives each for empty, full, and intermediate states. Depth 1 excludes the four intermediate targets |
| Received representative data | Three targets: zero, all ones, and an alternating pattern |
| Wait and resume | Three targets: input wait, output wait, and reception resume |
| Transfer | Four targets: simultaneous send/receive, replacement when full, continuous reception, and drain |
| Reset | Four targets: empty, data present, output wait, and recovery |
| Loop | Two targets: acceptance and reception at depths of at least twice the depth |
| Complete | One target: drain all data |

Depth 1 is **8 requests, 25 targets**, depth 3 is **9 requests, 29 targets**. Exclude intermediate occupied states at depth 1 by recording reasons. Independently evaluate the four configurations including width; do not supplement with observations from other configurations.

Emit an observation only after the comparison for that cycle passes. Count it only if the entire positive case completes. Observations from mutation cases do not count toward achieving normal functionality. Unmet mandatory objectives cause regression testing to fail. These are selected functional objectives, not measurements from SVA or covergroup databases.

## 4. Run locally

Prepare Python 3.10 or later and Icarus Verilog's `iverilog` and `vvp`, and execute from the repository root.

```sh
python3 examples/local-stream/run.py --depth 3 --width 8
python3 -m unittest discover -s examples/local-stream/tests -v
python3 examples/local-stream/run.py --depth 1 --width 16 --profile nightly --seed 73
```

Smoke runs one boundary case, one random seed with 200 cycles, three mutation cases, and a mandatory-target check, giving **6 JUnit tests per configuration**. Nightly expands random testing to three seeds with 2,000 cycles each, giving **8 JUnit tests per configuration**. Initial reset and final drain are not included in the random cycle count.

`--cycles` specifies the random cycle count for 1 seed, and `--seed` specifies the starting seed. Due to input hold and receive wait states, the cycle count and transfer count do not match. For exact reproducibility, cross-check all saved inputs, source hashes, and tool versions. `--out` does not overwrite existing directories.

The runner extends the FIFO example and uses the process execution and termination judgment processing of the IRQ example. Keep not only `local-stream` but also the entire `examples` set.

## 5. Verify detection capability with intentional defects

| `--demo-bug` | Defects | Expected detection label |
| --- | --- | --- |
| 1 | Overwrite the leading data while waiting for reception | `STREAM_STABILITY` |
| 2 | Do not store input data during simultaneous transmission and reception when full | `STREAM_DATA` |
| 3 | Re-present received data without releasing it | `STREAM_VALID` |

Even in normal regression testing, three types of mutations must be executed separately and detected by the specified comparison. The following is a demo that introduces defects into normal cases to cause CI failure.

```sh
python3 examples/local-stream/run.py --demo-bug 2
```

This demo exits with code 1 and reflects normal-case failures to JUnit. Surviving mutations cause failure; build failure, timeout, unrelated anomalies, and exits without completion records are judgment errors. Normal cases missing transfer-count matching records are also treated as errors.

The runner's 13 tests cover four configurations, mutations, reproducible inputs, missed goals, exclusion of mutation runs from coverage, missing transfer counts, sender stability violations, unknown valid and corrupted data, and protection against overwriting evidence.

## 6. Execution and evidence per configuration

Execute 4 configurations of depth 1/3 × width 8/16, one configuration each with `--depth` and `--width`. Failures can be selected with `--demo-bug 1/2/3`, and seeds with `--seed`. The runner returns a non-zero exit code for failures, and JUnit is used for result display.

Save manifests, all inputs and planned transfer counts, source hashes, tool versions, build results, per-case inputs/logs/VCD waveforms, targets/unmet/exclusions, and aggregates/JUnit to the output destination (default `artifacts/stream-local-timestamp/`).

## 7. Run results

On 2026-10-26, we verified 13 tests and all four nightly configurations with Python 3.14.7 and an Icarus Verilog 14.0 development build. Each configuration achieved 25/25 or 29/29 targets, and detected 3 types of mutations. Nightly runs seeds 17 through 19, each for 2,000 cycles.

On 2026-10-26, smoke tests for 4 configurations succeeded in the Icarus Verilog 11.0 environment. Using the saved `summary.json` and `manifest.json`, coverage targets of 25/25 or 29/29 were met, 3 types of mutations were detected, and completion of the planned 5 cases was confirmed.

The number of transferred boundary cases was: depth 1: 23 accepted, 22 received, 1 reset-dropped; depth 3: 51 accepted, 48 received, 3 reset-dropped. For both widths 8 and 16, the planned values matched the logs.

This covers the scope confirmed by finite simulation. This does not include results from liveness proofs involving arbitrary infinite waits or transfers across asynchronous clock domains. When deploying to products, cross-check the data width, depth, additional information, handling of reset-dropped data, and timing and bandwidth specifications. Also refer to [Randomized verification](../../docs/method/constrained-random-verification.md) and [Continuous regression](../../docs/method/continuous-regression.md).
