# Formal verification of a FIFO with open-source tools

[日本語](README.ja.md)

An example of preparing open-source Yosys, SymbiYosys (SBY), and Z3 in a Python virtual environment and verifying the existing [Synchronous FIFO](../local-fifo/README.md). Commercial tools and installation of tools with administrative privileges are not required.

Perform unbounded proofs for control properties, bounded verification for data, and reachability checks for required states as separate tasks. Verify that counterexamples are produced by intentional faults and that normal operation cannot be confirmed with overconstraints.

## Three types of results from the formal model

Connect the FIFO and independent reference model in a harness and execute control, data, and reachability queries separately.

```mermaid
flowchart TD
  accTitle: Three types of results from the formal model
  accDescr: Connect the FIFO and independent reference model in a harness and execute control, data, and reachability queries separately.
  R["Synchronous FIFO, reference queue, input assumptions"] --> Y["Verification model generation with Yosys"] --> S["SBY, Z3"]
  S --> P["Control prove: unbounded proof"]
  S --> B["Data BMC: up to depth 10"]
  S --> C["Cover: reachability of 6 targets"]
  S --> N["Diagnosis of mutations and excessive assumptions"]
```

The figure is a fixed task for this example. Do not reinterpret BMC or cover PASS as a proof of all data behavior over arbitrary time.

## 1. Tools used

| Tools | Role in this example |
| --- | --- |
| Yosys | Load the RTL and harness, and generate a verification model |
| SymbiYosys (SBY) | Execute and manage proof, bounded-check, and reachability tasks and engines |
| Z3 | Use an SMT solver to examine counterexamples, reachability paths, and the validity of induction |
| YoWASP | Provide the WebAssembly version of Yosys and SBY-related commands as a Python package |

Pin the package version confirmed in [`tools-requirements.txt`](tools-requirements.txt) and install it into a Python virtual environment via pip. No commercial EDA license is used.

YoWASP is an unofficial distribution package of Yosys. The used version is recorded in the manifest and the tool version display. [YoWASP description](https://yowasp.org/), [SBY installation method](https://yosyshq.readthedocs.io/projects/sby/en/stable/install.html)

## 2. Verification target and assumptions

The target RTL uses [`../local-fifo/rtl/sync_fifo.sv`](../local-fifo/rtl/sync_fifo.sv) as is. Two configurations with a data width of 8 and depths of 1 and 3 are checked respectively. The FIFO's simultaneous read/write and acceptance conditions when empty or full are the same as in the simulation example.

[`fifo_formal.sv`](fifo_formal.sv) compares the occupancy count derived from the specification and a linear reference queue with the DUT output. Reset is assumed only at the first sampling edge; subsequent resets, write/read requests, and input data are arbitrary. It does not prohibit write requests when full or read requests when empty.

Single-clock, synchronous reset, and two-valued model. The state before startup is distinguished from the guarantee after the first reset, and `$past` is not checked in the first sample with no history. Asynchronous FIFO, CDC, X/Z, multiple clocks, and unbounded liveness are out of scope.

Uses immediate `assert`, `assume`, `cover`, and `$past` handled by the native Yosys frontend. Not an environment that can read all SystemVerilog concurrent assertions. [SBY syntax and history description](https://yosyshq.readthedocs.io/projects/sby/en/stable/verilog.html)

## 3. Separate proof, bounded checking, and reachability

| Task | Target and expected results | What can be concluded from this result |
| --- | --- | --- |
| `control-proof` | `prove` passed six control properties | Under the assumptions and target configuration, the target control properties were proved unbounded by induction |
| `data-bmc` | `bmc` passed at depth 10 | No counterexamples were found up to the finite depth for seven properties involving data comparison |
| `scenario-cover` | `cover` reached six targets at depth 10 | Paths to the targets were obtained. Not a result of proving correctness of all paths or unbounded data consistency |

The six control properties are occupancy count match, occupancy count range, full/empty, read valid signal, reset, and output hold during cycles with no reads. Enable `ap_data` in `data-bmc` and the normal cover task. Passing `control-proof` supplies no unbounded proof of data ordering.

The six cover targets are empty after reset, full, simultaneous requests, reset while holding data, a subsequent read, and repeated transfers that exercise wraparound. The cover property for concurrent requests checks that the request signals are asserted at the same time. At depth 1, it does not require accepting both reads and writes simultaneously.

Specify `cover_assert on` in the normal cover, and do not use paths that violate assertions toward goal achievement. These six goals are a separate plan from the 18/22 goals in the simulation example. Formal reachability alone does not fill simulation coverage. For the meanings of mode and depth, see [SBY configuration documentation](https://yosyshq.readthedocs.io/projects/sby/en/stable/reference.html).

## 4. Detect bugs and overconstraints

In addition to the normal model, run BMC on three mutations.

| Task | Intentional bugs | Mandatory counterexample labels |
| --- | --- | --- |
| `detect-mutation1` | Invert the least significant bit of read data | `ap_data` |
| `detect-mutation2` | Accepts writes even when full | `ap_count` |
| `detect-mutation3` | Ignore resets during data hold | `ap_reset` |

A FAIL from SBY alone does not constitute a successful detection. Verify violations of intended assertions, SBY termination status and exit code, and the presence of counterexample VCDs. FAILs due to errors, timeouts, unknowns, or other reasons do not constitute successful detection.

Additionally, apply an intentionally overconstrained assumption of constant reset.

1. `overconstrained-proof`: The control proof passes.
2. `detect-overconstraint`. All six normal-operation covers remain unreached through depth 10 and the task fails.

With this set, it becomes clear that a passing proof alone does not confirm the required behavior. The reset-value check remains active. A missed cover at finite depth cannot establish general unreachability. This example also reviews the assumptions to establish the cause. The two tasks are diagnostic. Neither result counts toward verification of the normal model.

## 5. Run the tests

The tool can be prepared in a virtual environment for a temporary directory using POSIX environments such as Linux and macOS with Python 3.10 or later. Run from the repository root.

```sh
python3 -m venv /tmp/lsi-formal-venv
. /tmp/lsi-formal-venv/bin/activate
python3 -m pip install -r examples/local-fifo-formal/tools-requirements.txt
python3 examples/local-fifo-formal/run.py --depth 3
python3 examples/local-fifo-formal/run.py --depth 1
python3 -m unittest discover -s examples/local-fifo-formal/tests -v
```

For the correct model, the regression runner exits with code 0 only after the normal tasks pass, counterexamples are found for all three mutations, and the covers are shown to remain unreached under the overly restrictive assumption. Distinguish between SBY FAIL in the diagnostic task and failure of the entire regression.

`--demo-bug 1` also introduces a data defect on the normal model side. The normal-case `data-bmc` fails, and the runner exits with code 1. The eight self-tests for judgment and evidence can be executed without a formal verification tool.

## 6. Evidence and judgment to save

The default output destination is `artifacts/formal-local-timestamp/`. Use a new directory and do not overwrite old results.

The manifest records hashes for the target RTL, harness, configuration files, and runner, together with the selected configuration, search depth, planned tasks and their assumptions, and package versions. For each task, save the generated SBY configuration, model, final status, complete logs and verdict, along with VCD and witness files for counterexamples and reached cover goals.

From `model/design.json` after reading, cross-check with a fixed list of assert, assume, and cover names. Do not consider it a success if there are missing properties or assumptions not in the plan. In proofs, verify induction completion; in coverage, verify reachability of all goals and traces. Do not mistake missing tasks, errors, or incomplete tasks for zero failures.

`summary.json` separately saves the actual SBY status per task and the judgment against the expected results of this material. On timeout or SIGTERM/SIGINT, stop the running process group. In case of premature termination, completion of the final JUnit and summary is not guaranteed.

Even if the package version is fixed, the container tag, Python version, and distributed binaries are not necessarily identical. Record the actual version and inputs as evidence; in operations requiring strict reproducibility, also fix the image digest.

<a id="7-実行確認の記録"></a>

## 7. Record of execution verification

On 2026-10-26, all 8 tasks of depth 1 and 3 were executed in a local temporary virtual environment, and it was confirmed that normal tasks and diagnostic tasks were judged as scheduled. In `--demo-bug 1`, even when the control proof passed, the data BMC failed, and the regression exit code was 1. All 8 trace judgment tests also passed.

On the same day, the fixed version of the tool was installed via pip in a Python 3.11.17 environment, and all 16 tasks of depth 1 and 3 yielded the expected results. From the manifest, it was also confirmed that the dependency packages match the version of `tools-requirements.txt`.

In this environment, using `summary.json` for each configuration, the control proof, data BMC at depth 10, reachability of 6 targets, counterexamples for 3 types of mutations, and diagnosis of overconstraints were cross-checked. These results are limited to the targets and proof scope of Sections 2 and 3.
