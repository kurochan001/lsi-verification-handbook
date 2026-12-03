# Running formal regressions for the system examples

[日本語](README.ja.md)

These are SBY runners used by [AXI4 formal example](../local-axi4-formal/README.md), [FIFO equivalence example](../local-equivalence/README.md), [Completion deadline example](../local-progress/README.md), [Top-K selection example](../local-topk/README.md), [Connectivity example](../local-connectivity/README.md), [Division example](../local-divider/README.md), [Instruction decoder example](../local-riscv-decoder/README.md), [Example of fixed-time comparison](../local-constant-time/README.md), [Register renaming and ROB example](../local-rename-rob/README.md), and [Floating-point adder example](../local-fp-adder/README.md). Each example is launched from `run.py` (for the divider, register renaming and ROB, and floating-point adder, use `formal.py`); do not execute this file directly.

## Mapping of models, tasks, and evidence

Execute each task on the model with fixed configuration and assumptions, and cross-check for the expected type of result and evidence.

```mermaid
flowchart TD
  accTitle: Mapping of models, tasks, and evidence
  accDescr: Execute each task on the model with fixed configuration and assumptions, and cross-check for the expected type of result and evidence.
  P["RTL, harness, configuration, and assumptions"] --> Y["Modeling with Yosys"] --> I["Cross-check the property list against the fixed plan"]
  I --> S["Task execution with SBY"]
  S --> R["Check the status, engine completion, and whether the expected property was violated"]
  R --> E["Save JUnit, counterexamples, and reachability traces"]
```

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| prove | PASS and induction completion | Unbounded proof under assumptions |
| BMC and cover | Completion at specified depth / full goal coverage | Distinguish between finite depth and reachability |
| Mutations and environment counterexamples | FAIL of planned assertions and counterexamples | UNKNOWN and TIMEOUT are failures |

## Tool preparation

Use POSIX and Python 3.10 or later. At the repository root, install pinned tools into a dedicated virtual environment only on the first run. `artifacts/` is not tracked by Git, but unlike `/tmp`, it is not deleted by OS temporary file cleanup. The already prepared environment can be activated as is.

```sh
python3 -m venv artifacts/toolchains/formal-venv
. artifacts/toolchains/formal-venv/bin/activate
python3 -m pip install -r examples/local-bus-formal/tools-requirements.txt
```

The tools are [YoWASP](https://yowasp.org/) version Yosys, SBY, and Z3. All are open source; no commercial licenses or system-wide installations are used. The `yowasp-yosys` distribution also includes the SBY, smtbmc, and witness commands. Use the Python virtual environment as well, and leave the actual package/tool versions as evidence. Refer to [Existing preparation steps](../local-bus-formal/README.md) for the distribution and command locations.

From the next time onward, execute the following at the repository root. Activation is also required in other terminals. If the environment is moved or deleted, recreate it using the initial steps above.

```sh
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-riscv-decoder/run.py
```

## Execution options

```sh
python3 examples/local-axi4-formal/run.py
python3 examples/local-equivalence/run.py
python3 examples/local-axi4-formal/run.py --configuration bytes16 --task data-bmc --bound 12
```

`--configuration` defaults to all, and `--task` defaults to all; you can also execute only specific tasks. Success for only a subset does not constitute completion of the entire regression; check the manifest's selected cases. `--bound` is the BMC/cover depth, ranging from 8 to 64. The defaults are: AXI4, equivalence, constant-time comparison, register renaming, and ROB at 12; completion deadline at 24; Top-K, connectivity, instruction decoder, and floating-point adder at 8; and divider at 16. The prove example may use different depths: AXI4 and constant-time comparison at 8, and a stateless instruction decoder at 1.

`--timeout` sets the timeout for retrieving tool versions and for each SBY task. The defaults are: AXI4 at 300 seconds; equivalence, completion deadline, connectivity, instruction decoder, and constant-time comparison at 120 seconds; Top-K, divider, register renaming, and ROB at 600 seconds; and floating-point adder at 1200 seconds. Set a slightly shorter upper limit within SBY itself. Specify the executable with `--sby`, `--yosys`, `--smtbmc`, and `--witness`, and the new save destination with `--out`.

`--demo-bug 1..4` is an option that introduces specified mutations even for normal proof/data inspection to verify regression failures. Dedicated mutation detection cases are kept separately. Even if the control proof passes, the data BMC may fail for data-only bugs in AXI4.

## Judgment and saving

Save the SHA-256 hashes of all sources, runners, and tool requirements, as well as selected cases, configurations, assumptions, properties, and package versions. Copy the RTL and harness for each task, and retain the SBY configuration, logs, status, compiled `inventory.json`, VCD/witness, and `result.json`. The overall outputs include `coverage.json`, `summary.json`, and `junit.xml`.

- prove requires PASS and induction completion. UNKNOWN and TIMEOUT are not considered successes.
- BMC requires PASS and engine completion, and limits guarantees to the specified depth.
- Cover requires reachability of all fixed targets and VCD/witness output.
- For each mutant or expected environmental counterexample, require a FAIL on the designated assertion, a nonzero exit, and a counterexample trace. A crash or a FAIL from a different assertion alone does not count as detection.
- A counterexample to the induction step in k-induction (`trace_induct`) can start in an unreachable state. Such a trace does not demonstrate a reachable failure. It saves results but does not require a witness and does not count as a counterexample.
- Cross-check the compiled parameters and the names and counts of asserts/assumes/cover against the fixed plan.
- With reset held asserted, separately check that the proof passes and that none of the normal cover targets are reached. Does not add diagnostic reachability to normal run coverage.

Run `memory_map` to lower the small memory to logic before checking it. It does not replace the existing AHB/AXI-Lite formal runners; their 45 tasks are a separate plan.

Normally, read all sources, then set the configuration and mutation parameters to `TOP`. If the plugin defines `prepare(parameters, case)`, use its return value instead of this reading procedure. [Connectivity example](../local-connectivity/README.md) is used to flatten the SoC, expose internal ports, and then read the check circuit. If the parameterized module differs from `TOP`, specify its name in `PARAMETER_MODULE` and cross-check the compiled parameters there.

```sh
python3 -m unittest discover -s examples/local-formal-common/tests -v
```

The 24 tests cover verdicts, missing evidence, timeouts, unintended violations, expected counterexamples outside the environmental assumptions, property counts, missing tools, and protection of the output directory. They also check matching against `PARAMETER_MODULE`, inclusion of the `prepare` step in the SBY configuration, handling of induction-step counterexamples, missing status files, undetected mutations, exclusion of cover hits from failed runs, and rejection of an empty plan. This is separate from the command that actually runs the proof. Refer to [SBY primary source](https://yosyshq.readthedocs.io/projects/sby/en/stable/verilog.html); we created the operation and verification method for this course.
