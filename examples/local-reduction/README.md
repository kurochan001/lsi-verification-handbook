# Comparing regression reduction strategies

[日本語](README.ja.md)

This example compares full regression, regression selected only by targets, and regression retaining important stress tests using actual RTL simulation. It separately shows results with reduced execution volume and cases where bugs are missed despite meeting targets. Uses Python and Icarus Verilog; no commercial license is required.

## 1. Subjects for comparison

For the existing [IRQ circuit](../local-irq-cdc/rtl/irq_pending.sv), define 16 targets consisting of 2 initial states of PEND × 2 IRQ enable states × 4 event/clear operations, plus 3 reset targets. There are 2 requests and a total of 19 mandatory targets.

The smoke candidate pool contains **24 cases**: 16 individual-operation cases, four grouped-operation cases, one reset and recovery case, one long sequence of consecutive events, and two short random sequences. In nightly, the number of short random sequences is increased to 4 seeds, and each sequence is extended from 32 to 128 cycles, making the candidates 26 cases. "All cases" here refers to the entire candidate set, not enumerating all inputs or all histories.

| Method | Selection method |
| --- | --- |
| `full` | Execute all candidates |
| `coverage_only` | Greedily select the case with the highest ratio of still-uncovered mandatory targets to checked cycles. |
| `guarded` | Retain the pre-specified long continuous event test, and select the rest using the same method |

Tie-breaking rules are fixed, preventing wall-clock time fluctuations from influencing selection This is a greedy selection method and does not prove a minimum solution for the number of cases or cost

## 2. Separate Learning and Re-verification

First, execute the normal circuits for all candidates, and record the observations and check cycles after passing the comparison. If there are failures, incompletions, or unmet conditions during learning, do not exclude the failed cases from selection; instead, cause the regression to fail.

Save the selected set to `selection.json`, then **Newly executed** each of the three methods. Do not reuse learning results as verification results. Cross-check the normal operation of each method against the 19 targets, and execute all selected cases even for circuits with injected defects.

```mermaid
flowchart TD
  L["Normal execution of all candidates: Record observations and costs"] --> G["Confirm that all cases pass and the 19 mandatory targets are met"]
  G --> S["Determine the sets for all items, targets only, and stress retention"]
  S --> N["Re-run the three methods on the normal circuit"]
  S --> M["Evaluate four types of mutations using the three methods"]
  N --> C["Compare execution volume, targets, and detection capability"]
  M --> C
```

The coverage target for the normal run is a procedural observation that classifies initial states, permissions, and operations. It is not the value of an SVA or covergroup DB. Reaching long continuous events is also recorded separately, but is not mixed into the basic 19 targets. Cases retained by `guarded` are explicitly specified in `requirements.json`'s `guard_cases`.

## 3. Example where detection output changes

| Mutation | Defects | Items to verify by comparison |
| --- | --- | --- |
| M1 | Prioritize clear over event in clear/event conflict | Detection in all methods |
| M2 | Do not hold events during masking | Detection in all methods |
| M3 | Fails to reset when a value is being held | Detection in all methods |
| M4 | Suppress event holding when consecutive events exceed 8 cycles | Detected with all cases and stress retention; missed by the target-only approach |

M1 through M3 use mutations from existing RTL. M4 is a history-dependent mutation added to the evaluation wrapper; it malfunctions when a clear and an event overlap after a long sequence. M2 can be detected with `IRQ_SET_ONLY` if only an event occurs, or with `IRQ_SET_WINS` if it conflicts with a clear. Other unrelated failures or timeouts are not counted as detection success.

Mutation detection results are not used in the selection score. M4 and the short random sequence demonstrate that meeting the coverage categories alone can miss a defect that depends on a long history. Continuous events in short random sequences are constrained to a maximum of 4 cycles. This is not an experiment to statistically estimate the detection rate for unknown defects.

**The comparison material's CI succeeds when it reproduces the expected difference, including this oversight.** This does not qualify `coverage_only` for use as a product regression. Satisfying the 19 basic targets is separate from inspecting all history and defects.

## 4. Run locally

Prepare Python 3.10 or later and Icarus Verilog's `iverilog` and `vvp`, and execute from the repository root.

```sh
python3 examples/local-reduction/run.py
python3 -m unittest discover -s examples/local-reduction/tests -v
python3 examples/local-reduction/run.py --profile nightly --seed 73
```

Since existing IRQ RTL and process execution processing are used, keep the `examples` set intact. Select a short random sequence in `--seed`. Save all inputs, versions, learning results, and selection reasons, and do not overwrite existing `--out`.

The demo for removing the protection target and the demo for introducing defects into the normal model during learning are as follows. Both are expected to exit with code 1.

```sh
python3 examples/local-reduction/run.py --omit-guard
python3 examples/local-reduction/run.py --demo-bug 1
```

With `--omit-guard`, it fails due to a missing protected target and an M4 miss despite meeting the 19 targets. `--demo-bug` allows selection of 1–4, and if a defect is detected during learning, it does not proceed to selection.

## 5. How to read execution volume and time

The local run on 2026-10-26 (smoke, seed 17) yielded the following results.

| Method | Number of normal cases | Number of check cycles | Mandatory objective | M1〜M3 | M4 |
| --- | --- | --- | --- | --- | --- |
| All items | 24 | 233 | 19/19 | Full detection | Detected |
| Target only | 9 | 42 | 19/19 | Full detection | Undetected |
| Stress retention | 8 | 47 | 19/19 | Full detection | Detected |

The number of check cycles is the total number of checks obtained by comparing each row of the input sequence. Aggregate after normal execution completes. 42 cycles represent a reduction of approximately 82.0% relative to the full count, and 47 cycles represent a reduction of approximately 79.8%, but these are not the time reduction rates including simulator initialization, startup, and build. Stress retention has a higher number of check cycles than the target-only method, even with fewer cases.

`summary.json` separately saves the simulation seconds for normal regression, the cycle count and seconds for mutation evaluation, and the time for learning and build. Since this is a one-off measurement of a small circuit, no general speedup rate is claimed from wall-clock time.

This comparison itself increases execution volume because it performs learning and re-execution of all methods, compared to a single full regression. This example evaluates how well the selected tests work as a regression suite for future changes. In actual operation, update learning and selection when dependencies or verification conditions change, and retain periodic broad regressions.

The example does not justify permanently removing unselected cases or cases that passed during training. Retain the original full candidate set and inputs/checks, and track periodic plans and results even if execution frequency is reduced. See also [Past PASS and test retention concepts](../../docs/method/random-search-management.md#do-not-use-past-pass-results-as-a-reason-for-permanent-exclusion).

## 6. Counts and evidence to retain

Seeds can be selected with `--seed`, and learning-time bug demos with `--demo-bug 1/2/3/4`. The runner's self-test consists of 11 tests.

JUnit is **18 aggregation determinations**. It differs from the number of individual simulations: 1 learning test, 1 selection test, 3 normal regression tests, 12 mutation evaluation tests, and 1 execution volume comparison test. For example, smoke with seed 17 makes 229 runs in total, including 24 training runs and evaluations of three selection strategies on the correct RTL and four mutations. Nightly also has 18 aggregation determinations, but the number of candidates and executions increases.

Save all candidates, input and source hashes, tool version, build results, per-case inputs/logs/results for learning and re-execution, selection reasons, full execution list, comparison results, and JUnit to the output destination (default is `artifacts/reduction-local-timestamp/`). The selected set can be tracked in `selection.json`, all executions in `runs.json`, and aggregation in `summary.json`. Do not output waveforms; record inputs and failure cycles.

If learning fails, record selection and comparison as unexecuted, and do not move unexecuted to passed.

## 7. Run results

On 2026-10-26, the checks covered 11 tests, smoke and nightly runs, a demo that removes a protected target, and a bug demo, using Python 3.14.7 and the Icarus Verilog 14.0 development build. All cases for nightly, seed 17 consist of 26 cases and 685 check cycles; after selection, they are 42/47 cycles, and all three methods achieved 19 targets.

On 2026-10-26, smoke also succeeded in the Icarus Verilog 11.0 environment. With the saved `summary.json`, `manifest.json`, and `selection.json`, for seed 17, 24 candidate cases, 229 simulations, 233/42/47 check cycles, 19 targets per method, and maintenance of M1 through M3 and detection differences of M4 were confirmed.

When applying to products, please also evaluate the time-related aspects, long-duration loads, configurations, and independent check methods omitted here. [Verification reduction procedure](../../docs/method/verification-reduction.md) and [Continuous regression](../../docs/method/continuous-regression.md) are the references.
