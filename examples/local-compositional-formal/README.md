# Checking assume–guarantee contracts and proof dependencies

[日本語](README.ja.md)

Wire the sender, which holds its request, to the receiver, which captures the data at the start of the request. For the receiver's result to be correct relative to the data at acceptance, the sender must hold the pending valid and data, and the wiring must not corrupt them. This teaching material divides this contract into individual proofs for the sender, wiring, and receiver, and cross-checks the assumption-guarantee correspondence in a ledger.

## 1. Circuit contract

The data is 8 bits. The sender captures a new `issue/value` when idle or when the preceding request is accepted. After asserting valid, it holds the request until ready. The receiver saves the data on the first edge it sees valid, and presents ready on the next edge to accept. The result is the saved value XOR `0xA5`. Synchronous reset cancels incomplete requests.

| Proof ID | Target and guarantee | Input assumptions |
| --- | --- | --- |
| producer | The actual transmitter holds valid and data while waiting (`ag_source_hold`) | Initial reset. ready, etc. are optional.  |
| connection | Focusing only on wiring, holding also holds at the receiver's input (`ag_sink_hold`). Neither block's RTL is included.  | Initial reset and the source-side exit `ag_source_hold`.  |
| consumer | At the actual receiver, acceptance and done correspond, and the result becomes the accepted value XOR `0xA5`. | Initial reset and the receiver-side entry `ag_sink_hold`.  |
| integration | Combine the transmitter-side, wiring, and receiver-side implementations, and prove the result directly. | Initial reset only. Do not assume the contract.  |

```mermaid
flowchart LR
  accTitle: Independent cross-checking of the handoff of the hold contract.
  accDescr: The producer guarantees that its output stays stable. The connection assumes that guarantee and in turn guarantees stability at the receiver input. The consumer uses that guarantee to prove its result. The integration task directly proves the combined implementation without relying on the other proofs. It independently checks the compositional result.
  P["producer<br/>Guarantees ag_source_hold"] -- "ag_source_hold" --> C["connection<br/>Guarantees ag_sink_hold"]
  C -- "ag_sink_hold" --> A["consumer<br/>Guarantees the result"]
  I["integration<br/>Direct proof of the integrated implementation"] -. "Verification" .-> A
```

`contracts` in [Dependency registry](plan.json) records which proof guarantees discharge which assumptions. consumer depends on connection, and connection depends on producer. The proof leaves ready unconstrained, so it makes no assumption about how the receiver behaves. Dependencies are unidirectional and do not form cycles. Therefore, if all three proofs hold, `ap_done` and `ap_result` are derived for the combined implementation.

Integration is **It is not a result derived from the other three proofs**. This independent cross-check proves the same property directly on the combined implementation. It is not listed as a dependency in the ledger. This small circuit can be directly proven as a whole, so it can be used for cross-checking. It does not demonstrate speedup through proof partitioning or algorithms that automatically derive arbitrary contracts.

## 2. Derive the assumption and guarantee from one statement

`contract_formal.sv` contains just two hold-contract statements: `ag_source_hold` at the producer output and `ag_sink_hold` at the consumer input. In their written form, the former is the producer's guarantee (assert), and the latter is the consumer's assumption (assume). In the connection proof, `formal_tasks.py`'s `prepare` uses Yosys's `chformal` to swap the roles of the same two statements, making the former an assumption and the latter a guarantee.

Strengthening only the assumption causes the connection proof to fail, and weakening the statement makes it unable to detect wiring and sender-side valid mutations, causing failure. Rewriting the statements separately by role results in a mismatch in the compiled `src`, so it is rejected during ledger cross-checking.

## 3. Run the example

Prepare [Fixed versions of YoWASP, SBY, and Z3](../local-formal-common/README.md) and use its Python.

```sh
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-compositional-formal/run.py \
  --formal-python artifacts/toolchains/formal-venv/bin/python \
  --out artifacts/contract-proof
python3 -m unittest discover -s examples/local-compositional-formal/tests -v
```

Regardless of profile, execute the 18 internal formal tasks and the 16 parent checks. `--timeout` is the limit for each task, and `--child-timeout` is the overall limit for the internal proof runner. The bound is 8 steps, and the 4 normal guarantees require induction completion. Distinguish from BMC and cover.

The internal `formal_tasks.py` is a registered child entry point. `--suite formal` and full example execution are launched only once from the parent, and dependency checks are always performed. Do not use the success of only the internal subtasks to complete the final dependency ledger.

## 4. Diagnostics and artifacts

The breakdown of the 18 tasks is as follows.

| Type | Count | Description |
| --- | --- | --- |
| Normal proofs | 4 | producer, connection, consumer, integration |
| Reachability checks | 4 | Cover with the same configuration and assumptions as each proof. Antecedents for operation, wait, and hold; non-zero values |
| Mutation | 6 | Sender data and valid, receiver, wiring data and valid, combined implementation |
| Counterexamples with assumptions removed | 2 | consumer's `ap_result`, connection's `ag_sink_hold` |
| Permanent reset diagnosis | 2 | Proof and unreachability |

With permanent reset, prove reports PASS, while normal-operation covers remain unreached. Do not reuse the pass result of this diagnosis for standard guarantees.

The parent's 16 judgments consist of internal task success, normal dependency cross-checking, and 14 diagnoses.

| Diagnosis | Reason for rejection |
| --- | --- |
| Missing or duplicate proofs | Scheduled proof results do not match |
| Failure or BMC-only results | Proofs not completed by induction |
| Outdated source or insufficient source list | Differs from current source or does not include compilation targets |
| Circular dependencies or isolated proofs | Dependencies are not closed |
| Modification of the property list, replacement of the permanent reset proof | The assert, assume, and cover results from compilation differ from the plan |
| Modification of parameters | ROLE and others differ from the plan, MUTATION and LOCK_RESET are not 0, ASSUME_HOLD is not 1 |
| Unresolved assumptions | Assumptions remain that do not apply to `contracts` or the initial reset |
| Dependencies without contracts | The edges of `requires` do not match `contracts` |
| Assumptions and guarantees are separate statements | Compilation results of properties with the same name have different `src` |

Each diagnostic must be rejected, and rejected for the intended reason A dependency checker is neither a prover that verifies proof validity on its own nor a tamper-detection mechanism Cross-check actual proof results against compilation results Assumption validity is confirmed by proof, and contract appropriateness against the specification is confirmed by review

Save SBY settings, post-compilation property lists, logs, counterexamples and reachability traces in `tasks/`; save dependency order and JSON/JUnit for each diagnostic in the parent Report the 18 task runs and 16 check results separately. Adding the two counts would overstate the number of independent proofs.

The model uses a single clock, two-state values, and synchronous reset. Resets after the initial one can also occur arbitrarily. The proof does not cover physical timing, CDC/RDC, four-state operation, or eventual completion when a peer can stall indefinitely. Used together with [Proof partitioning](../../docs/method/formal-verification.md#43-check-dependencies-between-assumptions-and-guarantees).
