# Cross coverage and additional test selection for APB and interrupts

[日本語](README.ja.md)

This is a local tutorial applying [Proposal for functional cross coverage](../../docs/feature-interaction-coverage-proposal.md) to the existing [APB + interrupt circuit](../local-apb-irq/README.md). Using the original RTL, normal-case checks, and the 44/45 mandatory targets, it adds cross and temporal relationship measurements including preconditions. Executed with Python 3.10 or later and Icarus Verilog.

## 1. Select additional cases from existing test results

```mermaid
flowchart TD
  accTitle: Select additional cases from APB observation results and re-execute
  accDescr: Fix the model and candidates, and execute learning with existing cases and additional candidates. Select deficiencies from the results, re-execute all candidates and the selected set, and compare reachability, pass rate, detection power, and cost.
  M["Model, mandatory targets<br/>Existing cases, additional candidates"] --> L["Learn and execute in RTL<br/>Save actual reachability and judgments"]
  L --> B["Enumerate deficiencies in existing cases"]
  B --> S["Retain existing cases<br/>Select based on the number of additional targets and cycle count"]
  S --> F["Re-execute all candidates"]
  S --> R["Re-execute the selected set"]
  F --> C["Cross-check targets and detection power<br/>Cycle count, CPU time<br/>Compare execution cost"]
  R --> C
```

Keep existing boundary and random cases, and select additions from the set of candidates using a greedy method based on actual observations. If the learning cases fail, or if the goal cannot be met even with all candidates, do not proceed to selection. Do not reuse learning results for verification results; re-execute both all candidates and the post-selection set.

In this comparison runner, first execute all existing cases and additional candidates to obtain reachability records. Also save the learning cost. Introducing the entire comparison job does not mean the cost will be lower than the original regression. The required targets are fixed. The method guarantees neither a minimum-size test set nor freedom from bugs.

## 2. Model and denominator

We explain the approach to selecting factors, degrees, and focus areas in [Worked example of selecting cross-coverage conditions](../../docs/method/cross-test-selection-walkthrough.md). You can confirm with small numerical examples that important higher-order conditions are missing from the row set covering two factors, and that unselected valid conditions remain even after adding focus areas.

Save the revision of [`model.json`](model.json) and evaluate each interrupt source and wait=0/1/3 configuration independently. The ordinary coverage cross has four factors: prior PENDING, mask, W1C clear bit, and event. Each is 0 or 1. Apply the same model separately to each interrupt source. The source number is outside the set of combinatorial factors.

| Objective groups | Denominator per wait configuration | Reachability conditions/roles |
| --- | --- | --- |
| `pairwise` | 96 | 4 interrupt sources × 6 factor pairs × 4 level pairs. Count from the actual observation of a normal W1C transfer completion |
| `priority` | 32 | All combinations of 4 interrupt sources × mask × clear × event with PENDING=1 before the operation. Maintain existing focused cross-products |
| `temporal` | 48 | 4 interrupt sources × 2 initial PENDING states × 2 mask states × 3 event-acceptance edge offsets |
| `legacy` | 44 / 45 | All targets of the existing catalog wait=0 is 44, wait=1/3 is 45 Retain the original catalog and application conditions |
| `full4_diagnostic` | 64 | All 16 combinations of the four factors for each of the four interrupt sources. Diagnostic for comparison; not a mandatory requirement after selection |

Since the denominators and meanings for each group differ, the aggregated rate is not used as an indicator of verification completion. The 12 targets for single PEND in the original procedure and the 48 targets for the new actual circuit are separate models. The selected two-factor, priority, and timing targets can be met while some four-factor combinations remain unexercised. This is not a result confirming the correctness of higher-order conditions that were not selected as targets.

### Timing relationship observation conditions

Set the PCLK edge that actually accepted the W1C as 0, and count where the single event of the target bit was accepted at -1, 0, or +1. Initial PENDING is before the edge -1 update. Record a hit only if reset is inactive at all three edges, the mask stays constant across the update, and no other W1C clears the same bit at either neighboring edge. Does not carry over events or states from other executions.

The normal cross coverage likewise receives no hits during SETUP, wait states, error responses, or reads. Distinguishes between a new two-factor target including pre-PENDING=0 and existing 32 cross products with only pre-PENDING=1.

### Separation of plan, reach, and pass

| Record template | Evidence |
| --- | --- |
| Planned coverage | A Python state model based on the specification and a planned target derived from saved input sequences |
| Observed reach | Actual APB signals, PENDING/CONFIG before and after updates, and IRQs output by the testbench, along with the clock sequence for the same case |
| Pass with judgment | Goal when all cycles of observation and judgment records are complete after checking all normal cases and confirming completion |

Adds an arbitrary `+TRACE=path` output to the existing testbench. `OBS` saves the actual value before the state checker fails, and `OK` outputs after completing all comparisons of APB, state, and IRQ for that cycle. Missing or duplicate observations, X/Z, mismatch with input sequences, discontinuities in state before and after updates, and insufficient termination are errors. Cases that fail or remain incomplete are not counted as passed, even if reached partway.

`legacy` is measured using a Python collector based on the existing `COVER` log, and the new group is based on `TRACE`. Not a native covergroup DB or SVA execution example. An existing independent reference model supplies the expected values. The DUT outputs are never fed back into that calculation.

## 3. Scope of candidates and selection

| Test cases | smoke | nightly | Description |
| --- | --- | --- | --- |
| Existing test cases | 2 | 4 | The original boundary cases plus random operations with one smoke seed or three nightly seeds. All cases are retained after selection |
| Additional state candidates | 64 | 64 | All combinations of four factors for each interrupt source. Execute reset, initialization, W1C, and read-back for each case |
| Additional candidates related to timing | 48 | 48 | Execute with variations in cause, initial PENDING, mask, and edge difference |
| All candidates | 114 | 116 | Used for learning and re-execution of all candidates |

Selection uses the number of additional required goals covered in a passing training run divided by the candidate's planned cycle count. Retain the original boundary and random cases first, and add only candidates that fill the gaps. Fix the order by case ID as well. Reproduction requires the same sources, model, catalog, configuration, profile, seed, random operation count, and tool versions.

## 4. Run the example

On POSIX environments such as macOS/Linux, use `iverilog` and `vvp` on the PATH. No additional Python packages are required. To reuse the RTL and runners across examples, clone the entire repository and run from the root.

```sh
python3 examples/local-apb-irq-coverage/run.py --out artifacts/apb-irq-coverage-smoke
python3 examples/local-apb-irq-coverage/run.py --profile nightly --out artifacts/apb-irq-coverage-nightly
python3 examples/local-apb-irq-coverage/run.py --wait 1 --seed 73 --transactions 40 --out artifacts/apb-irq-coverage-wait1
python3 -m unittest discover -s examples/local-apb-irq-coverage/tests -v
```

- `--wait all|0|1|3`: default is all. Do not mix configuration results; cross-check the mandatory targets for each configuration.
- `--profile smoke|nightly`: default is smoke. The existing random tests run 200 operations with one seed for smoke and 2,000 operations per seed with three seeds for nightly. nightly is a setting to increase the local execution volume, not an automatic schedule.
- `--transactions`: Number of operations per seed of existing random cases. 1〜10000. Do not reduce fixed boundaries or additional candidates.
- `--seed`: Non-negative integer. nightly is seed, seed+1, and seed+2.
- `--model`, `--requirements`: Inputs to the model and the original catalog. The implementation fixes the factors, number of interrupt sources, and interaction strength. General-purpose covering-array generation is outside its scope. Can also be used to verify failures due to additional unmet targets.
- `--timeout`: Seconds per version acquisition, build, and execution. This is not the overall time limit.
- `--iverilog` and `--vvp`: Specify the tool.
- `--out`: New output destination. Existing directories are not overwritten.

## 5. Detection output and error-case judgment

The normal RTL configuration is preserved. Use fault-injection parameters to introduce the following six mutations and assess detection capability. Specify the added register-side mutation from the testbench's `REGISTER_MUTATION`; the default value of 0 maintains the original behavior.

| Faulty implementation | Injection destination | Required detection label |
| --- | --- | --- |
| Do not save events during masking | Coupling section | `APB_IRQ_PENDING` |
| Issue IRQ while ignoring the mask | Coupling section | `APB_IRQ_OUTPUT` |
| Retain IRQ after clearing | Coupling section | `APB_IRQ_RELEASE` |
| Prioritize W1C clear over events | Register | `APB_IRQ_PENDING` |
| Reflect writes during SETUP | Register | `APB_STATE` |
| Invalid writes modify CONFIG | Register | `APB_ERROR_SIDE_EFFECT` |

Prioritize existing cases included in both methods, execute them in a fixed order, and stop at the point where the first expected violation is detected. Do not report that every combination of test case and mutation was run. Check the expected labels, termination status, and presence of observations and waveforms. A crash, build failure, or timeout does not count as successful detection. Coverage hits from mutation cases do not count toward normal-run passes.

Next is a diagnostic that confirms an exit code of 1.

```sh
python3 examples/local-apb-irq-coverage/run.py --wait 1 --omit-additions --out artifacts/apb-irq-without-additions
python3 examples/local-apb-irq-coverage/run.py --wait 0 --demo-bug clear-priority --out artifacts/apb-irq-priority-bug
```

If additional candidates are omitted, even if the existing 44/45 targets are met, it fails due to insufficiency in the new model. If a normal run uses faulty RTL, retain the observed coverage hits, fail the exercise and produce no passing evidence.

## 6. How to read evidence and cost

- `manifest.json` records SHA-256 hashes for the model, original catalog, and input sources, plus every candidate input sequence and its planned targets, mandatory groups, cases to retain, and the policies for selection and mutation runs.
- `model.json` and `requirements.json`: the model used and the existing catalog.
- `tools.json` and `builds.json`: tool version, build arguments, exit code, and log.
- Per-case `vectors.txt`, `trace.txt`, `wave.vcd`, `simulation.log`, `result.json`: execution ID, actual reachability cycles, target with judgment, and SHA-256 of observation files.
- `coverage.json`: existing results by configuration, learning, selection, plans for re-execution, reachability, pass/fail, and gaps. Diagnosis of the four factors is also displayed separately.
- `selection.json`: retained existing cases, added cases, targets newly satisfied at each stage, and selection rationale.
- `costs.json`: overall runner, preparation of model and manifest, version acquisition, build, and wall-clock time for all simulations. Simulation CPU time is measured from the child process usage before and after each execution.
- `summary.json` and `junit.xml`: Pass/fail determination for 1 tool version acquisition plus 19 wait configurations. 58 cases for all 3 configurations, 20 cases for 1 configuration. Re-execution after selection also cross-checks that the trace and the judgment-based target from the learning phase, which served as the basis for selection, are reproduced. This is separate from the number of cases for each simulation.

It compares the number of cases, check cycles, CPU time, and wall-clock time for all candidates and for normal execution after selection. The clock count for this material is the number of check cycles for the input sequence actually observed, and does not include clocks outside the measurement interval, such as immediately after startup. The burden of learning, building, and mutation detection is saved separately and is not subtracted from the total time of the runner. We explicitly state that license usage, maximum memory for measurement, and manual analysis cost are unmeasured. The ratio between case counts and the ratio between clock counts do not establish an equivalent reduction in cost.

## 7. Scope and Verification Records

This exercise uses a four-source interrupt circuit with a single PCLK. The factor model is applied separately per interrupt source. Coverage of all inter-source combinations, full APB conformance, arbitrary initial states, CDC, and reduction benefits in a production design are outside its scope. Preserve and check the original catalog and cases for existing scenarios with multiple interrupt sources, waits, errors, and resets.

On 2026-10-29, smoke and nightly tests with wait=0/1/3 using Icarus Verilog, target goals for each method, and six types of erroneous implementations were verified. The 16 new self-tests and the 12 existing APB-plus-interrupt self-tests passed. Self-tests also verify that missing, duplicate, X, and input mismatches, temporal relationships where the antecedent does not hold, misimplementations in normal execution, unmet additional goals, omitted additional cases, and build failures are not treated as passing.

The results for the original cases are as follows. Even if all 44/45 existing goals and 32 focused goals pass, there are deficiencies in two-factor conditions including preconditions and temporal relationships. After selection, additional cases are re-executed to fill these deficiencies and verify passing.

| profile | wait | Two-factor combinations passed by the original cases / 96 | Number of temporal relationship passes for original cases / 48 | Number of added candidates |
| --- | --- | --- | --- | --- |
| smoke | 0 | 92 | 14 | 34 |
| smoke | 1 | 94 | 14 | 34 |
| smoke | 3 | 90 | 20 | 28 |
| nightly | 0 | 96 | 46 | 2 |
| nightly | 1 | 96 | 43 | 5 |
| nightly | 3 | 96 | 40 | 8 |

The following is a record of normal re-execution with seed=17 and the default number of random operations. Both methods pass 96 two-factor goals, 32 priority goals, 48 timing goals, and 44 of the 45 existing goals. The execution count depends on the model and seed; it is not a general reduction rate.

| profile | wait | Number of cases for all candidates → after selection | Clock count for normal execution: all candidates → after selection |
| --- | --- | --- | --- |
| smoke | 0 | 114 → 36 | 1847 → 1124 |
| smoke | 1 | 114 → 36 | 2512 → 1556 |
| smoke | 3 | 114 → 30 | 3823 → 2284 |
| nightly | 0 | 116 → 6 | 15911 → 14874 |
| nightly | 1 | 116 → 9 | 22315 → 20987 |
| nightly | 3 | 116 → 12 | 35230 → 33317 |

In nightly builds, the proportion of retained existing random cases is large, so even if the case count decreases significantly, the clock count reduction is only about 5–7%. This is not a comparison showing a shorter duration than the original APB regression. Detailed execution IDs and source hashes are saved in the manifest of each output.
