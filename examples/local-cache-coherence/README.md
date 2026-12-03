# Cache coherence between two clients

[日本語](README.ja.md)

When one client writes data, check that the other client cannot read the old value from its cache. [Cache and DMA](../local-cache-dma/README.md) handles software clean/invalidate operations, but in this example, the circuit handles the delivery of updated data and invalidation of the other client's cache.

The concept of MSI stable states (Modified, Shared, Invalid) refers to [gem5 official tutorial](https://www.gem5.org/documentation/learning_gem5/part3/cache-intro/). This is not a port of gem5's directory protocol or source code. The RTL and verification environment are written specifically for this example.

## Circuit and comparison method

```mermaid
flowchart LR
  accTitle: RTL with cache and expected value without cache
  accDescr: Pass serialized client requests to the two caches and shared memory. The Python model has no cache and immediately reflects accepted writes to memory. Compare responses and all valid cache lines with the model's latest values.
  Q["Requests with a core number"] --> D["RTL: 2 caches + shared memory"]
  Q --> M["Python: memory without a cache"]
  D --> C["Cross-check responses, values of all valid lines, and ownership"]
  M --> C
```

Each client has a cache of only 1 word, and the shared memory is 16 words × 32 bits. Addresses are word numbers 0–15, not byte units, and writes update the entire word.

| Behavior | Handling of states and data |
| --- | --- |
| Read hit | Return from own S/M |
| Read miss, other is M | Receive the other's latest value and write it back to shared memory. Set both to S |
| Other read misses | Fetch from shared memory and set to S |
| Write | Set self to M and the other party holding the same address to I |
| Replacement to a different address | If self is M, write back to the old address before replacing |

Requests are accepted when `req_valid && req_ready`. Update state and data serially on the acceptance edge, then assert response valid `LATENCY` cycles later. Response data is the read value, or the written value if it is a write. Hold response data and destination until `resp_valid && resp_ready`. Do not accept the next request until the response is consumed. The reset cancels pending responses and initializes both caches and shared memory to zero.

The Python reference model uses neither a cache nor MSI state transitions. Read and write normal memory in the order of acceptance, and compare each response. On every cycle, check that each valid RTL cache line contains the reference model’s latest data and that a line in M state never coexists with another valid copy of the same address. Even if the response is correct, it can detect errors where lines that should have been invalidated remain.

## Running the example and the faults it detects

Run the commands from the repository root with Python 3.10 or later and Icarus Verilog.

```sh
python3 examples/local-cache-coherence/run.py
python3 examples/local-cache-coherence/run.py --profile nightly
python3 -m unittest discover -s examples/local-cache-coherence/tests -v
```

The configurations are `latency1` and `latency3`. For each configuration, run directed tests, random tests, and four mutants. JUnit reports 14 smoke and 18 nightly cases. Normal cases have 12 coverage goals. Use [Shared procedure](../local-common/README.md) for judgment and evidence.

| Mutation | Fault | Detection label |
| --- | --- | --- |
| 1 | Do not invalidate the other party during writes. | `CACHE_DATA` |
| 2 | Read stale values from shared memory even when the other party is in M state. | `CACHE_DATA` |
| 3 | Do not write back during eviction of M state. | `CACHE_DATA` |
| 4 | Data changes when responses are delayed. | `CACHE_RESPONSE` |

Normal cases fail in `--demo-bug 1..4`. The seven self-tests include eviction after write ownership has changed hands and returned, rejection of a new request during latency or backpressure, reset while a request is pending, and a check that valid lines are still examined after a response is consumed.

On 2026-10-31, two configurations of smoke/nightly and seven self-tests succeeded with Python 3.14.7 and Icarus Verilog 14.0 development version. Linting all RTL configurations and mutations 0–4 with Verilator 5.052.

## Verification scope

A simplified synchronous MSI RTL where the central circuit processes one request at a time. The input is a single port with core numbers; it does not handle arbitration of concurrent requests, snoop communication channels, transient states, multiple outstanding requests, ACE/CHI, litmus tests for the memory model, or actual SRAM initialization. Coherency and the CPU memory consistency model are separate verification items.
