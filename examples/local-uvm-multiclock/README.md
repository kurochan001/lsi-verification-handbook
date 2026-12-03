# A top-level UVM environment with multiple clocks and independent resets

[日本語](README.ja.md)

Coordinate the transmitter and receiver, which operate on independent clocks, from a single top-level virtual sequence. Verify that even with a reset on only one side, accepted requests are cancelled and responses from before the reset are not accepted after the reset. This is the next exercise after [Single-clock agent coordination](../local-uvm-coordination/README.md) and [Child environments and top-level RAL](../local-uvm-hierarchy/README.md).

## 1. Circuit contract

`reset_mailbox` is a bundled-data req/ack circuit that holds at most one in-flight request at a time. When `src_valid && src_ready` is accepted on the transmitter side and `dst_valid && dst_ready` is established on the receiver side, the same ID and `src_data ^ 8'h3c` are observed as completion. The ID is metadata for tracking during verification and is not reused across resets during execution.

| Condition | Required behavior |
| --- | --- |
| Receiver in wait state | Hold valid, ID, and data |
| Assert one or both resets | Discard the entire channel and cancel in-flight requests Do not resume stale responses |
| Deassert the local reset | Synchronize in two stages in each domain to raise `up` |
| Return both ends | Deassert the channel reset synchronously in each domain, synchronize the peer's `up`, and then resume transfers |

The specification does not hold incomplete requests at reset for later retransmission. Request acceptance, normal completion, and cancellation are counted separately.

The transmitter's recovery is checked at the port. `ap_channel_release` requires that `src_ready` does not go high until `dst_up` is observed for 2 edges after the transmitter clock has passed 2 edges following the channel reset deassertion. The driver does not wait for `up` but presents valid immediately after deassertion.

The receiver's deassertion appears at the port only when the transmitter is sufficiently faster than the receiver. In that case, the request arrives before the completion of deassertion, so omitting deassertion causes `dst_valid` to go high earlier. Under clock condition 2, `ap_receiver_release` verifies that a request accepted after reset release cannot complete before the receiver's fifth clock edge. Mutation 6 that omits deassertion becomes `MC_CHANNEL` under this condition, and passes regression under clock conditions 0 and 1.

The `src_seen` gate does not appear at any terminal regardless of the clock ratio. [Formal verification](formal/mailbox_formal.sv) uses k-induction to show that whenever `present` is asserted, `src_seen[1]` must also be asserted, even when clocks and resets can vary freely. Therefore, the value of `dst_valid` does not change depending on the presence or absence of this gate. [Self-tests](tests/test_formal.py) also checks that acceptance and completion are reachable and that breaking the chain makes the proof fail. Even a way to break the goal while satisfying all auxiliary invariants, it fails at the goal assertion. This is a proof of the logical model and does not include physical metastability. Review the receiver's deassertion circuitry using structural review and CDC/RDC analysis.

<a id="2-環境と観測時刻"></a>

## 2. Environment and observation time

```mermaid
flowchart LR
  accTitle: Multi-clock UVM observation and cancellation
  accDescr: The top-level sequence drives the transmit, receive-ready, and individual-reset agents. Each monitor records actual acceptance and reset times, and the scoreboard manages expected values by time and reset epoch.
  V["Top-level virtual sequence"] --> S["Transmit agent<br/>src_clk"]
  V --> D["Receive-side ready agent<br/>dst_clk"]
  V --> R["Individual reset agent"]
  S --> M["mailbox DUT"]
  D --> M
  R --> M
  S -. "Acceptance time, ID, and input" .-> B["Time-ordered scoreboard<br/> expected values and reset generation"]
  D -. "Completion time, ID, and output" .-> B
  R -. "Actual reset transition" .-> B
```

Each monitor saves the actual edge time to a new observation object before notification. The scoreboard waits for 3ns, which is longer than the maximum notification delay of 2ns, and processes in time order. At the same time, the order is reset, transmission acceptance, and reception completion. This wait time is a design for the fixed notification delay in this example, not a general synchronization mechanism for handling unlimited delays.

With normal transfers alone, the observation interval is sufficiently longer than the notification delay, so the notification order and time order do not swap. Therefore, two guided scenarios are included.

| Scenario | Observation order | Notification order | Correct processing | When processing in arrival order |
| --- | --- | --- | --- | --- |
| Sender reset 0.5ns after completion | Completion → reset | Reset → completion | Count completions | Misjudge as a cancelled response and `MC_STALE` |
| Reset the receiver 0.5 ns after acceptance | Acceptance → reset | Reset → acceptance | Accept and cancel | Cancellation fails, followed by `MC_COUNTS` at the next acceptance |

Python requires that both swaps appear in the normal run notification log. The order processed by the scoreboard must match the observation sequence sorted independently by time, and the same processing order is required even for the two configurations where source/destination notification delays are swapped. A scoreboard that processes in arrival order detects this with two diagnostic scenarios that vary the scenario order.

Simultaneous-time observations do not occur in this example's stimulus. The protocol allows one outstanding request and waits for the acknowledgment to synchronize, so acceptance and completion cannot occur at the same time. The simultaneous-time processing rules are in the scoreboard implementation, but they have not been verified in execution.

![Example: completion observed at 100ns, reset observed at 100.5ns. Notifications are handled in completion-first order even if reset arrives first](../../docs/figures/observation-order.svg)

The figure is an explanatory example with accepted requests. With a completion notification delay of 2 ns and a reset notification of 0.5 ns, the arrival order is reversed. Return to the observation time, process, and verify that requests completed before reset are not re-counted as cancelled. The values are not excerpts from saved waveforms.

Advance the generation on reset assertion, and collectively cancel the expected values, acceptance times, and generations. Responses for cancelled IDs or unknown IDs are `MC_STALE`. At all observation times, inspect the following ledger.

`accepted = completed + cancelled + outstanding`

The Python side also reconstructs the same contract independently from the raw `MC_OBS` and `MC_ISSUED` records. Issuing stimulus alone is not counted as acceptance; it is cross-checked against the actual handshake.

## 3. Run the example

Obtain Accellera UVM 2020.3.2 using [Preparation of the basic UVM example](../local-uvm/README.md#library-preparation) before running. Python 3.10 or later, POSIX, Verilator 5.052, a C++20 compiler, and make are required.

```sh
python3 examples/local-uvm/setup_uvm.py --out artifacts/toolchains/uvm-library
python3 examples/local-uvm-multiclock/run.py \
  --uvm-home artifacts/toolchains/uvm-library/1800.2-2020.3.2 \
  --out artifacts/uvm-multiclock
```

If UVM is already prepared, skip the acquisition and specify the actual location via `--uvm-home`. Increase the normal seed count from 1 to 3 and the additional request count from 40 to 160 via `--profile nightly`. Existing directories are not overwritten.

| Configuration and judgment | Description |
| --- | --- |
| Clock condition 0 | src period 6ns, dst period 10ns, phase difference 0. Including cases where positive edges coincide. |
| Clock condition 1 | src period 10ns, dst period 6ns, dst start phase 1ns |
| Clock condition 2 | src period 4ns, dst period 30ns. A request arrives before the receiving side has left reset |
| Notification order | Two configurations that swap the source/destination notification delays of 1.5 ns and 2 ns. The reset notification delay is 0.5 ns. |
| Reset test | Transmitter only, receiver only, release from both ends with transmitter first, release from both ends with receiver first, two guided scenarios |
| Normal execution | 6 configurations × seed. Per run: `21+added_requirements` accepted, `16+added_requirements` completed, five canceled, six generations, and zero outstanding |
| Mutation | Detected in all 6 configurations: data corruption (`MC_DATA`), ignoring peer reset (`MC_STALE`), bypassing local deassertion (`MC_RELEASE`), bypassing channel deassertion, omitting wait for peer `up` (both `MC_CHANNEL`). Detect `MC_CHANNEL` bypass of receiver-side channel deassertion with configuration 2 of clock condition 2 |
| Diagnostic of checks | Detect source observation stop, reset observation stop, fault injection into hold checks, and two types of arrival-order processing across all 6 configurations |

JUnit reports 73 smoke passes and 91 nightly passes. For the 10 native SVA cover items, cross-check labels, sources, hierarchy, DB record counts, and action counts, requiring reachability in all normal executions. Also verify the UVM version, completed item count, 0 ERROR/FATAL, and 2 WARNINGs regarding known DPI disabling. Save logs, VCD, coverage DB, hashes of UVM sources, and scheduled versus actual results.

## 4. Out of scope

Schedule reset changes at half-integer nanoseconds and clock edges at integer nanoseconds, preventing reset and clock events from racing at the same simulation time. Both clocks are always running, and there is at most one pending request. The tests cover a limited set of clock stops, IDs, phases, and ratios. They do not exercise timestamp wraparound.

RTL and logic simulation alone cannot establish the effects of physical metastability, compliance with bundled-data arrival constraints, MTBF, CDC/RDC structural correctness, or reset recovery and removal timing. During implementation, synchronizer attributes/placement, timing constraints, and CDC/RDC analysis are verified separately. See also [Reviewing verification scope](../../docs/method/verification-gap-review.md#4-cdcrdc-and-clock-control).
