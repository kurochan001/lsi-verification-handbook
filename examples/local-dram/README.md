# DRAM command timing, row management, and refresh

[日本語](README.ja.md)

This is an example of command-level DRAM control for 2 banks, each with 4 rows × 4 columns and 32-bit words. It handles the relationship between row hit/row conflict, write recovery, read latency, refresh, and response hold. We used [LiteDRAM row and column management](https://github.com/enjoy-digital/litedram/blob/master/litedram/core/bankmachine.py) and [Refresh control](https://github.com/enjoy-digital/litedram/blob/master/litedram/core/refresher.py) as references and developed the specification, circuit, and memory model for this example.

## Abstract commands and timing

```mermaid
flowchart LR
  accTitle: DRAM control including row conflict and refresh
  accDescr: Open a closed bank with ACT, and perform read/write after tRCD. In row conflicts, issue PRE after satisfying tRAS and tWR, then issue ACT after tRP. During refresh, close all banks, issue REF, and wait for tRFC.
  C["Closed bank"] -- "ACT" --> A["Open row"]
  A -- "After tRCD" --> RW["READ / WRITE"]
  RW -- "Row conflict, refresh" --> P["Issue PRE after tRAS and tWR"]
  P -- "After tRP" --> C
  C -- "All banks are closed" --> R["REF"]
  R -- "After tRFC" --> C
```

On `req_valid && req_ready`, latch the request's read/write operation, bank, row, column, and data. At most one request is outstanding. The write response returns data 0 after command issuance, and the read response uses a word returned from the external memory model. Responses are held until `resp_valid && resp_ready`, during which no new requests are accepted.

There is a maximum of one command per clock cycle, with NOP=0, ACT=1, READ=2, WRITE=3, PRE=4, and REF=5. There is no backpressure on the command side. If the bank is closed, issue ACT; if another row is open, issue PRE then ACT; if the target row is open, issue READ/WRITE.

| Parameters | Minimum intervals and their meanings in this material | fast | slow |
| --- | --- | --- | --- |
| TRCD | ACT → READ / WRITE | 2 | 3 |
| TRP | PRE→ACT, and all PRE→REF | 2 | 3 |
| TRAS | ACT → PRE | 3 | 5 |
| TWR | WRITE → PRE | 6 | 8 |
| TRFC | REF→next non-NOP command | 5 | 7 |
| CL | From READ to memory read response | 2 | 3 |
| TREFI | Period from the cycle after REF until new requests are stopped | 24 | 36 |

CL is the response latency of the external memory model, and the controller waits for `read_valid`.

Interval N indicates that the difference between the clock edges receiving the command is N or more. The RTL waits with a decrementing counter, while the Python model and testbench monitor determine results using absolute cycle numbers.

Upon reaching TREFI, stop new requests, complete the one already accepted, close all banks, satisfy TRP, and issue REF. Starting from the cycle after **Refresh proceeds even if the application does not accept the response.** REF, also monitor that the elapsed time until the next REF does not exceed `TREFI + TRAS + TWR + 3*TRP + CL + 8`. This margin is a textbook-specific upper limit for waiting for this circuit's processing, not a JEDEC regulation on deferral count or retention time.

Reset is synchronous and active-low, canceling pending requests and responses. At the same time, initialize every word of the test memory to 0. This is an initialization condition of this test environment, not a specification that the actual DRAM content is cleared by the controller's reset.

## Running the example and interpreting results

Use Python 3.12 or later and Icarus Verilog, and run from the repository root.

```sh
python3 examples/local-dram/run.py
python3 examples/local-dram/run.py --profile nightly
python3 -m unittest discover -s examples/local-dram/tests -v
```

The testbench records bank open/close and issue times from actual command pins, and checks for timing and state violations. It also checks the bank, row, column, and write data of commands corresponding to requests. It also reads and writes to another memory array using actual commands, returning data after CL cycles of READ. Expected data on the Python side is derived from memory operations of accepted requests, so it does not miss reads from incorrect columns.

In the fixed scenario, it writes different values to all 32 words and reads them back, reaching 18 targets including row hit, row conflict, both banks, wait for tRCD/write recovery, pause during refresh, REF while holding response, and reset in progress. Random cases vary address, read/write, data, and response wait. It also checks for incomplete items at the end.

| Mutation | Fault | Detection label |
| --- | --- | --- |
| 1 | Issue READ/WRITE without waiting for tRCD | `DRAM_TIMING` |
| 2 | Issue REF while a row is open | `DRAM_STATE` |
| 3 | Ignore the tRAS/tWR wait before PRE | `DRAM_TIMING` |
| 4 | Invert only the column address of the read | `DRAM_ADDRESS` |

The seven self-tests include matching all words, multiple REFs during long response waits, the minimum interval from WRITE to row conflict, and cancellation at reset. `--demo-bug 1..4` also fails for the normal case. JUnit has 14 smoke and 18 nightly tests; the evidence follows [Shared procedure](../local-common/README.md).

On 2026-10-31, smoke/nightly for both configurations, 7 self-tests, Verilator lint for all configurations and mutations 0–4, and read and `proc; opt; check -assert` for both configurations were confirmed.

## Verification scope

Timing values are instructional settings in clock cycles and do not represent compliance with specific SDRAM/DDR devices. Initialization sequences, mode registers, bursts, additional constraints such as tRTP, tCCD, tRRD, and tFAW, read/write direction changes, DQS, PHY, training, retention failures, temperature, self-refresh, and actual signal quality are out of scope. The next example, [DRAM start-up, mode registers and bursts](../local-dram-burst/README.md), covers initialization, mode registers, bursts and the constraints between banks. Connecting to actual devices requires additional circuits and verification in accordance with their specifications.

## Native functional coverage

In [Measurement examples using Verilator](../local-functional-coverage/README.md), actual coverpoints, crosses, and the DB can be confirmed. It requires all hits for 18 bins per configuration and a count match with independent event aggregation. This is a measurement plan separate from the existing `COVER` targets.

```sh
python3 examples/local-functional-coverage/run.py --example dram
```
