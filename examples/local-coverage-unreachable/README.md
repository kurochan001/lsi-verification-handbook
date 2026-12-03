# Classifying code coverage gaps using witnesses and unreachability proofs

[日本語](README.ja.md)

Code coverage gaps include both points that need more tests and points that no input can reach. Add tests for the former and remove the latter from the mandatory set with supporting evidence. Classify the gaps left by the [Code coverage examples](../local-code-coverage/README.md) baseline tests with formal `cover`, which can produce a witness, and `prove`, which can prove a point unreachable. Record exclusions in [Ledger](exclusions.json) and verify that the proofs, assumptions, source hashes, and tool versions match this execution.

See [Code coverage techniques](../../docs/method/code-coverage.md#3-analyze-gaps-and-identify-the-tests-needed) for the reasoning behind this analysis. This tutorial provides execution examples for the parts where "proofs of unreachability can be shown." It is not a substitute for commercial unreachability analysis tools.

## Classification rules

```mermaid
flowchart TD
  accTitle: Classify unmet items by reachability examples and proofs
  accDescr: For each unmet item, apply cover to the conditions that pass through that item If a reachability example is obtained, the item is reachable, and the input sequence is added as a test If not obtained, apply prove to show that the path is not taken If the inductive proof holds and the only assumption is reset, it can be excluded as unreachable Use a proof with different assumptions as a conditional exclusion only if every required behavior is reachable under those assumptions. Otherwise invalidate the exclusion. If the proof does not complete, leave the item unclassified
  U["Uncovered item<br/>Express its hit condition as a formula"] --> C{"cover<br/>Is there a trace that reaches the target?"}
  C -->|Yes| R["Reachable<br/>Use the input sequence as an additional test"]
  C -->|Not at the determined depth| P{"prove<br/>Does the induction proof succeed?"}
  P -->|Does not hold, only bounded verification| N["Unclassified<br/>Do not exclude"]
  P -->|Proven| A{"Were assumptions<br/>other than reset used?"}
  A -->|Unused| X["Unreachable<br/>Can be excluded"]
  A -->|Used| G{"Under those assumptions,<br/>can the required behavior be reached?"}
  G -->|All can be done| K["Conditional exclusion<br/>Record the assumptions and scope"]
  G -->|Some cannot be done| I["Invalid<br/>The assumptions are too strong"]
```

| Formal results | Category | Treatment |
| --- | --- | --- |
| `cover` produced a reaching example | Reachable | Save the input sequence and use it as material for additional tests. Do not exclude |
| `cover` is unreached at the chosen depth. `prove` succeeds by induction with reset as the only assumption. | Unreachable | Record in the ledger and remove from mandatory items |
| As above, using contractual assumptions (such as functional modes). Under those assumptions, all required behaviors are reachable. | Conditional exclusion | Record assumptions and scope in the ledger. Cannot be used in modes where the assumption does not hold. |
| `cover` was not reached and `prove` did not establish a proof (induction did not finish, only bounded `bmc` passed, or the proof was never run). | Unclassified | Do not exclude. Proceed to one of the following: increase depth, prove auxiliary invariants, or add tests |
| `prove` holds, but under the used assumptions, some required behaviors are unreachable | Invalid | The assumptions are too strong. Do not use this proof as a basis for exclusion |
| Tool errors, timeouts, missing logs or witness files, or incorrect number of compiled assumptions | Error | Do not count toward any classification. Execution failed |

Not reaching at a determined depth is different from being unreachable. Unreachability can be asserted only when an inductive proof holds.

## Target

Two circuits are used.

| Circuit | Role | Measured coverage |
| --- | --- | --- |
| [`command_unit.sv`](../local-code-coverage/rtl/command_unit.sv) (RTL for the code coverage example. No changes) | Classify each observed coverage gap and replay reachability witnesses in simulation | Measured with Verilator 5.052 |
| [`guarded_unit.sv`](rtl/guarded_unit.sv) (RTL in this example) | Items requiring proof assistance, items at deep levels, items with assumptions, and two types of negative examples | Not measured. Items are pointed to by source comment labels (`GU_*`) |

Like `command_unit`, `guarded_unit` accepts a request, performs the operation if permitted, and rejects it otherwise. It adds the following three features.

- **`GU_STALL`**: If waiting for a response without `resp_ready` takes 12 cycles, `stalled` is asserted. It takes 15 steps from reset.
- **`GU_GUARD`**: A defensive check that asserts `fault` if the wait counter `held` is at or above the upper limit. The counter stops before reaching the upper limit, so this branch is not taken.
- **`GU_TEST`** returns a fixed pattern only when `test_mode` is 1. In functional mode, the contract fixes `test_mode` to 0.

### Items and expressions

[`items.json`](items.json) is the table of items. Each item has the target circuit, an expression for the conditions to traverse the item, the search depth, assumptions and lemmas to use, and the expected classification. Items for the measured circuit also include Verilator points (type, line, name).

The expression is written using values before the edge, representing the condition under which the statement is executed at the rising edge of that clock. For example, line 25's `else` (response hold) is `rst_n && state==RESP && !resp_ready`.

The runner adds assumption and check statements before the final `endmodule` of the RTL copy. Do not modify the repository's RTL.

```systemverilog
 reg f_past=1'b0;
 always @(posedge clk)begin
  f_past<=1'b1;
  if(!f_past)as_initial_reset:assume(!rst_n);
  if(f_past)begin
   target:cover(rst_n && state==RESP && !resp_ready);   // In prove, assert(!(...))
  end
 end
```

The assumption `as_initial_reset` that asserts reset in the first step applies to all tasks. Since this is also an assumption, record it in the ledger.

## What to verify

### 1. Correspondence between measured unmet items and requirements

Measure the 8-bit configuration with the same RTL, [C++ harness](../local-code-coverage/sim_main.cpp), measurement options, and baseline tests as the code coverage example. Use only DBs that passed the functional comparison. The baseline suite misses ten coverage items in all, comprising two lines, four branches, one FSM state, and three FSM transitions. Require a one-to-one correspondence between these 10 items and the 10 items of the measured circuit. Uncovered items without corresponding items, or items that are no longer uncovered, result in failure.

Uncovered items for expressions (3 items) and toggles (41 items) are not classified in this material. Record only the counts.

### 2. Category

| Item | Circuit locations | Category | Evidence |
| --- | --- | --- | --- |
| `cu-branch-l20-else` | Branch where an unauthorized request proceeds to `DENY` | Reachable | 3-step reachability example |
| `cu-branch-l25-else` and `cu-fsm-arc-resp-resp` | Response hold | Reachable | 5 steps |
| `cu-branch-l38-if` | XOR operation | Reachable | 4 steps |
| `cu-branch-l43-if`, `cu-line-l24`, `cu-fsm-state-deny`, `cu-fsm-arc-deny-resp` | Denial path and `DENY` state | Reachable | Four steps each |
| `cu-line-l26-default` and `cu-fsm-arc-default-idle` | The `default` of `case` and the transition generated by the tool | Unreachable | Proof by induction. All four values of the 2-bit state are enumerated before `default` |
| `gu-deny` | `GU_DENY` | Reachable | 4 steps |
| `gu-stall` | `GU_STALL` | Reachable | Explored to depth 24, with a reachability example of 15 steps |
| `gu-guard` | `GU_GUARD` | Unreachable | Proof by induction. Prove the auxiliary `ah_held_in_range` (`held<LIMIT`) in the same task |
| `gu-test` | `GU_TEST` | Conditional exclusion | Proof under the assumption `as_functional_mode` (`!test_mode`). Limited to functional mode |

The two `default` cases are the same two that the code coverage example lists under `not_required` in its [Plan](../local-code-coverage/coverage-plan.json), with a written rationale. This material provides proof for that reason.

### 3. Return reachability examples to simulation

The 8 reachable items of the measured circuit are executed by taking the input sequences of the reachability examples from the witness file and using them as simulation vectors. The expected values are determined independently of the input by the Python model of the code coverage example. It requires passing the functional comparison and that the Verilator points for that item actually hit. If a typo in the expression caused reachability to a different location, it fails here.

After adding the counters from the baseline to those from eight replays, two uncovered points remain across line, branch, and FSM coverage. Verify that these two cases agree with both the exclusions in the ledger and the entries marked `not_required` in the code coverage example (`measured-closure`).

Each reachability witness is a near-shortest input sequence satisfying the condition. Values are compared, but boundary values and targeted combinations are not tested. Used as a starting point when creating additional tests.

### 4. Negative case: a finite-depth miss cannot establish unreachability

`gu-stall-shallow` is a diagnostic item that examines `GU_STALL` at depth 8.

| Task | Result | Reading |
| --- | --- | --- |
| `cover` (depth 8) | Uncovered | Only not reached in 8 steps |
| `bmc` (depth 8) | Pass | A bounded check establishes that the target is not reached within eight steps. |
| `prove` (depth 8) | Basic case passes, induction fails (SBY state is `UNKNOWN`) | Not proven |
| `cover` (depth 24, item `gu-stall`) | Reached in 15 steps | Actually reachable |

Even if the first three are present, the classification is "Unclassified". The ledger checker reports `LEDGER_BOUNDED_ONLY` for any row that cites a passing `bmc` run as its evidence.

`gu-guard-no-helper` is the item that attempts to prove `GU_GUARD` without assistance. This branch is actually unreachable, but the induction does not terminate. Because counterexamples can be generated in any number of steps starting from a state unreachable from reset (where `held` is at or above the upper limit). The branch stays unclassified until we **Prove** the auxiliary invariant `held<LIMIT`. Assuming the invariant would not establish unreachability.

### 5. Negative example: Unreachable due to overly strong assumptions

`gu-deny-overconstrained` places the assumption "requests are always permitted" `as_always_permitted` and examines `GU_DENY`. `prove` holds. Under the same assumptions, check reachability for computation, rejection, holding a response and detecting excessive wait. The rejection target (`g_deny`) cannot be reached. Since the assumption eliminates required behaviors, the classification is "invalid". `gu-deny` without the assumption is reached in 4 steps.

With the contractual assumption `as_functional_mode`, all four behaviors can be reached. This difference distinguishes contractual assumptions from overly strong assumptions.

The list of required behaviors is determined by a person from the specification and written in the `goals` of [`items.json`](items.json). If the list has omissions, overly strong assumptions will be missed.

### 6. Inspection of the exclusion ledger

[`exclusions.json`](exclusions.json) has four exclusions. For each item, record its description, target-source SHA-256, expression SHA-256, proof task name, method, engine, depth, assumptions, auxiliary information, rationale, review date, and expiration conditions. Record Verilator points for measured items. The tool versions (Yosys 0.70, Z3 4.15.3) are at the top of the ledger.

Cross-check with the results of this execution; if any of the following are present, mark as failed.

| Check label | Items to mark as failed |
| --- | --- |
| `LEDGER_NO_PROOF` | No proof record exists. This run did not establish the proof. Refers to a different task or engine. |
| `LEDGER_STALE_SOURCE` and `LEDGER_STALE_EXPRESSION` | The target RTL or item expression changed after the record was made. |
| `LEDGER_ASSUMPTIONS` and `LEDGER_HELPERS` | No assumption or auxiliary record exists. Does not match the assumptions and auxiliaries of the compiled model. |
| `LEDGER_REACHABLE` | Excludes items that have reachability examples. |
| `LEDGER_BOUNDED_ONLY` | An item was excluded on the strength of a bounded check alone, or before it was classified |
| `LEDGER_OVERCONSTRAINED` | Excluded by proofs that rely on invalid assumptions |
| `LEDGER_TOOL_VERSION`, `LEDGER_POINT`, `LEDGER_NO_REVIEW`, `LEDGER_UNKNOWN_ITEM` | Differences in tool versions and points, missing reasons/reviews/expiry conditions, items not in the item list or duplicates |

The runner rewrites the ledger copy in six ways and verifies that each is rejected with the expected label (proof removal, old hash, assumption removal, addition of reachable items, addition of items with only bounded checks, addition of items with overly strong assumptions). Also requires that items classified as excludable match the ledger items.

The list of assumptions is taken not from the task definition but from the list of `assume` in the model actually compiled by Yosys. The task becomes an error if the number of assumptions increases or decreases by one.

## Run the example

You need Verilator 5.052, a C++20 compiler, make, and the versions of Yosys, SBY, and Z3 pinned in [Shared formal verification procedure](../local-formal-common/README.md). Run from the repository root.

```sh
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-coverage-unreachable/run.py --out artifacts/coverage-unreachable
python3 examples/local-coverage-unreachable/run.py --profile nightly --out artifacts/coverage-unreachable-nightly
python3 -m unittest discover -s examples/local-coverage-unreachable/tests -v
```

For the 10 reachable items, nightly also runs the reverse task (`prove` that the item cannot be reached) and checks that a counterexample starting from reset refutes the claim. Since randomness is not used, `--seed` does not change the results.

The available options are `--timeout` (simulation and version queries), `--build-timeout` (Verilator build), `--formal-timeout` (one SBY task), `--jobs` (parallel jobs), `--verilator`, `--sby`, `--yosys`, `--smtbmc`, `--witness`, and `--out`. The tool preserves existing output.

You can inspect a different ledger with `--ledger`. If the ledger lists the reachable goal `gu-deny` as an exclusion, `ledger-accepted` fails with `LEDGER_REACHABLE` and exits with status 1.

## Pass criteria and evidence

The scheduled checks are 42 smoke tests and 52 nightly tests. The exit code is 0 only when everything is complete and passes. [Requirements catalog](requirements.json) contains eight requirements. Each check belongs to exactly one requirement. `UR-CROSS` runs only in nightly. Before execution, reject any check that belongs to no requirement and any coverage goal that has no corresponding check.

Save the following to the output destination.

- `manifest.json`: the item list, definitions of every task, the checks, and SHA-256 hashes of all inputs (four files and the RTL from this example, plus the RTL, harness, plan, and runner from the code-coverage example).
- `tools.json` and version log.
- `measured-baseline/`, `replay-*/`: vectors, logs, waveforms, `coverage.dat`.
- `tasks/<task>/`: copies of RTL with added tests, `task.sby`, SBY working directory (logs, VCDs and witness files for counterexamples and reachability examples), `result.json`. Reachability examples include `reach-inputs.json` with extracted input sequences.
- `classification.json`: per-item classification, and results, assumptions, auxiliary proofs, and points for `cover` and `prove`.
- `ledger-audit.json`, `coverage.json`, `summary.json`, `junit.xml`.

## Verification scope

On 2026-11-20, with Python 3.14 on macOS arm64, Verilator 5.052, YoWASP version Yosys 0.70 (including SBY), and Z3 4.15.3, 42 smoke tests, 52 nightly tests, and 21 self-tests succeeded. The classification is: reachable 10, unreachable 3, conditionally excluded 1, unclassified 2, invalid 1 (the 3 items in unclassified and invalid are diagnostic items prepared as negative examples). We also confirmed that execution with the ledger rewritten to `--ledger` exits with code 1. `guarded_unit.sv` has 0 warnings with Verilator lint (`-Wall`) and can also be read by Icarus Verilog 14 and Yosys. This example has not been run on Linux.

The following items are outside the scope of this exercise.

- Unreached expressions and toggles are not classified. Among the code coverage examples, only 10 items for lines, branches, and FSMs are in scope. The 16-bit configuration is also out of scope.
- The item expressions are written by humans reading the source. There is no mechanism to automatically generate expressions from Verilator points. In the measured circuit, re-execution of reachable cases detects expression errors, but expressions for unreachable items cannot be verified by re-execution. If the expression is too narrow, it proves reachable locations as unreachable. This is a review target.
- Coverage of `guarded_unit` has not been measured. The mapping between the four labels and Verilator points has not been verified.
- This is a single-clock, two-value model. X and Z, asynchronous resets, and multiple clocks are not handled. `default`, which is not reachable with two values, may be exercised through X propagation or fault injection. Before excluding a protection path, decide whether it needs verification by fault injection.
- The proof is under the assumption that reset is applied first. It does not apply to circuits used without reset.
- A single Z3-based SMT engine handles bounded model checking and induction. For large circuits, neither may terminate. In that case, it becomes "Unclassified" and cannot be excluded.
- It is not a substitute for commercial unreachability analysis tools or features that automatically reflect exclusions in coverage databases.

## Primary sources

- [SBY documentation](https://yosyshq.readthedocs.io/projects/sby/en/latest/): `cover`, `prove`, and `bmc` modes, and the result status.
- [Yosys documentation](https://yosyshq.readthedocs.io/projects/yosys/en/latest/): Model loading and witness file format.
- [Verilator coverage description](https://verilator.org/guide/latest/simulating.html#coverage-analysis): Definition of line, branch, and FSM points.
- [Code coverage techniques](../../docs/method/code-coverage.md), [Formal verification methods](../../docs/method/formal-verification.md): Recording exclusions and reading assumptions and bounded checks.
