# Verify DRAM start-up, mode registers, bursts and bank groups

[日本語](README.ja.md)

A small DRAM controller for two bank groups of four banks each. It covers the start-up sequence, the mode registers, bursts of four beats with a write mask, limits that depend on the bank group, and a refresh that does not accumulate delay. [RTL](rtl/dram_burst_controller.sv) / [Device model and rule checks](tb/dram_burst_tb.sv) / [Requests and expected data](run.py)

The [DRAM command control example](../local-dram/README.md) handles one outstanding word at a time and compares each command with a cycle-by-cycle expectation. This controller looks up to four requests ahead and opens banks early for later requests. More than one command sequence then satisfies the specification. The example therefore uses no expected command sequence. It judges **rules, data and progress** instead. The [DRAM controller verification guide](../../docs/method/dram-verification.md) explains the approach.

## Three kinds of checks

```mermaid
flowchart LR
  accTitle: Three checks for rules, data and progress
  accDescr: Python generates the requests and the expected data of each read. The controller chooses the order and the time of its commands. The device model returns data according to its own mode registers and open rows. The rule checks examine the spacing and the state for every command with absolute clock numbers. The responses are compared with the expected data. The progress check requires requests and refreshes to finish in time.
  P["Python<br/>requests and expected data"] -- "requests" --> C["Controller"]
  C -- "commands, write data" --> D["Device model"]
  D -- "read data" --> C
  C -- "commands" --> R["Rules<br/>spacing and state"]
  C -- "responses" --> S["Data"]
  P -- "expected data" --> S
  C -- "acceptance and REF times" --> G["Progress<br/>deadlines"]
```

| Check | Source of the expectation | Errors it detects |
| --- | --- | --- |
| Rules | The table of limits below. The RTL waits with down-counters; the testbench compares absolute command times | Commands that come too early, access to a closed row, a wrong start-up order, a command for another address |
| Data | A dictionary from address to value. It knows neither commands nor clocks | Latency mismatches, masks, ordering, lost responses |
| Progress | A deadline for each accepted request and for the n-th refresh | Requests that wait forever, refreshes whose delay adds up |

The device model does not read the controller's parameters. Its latencies are **the values written into its own mode registers** during start-up. In every clock without data it drives unknown values (X), so a controller that captures one clock early gets X in the response.

## Interface contract

| Item | Behavior in this example |
| --- | --- |
| Request | One burst of four bytes. A byte whose `req_mask` bit is 1 is not written. Only reads return a response, in request order |
| Address | Six bits, `{row[1:0], bank[1:0], column, group}`. The group is the lowest bit, so consecutive addresses alternate between groups |
| Command | At most one per clock. NOP=0, ACT=1, READ=2, WRITE=3, PRE=4, PREA=5 (all banks), REF=6, MRS=7, ZQCAL=8 |
| Data | One beat per clock, starting CL clocks after READ and CWL clocks after WRITE |
| Order | READ and WRITE follow the request order. ACT and PRE may be issued early for a later request when no older request uses that bank |
| Response storage | Four entries. A READ is not issued unless it can reserve one |
| Start-up | Hold `cke` low for TPWR clocks → TXPR → CWL into register 2 → TMRD → CL into register 0 → TMOD → ZQCAL → TZQ → accept requests |
| Refresh | Due every TREFI clocks, counted from the first clock that accepts requests. When one is due, the controller stops new commands, closes all banks with PREA and issues REF. Waiting requests stay and continue after TRFC |
| Reset | Synchronous, active low. It restarts from the beginning of the start-up. The test device clears every byte to 0 at the same time. This is an initial condition of the environment, not a property of real DRAM |

A limit of N means that the clock numbers of the two commands differ by at least N. "End of data" is the clock after the last beat.

| Name | Meaning | fast | slow |
| --- | --- | --- | --- |
| TRCD | ACT → READ or WRITE in the same bank | 4 | 6 |
| TRP | PRE or PREA → ACT in the same bank, or REF | 3 | 6 |
| TRAS | ACT → PRE in the same bank | 10 | 15 |
| TRTP | READ → PRE in the same bank | 3 | 4 |
| TWR | End of write data → PRE in the same bank | 4 | 7 |
| TRRD_S / TRRD_L | ACT → ACT in another group / in the same group | 2 / 4 | 3 / 5 |
| TFAW | An ACT → the fourth ACT after it | 14 | 20 |
| TCCD_S / TCCD_L | READ or WRITE → READ or WRITE in another group / in the same group | 4 / 6 | 4 / 7 |
| TWTR_S / TWTR_L | End of write data → READ in another group / in the same group | 2 / 4 | 3 / 6 |
| TURN | End of read data → start of write data | 1 | 2 |
| TRFC | REF → next command | 12 | 20 |
| TREFI | Interval between refresh due times | 160 | 240 |
| TPWR / TXPR / TMRD / TMOD / TZQ | Waits during start-up | 12 / 6 / 3 / 6 / 8 | 20 / 10 / 4 / 9 / 12 |
| CL / CWL | READ / WRITE → first beat | 4 / 3 | 6 / 5 |

The names are those commonly used for DDR SDRAM. The values belong to this exercise and come from no standard or product.

## Directed scenarios

| Scenario | What it checks |
| --- | --- |
| Reset during start-up | Start-up begins again from the first step |
| Write a different value to each of the 256 bytes, then read them all | Addresses and data, with back-to-back bursts that alternate between groups |
| Open eight banks in a row, and banks of the same group in a row | TRRD_S, TRRD_L, TFAW |
| Write-to-read and read-to-write in the same group and in the other group | TCCD, TWTR, TURN |
| A row conflict right after a write, after a late read, and soon after the row was opened | TWR, TRTP, TRAS |
| Five masks: none, partial, all | Masked bytes keep their previous values |
| Hold a response for 2×TREFI clocks | Reads stop at four outstanding; refresh continues |
| No requests for 2×TREFI clocks | REF while every bank stays closed |
| Back-to-back requests across more than eight refreshes | The delay past the due time does not add up |
| Reset with requests pending | No stale response, and correct operation after start-up |

The [requirements catalog](requirements.json) has 7 requirements and 37 goals. The 19 `limit/…` goals count only a spacing that is **exactly the limit**. A controller that always waits longer also passes the rule checks, so reaching the limit has to be shown separately.

## Injected errors

| No. | Error | Detection label |
| --- | --- | --- |
| 1 | READ and WRITE come one clock too early after ACT | `LIMIT_RCD` |
| 2 | TFAW is ignored | `LIMIT_FAW` |
| 3 | TCCD_S is used inside one group too | `LIMIT_CCD` |
| 4 | TWTR_S is used inside one group too | `LIMIT_WTR` |
| 5 | TWR is counted from the start of the write data instead of its end | `LIMIT_WR` |
| 6 | The mask of the last beat is ignored | `DRAM_DATA` |
| 7 | The mode register gets a CL that is one larger than the controller uses | `DRAM_DATA` |
| 8 | The address map swaps the two bank bits | `DRAM_PLACE` |
| 9 | The refresh due time restarts from the previous REF | `DRAM_REFRESH` |
| 10 | READ is issued without reserving response storage | `DRAM_DATA` |

### Two errors that ordinary checks miss

- **Wrong address map (8)**: writes and reads use the same wrong map, so every written value reads back correctly. A self-test disables only the check of the location and shows that every scenario passes. The error is found by comparing the bank, row and column of each command with the map in the specification.
- **Refresh drift (9)**: every interval between two REFs stays within `TREFI` plus the permitted delay. The delays add up, so only the deadline of the n-th refresh reveals the error.

## Checking the sharpness of the checks

- **One clock too short**: for 19 limits, including the five of the start-up, a self-test gives the controller a value one less than the limit, one at a time. The testbench keeps the original value. All 19 runs fail with the label of that limit and no other.
- **A second checker**: a self-test passes the command trace (`TRACE=1`) to a separate checker written in Python. In both configurations, the smallest spacing seen for each of the 14 limits equals that limit.

## Running

```sh
python3 examples/local-dram-burst/run.py --out artifacts/dram-burst-smoke
python3 examples/local-dram-burst/run.py --profile nightly --out artifacts/dram-burst-nightly
python3 -m unittest discover -s examples/local-dram-burst/tests -v
```

Smoke adds 200 random requests with one seed to the directed scenarios. Nightly adds 1,000 requests for each of three seeds. The random requests concentrate on a few rows and banks, so that row hits, row conflicts and pairs in one group are frequent. Verdicts and evidence follow the [shared procedure](../local-common/README.md).

## Verified scope

On 2026-12-26, with Python 3.13 and Icarus Verilog 14 built from the pinned commit `ca6b8d3`, both configurations passed smoke (24 runs, 26 JUnit cases) and nightly (28 runs, 30 JUnit cases). Each configuration reached 37/37 goals, and the runs detected 20/20 mutations in total. There are nine self-tests. kirimasim 0.7.3 gave the same verdicts for the 24 smoke runs.

The example covers the logic of commands and data. It does not cover:

- Data on both clock edges, DQS, the boundary to a PHY (DFI), write leveling or read training
- Multiple ranks, self-refresh, power-down, refresh rates that change with temperature, and the limits for pulling in or postponing refreshes
- ECC, CRC, command parity or ODT
- Multiple ports, priorities, or reordering of READ and WRITE
- Values of real devices, conformance with JEDEC standards, or electrical behavior
