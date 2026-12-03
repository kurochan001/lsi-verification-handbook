# Building a UVM responder agent

[日本語](README.ja.md)

A small circuit that issues requests is verified using a UVM agent on the response-returning side. It runs with the official Accellera UVM 2020.3.2 and Verilator 5.052. It handles a method where a sequence returns a response to a request observed by the monitor, a memory model, injection of delays, error responses, and protocol violations via `uvm_callback`, and replacement with error versions of items via factory.

Previous UVM examples ([UVM and RAL](../local-uvm/README.md), [Outstanding requests and out-of-order responses](../local-uvm-outstanding/README.md), [Coordination among multiple agents](../local-uvm-coordination/README.md)) had the testbench issuing requests and the DUT returning responses. This example has the opposite direction. The response-side testbench cannot decide when requests will arrive. Try this example after [Practical UVM design](../../docs/method/uvm-practical-design.md).

## Circuit and Contract

[`req_master.sv`](rtl/req_master.sv) receives commands one by one, issues bus requests, and returns results. It is not an implementation of a specific bus standard.

| Item | a requirement specific to this example |
| --- | --- |
| Command | Accepted in `cmd_valid && cmd_ready`. Distinction between read and write, 8-bit address, and 8-bit write data. `cmd_ready` is 0 during processing. |
| Requirement | Keep `req_valid` and the address and data unchanged until accepted by `req_ready`. |
| Response | After acceptance, receive in one clock cycle of `rsp_valid`. `rsp_err` with read data |
| Retry | If an error response, reissue the same request. Reissue up to `RETRIES` times (2 times in this example). If exhausted, complete with an error. |
| Timeout | If no response within `TIMEOUT` edges (8 in this example) from acceptance, complete with a timeout. Do not retry. |
| Extra response | Ignore responses before the request is accepted and responses when not waiting for a response. |
| Complete | Return error, timeout, read data, and attempt count in one clock cycle of `done_valid`. |
| Reset | Synchronous reset. Cancel the command in progress and do not return completion. |

The response side (testbench) contract is as follows:

- For reads, return the memory model value. For addresses never written, return the bitwise inversion of the address.
- Writebacks to the memory model occur only after the OK response has been fully sent. Do not commit the update on an error response, when no response arrives, or when reset aborts the operation.

## Verification Environment Configuration

```mermaid
flowchart LR
  accTitle: Response Agent Configuration
  accDescr: The request monitor sends observed requests to the sequencer's FIFO, and the response sequence creates response items from the memory model. The driver processes responses via callbacks before driving them. The monitor observing all channels sends observations to the scoreboard and an independent Python ledger.
  C["Command agent<br/>Command and reset"] --> D["DUT<br/>req_master"]
  D -->|Requirement| RM["request monitor"]
  RM -->|analysis FIFO| SQ["Sequencer<br/>Memory model"]
  SQ --> RS["responder sequence"]
  RS -->|Response item| DR["driver<br/>Four kinds of callbacks"]
  DR -->|Acceptance and response| D
  D --> SM["system monitor<br/>All channels"]
  SM --> SB["UVM scoreboard"]
  SM --> P["Independent Python ledger"]
```

| Component | Role |
| --- | --- |
| `rx_request_monitor` | Send an observation only once at the edge where the request is first presented. Also count the number of resets (generations) |
| `rx_rsp_sequencer` | Contains a `uvm_tlm_analysis_fifo` that receives observed requests, and a memory model |
| `rx_responder_seq` | Populate the FIFO and create a response item. After returning from `finish_item`, the driver checks the written result and reflects the write. |
| `rx_rsp_driver` | Use callbacks to drive item modifications, acceptance waits, response delays, errors, missing responses, and extra responses. Stop items that have changed generations midway. |
| `rx_driver_cb` and four derived types | Delay, error, missing response, and protocol violation. The settings can apply a behavior only to the next N items or select it randomly from a seed. |
| `rx_err_item` | A class derived from `rx_rsp_item`. Always generate an error for the region where the upper 2 bits of the address are 11. |
| `rx_system_monitor` | Observe command acceptance, request acceptance, response, completion, and reset in a fixed order within a single process. |
| `rx_scoreboard` | Inspect the master solely from bus observations. It is unknown what the response side injected. |

The response sequence uses a `forever` loop and waits on the FIFO until a request arrives. It is launched in a separate `fork` from the main test body and ends together when the test finishes.

Care is required regarding the timing of reflecting writes to the memory model. Whether to treat it as an error is determined by the driver's callback, so it is not yet known at the point the sequence creates an item. In this example, the driver writes back the result (`sent_ok`) to the item, and the sequence sees it after `finish_item`.

The two tests use the same environment. The only difference is the factory configuration.

| Test | Description |
| --- | --- |
| `rx_base_test` | Response without callbacks, fixed scenarios per callback, random, invalidation by `callback_mode(0)`, removal by `delete` |
| `rx_error_test` | Replace the response item with `rx_err_item` using `set_type_override_by_type`. Do not use error callbacks; the item determines the error. |

## Run the example

Prepare [Full environment](../../tools/ENVIRONMENT.md) and run at the repository root.

```sh
artifacts/toolchains/full/python/bin/python examples/local-uvm-reactive/run.py \
  --uvm-home artifacts/toolchains/full/uvm/1800.2-2020.3.2 \
  --profile nightly --seed 17 --out artifacts/uvm-reactive
```

| Profile | Normal run | Commands per run (baseline/error variant) | JUnit |
| --- | --- | --- | --- |
| smoke | 2 tests, 1 seed | 66 / 44 | 20 items |
| nightly | 2 tests, 3 consecutive seeds | 426 / 404 | 24 tests |

The base test issues 20 directed commands, 40 random commands for smoke or 400 for nightly, and six additional commands to check callback disabling and removal. The random generator uses only 16 distinct addresses so reads and writes revisit the same locations. `--demo-bug 1..9` introduces mutations into the normal run to verify that it fails. `--sva-off` disables SVA.

## Requirements and goals

[`requirements.json`](requirements.json) lists 7 requirements and 22 targets. The objectives are determined by the Python independent ledger from the observation log. The normal run fails if all 22 objectives are not met.

| Requirement | Goals |
| --- | --- |
| `RX-RESPOND` | One response item per request, reads from unwritten addresses, and reads after writes |
| `RX-CALLBACK` | Waiting for acceptance, response just before timeout, error, no response, invalidation, removal |
| `RX-VIOLATION` | Response before acceptance, second response immediately after response |
| `RX-RETRY` | Success with one retry, success with two retries, error after exhausting retries, failed write not reflected |
| `RX-TIMEOUT` | Timeout, success of the next command |
| `RX-RESET` | Cancellation due to reset during response wait, success of the next command |
| `RX-FACTORY` | Type of basic test item, type of error test item, error region and other responses |

Separately, cross-check 10 SVA cover items (waiting for acceptance, success, error response, success after retry, exhaustion, timeout, response just before timeout, response before acceptance, response when not waiting, reset during response wait) against the Verilator coverage database and action counts. All 10 basic tests are required; 3 error tests (success, error response, exhaustion) are required.

## Independent expected results

The Python ledger ([`run.py`](run.py)'s `ledger`) is an expected value written separately from the UVM scoreboard. The input consists of the issued command records and the injection contents recorded by the driver for each response item. From that, predict the events that should be observed in order, and cross-check them one by one against the actual observation log.

- The command sequence must match the fixed table and the value recalculated from the seed.
- The injection contents for the 21 response items of the fixed scenario must match the table on the Python side. With no callback installed, and again after removing it, responses must be unmodified. With the callback disabled there must be no error responses, missing responses, or extra responses.
- The read data must match the Python-side memory model.
- Acceptance is an edge corresponding to the wait length, response is an edge corresponding to the delay, completion is the edge following the response, and timeout completion is `TIMEOUT + 1` edges after acceptance.
- The final counts (commands, completions, cancellations, attempts, error responses, timeouts, extra responses, exhaustion, and successes after retries) must match the UVM scoreboard values.

The injected content itself is trusted based on the testbench records. Python does not replay the random callback to check its draws against the seed. What is being verified is whether the circuit and response side operated correctly for the recorded injections.

## Mutations and control cases

| Intended anomalies | Required detection label |
| --- | --- |
| 1: Address changes while waiting for acceptance | `RX_HOLD` (SVA) |
| 2: No retry even on error response | `RX_RETRY` |
| 3: One extra retry | `RX_RETRY` |
| 4: Timeout occurs one edge early | `RX_TIMEOUT` |
| 5: Receives a response before acceptance | `RX_SPURIOUS` |
| 6: Completion read data is not the response data | `RX_DATA` |
| 7: Write data changes on retry | `RX_REQUEST` |
| 8: Issues completion with a response when not waiting | `RX_SPURIOUS` |
| 9: Does not time out | `RX_DRAIN` |
| Remove all observations to the scoreboard | `RX_DRAIN` |
| Removes only the observation of completion | `RX_ORDER` |
| Memory model returns an incorrect value | `RX_MEMORY` |
| Do not register callbacks | `RX_GOALS` |
| Do not substitute the factory | `RX_FACTORY` |

Mutations 4, 5, and 8 cannot be found without injection. Responses immediately before timeout, responses before acceptance, and the second response immediately after a response can be detected only by creating them in a callback. The following five lines are control cases on the verification environment side; they verify that normal run does not remain passing if the checker or callback is removed.

Detection is judged successful only when the intended label and non-zero exit status coincide. Build failures and timeouts are not considered success

`--out` saves the fixed plan, input hash, JUnit, normal/error case logs, VCD, `coverage.dat`, and ledger results. The external UVM source Hash is also saved, and the overall runner cross-checks it against the fixed version.

## What was tried first with the fixed version

Before implementation, I verified the features to be used with small tests using Verilator 5.052 and UVM 2020.3.2 (`UVM_NO_DPI`).

| Function | Result |
| --- | --- |
| `uvm_register_cb`, `uvm_do_callbacks` (both functions and tasks), `uvm_callbacks::add`, `delete`, `callback_mode` | Works |
| Give `uvm_tlm_analysis_fifo` to the sequencer and read from the sequence using `uvm_declare_p_sequencer` | Works |
| `set_type_override_by_type` (in the test's `build_phase`) | Works |
| Revert the replacement to the original type during execution (overwrite `set_type_override` with the same type) | Works, but `TYPDUP` warnings are issued |
| Test selection by `+UVM_TESTNAME` | Not used in `UVM_NO_DPI`. The top module reads `+TEST=` and passes it to `run_test`. |

Reverting the substitution midway generates a warning, so we did not use it and split the test into two. There were no functions that did not work.

## Verification scope and limitations

- This is a textbook example for two-state, single-clock designs. The interface supports one outstanding request at a time. [Example of outstanding requests and out-of-order responses](../local-uvm-outstanding/README.md) covers multiple outstanding requests and out-of-order responses from the requester’s perspective.
- Responses arriving late after a timeout can be ignored only if they arrive before the next request is accepted. Stale responses arriving after the next request is accepted cannot be distinguished because they lack a tag. The response side of this example limits delays to before the timeout threshold and combines them with no-response cases to create timeouts.
- Reset cancellation is limited to one location while awaiting a response. Resets during the wait for request acceptance or within random intervals have not been tested.
- Python does not independently recompute the random draws made by the callback.
- The scoreboard and Python ledger are written separately, but both were written by the same person from the same specification.
- Injection is limited to response-side behavior. Violations such as raising `req_ready` without a request or altering response data mid-stream have not been created.
- The procedure description follows the terminology of the IEEE 1800.2-2020 class library, but has not been cross-checked against the standard's clause numbers (unmatched).

## Verification record

Executed on 2026-11-21 with macOS arm64, Python 3.13.15, Verilator 5.052, and Accellera UVM 2020.3.2 (`UVM_NO_DPI`).

- smoke (seed 17): 20 tests passed. The basic test issued 66 commands and produced 83 response items (20 error responses, seven timeouts, 16 extra responses, and one cancellation). The error variant issued 44 commands and produced 72 response items (42 error responses and 14 cases that exhausted their retries).
- nightly (seeds 17–19): 24 tests passed.
- Smoke tests with seeds 0, 1, 2, 1000, and 2147483644 also passed.
- All 9 mutation types and 5 control cases were detected with the expected labels. We confirmed that `--demo-bug 6` and `--sva-off` can also fail.
- 14 self-tests passed. The checks use synthetic observation logs to test the ledger's acceptance and rejection rules without running a simulator.
- RTL has no warnings with `verilator --lint-only -Wall` (default configuration, `RETRIES=1`, `TIMEOUT=4`, mutations 1, 5, 9).

Build takes about 30 seconds on the first run, and execution takes less than 1 second per test. This example has not been run on Linux.
