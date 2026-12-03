# Migrating a waveform check to an assertion

[日本語](assertion-migration.ja.md)

Use this template with the [procedure for automating manual waveform checks](../method/assertion-based-regression.md). Trace the original pass criteria through the specification to the implemented checker, its detection capability and the regression result. These fields await completion and approval for a specific product.

## Target and original check

- Record ID, revision, owner and reviewer
- Target IP, configuration, operating mode and hierarchy where the checker applies
- Requirement ID, revision and specification source
- Original waveform review procedure, waveform location, reproducing case and defect ID
- Observations previously used to determine pass or fail
- Regression stage, frequency and runtime budget

## Conditions to check automatically

- Target signals, definitions of acceptance and completion, and observation points
- Clock, sampling time and relationship to nonblocking assignment (NBA) updates
- Antecedent that starts checking, consequent, deadline and tolerances
- Behavior during resets, mode changes and interruptions, including history and X/Z handling
- Which conditions the DUT guarantees and which the environment must provide
- Assertion name, source, binding target, enable settings and failure label
- Comparisons assigned to the reference model or scoreboard
- Cover for the antecedent and completion paths, required targets and stimulus

## Control cases and regression

- Passing case and run ID showing that the comparison reached the consequent
- Behavior deliberately broken, fault location, expected assertion and nonzero exit status, and run ID that detected the fault
- Evidence that an unchecked case is identifiable with no antecedent in the stimulus or with collection or the checker disabled
- Observation and drain time before exit, and how to account for completed, canceled or unfinished checks that have started
- Comparison of planned cases, exit status, JUnit, logs, cover and input/source revisions
- Fixed cases and seeds added, and how they will continue to run after the change
- Remaining manual checks or other analyses, with reasons, owners and next actions
- Review record covering the automated scope and migration, and link to the [sign-off record](signoff-record.md)

## Worked example using interrupt logic

This mapping comes from the [runnable SVA example](../../examples/local-sva/README.md). Its scope is the teaching example.

| Original check | Requirement and assertion | Observation and expected result | Evidence of reachability and detection |
| --- | --- | --- | --- |
| Does set take priority when an event and a write-one-to-clear (W1C) coincide? | SVA-SET-WINS / ap_set_wins | Both are accepted at k. The sample at k+1 has PEND=1. | cp_set_wins_seen / cp_set_wins_done, sva-boundaries, detect-rtl-mutation1 |
| Is PEND held when no input operation occurs? | SVA-HOLD / ap_hold | There is no operation at k. PEND has the same value at k+1 and k. | cp_hold_seen / cp_hold_done, detect-checker-fault2 |

See the [requirements catalog](../../examples/local-sva/requirements.json) and the [checker](../../examples/local-sva/irq_checker.sv) for the assertion definitions and mappings. Before signing off the migration, record where each assertion applies, whether it was reached, what it detected, how it will continue to run, and what remains open.
