# Comparing two executions to check key isolation from scan, debug, and error outputs

[日本語](README.ja.md)

In circuits with keys, scan chains, debug reads, and error records are also observable outputs from the outside, not just the cryptographic results. This example presents a per-state table of "which outputs may depend on the key" for a small key block and verifies the table in two ways.

- **Formal verification**: Apply identical inputs to two copies that differ only in their keys. Use k-induction for an unbounded proof that the outputs classified as public in the table always agree.
- **Simulation**: Apply the same operation sequence and different keys to the same two copies. Compare outputs each clock for agreement where required by the table. Additionally, the outputs of each replica are cross-checked against a Python model.

Running the two executions side by side (self-composition) uses the same approach as [Example of fixed-time comparison](../local-constant-time/README.md). This example extends it to circuits with a lifecycle (development, production), test modes (scan), and erase (zeroize). See [Example of security lifecycle](../local-secure-lifecycle/README.md) for access permissions and locks themselves, and [Security verification guide](../../docs/method/security-verification.md) for the full verification procedure.

This is instructional material for verification on the defense side. The "leak" handled here is a mutation injected to verify whether the check finds design errors, not an attack procedure.

## Target circuit

[`rtl/secret_block.sv`](rtl/secret_block.sv) is a small block with the following properties. The values and configurations are for instructional purposes and do not represent an actual product key management scheme.

| Part | Behavior |
| --- | --- |
| Lifecycle states | `lc_in` (0: development, 1: production) is captured during reset. It does not change until the next reset. The reset is synchronous and active-low. |
| Key | Write `key_wdata` to `key_we`. This is secret. Keep two copies: one `key_q` for encryption and one `key_sh` for readback during development. Even if the value is 0, it is considered "key present." |
| Encryption dummy | With `start`, if a key is present, set `din XOR key` as the result. If no key is present, record error 1 (no key). `key_we` on the same clock takes priority, and `start` is ignored at that time. The result output `ct` holds a value only while the result is valid; otherwise, it is 0. |
| Debug read | Read using `dbg_req` and `dbg_addr` (0 for status, 1 for the key, 2 for the result, and 3 for the error code). The value appears on `dbg_rdata` for the next clock cycle only. Reading the key in production returns 0, and records error 2 (denied) and its address. |
| Error recording | `err_info` is `{sign, details}`. The error code is 1 for a missing key and 2 for access denied. The detail field contains the address of the denied access. If an event and `err_clr` overlap in the same clock cycle, the event takes priority. |
| Scan | Shift `{key_q, ct_q}` during `scan_en`, and output from the top end to `scan_out`. The first clock entering scan in production clears two copies of the key and the result without shifting, and also discards the read data from that clock. In development, shifting occurs immediately, and the key is visible. Ignore `key_we` and `start` during scan. |
| Erasure | `zeroize` clears two copies of the key, the result, read data, and scan output. It takes priority over other operations on that clock. The error record and lifecycle state are preserved. |

`status` is a 4-bit field of `{scan_active, lifecycle, result_valid, key_present}`.

## Which outputs may depend on the key

This table is the inspection specification. "After erasure" refers to the period after reset, `zeroize`, and production scan entry until the key is written next.

| Output | Development | Production | After erasure |
| --- | --- | --- | --- |
| `status` | Public | Public | Public |
| `err_info` | Public | Public | Public |
| `ct` | May depend only while the result is valid | Same as above | Public |
| `dbg_rdata` | Reading the key and reading the valid result may depend on it | Only reading the valid result may depend on it | Public |
| `scan_out` | May depend on it | Public | Public |

"May depend on it" means the specification allows the value to be output (declassification). The `ct` is the exclusive OR of the key and data, so if the data is known, the key is known. The subject of this example is information flow checking, not cryptographic strength.

## Formal: Comparison of two replicas

[`secret_flow_formal.sv`](secret_flow_formal.sv) places `secret_block` twice and uses `key_wdata` as a separate input (`key0`, `key1`). All other inputs are shared. The only assumption is reset on the first clock; subsequent inputs are arbitrary. The key of each replica is chosen freely every clock cycle.

| Properties | Description |
| --- | --- |
| `ap_status` | The two `status`s match. |
| `ap_scan` | In production, the two `scan_out`s match. |
| `ap_dbg` | If the previous read was not permitted by the table, the two `dbg_rdata`s match. |
| `ap_err` | The two `err_info`s match. |
| `ap_ct` | If the result is not valid, the two `ct`s match. |
| `ap_erased` | After erasure, `ct`, `dbg_rdata`, and `scan_out` also match (in development as well). |
| `ap_erased_internal` | After erasure, the two copies of the key and the internal result register also match. |
| `ai_copies`, `ai_clean_idle`, `ai_clean_secret`, `ai_prod_scan` | Auxiliary invariants required for induction. The two key copies agree. After erasure, both the key and the result are invalid, and the internal values agree. Production scan is permitted only after erasure. None are assumptions; they are proven as assertions. |

"Allowed read" and "after erasure" are derived from the wrapper's public signals (`status` and input). The same is guaranteed for `status` of copy b by `ap_status`.

Without the auxiliary invariants, induction failed for both configurations and returned UNKNOWN. The tool produced induction-step counterexamples for `ap_scan` and `ap_erased`. These counterexamples start from unreachable states. Simply writing that values match is insufficient because induction cannot determine that the key is erased during production scan.

[`formal.py`](formal.py) defines the plan, and [Common formal runner](../local-formal-common/README.md) runs it. The configurations are `kw8` (8-bit key) and `kw16` (16-bit key), with nine tasks per configuration.

| Task | Method | Meaning of results |
| --- | --- | --- |
| `flow-proof` | k-induction (depth 4) | Unbounded proofs of all the above properties |
| `scenario-cover` | Reachability (depth 12) | Exercise permitted differences in the result, production result readback, development key readback, and development scan. Also cover rejection, an absent key, shifting in production, and a development read after erasure. 8 |
| `detect-mutation1`〜`5` | Bounded checks (depth 12) | Each mutation becomes a counterexample to the intended property. |
| `prod-ports-miss-mutation4` | Bounded checks (depth 12) | Diagnostic: In production mode alone, mutation 4 has no observable effect at the outputs and passes the output checks. |
| `prod-internal-detect-mutation4` | Bounded checks (depth 12) | Even in production mode alone, the internal check (`ap_erased_internal`) catches mutation 4. |

In the task that finds mutations, auxiliary invariants are removed (`AUX=0`). This is to ensure that the counterexample names only the property broken by the mutation.

## Simulation: same operation sequence with different keys.

[`tb/secret_flow_tb.sv`](tb/secret_flow_tb.sv) applies the same public inputs to both copies one row at a time. Only their keys differ (`key0` and `key1`). After each clock, checks are performed in the following order.

1. **Flow check (`SF_FLOW_*`)**: Compare whether the public outputs of the two replicas match, using the same rules as the table above. Do not use expected values. Same rules as the formal wrapper.
2. **Model matching (`SF_*`)**: Compare the five outputs of each replica with the value of [`model.py`](model.py) and `!==`. If X occurs, it becomes a mismatch.

The model is written as integers per clock cycle, based on the specification in the README. Run the same operation sequence twice, once with each key, to generate expected values for the two copies. The table is written in `model.allowed`, the testbench, and the wrapper.

The flow check can detect leaks only when the two keys differ at the point where a leak occurs. The fixed scenario therefore uses a pair of keys that differ in every bit (`0xa5…` and `0x5a…`), and a pair in which one key is 0. Mutation 2 is also executed in a fixed scenario where the same key is given to both replicas, and it is verified that the flow check reports nothing and only the cross-check with the model finds it.

| Case | Description |
| --- | --- |
| `boundaries` | Fixed scenario (74 rows for 8 bits, 106 rows for 16 bits). All rows in the table are traversed in both production and development. |
| `random-seed*` | Random operation sequence. Select a lifecycle at each reset and choose the two keys independently (10% are the same key). smoke: 300 operations × 1 seed; nightly: 2000 operations × 3 seeds |
| `detect-mutation1`〜`5` | In fixed scenarios, each mutation fails with the expected label. |
| `equal-secrets-detect-mutation2` | Fixed scenario with the same key. The flow check passes but fails in `SF_DBG` (cross-checking with the model). |

## Run the example

```sh
python3 examples/local-secret-flow/run.py
python3 examples/local-secret-flow/run.py --profile nightly
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-secret-flow/formal.py
python3 -m unittest discover -s examples/local-secret-flow/tests -v
```

Simulation uses [Shared simulation runner](../local-common/README.md) and runs only with Icarus Verilog. Configuration uses `kw8` and `kw16`; JUnit has 18 smoke tests and 22 nightly tests (per configuration: 1 fixed, 1 or 3 random, 5 mutations, 1 mutation with the same key, and 1 requirement/coverage judgment). `--demo-bug 1..5` injects mutations into normal cases and exits with code 1. Formal verification has 18 tests (2 configurations × 9 tasks). `formal.py --demo-bug 1..4` introduces mutations into the proof task, causing the proof to fail.

## Requirements and goals

[`requirements.json`](requirements.json) lists 7 requirements and 28 targets. All goals are reachable with only fixed scenarios in both configurations.

| Requirement | Description |
| --- | --- |
| SF-LIFECYCLE | Execute both development and production. |
| SF-STATUS | The state is determined solely by public inputs. A key with a value of 0 is still considered a valid key. Writes take precedence over `start`. |
| SF-SCAN | Production scan outputs do not depend on the key. Erase at the input and discard reads from that clock cycle. Scan in development may reveal the key |
| SF-DBG | Reading the production key yields 0 and is recorded as a rejection Reading the development key and reading a valid result may depend on the key |
| SF-ERR | Error recording must not depend on the key in any lifecycle state A new event takes priority over a clear |
| SF-CT | The result is `din XOR key` while valid, and 0 while invalid |
| SF-ERASE | After reset, erasure, or production scan entry, the old key must not appear anywhere until the key is written next |

## Mutation

| Mutation | Fault | Simulation | Formal verification |
| --- | --- | --- | --- |
| 1 | Do not erase when entering scan in production The key can be shifted out | `SF_FLOW_SCAN` | `ap_scan` |
| 2 | The production debug mask covers only the upper half of the key | `SF_FLOW_DBG` (if the same key, `SF_DBG`) | `ap_dbg` |
| 3 | Record the pre-mask value in the error details for rejected reads | `SF_FLOW_ERR` | `ap_err` |
| 4 | Erasure deletes only the cryptographic copy, leaving the read-back copy | `SF_FLOW_ERASED` | `ap_erased`, or `ap_erased_internal` in production only |
| 5 | Determine "key present" from the key value (non-zero) rather than from a write | `SF_FLOW_STATUS` | `ap_status` |

Mutation 4 does not appear anywhere in the output in production Production reads are rejected, and copies are cleared at the scan input. Checks on outputs alone pass in production (`prod-ports-miss-mutation4`), while checks on internal registers detect the issue. In development, reading the key after erasure returns the old key, so the issue is also detected by output checks.

Mutation 5 is visible only when one of the keys is 0. If neither of the two keys is 0, "key present" becomes 1 for both.

## Unplanned error.

Separately from the above mutations, 11 small errors were injected into the working copy RTL, and executed with fixed scenarios and random operation sequences (seed 17, 300 operations) for both configurations.

| Fault | Fixed scenarios (8-bit, 16-bit) | Visible indication |
| --- | --- | --- |
| Does not cover production key reads at all | `SF_FLOW_DBG` | Flow |
| Record `din` in the details of the error without a key | `SF_ERR` | Model (`din` is public, so it is not a flow) |
| Reverse the bit order of the state readout | `SF_DBG` | Model |
| Ensure key writes do not invalidate the result | `SF_STATUS` | Model |
| Maintain `scan_out` even after scan-out | `SF_SCAN` | Model |
| Reject and record key readouts even in development | `SF_ERR` | Model |
| Error clearing takes precedence over events | `SF_ERR` | Model |
| Clear at the scan input even in development | `SF_STATUS` | Model |
| Erasure does not clear the result register (but invalidates it) | `SF_FLOW_ERASED` | Flow |
| At the production scan-in port, the read-back copy is not cleared | Pass | It is not visible from the output |
| The cipher uses the read-back copy | Pass | There is no difference in behavior (the two copies are always equal) |

"Erasure does not clear the result register" was not found in the initial fixed scenario This is because the development scan after erasure was only 2 clocks, so the old result did not reach the chain output The scan was extended by one clock beyond the chain length, allowing flow checks in both configurations to detect it

"Do not erase the read-back copy at the production scan-in point" is not visible from the output, same as mutation 4. Because the copy is overwritten in the next shift, and reads in between are rejected in production. Running bounded checking (depth 12) with the copy containing this error causes the output check to pass, and the internal check (`ap_erased_internal`) produced a counterexample. "The erase does not erase the result register" produced counterexamples in both the output check (`ap_erased`) and the internal check.

## Verification scope and limitations

- The check targets are the port's digital value and the clock. It has not been verified that the key does not leak due to power consumption, electromagnetic radiation, delay differences, or fault injection.
- This is a two-state check. Analysis of the path conveying X is not handled.
- For outputs marked as allowed to depend on the secret (development reads and scan, and valid results), this check does not establish which information or how much of it is disclosed. The amount of leakage within the permitted range cannot be measured by this method.
- The assumption is that the lifecycle changes only during reset. Circuits where inputs change during operation are not handled. Methods for transferring keys when moving from development to production are not handled.
- Internal inspection (`ap_erased_internal`) views internal registers only via the output `f_secret` when using FORMAL. Simulation does not directly compare internal registers.
- Keys can only be written from the outside. Does not handle reading from OTPs, key hierarchies, or authentication.
- Only supports erasure methods that complete in one clock cycle. Does not handle intermediate states of erasure spanning multiple clocks.
- Not cross-checked against standards or specification documents for information flow inspection. The example makes no claim of certification or conformance.

## Verification record

On 2026-11-21, executed with Python 3.13, Icarus Verilog 14.0 development version, Verilator 5.052 (lint), YoWASP version Yosys 0.70 and SBY, and Z3 4.15.3.

- Simulation: smoke (seeds 17, 3, 100) 18 tests, nightly (`--timeout 60`) 22 tests, all passed. Reached both configurations for 28 targets. `--demo-bug 3` has exit code 1.
- Formal: 18 cases (2 configurations × 9 tasks) as expected. Each task took 4–5 seconds, about a minute and a half in total, while other jobs were running. Separate runs used temporary plans that omitted the auxiliary invariants. Both configurations returned UNKNOWN, with and without the internal checks.
- Self-test: 19 cases (about 13 seconds). Includes actual execution of the 2 formal tasks. Fails without Icarus and the formal tool.
- Lint: With `--lint-only --Wall`, for 2 configurations × 0–5 mutations, and when `FORMAL` is defined, 0 warnings.
- 11 unplanned errors (table above).

This example has not been run on Linux or with kirimasim.
