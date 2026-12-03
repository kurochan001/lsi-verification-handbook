# Timeouts, late responses, and recovery

[日本語](README.ja.md)

This is a teaching material that verifies response stalling, timeouts, late-arriving responses, and subsequent transactions using tagged request/response wrappers. This example uses a custom lower-level interface. AXI transaction cancellation and retry are outside its scope.

## Handling of expired and stale responses

Count the timeout after the lower layer accepts, return only the current tag to the upper layer, and discard stale responses after expiration.

```mermaid
flowchart TD
  accTitle: Handling of expired and stale responses
  accDescr: Count the timeout after the lower layer accepts, return only the current tag to the upper layer, and discard stale responses after expiration.
  Q["Hold upper-layer requests"] --> A["Lower layer accepts request: Start timeout measurement"] --> W{"Response for the current tag within the timeout period?"}
  W -- "Yes: Prioritize timeout boundary" --> N["Retain normal responses upstream"]
  W -- "No: expired" --> E["Retain error responses upstream"]
  L["Delayed response for old tag"] --> D["Accept and discard"]
  T["Tags 1 through 15 are in use"] --> Z["Stop accepting new requests, resume with coordinated reset"]
```

Expiration does not cancel lower-layer transactions. The figure groups the processing steps. The next request cannot start until the upstream interface accepts the response.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Before lower-priority acceptance | Do not start the timeout | VALID and request hold |
| Same edge as the deadline | Prioritize the correct response for the current tag | Deadline boundary |
| Tag exhaustion | Do not reuse; stop | Recovery after a reset that includes the downstream device |

## Timeout and tag rules

Hold one upper request and pass it to the lower, and count 4/8 clocks from **After the lower accepts the request**. There is no timeout while the downstream interface is waiting to accept the request.

If the response for the current tag arrives by the deadline, it is a normal completion. Prioritize the correct response on the same edge as the deadline. Expired responses return error=1 and result=0 to the upper layer. The response is also held until the upper layer's READY, and new requests are not accepted. Do not treat the lower request as nonexistent; accept and discard stale tags that arrive later.

The textbook uses a 4-bit sequence number 1–15 on the 16-bit tag port. 0 is not used. **Do not reuse old tags after one round; stop new requests after reaching 15**. Resuming requires a coordinated reset that discards outstanding responses in both the wrapper and the downstream device. Resetting only the wrapper and returning the sequence number while stale responses remain is out of contract.

The lower layer in this example is a model that provides responses from the testbench. When replacing the lower layer with actual AXI, a separate design is required that includes completion, isolation, and ID reuse of accepted transactions.

## Checks

Python records acceptance time, deadlines, uncompleted requests, and results to hold for the upper layer, generating outputs every clock cycle. Compare VALID/READY, tags, data, errors, and drop pulses in SV.

Include normal responses, lower-layer acceptance waiting, upper-layer response waiting, timeouts, delayed responses during response holding, stale responses while waiting for new requests, normal responses at deadline boundaries, tag exhaustion, and recovery after cooperative reset in the fixed cases. Random verification modifies data, injection of normal/no-response and stale responses, and acceptance/response waiting. When sequence numbers are exhausted, discard the downstream model's outstanding state too. Never inject an old-epoch response into the next epoch.

[Requirements catalog](requirements.json) has 3 requests and 10 targets. Cross-check acceptance, completion, timeout, and discard of stale responses. The four mutations accept a stale tag, shift the deadline by one clock, force the tag to zero, or lose an upstream response by failing to wait for READY. A stale response alone does not count as a detection. The run must terminate abnormally with the designated checker diagnostic.

## Run the example

```sh
python3 examples/local-recovery/run.py
python3 examples/local-recovery/run.py --profile nightly
python3 -m unittest discover -s examples/local-recovery/tests -v
```

Use [Shared procedure](../local-common/README.md). Two configurations: `timeout4` and `timeout8`; smoke is 32 requests × 1 seed; nightly is 300 × 3 seeds. The additional clock for coordinated reset during fixed tests and sequence exhaustion is separate from iterations. The checks count is the number of clock-by-clock vectors processed. JUnit reports 14 or 18 cases, depending on the profile.

The example does not establish safe cancellation for arbitrary downstream devices, behavior with responses that survive reset, unbounded liveness, or recovery on physical hardware. This is a teaching material that specifies the conditions for delayed responses, tag lifetime, and resumption first.
