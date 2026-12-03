# Proving that execution time is independent of secret values

[日本語](README.ja.md)

If comparison is short-circuited at the first mismatch, the number of matching bytes up to that point becomes visible in the processing time. This example constructs a circuit that always compares all bytes, proving that the values and timing of public signals match even with different secret values. Supplements the perspective of examining information flow for [Security lifecycle](../local-secure-lifecycle/README.md) authority and lock verification.

## Compare two executions side by side.

```mermaid
flowchart LR
  accTitle: Compare the public signals of two executions with different secret values.
  accDescr: Provide independent secret values to two comparison circuits that share start, guess, result_ready, and reset. Prove agreement on ready, busy, result_valid, and public_status, a fixed completion time, and the correct comparison result for the values sampled at acceptance. The match of the comparison result explicitly permits publication.
  P["Common public input"] --> A["Comparison circuit A"]
  P --> B["Comparison circuit B"]
  S0["Arbitrary secret value A"] --> A
  S1["Arbitrary secret value B"] --> B
  A --> C["Public signal match and fixed latency"]
  B --> C
```

The method of proving by providing independent secret inputs to two circuits with the same public input is called self-composition. Constant-time verification comparing two executions is also used in [Verifying Constant-Time Implementations](https://www.usenix.org/conference/usenixsecurity16/technical-sessions/presentation/almeida). This example shares `rst_n`, `start`, `guess`, and `result_ready`, and makes only `secret` independent. The secret input may change every cycle; no assumption is made to stabilize it.

The circuit captures the secret value and comparison value at `start && ready`, and compares one byte per cycle. Assert `result_valid` exactly `BYTES` cycles after the acceptance edge, with `match` indicating a match or mismatch. All bytes are processed regardless of the mismatch position. The result is held until received, and start during processing or while the result is pending is ignored. Reset cancels the processing.

The example permits disclosure of `match` when `result_valid` occurs (declassification). The specification allows different secrets to yield different match results, so the two circuits’ `match` outputs are not compared with each other. Instead, it is verified with a separate expected value that each matches the equality check of the secret value and the comparison value at acceptance. `match` stays at 0 during processing, revealing no partial match. During the wait state, it only holds the last published result (0 after reset) and does not follow the secret input.

## Properties to prove

| Properties | Description |
| --- | --- |
| `ap_timing` | The ready, busy, and result_valid signals of the two circuits match, and also match the independent fixed-time model. |
| `ap_public` | public_status does not depend on the secret value. |
| `ap_match_quiet` | During processing, the `match`/mismatch signals of both circuits are 0. |
| `ap_match_idle` | During waiting, both circuits' `match` values remain unchanged |
| `ap_result` | The results match the equality checks of the two values captured at acceptance |
| `ap_hold` | Hold the result until it is accepted, unless reset occurs first. |
| `ai_model_bounds` | Auxiliary invariant that the remaining proof cycles are within the range of 0 to BYTES |

The only assumption is that reset is asserted on the first clock. Subsequent resets, requests, and waiting-for-reception are arbitrary The covers are seven: match, mismatch, different results between the two circuits, mismatch at the first byte, mismatch only at the last byte, waiting-for-reception, and reset during processing For the mismatch position cover, use the conditions saved at acceptance

## Running the example and detecting implementation faults

Use the [Shared formal verification procedure](../local-formal-common/README.md) open-source environment.

```sh
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-constant-time/run.py
python3 -m unittest discover -s examples/local-constant-time/tests -v
```

The configurations are `bytes2` and `bytes4`. Each configuration runs a k-induction proof starting at depth 8, a cover check at depth 12, and BMC for four mutations. Together the configurations yield 12 tasks and 12 JUnit cases. The proof must complete induction as well as checking through depth 8.

| Mutation | Fault | Planned counterexamples |
| --- | --- | --- |
| 1 | Stop comparison at the first mismatch | `ap_timing` |
| 2 | Output 1 bit of the secret value being processed to public_status | `ap_public` |
| 3 | Do not reflect the last byte in the result | `ap_result` |
| 4 | Read the input being processed instead of the captured secret value | `ap_result` |

`--demo-bug 1..4` introduces errors into the proof targets and confirms that the proof fails. Six Icarus self-tests check latency at each mismatch position, changes to the inputs and start while busy, result retention, cancellation and working-register clearing on reset, and detection of all four mutations.

On 2026-11-07, all 12 tasks passed with the pinned YoWASP Yosys, SBY, and Z3 versions. The SBY tasks took about 28 seconds in total. All six self-tests also passed with Python 3.14.7 and the Icarus Verilog 14.0 development build. Linted both configurations and mutations 0–4 with Verilator 5.052. Refer to [SBY property description method](https://yosyshq.readthedocs.io/projects/sby/en/stable/verilog.html); the circuit and verification harness were created for this tutorial.

## Verification scope

The observation targets of this proof are the digital values of the public ports and the number of clock cycles. The proof does not establish resistance to physical side channels such as power consumption, electromagnetic emissions, or timing differences, or to cache-based or other side channels on hardware. Additionally, the disclosure of comparison results, number of trials, key storage, and the overall security of the authentication protocol must be designed separately.
