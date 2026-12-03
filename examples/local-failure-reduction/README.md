# Automatically reducing a failing randomized operation sequence

[日本語](README.ja.md)

Provide the existing [AXI4-Stream FIFO](../local-axis/README.md) with a sequence of beats, idle, and reset operations reproducible via the seed. A data-inversion mutant triggers a `AXIS_DATA` violation. Each time operations are removed, rerun the reduced sequence in Icarus to check whether the same violation occurs.

## Remove operations while maintaining the same violation.

Reconstruct valid communication and expected values for each candidate, and adopt only those candidates that reproduce the same AXIS_DATA violation.

```mermaid
flowchart TD
  accTitle: Remove operations while maintaining the same violation.
  accDescr: Reconstruct valid communication and expected values for each candidate, and adopt only those candidates that reproduce the same AXIS_DATA violation.
  I["Original failed operation sequence"] --> D["Operation removal and value simplification"] --> R["Re-execute candidates in the actual RTL"]
  R --> C{"Same planned violation?"}
  C -- "Yes" --> K["Adopt the candidate"] --> D
  C -- "Normal termination" --> U["Do not adopt the deletion"]
  C -- "Different violation / execution error" --> X["Abort the search"]
  K --> F["Verify the minimality of the final reproduction, normal RTL, and single deletion"]
```

Proceed to the final confirmation only after the reduction search is complete The arrows in the figure indicate whether candidates are adopted or rejected, not that the search continues on error

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Adopted failure | Single expected label and non-zero exit | No normal completion record |
| Confirmation of the final column | Reproduce without cache, pass with normal RTL | Same version, configuration, and checker |
| Minimality | Removing one operation at a time does not produce the same violation | Not the shortest among all candidates |

## Reduction conditions

Remove operation clusters in `ddmin`, simplify data values, and then remove operations again. For each candidate, regenerate the handshakes and the independent reference queue's expected results from the high-level operations. This method does not create invalid communication by cutting and pasting the original cycle sequence midway.

- A reduction candidate is considered a reproduction success only if it meets the conditions of non-zero termination, unique `CHECK_FAIL AXIS_DATA`, and no normal completion record.
- For candidates that completed normally, also request the planned number of checks, counts such as received, drained, and byte counts, and the VCD.
- Timeout, compilation failure, and failures from other checkers are errors that interrupt the reduction.
- Finally, rerun the reduced case without the cache and verify that it also passes against the original, unmodified RTL.
- For every candidate formed by removing one operation, verify that the same violation no longer occurs. This is minimality regarding the removal of a single operation and does not guarantee the shortest sequence among all candidates. Initial reset and final drain are fixed conditions outside the operation sequence.

[Hypothesis stateful testing](https://hypothesis.readthedocs.io/en/latest/stateful.html) also has the concept of generating an operation sequence and reducing it to a short reproduction sequence. This example is a custom implementation without additional packages and is not a result of calling Hypothesis.

## Run instructions and evidence

Uses Python 3.10 or later, and `iverilog` and `vvp` of Icarus. Run from the root.

```sh
python3 examples/local-failure-reduction/run.py --out artifacts/failure-reduction
python3 examples/local-failure-reduction/run.py --profile nightly --seed 42
python3 -m unittest discover -s examples/local-failure-reduction/tests -v
```

smoke reduces 25 operations, nightly reduces 101 operations. The reduction target includes 1 operation that reliably reproduces the defect, and the seed varies the surrounding history. However, since this mutation reproduces with any single beat, the reduction result is always 1 operation, and the inserted operation itself is not necessarily retained. Branches that do not adopt deletion are verified by the self-test Python predicate. This is not an evaluation of the ability to discover spontaneously occurring unknown defects.

`original.json`, `reproducer.json`, and `search.json` store the original operation sequence, the reproducing sequence, and the trial results with pass/fail status. Vectors, execution logs, VCDs, build results, and source SHA-256 for all trials are also retained. Output the six pass criteria to JUnit. Use `executions.json` to count search executions separately.

`reproducer.json` is a high-level operation sequence for transferring to a fixed regression. Use `rows()` in `run.py` to convert the saved data back into vectors. Store them together with the original version, configuration, and checker. For general application to other bugs, it is necessary to add target operations, generation constraints, and failure identification conditions.

This is an example of re-executing the saved minimal sequence with the original normal RTL. Use it in the same environment where the above `--out artifacts/failure-reduction` was executed.

```sh
vvp artifacts/failure-reduction/axis-m0.vvp \
  +VECTORS=artifacts/failure-reduction/original-rtl-replay/vectors.txt \
  +WAVE=/tmp/failure-reduction-replay.vcd
```

When reusing binaries, also store the manifest of the original source and tool version. Permanent regression to the new version regenerates vectors from `reproducer.json`, builds them with that version, and verifies them.

For the procedure to move the saved reduced sequence to the case collection, build it from the current source, and replay it, see [Fixed-input replay exercise](../../docs/method/random-search-management-walkthrough.md#2-save-the-axi4-stream-failure-and-replay-it-as-a-fixed-input). [Explanation of exploration management](../../docs/method/random-search-management.md) explains the definition of duplicates, preservation of the original failure and all attempts, and the conditions for registration in permanent regression.
