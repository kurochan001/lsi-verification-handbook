# Connecting requirements to verification assets in UVM

[日本語](uvm-verification.ja.md)

This guide expands Section 9.7 of the [General verification procedure](spec-to-verification-method.md). UVM (Universal Verification Methodology) is a methodology for reusing verification components using SystemVerilog class libraries and common configurations. The API standard is IEEE 1800.2, and Accellera provides the reference implementation. The standard version and library release are fixed separately. [Accellera distribution information](https://www.accellera.org/downloads/standards/uvm), [Official reference implementation](https://github.com/accellera-official/uvm-core/blob/main/README.md)

Here, we propose an operation that connects requirements, stimulus, observation, judgment, and evidence using UVM configurations. UVM itself does not perform requirement extraction or requirement coverage approval. The original case study is for verifying the SystemVerilog language specification, not for its application to a UVM environment. In [Runnable APB UVM and RAL example](../../examples/local-uvm/README.md), the agent, monitor, independent scoreboard, and register model are connected. Using Verilator 5.052 and Accellera UVM 2020-3.2, frontdoor read/write, W1C and events, reset, and mutation detection can be verified. The UART recording example in the main text remains for explanatory purposes.

[UART standalone example](../../examples/local-uart/README.md) and [Integrated APB, UART, and interrupt example](../../examples/local-apb-uart/README.md) are added as instructional materials to execute and verify UART stimulus, expected values, observations, and races. These are Python and procedural SystemVerilog testbenches and do not implement the UVM agents or RAL from the main text.

If you already have a verification environment, see [Step-by-step migration guide to UVM](uvm-migration-guide.md). The plan inventories stimulus, expected values, observations, coverage, and exit criteria. It keeps the old environment available while migrating observation first, then checking, then stimulus. It compares coverage of mandatory goals and the ability to detect defects. You can also use [Migration record template](../templates/uvm-migration-plan.md).

| Content to read | Guide or example |
| --- | --- |
| Fundamentals of components, item, phase, factory, configuration, and TLM | [UVM fundamentals and reading guide](uvm-basics.md) |
| Configuration and coordination, expected results for simultaneous updates, reuse at a higher level, SVA, and coverage convergence | [Practical testbench design](uvm-practical-design.md) |
| Cross-check the old environment with passive UVM using the same saved input | [Example of migration execution](../../examples/local-uvm-migration/README.md) |

## 1. Scope of introduction

Consider adoption for purposes such as reusing bus operations across multiple tests, exploring combinations with constrained randomization, coordinating multiple interfaces, and migrating IP verification components to the SoC. Even when starting with a few directed tests for a small IP, the definitions of requirements and observation points are common. Do not make the adoption of UVM itself a condition for verification completion.

First, record the version of IEEE 1800.2 or the existing UVM environment to be adopted, library release and patch levels, simulator and compilation conditions, and VIP version and settings. Use the UVM 1.2 User's Guide as a resource for learning configurations, and verify the adopted APIs with the actually fixed implementation. Pay attention to non-standard APIs and implementation differences. [Compatibility of the reference implementation and description of implementation-specific APIs](https://github.com/accellera-official/uvm-core/blob/main/README.md)

## 2. Verification Environment Configuration

The roles of the main components are as follows. [Section 1.1 of the Accellera UVM User's Guide](https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf)

| Component | Role |
| --- | --- |
| Test (test) / Verification Environment (env) | Determines test conditions and the verification environment configuration |
| Sequence / Sequence Item | Represents the operation procedure and the transaction to be sent |
| Sequencer / Driver | Arbitrates operations and converts them to signal-level stimuli |
| Monitor | Observes actual transfers and states with the DUT |
| Agent | Groups verification components for the interface. Drives in active mode and is used for observation in passive mode |
| Reference model / Scoreboard | Obtain expected results and cross-check with observed results |
| Coverage collector | Count whether required conditions and combinations have been observed |

When passing virtual interfaces or configuration objects via `uvm_config_db`, etc., verify that the retrieval succeeded and that the target object is correct. Record the agents, checkers, and configurations that were actually constructed, including those replaced by factory overrides, and verify that they match the intended configuration. [Official configuration DB](https://github.com/accellera-official/uvm-core/blob/main/src/base/uvm_config_db.svh), [factory](https://github.com/accellera-official/uvm-core/blob/main/src/base/uvm_factory.svh)

In this approach, connect stimuli and judgments as follows: Assertions can also be attached to interfaces or the DUT using mechanisms such as `bind`.

```mermaid
flowchart TD
  accTitle: UVM configuration linking stimulus, observation, judgment, and reachability
  accDescr: Send stimulus from sequences to the DUT, pass monitor acceptance observations to the reference model, pass response observations to the scoreboard, and associate them with coverage.
  T["Test / Verification environment: configuration and settings"] --> S["Sequence / Sequence item"]
  S --> Q["Sequencer"] --> D["Driver"] --> U["DUT"]
  U --> M["Monitor: observe acceptance, completion, and state"]
  M -- "Accepted request" --> R["Reference model"]
  R -- "Expected result" --> B["Scoreboard"]
  M -- "Actual response" --> B
  M -- "Attributes of the same case" --> C["Coverage collector"]
  U -. "Signal and timing relationships" .-> V["SVA checker"]
  B --> E["Link evidence by requirement ID, case ID, and run ID"]
  C --> E
  V --> E
```

Solid lines indicate the transfer of stimulus, observation, and results; dashed lines indicate SVA observation relationships. The diagram shows how the components connect. Class inheritance and phase ordering are outside its scope. Correlations among multiple agents are handled in Section 8, and aggregation of reachability and pass counts is handled in Section 11.

Feed the reference model requests that the monitor observes as accepted under the specification. Operations that the driver has only scheduled for transmission are not treated as operations accepted by the DUT. When the order of requests and responses is swapped, matching is performed using IDs or similar identifiers, and processes discarded by reset are handled in accordance with the specification.

## 3. Mapping to requirement IDs

For each requirement, record the following mappings in the verification plan. This is a mapping table added for this method and is not part of the standard UVM API.

| Corresponding items | Information to record |
| --- | --- |
| Stimulus | Tests, sequences, constraints, required configuration and preconditions |
| Observability | Monitor events and transactions, with criteria for acceptance and completion |
| Pass/fail | Scoreboard comparison points, assertion properties, and message IDs |
| Reachability | covergroup, coverpoint, bin, cross, and sampling conditions |
| Evidence | Requirement revisions, environment version, configuration, seed, execution ID, and result originals |

Executing a sequence alone does not mark it as covered. A separate party verifies that the required conditions are observed and that the pass/fail result changes if there is a misimplementation. Even if one sequence exercises several requirements, record a verdict for each requirement.

Link reachability to coverage items and checker success to the same execution ID and configuration. If comparisons have not been performed even though bins are filled, do not mark the requirement as passed. For constrained random tests, detect `randomize()` failures and investigate biased values or bins left unhit. Prepare direct sequences for important conditions that are difficult to reach.

<a id="4-レジスタモデルralの扱い"></a>

## 4. Handling of the Register Model (RAL)

The UVM register model represents fields, access attributes, and address maps, and uses adapters for bus conversion. To reflect real-bus observations in the model, a configuration that passes transfers from the monitor to `uvm_reg_predictor` can be used. [Official register predictor](https://github.com/accellera-official/uvm-core/blob/main/src/reg/uvm_reg_predictor.svh)

With this approach, verify that the model and RTL do not share the same errors.

1. Cross-check the original register definition against the specification, independently verifying offsets, fields, access attributes, and reset values. Even if RTL and RAL generated from the same original definition match, this does not substitute for this verification.
2. Verify bus-based requests via the frontdoor. Reading and writing via the backdoor alone does not constitute verification of address decoding and bus responses.
3. The `reset()` method of the RAL is an operation that resets the model; reset driving to the DUT must be performed separately. Do not confuse `predict()` or mirror value updates with comparison to the DUT. For `mirror()`, check the `UVM_CHECK` argument and each field's comparison policy to ensure comparison actually takes place. Also check the access return status. [Official register API](https://github.com/accellera-official/uvm-core/blob/main/src/reg/uvm_reg.svh)
4. Decide whether to use auto prediction or explicit prediction from the monitor, and avoid double updates for the same access. Also design handling for accesses and hardware updates originating from outside the RAL. [Official address map API](https://github.com/accellera-official/uvm-core/blob/main/src/reg/uvm_reg_map.svh)
5. Assess W1C, RC, volatile fields, byte enables, concurrent accesses, and conflicts with reset under their individual requirements. Do not use the read value directly as the expected value, and do not use comparison with that same value as the basis for passing.

## 5. Application example for small IP

Using `UART-REG-LCR-WLS-RESET` as an example from Appendix A of the generalized procedure manual. The requirement is: 'After deassertion of reset, at the first APB read completion before writing to LCR, WLS is `2'b11`.' The following names are illustrative examples and not passing evidence of actual tests.

1. Set the target configuration with `uart_reg_reset_test` and wait for reset deassertion.
2. With `lcr_reset_read_seq`, request a read of LCR before the write.
3. The APB monitor observes the first read completion and sends the response data to the scoreboard.
4. Compare WLS with the specification value using `check_lcr_wls_reset`. Fix the comparison time, mask, and handling of X.
5. Save the reachability of `first_lcr_read_after_reset` and the number of comparisons executed and mismatches. Do not incorrectly count reads without reset as reached.
6. Execute `uart-apb-base` and `uart-apb-lowpower` for mandatory configurations respectively, and link both pieces of evidence to the requirements.

This is an example of a correspondence table record. It is not in a format that can be directly applied to the current matching kit.

```json
{
  "requirement_id": "UART-REG-LCR-WLS-RESET",
  "requirement_revision": 1,
  "configurations": ["uart-apb-base", "uart-apb-lowpower"],
  "test": "uart_reg_reset_test",
  "sequence": "lcr_reset_read_seq",
  "observation": "APB monitor: first completed LCR read after reset, before any LCR write",
  "checker": "check_lcr_wls_reset",
  "coverage": "first_lcr_read_after_reset",
  "run_ids": [],
  "status": "not_run"
}
```

In addition to registering test names and message IDs, after implementation, register the stimulus and comparison file identifiers as evidence, and undergo independent verification. Also verify that comparisons fail due to mutations that corrupt the WLS reset value.

## 6. Test completion and pass criteria

A configuration can be used that performs construction and connection in `build_phase` and `connect_phase`, proceeds with stimulus and observation in `run_phase`, etc., checks remaining items in `check_phase`, and aggregates results in `report_phase`. objection is a mechanism used to coordinate completion. [Official common phases](https://github.com/accellera-official/uvm-core/blob/main/src/base/uvm_common_phases.svh), [objection](https://github.com/accellera-official/uvm-core/blob/main/src/base/uvm_objection.svh)

In this method, the design waits until necessary responses have been compared, even after the sequence has ended. Completion is not considered normal simply because an objection was dropped or the specified time has elapsed. An upper limit on real time is set for the runner in preparation for waiting indefinitely, and reaching the limit is recorded as undeterminable. If a checker detects a response beyond the deadline specified by the requirement, record a requirement failure.

In the regression runner, verify at least the following separately.

- All required phases of compilation, elaboration, and simulation have completed without a crash or timeout.
- No unauthorized `UVM_ERROR`, `UVM_FATAL`, assertion failures, or scoreboard mismatches. Do not hide issues by suppressing messages, changing severity, or using report catchers.
- Sufficient number of observations and comparisons are present, with no unanswered or unmatched items remaining. Enabling settings for checkers and coverage are also recorded.
- Reached the required bins and crosses for the requirement pass criteria, and satisfied the mandatory configurations to apply.

When allowing intended diagnostics in tests with illegal inputs, pre-determine the target message IDs, conditions, and counts, and treat other errors as failures. A process exit code of 0 or a count of zero `UVM_ERROR` messages alone cannot establish a pass.

## 7. Regression, Reuse, and Independent Verification

Save the test, seed, RTL, testbench, UVM library, and VIP versions, compilation conditions, parameters, configuration, factory overrides, checker and coverage settings for each execution. Even if only the seed is the same, do not treat it as the same experiment if the configuration or implementation changes.

When reusing an IP agent as passive in an SoC, reconfirm the observation points, clock and reset, address map, connections, and prerequisites. Reassess requirements at SoC integration even if they passed at IP level.

Independent reviewers check the conditions reached by the stimulus, monitor blind spots, scoreboard masks, types, widths and ordering, conditions left unexercised by constraints, termination criteria, and how RAL predictions relate to comparisons. The division of roles with SVA, formal verification, CDC/RDC, STA, etc., follows [From specification to sign-off](spec-to-verification-method.md).

Link evidence and unmet items to [Sign-off record template](../templates/signoff-record.md). When integrating coverage databases, do not mix results from different requirement revisions or configurations, and retain the original execution ID.

<a id="8-機能間のクロスをuvmで実装する"></a>

## 8. Implement cross-coverage between functions in UVM

Map the goals selected in [Verifying feature interactions with cross coverage](feature-interaction-verification.md) to stimulus, observation, and judgment. For coordination among multiple agents, use virtual sequences, etc. ([Section 4.7 of the UVM User's Guide](https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf)).

1. From a virtual sequence, start sequences such as bus operations, data input, and reset in the requested order and timing relationship. Do not treat simultaneous acceptance as achieved solely by parallel startup; adjust based on driver and monitor handshakes.
2. Each monitor records the case ID, transaction ID, clock cycle, acceptance/completion, and pre-state. Define the observation timing to avoid misidentification due to the testbench execution order.
3. Correlate observations from the same case in a collector to determine timing offsets, contention, and interruption. Defer until the relevant information is available, and do not sample by combining values from other cases or old states.
4. The scoreboard and SVA determine the priority of shared states, data loss/duplication, allowable delay, and recovery. Review whether individual scoreboards for each function are sufficient.
5. Record each confirmed interaction as a covergroup cross or a temporal target. Leave the same case ID and execution ID in the results of reachability and comparison, and aggregate whether all required targets are met.

For example, in the event and W1C cases, make initial PEND, the difference from the actual acceptance edge, and IRQ_EN attributes of a single case. Even when IRQ is masked, check PEND updates and verify reachability and determination for each of the 12 targets. Do not hide unmet conditions with `ignore_bins` or changes to random constraints; defer judgments on exclusion and unreachability to review.

## 9. Constraint-based random implementation and regression

In accordance with [Random verification procedure](constrained-random-verification.md), design data constraints for sequence items and the operations, order, and intervals selected by the sequence. Separate specification conditions, state-dependent conditions, search weights, and modifications for abnormal inputs, and record the adopted constraint blocks, inline constraints, and enable settings.

Check the return value of randomization before sending, and ensure that old values are not sent upon failure. Check for constraint conflicts, uninitialized settings, factory overrides, and unintended changes to `constraint_mode` and `rand_mode`. Suppressing log warnings does not mean that generation failures have been resolved.

Update the reference model and scoreboard based on observations from the monitor, and report separately the number of generated items, accepted items, compared items, and remaining unmatched items. Do not record randomized values directly as coverage hits; instead, collect coverage from the states and timing relationships accepted by the DUT.

Link the UVM, VIP, solver, constraints, and weights versions to the execution, in addition to the test, scenario, configuration, and seed. Changes to object type names and instance names can also affect reproducibility. Save the failure environment and inputs to reproduce the issue, and use the reduced directed test and related random regression tests for post-fix verification.

## 10. Connection between SVA assert and cover

Follow [SVA procedure](sva-verification.md) to associate checkers applied to the interface or DUT with UVM case IDs and requirement IDs. Use cover blocks to confirm whether the intended antecedents in sequences were actually accepted, and clarify whether the scoreboard or SVA determines data and timing relationships.

Record the application targets, enable signals, clock and reset signals, assertion control, and coverage settings for bound checkers. Normal UVM termination or zero `UVM_ERROR` reports alone cannot establish that SVA checking was active or that required cover targets were hit. Also verify the path for reporting SVA failures as runner failures.

Continue observing in-progress SVA evaluations and required responses until completion, even after sequence termination. Distinguish between interruptions due to reset and incompletions at test end, and save assert and cover results under the same execution ID, configuration, and application target.

## 11. Measure functional coverage with a covergroup

Expand functionality, state, boundary, transition, and cross coverpoints into bins according to [Functional coverage procedure](functional-coverage.md). Send observations from the monitor to subscribers via the analysis port, and if multiple observations are needed, gather information with the same case ID using the collector before `sample()`.

Do not collect expected values generated by the driver or old states from other transactions. Credit the case to passing-run coverage only after its scoreboard comparisons and SVA evaluations have finished. Link both reachability information and checker results to execution IDs and configurations, and confirm that missing or disabled checkers do not result in all-pass.

Save the version of the coverage model, collection enablement, bin and cross definitions, exclusions, and required hit counts. Do not hide deficiencies per channel, agent, or IP instance using the union of the entire type or database.

## 12. Division of labor with formal verification

Map the formal verification harness and assumptions to UVM stimuli, checkers, and requirement IDs per [Formal verification procedure](formal-verification.md). Verify that bus and peer protocol assumptions made for the IP alone hold during integration by checking assertions and simulations at the connection points. Review shared SVA for differences in frontend, initial state, reset, and clock models.

Feed formal counterexamples and cover reachability traces back into directed tests or constraint adjustments for reproducibility. Do not count reachability traces alone as UVM regression passes or covergroup DB hits; execute the converted tests to verify required checkers and collection conditions. Link proven properties and integration scenarios confirmed by simulation to their respective evidence.

## 13. Minimal UVM and RAL example running on APB

From [Execution procedure](../../examples/local-uvm/README.md), existing APB RTL can be verified with UVM. Each wait=0/2 configuration requires nine targets. Normal frontdoor accesses use automatic prediction, while hardware-event updates use explicit prediction after the operation completes. Combine independent scoreboard with `mirror(UVM_CHECK)`-based actual read matching.

This material is an example of UVM configuration and RAL specifics. This example omits SystemVerilog constrained `randomize()`, a native covergroup database, and the UART agent, and covers only a subset of the items in the guide. Diagnose 3 types of RTL mutations and incorrect expected values; cross-check native UVM summary, exit status, counts, and VCD. Prepare the library externally; save the used version and source hash to the evidence.

### Separate prediction and actual read after events

In the APB execution example, after updating the mirror from the independent model, the frontdoor read and scoreboard matching are also required.

```mermaid
sequenceDiagram
  accTitle: Separate prediction and actual read after events
  accDescr: In the APB execution example, after updating the mirror from the independent model, the frontdoor read and scoreboard matching are also required.
  participant T as UVM test
  participant M as Independent specification model
  participant R as RAL
  participant D as APB DUT
  T->>D: Execute W1C operation and event contention
  T->>M: Calculate expected values from accepted operations
  M-->>T: Expected PENDING
  T->>R: Reflect in the mirror via predict
  T->>R: mirror UVM_CHECK
  R->>D: Frontdoor read
  D-->>R: Actual PRDATA
  R->>R: Compare with mirror
```

The figure shows the explicit prediction flow of local-uvm. Keep the prediction independent of the DUT value, and compare the observations against an independent scoreboard as a separate check.


## 14. Constrained randomization, covergroup, and specification generation

In [UVM randomization example](../../examples/local-uvm-random/README.md), reuse the APB agent, monitor, and independent scoreboard above, and execute SV's `rand`, `constraint`, `randomize()`, and native covergroup. Require 24 bins for each wait configuration and each normal execution, and verify the DB bin list, hits, and reproducibility with the same seed. Because it also includes fixed boundary operations, this is not an example of measuring convergence performance with random stimulus alone.

[SystemRDL example](../../examples/local-register-spec/README.md) generates RTL, C header, and RAL from the same specification. Separately hand-written contracts detect common specification errors, cross-checking the structure and attributes of the RTL execution, C compilation, and UVM reference implementation RAL. The generated RAL is not connected to the generated RTL via front-door access.

In [Example of coupling generated RTL and RAL via front-door access](../../examples/local-generated-ral/README.md), the generated model is connected to the actual RTL via existing adapters and agents. Combine independent metadata contracts, per-clock independent scoreboards, and bus-based mirror cross-checking, and also verify that UVM_CHECK fails when incorrect mirror values are provided.

## 15. Execute migration and coordination among multiple agents

[Active mode of the migration example](../../examples/local-uvm-migration/README.md#active-replay-and-ral) replays saved inputs through the sequence and driver. It compares the observations, original coverage goals, and mutation detections in the old and new environments, then runs the added RAL frontdoor checks. These results leave migration of every legacy requirement to RAL outside the demonstrated scope.

[Example of APB configuration, GAIN, and ready coordination](../../examples/local-uvm-coordination/README.md) runs a virtual sequence and three agents, correlates two monitors' observations edge by edge, and checks when settings take effect, stalls and cancellation, native covergroups, and SVA.

In [Example of child environment and upper RAL](../../examples/local-uvm-hierarchy/README.md), a common driver and two passive child environments are used to verify changes to the submap and base address. The [Example of multi-clock and individual reset](../../examples/local-uvm-multiclock/README.md) checks observation times, notification order, reset generations, cancellation and rejection of stale responses, release order, and recovery. Each README describes its limits, including two free-running clocks and at most one outstanding request.

See [UVM glossary](../glossary.md#4-uvm-and-the-verification-environment) for terminology and [FAQ](../faq.md#16-uvm-migration-subsystem-reuse-and-multiple-clocks) for questions about migration, RAL, observation order, and reset.
