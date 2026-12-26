# Verifying DRAM controllers and memory subsystems

[日本語](dram-verification.ja.md)

This guide covers verification from a DRAM controller alone, through a memory subsystem with a PHY and DRAM, to start-up at the chip top. It explains how to build the checks, break down the requirements, bring in external verification IP and share the start-up software. The entry points are [DRAM command control](../../examples/local-dram/README.md), which handles one request at a time, and [start-up, mode registers and bursts](../../examples/local-dram-burst/README.md), which adds lookahead and bank groups. For RAM in general, see [Verifying memories](memory-verification.md).

A DRAM controller differs from other memory circuits in three ways.

- The device has a state of its own. Both the controller and the device track open rows, mode registers and refresh deadlines.
- Most rules have the form "at least this many clocks between two commands", in many combinations.
- The memory needs a start-up procedure before use. In products, software drives much of it.

## 1. Define the verification boundary

```mermaid
flowchart LR
  accTitle: Boundaries and observation points of a memory subsystem
  accDescr: Bus masters send requests to the controller through ports. The controller sends commands and data to the DRAM through a PHY. Software configures and starts the controller through registers. There are three observation points, at the bus port, between the controller and the PHY, and at the DRAM pins.
  M["Bus masters"] --> A(["Point 1<br/>bus port"]) --> C["Controller"]
  C --> B(["Point 2<br/>PHY boundary"]) --> P["PHY"]
  P --> D(["Point 3<br/>pins"]) --> R["DRAM"]
  S["Software"] --> G["Registers"] --> C
```

| Target | What to check | Where to start in this repository |
| --- | --- | --- |
| The controller alone | Command spacing, bank state, refresh, address map | [DRAM command control](../../examples/local-dram/README.md), [start-up, mode registers and bursts](../../examples/local-dram-burst/README.md) |
| A bus port | Acceptance and response, order for each ID, splitting of bursts | [AXI4 with WRAP, narrow transfers and long bursts](../../examples/local-axi4-full/README.md), [AXI response ordering](../../examples/local-axi-reorder/README.md) |
| Several ports | Arbitration, priority, bandwidth, longest wait | [Arbiter](../../examples/local-arbiter/README.md), [interconnect](../../examples/local-interconnect/README.md). No example combines them with DRAM |
| Registers and the start-up procedure | Settings of limits and latencies, start-up commands | [C driver and DMA](../../examples/local-c-driver/README.md), [hardware and software integration](hw-sw-integration-verification.md) |
| The PHY boundary, the PHY and training | Frequency ratio, valid data windows, phase alignment | No example. The [LiteDRAM reference example](../../examples/reference-litedram/README.md) shows how the layers are divided |
| Chip top | Start-up order, address map, clock and reset connections | [Image-processing SoC](../../examples/local-image-soc/README.md), [address map](../../examples/local-address-map/README.md) |

Checking the same rules at both point 2 and point 3 is worthwhile. Point 2 finds an error where it arises. Point 3 finds an error introduced by the PHY or the connections. If only one is checked, record which one is not.

## 2. Judge rules, data and progress separately

When a controller looks ahead or reorders, more than one command sequence satisfies the specification.

| Method | Where it fits | Weakness |
| --- | --- | --- |
| Compare the command sequence with a cycle-by-cycle expectation | A circuit that handles one request at a time in an order fixed by the specification | Each change of the scheduler changes the expectation. The reference model tends to become a copy of the RTL |
| Judge rules, data and progress | Lookahead, reordering or several ports | An error that only makes the controller slow is invisible to rules and data. Progress and performance need checks of their own |

- **Rules**: for each command, check the difference in absolute time from earlier commands, and the state of the bank. Derive it from records such as "time of the last ACT" instead of copying the RTL's down-counters.
- **Data**: produce the expected values with a dictionary from address to value that knows neither commands nor clocks.
- **Progress**: give a deadline to each accepted request and to the n-th refresh. A controller that does nothing also obeys every rule.

## 3. Break down the requirements

| Requirement area | Example requirement | How to verify |
| --- | --- | --- |
| Start-up | Waits for reset and clock enable. Mode registers are written in a fixed order. No requests before calibration ends | Rule checks. Start-up with a step removed or moved |
| Mode registers | The latencies and the burst length used by the controller equal the values written to the device | A device model that obeys its own mode registers. A mismatch becomes a data error |
| Bank state | ACT to a closed bank, READ and WRITE to the open row, refresh only after all banks are closed | State checks |
| Spacing within a bank | tRCD, tRAS, tRP, tRTP, tWR | Differences in absolute time |
| Spacing between banks | tRRD, tFAW, tCCD, tWTR, within a bank group and between groups | The same, for each combination of groups |
| Data bus | The two sides never drive at the same time when the direction changes | Overlap check |
| Refresh | Average interval, limit on postponement, tRFC | Comparison with the deadline of the n-th refresh |
| Address map | Addresses and locations correspond one to one for each setting, as the specification says | Check of the location of each command, formal verification |
| Data integrity | The value read is the last value written. Masked bytes do not change | Comparison with a dictionary |
| Order | Order of reads and writes to one address, order of responses for one ID | Scoreboard |
| Fairness | Preferring open rows does not keep other requests waiting forever | An upper bound on the wait |
| Errors | Out-of-range addresses, unsupported bursts, ECC correction and detection | The error response, and no change of state |
| Reset and low power | Reset during a transfer, entry to and exit from self-refresh | Reset in each state of a bank |

Keep the spacing requirements in a table rather than in prose. Generating the controller settings, the limits of the checks and the coverage boundaries from one table prevents mismatches among the three.

## 4. Priority coverage crosses

| Cross | Errors the test detects |
| --- | --- |
| Pair of commands × same bank, same group or other group × spacing (exactly the limit, one clock more, far apart) | Miscounted spacing, confusion of groups |
| Access × bank state (right row, closed, another row) | Row management errors |
| Refresh due × waiting requests × stalled responses | Lost refreshes, deadlock |
| Direction change × queue empty or full | Data bus conflicts, lost responses |
| Write mask × first and last beat of a burst | Errors in the bytes at the edges |
| Address map setting × transfer that crosses a row boundary | Errors in the location calculation |
| Start-up settings (latency, burst length) × speed settings | Mismatches that occur only for certain combinations |
| Reset × bank state × transfer in progress | Leftover state, stale responses |

Many limits are not multiples of four clocks. If the controller runs on a slower clock with several command slots (phases) per clock, add the phase to the crosses.

## 5. Errors that ordinary checks miss

| Error | Why it stays hidden | How to find it |
| --- | --- | --- |
| Two bits are swapped in the address map | Writes and reads use the same wrong map, so written values read back correctly | Compare the location of each command with the map in the specification. Write the device memory directly and read it through the bus |
| Each refresh is a little later than the last | Every single interval stays within the tolerance | Compare with the deadline of the n-th refresh |
| The controller waits longer than the limit | Rules and data are correct | Count the times the spacing is exactly the limit. Check a lower bound on performance |
| A mode register is never written | A lenient model works with a default value | A model that fails when an unset register is used |
| Data is captured one clock early | The bus still holds earlier data that happens to match | A model that drives unknown values (X) when it has no data. Different data each time |
| The check itself does not work | It always passes | One sequence for each limit that breaks it by a single clock |

The self-tests and mutations of the [start-up, mode register and burst example](../../examples/local-dram-burst/README.md) demonstrate the first three and the last.

## 6. Bring in external verification IP

DRAM models and protocol checkers often come from outside as verification IP (VIP). VIP does not take over the responsibility for verification. Proceed in this order and keep a record of each stage.

| Stage | What to do | Record to keep |
| --- | --- | --- |
| 1. Intake | Find out the version, the licence, the supported simulators and UVM versions, and the environment variables and switches | List of versions, known limitations |
| 2. Standalone check | Run only the model and its monitor, without the design | Run logs, list of checks |
| 3. Settings | Compare the device type, speed, width and every limit with the table in the specification | List of differences with reasons |
| 4. Connection | Connect the pins and pass start-up, one write and one read | Waveform, connection table |
| 5. Negative tests | Break each rule that the VIP claims to check, one at a time, and confirm the report | Result for each rule, rules that were not reported |
| 6. Side by side | Run it next to your own checks and explain every difference in the verdicts | List of differences |
| 7. Division of work | Decide which requirements rely on the VIP and what it does not check | The "judged by" column of the verification item table |

- Confirm that the VIP's reports count toward the verdict of the environment. If the VIP only prints a warning and the exit code stays 0, the failure is missed.
- List each check that was disabled for connection reasons, with a reason and an expiry date. Do not suppress checks wholesale.
- Run the regression for a VIP update as for a design change.

VIP cannot take care of your own address map, the priority between ports, the performance targets, the start-up software or the connections inside the chip. The [Mirafra mBits reference example](../../examples/reference-mirafra-vip/README.md) shows the structure of public VIP.

## 7. Share the start-up software between the block and the chip top

Start-up is a sequence of register writes and waits. If it exists only inside the testbench, nobody notices when the product software follows a different sequence.

- Limit the driver's contact with the outside to three functions that read a register, write a register and wait. Write the rest in ordinary C.
- At block level, connect the three functions to the testbench's bus operations, for example through DPI. The [C driver and DMA example](../../examples/local-c-driver/README.md) is a small case of this form.
- At the chip top, compile the same source for the CPU and run it from ROM. The [image-processing SoC](../../examples/local-image-soc/README.md) is an example that boots from ROM.
- Record the sequence of register accesses at both levels and compare them. A different order means that one environment follows another procedure.
- Also try a driver with one step removed. If the environment does not report it, there is no check of the start-up.

The chip top newly shows the order of reset release, the clock settings, the address of the block in the chip, the byte order seen by the CPU, and instruction execution from DRAM after start-up. It does not need to repeat the spacing tests done at block level. Leave those checks enabled and only confirm that no violation appears.

## 8. Check performance

| Metric | Example definition | What affects it |
| --- | --- | --- |
| Effective bandwidth | Bytes completed in the measurement window ÷ clocks | Direction changes, row-hit ratio, refresh |
| Row-hit ratio | READ and WRITE to an already open row ÷ all READ and WRITE | Address map, scheduler |
| Latency | From acceptance of a request to its first response, average and maximum | Refresh, fairness |
| Lost clocks | Divided into refresh, direction changes and spacing waits | Where to improve |

Use a separate test for each traffic pattern: sequential, random, different rows of one bank, mixed reads and writes, and several ports. Take the targets from the specification and fix the measurement window, including how start and end are handled. The [performance monitor](../../examples/local-performance-monitor/README.md) and the [verification gap review](verification-gap-review.md) describe the measurements.

If the rule checks pass but the bandwidth is too low, look for a spacing that never reaches its limit. It shows where the controller waits too long.

## 9. What formal verification can show

| Target | Property | Note |
| --- | --- | --- |
| Address map | Two different addresses never select the same location | Combinational. Show it for each setting. Use a separate property for agreement with the specified map |
| Spacing of each bank | No command comes before its limit | A small extracted block can be shown without a bound, with an added invariant |
| Refresh management | The number of owed refreshes never exceeds the limit | Needs an assumption that commands can be issued |
| Request queue | Nothing is lost, duplicated or overtaken at the same address | [Tracking a single data item](../../examples/local-formal-data-integrity/README.md) |
| Scheduler | Every request advances within a bound | [Progress with a deadline](../../examples/local-progress/README.md), [proof under a fairness assumption](../../examples/local-liveness/README.md) |

The whole design, with its long start-up and data storage, does not suit formal verification. Show properties on small blocks, and check their connection and long sequences in simulation.

## 10. Mapping to the existing examples

| Item | Runnable example | Scope |
| --- | --- | --- |
| Row management, refresh, write recovery | [DRAM command control](../../examples/local-dram/README.md) | One outstanding request, compared with a cycle-by-cycle expectation |
| Start-up, mode registers, bursts, bank-group spacing, masks | [Start-up, mode registers and bursts](../../examples/local-dram-burst/README.md) | Lookahead over four requests. Judged by rules, data and progress. One beat per clock |
| Functional coverage of DRAM commands | [Verilator covergroups](../../examples/local-functional-coverage/README.md) | 18 bins for each configuration of DRAM command control |
| A public controller | [LiteDRAM reference example](../../examples/reference-litedram/README.md) | Unit tests of refresh and ECC |
| A plan for a UVM environment | [DDR plan of kirimasim-uvm-template](https://github.com/kurochan001/kirimasim-uvm-template/blob/main/docs/ddr/PLAN.md) | A proposal in another repository. Nothing is implemented yet |

### Items without examples

| Item | Description | State |
| --- | --- | --- |
| PHY boundary, DQS, training | Several phases per clock, data on both edges, models of write leveling and read phase alignment | Not started ([issue 2](https://github.com/kurochan001/lsi-verification-handbook/issues/2)) |
| Memory subsystem with several ports | Priority, bandwidth allocation, longest wait, order across ports | Not started ([issue 3](https://github.com/kurochan001/lsi-verification-handbook/issues/3)) |
| UVM environment with exchangeable VIP | The procedure of section 6 with another public DRAM model | Not started ([issue 4](https://github.com/kurochan001/lsi-verification-handbook/issues/4)) |
| DRAM with ECC, self-refresh, multiple ranks | Read-modify-write for partial writes, entry to and exit from low power, rank changes | Not started |

## 11. Additional checks for a production implementation

| Additional checks | Description |
| --- | --- |
| Models of the actual PHY and device | Start-up and training with the supplier's models, simulation with delays |
| Conformance with the standard | Every limit for the chosen standard and device revision, including the notes in the data sheet |
| Combinations of configurations | Capacity, width, speed and rank. Tabulate the combinations the product uses |
| Long operation | OS boot, load, and temperature-dependent refresh on an emulator or prototype |
| Signals and power | Signal quality, termination, power sequencing. Logic simulation cannot confirm these |
| Settings in silicon | Records of training results, and the information available when a failure occurs ([Prototyping and post-silicon evaluation](prototyping-and-post-silicon.md)) |

## 12. Primary sources

- DDR SDRAM standards of [JEDEC](https://www.jedec.org/) (JESD79-4 for DDR4): definitions of commands, spacing and start-up. This guide has not been compared with their text. The values in this repository's examples are not those of a standard.
- [DFI](http://www.ddr-phy.org/): the specification of the interface between controller and PHY. Obtaining it requires agreeing to its terms, and this guide has not been compared with its text. According to an [article by a VIP supplier](https://community.cadence.com/cadence_blogs_8/b/fv/posts/dfi-6-0-key-highlights-of-the-latest-dfi-specification), DFI 6.0 no longer covers DDR4 and older memories. Choose the version that fits your memory.
- [LiteDRAM](https://github.com/enjoy-digital/litedram): a public DRAM controller.
- [Verifying memories](memory-verification.md), [Bus protocol verification](bus-protocol-verification.md), [Hardware and software integration](hw-sw-integration-verification.md), [Formal verification](formal-verification.md).
