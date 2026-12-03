# APB interrupt controller sign-off example

[日本語](signoff-example.ja.md)

This worked example applies the [General sign-off template](../templates/signoff-record.md) to the teaching design. See [Verification when the example was added](../../PROVENANCE.md#workflow-capstone-and-composition-20261101) for the actual run records. Human approval for product sign-off is outside this example.

## Scope and accepted evidence

- The teaching design integrates APB and interrupts with four event sources, one clock, synchronous reset, and 0, 1, or 3 wait states.
- Revision r1 gives set priority. Revision r2 in the change exercise gives clear priority. The example README and `spec.md` give the specification sources. [Verification plan](verification-plan.md) lists requirements and configurations.
- Each `manifest.json` records SHA-256 hashes identifying the sources. Retain the actual inputs, comparisons, logs, waveforms, and coverage databases as well.
- Use the individual and integrated run output directories as run IDs. Use the JSON and HTML from `regression_report.py` to match the accepted result to its attempt and account for every attempt.
- Evaluation combines automated runner checks, an independent model, SVA, coverage, diagnostics, and AI-assisted review. Human approval is pending.

| Check | Revision r1 | Revision r2 |
| --- | --- | --- |
| Acceptance, response, state, and IRQ | Passed. Checked all original configurations, boundaries, randomized tests, and mutants.  | Passed. Compared updated expectations with the same saved inputs at all three wait settings.  |
| Functional crosses | Passed. Verified the original mandatory goals and the selection of additional cases based on observed results.  | On hold. The full catalog and cross model still need revision review.  |
| Changed requirements | Passed. Automatically checked eight conflict goals at each of the three wait settings.  | Passed. Checked the same goals under separate IDs and verified detection of stale expectations.  |
| SVA | Passed. Checked next state, IRQ, and seven cover properties at wait=1.  | Passed. Checked the revised truth table and seven cover properties.  |
| Line coverage | At wait=1, the register RTL hit all 7/7 counters with zero misses.  | A separate build and database also recorded 7/7 counters hit with zero misses.  |
| Initial failures and reruns | Matched accepted results to their input SHA-256 hashes. The original failures were retained.  | Used the same policy. The r2 result uses evidence from its own runs. No r1 pass was carried forward.  |
| Decision after automated verification | The defined scope of the teaching plan has been checked. Human approval is pending.  | The changed requirements have been verified. Overall sign-off is on hold.  |
| Human approval | Approver and approval date pending | Approver and approval date pending |

## Outstanding checks and decisions

Line coverage covers only the register RTL at wait=1. The exercise leaves full IRQ wrapper coverage, code coverage at every wait setting, four-state X propagation, CDC/RDC, power, physical timing, and product privilege and safety requirements outside its sign-off scope. For a product, use [Scope](../templates/verification-scope.md) to decide which additional checks are required.

The decision is **Overall r2 sign-off is on hold**. The two changed requirements passed the automated checks. Revision of the complete original catalog and cross model, reassessment of expected results and mutants, and human approval remain open. Keep open items visible in completion reporting until they are resolved.

For this exercise, enter an owner, deadline, and required reruns for each open item. Update the decision when the evidence is available.
