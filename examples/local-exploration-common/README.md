# Shared evidence for local search, reduction, and UVM

[日本語](README.ja.md)

Auxiliary code used in [Shrinking a failing sequence](../local-failure-reduction/README.md), [Coverage-guided stimulus adjustment](../local-coverage-feedback/README.md), [UVM](../local-uvm/README.md), and [Seven-example regression](../local-workflow-regression/README.md). Most of the custom runner examples added afterward also use `evidence.py` to save evidence. Reuses existing process execution and termination judgment, and the AXI4-Stream example.

Fixes the required check ID before execution, and rejects unexecuted, duplicate, unplanned checks, and overwriting of existing output destinations. Saves the manifest, schedule and results, and JUnit. Saves detailed trials of each example in subdirectories, and does not mix them with the pass/fail judgment counts of the parent. Build failures and timeouts are not treated as successful reproduction of defects.

```sh
python3 -m unittest discover -s examples/local-exploration-common/tests -v
```

The four new circuit examples using Icarus use the conventional [Shared simulation runner](../local-common/README.md) as is.

## Cross-check fixed plans and execution records

Fix check IDs before execution, and save completion, uniqueness, and pass/fail status for all checks.

```mermaid
flowchart LR
  accTitle: Cross-check fixed plans and execution records
  accDescr: Fix check IDs before execution, and save completion, uniqueness, and pass/fail status for all checks.
  P["Fix required check IDs"] --> M["manifest.json"]
  M --> R["Execute exploration, reduction, UVM, etc."] --> C["Cross-check plans and results"] --> E["summary.json, JUnit"]
  R --> T["Child detailed trials, logs, waveforms"]
```

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Plan | Reject empty, duplicate, and out-of-plan items | Set of required IDs |
| Execution error | Do not treat timeouts or build failures as success | Run record |
| Save | Do not overwrite existing output destinations | Distinguish between the aggregation pass/fail judgment and child trials |
