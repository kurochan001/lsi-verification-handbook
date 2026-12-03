# UVM migration plan and verification record

[日本語](uvm-migration-plan.ja.md)

Use this template with the [guide to migrating an existing environment](../method/uvm-migration-guide.md). Copy it for each IP and environment. The blank fields await a plan, results and approval. Use the comparison tool's own input format when running it.

The [passive migration example using saved input](../../examples/local-uvm-migration/README.md) compares observations, goals and detection capability from two simulations. Record whether the environments run side by side in one simulation or are compared across separate runs.

The same example provides an [active replay mode](../../examples/local-uvm-migration/README.md#active-replay-and-ral) that hands signal driving to a sequence and driver and adds RAL checks. See the [GAIN example](../../examples/local-uvm-coordination/README.md) for multi-agent coordination. Record which legacy requirements and configurations you have actually migrated in your environment.

## 1. Purpose, scope and baseline

- Purpose of the migration, operational improvements sought, scope of this migration and assets to retain
- Revisions and hashes of the specification, RTL, legacy environment and requirements register
- Simulators, UVM libraries, VIP, compilation settings and versions for both environments
- Required configurations, modes and instances, and clock, reset and power conditions
- Reuse or porting of the reference model, language boundaries and state synchronization
- Owners and deadlines for authoring, review, execution and the changeover decision

## 2. Mapping requirements and verification assets

| Requirement and legacy target IDs | Legacy case, stimulus, observations and checks | New sequence, monitor, scoreboard and SVA | New target ID and why its meaning is preserved | Unported assets, semantic differences and actions |
| --- | --- | --- | --- | --- |
| To complete | To complete | Unimplemented | Unevaluated | Unchecked |

- Differences between old and new mandatory sets, and gaps by configuration and instance
- Preservation of individual, boundary, error, higher-order cross, temporal and stress cases
- Correspondence of bin conditions, sample points and required hit counts
- Differences in four-state handling, type, signedness, width, comparison masks and allowed latency
- RAL access, prediction and comparison, and where to retain raw operations

## 3. Stages and ownership of signal driving

| Stage | Bus and data driver | Driver for clocks, reset and external responses | Observation, checking and retained legacy assets | Evidence and criteria for advancing |
| --- | --- | --- | --- | --- |
| M0. Save the baseline | To complete | To complete | To complete | Unevaluated |
| M1. Passive observation | To complete | To complete | To complete | Unevaluated |
| M2. Run checks side by side | To complete | To complete | To complete | Unevaluated |
| M3. Replace stimulus generation | To complete | To complete | To complete | Unevaluated |
| M4. Add RAL, coverage and related functions | To complete | To complete | To complete | Unevaluated |
| M5. Run regressions and switch over | To complete | To complete | To complete | Unevaluated |

Assign one driver to each signal. Check component construction and connections for passive operation, stopping legacy tasks, and switching ownership during reset.

## 4. Comparison contract and run results

- Comparison granularity (signal and cycle, transaction, or requirement and scenario)
- Input capture and replay, simultaneous events, stalls and external responses, and reproducible reset conditions
- Case and operation IDs, clock domains and reset intervals, acceptance and observations before and after state updates
- Allowed differences in ordering, latency and idle cycles, their justification in the specification, and what is excluded from comparison
- Source and independence of expected values, and models or checkers shared by both environments
- Counts and IDs of accepted, completed, canceled and compared items, outstanding responses or comparisons, and exit criteria

| Case, configuration and comparison contract ID | Legacy run ID, inputs and observations | New run ID, inputs and observations | Differences, verdict and evidence | Gaps, causes and assigned owner |
| --- | --- | --- | --- | --- |
| To complete | Not run | Not run | Unevaluated | Unchecked |

Identical seeds alone do not establish that the stimuli match. Include missing or duplicate observations, zero comparisons and unexpected timing shifts among the differences.

## 5. Detection capability and regression

| Known defect or intentional violation | Related requirement and legacy detection case | New detection case and expected label | Run, verdict and evidence | Action for undetected or unexecuted cases |
| --- | --- | --- | --- | --- |
| To complete | To complete | Unimplemented | Unevaluated | Unchecked |

- Detection of disabled checkers, missing observations, incorrect expected values and premature termination
- Criteria that distinguish compilation or execution failures from the expected violation
- Required change-triggered, nightly and pre-changeover cases, with runtime, build, resource and analysis costs
- Runner exit status, UVM reports, SVA, counts, outstanding items and coverage

## 6. Changeover decision and retention of legacy assets

- Missing mandatory requirements, configurations and goals, unexecuted or failed cases, inconclusive results and specification issues
- Legacy cases, four-state checks and separate analyses to retain, with owners and triggers
- Completed migration scope, exceptions and residual risks, decision owner and date
- Where legacy revisions, reproducible inputs and tool details are retained, and when to roll back or reevaluate
- Link to the [sign-off record](signoff-record.md)
