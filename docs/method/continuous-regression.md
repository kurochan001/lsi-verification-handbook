# Planning and running continuous regression and managing the results

[日本語](continuous-regression.ja.md)

This guide expands on stage G of [General verification procedure](spec-to-verification-method.md). For changes to RTL, verification environment, configuration, and tools, repeatedly execute verification and track changes in failures, unexecuted cases, and coverage. Plan short change-triggered regressions together with the broader regressions required for exploration and sign-off.

The following is an operational proposal for considering application to products. The training material examples incorporate [GitHub Actions](../../tools/CI.md). Integration with a production compute farm, license management, or Cadence verification management tools is outside the exercise. Treat separately from the execution results of existing case studies.

See [Unified runner](../../tools/REGRESSION.md) for the implementation that reproduces all the worked examples. It handles smoke, nightly, and formal runs, the configuration matrix, dependency checks, parallelism and time limits, and final cross-checking of results against sources. Production compute farms and license management are outside its scope. Use [Automated matching tool](verification-plan-automation.md) to map verification-plan items to their results.

Use [Run history report](../../tools/REPORTING.md) to consolidate trials that have already run. It cross-checks the last trial of each job against the current fixed plan, retaining first failures and retries. [Minimal example](../../examples/local-regression-report/README.md) shows a rerun after an actual timeout. [Capstone exercise](verification-capstone.md) shows how to decide whether to sign off or defer the decision.

[Minimal reproducible example](../../examples/local-irq-cdc/README.md) is prepared separately. Icarus Verilog checks normal circuits and mutations, and saves JUnit, manifest, log, and waveform files. Records of operational verification are at the end of the execution example.

The following is a breakdown of the 11 examples added initially. See [Configurations of the first 11 examples](../../examples/README.md#configurations-of-the-first-11-examples) for the configurations and JUnit counts, and [All verification examples](../../examples/README.md) for current scope including later additions.

- [IRQ and CDC](../../examples/local-irq-cdc/README.md), [FIFO random](../../examples/local-fifo/README.md), [FIFO formal](../../examples/local-fifo-formal/README.md): Basic execution, judgment, evidence storage, and pass conditions per method.
- [APB registers](../../examples/local-apb/README.md), [APB and interrupts](../../examples/local-apb-irq/README.md), [APB, UART, and interrupts](../../examples/local-apb-uart/README.md): Coupling and contention from bus operations through state, communication, and notification.
- [ready/valid communication](../../examples/local-stream/README.md), [Arbiter](../../examples/local-arbiter/README.md), [UART](../../examples/local-uart/README.md): Judgment by configuration for transfer, acceptance, wait, error, and recovery.
- [SVA](../../examples/local-sva/README.md) and [Reducing regression workloads](../../examples/local-reduction/README.md) cover assertions, covers, unexercised antecedents, and comparisons of retained targets, detection capability, and run volume.

The aggregate of the initial 11 examples covers 39 configurations; JUnit has 311 smoke tests and 384 nightly tests. The 136 self-tests of this 11-example runner are in a separate category. Product operational plans such as the document's distributed farm and commercial license control are handled separately from the implementation scope.

The example adds reset during operation, observation of CDC delay, and X injection. It maps requirement IDs and revisions to mandatory observation targets. In addition to passing normal cases, unmet requirements and coverage are returned as failures via the exit code. Do not fill in unmet normal functionality with intermediate observations of intended mutation detection, and stop the running process group upon timeout or interruption.

## 1. Roles of vManager/Verisium Manager and GitLab

Cadence vManager is a product that manages verification plans, regressions, results, and coverage. Current public product information describes [Verisium Manager](https://www.cadence.com/en_US/home/tools/system-design-and-verification/ai-driven-verification/verisium-manager.html), including verification plans, APIs, job execution and scheduling, and multi-engine coverage convergence. Cadence's [Technical Explanation](https://community.cadence.com/cadence_blogs_8/b/fv/posts/enhancing-verification-processes-with-session-composer-a-path-toward-efficiency) also uses the name Verisium Manager (vManager).

GitLab CI/CD can be used as a foundation for launching jobs from changes and scheduled executions, executing them with Runners, and collecting results and artifacts. Use separate tools or adapters for the RTL simulator, requirements register, and interpretation of EDA coverage. A mechanism to map CI success to verification requirement completion is required in both configurations.

| Configuration | What to delegate | What to confirm and prepare during introduction |
| --- | --- | --- |
| Cadence's verification management product | Management of verification plans, regressions, and EDA results/coverage convergence | Compatibility with version, contract, and engine; requirement IDs; configuration, judgment, and evidence operations |
| GitLab CI/CD with self-managed runners | Triggering changes and scheduled executions, job execution, result display, and artifacts | EDA runner, state normalization, coverage aggregation, mapping to requirements, capacity and operational management |
| CI and Cadence verification management | Requesting regression from CI, managed by the dedicated tool, and returning results to CI | External session ID, propagation of completion wait, cancellation, and failure, and where to manage evidence |

Select the combination that fits the existing environment and fills gaps in its capabilities. Verify the availability and scope of support for Cadence's API in the adopted version, and do not pass CI based solely on having received a startup request. Track the state until external regression completes, and cross-check the results against the planned targets and judgments.

## 2. When prioritizing cost

GitLab with runners on your own compute resources is a viable starting point. Distinguish between operating a GitLab server in-house and using self-managed runners from GitLab.com, and select based on network, storage, and management effort. [GitLab Runner](https://docs.gitlab.com/runner/) is an application that executes jobs on the execution platform, and the preparation, capacity, and management of the computing resources are the responsibility of operations.

The total cost to compare must include at least the following.

- Verification management and CI contracts, and plans that allow the use of necessary features.
- Licenses and concurrent execution slots for simulators, formal verification, and coverage measurement.
- CPU, memory, computers/cloud, shared storage, transfer, and backup.
- Development, updates, and fault response for CI servers, Runners, and EDA adapters.
- Effort used for failure classification and reproduction, coverage convergence, and management of requirements and evidence.

Check the handling of GitLab compute minutes based on service type, Runner type, and settings. In [Official documentation](https://docs.gitlab.com/ci/pipelines/instance_runner_compute_minutes/), the instance runner quota and project/group runners are distinguished. Even when using self-hosted runners, computing resources, EDA licenses, and storage are not free. Check plans, pricing, and capacity in [Pricing page](https://about.gitlab.com/pricing/) and in the contract in effect when you adopt the service. The least expensive option depends on those terms.

If already operating on GitHub or similar platforms, compare the cost of continuing with existing CI plus self-hosted runners against migration effort. This handbook provides [Quality and Affected on changes, and Nightly every night](../../tools/CI.md). When applying to products, review according to the requirements for execution resources and evidence storage.

## 3. Divide regression into stages

Next is an operational example of frequency. Fix the run duration, configurations, tests, seeds, and termination criteria in the product plan. Frequency alone cannot determine what counts as passed.

| Regression | Startup example | Main targets and results to verify |
| --- | --- | --- |
| Short regression upon changes | MR/PR, push of changes | Lint, loading, sanity, change-impacting tests, and reproduction of known bugs |
| Main integration regression | After main update | Integrated version connection, configuration, essential basic functions, short fixed seed |
| Periodic broad regression | During nighttime, etc. | Exercise required configurations, fixed and exploratory seeds, CDC delay injection, and related SVA and coverage |
| Resource-intensive regression | Weekly, scheduled times, etc. | Long duration, high load, broad mutation set, computationally intensive formal verification, power transitions, etc. |
| Sign-off regression | Point in time with the target version fixed | Cross-checking the set of approved mandatory plans, the final version results, and unmet items and exceptions |

In GitLab, you can use [Schedule execution pipeline](https://docs.gitlab.com/ci/pipelines/schedules/), etc. Track whether the scheduled run actually starts, the target commit and planned cases, completion, and collection of results. Regressions that were not started are considered unexecuted even if there are 0 failures.

Selection based on impact and seed reduction follow [Reducing the verification space](verification-reduction.md#6-reduce-regression-tests-and-seeds). Provide both exploration with a new seed and a fixed seed to reproduce failures. Do not treat limited regression at the time of change as passing the regression required during periodic execution or sign-off.

Retain cases that previously passed to prevent recurrence. Do not convert temporary omissions in short regression into deletion or permanent exclusion of the original test. When lowering frequency, track the next scheduled run, maximum non-execution period, and actual completion to detect cases that have not been run for a long time. Do not aggregate results from different versions into a full pass for the final version. See [Retaining tests, changing their frequency, and retiring them after consolidation](random-search-management.md#do-not-use-past-pass-results-as-a-reason-for-permanent-exclusion).

## 4. Link planning, build, and distributed execution to the same regression.

```mermaid
flowchart TD
  accTitle: Execution flow separating CI and regression management responsibilities
  accDescr: Finalize the plan from changes or scheduled triggers, and execute on Runners or compute farms. Cross-check results against planned cases, and return judgments and evidence to CI and requirement management.
  T["Change, scheduled, and manual triggers"] --> C["CI: Specify target commits and campaigns"]
  C --> M["Regression management: Determine the manifest and required case IDs"]
  M --> B["Build: Save IDs for inputs, tools, and configurations"]
  B --> R["Runner / compute farm: Distribute and execute cases"]
  R --> A["Aggregation: cross-checking plans and results, termination status, and evidence"]
  A --> J["Determining pass, fail, incomplete, and not executed"]
  J --> CI["Returning termination status and JUnit to CI"]
  J --> E["Managing requirements, coverage, and long-term evidence"]
  A -. "Re-execution is a separate trial, the original result is retained" .-> R
```

The diagram shows an operational plan for products. Regression management can use dedicated products or in-house runners. The minimal example introduced at the beginning implements sequential execution within one of these executions. The causes and number of allowed re-executions are determined in advance.

When launching the regression, finalize the manifest containing the list of execution targets. Record the campaign ID, plan version, commit, configuration, test scenario, seed, checker, tool and input, and required case IDs. Even if targets are added or removed during execution, record the plan changes.

The processing order is based on the following.

1. Inspect the input and plan, and finalize the list of required cases.
2. Build for each configuration, tool, macro, and parameter, and save their IDs and hashes.
3. Split and execute the case IDs. Assign test cases to each split job to ensure no cases are missing or unintentionally duplicated.
4. Collect individual results, logs, and evidence, and cross-check them against the planned cases and results.
5. Retain the original results, perform necessary re-executions and classifications, and determine the overall regression pass/fail.
6. Aggregate compatible coverage databases and link them to requirements, configurations, uncovered items, and trends.

Map Runner and external compute farm job IDs to campaign, case, and trial IDs. Assign a different trial ID for re-executions so as not to overwrite the initial failure. Do not mix partial results from different commits or plans to fabricate a record of the same regression passing.

Reflect inputs that affect the build output, such as source, artifacts, tools, libraries, configuration, and compilation conditions, in the build cache. Do not use successful cache restoration as evidence that the correct version was verified; instead, cross-check the build inputs and IDs used.

## 5. Control resources, licenses, and waits

Set the number of parallel instances to match the limits of the CPU, memory, licenses, I/O, and external compute farm. A limit on CI jobs alone may not cap the combined load from other projects and manual runs. Connect control of shared compute farms and licenses to a mechanism that enforces limits across the entire required scope.

Measure queue time, license wait, build, simulator or solver runtime, and result collection separately. Distinguish between failures where the response model exceeds the specified cycle deadline and those caused by license shortages, Runner stops, or real-time limits of the compute nodes. For real-time limit violations or memory overflows, save intermediate results and the termination reason to the extent possible, and treat the run as incomplete.

When canceling superseded change-triggered regressions, record the cancellation and verify which plan the replacement run inherits. Also check that cancellation propagated to jobs on the external compute farm. Use a separate cancellation policy for sign-off regressions and other runs that must complete on a particular revision.

## 6. Map test status to CI status

The runner maps tool-specific results to pass, fail, inconclusive, not run, and approved exclusions. At minimum, inspect the following:

- Exit code, UVM error/fatal, SVA failure, scoreboard mismatch and unmatched items, comparison count, and expected normal termination.
- Application targets and enabling of assertions transferred from visual inspection, required antecedents, reachability of completion paths, observations before termination, and handling of incomplete cases. Do not transition unchecked cases due to disabling or disconnection to success ([Migration and operations](assertion-based-regression.md)).
- Formal verification modes and final states, required properties and cover, assumptions, and boundaries. Do not transition `unknown` or timeouts to pass.
- All mandatory cases in the manifest must have results, with no mid-termination, unstarted cases, or missing result files.
- In tests where intended diagnostics or mutation detection constitute pass conditions, confirm that the expected results were met. Do not treat arbitrary crashes as successful expected failures.

GitLab’s [JUnit report](https://docs.gitlab.com/ci/testing/unit_test_reports/) can display results. Uploading the XML alone does not change a job’s success or failure status. Reflect mandatory failures, incompletions, and missing results into the aggregation process's final state. Check the runner itself to ensure that `allow_failure` or shell commands that ignore errors cannot turn a failed required check into a passing result.

Include not only the test name but also necessary configuration, seed, and case ID in the JUnit name to avoid missing identical results. Do not simply convert undeterminable results to skipped and add them to the completion count. Retain detailed states in the original execution records, and use JUnit as a display-oriented mapping.

In the runner's self-test, intentionally create normal cases, failures by the checker, build failures, timeouts, missing mandatory results, retries, and failures after launching external regressions to verify that judgments are made as planned. [Local integration runner](../../tools/REGRESSION.md#4-evidence-and-acceptance-criteria) implements matching of fixed plans with results and JUnit, stops children on interruption, records failures when incomplete, and includes self-tests. The configuration to launch this runner from GitHub Actions is in [CI guide](../../tools/CI.md). Integration with GitLab or external sessions is a design proposal in this document and is not included in the results of local implementation verification.

<a id="7-失敗の再現分類と不安定な試験"></a>

## 7. Failure reproduction, classification, and unstable tests

For the first failure, save the commit, build, test, configuration, seed, input, model, log, waveform, and execution location, and reproduce under the same conditions. Categorize the cause into DUT, specification/expectations, checker, constraints, environment/resources/tools, and summarize using representative logs and failure labels. Do not conclude that similar messages indicate the same cause; retain individual case IDs.

Distinguish between generation conditions, individual trial IDs, and overlaps in inputs, bin sets, and failure signatures. See [Management of random search](random-search-management.md). Prevent double submission while ensuring preservation of the initial failure, intentional retries, and execution of fixed regression.

Map [Failure analysis procedure](failure-analysis.md) and [Issue report](../templates/verification-issue.md) to the first discrepancy, the basis for the determination derived from the specification, the certainty of the cause, and the evidence before and after the fix. The [Hands-on exercise](../../examples/local-failure-triage/README.md) diagnoses six issues across RTL, expected values, checker settings, and the environment, then uses the same inputs to confirm normal completion after the fix.

Unstable tests that pass on re-execution are documented as issues by listing both the initial failure and the re-execution results. Merely re-executing until success does not constitute completion of cause investigation or remediation. Define the target reasons and upper limits for automatic re-execution of environment failures. If a test needs quarantine, record its requirement, duration, owner, alternative checks, and approval. Keep quarantine separate from technical acceptance or exclusion.

After reproducing the detected defect through [Shrinking a failing sequence](constrained-random-verification.md#8-reproduce-the-failure-shrink-it-and-retain-it-in-regression) and post-fix verification, add the reproducing directed test or fixed-seed test to the regression suite. Include the responsible person and deadline for communication and issue registration in the operational plan.

### Retain the initial results even upon re-execution.

Assign distinct trial IDs to the same plan case, and determine regression pass/fail by listing both the initial failure and the re-execution results together.

```mermaid
flowchart TD
  accTitle: Retain the initial results even upon re-execution.
  accDescr: Assign distinct trial IDs to the same plan case, and determine regression pass/fail by listing both the initial failure and the re-execution results together.
  C["Fixed plan case ID"] --> A["Trial 1: Save the failure along with inputs and logs"]
  A --> D["Check cause classification and re-execution conditions"] --> B["Trial 2: Re-execute with a new trial ID"]
  A --> R["Cross-check the history and issues of all trials"]
  B --> R
  R --> G["Aggregate and determine based on schedule, completion, causes, and remaining items"]
```

Do not overwrite trial 1 with successful re-executions Follow the proposed procedure for causes, limits, and quarantine. The diagram illustrates the procedure, and automatic retries remain unimplemented.


## 8. Save coverage, evidence, and trends

Separately verify judgment and coverage collection/DB generation for each case Even if passed, the state of having no required DB, an invalid checker, or zero comparison items does not constitute completion of the verification objective When using reachability information from failed executions for diagnosis, separate it from the aggregation used for passing evidence

When integrating databases, verify compatibility of RTL, models, tools, configurations, metrics, and exclusions, and retain original execution IDs. Aggregation and exclusion of coverage follow [Functional coverage](functional-coverage.md) and [Investigating code coverage gaps](verification-gap-review.md#10-analyze-and-resolve-code-coverage-gaps). Test results, coverage, requirement pass status, and exception approvals are reported as separate metrics.

For functional coverage, save the fixed set of mandatory bins and crosses, sampling conditions, hit counts and unmet items per configuration, and comparison results for the same cases. [Native coverage measurement example](../../examples/local-functional-coverage/README.md) returns a failing exit status for missing bins, disabled collection, or hit counts that differ from the expected counts. Do not add hits from diagnostics or failed executions to normal cases, and verify the measurement environment itself with control cases.

Code coverage follows [Plan and unmet analysis by metric](code-coverage.md), and passing tests with the same configuration can be integrated for determination. In [Runnable example](../../examples/local-code-coverage/README.md), it also verifies that the sum of all counters in the actual integration database matches the input sum. Distinguish items outside the measurement scope, points never generated, and instrumented points with no hits. Save the denominator for each metric and the reasons for exclusions.

In static checks, map [Common lint and warning ledger](lint-and-waivers.md) to the same configuration and tool version. Zero warnings and no change from recorded known issues are separate judgments. When source or configuration changes, review the rationale for exclusions and do not mark product verification as complete while leaving unresolved issues.

What remains in normal execution includes the manifest, individual results, judgment logs, tool and input versions, coverage, and aggregation sources. For failures and important cases, determine the retention period and location for waveforms, reproducible inputs, and sign-off evidence. Do not save large waveforms indefinitely across all executions; retain only what is necessary for reproducibility, investigation, and approval.

When using GitLab artifacts, verify the configuration to collect necessary results even on failure, and confirm the retention period. Since mandatory evidence may be lost due to forced stops or runner failures, ensure the aggregation process detects missing mandatory evidence. Do not make approval evidence requiring long-term storage dependent solely on CI temporary artifacts.

Trends display planned vs. completed, pass/fail/indeterminate/unexecuted, requirement and coverage gaps by configuration, failure recurrence, wait/execution time, and CPU/memory/storage usage. When the tests, goals, or denominators change, report common, added, and removed items separately so that a change of scope does not appear as an improved pass rate.

## 9. Start with the minimal configuration

Cost-reducing starting options include existing Git management + CI, self-managed runners, EDA runners reproducible via CLI, manifest and result recording, JUnit conversion, and log and coverage storage. First, establish a short fixed regression, then add periodic regression, exploration seed, and configuration expansion.

Before directly embedding large amounts of tool commands and judgments from the CI configuration, define an interface that allows the same manifest to be re-executed locally or on a computing farm. Ensure that requirement IDs, case IDs, and the relationship between inputs and results can be tracked even when changing CI or verification management products.

When the effort required to manage necessary coverage convergence, numerous users, configurations, and sites becomes large, compare integration with a dedicated verification management product. Use the same representative regression for evaluation, and measure the effort for configuration, failure analysis, coverage correspondence, and operations, as well as wait time, execution volume, and cost. Do not decide based solely on a comparison of implementation costs.

[Shared runner](../../examples/local-common/README.md) can execute [ECC](../../examples/local-ecc/README.md), [SPI](../../examples/local-spi/README.md), and [Timer and watchdog](../../examples/local-timer-watchdog/README.md). Save coverage by configuration, planned and completed counts, mutation detection, JUnit, logs, and waveforms similarly, leaving evidence regardless of execution location. [Asynchronous FIFO](../../examples/local-async-fifo/README.md), [I²C](../../examples/local-i2c/README.md), and [APB, timer, and watchdog](../../examples/local-apb-timer/README.md) also use the same common runner. [AHB-Lite](../../examples/local-ahb/README.md) and [AXI4-Lite](../../examples/local-axi/README.md) are also executed in the same manner. For AHB/AXI, we also provide [Local formal regression](../../examples/local-bus-formal/README.md) to distinguish proof, bounded checks, and reachability.

In [Additional runner for bus verification](../../examples/local-bus-validation/README.md), consolidate independent SVA, cross-coverage by configuration, X/reset, performance, line/toggle, and execute [APB bridge](../../examples/local-bus-bridge/README.md) and [AXI4](../../examples/local-axi4/README.md) as child regressions. Report the parent’s verdict on the child regression at a separate level from the child’s JUnit test cases so that each test is counted once. Unreached code coverage and warning handling are also saved as evidence.

[Seven system verification cases](../../examples/local-system-regression/README.md) has a parent runner that consolidates five cases: DMA, multiple masters, asynchronous bridge, recovery, and low power, along with AXI4 formal and FIFO equivalence. The parent checks child exit statuses and reconciles planned and completed cases. Each child retains its detailed JUnit results, sources, expected values, and counterexamples. All are local-only.

In [Additional regression including C, Python, diff, and completion deadline](../../examples/local-advanced-regression/README.md), an appropriate Python environment is selected for each child. Retain the JUnit output and the two backend executions produced by cocotb as detailed evidence, but do not re-aggregate them as the same test as the pass/fail determination of the aggregation runner. Do not convert tool absence, incomparable X values, or missing logs into success for diff detection.

## 10. Connect to sign-off

Completion of regression requires that results for mandatory cases are available for the fixed manifest, and that determination and coverage/evidence are valid. Verify not only 0 failures, but also unexecuted, undeterminable, missing results, invalid checkers, old versions, and quarantined items.

Records must include CI and regression plan versions, campaign/pipeline/external session IDs, scheduled vs. actual mapping, re-execution history, aggregated determination, coverage integration sources, long-term evidence, unmet items/exceptions, and responsible persons/approvals. Preserve the existing rule that all required checks must pass in the same run, then link the result to the [Sign-off record](../templates/signoff-record.md).

## 11. Primary sources

- [Cadence Verisium Manager](https://www.cadence.com/en_US/home/tools/system-design-and-verification/ai-driven-verification/verisium-manager.html) and [Technical explanation of Session Composer](https://community.cadence.com/cadence_blogs_8/b/fv/posts/enhancing-verification-processes-with-session-composer-a-path-toward-efficiency): References for verification plan, regression, coverage management, and vManager names.
- [GitLab Runner](https://docs.gitlab.com/runner/), [Scheduled pipeline](https://docs.gitlab.com/ci/pipelines/schedules/), [JUnit report](https://docs.gitlab.com/ci/testing/unit_test_reports/), [CI configuration](https://docs.gitlab.com/ci/yaml/): References for launch, execution, result display, and artifact access.
- [GitLab compute minutes](https://docs.gitlab.com/ci/pipelines/compute_minutes/), [Instance runner usage](https://docs.gitlab.com/ci/pipelines/instance_runner_compute_minutes/), [Costs](https://about.gitlab.com/pricing/): References for costs and quotas confirmed on 2026-10-25. Reconfirm upon adoption.

The regression stages, cross-checking of manifests and results, and evaluation methods for judgments, evidence, and costs are operational plans defined in this repository.

## Additional examples to run locally

- [Seven analysis, closure, integration, and UVM examples](../../examples/local-workflow-regression/README.md): Summarizes failure reduction, stimulus adjustment based on observations, circuit coupling, and UVM execution.
- [Seven examples of UVM randomization, generation from a specification, counterexample replay, and integration verification](../../examples/local-soc-regression/README.md): Maps each execution system to nested BMC and counterexample reproduction.
- [7 examples of RAL connection, ordering, DMA, CRC, counters, and MBIST](../../examples/local-extension-regression/README.md): Summarizes the connection between deliverables and actual RTL, and the confirmation of acceptance, response, and state.
- [Common lint and warning management](../../examples/local-lint/README.md) performs static checks on the specified configurations of every DUT and checks for changes in warnings, expired exclusions, and negative diagnostic cases.

Distinguish and store parent pass/fail determinations, individual child tests, nested proofs, and runner self-tests. Refer to [Verification examples](../../examples/README.md#counts-and-run-history) and [Verification record](../../PROVENANCE.md#verification-quality-20261101) for the current configuration and item count, and to [Unified runner](../../tools/REGRESSION.md) for the execution plan. Record the item count and environment at the time of addition in the PROVENANCE history.

## Select execution targets from Git diffs.

[Regression selection due to change impact](../../tools/AFFECTED.md) can be executed in combination with a reviewed dependency ledger. Follow dependencies transitively through the examples that own changed RTL, consumers of a shared DUT, and children of aggregate regressions. Fall back to running all examples when dependencies change, an input is unknown, files are deleted or renamed, or the base revision cannot be determined.

Separate the success of the selection plan from the success of the circuit, and store selection reasons, scheduled jobs, execution counts, and audit results. Executions with only documents had zero circuits and do not indicate that circuits have been verified. We also maintain the nightly full-example run as an opportunity to detect omissions in selection.
