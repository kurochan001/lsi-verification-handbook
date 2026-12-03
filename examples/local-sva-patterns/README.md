# Binding a reusable property library and comparing results across two tools

[日本語](README.ja.md)

The same property patterns recur across different circuits. Examples include holding a value stable during a stall, keeping exactly one bit set, and responding within N cycles. This material groups these properties into seven modules and attaches them externally to the target circuit using `bind`. The target RTL is not edited.

The same properties are written in two ways.

- **Assertion form**: A concurrent assertion written using `assert property`. It is easy to read and has a form close to the specification.
- **Auxiliary register form**: The property has been rewritten to use a few registers and one `bad` signal. The checker uses only immediate assertions inside clocked `always` blocks.

The reason for writing it in two ways is that the supported syntax differs between tools. The pinned Verilator 5.052 parses many concurrent assertions, while the open-source frontend in Yosys 0.70 parses none. Furthermore, tests in this material revealed that there are constructs that Verilator accepts but does not evaluate correctly. Therefore, each form is verified using three tests: a passing test, a failing test, and a test where the antecedent never holds, and the results of the two forms and two tools are cross-checked.

The basics of SVA lie in [Minimal SVA example](../local-sva/README.md) and [Verification procedure using SVA](../../docs/method/sva-verification.md). The concept of formal verification lies in [Formal verification procedure](../../docs/method/formal-verification.md).

## Property library

Located in `sva/`. Each module exposes only the clock, reset, and signals referenced by its property.

| File | Properties | Center of assertion forms | State held by the auxiliary register form |
| --- | --- | --- | --- |
| [`pat_hold.sv`](sva/pat_hold.sv) | Holding while waiting: `valid` holds `valid` and payload while waiting for `ready` | `valid && !ready \|=> valid && $stable(data)` | Wait and value from one cycle ago |
| [`pat_onehot.sv`](sva/pat_onehot.sv) | one-hot: Exactly one bit is high during `en` | `en \|-> $onehot(vec)` | None (determined by `vec & (vec - 1)`) |
| [`pat_within.sv`](sva/pat_within.sv) | Response within N cycles | `req \|-> ##[1:N] ack` | Elapsed cycles of an unanswered request (N bits) |
| [`pat_nodup.sv`](sva/pat_nodup.sv) | No duplicates: Do not restart an identifier before it completes | Per identifier: `start \|=> !start until_with done` | "Started" bit per identifier |
| [`pat_pipe.sv`](sva/pat_pipe.sv) | Fixed-delay data correspondence: The accepted value appears exactly `LAT` cycles later | Capture the value with a local variable and compare it after `##LAT` | `LAT`-stage shift register |
| [`pat_order.sv`](sva/pat_order.sv) | Data ordering by tag tracking: Track one item, wait for the number of preceding items, and compare the content | Local variables and infinite-range repetition (as shown in the table below, not used) | Tracked value, number of preceding items, and inventory count |
| [`pat_cross.sv`](sva/pat_cross.sv) | Multiclock: An event accepted on `clk` must produce a notification within N edges of `clk_b` | None (neither tool reads multi-clock properties) | Transmitter-side toggle, receiver-side copy, elapsed edge count |

The auxiliary register form creates two signals: `bad` (violation) and `hit` (antecedent satisfied). [`pat_report.svh`](sva/pat_report.svh) outputs two signals to the log in simulation, and in formal (when `FORMAL` is defined) it becomes `assert(!bad)` and `cover(hit)`. The simulation and formal tools use the same expressions, avoiding discrepancies between separately written properties.

The auxiliary register form for data order tracks items one by one. In simulation, it tracks the next item entered when not tracking. In formal, the solver chooses which item to track (`$anyseq`), so all items become targets.

## Mounting method

[`bind_patterns.sv`](sva/bind_patterns.sv) is the sole list of bindings. The targets are two small circuits.

- [`tagged_queue.sv`](rtl/tagged_queue.sv): A queue with up to four tagged items. The first item appears at the output after `LAT` cycles of processing time. Identifiers in the queue are not accepted at the input.
- [`event_cross.sv`](rtl/event_cross.sv): Passes events in the `clk` domain to the `clk_b` domain one by one using a toggle and a two-stage synchronizer.

```systemverilog
bind tagged_queue pat_within_aux #(.N(LAT + 1)) u_within_aux (
  .clk(clk), .rst_n(rst_n), .req(in_fire), .ack(out_valid));
```

Within the binding, the target's internal signal (`in_fire` above) and the parameter (`LAT`) can be used as-is. The one-hot encoding of `wr_sel` (write address selection), which is not exposed on ports, is also verified using this method.

Yosys does not read `bind`. During formal verification, the runner mechanically rewrites `bind` statements. Make a copy of the target RTL. Insert the instance declaration immediately before `endmodule` after removing the `bind target` prefix. The original RTL and the list of bindings remain unchanged.

## Three tests and tool comparison

[`trace_harness.sv`](tb/trace_harness.sv) is a module that feeds recorded traces (one line per time step) into seven properties. Since the clock is also generated from the trace sequence, multi-clock tests can be written in the same form. Verilator simulates this module, and SBY performs bounded verification with the same trace fixed.

For each property, 3 traces totaling 21 traces are written in [`model.py`](model.py).

| Tests | What to check |
| --- | --- |
| Pass | The antecedent holds, and no violation is reported. |
| Violation | A violation is reported at the specified time (2 locations each). |
| Vacuous pass | The antecedent never holds. No violation is reported, and the antecedent holds 0 times. |

[`expected.json`](expected.json) records violation times and antecedent counts calculated by hand. We also check those values against `evaluate` in `model.py`, a Python evaluator written from the property definitions. Determines that all four of the following match.

1. Expected values obtained manually.
2. Python evaluation.
3. Auxiliary register form and assertion form in Verilator (sequence of violation times, sequence of antecedent times).
4. Auxiliary register form in SBY (bounded verification pass/fail, step of the first violation, whether the `cover` is reached, step of the first reach).

In a vacuously true test, the assertion passes. If only looking at passes, one will not notice that the antecedent has never been true. In the vacuity diagnostic, this example separately checks that the antecedent count is zero in Verilator and that the `cover` goal is never reached in SBY.

In addition to fixed traces, random traces are also used. For each property, create 10 traces that satisfy the property and 10 traces that violate it, and verify that the results of both forms match the Python evaluation down to the time. The difference in the table below, "missing the completion of the first cycle," was not found with the three fixed tests but was found with this random comparison.

## Differences between tools

Results observed with the fixed versions (Verilator 5.052, YoWASP version of Yosys 0.70). Verify each time with the small file [`probes/`](probes/), and fail if it differs from the table [`probes/expected.json`](probes/expected.json). To review this table when updating the tools.

### Accepted syntax

| Form | Verilator | Yosys | Handling in this material |
| --- | --- | --- | --- |
| Concurrent assertion (`assert property`) | Read | Do not read | Except when the assertion form is `FORMAL` |
| Immediate assertions inside a clocked `always` block | Read | Read | Foundation of the auxiliary register form |
| `bind` | Read | Do not read | Rewrite to instances in formal verification |
| Properties for multiple clocks | Do not read | Do not read | Create only the auxiliary register form |
| Local variable plus fixed delay | Read | Do not read | Used with fixed-delay data correspondence |
| Local variable spans sequence operators (such as `throughout`) | Not read (unsupported error) | Do not read | Rewrite per identifier using `generate` |

### Constructs that Verilator 5.052 accepts but evaluates incorrectly

All compile successfully, with no warnings or only general notes if any are issued. [`probes/eval.sv`](probes/eval.sv) has a minimal example.

| Form | Correct result | Observed result | Handling in this material |
| --- | --- | --- | --- |
| In `a \|=> (!a) throughout c[->1]`, `c` comes in the cycle after `a` | Subsequent `a` is not a violation | Misses completion and reports the later correct `a` as a violation | Write no duplicates using `until_with` |
| Delayed antecedent with range: `a ##[1:5] c \|-> ...` | Report a violation | Report nothing | Do not use |
| Consequent with an unbounded repeat: `a \|=> (!c)[*0:$] ##1 (c && ...)` | Report a violation | Report nothing | Do not use |
| Local variable + `[->1]`: `(a, x = v) ##1 c[->1] \|-> w == x` | Violation only on the second occurrence | Report a violation on the first occurrence as well (the sampled value time shifts) | Do not use |
| Local variable + unbounded repeat (`pat_order_sva`) | Reports violations twice | Report nothing | Does not bind. Data order is only in the auxiliary register form |

We verify in the same way that the bounded-delay consequent (`req |-> ##[1:N] ack`) and the local variable plus fixed delay are evaluated correctly. These two are used by the property library, so if the results change, they will be marked as failed.

What is written here is the result observed for these minimal examples in this version. The cause has not been investigated. We have not reported it to Verilator either.

## Verification on the target circuit

### Simulation

[`dut_tb.sv`](tb/dut_tb.sv) runs two circuits with the same input sequence. On each cycle, compare the queue outputs with the values predicted by the `Queue` class in `model.py`, a Python model written from the specification. Event passing is verified by ensuring that the number of accepted events and the number of notifications match at the end. The property is attached in `bind`, not in the testbench.

For normal circuits, it verifies that there are zero violations with fixed scenarios and random input sequences, that all seven antecedents hold at least once, and that the timestamps of the two forms of antecedents match. `clk` has period 20. The period of `clk_b` is 14, 6, or 26 depending on the seed. Smoke uses one seed and period 14, while nightly covers all three.

### Mutation

| Mutation | Fault | Properties to find | Comparison with the model |
| --- | --- | --- | --- |
| 1 | When the input `valid` arrives, the waiting output `valid` is lowered. | Holding while waiting. | Notice |
| 2 | The write address selection advances by 2 bits after one rotation | one-hot | Notice |
| 3 | The processing time for the next head item after an item appears is 1 cycle longer | Response within N cycles | Notice |
| 4 | Accepts identifiers present in the queue | No duplicates | Notice |
| 5 | When there are 3 items, output the second one instead of the first | Data order | Notice |
| 6 | The synchronizer has one additional stage, and the notification is delayed by 1 edge | Multiple clocks | **Unnoticed** |
| 7 | Processing time for an item enqueued to an empty queue is one cycle longer | Fixed-delay data correspondence | Notice |

Verify that the corresponding property reports a violation for each mutation For the five with assertion forms, also verify that the times of the two violation forms match Other properties may also report violations (mutation 2 involves order and fixed delay, mutation 5 involves hold, etc.), and record them in the evidence

Mutation 6 has the correct notification count, so it is not found by count-based comparisons An example of an error found only by making the delay upper bound a property

### Formal verification

Verify a copy with rewritten bindings using SBY. Reduce the queue data width to 2 bits. Inputs are free, and reset occurs only in the first step. For the two-clock circuit, the harness derives both clocks from the solver's global clock. Either may stop for any number of steps, leaving their frequency ratio and relative phase unconstrained.

| Properties | Normal circuit | Mutation |
| --- | --- | --- |
| Hold during wait, one-hot, response within N cycles, fixed-delay data mapping | Prove unboundedly using k-induction | Counterexample |
| No duplicates | Bounded verification (depth 24, nightly is 28) | Counterexample |
| Data order | Bounded verification (depth 14, nightly is 16) | Counterexample |
| Multiple clocks | Bounded verification (depth 40, nightly is 46. Global clock step count) | Counterexample |

For the four proven by induction, insert the four internal queue invariants (upper bound on count, one-hot selection, pointer difference matching count, processing time counter range) together from [`queue_invariants.svh`](tb/queue_invariants.svh). These are not assumptions; prove them simultaneously as assertions. Without this, induction starting from unreachable states fails.

Uniqueness and data order require writing the relationship between the property-side registers (started bit, tracked value) and the circuit internals as invariants, which could not be written while keeping the property module installed from the outside. These two and multi-clock are bounded checks. For each property, use a separate task to check that the antecedent’s `cover` target can be reached.

## Requirements and goals

[`requirements.json`](requirements.json) lists nine requirements and 78 targets. Each of the seven properties has its own requirement and ten goals: three Verilator tests, the same three tests under SBY, one randomized comparison, one formal check of the correct circuit, and one mutation check each in simulation and formal verification. The remaining two are application via `bind` and recording of tool differences. Finally, the runner checks that every verdict belongs to a requirement and that all goals passed.

## Run the example

The example requires Verilator 5.052 and the formal tools `yowasp-sby`, `yowasp-yosys`, `yowasp-yosys-smtbmc`, `yowasp-yosys-witness`, and `z3`. Preparation is in [Execution environment](../../tools/ENVIRONMENT.md)

```sh
python3 examples/local-sva-patterns/run.py --out artifacts/local-sva-patterns
python3 examples/local-sva-patterns/run.py --profile nightly --seed 17 --out artifacts/local-sva-patterns-nightly
python3 -m unittest discover -s examples/local-sva-patterns/tests
```

| Options | Default | Meaning |
| --- | --- | --- |
| `--profile` | `smoke` | The `nightly` build sets three seeds, extends the input sequence of the target circuit from 400 to 2000 cycles, and sets the bounded check depth to the values in the table above. |
| `--seed` | 17 | Random trace and input sequence start seed |
| `--jobs` | 4 | Number of tasks for parallel execution of build and SBY |
| `--timeout` / `--build-timeout` / `--formal-timeout` | 30/180/300 seconds | Upper limit for simulation, Verilator build, and one SBY task |
| `--verilator`, `--sby`, `--yosys`, `--smtbmc`, `--witness` | PATH name | Executable |
| `--out` | New directory with timestamp | Existing directories cannot be specified |

JUnit reports 79 smoke cases and 95 nightly cases. The breakdown is as follows.

| Verdict | smoke | nightly |
| --- | --- | --- |
| Tool version, build, acceptance table, evaluation table, and diagnosis of local variable forms | 5 | 5 |
| Fixed trace (7 properties × 3 tests, Verilator) | 21 | 21 |
| Same trace (SBY) | 21 | 21 |
| Random comparison (7 properties × seed) | 7 | 21 |
| Target circuit: fixed scenario, random, 7 mutations | 9 | 11 |
| Formal: binding rewrite, 7 normal cases, 7 mutations | 15 | 15 |
| Cross-checking of requirements and goals | 1 | 1 |

## Evidence

Under `--out`, save `manifest.json` (plan, options, input SHA-256), `tools.json`, `summary.json`, and `junit.xml`. `build/` holds the Verilator build logs. `traces/` and `random/` hold each trace's inputs and logs. `dut/` contains the input sequences and logs, and `probes/` the tool-comparison test logs. `formal/` holds each task's SBY configuration, modified RTL, logs, and counterexample waveforms. `formal-results.json` records each task's result. If even one planned check is missing, the result is a failure.

## Verification record

Executed on 2026-11-21 with macOS (arm64), Python 3.13, Verilator 5.052, YoWASP version of Yosys 0.70 with SBY, and Z3 4.15.3. All 79 smoke tests passed (approximately 1 minute), all 95 nightly tests passed (approximately 2 minutes 20 seconds), and 20 self-tests passed (including verification of actual smoke execution and failures when tools are not found). With the same options as the common lint (`--lint-only --Wall`), there are zero warnings for all mutations of the two RTL designs. This example has not been run on Linux or with kirimasim.

## Verification scope

- The comparison was limited to only the fixed version of Verilator 5.052 and the YoWASP version of Yosys 0.70 (with SBY and Z3). We did not run the example with commercial simulators, commercial formal tools, or a Verific-enabled build of Yosys. With other versions, the results in the table above may differ.
- Only the auxiliary-register form was verified with SBY. The assertion form was verified to match the auxiliary-register form in Verilator simulation. The formal semantics of the assertion form itself were not verified.
- The two forms match for the provided traces (21 fixed traces plus 20 traces per property seed) and the range of input sequences to the target circuit. This is not a proof of equivalence for all input sequences.
- Reset is applied only once at the beginning of each test. It was not verified whether the two forms match during a mid-operation reset (difference between `disable iff` and register clear).
- For the target circuit, the checks for duplicate transfers, data ordering, and multiple clocks are bounded. The example does not cover unbounded proofs of data correctness.
- Assertion forms for data ordering (local variables and unbounded repetition) have not been verified to work correctly in any tool. Whether the written semantics are correct has not been confirmed in execution because Verilator does not evaluate them correctly.
- When both clock edges occur at the same simulation time, the multiclock property counts them using the rule that `clk_b` sees the value from before the `clk` update. Metastability and the timing of actual synchronizers are not covered.
- Only the `LAT=1` configuration is executed for queue processing time. The binding calculates the upper limit from `LAT`, but other values have not been verified.
- The two target circuits are a small course material for attaching properties. This does not verify product queues or CDC circuits.
- The correspondence with IEEE 1800 clauses is limited to the scope described in [`sva/`](sva/) comments and this document. The reference for local variables (Clause 16.10) comes from the Verilator error message. The references for multiple clocks (Clause 16.13) and `bind` (Clause 23.11) come from this repository's [IEEE 1800 examples](../../docs/case-study-ieee1800/README.md). We have not checked this against the text of the standard.

## Primary sources

- IEEE Std 1800-2023, *SystemVerilog—Unified Hardware Design, Specification, and Verification Language*. Chapter 16 (Assertions) and clause 23.11 (`bind`). The text of the standard is not reproduced here.
- [Verilator manual](https://verilator.org/guide/latest/) and the unsupported error messages output by 5.052.
- [SymbiYosys documentation](https://yosyshq.readthedocs.io/projects/sby/en/latest/). Usage of `multiclock` and `(* gclk *)`.
