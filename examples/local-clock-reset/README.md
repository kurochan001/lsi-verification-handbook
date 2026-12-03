# Clock stopping, restarting, and reset control

[日本語](README.ja.md)

This is a new teaching material that connects the control on the always-active clock side with a simple arithmetic unit on the stoppable clock side. Drain the in-flight operations before stopping, do not accept requests while stopped, and verify that operations can be processed after resuming.

## Sequence of stop and deassertion of reset

Stop accepting new work and drain pending operations. After the clock stops, resume accepting work only once the clock has restarted and reset has been synchronously deasserted.

```mermaid
stateDiagram-v2
  accTitle: Sequence of stop and deassertion of reset
  accDescr: Stop accepting new work and drain pending operations. After the clock stops, resume accepting work only once the clock has restarted and reset has been synchronously deasserted.
  [*] --> RUN
  RUN --> DRAIN: Stop request
  DRAIN --> STOP: Completion of accepted operations
  STOP --> WAKE: Resume clock with wake
  WAKE --> RUN: Verify deassertion of reset
```

The figure shows the normal stop and resume flow. The asynchronous reset is asserted separately. Synchronous deassertion cannot advance while the clock is stopped.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Processing during the stop | Complete accepted operations and stop | Results and completion count |
| During clock stop | The number of rising edges of work_clk does not increase | Observation of the actual clock |
| Reset deassertion during stop | No acceptance until two or three stages of synchronization complete after resumption | Deassertion state and resumption |

## Clock and reset contract

Gate control updates on the falling edge of the always-on clock. The test also counts rising edges of the actual `work_clk`. Require the edge count to remain fixed while the clock is stopped and to increase as expected while it runs. Stops accepting new requests from the time the stop request is received, and completes already accepted operations. Processing time is four work clocks.

Assert the ALU reset asynchronously; release it through a two- or three-stage synchronizer on the working clock. If asserted and released during a stop, the reset release does not proceed until the clock resumes. WAKE suppresses new requests until release is complete. Stopping without reset holds the result. Reset clears the result and completion count and discards pending work.

The always-active side and the ALU side share the same clock source during periods when not stopped. Control inputs are changed by the testbench during the low phase of the clock. This is not an example for verifying the capture of arbitrary asynchronous pulses or the RDC structure in general.

## Tests and how to run them

Each configuration requires ten targets. These cover stopping while busy or idle, requests while stopped, holding the result, reset while stopped and waiting for release, reset during operation, and computation after restart. Compare acceptance, stopping, release, results, and completion counts against the Python reference model.

The four mutations are: stop before drain, bypassing release synchronization, result loss upon restart, and erroneous acceptance simultaneous with a stop request.

```sh
python3 examples/local-clock-reset/run.py --out artifacts/clock-reset
python3 examples/local-clock-reset/run.py --profile nightly
python3 -m unittest discover -s examples/local-clock-reset/tests -v
```

Use [Shared procedure](../local-common/README.md). In addition to the directed cases, smoke runs 24 compute, stall, and resume operations. Nightly runs 160 with each of three seeds. The total JUnit count for the two configurations is 14/18. The VCD saves both the always-on clock and the work clock.

It is a digital behavioral model. Verification of actual ICG cells, glitches, metastability, recovery/removal, clock skew, STA, static CDC/RDC, and UPF is required separately. The clock gate circuit is handled in [Clock gating example](../local-clock-gating/README.md); the procedure for structural CDC/RDC analysis is handled in [Example of structural analysis for CDC/RDC](../local-cdc-structural/README.md). Passing this example does not replace those physical guarantees.
