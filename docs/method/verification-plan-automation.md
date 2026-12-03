# Automatically matching verification plan items to execution evidence

[日本語](verification-plan-automation.ja.md)

This procedure connects the mappings made in [Worked example: deriving verification items from a specification](spec-to-test-items-walkthrough.md) to actual run results. Use it to distinguish current verification completion from merely creating an item, ending a test, or passing an older revision.

The repository includes [Interrupt example](../../examples/local-plan-traceability/README.md) and [`tools/verification_plan.py`](../../tools/verification_plan.py), which needs only the standard library. The tool runs in this repository independently of the matching kit from the case study.

## 1. Assign automated checks and human reviews

| Target | Automated checks | Human review |
| --- | --- | --- |
| Sources and requirements | Source file and anchor exist, source revision matches, and requirement IDs are unique | Interpretation of the original text, completeness of requirement extraction, and resolution of specification questions |
| Verification items | Unmapped requirements, unknown IDs, and mappings between configurations and tests | Stimulus, expected results, observation time, selected conditions, and residual risk |
| Run results | Missing or duplicate planned tests, pass/fail status, completion, and a positive number of comparisons | Whether the comparison checks the requirement and how the normalization adapter interprets the source |
| Verification targets | Counts for mandatory checkers and goals, and shortfalls by configuration | Detection capability of checkers and goals, and the conditions under which they are measured |
| Evidence revision | Hashes of the plan, specification, RTL, verification environment, and source logs | Decision to accept evidence and documentation of reviews, approvals, and exceptions |

An ID and a counter alone do not make a sound verification item. Review the mappings and adapters for correctness, then use automated checks to eliminate mechanically detectable inconsistencies.

## 2. Plan format

See [Plan JSON](../../examples/local-plan-traceability/plan.json) for the actual format. `schema_version` is 1.

- `id` identifies the plan.
- `sources` lists files that affect the validity of the results, such as specifications, RTL, checkers, and adapters. Paths are relative to `--root`. References outside that root are rejected.
- `requirements` associates each requirement ID with its `source` and `anchor`.
- `tests` identifies each execution unit and its target `configuration`.
- `items` records the item ID, requirement, tests, configurations, mandatory checkers and goals, and required hit counts in `min_hits`.

A source anchor check looks for an identifying string in the text. It does not analyze the meaning of the entire specification. Record the source revision and identifier so references do not depend on an arbitrary line number alone.

Assign at least one item to each requirement, and an execution unit, verdict, and goal to each item. If an item must pass in multiple configurations, enumerate them and assign a test to each one.

## 3. Normalize results from an existing environment

```mermaid
flowchart TD
  accTitle: Roles of the plan, existing environment, and normalization adapter
  accDescr: Use the reviewed plan and the original logs, databases, and verdicts from the existing environment. The adapter converts these into per-configuration results. A general-purpose tool then checks the mappings and revisions.
  P["Reviewed requirements and verification items"] --> C["General-purpose reconciliation tool"]
  T["Existing test environment"] --> E["Original results, logs, and databases"] --> A["Reviewed adapter"]
  A --> N["Actual tests, configurations, comparisons, checkers, and goals"] --> C
  E -. "Hashes of original evidence" .-> C
  C --> R["Item verdicts and shortfalls<br/>Integrity errors"]
```

The evidence JSON contains the following fields.

- The plan's `plan_id` and the file's `plan_sha256`.
- `source_sha256` with exactly the same set of entries as `sources`.
- `artifacts` for the original run evidence files. Paths can be relative to the evidence JSON or absolute within the execution environment.
- For each test, its ID, configuration, `status`, `complete`, and a positive `comparisons` count.
- Nonnegative integer counters for the `checkers` and `goals` recorded by that test.

The adapter checks planned cases, comparison and completion counts, checker enablement, actual observations and database records, and mutant and diagnostic classifications against the original environment's contract. An exit code alone is insufficient. Mandatory goals cannot be credited from planned stimulus values or from a failed run that happened to reach them.

The interrupt example uses a successful native SVA run and covers for the state-update antecedents and results and for IRQ in masked and enabled states. The adapter's `checkers` field counts these checks. It does not measure internal assertion evaluations by the simulator. For another environment, identify evidence that establishes completion of each check in that environment.

## 4. Determine passed and unmet items

Count a test's checker and goal hits for an item only when the test completed normally in the same configuration and every mandatory checker for that item ran. A checker verified in test A cannot be combined with a goal reached in test B if the checker never ran in B. Evidence from a different port or configuration cannot fill a gap. If an item requires more than one hit, document in the plan why that count meets the specification.

Exit code 1 indicates an unmapped requirement, a missing or duplicate planned run, zero comparisons, failure or incomplete execution, insufficient checker or goal hits, a configuration mismatch, or stale sources or logs. An integrity error prevents an item from being reported as passed. If an item's mapping changes, reevaluate against that revision of the plan.

```sh
python3 tools/verification_plan.py \
  --root . --plan examples/local-plan-traceability/plan.json \
  --evidence artifacts/plan-demo/evidence.json --out artifacts/plan-check
```

The outputs are `report.json` and `junit.xml`. They include an overall integrity verdict and a verdict for each item. The tool preserves existing output. The RTL test verdict and the verdict on mappings and revisions are separate.

## 5. Try a specification change

For example, changing event-versus-clear priority can affect the specification, requirements, expected results, SVA, coverage goals, and the conditions that detect a mutant. Supplying old evidence causes rejection because the plan or source hash no longer matches. Adding a requirement without creating an item is also rejected as an unmapped requirement.

Updating hash strings alone does not replace reverification or renewed approval. The tool does not provide signatures or tamper authentication and does not establish that a person approved the results. Review the adapter, original run, and mapping table, then record the decision in [Sign-off record](../templates/signoff-record.md).

Use [Running all examples together](../../tools/REGRESSION.md) to rerun the same plan and feed any gaps and change impacts back into [Cross-coverage model](../templates/interaction-coverage-plan.md) and [Verification item worksheet](../templates/spec-to-test-items.md).

[OpenTitan testplanner](https://opentitan.org/book/util/dvsim/doc/testplanner.html) provides another example of linking a machine-readable plan to execution results. The JSON format and interrupt adapter described here were created for this exercise.
