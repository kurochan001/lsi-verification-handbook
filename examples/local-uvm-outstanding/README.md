# Verifying multiple outstanding requests and out-of-order responses in UVM

[日本語](README.ja.md)

A small request-response circuit with four IDs is run with the official Accellera UVM 2020.3.2 and Verilator 5.052. It accepts up to four concurrently and responds in an order different from the reception order. It cross-checks using the ID as a key and also confirms ID reuse after completion and cancellation.

This is an example that can be tried next after [UVM Fundamentals](../../docs/method/uvm-basics.md) and [Multiple clocks and independent resets](../local-uvm-multiclock/README.md). This example uses a single clock and is not an implementation of a specific bus standard such as AXI.

## Circuit and Contract

| Item | a requirement specific to this example |
| --- | --- |
| Acceptance | `s_valid && s_ready`. A request can be accepted only if its two-bit ID is unused and a slot is free. Do not accept an in-use ID until completion. |
| Response | `m_valid && m_ready`. Return the ID, a 16-bit token, and 8-bit data. |
| Data | `(3 × input_data + ID) mod 256` |
| Order | No order guarantee between IDs. Complete each accepted request exactly once. |
| Latency | Completion does not occur before `input_data[2:0] + 2` clocks after acceptance. No upper limit is defined. |
| Hold | While waiting for a response, hold valid, ID, token, and data. Do not switch to a request that matures later |
| Reset | Cancel all outstanding requests Do not return stale responses after deassertion |
| Reuse | The same ID can be used after completion or cancellation Tokens do not duplicate during execution |

The low three bits of the input data determine internal latency. Among slots whose delay has elapsed, select the highest-numbered slot. The allocator takes the lowest-numbered free slot, so a slot number need not equal its ID.

One round consists of 16 requests.

| Stage | Request count | Purpose |
| --- | --- | --- |
| Response permission after 4 requests are accumulated. | 4 | Injection order of different IDs per round. Occupancy of 4 requests and overtaking. |
| New requests while draining. | 6 | Of two requests with waits of 7 and 0, the one with the shorter wait responds first. The subsequent 4 requests use IDs and latencies selected from the seed; in-use IDs wait until completion. |
| Single latency check | 1 | Shortest response with latency 7 and no other requests |
| Acceptance and in-use ID during response wait | 3 | Higher-slot request matures during wait Continue presenting the waiting ID |
| Acceptance and completion on the same edge | 2 | Overlap response completion with next acceptance |

```mermaid
flowchart LR
  accTitle: UVM verification environment mapped by ID
  accDescr: The input and output monitors send actual acceptance and completion to the scoreboard, cross-checking by ID and token. An independent Python ledger also recalculates the same observation log.
  S["source agent"] --> D["DUT with 4 slots"] --> K["sink agent"]
  C["control agent<br/>Response enable and reset"] --> D
  D --> M["monitor<br/>Acceptance, completion, and reset"]
  M --> B["UVM scoreboard<br/>ID, token, generation, and wait time"]
  M --> P["Independent Python ledger"]
```

The scoreboard holds expected data, token, reset epoch, acceptance order, acceptance cycle, and latency for each ID. Inspect `accepted = completed + cancelled + outstanding` each time. Python also recalculates from the actual signal observation log and seed, and requires agreement with the UVM aggregate values.

## Run the example

Prepare [Full environment](../../tools/ENVIRONMENT.md) and run at the repository root.

```sh
artifacts/toolchains/full/python/bin/python examples/local-uvm-outstanding/run.py \
  --uvm-home artifacts/toolchains/full/uvm/1800.2-2020.3.2 \
  --profile nightly --seed 17 --out artifacts/uvm-outstanding
```

| Profile | Normal run | Accepted, completed, and canceled requests per normal run | JUnit |
| --- | --- | --- | --- |
| smoke | 4 rounds, 1 seed | 68 / 64 / 4 | 14 items |
| nightly | 12 rounds, 3 consecutive seeds | 196 / 192 / 4 | 16 tests |

Reset 4 items as incomplete midway, and reuse the same ID with a new token. The final number of incomplete items is 0, the maximum number of simultaneous incomplete items is 4, and out-of-order responses require more than 3 times the number of rounds. The independent ledger also requires the following.

- The submission order and response order of IDs with 4 accumulated items are divided into types equal to or greater than the number of rounds (maximum 4).
- Acceptance during drain, overtaking other than 4 accumulated items, acceptance and completion at the same edge, and shortest responses as per wait time each have a count equal to or greater than the number of rounds.

## Passing conditions and counter-case

In addition to all comparisons, ledgers, and waveforms of the normal run, cross-check the actual SVA coverage DB and the number of action executions. The 11 targets are acceptance, response, response pending, occupying 4 items, ID reuse, overtaking, mid-operation reset, recovery after reset, waiting for in-use IDs, acceptance and completion on the same edge, and acceptance during response pending. The counts of acceptances, responses, etc., must also match the independent ledger. Signal holding during waiting is checked with SVA.

| Intended anomalies | Required detection label |
| --- | --- |
| Response data corruption | `OO_DATA` |
| Response token corruption | `OO_TOKEN` |
| Double response to the same request | `OO_UNKNOWN` |
| Residual requests from before reset | `OO_UNKNOWN` |
| Accept the in-use ID | `OO_BUSY` |
| Return the slot number as the ID | `OO_TOKEN` |
| Ignore internal latency | `OO_LATENCY` |
| Switch to another request while waiting for a response | `OO_HOLD` |
| Disconnect the accept monitor | `OO_UNKNOWN` |
| Remove all observations to the scoreboard | `OO_COUNTS` |

Determine that error detection has succeeded only when the intended label and non-zero exit status match Build failures and timeouts are not considered success The cross-check cases for detection power are tallied separately from the normal request count.

`--out` saves the fixed plan, input Hash, JUnit, normal/error case logs, VCD, `coverage.dat`, and independent ledger. The external UVM source Hash is also saved, and the overall runner cross-checks it against the fixed version.

## Scope

This is a two-value, single-clock, four-slot training material. We do not test the wraparound of 16-bit tokens. Do not confuse ID wraparound with token wraparound; replace them with the actual ID width, maximum in-flight count, reuse conditions, and reset contract. The latency checked by the scoreboard is only the lower bound. A uniformly slow circuit is detected by the ledger when the shortest required response does not appear, but delays in individual responses are outside the scope of the contract. The number of overtakes and the types of response orders here are stimulus reach goals, not exhaustive proofs for any response order.
