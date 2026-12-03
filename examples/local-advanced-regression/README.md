# Seven packet, software, numerical, and completion verification examples

[日本語](README.ja.md)

This is a local tutorial that extends the meaning of data and the use of the verification environment from existing integration examples. Executes the following seven examples together.

- [AXI4-Stream](../local-axis/README.md): Packet boundaries, valid bytes, backpressure, and mid-packet drops.
- [C driver](../local-c-driver/README.md): Accesses the actual DMA RTL from compiled C code, and verifies startup, status monitoring, IRQ, and recovery.
- [Read-write conflicts in the same address region](../local-memory-order/README.md): Cross-checks multiple masters using a reference memory that follows the actual capture timing.
- [Fixed-point DSP](../local-dsp/README.md): Sign, rounding, upper/lower limits, saturation, history, and output waiting.
- [cocotb](../local-cocotb/README.md): Verifies existing APB using Python-based stimulus, phase monitors, and a register model.
- [Simulator differences](../local-differential/README.md): Specification matching between Icarus and Verilator and comparison of valid observation sequences.
- [Completion deadline proof](../local-progress/README.md): Proof specifying the receiver's progress conditions, and a counterexample with those conditions removed.

## Execution scope and aggregation hierarchy for the 7 cases

simulation selects 6 cases, formal selects 1 completion deadline proof, and the parent aggregates the results of each child regression.

```mermaid
flowchart TD
  accTitle: Execution scope and aggregation hierarchy for the 7 cases
  accDescr: simulation selects 6 cases, formal selects 1 completion deadline proof, and the parent aggregates the results of each child regression.
  P["local-advanced-regression"] --> S["simulation: 6 cases"]
  P --> F["formal: completion deadline proof"]
  S --> C["Common simulation: Stream, DSP, and contention"]
  S --> H["Host: C, cocotb, and difference"]
  C --> E["Child details: JUnit, log, and waveform"]
  H --> E
  F --> E
  E --> G["The parent determines pass/fail for 7 child regressions"]
```

Count the aggregate verdict separately from the child results. When some steps are selected, unselected examples are not treated as passed

| Classification of direct children | smoke JUnit | nightly JUnit |
| --- | --- | --- |
| Three common simulation examples | 35 tests | 45 tests |
| 3 host examples | 37 tests | 51 tests |
| Formal verification of the completion deadline | 16 tests | 16 tests |

## Setup and execution

Uses POSIX, Python 3.10 or later, Icarus, Verilator, C/C++ compiler, and make. cocotb uses [Dedicated virtual environment](../local-cocotb/README.md), and formal uses [Existing virtual environment](../local-formal-common/README.md). Can be reused without overwriting the existing environment.

```sh
python3 examples/local-advanced-regression/run.py \
  --cocotb-python /tmp/lsi-cocotb-venv/bin/python \
  --formal-python /tmp/lsi-bus-formal-venv/bin/python \
  --out artifacts/advanced-all
```

Under `--formal-python`, append its Python bin directory to the child process's PATH. Does not modify the parent environment. Does not automatically install tools or packages; missing ones cause failure.

```sh
python3 examples/local-advanced-regression/run.py --stage simulation --profile nightly \
  --cocotb-python /tmp/lsi-cocotb-venv/bin/python --out artifacts/advanced-nightly
python3 examples/local-advanced-regression/run.py --stage formal \
  --formal-python /tmp/lsi-bus-formal-venv/bin/python
```

The default stage is all. The simulation stage runs six examples, and the formal stage runs the completion-deadline example. Pass `--profile` and `--seed` to the simulation. Select the default child with `--python`, and the dedicated environment with `--cocotb-python` and `--formal-python`; if omitted, use the same Python as the parent. For detailed configuration and task selection, use the CLI of each example directly.

`--timeout` (alias `--child-timeout`) is the upper limit for the entire child regression (default 1800 seconds), and `--formal-timeout` is the upper limit for each SBY task (300 seconds). An existing directory specified by `--out` will not be overwritten.

## Judgment and aggregation

The parent checks each child's exit code 0, summary success, and consistency between the scheduled count and the result count. The parent's 7 items are the pass/fail judgments during aggregation of the child regression. The individual JUnit files for children, the JUnit files output by cocotb, and the execution of two backends are not double-counted as additional test cases for the same test.

The child JUnit files for the six simulations contain 72 smoke and 96 nightly cases, and the formal completion deadline cases total 16. Of these, the three examples for [Shared simulation runner](../local-common/README.md) total 35/45 cases, and the three examples for [Host runner](../local-host-common/README.md) total 37/51 cases. They are saved in a separate plan and output destination from the original regression.

Negative tests include RTL mutations, C code errors, expected value errors, different backend settings, and missing progress conditions. The number of detections is not treated as a uniform RTL mutation detection rate. Check the injection targets and required detection labels for each example.

On 2026-10-27, all 7 regression examples and 6 nightly runs succeeded. The total local self-tests are 190 cases, consisting of 143 existing plus 47 added. For each child, the source hash of the comparison target, normal coverage, waveforms, counterexamples, logs, and tool versions are saved.

```sh
python3 -m unittest discover -s examples/local-advanced-regression/tests -v
```

Four checks exercise the parent runner: a success flag from a child must not hide missing results or failure, and the runner must handle a missing execution environment and protect existing output. Refer to each individual README for the execution scope of each example.

The list-style child results also require non-empty unique check IDs. Missing or duplicate IDs and invalid result elements are not treated as success.
