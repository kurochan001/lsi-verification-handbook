# Reviewing AI-generated verification items, expected results and assertions

[日本語](ai-verification-review.ja.md)

AI can help organize a specification and draft a verification plan. Fluent prose, passing tests, and agreement among several models can still conceal missing requirements or wrong expected results. [Exercise using saved proposals](../../examples/local-ai-review/README.md) checks four flawed proposals with actual simulation and native SVA. It requires no external API calls.

## 1. Define the scope and deliverables

In [Request template](../templates/ai-verification-request.md), specify the revision, sources, exclusions, configurations, and available tools. Ask for a proposal mapping each requirement ID to conditions, expected results, observation points, tests, checkers, coverage goals, and outstanding checks. Ask the model to flag ambiguities as specification questions instead of resolving them by guesswork.

Reading RTL to understand stimulus and connections serves a different purpose from copying its implementation into the expected results. Derive expected results independently from the specification and check them against known vectors, a small truth table, or a model using a different representation.

<a id="2-典型的な4つの問題を確かめる"></a>

## 2. Check four common problems

| Flawed proposal | Why it may appear to pass | What to review and run |
| --- | --- | --- |
| A plan that omits simultaneous conditions | Ordinary set and clear operations are tested | Compare source text with the requirements list, observe set and clear together, and check that the test detects a faulty implementation |
| An SVA property that samples `$past` at the wrong time | The operator is present and the syntax is valid | Show sample and check edges in a diagram or table and verify that correct RTL passes |
| An SVA antecedent that never holds | The violation count stays at zero | Cover the antecedent and completion and check for a violation when a fault is introduced |
| A defect shared by the DUT and reference model | The compared values match | Check each independently using specification-derived expected results or known vectors |

The exercise specifies an interrupt for which an event takes priority over a clear accepted at the same time. For example, `event_accept |=> $past(pending)` examines the pre-event value of pending at the next edge. It cannot verify that the event newly set pending to one. For normal retention of an event, consider `event_accept |=> pending` with the required reset and launch conditions. Other checks may need `$past`. When using it, specify how many cycles back it refers and whether the history is valid after reset.

With `event_accept && !event_accept` as the antecedent, the implication completes without a violation. An event coverage target can be hit by the stimulus while the actual antecedent cover remains at zero. In that case the check never ran. If both the DUT and expected model use incorrect clear priority, their comparison passes. Also compare each against a value derived independently from the specification.

## 3. Review a proposal for acceptance

```mermaid
flowchart TD
  accTitle: Checking and accepting an AI proposal
  accDescr: Compare the proposal with its specification sources and run normal, mutant, and insufficient-observation cases. Have a reviewer assess the evidence and residual risks and record the decision.
  S["Specification revision, requirements, and scope"] --> P["Save the AI proposal"]
  P --> R["Review sources, timing,<br/>and expected results"]
  R --> E["Run correct RTL, mutants,<br/>and disabled-checker cases"]
  E --> J["Record evidence, open items, and decision"]
```

1. Save the original proposal separately from later edits.
2. Have a different reviewer compare the proposal directly with the original specification. Agreement among models alone is insufficient.
3. Check that correct behavior passes and that the designated checker fails on a known incorrect implementation.
4. Verify that an unreached antecedent, disabled checker, missing observation, or early exit cannot pass.
5. Link the rationale for accepting, modifying, or rejecting the proposal and the residual risks to input revisions, run IDs, and evidence.

The exercise's automated verdict evaluates a fixed set of requirements and known negative cases. It cannot guarantee the interpretation or validity of an arbitrary natural-language specification or replace human approval. When using AI, record the model, date, prompt, input identifiers, generated output, and review method. Follow your organization's rules for confidential information.

See also [Overall workflow for AI-assisted verification](spec-to-verification-method.md#12-parallel-work-and-ai-assistance), [From visual inspection to assertions](assertion-based-regression.md), [Worked example of deriving verification items from a specification](spec-to-test-items-walkthrough.md), and [Failure analysis](failure-analysis.md).

See [Glossary](../glossary.md#14-ai-assisted-verification) for correlated errors and the distinctions among not run, executed, and approved. [FAQ](../faq.md#15-ai-assisted-verification) covers requests, acceptance decisions, and when an API is required.
