# Checking outstanding counts, latency, and measurement intervals with a performance monitor

[日本語](README.ja.md)

A circuit that tracks tagged requests and responses, counts the outstanding transaction count (accepted but incomplete requests), completion count, maximum latency, completion count within the measurement interval, and elapsed cycles. Separately verify not only the average performance but also the maximum wait, simultaneous incomplete requests, measurement interval boundaries, and invalid responses.

## Measurement relationship

```mermaid
flowchart LR
  accTitle: Performance monitor measurement path
  accDescr: Hold the request tag and elapsed cycles, and update latency and completion count using the response tag.
  Q["Request <br/>valid, tag"] --> O["Elapsed cycles until the incomplete slot <br/>saturates"]
  R["Response <br/>valid, tag"] --> C["Mapping"]
  O --> C
  C --> L["Latency<br/>elapsed value limited to 255"]
  L --> M["Completion count, maximum value"]
  L --> W["Measurement interval<br/>done, cycles, max"]
  S["start / stop"] --> W
```

The figure shows the measurement configuration mapped by tag. This is not a figure reproducing the bus protocol or arbitration scheme.

## Specification

- Holds up to `SLOTS` requests simultaneously. Valid tags are 0 to SLOTS−1. Requests with out-of-range tags are rejected. While an earlier request with the same tag is outstanding, `req_ready=0` stalls a new request.
- If the response matches an incomplete tag, measure the cycle difference from request acceptance to response acceptance, and update the completion count and maximum value. When a request and a response coincide, use the outstanding-request state from before the update to decide how to count them.
- `total_done` and `total_max` are held until reset. `total_max` and `window_max` are 8-bit, and saturate to 255 for 255 cycles or more.
- `start` clears `window_done`, `window_cycles`, `window_max`, and `error` for the measurement interval and starts measurement. Responses in the same cycle are added only to the overall statistics, not to the measurement interval statistics.
- `stop` adds to the measurement interval statistics up to that cycle, and stops measurement from the next cycle. If `start` and `stop` are simultaneous, prioritize `start`.
- A response for a tag with no outstanding request sets `error=1`. The flag stays set until `start` or reset.
- `window_cycles` is the number of cycles during measurement. Do not determine bandwidth based solely on the completion count; also report the elapsed cycles.

## Boundaries of the measurement interval and long latency

Define latency as the entire period from request to response, and include requests completed within the measurement interval in the statistics for that interval. Even if a request is issued outside the measurement interval, add it if the response falls within the measured cycles.

```mermaid
sequenceDiagram
  accTitle: Request issuance time and completion aggregation of the measurement interval
  accDescr: If a request completes within the measurement window, include its full latency when computing the window maximum, even if the request was issued before the window began.
  participant Q as Request / Response
  participant M as Performance monitor
  Q->>M: Accept request with tag 0
  Note over M: Start measuring elapsed value
  Q->>M: Start measurement with start
  Note over M: Clear interval statistics<br/>Uncompleted requests are maintained
  Q->>M: Response for tag 0 in subsequent cycle
  Note over M: Update overall and interval<br/>Completion count and maximum value<br/>Maximum value saturates at 255
  Q->>M: End measurement with stop
  Note over M: Aggregate until stop
```

| Inputs occurring simultaneously | Handling of requests and responses | Handling of measurement intervals and errors |
| --- | --- | --- |
| Start and valid responses | Reflect total completion count and maximum values | Statistics within the interval are 0, and errors are also 0. Not added to statistics within the interval |
| Stop and valid response during measurement | Complete the response | Aggregate up to this cycle, then stop measurement |
| Start and stop | Maintain incomplete requests | Prioritize start, begin a new measurement |
| Requests and responses for the same incomplete tag | Completes the response; the request is unaccepted with ready=0 | A new request waits until the next acceptance opportunity |
| Response for an out-of-range tag (start=0) | Does not increment the completion count | Sets and holds error |

The RTL saturates the elapsed value per request, and Python limits the time difference with no width restriction to 255 for matching. The completion count / elapsed cycles within the measurement interval represent the transaction throughput, not the bandwidth including transferred bytes.

## Independent expected results and testbench structure

Python holds the slot start time and measurement validity, and determines the expected value for each cycle without mirroring the RTL counter update order. The fixed scenario includes continuous requests, full slot usage, tag swapping, long waits, invalid responses, measurement start/stop, and reset recovery.

| Configuration | Maximum outstanding transaction count |
| --- | --- |
| `slots2` | 2 |
| `slots4` | 4 |

[Requirements catalog](requirements.json) lists 4 requirements and 13 targets. Random stimulus selects responses by referencing current unfinished tags, generating both valid completions and invalid responses.

## Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Do not update the maximum latency | PERF_LATENCY |
| 2 | Do not record responses that are not unfinished | PERF_ERROR |
| 3 | Do not clear the completion count within the measurement interval in `start` | PERF_WINDOW |
| 4 | Do not release unfinished slots after a response | PERF_COUNT |

Mutation 4 is detected by a mismatch between `req_ready` and the outstanding transaction count. Negative test observations do not add to the usual 13 targets.

## Run the example

```sh
python3 examples/local-performance-monitor/run.py --out artifacts/perf-monitor
python3 examples/local-performance-monitor/run.py --profile nightly --out artifacts/perf-nightly
python3 -m unittest discover -s examples/local-performance-monitor/tests -v
```

In addition to directed scenarios, smoke runs 200 operations with one seed and nightly runs 1,000 operations for each of three seeds. JUnit reports seven smoke and nine nightly cases per configuration, for totals of 14 and 18. There are seven self-tests.

## Verification scope

On 2026-10-28, smoke/nightly for both configurations, 13 targets, 4 types of mutations, and 5 confirmed cases succeeded with Python 3.14.7 and Icarus Verilog 14.0 development version.

After the review fix on 2026-10-29, smoke/nightly for both configurations succeeded, and the self-test consists of 7 items. Added recurrence-prevention cases and figures, and cross-checked the executed source hash against the current file.

Latency is the simulation clock cycle and does not guarantee time or bandwidth at actual frequency. The maximum value saturates at 255, so longer lengths cannot be distinguished. The completion count and the number of cycles in the measurement interval wrap around at 65536 with 16 bits. Bus bandwidth limits, arbitration, QoS, clock frequency, STA, and silicon measurements are out of scope.
