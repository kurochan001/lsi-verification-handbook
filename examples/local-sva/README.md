# Running SVA assertions and cover properties

[日本語](README.ja.md)

This example connects concurrent assertions to the existing [Interrupt circuit](../local-irq-cdc/rtl/irq_pending.sv) and runs them with Verilator. Check `assert property` violations separately from `cover property` hits, and cross-check the logs against the native `coverage.dat`. No commercial license is required.

## Used as an example of shifting manual verification to automated judgment

Six assertions tied to requirements check the waveform on every run. They check, among other things, that set wins over a simultaneous clear, that idle state holds, and that reset clears the state. Refer to [Procedure](../../docs/method/assertion-based-regression.md) for the migration procedure, and [Record template](../../docs/templates/assertion-migration.md) for the mapping from the original manual conditions.

| Items to verify | Operations and expected results of this example |
| --- | --- |
| Automate pass/fail judgment of normal input sequences without manual inspection | Complete all comparisons and planned cycles in a normal run and reach all 12 goals. |
| Automatically fail regression upon malfunction | `--demo-bug 1` detects `IRQ_SET_WINS` in the normal case, and the runner also exits with code 1 |
| Prevent passing even when the checker is removed | `--checker-off` identifies detection and coverage shortfalls, and the runner exits with code 1 |
| Do not mark insufficient stimulus as checked | Identify targets not hit in a diagnostic sequence where the antecedent never occurs, and exclude them from normal-case coverage |

Waveforms, inputs, and failure labels are saved at violations, enabling automatic pass/fail determination for normal runs and waveform-based investigation of issues. The following sections explain sampling, the final observation clock, native coverage, and termination criteria.

## 1. Requests and properties

[Worked interrupt controller example](../../docs/method/spec-to-test-items-walkthrough.md) explains the procedure for proceeding from a specification paragraph to ambiguity checks, requirement extraction, condition expansion, and creation of a verification item table. It also shows the mapping between the created item table and the scope covered by the six assertions and twelve coverage points in this example.

The example uses a synchronous circuit that latches events, clears them on W1C writes, and asserts an interrupt when enabled. Events and clears on the same edge prioritize events. Enable does not affect updates to the held state.

| Requirement | Assertion | Mandatory coverage |
| --- | --- | --- |
| Set with simultaneous events and clear | `ap_set_wins` | `cp_set_wins_seen` / `done` |
| Set with events only | `ap_set_only` | `cp_set_only_seen` / `done` |
| Clear alone deasserts the pending bit | `ap_clear_only` | `cp_clear_only_seen` / `done` |
| Hold if no operation | `ap_hold` | `cp_hold_seen` / `done` |
| Reset with synchronous reset while holding | `ap_reset` | `cp_reset_pending_seen`, `cp_reset_done` |
| Output the logical AND of the hold state and enable | `ap_irq` | `cp_masked_pending`, `cp_unmasked_pending` |

Map 6 requirements, 6 assertions, and 12 coverage goals using `requirements.json`. Observe antecedent reachability and the result at the next sample separately. Verify IRQs within the same sample, covering hold states during masking and enabling.

## 2. Handling of Sampling and Termination

Use `|=>` for state updates. Sample the input at edge k, and verify the updated PEND in the non-blocking assignment (NBA) at k in the sample at k+1. The coverage completion condition combines `$past` with the current sample after verifying the validity of the history. The notation used is limited to the portion verified with [Verilator assertion support](https://verilator.org/guide/latest/languages.html#assertions).

```mermaid
sequenceDiagram
  participant T as Input sequence
  participant D as Interrupt circuit
  participant C as SVA checker
  T->>D: Set event clear before edge k
  D->>C: Sample input and pre-update state at k
  Note over D: Update state in NBA at k
  D->>C: Sample update result at k+1
  Note over C: Check assert consequent and count completion cover
```

Reset aborts active attempts of the state-update assertions through `disable iff`. The reset check itself remains enabled during reset. It checks PEND at the sample immediately following the edge that sampled reset asserted. State updates aborted by reset after start are not counted toward normal completion cover.

Place a one-clock observation period at the end of each input sequence. The last sample does not start a new one-cycle consequent, but verifies consequents started up to that point. `launch` suppresses only new antecedent attempts, leaving the checker active through the final consequent. The runner also requires the scheduled check count and completion records.

This example uses two-state simulation. This is not a result of confirming correspondence for X/Z, glitches between samples, physical timing, or all SVA syntax. Four-value checks are handled separately from [IRQ example X injection](../local-irq-cdc/README.md), etc. Do not perform formal proofs.

## 3. Also verify that the checker works.

| Case | Objective and verdict |
| --- | --- |
| Normal boundary and random sequence | No violations in all assertions, and 12 covers achieved with only normal cases |
| Three types of mutations in the RTL | `ap_set_wins`, `ap_set_only`, and `ap_reset` detect clear winning over set, enable incorrectly suppressing event retention, and a missing reset, respectively |
| Three violations in the checker input | Deliberately corrupt only the observed values to exercise the failure paths for `ap_clear_only`, `ap_hold`, and `ap_irq` |
| Diagnosis sequences without antecedents | Generate neither an event nor a clear, and verify that all cover counts except hold are zero |

Distinguish checker input violations from circuit defects. Across the six detection cases, check every assertion's failure label and verify that the process exits with a nonzero status. Irrelevant errors or timeouts do not constitute detection success.

In the diagnostic stream with no antecedent hits, there are no assertion failures, but neither the set and clear antecedents nor their corresponding outcomes have been exercised. The success of this diagnosis means that "insufficient stimulus was identified" and is not used to achieve coverage of normal functionality. Do not mix observations of mutations or checker self-checks into the normal aggregation.

## 4. Cross-check native coverage

Specify `--assert --coverage-user --trace` at build time. The C++ harness converts the flag set by the SVA failure action to exit code 1, and saves the waveform and coverage at exit. This is not an example of calling mere procedural expected-value comparisons SVA.

From `coverage.dat`, cross-check the following.

- All 12 user counters exist, with no duplicates or unexpected labels.
- The destination is `TOP.sva_tb.checker_inst`, and the checker source also matches.
- The log count by the action of `cover property` matches the native counter value.
- The 12 required targets are achieved from the functionally completed test cases.

Missing counters are treated as measurement anomalies; if a counter exists but is 0, it is treated as uncovered. Simply outputting `coverage.dat` does not constitute passing. This is not a configuration that uses the ratio of all database rows or the number of assertion passes as coverage. [Verilator coverage settings](https://verilator.org/guide/latest/exe_verilator.html) is the reference.

## 5. Run locally

Prepare Python 3.10 or later, Verilator, a compiler supporting C++20, and make, and execute from the repository root. The runner's 12 self-tests can be executed without using an EDA tool.

```sh
python3 examples/local-sva/run.py
python3 -m unittest discover -s examples/local-sva/tests -v
python3 examples/local-sva/run.py --profile nightly --seed 73
```

Smoke reports **10 JUnit cases**: two positive cases (one boundary case and one random seed of 200 cycles), six checker-sensitivity cases, one diagnostic for insufficient stimulus, and one check of the required cover goals. The nightly profile expands random testing to 3 seeds with 2,000 cycles each, giving **12 JUnit cases**. The random cycle count excludes the initial reset and the final observation clock.

Inputs can be selected with `--seed` and `--cycles`. Save all inputs, source hashes, and tool versions for strict reproducibility. `--out` does not overwrite existing directories. Because it depends on existing IRQ RTL and process execution handling, please retain the `examples` set.

The following are demos: injecting faults into the normal model, and disabling the checker to cause failures.

```sh
# 1: clear wins, 2: a mask incorrectly prevents the event from being latched, 3: missing reset
python3 examples/local-sva/run.py --demo-bug 1
# Disable assert and cover. The regression fails because a fault was not detected and a target was not reached
python3 examples/local-sva/run.py --checker-off
```

Both are expected to exit with code 1. With `--checker-off` the tool's counters remain present, but record zero observations, and the checker misses the intended violations. Judgment is made by combining the failure label, expected count, required coverage, and native evidence.

The requirement catalog is cross-checked against the fixed mapping of 6 assertions and 12 covers in this material. Typos, duplicates, or omissions in assertion names, and confusion between another assertion's coverage, are treated as errors before execution. When extending the material, revise the requirements, fixed mapping table, checker, and sensitivity verification cases together.

## 6. Evidence to retain

Save to the output destination (default is `artifacts/sva-local-timestamp/`): all inputs and planned cases, source hash, tool version, build settings and logs, per-case logs, VCD, native coverage, matching results, requirement judgments, aggregation, and JUnit.

## 7. Run results

On 2026-10-26, with Python 3.14.7 and Verilator 5.052, the runner confirmed 11 tests and smoke/nightly. Achieved 6 requirements and 12 goals, and detected all 6 types of intended violations. In diagnoses without antecedents, only hold coverage 2 was non-zero. `--checker-off` and the three types of `--demo-bug` all confirmed exit code 1.

On the same day, smoke was also executed in the Verilator 5.006 environment, and the saved evidence confirmed completion of 6 requirements, 12/12 coverage, 6 sensitivity verifications, 1 diagnosis, and 9 planned cases.

The native DB for 5.006 shows `page=v_user/irq_checker` as the user counter, and for 5.052, `t=user` items are also included. In both actual formats, we verified matching of labels, sources, hierarchies, and log counts. nightly ran seeds 17 through 19, each for 2,000 cycles.

In the overall review on 2026-10-27, we reproduced the issue where regression succeeded even when `assertion` in the requirement catalog was changed to an unimplemented name, and added matching with the fixed correspondence table. Twelve runner tests verified rejection of misspellings, duplicates, swapped cover assignments, and omissions. An actual SVA regression then passed with the correct catalog.

For general descriptions and operational notes, refer to [SVA-based verification in the procedure manual](../../docs/method/sva-verification.md).
