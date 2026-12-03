# Generating mutants with MCY and comparing fault detection

[日本語](README.ja.md)

From a 2-bit interrupt pending circuit, automatically generate misimplementation candidates using YosysHQ MCY. Evaluate the same candidates with weak tests, strengthened tests, and unbounded functional equivalence proofs to distinguish undetected changes from functionally equivalent modifications.

An example of trying [Mutation verification methodology](../../docs/method/mutation-verification.md) in an actual automated generation campaign. In addition to manually embedded `MUTATION` switching in existing examples, MCY modifies signals and operations of the synthesized model.

## Specification and comparison scope

- Latch events on the rising edge and clear them with W1C. Prioritize events if simultaneous.
- The mask controls only the IRQ output and does not clear the pending state.
- Synchronous reset returns pending to 0.
- Functional outputs are `pending` and `irq`. The specification leaves the diagnostic output `debug_hint` unspecified, so the comparison excludes it.

Changes to the diagnostic counter, etc., become equivalent candidates for the functional outputs. Do not unconditionally carry the unspecified condition into the actual product; review the reason for excluding the comparison target.

```mermaid
flowchart TD
  accTitle: Evaluate the same automatically generated candidates using three methods.
  accDescr: Confirm that the original circuit passes both tests, and pass each MCY candidate to weak testing, strong testing, and functional equivalence proof. Cross-check raw results with saved evidence to classify.
  G["The original circuit passes both tests."] --> M["MCY<br/>Generate candidates with a fixed seed"]
  M --> W["Weak test"]
  M --> S["Enhanced test"]
  M --> E["ABC PDR<br/>Prove functional equivalence"]
  W --> A["Cross-check SQLite raw results, generated RTL, and logs."]
  S --> A
  E --> A
```

## Run the example

Python 3.13 or later, Icarus 14.x, and [Pinned OSS CAD Suite](../../tools/ENVIRONMENT.md#pinned-oss-cad-suite) are required. Commercial licenses are not used.

```sh
python3 tools/setup_oss_cad.py --out artifacts/toolchains/oss
artifacts/toolchains/full/python/bin/python examples/local-auto-mutation/run.py \
  --oss-home artifacts/toolchains/oss/oss-cad-suite \
  --profile nightly --seed 17 --out artifacts/auto-mutation
```

MCY generates 32 designs for smoke and 96 for nightly. One of them is an unmodified design (`mutate -mode none`) that MCY always adds, serving as a baseline for three evaluations. The number of candidates for modification becomes 31 for smoke and 95 for nightly. Execute the following for each case.

| Evaluation | Description | Meaning of results |
| --- | --- | --- |
| Weak test | 33 comparisons with no events | Observing only part of holds or masks |
| Enhanced test | All four pending states × reset asserted or deasserted × four event patterns × four clear patterns × four mask patterns. Reproduce each condition in 3 stages: reset, state setting, and target operation, for a total of 1536 comparisons. | Compare all 512 state transitions and outputs of this specification. |
| Functional equivalence. | Compare the original circuit with `pending` and `irq` under the same initial reset and arbitrary inputs, using SBY + ABC PDR. | PASS establishes unbounded equivalence for this model at its specified observation points. If FAIL, require a counterexample of the mismatch. |

## Classification and pass criteria.

| Category | Condition | Handling of detection rate |
| --- | --- | --- |
| Equivalent | Equivalence PASS, both tests PASS | Excluded from denominator |
| Detected | Equivalence FAIL, test FAILs in the expected comparison | Included in numerator and denominator |
| Undetected | Equivalence FAIL, test PASS | Include in the denominator only |
| Contradiction in judgment | Test FAIL despite equivalence PASS | Campaign failed. Examine expected values, comparison ranges, etc. |
| Incomplete | Timeout, compilation failure, insufficient evidence, etc. | Campaign failed. Not counted as detected |

Detection rate is `detected non-equivalent candidates / non-equivalent candidates with a completed verdict`. Do not treat equivalence-unknown as equivalent and exclude it. The unmodified control must be equivalent and must not be included in the count of equivalent candidates or the denominator. It requires that the normal circuit passes both tests, that all three evaluations of all candidates are completed, that equivalent candidates exist excluding the unmodified control, and that undetected items in the weak test do not remain in the enhanced test. Execute control cases with no executable file and confirm that they result in ERROR rather than detection.

100% is a value for the finite set of candidates generated. It cannot be used to conclude that unknown defects or specification errors are detected. The number of equivalence tasks inside MCY is not added to the runner's "number of tasks for proof-only cases."

## Evidence

Save the unmodified control, candidate ID, generation command, three evaluations, classification, denominator, and detection rate to `mutation-report.json`. `project/database/db.sqlite3` and `project/evidence/ID/` retain the generated RTL, hash, input sequence, comparison log, and list of equivalence properties and counterexamples. Auditing is possible even after the MCY temporary folder is deleted.

Check the original circuit, the generated candidates and their expected count, the uniqueness of the three evaluations for each candidate, an empty work queue, and agreement between results and tags. Also cross-check the content of the fixed tool and the repository input hash before and after execution.

See [MCY methodology](https://yosyshq.readthedocs.io/projects/mcy/en/latest/methodology.html) and [MCY test configuration](https://yosyshq.readthedocs.io/projects/mcy/en/latest/testsetup.html).
