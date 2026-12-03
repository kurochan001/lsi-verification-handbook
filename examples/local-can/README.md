# Comparing three CAN 2.0A controller nodes with a bit-level model

[日本語](README.ja.md)

CAN (Controller Area Network) is a communication method in which multiple nodes share a single bus, and frames with smaller identifiers win contention. The protocol covers the frame format, loss of arbitration, error signaling, error counting and bus-off, and bit synchronization between nodes with different clocks. In this material, three controllers with the standard format (11-bit identifier) are connected, the clock frequencies are varied slightly, and the bit sequences appearing on the bus and the reports from each node are cross-checked against a bit-level reference model.

[Verification procedure for automotive LSI](../../docs/method/automotive-verification.md) states that bus standards such as CAN are "not covered in this material". This example covers part A of CAN 2.0 among those parts. Compliance with ISO 11898, CAN FD, extended format (29-bit identifier), and the physical layer (transceivers, termination, electrical characteristics) are out of scope. The source is the publicly available Bosch CAN Specification 2.0, and the body text is not copied. Section numbers are consolidated in [End](#reference-materials), and the degree of matching is also described.

## Circuit under test

[`can_node.sv`](rtl/can_node.sv) is a controller with one transmit buffer and a receive output. On the bus, 0 is dominant and 1 is recessive.

| Pins | Direction | Description |
| --- | --- | --- |
| `can_rx`, `can_tx` | Input, output | Bus values and the values output by this node |
| `tx_valid`, `tx_ready`, `tx_id`, `tx_rtr`, `tx_dlc`, `tx_data` | Input (`tx_ready` is output) | Transmit request. `tx_data` is the first byte, bits 63–56 |
| `tx_done` | Output | A one-clock pulse indicating successful transmission |
| `rx_valid`, `rx_id`, `rx_rtr`, `rx_dlc`, `rx_data` | Output | Received frame Does not output frames it transmitted |
| `err_valid`, `err_code` | Output | Detected error 1 bit, 2 stuffing, 3 CRC, 4 format, 5 ACK, 6 overload condition |
| `arb_lost`, `sync_kind` | Output | Lost arbitration / synchronization type (1 hard sync, 2 bit extension, 3 bit compression) |
| `tec`, `rec`, `mode` | Output | Transmit/receive error counters and status (0 error active, 1 error passive, 2 bus off) |

The implemented rules are as follows.

- **Frame**: SOF, an 11-bit identifier, RTR, two reserved bits, a 4-bit length code, 0–8 data bytes, a 15-bit CRC, the CRC delimiter, the ACK slot, the ACK delimiter, a 7-bit EOF, and a 3-bit intermission. Data frames with a length code of 9 or higher are treated as 8 bytes. Remote frames carry no data.
- **Bit stuffing**: From SOF through the CRC sequence, insert a bit of the opposite polarity immediately after five consecutive bits of the same value. Inserted bits are counted toward the next five bits. If the last five bits of the CRC field are the same value, insert another after them.
- **CRC**: The generator polynomial is `0x4599` (15 bits), applied to the bits excluding stuffing from SOF to the end of data.
- **Contention**: During transmission of the identifier and RTR, the transmitter that outputs recessive and reads dominant switches to reception without error and retransmits after the bus becomes free.
- **Error detection**: bit errors (driven and sampled bits differ), stuff errors (six identical bits), CRC errors, form errors (a dominant bit in the CRC delimiter, ACK delimiter, EOF, or error delimiter), and ACK errors (a recessive ACK slot). Only CRC errors assert a flag starting from the bit following the ACK delimiter.
- **Error notification method**: An error-active node asserts a flag of 6 dominant bits, and an error-passive node asserts a flag of 6 recessive bits. Passive flags wait until reading the same value for 6 consecutive bits. Thereafter, wait until reading one bit of recessive, and after a total of 8 bits of delimiter, proceed to the intermission.
- **Counter**: A transmission-side error increments the transmit counter by 8, and a reception-side error increments the receive counter by 1. If the receiver reads dominant immediately after the flag, it increments by 8 further. If recessive is read during transmission of the active flag, increment by 8 and retransmit the flag. On successful transmission, decrement the transmit counter by 1. On successful reception (when ACK is sent and read), decrement the receive counter by 1, and if it exceeds 127, set it to 127.
- **Two cases where the counter is not incremented**: An error-passive transmitter detects an ACK error and sees no dominant bit during its passive error flag. When a recessive stuffing bit is transmitted and a dominant bit is read during identifier transmission.
- **Error-passive and bus-off**: When either counter is 128 or greater, it is in the error-passive state. The type of flag is determined by the state before counting that error. An error-passive node waits for 8 bits during the intermission following the last frame it transmitted, then transmits. At a transmit error count of 256 or more, the node goes bus-off. It returns with the counter reset to zero after 128 occurrences of 11 consecutive recessive bits.
- **Bus participation**: After reset, do not transmit or receive until reading 11 consecutive recessive bits.
- **Overload condition**: Respond to dominant bits in the first and second bits of the intermission, the last bit of the receiver's EOF, and the last bit of the delimiter with a dominant 6-bit flag without changing the counter. The controller never initiates an overload frame on its own.
- **Bit timing**: One clock is one time quantum, and one bit is `1 + TSEG1 + TSEG2` quanta. Sample after `TSEG1`. Align the start of the bit to a recessive-to-dominant edge when the bus is idle, during suspension, or on the third bit of intermission (hard synchronization). On other edges, it stretches or shrinks bits up to the `SJW` (resynchronization). The receiver synchronizes at most once per bit, and only when the previous sample was recessive. It does not follow delayed edges when it is driving dominant.

Differences from the specification and unimplemented features are as follows.

- It does not implement the additional count when dominant persists for a long time after the flag (at the 14th bit, and every 8 bits thereafter).
- If the transmitter sends a recessive bit in the CRC delimiter, ACK delimiter, or EOF and reads back a dominant bit, it reports a form error. Under the specification's classification this is also a bit error. The counter increments in the same manner.
- There is one transmit buffer, which holds the data until transmission succeeds. No transmission cancellation, receive filters, receive buffer overflow, or timestamping.
- Recovery from bus-off occurs automatically when conditions are met. Bus-off recovery does not wait for a software request.

## Verification environment

[`can_tb.sv`](tb/can_tb.sv) connects three nodes to a wired-AND bus.

- **Clock**: The clocks of the three nodes have slightly different periods. `skew8`: reference, 0.8% slow, 0.8% fast; `skew5-late`: 0.5% slow, 0.5% fast, reference. The phases are not aligned either.
- **Bus inspection**: The testbench converts the bus edge intervals into a sequence of "how many dominant bits, how many recessive bits" (runs) by dividing by the nominal bit time and rounding, without relying on how any node reads the bus. Compare this one by one with the model's expectations. Ignore gaps smaller than 1 bit when the outputs of the two nodes swap. Only runs of at least 32 bits allow a difference of up to 1/32 of their length. An example is the roughly 1,400 bits needed to recover from bus-off. This tolerance exceeds the 0.8% clock difference.
- **Inspection of node reports**: for each node, compare received frames, error types, bit positions at which arbitration was lost, and successful transmission counts, in order. At the end of each scenario, check for unconsumed reports and compare every node's counters and state with the model.
- **Mutation methods**: There are three types. Make the bus dominant, make only the value read by one node dominant, or make it recessive. Specify by the bit number counted from the first dominant bit of the scenario, starting 0.1 bit after the beginning of that bit and continuing for 1 bit (or multiple bits if specified). 0.1 bit is a value aligned with the delay of the synchronization stage at the node input.
- **Node disconnection**: Hold the node reset to create a state where it is not on the bus (a scenario where no one responds with ACK).

The disturbance position is determined by the nominal time, so positions exceeding 12 bits from the last bus edge are rejected when creating the script. With a clock difference of 0.8%, advancing by 12 bits results in a shift of approximately 0.1 bits. It falls within the margin to the sample point (0.2 bits or more).

The testbench reads the node's internal state at the following three points.

- Coverage conditions (e.g., staff bit read, suspended state).
- Check that "edges in a state where a frame header can arrive are hard-sync rather than re-sync" (`CAN_SYNC`).
- Record of the position lost in the contention.

## Expected values: bit-level model

[`model.py`](model.py) advances three nodes and the bus, one bit per step. Determine the values each node outputs, compute the bus value (logical AND of all nodes), and advance each node's state using the value it read. There are no concepts of clock, time quantum, or synchronization. The RTL must reach the same bit sequence using three clocks of different frequencies and resynchronization.

The model predicts the bus run for each scenario, the sequence of reports from each node, and the counter and state at the end of the scenario. For corrupted scenarios, provide the corrupted bits to the model and advance using the same rules.

Separate the points that can be considered independent from those that cannot.

- **Independent points**: The notation is different. The model holds a list of bit sequences, and the CRC is recalculated from the entire sequence. The RTL consists of one-bit registers. Bus checks are performed using the rows measured by the testbench, not the node reception results. The CRC is calculated in two ways—using the shift register equation and polynomial long division (division)—to verify consistency. The bit sequence of the frame with identifier 0 and no data is compared with the manually derived sequence.
- **Non-independent points**: The model and RTL are written by the same person using the same interpretation of the specification. Misinterpretations of the specification occur in both. The example has not been checked against external implementations, published example frames, or conformance tests.

## Scenario

The fixed scenarios are divided into two cases, totaling 35. All targets are met using only fixed scenarios, without relying on random scenarios.

`protocol` (27 scenarios, approximately 2,800 bits):

| Description | Scenario |
| --- | --- |
| Frame | 8 bytes, 0 bytes, remote, length code 12, stuffing after the CRC field, 3 consecutive transmissions from the same node |
| Contention | 3 nodes simultaneously (2 nodes lose sequentially by identifier), data with the same identifier and remote, request to another node during transmission, node with 2 requests |
| Errors (none verified up to retransmission) | The transmitter misreads its own dominant bit, the receiver misses a stuff bit, the receiver detects a CRC error, and errors occur in the CRC delimiter, ACK delimiter, third EOF bit, or final EOF bit (receiver and transmitter). |
| Overload condition | The 1st and 2nd bits of the intermission Treat the dominant bit at the 3rd bit position as the start of the frame |
| Flag and delimiter | Disrupt the transmitter's flag, disrupt the receiver's flag, the 2nd bit and the last bit of the error delimiter |
| When the counter is not incremented | Change the recessive stuff bit in the identifier to dominant |
| Others | The transmitter cannot read SOF |

`confinement` (8 scenarios, approximately 4,600 bits)

| Description | Scenario |
| --- | --- |
| Bus participation | A node that releases the bus at the end of the error flag can sample only 10 recessive bits before the next transmission. The node does not acknowledge that transmission. It joins after observing 11 recessive bits following the next error flag. |
| No ACK | A transmitter with no counterpart becomes error passive after 16 attempts and stops at 128. It continues transmitting across the suspend and succeeds, becoming 127 when the counterpart returns. |
| Only one receiver | If that receiver has a CRC error, no one returns an ACK |
| Bus-off | Repeat 32 consecutive misreads on the transmitter side to reach 256. After returning from 128 recessive 11-bit sequences, transmit the held frame |
| Receiver error passive | Disturb the receiver's error flag for 16 bit times to drive its error counter above 128. On the next error, output a passive flag without corrupting other nodes' frames. Returns to 127 with normal reception |

In each random scenario (`random-seed<N>`), one to three nodes request one or two frames each. Inject a single disturbance in 60% of the scenarios. The position and type of disturbance are selected by random number; those that enter error passive or bus-off are reselected after being tested in the model first. Smoke uses 1 seed and 10 scenarios; nightly uses 3 seeds and 20 scenarios each.

For handshaking, the following two are included in fixed scenarios. A state where `tx_ready` is asserted without any request, and a state where subsequent requests are continuously issued while the buffer is full.

## Check label

| Label | Description |
| --- | --- |
| `CAN_RUN` | The bus run value or length differs from the model |
| `CAN_RX`, `CAN_ERR`, `CAN_LOST`, `CAN_DONE` | Differences in received frames, error types, positions lost in contention, number of successful transmissions, or non-delivery |
| `CAN_STATE` | The counter or state at the end of the scenario is different |
| `CAN_END` | Unrequested reports or runs remain, requests remain, the bus remains dominant |
| `CAN_SYNC` | Extended bits on its own delayed dominant edge / resynchronized in a state where a frame header could arrive |
| `CAN_RESET`, `CAN_UNKNOWN` | Output during reset differs from the specification / output or bus is X |
| `CAN_TIMEOUT` | The expected run does not appear even after waiting 4,000 bits (a label distinct from test mismatch) |

## Requirements and goals

[`requirements.json`](requirements.json) lists 8 requirements and 36 targets. In both configurations, it requires reaching all 36 targets in normal execution.

| Requirement | Goals |
| --- | --- |
| `CAN-FRAME` | 0 bytes, 8 bytes, length code 9 or higher, remote, continuous transmission |
| `CAN-STUFF` | Dominant stuffing, recessive stuffing, and stuffing after the CRC field |
| `CAN-ARBITRATION` | Losing by identifier, losing by RTR, contention among three nodes, and retransmission after losing |
| `CAN-ERROR` | Five types of errors, overload conditions, errors during flag transmission, stuffing errors in the identifier, and retransmission after an error |
| `CAN-COUNTERS` | Decreases on successful transmission, decreases on successful reception, resets to 127, increases by 8 on a dominant bit immediately after the flag, and does not increase on an ACK error |
| `CAN-CONFINEMENT` | Error passive, passive flag, suspend, bus off, and recovery |
| `CAN-TIMING` | Hard synchronization, bit stretching, and bit shrinking |
| `CAN-HOST` | State without a request, and requests while the buffer is full |

## Deliberate implementation faults

Select 10 types of errors with `MUTATION`. For each, execute in a fixed case where the error manifests and verify that it fails with the expected label in two configurations (20 items).

| ID | Fault | Case | Label |
| --- | --- | --- | --- |
| 1 | The transmitter sends the same value for 6 bits before stuffing. | `protocol` | `CAN_RUN` |
| 2 | The CRC polynomial differs by 1 bit (both in transmission and reception). | `protocol` | `CAN_RUN` |
| 3 | Returns an ACK even if the CRC does not match. | `confinement` | `CAN_RUN` |
| 4 | Continues to transmit even after losing a contention. | `protocol` | `CAN_RUN` |
| 5 | Increments by 1 instead of 8 due to a transmission error. | `protocol` | `CAN_STATE` |
| 6 | Outputs an active flag even in error passive state. | `confinement` | `CAN_RUN` |
| 7 | Does not suspend. | `confinement` | `CAN_RUN` |
| 8 | Does not resynchronize (hardware synchronization only) | `protocol` | `CAN_RUN` |
| 9 | Does not decrement the receive counter on successful reception | `protocol` | `CAN_STATE` |
| 10 | Returns from bus-off after reading recessive 11 bits only once | `confinement` | `CAN_RUN` |

Item 2: Communication between nodes succeeds because all three nodes use the same incorrect polynomial Detection is performed by comparing with the bus bit sequence expected by the model Fault 3 does not appear in the three-node scenario because another receiver returns an ACK. Detected in scenarios with only one receiver Item 8: Detected in this environment due to clock differences

## Configuration and counts

| Configuration | `TSEG1` / `TSEG2` / `SJW` | Sample points | Clock difference |
| --- | --- | --- | --- |
| `skew8` | 13 / 6 / 4 | 70 % | Node 1 is 0.8% slower, Node 2 is 0.8% faster |
| `skew5-late` | 14 / 5 / 3 | 75 % | Node 0 is 0.5% slower, Node 1 is 0.5% faster |

Both are 1 bit per 20 quanta. The commonly cited formula `SJW ÷ (2 × 10 × time quanta per bit)` estimates the clock-frequency mismatch that resynchronization can absorb. It gives 1.0% and 0.75%, respectively. The test difference is within that range. This expression itself is not cross-checked against the specification body.

JUnit reports 28 smoke cases and 32 nightly cases. Per configuration: 2 fixed, 1 random (3 for nightly), 10 mutations, and 1 for requirement and target judgment.

## Run the example

Run the commands from the repository root with Python 3.10 or later and Icarus Verilog.

```sh
python3 examples/local-can/run.py --out artifacts/local-can
python3 examples/local-can/run.py --profile nightly --seed 17 --out artifacts/local-can-nightly
python3 examples/local-can/run.py --configuration skew8 --demo-bug 5 --out artifacts/local-can-bug5
python3 -m unittest discover -s examples/local-can/tests
```

`--demo-bug 1..10` is for injecting errors into normal cases and verifying that the exit code becomes 1. The output destination retains `manifest.json`, `vectors.txt`, `simulation.log`, `wave.vcd`, `result.json` per case, `coverage.json`, `summary.json`, and `junit.xml`. The waveform includes the bus, values read from the outputs of three nodes, noise, and reports from each node. The clock and internal nodes are not included.

There are 22 self-tests. Model unit tests check two CRC computations, hand-derived bit sequences, bit-stuffing and destuffing, arbitration order, the counter stopping at 128 without ACK, bus-off after 32 occurrences and recovery after 128, and the counter rules. Plan tests check seed reproducibility, mutation-to-case mapping, row counts, and rejection of excessive perturbations. Runs on the actual RTL check all configurations and their evidence. Changing one expected value must produce the designated failure label.

## Verification scope and limitations

- **We have not verified the restriction by resynchronization jump width.** All runs pass even if a mutation corrects the entire phase error without limiting the correction to `SJW` (see the recorded results below). Bus runs are rounded to nominal bit times for comparison, so differences of 1 to 2 quanta are not visible. Perturbations that create edges in the middle of a bit are not prepared because they would not match the 1-bit unit model.
- Bit-timing tests cover the two configurations with the specified 0.8% and 0.5% clock offsets. We have not verified the limit of allowable difference, the optimality of sample points, or edges caused by noise. The three nodes have zero wire delay. The only delay modeled is the two clocks in the input synchronizer.
- The model and RTL were written by the same person. The results have not been checked against an external implementation, published example frames, or the ISO 16845 conformance tests. This is not a verification of conformance to CAN 2.0 or interoperability.
- Corruptions are injected one bit at a time, with one or two per scenario being the center. Additional counting for scenarios where a dominant bit follows a flag is not implemented, and such scenarios are absent.
- Overload frames are only output as a response. Runs with more than two consecutive overload frames have not been checked.
- The directed scenarios omit a second error after an error-passive receiver sends a passive error flag, and a dominant bit during bus-off that restarts the 11-bit count.
- In a single-clock-domain synchronous circuit, the reset is asynchronous. It does not handle reset deassertion synchronization, clock stop, or low-power sleep and wake-up.
- It does not handle LIN, automotive Ethernet, and CAN FD listed in the automotive procedure.

## Verification record

Executed on 2026-11-21 with Python 3.13 and Icarus Verilog 14.0 development version (`ca6b8d3`). Results are from macOS arm64; not executed on Linux or kirimasim.

- Smoke (seeds 17 and 3, seed 99 for `skew5-late` only) and nightly (seeds 17–19, 41–43) passed. JUnit has 28 and 32 items; the target is 36/36 for both configurations. All 20 items of the 10 mutation types were detected with the expected labels in both configurations.
- 22 self-tests passed.
- The RTL produced zero warnings with Verilator 5.052 `--lint-only -Wall`, for the default and `skew5-late` parameters, and for any of `MUTATION` 1, 4, and 8. `tools/check_tb_races.py` has zero candidates.
- In the initial run, the model and RTL matched in all fixed scenarios. Subsequent checks modified only the testbench and model side (counting the time nodes detach); the RTL rules were not changed.

In addition to existing mutations, 16 small errors were injected into the working copy of the RTL and applied to all smoke cases.

| Result | Injected errors |
| --- | --- |
| Failed from the start (12) | Restore the counter to 126 instead of 127, signal reception at the end of EOF, restrict the overload condition to the first bit of intermission, treat the last delimiter bit as a form error too, add 8 to the transmitter’s count as well for a dominant bit immediately after a flag, remove the ACK-error exception, exclude RTR from arbitration, count a stuff error in the identifier as well, shorten suspension to 7 bits, ignore stuffing after the CRC sequence, skip restarting the count when a flag is disturbed, and let the transmitter use the end of EOF as an overload condition too |
| Added checks and scenarios, resulting in 3 failures | Follow the delayed edge of the node's own dominant output (added `CAN_SYNC`), omit hard synchronization on the third intermission bit (same check), or allow joining after 10 bits (added a joining scenario) |
| Remains passing (1 item) | Do not truncate phase shift with `SJW` |

The one surviving mutation does change observable behavior. As stated in the first item of the above "verification scope and remaining restrictions," this is an error that cannot be seen in this environment.

<a id="参考にした資料"></a>

## Reference materials

- Robert Bosch GmbH, CAN Specification Version 2.0, 1991. Targeted Part A. Referenced frame format (Section 3), encoding and bit stuffing (Section 5), error detection and notification (Section 6), counters and bus-off (Section 7), and bit timing (Section 8). The section numbers were recalled from memory and have not been checked against the specification text. Did not copy the rule text; wrote it in my own words for the above 'target circuit'.
- The formula for clock difference absorbable by resynchronization is widely cited in CAN bit timing explanations. The source document has not been identified, so the claim remains unchecked.
