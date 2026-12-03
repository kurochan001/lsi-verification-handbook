# Reviewing saved AI-generated verification proposals

[日本語](README.ja.md)

Run the design to check for missing requirements, incorrect `$past`, vacuous passes, and correlated errors in the DUT and reference model. `proposals.json` is a sample proposal created for instructional materials for this repository and does not represent actual outputs or evaluation results of a specific model. No external AI API or API key is required.

```sh
python3 examples/local-ai-review/run.py --out artifacts/ai-review
python3 examples/local-ai-review/run.py --profile nightly --out artifacts/ai-review-nightly
```

Uses Python 3.10 or later, POSIX, Verilator 5.052, a C++20 compiler, and make. UVM is not required. Reuse the testbench and independent Python specification model from [Failure analysis example](../local-failure-triage/README.md), together with the interrupt example’s RTL. With one build, rejection of four bad proposals, one normal run of the corrected version, detection of three mutations, and one detection by SVA alone, JUnit has 10 verdicts.

| Proposal | Issues demonstrated by execution and review |
| --- | --- |
| `missing-condition` | Omitting simultaneous events and clear allows both normal RTL and erroneous RTL with clear priority to pass. Record missing requests, an unhit collision target, and surviving mutants. |
| `wrong-past` | Reject normal RTL with incorrect history references and record `SVA_PAST` violations. |
| `vacuous-assertion` | When the antecedent is `event && !event`, erroneous RTL that stops the comparator passes. Record both the zero antecedent cover count and the mismatch with the independently derived specification value. |
| `correlated-model` | Setting both the DUT and reference model to clear priority and stopping SVA allows it to pass. Record mismatches with both independent specification values. |

In the corrected version, include simultaneous conditions, hold during masking, and resets during pending as mandatory inputs, and enable comparison with specification values and correct SVA. Normal execution must reach all five native covers, and the three mutations—clear priority, missing events during masking, and reset omission—must fail with the specified checker. If the comparator stops execution first, the test cannot show whether the SVA detects the defect. Run the clear-priority circuit with the comparator disabled and check that the correct SVA reports `SVA_EVENT`. This SVA checks only that an event is latched as pending. The comparator checks omissions such as a missing reset. Nightly increases the random input from 32 lines to 256 lines.

Save to `review-decisions.json` the execution of proposals, detected issues, a list of expected issues, pass/fail decisions, and their rationale. Retain raw logs, waveforms, inputs, commands, native `coverage.dat`, hashes, and JUnit. Exit code 0 for the faulty proposal records the defect that the exercise's check missed. Do not mix them into the pass evidence or reachability rate of normal RTL.

There are seven self-tests that do not use a simulator for the rules (`review`) that determine acceptance or rejection and the ledger of saved proposals. It verifies that the rules operate one by one based solely on their own evidence, that failed executions or problematic executions are not treated as passing, that the ledger matches the list of runners, and that success does not occur due to an invalid time limit or missing tools. The review on 2026-11-21 revealed that this example lacked self-tests, so they were added.

```sh
python3 -m unittest discover -s examples/local-ai-review/tests
```

The automated check verifies that the known problems in the fixed exercise are reproduced and detected. It is not a general AI review or human approval for any proposal. Use [Reviewing AI-generated proposals](../../docs/method/ai-verification-review.md) and [Recording requests and acceptance decisions](../../docs/templates/ai-verification-request.md) to replace conditions for the actual target.
