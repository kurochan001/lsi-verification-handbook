# Managing constrained-random runs: duplicates, reproducibility and regression tests

[日本語](random-search-management.ja.md)

Running random verification for a long time causes problems such as "repeating the same attempts," "failures found are not reproducible," and "missing the same bugs again after fixes." This document explains the procedure for managing inputs and results obtained through exploration and retaining failures as regression tests to prevent recurrence.

This guide applies the [Constrained-random verification](constrained-random-verification.md) procedure to managing a search. In [Hands-on exercise](random-search-management-walkthrough.md), duplicate input sequences in the FIFO are checked, failure sequences for AXI4-Stream are reduced, and saved inputs are replayed in new builds. The ledger, distributed execution, and retention policies shown here are design examples and do not add automatic deduplication or corpus registration to the repository's integrated runner.

## 1. Separate the roles of exploration, reproduction, and regression testing

| Objective | Main records to retain | How to interpret pass/fail and progress |
| --- | --- | --- |
| Explore new conditions | Generation conditions, actual inputs, reached states and sequences, comparison results, and changes to unmet items | Maintain mandatory goals and detection capability, and investigate search bias and additional effects |
| Reproduce the found failures | Original inputs, versions, configurations, logs, waveforms, initial differences, and all trials | Verify whether rule violations caused by the same cause occur again |
| Prevent recurrence | Stable case IDs, fixed inputs, initialization, expected results, corresponding requirements, and bug IDs | Detect the target violation before the fix, and ensure normal completion with the same input after the fix |

Increasing the search seed and maintaining fixed tests for known bugs are both necessary. Saving only the seed that caused a bug may cause necessary conditions to disappear when the generator or constraints change.

```mermaid
flowchart TD
  accTitle: From random exploration to a regression test that prevents recurrence
  accDescr: Save generation conditions and each trial, and record actual inputs, observations, and comparisons. Preserve, reproduce, and minimize failures, and continue with fixed regression tests and surrounding searches.
  P["Fix generation conditions and plans"] --> A["Issue trial IDs"]
  A --> T["Save actual inputs, observations, and comparisons"]
  T --> J{"Did the target violation occur?"}
  J -- "No" --> N["Analyze novelty and unmet conditions"] --> P
  J -- "Yes" --> F["Preserve and reproduce the original evidence"]
  F --> M["Reduce while maintaining the same violation"]
  M --> C["Add fixed cases to regression"]
  C --> V["Check the behavior before and after the fix and under related conditions"]
  V --> P
```

Build failures, generation failures, and real-time timeouts are not unconditionally grouped into the target violation shown in the figure. Use [Failure analysis](failure-analysis.md) to classify these trials and record them as inconclusive.

<a id="2-何が重複したかを先に定義する"></a>

## 2. Define what constitutes a duplicate

| Unit for comparing duplicates | Example | Treatment |
| --- | --- | --- |
| Numerical value of the seed | Different configurations, both with seed 17 | This alone is insufficient to determine that the search is the same |
| Generation conditions | Same generator, constraints, configuration, length, and seed of all random sources | Used to detect erroneous double submission. Keep intended retries |
| Actual input sequence | With the same configuration, initial conditions, and timing rules, all inputs match | Can be classified as duplicate inputs Do not skip verification of alternative DUT versions |
| Observed behavior | Same state transitions or operation order | Similarity under the defined abstraction. Record discarded information as well |
| Coverage bin set | Reach the same bin with different data and history | Information to investigate the additional effect of the search Identical bin sets establish neither identical inputs nor identical defect-detection capability |
| Failure signature | Same checker ID, instance, and error classification | Provisional group for investigating the cause Verify root cause matches separately. |

For example, even if the FIFO 'full' and 'read' bins are the same, different data order before becoming full or different waits immediately before reset can detect different defects. [UVM randomization example](../../examples/local-uvm-random/README.md) ensures required bins with a fixed 12 operations, so even if subsequent random histories differ, the set of all 24 bins may remain the same.

### Keep condition IDs and trial IDs separate.

The following names are management examples in this document. They are not common API names for existing runners.

| Record template | Basis for creating IDs and stored content. |
| --- | --- |
| `generation_key` | Generator and constraint/weight versions, test configurations and initial conditions, all random sources and seeds, operation counts and search budget, and states used for adaptive selection. |
| `input_key` | Version, configuration, and meaning of initialization and timing of the input format, and the hash of the actual complete input sequence. Also save the SHA-256 of the byte sequence of the original file separately. |
| `verification_key` | Conditions affecting the determination, such as the input and its replay conditions, versions of the DUT, testbench, checker, model, and specification, build tools, external dependencies, and termination conditions. |
| `attempt_id` | A unique ID issued for each actual trial. Link to planned cases, previous trials, start/end, status, and evidence. |

Even if duplicate submissions of the same `generation_key` are prevented, a new `attempt_id` is assigned for reproducing failures or retrying after resource failures. Do not overwrite the initial failure and the successful retry in the same file.

Determine the JSON key order, numeric and string types, expansion of default values, and the version of the input format before computing the hash. The order of operations is preserved. Do not use Python built-in `hash()` as the persistent ledger identifier; use SHA-256 of the normalized content, etc. Distinguish between IDs that can be generated before generating random numbers and IDs that are generated after obtaining actual input.

### Scenarios where execution is required even with the same input

- When the DUT, checker, specification, build conditions, or tools change.
- When reproducing initial failures, comparing before and after fixes, or investigating unstable tests.
- When applying the same input to different configurations or implementations, or when executing mandatory fixed regression tests.

If reusing past results, another mechanism is needed to cross-check against the above decision criteria and input/completion evidence. This document does not use only the input hash for a cache that reuses past passes. [Audit of saved results](../../tools/REPORTING.md) also cross-checks against the current plan and source.

## 3. Reduce duplicates while retaining necessary exploration

### Example: Classify 5 input generations

| Trial | seed | FIFO depth/width | Random interval | Category |
| --- | --- | --- | --- | --- |
| A1 | 17 | 3 / 8 | 16 cycles | Initial generation |
| A2 | 17 | 3 / 8 | 16 cycles | Regeneration under the same conditions as A1. Keep trial records separately |
| B1 | 18 | 3 / 8 | 16 cycles | Conditions with different seeds |
| C1 | 17 | 8 / 8 | 16 cycles | Different configurations even with the same seed |
| D1 | 17 | 3 / 8 | 17 cycles | Different search lengths even with the same seed |

In [Exercise 1](random-search-management-walkthrough.md#1-classify-duplicates-in-fifo-input-generation), existing generators are called, and 5 trials, 2 types of seed values, 4 types of generation conditions, and 4 types of inputs are cross-checked. This is an example of classification and does not make a statistical claim that there are 4 independent random sequences.

### Parallel execution and adaptive search

In distributed execution, another worker can register between the time of checking whether it is unexecuted and registering. At design time, the uniqueness constraint of generation conditions and job acquisition are handled as transactions, leaving states for in-progress, completed, failed, and interrupted. For re-acquisition when a worker stops, assign a new trial ID so that results from old workers returning late do not overwrite new results.

Associate each seed with a logical job ID fixed in the plan. A worker number or submission time alone cannot identify a search. Even when using a method derived from a master seed, map the target tool's seed range, check for collisions, and save the final value passed. Assign work so that changing the number of workers leaves each job's inputs reproducible. Assigning different seeds does not guarantee statistical independence of the sequences.

When changing stimuli based on unmet conditions, save not only the seed but also the coverage at the selection time, the generator state, weights, tie-breaking methods, and the next selected operation. In methods where selection changes based on the completion order of parallel jobs, that order and checkpoints are also reproduction conditions. The selection history of [Feedback examples](../../examples/local-coverage-feedback/README.md) is also useful.

### Criteria for selecting which tests to keep

1. Keep fixed the mandatory configurations and requirements, boundary and timing relationships, and known bug reproduction cases.
2. Classify the same inputs and bin sets, and also compare states, order, load, error recovery, and execution cost.
3. When reducing similar tests, reconfirm the target to retain and the detection capability for known bugs and mutations.
4. Retain the search space for new seeds and broad periodic regression. If there are uncovered items or missed detections, review the selection.

"Zero new bins" serves as a trigger to review the stimulus and model. Do not use as a reason to prohibit legal inputs or exclude failure cases. In [Reducing the verification workload](verification-reduction.md), confirm the conditions for maintaining the target and detection capability.

<a id="過去のpassを恒久除外の理由にしない"></a>

### Do not use past PASS results as a reason for permanent exclusion.

**Regression tests are not deleted or permanently excluded solely because they have passed once.** PASS is the result at that point in time for the DUT, configuration, inputs, checkers, tools, and termination conditions. To verify that previous behavior is not broken by subsequent changes, passed cases are maintained as executable assets. Tests for normal-case boundaries, races, and recovery are also subject to the same rules as regression tests for preventing the recurrence of known bugs.

| Items to be changed | Operational conditions |
| --- | --- |
| Execution targets for this short regression run | Select based on impact of changes and budget. Retain the original cases, inputs, and checks; record the selection rationale and cases not executed this time. |
| Execution frequency. | Move long tests to nighttime, weekly, or rotating schedules. Track the next scheduled run, most recent execution, and maximum permitted gap. Check actual start and completion |
| Temporarily isolate unstable tests. | Record the reason, owner, deadline, unblocking conditions, and alternative checks. During isolation, retain the unresolved and unchecked scope; do not move to pass. |
| Integration and retirement of cases | Review the retirement of specification requirements and the integration into alternative cases that maintain the same checks. Retain the original ID, target requirement, alternative ID, detection capability, reason for change, and the version and person responsible for the decision. |

If a case not selected in a short regression is no longer executed in any subsequent plan, it is effectively permanently excluded. Do not assume safety simply because a file remains in version control; verify the list of targets for periodic execution, deadlines, and actual results. Results from rotating subsets run on different commits cannot establish that the entire final revision passed. During sign-off, matching is performed with the target version and mandatory plans fixed.

For example, even after `AXIS-DATA-001` passes in normal RTL, the same corruption may recur due to changes in the data path. Keep the case after a pass. Following changes or at its planned regression interval, apply the fixed inputs to the current revision and check comparison and completion again. This is an operational example using [Exercise with saved inputs](random-search-management-walkthrough.md#2-save-the-axi4-stream-failure-and-replay-it-as-a-fixed-input), not the result of implementing automated CI registration and frequency management.

Retention periods can be set for large volumes of search inputs and waveforms. Retain the inputs, initialization, replay rules, and judgment processing for mandatory regression, along with the mapping to original requirements, defects, and versions, in a form that allows continuous re-execution. Even when past results are audited and reused, report them separately from cases newly executed this time.

<a id="4-再現性を3段階で確認する"></a>

## 4. Verify reproducibility in three stages

| Stage | What it checks | Precautions |
| --- | --- | --- |
| Regenerate with the same seed | Check whether the actual input and failure match in the original version, configuration, and tool | Even with the same seed, results are not guaranteed to match if the generation order, constraints, or libraries change |
| Replay the saved input | Check whether the target violation occurs with the same conditions and input without passing through the generator | Input timing, environment response, initialization, and observation conditions are also required |
| Replay the reduced input | Does the reduced input still expose a violation with the same cause and pass on the correct RTL? | Do not assume identical causality based solely on identical labels |

Identify random number sources individually, including SV, Python, C++, ISS, memory responses, IRQs, resets, etc. Record executable files, launch arguments, tools, solvers, UVM/VIP, file read order, object types and hierarchy names, and parallelism. Python's [Notes on reproducibility](https://docs.python.org/3.13/library/random.html#notes-on-reproducibility) explains that identical sequences across versions are not guaranteed for every generation API. Since UVM also uses [Seeding based on type names and hierarchy names](https://github.com/accellera-official/uvm-core/blob/main/src/base/uvm_object.svh), include testbench changes in the reproducibility conditions.

### Information easily lost when saving inputs

The record of accepted transactions alone may be insufficient to reproduce a hold violation during a wait or a timeout. Retain clock, reset, IRQ, ready, the time a request is presented, unaccepted requests, environment responses, byte valid, packet end, etc. Do not use a hash that uniformly removes wait cycles and resets to determine "identical actual inputs." In tests requiring four values, preserve X/Z and do not round to 0.

Distinguish between cycle-accurate replay and replay of high-level operations that follow handshaking. Pushing an old-time response directly into a DUT whose acceptance time changes with a fix may create a different protocol violation. Specify replay granularity and dependencies. In either form of replay, enable the checker for the original requirement.

| Storage unit | Minimum content to retain |
| --- | --- |
| Plan | Plan ID, requirements and configurations, generation conditions, all seeds, planned cases, lengths, and upper limits |
| Execution environment | Source commits and uncommitted diffs, build tools, external dependencies, their identities, and hashes |
| Inputs and observations | Original generation sequence, external inputs and timestamps, acceptance, completion, cancellation, and incompletion, input format version and hash |
| Failures | First discrepancy, requirements, checker instances, logs and waveforms, termination state, all trial IDs |
| Derived cases | Original case ID, reduction/transformation method, parent-child input hashes, replay results, bug IDs |

The hash list alone cannot restore inputs or sources. Also verify that the original content and external dependencies are preserved and can be read and replayed from a different working directory or process. When saving the internal state of the random number generator, also record the format and a compatible environment.

<a id="5-失敗ケースを固定の回帰テストへ残す"></a>

## 5. Retain failed cases in fixed regression tests

The set of saved failed inputs is called **Reproduction case collection (corpus)** here. Keep the ledger of all trials during the search separate from the list of fixed regression tests executed each time.

1. **Preserve the original evidence**: Save the original failure, input, and version, and associate them with the defect ID.
2. **Classification and reproduction**: Investigate whether the cause lies in the specification, expected value, DUT, checker, or environment, and reproduce under the same conditions.
3. **Reduction**: Re-execute each time operations, data, waits, or concurrent actions are removed. Maintain the same target violation; do not adopt build failures or different violations.
4. **Fix the reproduction case**: Record initialization, configuration, input, expected result, termination condition, requirements, and defect IDs in the fixed case. Do not use a structure that randomly draws the required conditions again.
5. **Before and after the fix**: Detect target violations in the flawed version, and confirm that the same input succeeds through comparison and completion in the fixed version.
6. **Register for regression**. Give the runner a stable case ID and link it to the planned CI case ID, JUnit result, and checks for missing executions. Confirm not only that it was registered, but also that it was actually started.
7. **Explore related conditions**. Also run the original long history, related configurations, variations in contention, reset and waits, and new seeds.

A regular regression test expects **Corrected normal completion**. Limit the judgment of 'passed because a known bug was reproduced upon failure' to separate negative tests such as confirming detection of intended mutations.

In [Exercise 2](random-search-management-walkthrough.md#2-save-the-axi4-stream-failure-and-replay-it-as-a-fixed-input), save the input minimized from 25 operations. Apply it to fresh builds of the original RTL and the data-inversion mutant. This is instructional material using intended mutations, not a track record of discovering and fixing unknown hardware defects. Distinguish minimality via single-operation deletion from the shortest sequence among all candidates.

### Example entry for fixed cases

| Item | AXI4-Stream example |
| --- | --- |
| Case ID and target | `AXIS-DATA-001`, depth 2, data width 32, TKEEP width 4 |
| Requirement and verdict | Output data of accepted valid bytes in order. Compare with `AXIS_DATA` |
| Original discovery | Refer to the evidence of the original version, seed 17, and 25 operations, and the hash of the original input |
| Fixed inputs | Saved `beat(data=0, keep=1, last=0)`. Include the initial reset and the final drain in the replay rules |
| Pre-fix / normal RTL | Data inversion mutation 3: target violation; original normal RTL: comparison and completion success |
| Termination condition for each run | Required comparison and count match, no unmatched items, no missing planned cases |
| Surrounding regression | Other valid bytes, TLAST, continuous beats, backpressure, mid-transfer reset, different depths |

This table is an example for instructional use. In actual operation, fill in [Issue report](../templates/verification-issue.md) with the actual requirement ID, cause, fix commit, execution ID, and evidence storage location. If the cause is an incorrect expected value, correct the basis from the specification and do not modify the RTL to force it to pass.

<a id="6-集計とケース集を維持する"></a>

## 6. Maintain aggregation and case collections

| Metric | Content to be recorded separately |
| --- | --- |
| Execution volume | Planned requirement count, unique generation condition count, number of trials, number of retries, unexecuted, failed, undeterminable |
| Input duplication | Number of matching inputs with the same format, configuration, and playback conditions. Intended re-executions for mandatory regression are displayed separately. |
| Additional effects of the search. | New targets per configuration and model version, and diversity of states, sequences, and loads. Used abstractions are also recorded. |
| Defects | Distinguish between the number of failed attempts, the number of provisional signature groups, and the number of defects whose causes have been confirmed. |
| Regression | Count candidates for fixed regression, cases verified before and after the fix, cases registered in CI, and cases actually run |
| Cost | Checked operations and cycles, CPU time, wall-clock time, resource wait, saved amount, and burden for reproduction and analysis |

Saving only failure cases makes it impossible to understand the distribution of successes or the bias of the search. Retain metadata and reachability/comparison results for all trials, and establish retention policies for large waveforms, etc. Ensure that the environment required for inputs and reproduction of unresolved failures and regression cases is not lost due to expiration.

When the case collection grows, review and organize the mappings among requirements, causes, configurations, and timing relationships. Do not delete cases based solely on past PASS results, identical error messages, or bin sets. Distinguish [Conditions for changing execution frequency and for integration and elimination](#do-not-use-past-pass-results-as-a-reason-for-permanent-exclusion) and track the scheduled run, most recent execution, and time since each case last ran. Investigate unstable tests with an assigned owner and deadline, and do not hide the initial failure even if a retry succeeds.

For completion determination, in addition to exhausting the exploration budget, align mandatory requirements, configurations, comparisons, reachability, regressions of known bugs, and unresolved items. Link the exploration ledger and adoption results to [Continuous regression](continuous-regression.md) and [Sign-off record](../templates/signoff-record.md).
