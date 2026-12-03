# Verifying a Wishbone-to-APB bridge with stalls, errors, and early master withdrawal

[日本語](README.ja.md)

The bus bridge is a circuit that fills in the differences in how the two protocols handle waits and endings. The three points often overlooked in verification are as follows.

- **Master that leaves midway**: A Wishbone master can end a cycle without waiting for a response (by lowering CYC). APB cannot abort a selected transfer midway. The bridge completes the initiated transfer to the end and ensures that no one receives the result.
- **Next request waiting**: A master that has left can issue the next request immediately. An error occurs where the response to the previous transfer is passed to the next request while the previous transfer is still ongoing on APB.
- **Meaningless values**: APB PSLVERR and PRDATA are meaningful only on the final transfer cycle. Wishbone STB is meaningful only when CYC is asserted. Well-behaved stimulus can hide a circuit that reacts to bus values on cycles when it should ignore them.

This example verifies a small bridge with a Wishbone B4 classic standard (single-cycle) slave side and an APB4 master side, using both a model written separately from the circuit and protocol monitoring without expected values. Existing bus conversion examples are [AHB/AXI4-Lite to APB bridge](../local-bus-bridge/README.md) and [Width converter](../local-width-converter/README.md), and this is the first example handling Wishbone. See [Bus protocol verification guide](../../docs/method/bus-protocol-verification.md) for their role in the verification flow.

## Specification

[`rtl/wb_apb_bridge.sv`](rtl/wb_apb_bridge.sv) is a bridge with a data width of 32 bits and an address width of `AW` (default 16). The reset is `rst_n` (active-low, synchronous) and is shared on both sides. The Wishbone reset is normally active-high, but it has been aligned with the other examples.

The only Wishbone mode handled is **Classic standard mode**. The master holds the request until it receives an ACK or ERR. Pipeline mode (STALL), registered feedback bursts (CTI, BTE), RTY, and tags are not handled.

| Wishbone (slave side) | APB (master side) | Mapping |
| --- | --- | --- |
| `cyc_i` and `stb_i` | `psel` and `penable` | Treat a clock where both are 1 as a request |
| `we_i`, `adr_i`, and `dat_i` | `pwrite`, `paddr`, and `pwdata` | Hold and output the accepted clock value In a read, `pwdata` is 0 |
| `sel_i` | `pstrb` | In a write, it remains as is In a read, `pstrb` is 0 |
| `ack_o` | `pready` (when `pslverr` is 0) | Once on the clock following the completion of APB |
| `err_o` | `pready` and `pslverr` | Once instead of ACK Read data is 0 |
| `dat_o` | `prdata` | Only the ACK clock. Bytes not selected by `sel_i` are 0. |

One transfer proceeds in the following order. It takes 4 clocks if there is no wait.

1. **Acceptance**: Captures the request on the clock where `cyc_i` and `stb_i` are both present. On this clock, nothing is output yet.
2. **SETUP**: Sets only `psel` to 1. It takes 1 clock.
3. **ACCESS**: Set `penable` to 1 and wait until `pready` becomes 1. Sample `pslverr` and `prdata` only on the cycle when `pready` is 1.
4. **Response**: On the following clock, assert either `ack_o` or `err_o` for one clock. Issue a response only if both `cyc_i` and `stb_i` are asserted on that cycle.

For clocks not selected, set `pwrite`, `paddr`, `pwdata`, and `pstrb` to 0. Accept the next request starting from the clock cycle after the response.

### When the master disconnects midway

If there is at least one clock cycle where `cyc_i` is 0 during SETUP or ACCESS, treat that transfer as disconnected.

- APB transfers continue until `pready` arrives. Writes are executed on the APB side. They cannot be canceled.
- When the downstream transfer finishes, the bridge returns directly to idle without issuing a response cycle.
- If the master abandons a transfer and holds its next request active, the bridge accepts that request only after it returns to idle. The address and data of the waiting request do not mix into the ongoing APB transfer.
- If `cyc_i` goes low on the response cycle itself, return to idle without issuing a response.

A master in standard Wishbone Classic mode may not drop only `stb_i` mid-transfer while keeping `cyc_i` asserted. The example leaves that behavior unspecified and does not generate it as stimulus.

## Independent expected results

The `Plan` class in [`run.py`](run.py) keeps no model of the bridge's internal state. For each transfer, **write out the sequence cycle by cycle** using the request contents, the APB wait count, the cycle when the master withdraws, and the reset cycle. Since the circuit is a four-state state machine, the writing method differs. For example, an abandoned transfer has no response cycle. The circuit expresses this with a cancellation flag and state transitions. The model expresses it through the length of its sequence.

Separately from the expected value, the testbench ([`tb/wb_apb_tb.sv`](tb/wb_apb_tb.sv)) performs monitoring that does not use the expected value every clock.

| Side | Monitoring rules | Label |
| --- | --- | --- |
| APB | `penable` appears only together with `psel`. SETUP is exactly one clock. The selected transfer holds `psel` and `penable` until `pready`, and does not change `pwrite`, `paddr`, `pwdata`, or `pstrb`. The read `pstrb` is 0. | `WBA_APB_PROTOCOL` |
| Wishbone | ACK and ERR do not appear simultaneously. Appears only on the clock with a request. Appears only on the clock following the completion of the APB transfer. Does not appear for two consecutive clocks. | `WBA_WB_PROTOCOL` |
| Common | No X in the output | `WBA_UNKNOWN` |

The comparison labels are `WBA_APB` for the APB-side output, `WBA_RESPONSE` for ACK and ERR, and `WBA_DATA` for read data. Since comparison is performed with `!==`, an output of X results in a failure. The testbench provides one line per clock without any waiting loops, so there are no timeout labels.

### Errors not found by monitoring alone

Monitoring detects moments that violate protocol rules. Errors that do not violate rules are not detected. To verify this, a circuit with mutations is executed each time on lines where comparison with the model is stopped (lines judged only by monitoring).

| Mutation | Comparison with the model | Monitoring only |
| --- | --- | --- |
| Return the response for a transfer one cycle ago to the next request that was waiting | `WBA_RESPONSE` | **Still passes** |
| 2 Assert `penable` starting in the SETUP clock | `WBA_APB` | `WBA_APB_PROTOCOL` |
| 3 Assert `pstrb` on reads as well | `WBA_APB` | `WBA_APB_PROTOCOL` |
| 4 Drive the current address instead of the latched address | `WBA_APB` | `WBA_APB_PROTOCOL` |
| 5 Return ACK for an error | `WBA_RESPONSE` | **Still passes** |
| 6 Do not mask read data with `sel_i` | `WBA_DATA` | **Still passes** |
| 7 Do not wait for `pready` | `WBA_APB` | `WBA_APB_PROTOCOL` |
| 8 Accept the request present on the response clock as a new request, causing the transfer to occur twice | `WBA_APB` | **Still passes** |
| 9 Fail to clear the cancellation flag upon accepting the next request, suppressing all subsequent responses | `WBA_RESPONSE` | **Still passes** |

Mutation 1 is the error this example most wants you to notice. The response occurs on the clock after the APB transfer completes, with a request still present on that clock, satisfying the rules of both protocols. The error lies in which request the response corresponds to, which cannot be determined without a model that knows the transfer mappings. Both mutation 8 (two APB writes for one request) and mutation 9 (a missing response) satisfy both rules.

## Stimulus

With only the fixed scenario (409 lines), all 26 targets are reached. For each rule, there is a line that tests only that rule.

- **Normal transfer**: Reads and writes, both ends of the address range (0 and maximum), and waits of 0, 1, 3, and 4 clocks.
- **Byte select**: For both reads and writes, select one lane at a time, no lanes (0), and nonadjacent lanes (5 and 10).
- **Error**: Writes and reads. Changing `pslverr` and `prdata` during wait cycles must leave the result unchanged.
- **Clocks that are neither requests nor responses**: Exercise `cyc_i` alone, `stb_i` alone with address and data, `pready` and `pslverr` while the slave is unselected, and `pready` during the SETUP cycle.
- **Master that leaves midway**: Test withdrawal during SETUP, the first and second wait cycles, the final cycle, and the response cycle. For each of these five timings, test no following request, a pending read, and a pending write. Perform transfers with zero wait states and transfers that end in an error.
- **Consecutive requests**: Four cases where the next request is issued on the clock following the response, and one case with one clock of wait inserted.
- **Reset**: Apply reset in each of the five transfer cycles and check that the immediately following transfer completes correctly. One case of reset after deassertion.

Randomize requests, APB waits of zero to five cycles, errors with probability about 1/6, the cycle when the master withdraws, queued requests, reset, and signal values on cycles where they have no protocol meaning. Smoke tests use 40 transfers × 1 seed; nightly tests use 300 transfers × 3 seeds.

## Requirements and goals

There are six [`requirements.json`](requirements.json) items, and the target is 26. The goal is for the testbench to count based on terminal values. Coverage goals exclude observations from mutation runs and monitor-only runs.

| Requirement | Description | Goals |
| --- | --- | --- |
| `WBA-TRANSFER` | One transfer becomes one APB transfer and responds only once. | 8 |
| `WBA-ERROR` | Sample `pslverr` only on the final cycle and report the result through ERR | 2 |
| `WBA-SELECT` | Pass `sel_i` to `pstrb`, set to 0 on reads, and narrow the data. | 4 |
| `WBA-IGNORE` | Do not react to meaningless clock values. | 4 |
| `WBA-LEAVE` | Complete the downstream transfer after the master withdraws, without returning a response. Pending requests are accepted later. | 6 |
| `WBA-RESET` | Recovers from resets on any clock. | 2 |

## Configuration and counts

The configuration consists of two items: `aw16` with a 16-bit address width and `aw8` with an 8-bit address width. Each configuration runs one directed case, one random case (three in nightly), nine mutation-detection cases, four monitor-only detections, and five diagnostics confirming faults the monitor alone misses. JUnit adds one requirement and goal judgment per configuration, resulting in 42 smoke tests and 46 nightly tests.

## Run the example

```sh
python3 examples/local-wishbone-apb/run.py --out artifacts/local-wishbone-apb-smoke
python3 examples/local-wishbone-apb/run.py --profile nightly --seed 17 --out artifacts/local-wishbone-apb-nightly
python3 -m unittest discover -s examples/local-wishbone-apb/tests
```

`--configuration aw8` applies normal tests to a circuit with mutations injected in `--demo-bug 1` through `9` (exit code 1). The saved evidence is from [Shared simulation runner](../local-common/README.md). There are 13 self-tests, requiring Icarus Verilog (fails without skipping if not present).

## Verification scope and limitations

- Only the classic standard mode of Wishbone B4 is handled. Pipeline mode, bursts, RTY, tags, data width conversion, and multiple slave selection are not handled.
- The master is assumed to follow the rules. Responses to actions such as lowering only `stb_i` while keeping `cyc_i`, or changing the request content before the response, are not defined and have not been verified.
- Distant transfer writes are executed on the APB side. This is a specification decision, and there is no means to revoke it. Errors on a transfer abandoned by the master go unreported.
- The APB interface omits `pprot`. The bridge waits indefinitely if the slave does not respond. If `pready` does not arrive, the bridge continues to wait.
- The model and circuit were written by the same person from the same specification. They have not been cross-checked against external implementations or verification IP.
- The specification sources are OpenCores Wishbone B4 and Arm APB (IHI 0024). The main text is not copied. They are not cross-checked against section numbers, and the origin of the rules stated here is 'unverified'.
- Formal methods are not used. The rules were verified within the scope of fixed scenarios and random tests.
- This example has not been run on Linux or with kirimasim. The testbench uses `string`, `$fscanf`, and `$value$plusargs`, and does not use hierarchical references or `force`.

## Verification record

On 2026-11-21, the following were verified on macOS arm64, Python 3.13, and Icarus Verilog 14.0 development version.

- smoke (seeds 17, 3, 100) and nightly (seed 17, `--timeout 60`) passed. JUnit has 42 and 46 cases; both configurations reach the 26/26 target, and all targets are met using only fixed scenarios. The longest nightly case took about 0.1 seconds, and `manifest.json` is about 8 MB.
- Nine mutations are detected with scheduled labels across 18 cases in two configurations. Execution with monitoring only detects mutations 2, 3, 4, and 7, while mutations 1, 5, 6, 8, and 9 remain passing (as shown in the table above).
- 13 self-tests passed.
- The RTL, using Verilator 5.052 with `--lint-only --Wall`, produces zero warnings across all 20 combinations of two configurations and mutations 0 through 9. There are zero candidates for `tools/check_tb_races.py`.

Separately from mutations, 21 small errors were introduced into a working copy of the RTL, and it was subjected to smoke testing. The directed scenarios caught 19 faults in both configurations. They included accepting a request when only `cyc_i` or only `stb_i` is asserted, missing a master withdrawal during SETUP, a wait cycle, or the last cycle, omitting request gating on the response, completing on `pready` during SETUP, aborting an APB transfer when its master withdraws, and dropping the top address bit. The 2 that remained passing are errors that do not cause a difference in behavior.

- Capture read data not only on the last clock but also on every clock of ACCESS. Since data is also captured on the last clock, the values used are the same.
- Mutation: leave the cancellation flag uncleared on reset. The flag is reset on each acceptance, so the change has no effect in the unmodified circuit. An X appears at the output only when this change is combined with mutation 9.
