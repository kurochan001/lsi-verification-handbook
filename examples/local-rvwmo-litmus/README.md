# Store-buffering litmus tests and fences

[日本語](README.ja.md)

Each of two harts writes 1 to its own shared variable, then reads the other hart's variable once. Each hart's store passes through its own single-entry buffer. The exercise asks how inserting a fence between the store and load affects the outcome in which both loads read zero.

The hardware fence delays the later load until the hart's own store reaches memory. It corresponds to the RISC-V `fence w,r` or `fence rw,rw`. Under RVWMO, both loads may read zero without fences. Placing `fence w,r` or a stronger fence on both harts forbids that outcome. `fence.tso` permits the earlier store and later load to remain unordered, so it permits this outcome (see the ISA manual's description of `FENCE.TSO`). The circuit does not decode instructions. This correspondence defines which fence instruction the model represents.

| Condition to observe | Behavior |
| --- | --- |
| Without fences | Both loads can complete before the other hart's store reaches memory and therefore both can read zero |
| Both harts execute a fence | Each load waits for its own store to drain. For both loads to read zero, each would have to complete before the other hart's store drains. Those ordering constraints cannot all hold |
| Store drain and load on the same edge | The load reads the value immediately before the edge. A waiting load can complete from the edge after the fence clears |
| Reset | Memory, pending stores, fences, and load results return to their initial states |

## Simulation

`buf2` and `buf3` delay publication by two and three clocks, respectively, after accepting a store. The Python model records when each store is scheduled to become visible and evaluates both loads from the same memory snapshot. Directed stimulus covers simultaneous and staggered issue, fences after drain, and interruption by reset. Random tests also compare simultaneous pin inputs on a cycle-by-cycle basis. The forbidden-outcome check applies during intervals in which each hart requests a store, a fence, and a load in that order.

`MEM_ORD` detects a mutant that ignores the fence wait. `MEM_DATA` detects incorrect drain destinations, early drains, and reads from the wrong location. [Requirements and seven observation goals](requirements.json)

## Formal verification

`DRAIN=2` fixes the order of reset, both stores, and fences, then allows each hart to issue its load at any time. After both loads complete, k-induction rules out a state in which both return zero. Auxiliary properties establish the deadline for each store to become visible and the value of a variable once its publication flag is set. Cover properties reach the both-one outcome with fences, and both-zero and both-one outcomes without fences. The fence-bypass mutant must produce a counterexample exhibiting the forbidden outcome. [Proof harness](formal/litmus_formal.sv)

The scope is the store-buffering pattern with two addresses, one store per hart, and one load per hart. Full ISA conformance to RVWMO, coherence across multiple caches, and arbitrary programs are outside scope. See also [Store-buffer state exploration example](../local-store-buffer/README.md).

## Running the example and verification scope

```sh
python3 examples/local-rvwmo-litmus/run.py --out artifacts/rvwmo-smoke
python3 examples/local-rvwmo-litmus/run.py --profile nightly --out artifacts/rvwmo-nightly
python3 -m unittest discover -s examples/local-rvwmo-litmus/tests -v
```

The formal tests use YoWASP SBY and Yosys with Z3. The 2026-11-23 run recorded 12 smoke cases and 16 nightly cases. Each configuration reached all seven goals and detected four mutants. The 13 unit tests include four formal tests.
