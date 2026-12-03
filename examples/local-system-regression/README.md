# Running seven system verification examples together

[日本語](README.ja.md)

From previous bus and peripheral examples, this is a local tutorial progressing toward integration, fault recovery, power control, and proof.

- [DMA](../local-dma/README.md): APB configuration → AXI4 copy → interrupt. Boundary partitioning, errors, abortion, and reset.
- [Multiple-master interconnect](../local-interconnect/README.md): 2×2 AXI4, response destination, ID, contention, and arbitration.
- [Asynchronous APB bridge](../local-cdc-bridge/README.md): Request/response FIFO, different clocks, and global discard due to one-sided reset.
- [Timeout recovery](../local-recovery/README.md): Elimination of stale responses, deadline boundaries, and stop and coordinated reset before tag reuse.
- [Low-power control](../local-power/README.md): Drain, isolation, hold, and recovery. RTL behavioral model.
- [AXI4 formal](../local-axi4-formal/README.md): control proof, serialized data BMC, concurrent acceptance reachability.
- [FIFO equivalence](../local-equivalence/README.md): cycle equivalence of shift and ring methods, counterexample for erroneous modification.

## Division of labor between simulation and proof

Aggregates five simulation examples and two formal examples with different plans and verdicts.

```mermaid
flowchart TD
  accTitle: Division of labor between simulation and proof
  accDescr: Aggregates five simulation examples and two formal examples with different plans and verdicts.
  P["local-system-regression"] --> S["simulation: DMA, connection, CDC, recovery, low power"]
  P --> F["formal: AXI4, FIFO equivalence"]
  S --> C["Functionality, coverage, and mutation detection"]
  F --> T["Proof, BMC, reachability, and planned counterexamples"]
  C --> E["Save detailed results of child runs"]
  T --> E
  E --> G["Parent: determine success and completion of each child"]
```

The figure shows selection ranges and dependencies. This does not mean reusing proof results of a different RTL for the simulation examples.

| Classification of direct children | smoke JUnit | nightly JUnit |
| --- | --- | --- |
| Five simulation examples | 63 items | 81 tests |
| AXI4 formal | 18 tests | 18 tests |
| FIFO equivalence | 16 tests | 16 tests |

## Run the example

The five simulation examples can be run with POSIX, Python 3.10 or later, and Icarus Verilog.

```sh
python3 examples/local-system-regression/run.py --stage simulation --out artifacts/system-smoke
python3 examples/local-system-regression/run.py --stage simulation --profile nightly --out artifacts/system-nightly
```

When running all seven examples, prepare [Temporary virtual environment for formal verification](../local-formal-common/README.md) and activate it.

```sh
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-system-regression/run.py --out artifacts/system-all
```

The default stage is `all`. `--stage formal` can also run only the two formal verification examples. Pass `--profile` and `--seed` to the simulation, and use the default task and depth for each formal verification example. For detailed configuration and task selection, use each example's runner directly.

You can specify the Python script to run the child with `--python`. The default is the same executable as the parent. `--timeout` (alias `--child-timeout`) is the upper limit for **Entire child regression**, defaulting to 1800 seconds; `--formal-timeout` is the upper limit for each SBY task, defaulting to 300 seconds. Do not automatically install tools; treat missing or abnormal conditions as failures. An existing directory specified by `--out` will not be overwritten.

The upper limit for each simulation build and run can be passed to up to five children via `--simulation-timeout`. When omitted, the child defaults (10 seconds each) are used. If nightly runs time out in a high-load environment, specify `--simulation-timeout 60` and adjust the upper limit for the entire child as needed. The number of inputs and pass criteria remain unchanged; timed-out executions are recorded as failures. This value does not apply to the formal task limit.

## How to read the results

The parent saves 7 JUnit files, a manifest of case lists and input hashes, child logs, and a summary. Each child directory preserves the original runner's layout for individual cases, inputs and expected values, configuration, source hashes, logs, waveforms and counterexamples, coverage, and JUnit results.

The parent requires not only a child exit code of 0, but also success in the summary and a match between the planned and actual result counts. The seven parent cases are **Aggregated pass/fail decision for child regressions**. Keep these aggregate verdicts separate from the individual JUnit tests reported by the children.

The simulation children total 9 configurations; JUnit has 63 smoke and 81 nightly tests. The formal children have 18 AXI4 and 16 equivalence tests, unchanged by smoke/nightly. This is a separate plan from the initial 311/384 of 11 examples, 45 AHB/AXI-Lite formal tests, and 64 conventional bus verification parent tests.

On 2026-10-27, using Python 3.14.7, Icarus Verilog 14.0 development version, fixed YoWASP and Z3, we confirmed smoke for all 7 examples, nightly for 5 examples, and 4 types of mutations for each configuration. At the time of adding these 7 examples, the self-tests totaled 143 tests (existing 99 + added 44). Refer to [Handbook home](../../README.md) for the current overall including subsequent examples.

```sh
python3 -m unittest discover -s examples/local-system-regression/tests -v
```

The six parent-runner tests check that a child success flag cannot hide a missing or failed result, that missing Python and existing output directories are handled correctly, and that the simulation timeout reaches the child. They also verify rejection of invalid settings before launch and of duplicate or missing result IDs.

Read the constraints for each example, and use digital model and physical verification, BMC and unbounded proof, reachability and correctness separately. This is not a tutorial that shows execution results for commercial VIP, CDC/RDC, UPF, synthesis, and STA.

The list-style child results also require non-empty unique check IDs. Missing or duplicate IDs and invalid result elements are not treated as success.
