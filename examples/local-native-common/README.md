# Shared runner for C++ models and SPICE co-simulation

[日本語](README.ja.md)

[C++ reference model](../local-cpp-reference/README.md), [SPICE co-simulation](../local-spice-cosim/README.md), and [Latency-independent stream comparison](../local-latency-insensitive-compare/README.md) share the Verilator build steps, result classification, and checks on counts, waveforms, and source files. Expected value calculations and judgment rules for each domain are placed in their respective examples.

```mermaid
flowchart LR
  accTitle: Judgment path for native verification examples
  accDescr: Freeze the plan and count coverage targets separately for each configuration. Use only passing normal tests with successful builds and runs, the expected counts, and the required waveforms.
  P["Fix source, configuration, and planned judgment"] --> B["Build with Verilator and C++"]
  B --> X["Execute child processes within a finite time"]
  X --> C["Cross-check exit status, RESULT, COUNT, VCD, and CSV"]
  C --> G["Aggregate reachability targets using only passed normal tests"]
  G --> E["JUnit, JSON, and source cross-checking"]
```

| Result | Required conditions |
| --- | --- |
| Passing of normal tests | Exit code 0, a single completion record, agreement between the planned count and the total COUNT, and presence of VCD and CSV |
| Detection of intended defects | Build success, a single expected CHECK_FAIL, non-zero exit, and presence of waveforms |
| Error | Startup, build, timeout, missing count, different failure label, and missing evidence |

The settings are `--profile smoke|nightly`, `--seed`, `--timeout`, `--build-timeout`, `--cxx`, and `--verilator`. Additional external tools are specified via arguments for each example. The input sequence and the circuit used for execution are also included in the Hash. ngspice external libraries are further cross-checked with a dedicated snapshot.

`build.json` and `builds.json` store the actual compilation commands, while `executions.json` and per-test `result.json` store execution and judgment results. The number of judgments, outputs, clocks, and analog analysis points are treated as separate aggregations. Passing alone does not guarantee the completeness of the reference model or product conformance.
