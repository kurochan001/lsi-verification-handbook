# Verification review checklist template

[日本語](review-checklists.ja.md)

Use these questions when reviewing a testbench, SVA, coverage, or a formal verification environment. Mark each item “checked,” “not applicable” or “finding.” Transfer findings to a [defect record](verification-issue.md). Many questions come from gaps in tests and verdicts found in the repository-wide review on 2026-11-21. See the [review history](../../PROVENANCE.md#repository-review-20261121).

Use the blank fields below. Give a reason for each item marked “not applicable.”

## Review scope

- Verification environment and revision
- DUT and revision
- Review date and reviewer
- Checks actually run, with commands, seeds and output locations

## Testbench

| Review question | Fault that could escape | How to check | Result |
| --- | --- | --- | --- |
| Are there idle cycles when the interface is ready but no request is issued? | A design accepts a request without valid. | Count cycles with ready=1 and valid=0 in the stimulus. |  |
| Does the next request stay asserted while the current operation is in progress? | The design accepts and drops a request while busy, or fails to deassert ready. | Look for a directed case that holds a request while waiting for a response. |  |
| Does stimulus exercise both the exact boundary and one beyond it? | The design accepts a frame one unit longer than the maximum. | Find cases on both sides of each boundary. |  |
| Does one row violate each rejection or error rule in isolation? | Two rules mask each other and the test still passes when either one is removed. | For each rule, construct an input that every other rule would accept. |  |
| Do comparisons use `!==` or `===` to fail on X in a valid output? | A `!=` comparison evaluates to X and skips the failure branch. | Inspect the operators and confirm that a version driving the output to X fails. |  |
| Are expected values independent of the DUT? | The DUT and reference model share an error and compare equal. | Inspect the derivation and look for an independent reference such as a published value or a different calculation. |  |
| Can directed scenarios reach all targets on their own? | A defect escapes whenever a random run misses the relevant case. | Disable random stimulus and verify target reachability. |  |
| Does a timeout have its own failure label? | A mutation hangs the design and its timeout is credited as detection by a checker. | Compare the reported label with the label expected for the mutation. |  |
| Does the verdict parser recognize the actual format of failure lines? | A failure line with extra detail is ignored. | Feed the matching expression a failure line containing the detail. |  |
| Do concurrent runs use distinct output filenames? | One run overwrites evidence from another. | Inspect filenames passed to `$fopen` in the testbench. |  |
| Has each surviving unplanned fault been examined? | Equivalent behavior and gaps in stimulus are counted together. | Read the injection log and the explanation for each survivor. |  |

## SVA

| Review question | Fault that could escape | How to check | Result |
| --- | --- | --- | --- |
| Does every property have a positive case, a violation and a vacuous case? | The antecedent never occurs and the run reports zero violations. | Inspect antecedent cover and the run with an injected violation. |  |
| Does the tool evaluate the syntax it accepts? | The tool accepts the property but never reports its violation. | Use a short trace with a violation and check the time at which it is reported. |  |
| Are `bind` and hierarchical references actually connected in this tool? | A disconnected property passes. | Compare names and counts of assertions present in the model. |  |
| Does behavior during and immediately after reset match the specification? | An overly broad `disable iff` suppresses the check. | Inject a violation that spans reset. |  |

## Coverage

| Review question | Fault that could escape | How to check | Result |
| --- | --- | --- | --- |
| Is each metric reported separately? | Combining functional and code coverage obscures completion of both. | Inspect the denominator breakdown in the report. |  |
| Do only passing runs earn coverage credit? | Targets reached during failed runs receive credit. | Check the treatment of failed runs. |  |
| Is the number of configurations omitted from the count visible? | Coverage appears to reach 100% using only a subset of configurations. | Compare the denominator with the configuration list. |  |
| Are denominator changes recorded? | The rate falls after a target is added and is interpreted as a regression. | Compare plan revisions and the denominator over time. |  |
| Does each exclusion have a reason and an expiry condition? | A target is excluded solely because a bounded run did not reach it. | Look for a proof and a hash identifying the target in the exclusion register. |  |

## Formal verification

| Review question | Fault that could escape | How to check | Result |
| --- | --- | --- | --- |
| Does a counted counterexample violate the base case or a bounded check? | An inductive-step failure from an unreachable state counts as the expected counterexample. | Inspect the log lines used to classify the result. |  |
| Are planned tasks compared against a fixed list? | The run passes despite omitting all tasks for a configuration. | Compare planned tasks in the manifest with JUnit results. |  |
| Do assumptions permit all required behaviors? | Assumptions exclude a required behavior. | Check cover targets under the same assumptions. |  |
| Are auxiliary invariants asserted and proved? | Assuming an invariant hides faulty RTL. | Inspect the `assume` list. Check whether induction fails when the supporting invariant is removed. |  |
| Is the bounded-check depth justified? | A shallow bound misses a deeper fault. | Increase the depth and find where the counterexample appears. |  |
| Is the relationship between reduced and original configurations documented? | A proof on a small configuration is cited as proof for the original configuration. | Compare the documented claim with the configuration actually proved. |  |

## Runner and evidence

| Review question | Fault that could escape | How to check | Result |
| --- | --- | --- | --- |
| Are timeouts and runs that never started excluded from both passes and detections? | A timeout counts as a pass. | Trigger a timeout and inspect the exit code and totals. |  |
| Does the parent verify every child's planned completions and counts as well as its success marker? | A child writes a partial result that the parent accepts. | Inspect the child-result validation conditions. |  |
| Are inputs hashed and changes during execution detected? | A run reports the original hash for input that changed mid-run. | Verify that hashes are checked again at the end. |  |
| Is failure evidence retained when a rerun passes? | A second run hides an intermittent failure. | Inspect how run history is stored. |  |

## Findings

| Finding | Severity | Reproduction procedure | Defect record |
| --- | --- | --- | --- |
|  |  |  |  |
