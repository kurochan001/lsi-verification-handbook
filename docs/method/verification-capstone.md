# From specification to the verification closure decision

[日本語](verification-capstone.ja.md)

[APB and interrupt capstone](../capstone-apb-irq/README.md) brings the individual methods together in one development exercise. Resolve ambiguities in the specification, define verification items and acceptance criteria, review failures and unmet targets, and decide what to reverify after a specification change.

| Stage | Tasks and checks | Exercise material |
| --- | --- | --- |
| Read the specification | Establish acceptance timing, priority, reset behavior, and side effects on errors | [Design and open specification questions](../capstone-apb-irq/README.md#1-design-under-test-and-specification-questions) |
| Create the plan | Connect requirements with stimulus, expected results, observations, configurations, and completion criteria | [Completed verification plan](../capstone-apb-irq/verification-plan.md) |
| Run the tests | Read functional comparisons, crosses, mutant detections, SVA results, and line coverage | [Run procedure](../capstone-apb-irq/README.md#2-run-a-fixed-verification-plan) |
| Respond to a change | Compare r1 and r2 on identical inputs and detect stale expected results, SVA, and evidence | [Specification change example](../../examples/local-spec-change/README.md) |
| Decide whether verification is complete | Record accepted results, outstanding checks, residual risks, and human approval | [Completed sign-off record](../capstone-apb-irq/signoff-example.md) |

A completed requirements table, normally terminated tests, and a high coverage percentage each provide different information. Check the corresponding verdicts and revisions together to determine whether verification covers the planned scope. The exercise also includes a decision to defer sign-off when a specification change still requires reverification.

If this is your first verification plan, start with [Deriving test items from a short specification](spec-to-test-items-walkthrough.md). If you have many conditions to combine, see [Selecting cross conditions](cross-test-selection-walkthrough.md).
