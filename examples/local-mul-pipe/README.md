# Verifying a pipelined multiplier with an independent product and k-induction

[日本語](README.ja.md)

This unsigned 8×8 multiplier uses a two- or three-stage pipeline. Verification compares its output with a Python product queue and checks an independent formal proof. Mutants, counterexamples, and proofs check the pipeline requirement that each product appear after exactly the specified number of stages.

## Circuit contract

```mermaid
flowchart LR
  accTitle: Pipelined multiplier with two partial products
  accDescr: Register the lower- and upper-nibble partial products separately, add them in stage two, and register the final result in stage three.
  A["a[3:0]×b"] --> S1["Register partial products"]
  B["a[7:4]×b"] --> S1
  S1 --> S2["Shift and add"]
  S2 --> S3["Register result"]
  VIN["vin"] --> V["Delay valid bit"]
  V --> O["vld and out"]
```

| Condition | Required behavior |
| --- | --- |
| Input | Accept `a` and `b` on cycles with `vin=1`. Can accept input every cycle |
| Latency | The result appears exactly STAGES cycles after the input, together with `vld=1` |
| Consecutive inputs | Products appear in order whether inputs arrive continuously or with gaps |
| Invalid cycle | The datapath advances, but `vld` stays low. The subsequent result overwrites it |
| Reset | Clear every stage and `vld` to zero. The first valid product after reset comes from post-reset inputs |

## Independent expected results

Python retains a history of `(a*b) mod 2^16`. The expected `vld` and `out` for each cycle come from the inputs STAGES cycles earlier. The expected result is independent of how the RTL partitions its internal partial products. Directed scenarios cover maximum values, zero, one, equal operands, the upper-nibble boundary (16×1), lower nibble only (15×255), consecutive inputs, gaps, and reset recovery.

| Configuration | Stage count and latency |
| --- | --- |
| `s2` | Two stages (partial-product addition and result register) |
| `s3` | Three stages (partial-product registers, addition, and result register) |

[Requirements catalog](requirements.json) has three requirements and 10 goals. `out` is compared on every cycle, even with `vld` low, so a stage mismatch can be detected before the first valid result.

## Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Omit the four-bit shift of the upper partial product | MUL_DATA |
| 2 | Shorten only `vld` by one stage | MUL_TIME |
| 3 | Use the lower four bits to calculate the upper partial product | MUL_DATA |
| 4 | Output only the low eight bits of the result | MUL_DATA |

Check `vld` before `out`. The fixed order ensures mutant 2 consistently triggers `MUL_TIME` and the others trigger `MUL_DATA`.

## Formal proof

[formal/mul_pipe_formal.sv](formal/mul_pipe_formal.sv) uses design ports alone to replay input history through an independent chain (`p1` → `p2` → `p3`). It uses k-induction to prove that `out` always equals the product from three cycles earlier. The reference chain does not read internal pipeline stages or assume stage correspondence. The proof closes at depth 10. Reset is assumed asserted initially and remains deasserted after release in the proof. Simulation checks reset behavior during operation as well. Cover properties check that 255×255 and 1×1 propagate to the output. Three formal self-tests check a passing proof with one live assertion, reachability of the covers, and a failing proof for the mutant that omits the upper partial-product shift.

## Run the example

```sh
python3 examples/local-mul-pipe/run.py --out artifacts/mul-pipe
python3 examples/local-mul-pipe/run.py --profile nightly --out artifacts/mul-pipe-nightly
python3 -m unittest discover -s examples/local-mul-pipe/tests -v
```

In addition to directed scenarios, smoke runs 200 cycles with one seed and nightly runs 1,000 cycles with each of three seeds. Each configuration has six smoke or eight nightly cases. The JUnit totals include all 12 or 16 regression cases plus two per-configuration coverage verdicts. The three formal cases run only when `yowasp-sby` is available.

## Verification scope

Each configuration reached all 10 coverage goals and detected all four mutants. The unit suite contains 10 tests, including three formal tests.

The example covers unsigned multiplication with throughput of one product per cycle. Iterative multiplier/divider stalls, sign extension, saturation and rounding, timing at a physical clock frequency, and power consumption are out of scope. The formal proof checks data integrity in the three-stage configuration. Simulation checks `vld` alignment, the two-stage configuration, and reset behavior including reset during operation.
