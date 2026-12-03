# Control proofs, bounded data checks, and reachability for AXI4

[日本語](README.ja.md)

Verify [AXI4 RAM](../local-axi4/README.md) itself with a small memory configuration. This is a local tutorial that separates unbounded proofs of control from bounded checks of constrained data. This is not a proof for all AXI4, DMA, or interconnects.

## Separate control proofs from data BMC.

For the same AXI4 RTL, explicitly separate tasks using over-approximation for control and actual memory.

```mermaid
flowchart TD
  accTitle: Separate control proofs from data BMC.
  accDescr: For the same AXI4 RTL, explicitly separate tasks using over-approximation for control and actual memory.
  U["AXI4 RAM: bytes16 / bytes32"] --> C["Control model: arbitrary read values"] --> P["safety-proof: unbounded"]
  U --> M["Actual memory model"] --> B["data-bmc: serialize inputs, depth 12"]
  M --> R["scenario-cover: confirm reachability even with concurrent acceptance"]
  U --> N["Diagnosis of mutations and excessive assumptions"]
```

Do not extend the results of the two models to proofs of the entire AXI4, including 8 KiB, all attributes, and arbitrary concurrent data sequences.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Control prove | Prove retention, counts, etc., as unbounded | Correctness of data values is out of scope |
| Data BMC | Inspect up to depth 12 with a real memory as a serial input | Not a proof for arbitrary concurrent data sequences |
| Normal cover | Reach the goal without serialization constraints | Distinguish between reachability paths and full-path proofs |

## Setup and execution

Prepare fixed versions of YoWASP and Z3 with [Shared formal verification procedure](../local-formal-common/README.md), then activate and run.

```sh
python3 examples/local-axi4-formal/run.py --out artifacts/axi4-formal
python3 examples/local-axi4-formal/run.py --configuration bytes16 --task safety-proof
python3 -m unittest discover -s examples/local-axi4-formal/tests -v
```

Two configurations: `bytes16` and `bytes32`. Data width 32 bits, 2-bit ID, INCR 1 or 2 beats, up to 2 incomplete transfers per direction. Shrink the address input to 4 or 5 bits according to each memory, and zero-extend to the 13-bit RTL port. This is not a result proving the entire simulation configuration up to 8 KiB and 4 beats.

## Tasks and scope of assurance

Produce 9 tasks per configuration, totaling 18 JUnit tests.

- `safety-proof` proves 11 assertions without a depth bound, covering stability of B and R, reset, transaction counts and bounds from acceptance through the final response, conservation of outstanding writes plus buffered completion responses, and auxiliary invariants such as those for ring pointers.
- `data-bmc`: Add comparisons of ID, LAST, RESP, and arbitrarily selected 1-byte data, and check a total of 15 items up to a bounded depth of 12. **This task restricts the inputs to one completed transaction at a time across reads and writes combined**. This is not a proof of full data consistency across multiple in-flight transactions.
- `scenario-cover`: Verify coverage of nine targets: two write acceptances, two read acceptances, W issued before AW waiting without being accepted, B/R waiting, two-beat read, zero WSTRB, reset during in-flight state, and recovery. This task omits the serialization constraint used for data BMC. Data assertions are enabled even on reachability paths, but this does not constitute a proof of arbitrary concurrent input sequences based solely on reachability.
- `detect-mutation1..4`: Request counterexamples for the planned data/ID/LAST assertions regarding data inversion, BID error, RLAST inversion, and WSTRB ignoring.
- `overconstrained-proof`/`detect-overconstraint`: Confirm that all normal targets remain unmet at depth 12, even if the proof passes under the excessive assumption of constant reset.

Also prove the invariant conditions added to the RTL specifically for `FORMAL` as assertions. The proof must establish this condition. Do not introduce it as an assumption. Normal simulation behavior is unchanged.

## Assumptions, abstractions, and expectations

Common assumptions are reset at the first edge and VALID/payload retention when AW/W/AR are stalled. There are no fairness assumptions on BREADY/RREADY.

In the control proof, **Over-approximation** is used to load the memory read value into the register as an arbitrary value. Retention and acceptance counts after loading are controlled by the original control. This is an abstraction to avoid claiming data correctness in this proof, rather than a technique to make values appear correct by fixing them. Control tasks do not prohibit unaligned or cross-region requests.

The data BMC and normal cover use actual memory. Assume that accesses are aligned and stay within the region, that each burst has length 1 or 2, and that WLAST agrees with AWLEN. Data BMC adds three constraints. AW and AR cannot be issued together, and neither kind of address may be issued while a transaction is outstanding. These can be verified with the manifest and the compiled model.

The reference side saves the address, length, and ID of accepted AW/AR to a separate queue. Select one byte with an arbitrary constant `watched_byte`, update the expected value only for writes permitted by WSTRB, and compare with the read that includes that byte. Since the selection is not fixed to a specific address, any byte in each memory can be a check target. The read snapshot follows the original RTL behavior, capturing values prior to the write on the same edge.

This setup uses a single clock, two-state values, and reset sampled via `async2sync`. Short pulses, X/Z, CDC, physical timing and unbounded liveness are outside the scope.

## Verification and evidence

With the pinned tools and Python 3.14.7 on 2026-10-27, all 18 tasks produced the planned results: 9 × 2 = 18 normal cover targets reached and 4 × 2 = 8 mutation counterexamples found. In addition to the runner, there are 3 tests to verify the plan, constraints, and scope. For persistence and strict termination criteria, refer to [Shared procedure](../local-formal-common/README.md).
