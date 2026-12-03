# Checking FIFO equivalence before and after optimization

[日本語](README.ja.md)

Drive both FIFO implementations, one using a shift register and the other a ring buffer, with the same inputs. Prove that their interfaces agree on every cycle. This is instructional material using a dedicated small RTL; it is not a modification to replace an existing FIFO.

## Compare two implementations with the same input.

Provide the same input to the shift-based and ring-based designs, and check external outputs and auxiliary invariants with separate assertions.

```mermaid
flowchart TD
  accTitle: Compare two implementations with the same input.
  accDescr: Provide the same input to the shift-based and ring-based designs, and check external outputs and auxiliary invariants with separate assertions.
  I["Common reset, VALID, READY, and data."] --> G["Reference: Shift-based FIFO"]
  I --> O["Comparison target: Ring-based FIFO"]
  G --> C["Compare READY, VALID, and valid data."]
  O --> C
  G --> A["Assert count, pointer, and queue correspondence"]
  O --> A
  C --> P["Prove with SBY miter, BMC and cover"]
  A --> P
```

The reference implementation may also be incorrect Agreement between the two implementations is not independent evidence of conformance to the specification.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Normally prove | Prove external match and auxiliary conditions unboundedly | Specified width, depth, and synchronous reset |
| Mutation BMC | Require external interface protocol violations | Remove auxiliary conditions to verify sensitivity |
| Normal cover | Reach full, simultaneous operations, resets, etc. | Separate from proving specification compliance |

## Contracts to compare

Two configurations: data width 4 bits, depth 2 or 4. Assert VALID on the output side whenever the buffer is nonempty, and READY on the input side whenever the buffer is not full. A push occurs when both input VALID and READY are asserted. A pop occurs when both output VALID and READY are asserted.

In a full cycle, it does not accept a push even if a pop occurs in that cycle. When the FIFO is empty, a push does not bypass storage to appear at the output in the same cycle. Compare output data only while the output VALID is asserted. Both implementations use this same cycle contract. The comparison excludes optimizations that change latency.

The reference RTL pops the head and shifts the remainder, while the comparison target RTL advances the storage position using head/tail pointers. Both are provided with a synchronous reset and start from an empty state.

## Proof Method

This example uses **SBY miter method**. Apply identical inputs to both implementations and assert agreement on READY, VALID, and data whenever valid. It is designed to be reproducible with the tools already in use, and is not an example of launching EQY. For partitioning and cross-checking large circuits, there is another option called [EQY](https://yosyshq.readthedocs.io/projects/eqy/en/latest/quickstart.html).

In typical prove, assertions also cover the match of counts and ranges, the relationship between head/tail and counts, and the mapping between used logical queues and physical memory. These three internal invariants strengthen the induction argument. The proof establishes all three together with the two interface properties. It does not assume internal correspondence. The internal state observation ports are for instructional proof purposes.

Except for the initial reset, input data, VALID, READY, and subsequent resets are arbitrary. Attempts to pop when empty or push when full are not excluded. This is an unbounded proof not limited by the exploration depth, but it is a result under the target width, depth, reset, and cycle contract.

## Task

There are 8 tasks per configuration, totaling 16 JUnit tests for 2 configurations.

- Unbounded proof of normal equivalence.
- Coverage of 5 goals: full, the last pop, simultaneous push and pop, reset during data hold, and recovery.
- Four types of mutations: incorrect count update for simultaneous push/pop, read pointer error, READY even when full, and inverted output data. Using BMC without auxiliary conditions, it requests counterexamples for planned assertions on the external interface.
- Two diagnostic runs demonstrate a passing proof with reset held active and no normal-operation cover targets reached.

Equivalence checking alone cannot resolve the possibility that both sides have the same error and thus match. Review and functional verification that the reference implementation conforms to the specification are also required. Separate the role from existing FIFO functional verification.

## Run the example

Prepare the tool with [Shared formal verification procedure](../local-formal-common/README.md).

```sh
python3 examples/local-equivalence/run.py
python3 examples/local-equivalence/run.py --configuration depth4 --task equivalence-proof
python3 -m unittest discover -s examples/local-equivalence/tests -v
```

On 2026-10-27, all 16 tasks passed with the pinned tools and Python 3.14.7. The runs reached all 10 normal cover goals and produced 8 mutation counterexamples. The plan's self-test consists of two items. This is not the result of confirming equivalence of the post-synthesis netlist, cell library, handling of X, CDC, and physical timing.
