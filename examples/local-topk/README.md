# Proving a Top-K selection circuit for all inputs

[日本語](README.ja.md)

This is a tutorial for a circuit that selects the top K values and their indices from the output (logits) of a classification model. It sorts using a sorting network and outputs the top K values to registers. For N=8, there are 2^64 input combinations, so simulation cannot verify all of them. Therefore, formal verification is used to prove that the results are correct for all inputs.

## Sort and output the top K values

```mermaid
flowchart LR
  accTitle: Configuration of the Top-K selection circuit and formal verification
  accDescr: Assign indices to N signed scores and sort them in descending order of score, and in ascending order of index for ties, using an odd-even transposition sort network. Output the top K values to registers, and the formal verification harness cross-checks them against the inputs at the previous edge.
  I["Assign signed 8-bit scores <br/> to numbers 0 through N-1"] --> S["Odd-even transposition sort <br/> N stages of compare-and-swap"]
  S --> R["Top K scores and numbers <br/> output registers"]
  I --> H["Harness: hold inputs from the previous edge"]
  R --> A["Cross-check with six assertions"]
  H --> A
```

In compare-and-swap, the higher score comes first; in case of a tie, the smaller number comes first. Defining how ties are handled makes the output uniquely determined for each input, allowing it to be expressed as a property.

| Configuration | N | K | Input combinations |
| --- | --- | --- | --- |
| `n4-k2` | 4 | 2 | 2^32 |
| `n8-k3` | 8 | 3 | 2^64 |

## Properties to prove

The [`topk_formal.sv`](topk_formal.sv) harness stores the preceding edge’s inputs outside the circuit and compares them with the outputs.

| assert | Description |
| --- | --- |
| `ap_valid` | `out_valid` matches `in_valid` from the previous edge, and is 0 during reset. |
| `ap_index` | The score of each output matches the input score of the output number. |
| `ap_distinct` | The K numbers have no duplicates. |
| `ap_sorted` | They are sorted in descending order of score. |
| `ap_ties` | In case of a tie, the smaller number comes first. |
| `ap_topk` | Unselected inputs are placed after the Kth position using the same ordering method. |

`ap_index` and `ap_distinct` indicate that the output is a non-duplicate subset of the inputs, `ap_sorted` and `ap_ties` indicate the sort order, and `ap_topk` indicates that unselected items are not in the upper ranks. Verifying only the sort order does not confirm that the top K elements were correctly selected.

## Task

Six tasks per configuration, totaling 12 JUnit tests.

- `topk-proof`: Prove the six assertions using k-induction (depth 4) with no time limit. Since the output is determined solely by the previous edge's input, the induction closes at depth 2. Depth 4 was chosen to include four steps in the base case (reset, input, output, and check) so that counterexamples appear in incorrect circuits. Although proof of a correct circuit completes at depth 2, the base case does not reach checking for valid outputs, and the circuit with `--demo-bug` becomes UNKNOWN. Induction does not close at depth 1.
- `scenario-cover`: Confirm coverage of the six targets: all inputs are tied, ties at the boundary of selected/unselected, all inputs are negative, inputs in ascending order (worst case for sorting), the maximum value is at the last index, and -128 is at the K-th position.
- Four types of mutations: at BMC depth 8, request the counterexample of the intended assertion.

| ID | Faulty implementation | Expected counterexample |
| --- | --- | --- |
| 1 | Swap even on ties (which disrupts index order). | `ap_ties` |
| 2 | Omit the final comparison and swap that compares positions K-1 and K | `ap_topk` |
| 3 | Swap only the scores, not the indices | `ap_index` |
| 4 | Compare scores as unsigned values | `ap_topk` |

Mutation 2 omits the comparison at the boundary between the selected and unselected sides. Initially, the comparison between positions 1 and 2 in the final stage was omitted. In `n4-k2` the counterexample violates the selection property `ap_topk`. In `n8-k3` the same fault instead violates `ap_sorted`, the ordering property for the selected K entries. This is because, in `n8-k3`, both positions 1 and 2 are on the selected side. Therefore, for all configurations, the mutation was changed to omit the boundary comparison that directly affects the selection itself.

## Another verification by simulation

In self-tests, the circuit is run with Icarus Verilog and compared with the top K values obtained using Python's stable sort. For N=4, all 625 combinations of five values (-128, -1, 0, 1, 127) are used; for N=8, 1500 vectors with many ties are used. The correct circuit matches all cases, and all four mutations result in mismatches. This verifies the property formulation and the effect of mutations by a method different from formal properties.

## Run the example

Use the fixed version of [Shared formal verification procedure](../local-formal-common/README.md).

```sh
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-topk/run.py
python3 examples/local-topk/run.py --configuration n8-k3 --task topk-proof
python3 -m unittest discover -s examples/local-topk/tests -v
```

The default BMC and cover depth is 8, the proof depth is 4, and the time limit per task is 600 seconds. `--demo-bug 1..4` introduces mutations into proof tasks and verifies that proofs fail. There are four self-tests, and one of the simulations requires Icarus Verilog.

## Verification scope

On 2026-10-30, all 12 tasks for both configurations succeeded with Python 3.14.7 and the fixed versions of Yosys, SBY, and Z3 ([Shared formal verification procedure](../local-formal-common/README.md)). Proof of `n8-k3` took about 115 seconds; other tasks took about 2 seconds each. When four types of mutations were injected into the proof of `n4-k2`, all failed with counterexamples in the base case. All four self-tests also passed.

The circuit has one output register stage, no backpressure, and synchronous reset. Optimization of comparator count and depth for large N, other networks such as bitonic sort, floating-point scores, and NaN handling are out of scope. The proof concerns RTL logic and does not include post-synthesis netlists or timing.
