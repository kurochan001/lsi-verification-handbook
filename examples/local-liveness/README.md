# Proving eventual completion under fairness assumptions

[日本語](README.ja.md)

Verifies that "accepted request 1 will eventually complete" in a round-robin arbiter with two requesters. The environment may hold `enable` inactive for arbitrarily long intervals. The only assumption is that **Enables infinitely during infinite execution**. Does not impose a deadline in terms of cycles.

Read this example alongside [Example of deadline-bound progress](../local-progress/README.md). Deadline-bound progress checks for finite deadline violations. This example converts paths that never complete into cycles of a finite-state machine for checking.

## Contract between circuit and environment

Each requester holds at most one pending request. Issue a request only when `ready`, and allow reissuing in the same cycle as completion. Arbitrate pending requests when `enable`; if both are pending, select by round-robin. Assume reset only for the first cycle; do not allow reset thereafter. This proof excludes contracts that allow reset to cancel an outstanding request.

An independent `owed` flag tracks the outstanding obligation for request 1. It remains set even if the RTL drops the request. The finite state space to be proved consists of `turn`, `pending[1:0]`, and `owed`, totaling 4 bits. Request 0 has a symmetric contract. This proof covers request 1.

<a id="証明方式"></a>

## Proof method

The pinned macOS arm64 OSS CAD Suite does not include `suprove`, which SBY uses for `live`. For this finite-state machine, the example implements an exact liveness-to-safety conversion and proves the property without a depth bound using SBY `prove` and ABC PDR. Do not report that `live` mode was executed.

```mermaid
flowchart LR
  accTitle: Investigate infinite incompleteness as a finite cycle
  accDescr: Arbitrarily save incomplete states reachable from reset, and search for a non-empty cycle that returns to the same state without completion. If the cycle includes an enable, repeating it gives a fair infinite path on which the request never completes.
  R["Reachable from reset"] --> S["Preserve incomplete state"]
  S --> W["Transition without completion<br/>Record whether enable occurs"]
  W --> C["Matches all saved states"]
  C -->|&quot,Non-empty cycle with enable&quot,| B["Fair infinite incomplete path"]
```

Save an arbitrarily chosen state in which the request is outstanding, then look for a loop that returns to exactly the same values of all state variables without ever completing request 1. If enable is present in the cycle, iterating it yields an infinite incomplete execution that satisfies fairness. If a finite graph has a fair infinite unfinished path, a non-empty transition sequence that returns to the same state is obtained, satisfying this condition. The same check can therefore establish eventual completion without a fixed time limit. Except for auxiliary bits for snapshots and history, do not omit states that affect transitions.

Even with a Python model separate from the prover, the reachability graph from reset is enumerated in full, and it is checked whether there is a fair cycle in the unfinished strongly connected components. The correct circuit has 8 states. The faulty implementation that loses requests has 12. Replay recomputes every state, output, and snapshot from the inputs in the counterexample VCD. It verifies that the prefix is reachable and that the loop can actually repeat.

Refer to [Liveness-to-safety transformation for finite-state models by Schuppan and Biere](https://fmv.jku.at/papers/SchuppanBiere-STTT-5-2-3-2004.pdf) for the basis of the method. This example is specific to this simple arbitration contract and is not a tool that converts general LTL formulas.

## Execution and 5 tasks

Prepare [Full environment and fixed OSS CAD Suite](../../tools/ENVIRONMENT.md).

```sh
artifacts/toolchains/full/python/bin/python examples/local-liveness/run.py \
  --oss-home artifacts/toolchains/full/oss/oss-cad-suite \
  --timeout 1800 --out artifacts/liveness
```

| Task | Condition | Required results |
| --- | --- | --- |
| `fair-proof` | Normal circuit with fairness | Unbounded proof with PDR; no cycles in the Python graph either |
| `no-fairness` | Normal circuit without fairness | Reproduce a counterexample where enable stalls indefinitely |
| `starvation` | Fixed priority for requester 0, with fairness checking enabled | Reproduce a counterexample where request 1 starves even when enable arrives repeatedly |
| `lost-request` | Request 1 is lost when enable stops; fairness is maintained | Reproduce a counterexample where completion does not occur while debt remains |
| `reachable-long-wait` | Normal circuit | Reach the three covers: acceptance, completion, and 16-cycle stall |

Only the cover uses a bounded-depth search of 32. Checking that a 16-cycle stall is reachable does not impose a deadline on the design. For the three counterexample tasks, detection succeeds only when the planned assert, exit code, counterexample waveform, witness, and independent replay are all present. Timeout, UNKNOWN, and ERROR are not treated as detection of infinite waiting.

`--out` stores the fixed plan, compiled properties and assumptions, SBY logs, VCDs and witnesses, `state-graph.json`, and `lasso.json` with the lengths of the prefix and the cycle. Cross-check the source and external tool contents before and after execution.

## Scope

It is single-clock, two-valued, with initial reset, two requesters, and a fixed configuration. Fairness is imposed only on the external enable; it does not assume arbitration fairness or eventual completion. The conclusion cannot be used in environments that cannot satisfy fairness. CDC, intermediate reset, and any number of requesters require a separate model and proof. The entire product scheduler also requires a separate model and proof.
