# Draining, isolation, and state retention in a low-power controller

[日本語](README.ja.md)

Control a small circuit that accepts operations in the order of drain, state save, isolation, stop, resume, and state restore. This is an operational model in RTL, not a simulation of UPF, actual power supplies, or clock gating cells.

## Order of drain, isolation, retention, and resume

Drain accepted operations, then save, isolate, and stop; maintain isolation after resume until initialization and restoration are complete.

```mermaid
stateDiagram-v2
  accTitle: Order of drain, isolation, retention, and resume
  accDescr: Drain accepted operations, then save, isolate, and stop, maintain isolation after resume until initialization and restoration are complete.
  [*] --> ON
  ON --> DRAIN: sleep_req
  DRAIN --> SAVE: Completion of accepted operations
  SAVE --> ISO: Save according to the retention policy
  ISO --> OFF: Model power shutdown after isolation
  OFF --> WAKE: wake_req
  WAKE --> RESTORE: Power resume and initialization
  RESTORE --> ON: Normal operation after restoration
```

This is an operational model on the RTL. The configuration does not stop the actual clock, nor does it run UPF or actual power cells.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Before stopping | Suppress new requests and drain | Reception, completion, and saved values |
| OFF | Isolate internal X to prevent leakage and set to 0 | result, isolation |
| Recovery | Restore according to the retain acceptance policy | Results with and without retention |

## Operational specification

During normal operation, it accepts 8-bit values one by one, and after LATENCY wait clocks, completes the addition at LATENCY+1 from the acceptance edge. The arithmetic result wraps around in 8 bits. When sleep_req goes high, it stops accepting new requests, completes the accepted operations, and then proceeds to save.

Retain saves the state when sleep_req is accepted. Even if the input changes during the stop, the retention policy for that stop is not changed. Enable isolation, then deassert power_good, and set internal states during OFF to X. Fix the external result to 0 via isolation.

Accept wake_req while OFF. Maintain isolation after power recovery, and return to normal operation after internal initialization and restoration of retained values. If retain=0, the result is 0. clock_enable indicates 0 while OFF, but the actual clock is not stopped; it is implemented as a behavioral model including control that operates continuously. On reset, return to the normal state and result 0, and discard retained values.

## Checks

Python generates acceptance per clock, completion, isolation, power/clock enable, sleep_ack, and external results based on the expected completion time of the operation, retained values, and power control specifications. Cross-check all outputs in SystemVerilog; fail if isolation is removed while OFF or if X leaks.

Fixed cases include: executing sleep, suppressing new acceptance, with/without retention, retention changes during halt, wake-up, and reset during the halt sequence. Retain is scheduled only on the acceptance edge of sleep_req, and inverted during drain, save, and halt. Do not pass erroneous implementations that read retain at the save time. Random verification varies addend data, retention policy, sleep with pending operations, and reset.

[Requirements catalog](requirements.json) lists 4 requirements and 10 targets. Count acceptance, completion, and halt clocks. The four mutations are: halt skipping drain, failure to restore saved values, isolation release while OFF, and new acceptance during DRAIN.

## Execution and scope

```sh
python3 examples/local-power/run.py
python3 examples/local-power/run.py --profile nightly
python3 -m unittest discover -s examples/local-power/tests -v
```

Run using Icarus 4-value simulation handling X, in accordance with [Shared procedure](../local-common/README.md). Two configurations: `latency1` and `latency3`; smoke: 24 runs × 1 seed; nightly: 200 runs × 3 seeds. One random operation is a pair of operation and stop/resume; checks is the number of vectors per clock. JUnit reports 14/18 cases.

The example excludes supply voltage, isolation and retention cells, level shifters, UPF consistency, physical clock stopping, wake-up timing, and low-power sign-off. Do not treat model pass as the result of power-aware verification. Multiple power domains and X injection generated from the power intent table are handled by [Example of multiple power domains](../local-power-domains/README.md); clock gating is handled by [Clock gating example](../local-clock-gating/README.md).
