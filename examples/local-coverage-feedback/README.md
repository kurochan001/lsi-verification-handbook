# Choosing the next stimulus from observed coverage

[日本語](README.ja.md)

Using existing [AXI4-Stream FIFO](../local-axis/README.md), compare fixed-distribution random stimulus with a method that changes the operation sequence according to unmet targets. The required 11 targets use the existing catalog as-is.

## Use uncovered targets to guide the next round of stimulus.

Derive unmet targets from observations of the passing actual RTL, and change only the stimulus for the next batch while keeping the comparison criteria fixed.

```mermaid
flowchart TD
  accTitle: Use uncovered targets to guide the next round of stimulus.
  accDescr: Derive unmet targets from observations of the passing actual RTL, and change only the stimulus for the next batch while keeping the comparison criteria fixed.
  I["Same seed, first 128 cycles."] --> R["Execute actual RTL and perform independent comparison."]
  R --> C["Count targets hit and still unhit in normal runs."]
  C --> B{"Is the same cycle budget remaining?"}
  B -- "Yes" --> A["Select the next operation corresponding to the unmet target"] --> R
  B -- "No" --> E["Compare with the fixed distribution method and results"]
```

Retain the unmet target of the fixed distribution method as part of the comparison results. Both methods eventually reached the targets in these runs. The records do not establish a general performance advantage for either method.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Fixed distribution method | Maintain the distribution and generate the next random sequence | Same cycle budget |
| Feedback method | Select operations corresponding to unmet targets | Selection history and actual observations |
| Both methods | Continue comparing data, order, and retention | Failed executions do not add to reachability |

## How to proceed with comparisons

1. Execute the first 128 cycles with the same seed in both methods.
2. Use the `COVER` logs from passing RTL runs to identify which coverage targets each method hit and which it missed.
3. The fixed-distribution method proceeds to the next random sequence. The feedback method selects operations corresponding to unmet TKEEP, packet length, stop, and mid-packet reset, and fills the remainder with random data.
4. Execute until the same cycle budget, and save the target count, unmet items, elapsed time, and selection history.

Random stimulus can also generate a beat with TKEEP = 0, reset while the queue holds data, or reset after part of a packet has already been sent. The occurrence probability is fixed to be low, and the comparison results are based on this distribution and the reference circuit. The feedback method does not provide general performance guarantees such as always being faster or requiring only a small number of seeds. If all targets are reached from the first attempt, additional guidance is unnecessary.

Both methods measure their budget in **The actual number of RTL cycles checked**. Since the elapsed time includes the initial build, that value is not used directly for speed comparison. The build execution time is also recorded elsewhere. Smoke tests use 384 cycles each; nightly tests use 768 cycles × 3 seeds each. Pending communications at the end of the final batch are not carried over to the next batch; each batch starts from reset. This is not a throughput test that requires draining all transmissions.

## Judgment and execution

Check the exit code, the planned number of comparisons and transfers, and the VCD. Do not add coverage for failed executions. The feedback method requires all 11 targets to be reached and saves unmet coverage on the fixed-distribution side as comparison results. The existing data, ordering, and hold checkers run every time, alongside the coverage hit counts. Detect the four types of mutations separately and do not use their hits to fill gaps.

```sh
python3 examples/local-coverage-feedback/run.py --out artifacts/coverage-feedback
python3 examples/local-coverage-feedback/run.py --profile nightly --seed 42
python3 -m unittest discover -s examples/local-coverage-feedback/tests -v
```

Use Python 3.10 or later and Icarus. No additional packages are required. Save pre-batch unmet coverage, selection method, actual observations, budget, and time to `coverage.json`; save all executions to `executions.json`. Logs, vectors, VCDs, and build source versions are also retained. JUnit has 8 smoke and 16 nightly tests.

Coverage here refers to the aggregation of procedural functional targets. This is not guided exploration using a SystemVerilog covergroup DB or simulator-internal code coverage. Adjusting the distribution does not change the independent expected-value comparison or completion criteria.

With seed 17 on 2026-10-27, the first batch hit eight of 11 goals. The next batch targeted the remaining three. For nightly seeds 18/19, we confirmed selection based on unmet targets. Both methods reached 11 of 11 goals in this run. The results establish no advantage in speed or verification budget.
