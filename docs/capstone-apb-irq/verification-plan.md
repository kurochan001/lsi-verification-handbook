# Completed verification plan for an APB interrupt controller

[日本語](verification-plan.ja.md)

This plan covers [APB and interrupt specification, r1](../../examples/local-apb-irq/README.md) and [Changed requirements for r1 and r2](../../examples/local-spec-change/spec.md). The CAP IDs below provide a mapping for this exercise. The original requirements catalog retains its IDs.

| Requirement | Stimulus and preconditions | Expected result and observation | Example and check |
| --- | --- | --- | --- |
| CAP01 — Reset | Sample synchronous reset while state and IRQ are active | CONFIG and PENDING clear to zero, IRQ deasserts, and normal operation resumes after release | APB comparison on every cycle, `APB_RESET_RESPONSE`, SVA next-state checks, and `cp_reset` |
| CAP02 — Masking and latching | With no clear, trigger each source while masked, then enable it | PENDING=1 while masked and IRQ=1 after enabling | `APB_IRQ_PENDING` and `APB_IRQ_OUTPUT`, cross coverage, and native cover properties |
| CAP03 — Normal updates | For each bit, generate event only, W1C only, and neither | Set, clear, or hold, respectively. W1C takes effect only on successful completion | Independent per-bit model, SVA next-state checks, and TRACE |
| CAP04 — Conflict priority | For each bit, start with PENDING=1 and mask=0 or 1. Apply an event and W1C together. | The bit remains 1 in r1 and becomes 0 in r2. Check state and IRQ after acceptance | `TI-R1` and `TI-R2`, eight goals per wait setting, and diagnostics for stale expected values and SVA |
| CAP05: IRQ | Latch multiple sources, then clear some sources and finally the last one | IRQ is the reduction OR of PENDING bitwise ANDed with the low four CONFIG bits | `APB_IRQ_OUTPUT` and `APB_IRQ_RELEASE`, plus `ap_irq` |
| CAP06 — Responses and side effects | Exercise unmapped accesses, prohibited writes, SETUP, wait states, and completion | Check ready and error against the specification. A rejected access has no bus-induced side effects. Independent event updates continue. | `APB_READY`, `APB_ERROR_RESPONSE`, and `APB_ERROR_SIDE_EFFECT` |
| CAP07 — Read sampling | Schedule reads before and after events and clears | Return the register value before the update at the completion edge | `APB_READ_DATA` and an independent model checked on every cycle |
| CAP08 — Timing | Place an event at offset −1, 0, or +1 from a successful W1C | Compare state and IRQ through the end of the same observation window | Temporal goals by event source and configuration in the cross-coverage example, TRACE, and checked rows |

## Configurations, goals, and completion criteria

- Functional comparison covers 0, 1, and 3 wait states, all four sources, and mask values 0 and 1. Preserve boundary tests, fixed-seed randomized tests, existing error cases, and mutation detection.
- For r1, retain the original 44/45 goals and require 96 pairwise, 32 priority, and 48 temporal goals at each wait setting. The 64 full4 combinations remain diagnostic.
- For the two changed requirements, automatically check eight conflict goals (four event sources × two mask values) in both r1 and r2 at each of the three wait settings. Credit hits only from passing cases in the same configuration.
- For native SVA, check next state and IRQ for both revisions at wait=1. Reconcile seven cover properties with their database and action counts. Verify that disabled checks are detected.
- For line coverage, measure only the register RTL at wait=1 for each revision and save the denominator, hits, and misses. The original smoke runs reached 7/7 counters in each revision. Other metrics, configurations, and the wrapper need separate evidence.
- For closure, reconcile expected results and JUnit, source and plan revisions, comparison counts, mandatory hits, and detection of diagnostic cases. Keep unexecuted cases, missed goals, and open specification issues visible in the decision.

## Impact of the change to r2

Reevaluate CAP04 expected values, CAP03 next state under conflict, the condition that deasserts IRQ in CAP05, and the observed timing window in CAP08. The acceptance edge, mask, reset, and error contracts are unchanged, but the sequences that reach a goal and the expected mutation outcomes can change.

`local-spec-change` reverifies the changed requirements. Extending the full original catalog and cross model to r2 remains an exercise task. A coverage result for r2 requires expectations updated for r2. A run that still uses the r1 expectations cannot establish a pass.
