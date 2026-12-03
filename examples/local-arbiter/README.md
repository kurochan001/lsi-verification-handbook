# Verifying a round-robin arbiter

[日本語](README.ja.md)

This example verifies an arbiter that selects one of several requesters. It checks mutual exclusion, stability of the selected requester while waiting for acceptance, acceptance order, and fairness. The three configurations of 2, 3, and 4 requesters are executed using Python and Icarus Verilog. Commercial tools are not required.

## 1. Arbitration specification

| Signal | Meaning |
| --- | --- |
| `req[N-1:0]` | Requests from each requester. Unaccepted requests hold 1. |
| `grant[N-1:0]` | A one-hot signal indicating the selected requester, or 0 if no request. |
| `ready` | The state in which the receiver can accept at that clock. |
| `rst_n` | Synchronous active-low reset |

Accepts only requests where `grant[i] && ready` holds on the clock rising edge. Presenting a grant alone does not constitute acceptance. The requestor does not deassert an unaccepted req and allows cancellation via reset. If req is kept high after acceptance, it is treated as a subsequent new request.

The initial priority position is requestor 0. If the selection is not fixed, it rotates sequentially from that position to select the first request. After accepting a request, give the next requester in rotation priority and retain that position while no requests are pending. This is a round-robin arbiter with equal weights, not fixed-priority or weighted arbitration.

Once `ready=0` is latched in one clock cycle, grant is held until the request is accepted. The selection is not changed even if another requester appears midway. Reset initializes the priority position and selection hold, and cancels unaccepted requests. The reset edge is not counted as an acceptance.

```mermaid
flowchart LR
  R["req: held until accepted"] --> A["Round-robin priority, with the selected requester held during a stall"]
  A --> G["grant: at most one requester"]
  D["Receiver ready"] --> H["Accepted when grant AND ready"]
  G --> H
  H --> P["Advance the priority pointer to the requester after the one just accepted"]
  P --> A
```

This example handles arbitration of synchronized requests only. The data path, mid-packet occupation, QoS/weight/priority changes, and asynchronous inputs are separate verification targets.

## 2. Fairness conditions and latency

Checks that a requester that continuously issues requests **Waits for acceptance of other requesters up to N−1 times, and is accepted within the N-th acceptance opportunity including itself** An acceptance opportunity is a clock cycle in which reset is not asserted, a request is present, and ready is 1. A failure is also separately triggered when a request is present but no grant is issued.

When the receiver stalls, acceptance opportunities themselves disappear, so this is not confused with waiting in terms of actual clock cycles. If ready remains 1 throughout the duration of a request, the above corresponds to a maximum wait of N cycles, but the same real-time upper limit is not applied to environments that allow arbitrarily long stalls.

| Record template | Meaning |
| --- | --- |
| `opportunities` / `accepted` | Acceptance opportunities and the actual number of acceptances. A requirement for both to match. |
| `SERVICE count` | The number of acceptances per requestor. Cross-checking the total against the overall number of acceptances. |
| `max_service_wait` | Maximum number of grant opportunities, including one's own grant, for completed requests. N or less. |
| `max_wall` | Maximum cycle wait from request presentation. Includes waiting for reception stop and requests cancelled later. |
| `cancelled` | Number of ungranted requests cancelled by reset. |

While ungranted, if grants to other requesters reach N, declare a fairness violation at that point. End after granting all requests; do not pass by simply ignoring remaining requests. Distinguish cancellation by reset from granting.

In diagnostic cases where the receiver is stopped, set ready to 0 to wait for a long time, and finally cancel with a reset. Confirm zero acceptance opportunities, zero acceptances, and long actual cycle waits. Success in this case means the stop condition was identified; it is not used as evidence for fairness verification or coverage of normal functionality.

## 3. Checker and mandatory goals

The RTL searches cyclically from its current priority position. The reference model computes the expected order by rotating the list of requesters. It does not refer to internal DUT positions or locks. Separately, run a fairness monitor that counts waits per requester.

On every cycle, check that grant is known, selects at most one requester and only one with an active request, stays stable while stalled, and follows the expected order. Also monitor request holding on the transmitter side. Record the grant immediately before the acceptance edge, before the priority position changes as a result of acceptance.

| Mandatory objective | Count |
| --- | --- |
| All-request mask × ready | 2^N × 2 |
| Acceptance per requestor | N |
| Rotation of acceptance order to the adjacent requestor | N |
| Waiting for reception, arrival of a new request, resumption | 3 |
| Reset and recovery of idle/unaccepted requests | 3 |
| Under full contention, check that every requester is accepted within a window of N accepted transfers. | 2 |
| Clearance of the last request | 1 |

There are seven requirements. The two-, three-, and four-requester configurations have 21, 31, and 49 coverage targets respectively. Generate denominators for each configuration from `requirements.json`, and do not supplement with observations from other configurations.

The fixed test of request mask × ready uses the priority position immediately after reset. This does not mean that the full Cartesian product of priority position, request mask, and lock state has been covered. Verify continuous contention, new requests while waiting, random history, and reset separately.

Output observations after comparison in that cycle, and aggregate only if the entire normal case completes. Do not use mutation and stall-diagnosis observations to achieve normal functionality. This measures selected functional goals, not values from the SVA or covergroup DB.

## 4. Run locally

Prepare Python 3.10 or later and Icarus Verilog's `iverilog` and `vvp`, and execute from the repository root.

```sh
python3 examples/local-arbiter/run.py --ports 3
python3 -m unittest discover -s examples/local-arbiter/tests -v
python3 examples/local-arbiter/run.py --ports 4 --profile nightly --seed 73
```

The smoke profile runs one boundary case, one random seed with 200 cycles, three mutation cases, one stall diagnostic, and a mandatory-target check, giving **7 JUnit tests per configuration**. The nightly profile expands random testing to 3 seeds with 2,000 cycles each, giving **9 JUnit tests per configuration**. Initial reset and the final request clearance are not included in the random cycle count.

The input generator calculates the retention of unaccepted requests from the specification's acceptance order and pre-saves all inputs independent of the DUT. Inputs can be selected with `--seed` and `--cycles`. For exact reproduction, cross-check all inputs, source hash, and tool version. An existing directory specified by `--out` will not be overwritten.

The runner extends the FIFO example and utilizes the process execution and termination judgment processing of the IRQ example. Keep the `examples` set.

## 5. Intentional defects and checker self-verification

| `--demo-bug` | Defects | Detection labels in normal regression |
| --- | --- | --- |
| 1 | Simultaneous grant to multiple requests | `ARB_ONEHOT` |
| 2 | Re-select while ignoring held pending selections | `ARB_STABILITY` |
| 3 | Remains fixed at priority position 0 even after acceptance | `ARB_ORDER` |

Execute three types of mutations separately even in normal regression, and require detection. Next is a demo that introduces defects into normal cases and verifies exit code 1 and JUnit failure.

```sh
python3 examples/local-arbiter/run.py --demo-bug 3
```

Fixed-priority mutations typically stop early due to order violations. In dedicated self-checking, disable only the order checker, continue receiving while holding requests, and also verify that the fairness monitor detects starvation at `ARB_FAIRNESS`. This disabling is used only in the explicit configuration within unit tests and is not used in normal regression.

The 13 self-tests cover three configurations, three mutation types, reproducibility of seeds and inputs, detection of a stalled receiver, an independent fairness check, illegal withdrawal of a request, missing acceptance or wait records, missed mandatory targets, abnormal exits and protection against overwriting evidence. Do not treat timeouts or irrelevant anomalies as successful mutation detection.

## 6. Execution and evidence per configuration

Execute each of the 3 configurations for requestors 2, 3, and 4 one by one using `--ports`. Failures can be selected with `--demo-bug 1/2/3`, and seeds with `--seed`. The runner returns a non-zero exit code for failures, and JUnit is used for result display.

The output directory (default `artifacts/arbiter-local-timestamp/`) holds the configuration, complete inputs, planned cases, source hashes, tool versions, and builds. It also contains each case's inputs, logs, VCDs, acceptance counts, wait times, and results, plus requirement and coverage summaries and JUnit. Treat normal cases lacking records in `SERVICE` and `METRICS` as errors.

## 7. Run results

On 2026-10-26, confirmed 13 tests and all 3 nightly configurations using Python 3.14.7 and Icarus Verilog 14.0 development version. The three configurations reached 21 of 21, 31 of 31, and 49 of 49 goals, respectively. The tests detected three mutation types. Nightly runs seeds 17 through 19, each for 2,000 cycles. For the stall diagnosis, the actual cycle wait was 9/13/17, and both the acceptance opportunities and acceptance counts were all 0.

On 2026-10-26, smoke tests for 3 configurations succeeded even in the Icarus Verilog 11.0 environment; the saved evidence confirmed 21/21, 31/31, and 49/49 targets, 3 types of mutations, the stall diagnosis, and completion of the planned 6 cases.

For boundary cases, the acceptance counts were 19/40/85 for 2/3/4 requestors, and the maximum acceptance opportunity wait was 2/3/4. For the stall diagnosis, both the acceptance opportunities and acceptance counts were 0, and the actual cycle wait was 9/13/17.

Finite simulation checks these cases. It does not prove liveness for arbitrary infinite sequences of requests. In the product, cross-check the fairness scheme, acceptance conditions, cancellation, occupancy period, and load and environmental progression conditions against the specification. Also refer to [Performance, load, and progress inspection](../../docs/method/verification-gap-review.md#7-performance-load-and-progress) and [Progress of formal verification](../../docs/method/formal-verification.md#2-build-a-proof-plan-from-requirements).

Fixed the issue where the testbench did not read the `+WAVE` passed by the runner during the overall review on 2026-10-27, resulting in no VCD being generated. Added inspection of VCD files and headers for all cases to the per-configuration verification of the 13 tests. This fix was verified locally.
