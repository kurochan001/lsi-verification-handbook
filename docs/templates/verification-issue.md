# Recording a defect found during verification

[日本語](verification-issue.ja.md)

Status (select one) — awaiting analysis, reproduced, suspected cause identified, cause confirmed, fixed, or regression verified.

| Field | Entry |
| --- | --- |
| ID, title and owner |  |
| Specification revision, source and requirement ID |  |
| Expected and observed behavior |  |
| DUT, test, reference model and checker revisions |  |
| Top module, parameters, defines and seed |  |
| Tool and library versions |  |
| Reproduction command, input location and input hash |  |
| Time and label of first failure, log and waveform |  |
| Build or launch failures, timeouts or premature termination |  |
| Suspected causes and observations that support or refute each one |  |
| Confidence in the diagnosis and further investigation needed |  |
| Affected configurations, features and existing evidence |  |
| Fix and supporting specification text |  |
| Run IDs before and after the fix, using identical input |  |
| Test to prevent recurrence and related regression tests |  |
| Open items, residual risk and reviewer |  |

Keep the original failure evidence alongside the results after the fix. Record environment failures separately from DUT defect detections. Keep the issue under investigation while its cause is unknown. See the [failure analysis procedure](../method/failure-analysis.md) and the [exercise that generates a completed issue record](../../examples/local-failure-triage/README.md).
