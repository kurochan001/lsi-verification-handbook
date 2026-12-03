# Running interrupt and CDC regressions

[日本語](README.ja.md)

This is a minimal example that runs with Python and Icarus Verilog without using a commercial EDA license. It runs the runner's self-test and the regression of the explanatory IRQ circuit. This is [Continuous regression procedure](../../docs/method/continuous-regression.md) made into a concrete file.

This example is included among the initial 11 examples, which also include [FIFO random verification example](../local-fifo/README.md), [Formal verification example requiring no commercial tools](../local-fifo-formal/README.md), [APB register verification example](../local-apb/README.md), [APB and interrupt combination verification example](../local-apb-irq/README.md), [Random verification example for ready/valid communication](../local-stream/README.md), [SVA execution example](../local-sva/README.md), [Regression reduction comparison example](../local-reduction/README.md), [Arbiter verification example](../local-arbiter/README.md), [UART random verification example](../local-uart/README.md), and [APB, UART, and interrupt integration verification example](../local-apb-uart/README.md). Refer to [Configurations of the first 11 examples](../../README.md#初期の11例の構成) for the overall configuration. Unless otherwise specified, the following counts are the breakdown of the IRQ/CDC regression.

<a id="1-実行するもの"></a>

## 1. Items to execute

- [`run.py`](run.py): Plan generation, compilation, case execution, judgment, and creation of manifest, JUnit, and results.
- [`irq_pending.sv`](rtl/irq_pending.sv): Example circuit and three selectable mutations for verification. Four in total, including one on the CDC receiver side.
- [`irq_tb.sv`](tb/irq_tb.sv): Comparison of states and IRQs based on the specification. Outputs failure labels and completion records.
- [`cdc_delay_model.sv`](tb/cdc_delay_model.sv): Verification model that selects a delay of 1/2/3 receive cycles per transfer.
- [`cdc_receiver.sv`](rtl/cdc_receiver.sv): Example circuit that waits for both paths to match and accepts once per toggle.
- [`requirements.json`](requirements.json): Eight versioned requirements and a mandatory coverage target of 50.
- [`test_runner.py`](tests/test_runner.py): Confirmation of the actual simulation and CLI/JUnit judgment in error cases.

The provisional specification sets PEND on an event, clears it with W1C, prioritizes set when simultaneous, holds on no operation, and IRQ is the logical AND of PEND and IRQ_EN. This example uses active-low **Synchronous reset**. Set priority is the specification for this example, not a general rule for W1C.

Execute the following for the normal circuit.

- 16 basic operation cases: 2 initial PEND states × 2 IRQ_EN states × 4 operation types.
- 12 timing cases: 2 initial PEND states × 2 IRQ_EN states × time difference between event and clear of −1, 0, or +1.
- 3 cases for reset during operation: PEND hold, conflict with event/clear, and during masking. Compare the hold after deassertion and the first event.
- One CDC model case covers 18 goals. Each of the two paths can shift by −1, 0, or +1 receiver clock cycles, giving nine combinations for each of the rising and falling edges.
- For nightly runs only, add random sequences of 64 operations each using 3 seeds.

Separate checks detect four mutants that give clear priority, block event capture when masked, ignore reset when PEND=1, or accept data too early on the CDC receiver side. Additionally, perform one self-check where X is injected into the state and the checker detects unknown values propagated to the IRQ. **Detection of planned mutations and X injection constitutes success for this check item**. Record separately from normal circuit failures, and do not treat compilation errors or arbitrary crashes as detection success.

| Profile | Normal circuit cases | Mutation detection | Self-check for X | Requirement and coverage determination | Total JUnit |
| --- | --- | --- | --- | --- | --- |
| smoke | 32 | 4 | 1 | 1 | 38 |
| nightly | 35 (3 of which are cases with 64 operations each) | 4 | 1 | 1 | 41 |

The count here is per case. Generate `COVER` records from observations judged by the procedural checker, and cross-check them against the requirement's mandatory goals using Python. This is not the count of coverage measured by covergroup DB or SVA. It does not include product IP, UVM, formal verification, or real-bus software verification.

The CDC is a verification model that holds the transmitted value until transfer completion. Drive the transmitter and receiver at different clock periods, and shuffle the delay groups of each transfer using a seed. After determining that the receiver waits for agreement on both paths and accepts each toggle without early acceptance, omission, or duplication, it collects 18 targets from the actual receive cycle. Inconsistencies between intermediate paths are allowed. This is not a model that has completed verification of physical metastability, MTBF, short pulses, req/ack, and the asynchronous FIFO.

The X check is a limited example where X injected into PEND propagates to IRQ and is detected by `IRQ_OUTPUT_UNKNOWN`. This does not replace X propagation analysis of the entire design or simulator-specific Xprop.

## 2. First, run locally

In a POSIX environment such as Linux or macOS, Python 3.10 or later, `iverilog`, and `vvp` are required in PATH. On Debian-based Linux, prepare `apt-get update` and `apt-get install python3 iverilog`, among others, in an environment with administrative privileges. No additional Python packages are required.

Run from the repository root.

```sh
python3 -m unittest discover -s examples/local-irq-cdc/tests -v
python3 examples/local-irq-cdc/run.py
python3 examples/local-irq-cdc/run.py --profile nightly --seed 17
```

If normal, the runner's self-test integration tests and regression pass. The regression produces the following output.

```text
PASS     atomic-p0-en0-op0: 3 checked cycles
DETECTED detect-clear-priority: expected mutation detected by IRQ_SET_WINS
DETECTED detect-masked-storage: expected mutation detected by IRQ_SET_ONLY
Coverage: 50/50 required goals
Regression: PASS
```

The output destination for each run is `artifacts/local-timestamp/`. `--out` can also be specified, but to avoid confusion with old results, it does not write to existing directories. Git ignores `artifacts/`.

The following demonstrates injecting a clear-priority bug into the normal circuit.

```sh
python3 examples/local-irq-cdc/run.py --demo-bug 1
```

This command results in **Exit code 1**, and 8 cases of the normal circuit fail. Because requirement and coverage judgments also fail, JUnit reports a total of 9 failures. The 4 planned mutation detections and X self-checks succeed separately.

## 3. Periodic execution (nightly)

```sh
python3 examples/local-irq-cdc/run.py --profile nightly --seed 17
```

Nightly adds 64 operations each for start seed, start seed+1, and start seed+2, totaling 41 items including mutations, X, and requirement judgments. With the same start seed, this is a re-check of the fixed column. When changing the exploration seed, save both its value and the manifest.

This example is included in [Nightly full-example CI](../../tools/CI.md). When changes occur, Quality is narrowed to representative examples and Affected includes only examples impacted by the change, so this IRQ example is not executed every time. For individual execution, smoke/nightly and the start seed are recorded. Job success or failure is determined by the runner's exit code. Publishing JUnit results for display does not by itself mark the job as failed. The runner for this example reflects failures and errors to exit code 1. The operational approach is summarized in [Continuous regression workflow](../../docs/method/continuous-regression.md).

<a id="4-保存するものと判定"></a>

## 4. Determination of what to save

| File | Description |
| --- | --- |
| `manifest.json` | Scheduled cases, profile, seed, operation sequence, source SHA-256, and Python version |
| `tools.json`, `*-version.log` | Version display of the Icarus and vvp actually used |
| `builds.json`, `build-*.log` | Compilation commands and results for each mutation |
| `summary.json` | Count and pass/fail of matching between planned and actual results, with separate counts for normal circuits and mutation checks |
| `requirements.json`, `coverage.json` | Version and target of the requirements used, mapping of observed targets and case IDs, pass/unmet status per requirement |
| `junit.xml` | Case-by-case results readable in CI test result displays, etc. |
| Directories for each case | Input operation sequences, execution commands and states, logs, and VCD waveforms |

Run every planned case and check the normal-completion records, the number of cycles compared, and the expected failure labels. Timeouts, compilation failures, missing completion records, and mutation failures for other reasons do not count as successes. In normal runners, all of them reflect aggregation judgments as failures.

Do not infer coverage reachability from case successes alone; cross-check declared targets against actual `COVER` records. Intermediate observations may be logged, but they do not compensate for normal-case failures or mutation cases that break correctness when establishing normal-function reachability. In self-checks of X, only the targets corresponding to those detections are adopted.

`requirements-and-coverage` is a JUnit entry separate from the planned cases. If required targets are missing even when all cases succeed, this item fails, and the regression exits with code 1. This is an implementation that judges the requirement snapshot of this example, not a function to update a general-purpose requirement ledger.

On timeout, stop the process group that was separated at startup. On SIGTERM/SIGINT to the runner, stop the running group and exit abnormally. Intermediate manifests and individual logs are retained. An interrupted regression may end before it writes the final JUnit and summary files. Cancelling jobs on an external compute farm and stopping processes that have detached into another session require separate support.

This minimal example executes cases sequentially within a single run. Distributed case execution, cancelling jobs on an external compute farm, central management of commercial licenses, merging coverage databases, and automatically updating the requirements ledger are unimplemented. When extending to actual projects, follow [Operation of continued regression testing](../../docs/method/continuous-regression.md).

Tool versions change with environment or package updates. This example records the runtime tool version and source. If strict reproducibility is required, create a verified environment (e.g., container image) and fix the digest and tool version.

<a id="5-確認した範囲"></a>

## 5. Scope of verification

On 2026-10-25, 12 integration tests were executed on macOS, Python 3.14.7, and Icarus Verilog 14.0 devel (`s20260301-411-gca6b8d376`). Smoke passed 32 normal cases, four mutation types and the X self-check, covering eight requirements and 50 targets. Further checks exercised nightly, the demo's eight failures and coverage verdict, a missing compiler, timeouts, missing completion records, a different checker failing, child process termination, and exclusion of uncovered targets and mutant results from passing coverage.

On 2026-10-25, execution was also performed on a Debian bookworm, Python 3.11.2, and Icarus Verilog 11.0 environment. Initially, the CDC model `input integer` caused a compilation error in this version, so the input was modified to an explicit 32-bit signed wire. After the fix, the results matched the local runs. All 38 smoke JUnit cases and all 41 nightly cases (seed 17) passed. In the bug demonstration, eight functional checks and one requirements-and-coverage check failed as expected.

## Stop processing after timeout

The common process execution process attempts to stop the process group upon timeout. Even if the stop API returns an error, it attempts to stop the direct child process, limits the post-processing wait time, and records the error in the execution result and log. If the runner cannot confirm that all descendant processes stopped, record an error. The run earns no mutation detection credit. Fixed the issue where normal aggregation and JUnit creation were interrupted by post-processing exceptions. If the process is forcibly terminated from outside, it may stop before the files are saved.

Including these 2 additional checks for this processing, the IRQ runner self-test consists of 18 tests. The initial 11 self-tests total 136 items.
