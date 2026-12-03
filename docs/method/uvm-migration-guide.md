# Migrating an existing verification environment to UVM in stages

[日本語](uvm-migration-guide.ja.md)

The existing environment has accumulated expected values derived from specifications, tests for boundaries, errors, and races, and checkers that detect past defects. When migrating to UVM, map these to inherit them and verify **Whether the meanings of acceptance, observation, judgment, coverage, and termination conditions are preserved**.

This guide is a plan for migrating from existing environments such as procedural SystemVerilog testbenches or Python. Refer to [UVM application procedure](uvm-verification.md) for explanations of UVM components and APIs, and [Migration plan template](../templates/uvm-migration-plan.md) for records. In the latter half, we concretize the mappings and gaps during migration between an existing environment and a UVM environment that both use the same APB RTL.

## 1. Determine the purpose and scope of the migration

Decide on improvement targets such as reusing bus operations across multiple IPs, coordinating multiple interfaces, sharing sequences, and introducing RAL. Keep small fixed tests that already serve their purpose. Start the migration with the parts that would benefit from reuse.

At the start, fix the versions of the specification, RTL, and legacy environment, mandatory requirements and configurations, known defects, and the versions of the UVM library, simulator, and VIP. Check the selected tool's support for required features such as SystemVerilog classes, SVA, covergroups, DPI, and four-state values. In [Accellera distribution information](https://www.accellera.org/downloads/standards/uvm), library releases and standard versions can be distinguished.

Combining specification changes, significant DUT changes, expected-value changes, and coverage reduction during migration increases the number of causes for differences. Initially, use the same specification, RTL, and configuration, and divide the changes due to migration into units that can be reviewed.

## 2. Map existing verification assets to UVM roles

Renaming the classes alone does not preserve the existing checks’ ability to detect defects. Starting with each requirement ID, map its stimulus, observations, expected values, checks, coverage targets, and exit conditions.

| Existing assets | Placement candidates on the UVM side | Contracts and precautions to carry over |
| --- | --- | --- |
| Test cases, input files, and operation tasks | test, sequence, sequence item, and replay adapter | Retain operation values, order, intervals before and after acceptance, simultaneous events, and illegal inputs.  |
| BFM and tasks that drive signals | driver and virtual interface | Fix the handling of SETUP, wait, response, and backpressure, and the driving responsibility for each signal.  |
| Processing to read acceptance, response, and state | monitor, analysis port | Replace planned values with observations of actual DUT behavior. Retain pre-update/post-update states and non-accepted cycles to be checked.  |
| Reference model based on the specification | Connection between the independent model and the scoreboard | Maintain the order of state updates, reset, cancellation, width, signedness, and endianness.  |
| Expected value comparison and matching queue | Scoreboard and remaining checks in the check phase | Map ID, order, comparison mask, and allowable delay; detect skipped comparisons.  |
| SVA and protocol checker | Continue using interface, module, and bind | Verify the connection hierarchy, clock, sampling, reset conditions, and observations up to the final consequent.  |
| Coverage targets and collection processing | Coverage subscriber, covergroup, and existing collectors | Map the old coverage-goal IDs to the behaviors represented by the new bins and crosses. Retain separate denominators for each configuration and instance.  |
| Startup scripts and result determination | Outer runner and UVM completion and reporting processing | Inherit exit codes, counts, unmatched items, timeouts, anomaly detection, and evidence storage.  |

For Python or C/C++ models, verify language boundaries, state synchronization, and tool support, and choose among invoking existing models, cross-checking via input/output files, and porting to SystemVerilog. Existing code in other languages still needs an appropriate interface to be callable from UVM. Connection methods, delays, and state initialization at reset are also verification targets.

Reusing the reference model can reduce migration differences, but it also shares errors in the model from the old environment. Inspection is performed by cross-checking against the original specification, detecting known defects and mutations, and using independent assertions.

## 3. Gradually replace while retaining the old environment

| Stage | Actions to take | Items to confirm before proceeding |
| --- | --- | --- |
| M0: Save the baseline | Fix the old environment's mandatory cases, configurations, inputs, expected results, goals, and defect reproductions.  | Saved not only full pass results, but also counts of accepted and compared items, unmet conditions, and detection of intended violations.  |
| M1: Connect observations | Use the old driver, and start the UVM side with passive observation.  | The old and new monitors observe the same pre- and post-acceptance, response, and update states. The UVM side does not drive inputs.  |
| M2: Run judgments in parallel | Pass the same observations to the new scoreboard, and keep the old checker.  | Results and comparison targets correspond per case and operation ID, and do not treat zero comparisons or missing observations as passes.  |
| M3: Replace stimulus | Switch to a sequence and driver that replays the old stimulus.  | Consolidate drivers into one, reproducing concurrency, ordering, waiting, and reset.  |
| M4: Extend functionality | Add RAL, native covergroups, and random sequences as needed.  | Original error inputs, boundaries, and cross-coverage were not lost; new expectations and targets were reviewed separately.  |
| M5: Regression and transition | Execute mandatory coverage in the new environment, evaluating detection capability, cost, and remaining differences.  | Identified the scope that satisfies the migration completion criteria and decided which legacy cases and alternative analyses to retain.  |

```mermaid
flowchart TD
  accTitle: Proposed configuration to retain legacy stimuli and run observations and judgments in parallel.
  accDescr: From M1 to M2, the legacy stimuli drive the DUT. The legacy observer and passive UVM monitor both observe the DUT. Match the old and new verdicts to the same accepted transfer at the same observation time.
  S["Legacy stimuli<br/>clock, reset"] --> D["Same DUT"]
  D --> L["Legacy monitor, checker"]
  D --> M["UVM monitor<br/>passive observation"]
  M --> N["UVM scoreboard"]
  L --> C["Match acceptance, timing, and operation IDs<br/>then compare results"]
  N --> C
```

The figure shows a configuration proposal for running M1 and M2 concurrently in the same simulation. Before switching to driving from the UVM side, verify observations and judgments. In [Added passive migration example](../../examples/local-uvm-migration/README.md), run the legacy environment and the UVM environment in separate simulations, and cross-check observations and judgments for the same saved inputs. Distinguish this from concurrent execution of legacy and new checkers within the same simulation.

### M1: Verify passive settings and drive stop

Configure the passive agent to perform observations only, without driving via the driver or sequencer. The derived agent must implement the generation and connection of components according to active or passive mode. Setting `UVM_PASSIVE` does not necessarily cause custom drivers or legacy tasks to stop automatically. [Accellera agent reference implementation](https://github.com/accellera-official/uvm-core/blob/main/src/comps/uvm_agent.svh)

Record the driving responsibility for each stage regarding bus inputs, clocks, resets, external events, receiver ready signals, etc. Verify double driving by legacy tasks and UVM drivers, states where only legacy tasks continue driving during reset, and race conditions caused by start order.

### M2: Align the timing of acceptance and state updates.

Sending only completed transactions to the UVM monitor may cause missed observations of SETUP and waiting state changes that the legacy environment was checking. In addition to transfer observations, retain cycle-level observations and SVA as needed.

Observe inputs and acceptance conditions before the update. Observe the resulting state at the point specified for it. Do not treat read values and post-update register values as the same value at the same time in APB. Define clocking blocks and scheduling, and do not mechanically migrate specific `#delay` to all environments.

If objects published by the monitor are rewritten later, the history held by subscribers may also change. Provide an independent snapshot for each observation, or duplicate on the storage side, and also check handle reuse.

### M3: Separate stimulus replacement and randomization.

First, replay the saved input sequence and operation sequence, and check the differences in driver conversion and judgment. Then, expand to UVM randomization. Even with the same seed, if the random number generator, constraints, and call order differ, the inputs will not be the same. Save not only the seed but also the actual input/operation sequences and observations.

When a request is interrupted by reset, align the cancellation, retransmission, reference model initialization, and matching queue processing based on the specification. Simply clearing the queue and setting the remaining count to 0 hides the loss of requests that are not subject to cancellation; therefore, record handling per operation ID.

### M4: Keep the original test even after adding RAL and coverage.

Distinguish driving reset on the DUT from `reset()` on the RAL model, and mirror prediction from comparison with actual data. Design auto prediction and monitor-based prediction to avoid double updates for the same access. W1C and hardware event conflicts, volatile values, and error responses are also evaluated with independent expected values. See the [Handling of RAL](uvm-verification.md#4-handling-of-the-register-model-ral) for details.

Replacing with standard access via RAL may make it impossible to attempt unassigned, unaligned, prohibited writes, or resets during processing. Retain necessary raw sequences or other driver operations.

Map coverage from old targets to new bins and crosses, associating conditions, observation points, and required hit counts. Even with the same name or 100%, if the target set differs, it does not confirm migration. Do not reduce time relationships or higher-order crosses present in the old environment to simple value crosses only.

## 4. At what granularity to compare before and after migration

### 4.1 Decide the comparison contract first

| Granularity of comparison | Items to align | Items to compare |
| --- | --- | --- |
| Signal/cycle level | Clock, reset, driving edges of each input, external responses, simultaneous events | Acceptance/response on the same edge, state before and after update, checker results. Used for transitions involving contention, waiting, and interruption.  |
| Transaction level | Operation ID, request and response, order and allowed delay specified by the standard, configuration | Accepted operations and results. Explicitly state allowable differences such as idle length, and check time-dependent requirements separately.  |
| Per requirement and scenario | Requirement ID, initial state, mandatory boundaries and coverage crosses, expected values, and completion criteria | Reachability to required conditions and valid judgments. Also used to evaluate random executions with different inputs.  |

Even with the same driver output file, if the time or reset origin differs, simultaneous events may not be reproducible. Strict replay also preserves the timing relationships of events, responses, and resets in addition to bus operation values.

Correlate records by configuration, clock domain, reset intervals, cases, and operation IDs. For multi-clock designs, define timestamps and causal relationships for each domain; do not sort solely by a single cycle number. Before eliminating differences via sorting or masking, verify whether the differences are permitted by the specification.

### 4.2 Example records for viewing differences

Example of an edge that accepted APB W1C. With PENDING=3 before the update, a write value of 3, and event value 1, the event-priority specification gives an expected post-update value of 1. Next is **Proposed format**, which can be used in the migration plan but is not the input/output format of existing runners.

```json
{
  "case_id": "APB-MIG-W1C-001",
  "reset_epoch": 1,
  "clock_domain": "pclk",
  "edge": 12,
  "operation_id": "write-pending-1",
  "bus_done": true,
  "write": true,
  "address": 8,
  "write_data": 3,
  "error": false,
  "events": 1,
  "pending_before": 3,
  "pending_after": 1
}
```

Convert the actual observations of the old and new environments into this common format, and compare the observations for missing entries, duplicates, order, and values. When handling 4-value logic, also define a value representation that can preserve X/Z. Expected value 1 is calculated separately from the specification for judgment. Matching outputs cannot reveal an error shared by both environments.

### 4.3 Inheriting 4-value, termination, and error detection

When checking X/Z, verify that the simulator, transaction types, conversions, and comparisons all preserve four-state values. Changes that assign `logic` to `bit`, thereby losing unknown values, may reduce the checking of the old environment. Record a passing two-state run separately from the scope checked in a four-state environment.

Ending the sequence or dropping an objection does not establish that all responses, comparisons, and cover consequents have completed. Confirm completion of accepted operation IDs or cancellation based on specification, zero unresponded and unmatched items, required comparison count, and target reach, then exit. Distinguish between real-time limits and specification response deadlines.

Confirm that planned checks fail due to known RTL mutations, incorrect expected values, missing observations, or checker invalidation. Map whether the same fault or requirement was detected, even if failure labels differ between old and new versions. Compilation failures or timeouts do not constitute successful bug detection. In the outer runner, verify both the exit code and the UVM report.

## 5. Create a migration plan from the two APB environments

[Non-UVM APB example](../../examples/local-apb/README.md) and [UVM RAL example](../../examples/local-uvm/README.md) use the same [APB RTL](../../examples/local-apb/rtl/apb_regs.sv). However, the current two environments do not match in cases, wait configurations, and coverage goals. Independent passing runs of the two environments do not by themselves establish that migration is complete.

### 5.1 Verify requirement mapping and gaps

| Requirements and goals of the old environment | Current UVM example candidates | Items to verify and add during migration |
| --- | --- | --- |
| APB-ACCESS: 10 targets (5 address classifications × read/write) | UVM-ACCESS: 4 targets for ID, error, CONFIG write, and readback | Map unmapped, misaligned, and RO classifications to reachability and judgment per operation. Do not rely solely on the aggregated `access/error` to satisfy all classifications.  |
| APB-DATA: 3 targets (0, all 1s, alternating) | CONFIG write and readback | Add pass conditions and observations for each representative data. A successful write with arbitrary data does not, by itself, exercise the three coverage goals.  |
| APB-W1C: three targets for zero write, all-clear, and event priority | UVM-PENDING: three targets for event, priority, and clear | Even if the number of targets is the same, the sets differ. Map the preconditions, write values, and results for zero writes and all-clears.  |
| APB-RESET: three targets for IDLE, SETUP, and ACCESS | UVM-RAL's `reset/mirror` | Alongside the existing post-reset mirror check, migrate the cases for reset during SETUP and ACCESS and the subsequent recovery.  |
| APB-CONTINUOUS: Continuous transfer with PSEL held | The normal UVM driver lowers PSEL after transfer | Add dedicated stimulus and observation that holds PSEL and inserts SETUP.  |
| APB-WAIT: Hold during wait and suppress side effects | State observation of the UVM monitor and scoreboard | Map the determination and target of a specified number of waits and request holds. Keep the old wait=1 and wait=3 results separate. A run with the new wait=2 configuration cannot supply either result.  |

The legacy environment requires 20 targets at wait=0 and 21 at wait=1/3. The current UVM examples require 9 targets each for wait=0/2. Comparison can begin from the common wait=0, but the legacy environment's mandatory configuration and targets remain separate. The figures come from the original [Requirements catalog](../../examples/local-apb/requirements.json) and the new [UVM catalog](../../examples/local-uvm/requirements.json).

### 5.2 Verify components and implementation constraints

For the old [Input generation/runner](../../examples/local-apb/run.py) and [Testbench](../../examples/local-apb/tb/apb_tb.sv), the new [UVM package](../../examples/local-uvm/tb/uvm_apb_pkg.sv) uses `apb_driver`, `apb_monitor`, `apb_scoreboard`, `apb_block`, and `apb_test`.

The UVM monitor saves completion, read values, and events on the rising edge, and later observes CONFIG and PENDING after updates. The scoreboard calculates expected read values from the pre-update state, reflects normal writes and events, and then compares the post-update state. Maintain this order also during migration.

The basic UVM example `apb_agent` is a minimal active-only example that always generates the driver and sequencer. To use it alone for M1, switching of generation, connection, and startup is required. [Migration execution example](../../examples/local-uvm-migration/README.md) implements a configuration object and a separate agent, reuses the existing scoreboard, and performs playback of old saved inputs, trace comparison of 14 items, and cross-checking of the 20/21 targets. `--mode active` replaces M3 with UVM sequences and drivers, and also implements RAL frontdoor checks after replay. This leaves full migration of every legacy requirement to RAL as a separate question.

Current UVM examples perform two-value verification with Verilator. The 9 targets are collected from `COVER` logs and are separate from the 24 bins of [UVM randomization example](../../examples/local-uvm-random/README.md) using native covergroups. Ranges requiring four-value verification are maintained separately in the corresponding environment. It does not automatically inherit different target sets.

### 5.3 Run the starting environment

The legacy side requires Python 3.10 or later and Icarus Verilog; the new side additionally requires a build environment with Verilator 5.052, C++20 support, and Accellera UVM 2020-3.2. Run from the repository root.

```sh
python3 examples/local-apb/run.py --wait 0 --seed 73
python3 examples/local-uvm/setup_uvm.py --out /tmp/lsi-uvm-migration-library
python3 examples/local-uvm/run.py \
  --uvm-home /tmp/lsi-uvm-migration-library/1800.2-2020.3.2 --seed 73
```

Specify a new directory as the setup destination. If already prepared, pass that library to `--uvm-home`. Refer to [UVM example README](../../examples/local-uvm/README.md#library-preparation) for the preparation procedure, including the distribution hash and license.

This execution confirms that the two basic environments meet their respective planned cases, judgments, and goals. Comparisons using the same saved inputs are performed in the passive and active modes of the migration execution example. Co-running the old and new checkers within the same simulation is treated as a separate configuration.

If proceeding to comparison using common saved inputs, [Execution procedure for the passive migration example](../../examples/local-uvm-migration/README.md#5-run-the-example) can be used. Executing only the two basic examples above does not constitute having performed the difference check.

Next, proceed to M3 and later using [Active migration and additional RAL checks](../../examples/local-uvm-migration/README.md#active-replay-and-ral). Coordination of multiple interfaces is delegated to [APB settings, GAIN, and ready example](../../examples/local-uvm-coordination/README.md).

Catalog matching and execution results for each environment at the time of this book's addition are summarized in [Verification record from 2026-10-31](../../PROVENANCE.md#step-by-step-migration-guide-to-uvm-2026-10-31).

## 6. Closure criteria before retiring the legacy environment

- For every required behavior, configuration, boundary, error case, coverage cross, and known bug, the migrated environment specifies stimulus, observations, checks, coverage goals, and evidence.
- Differences between old and new environments based on replay or comparison contracts have no unresolved observation omissions, expected-value mismatches, or out-of-tolerance order differences.
- Required comparisons and responses are completed, and the basis for cancellation, unresponded items, unmatched items, and post-reset states are confirmed.
- The planned checks in the new environment must detect defects that the legacy environment used to catch. Invalid checkers or zero-comparisons are not passed.
- The scope of coverage targets, configurations, instances, four-value and timing relationships, and other confirmation ranges are specified, along with retained old tests and separate analyses.
- Regression execution time, build, resource, and analysis burdens are recorded, along with unexecuted items, failures, undeterminable judgments, and exceptions.

After switching, preserve the old version and reproduction inputs, and determine re-evaluation conditions for changes in specifications, configurations, tools, monitors, and expected values. Map the records to [Migration plan](../templates/uvm-migration-plan.md) and [Sign-off record](../templates/signoff-record.md).

Have the AI organize asset inventories, candidate mappings between old and new versions, unported conditions, and candidate causes for differences. Instruct not to arbitrarily weaken pass conditions of the old environment and not to supplement expected values or APIs without sources, and verify through responsible person reviews and execution evidence.
