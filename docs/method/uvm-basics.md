# UVM fundamentals and learning path

[日本語](uvm-basics.ja.md)

To understand a UVM environment, trace **who drives inputs, what the monitor recognizes as acceptance, and where actual and expected results are compared**. This guide uses the Qiita series below as an introduction to the methodology and local runnable examples.

## 1. Reference articles and scope of this repository

| Reference article | Topics to look for | Where to start in the repository |
| --- | --- | --- |
| [Fundamentals](https://qiita.com/sukimaengineer/items/ac92b4ba4830eeb6e18b) | Components, item handoff, phases, factory, configuration, and TLM | This guide and [Runnable UVM and RAL example](../../examples/local-uvm/README.md) |
| [Practical guide, part one](https://qiita.com/sukimaengineer/items/1fb074acc63fb61aea91) | Configuration, coordination across agents, RAL, and how configuration changes affect predictions | [UVM environment design and reuse](uvm-practical-design.md) |
| [Practical guide, part two](https://qiita.com/sukimaengineer/items/5bc4af399d766d2a53c3) | SVA, subsystem reuse, functional coverage, and adding tests for gaps | [Second half of the design and reuse guide](uvm-practical-design.md#5-connect-assertions-to-uvm-scoreboarding) and [Passive migration example](../../examples/local-uvm-migration/README.md) |

The public articles inform this repository's own explanations, numerical illustrations, and runnable examples built from existing verification assets. Distinguish the environment used by the articles from the configurations and scope actually checked in this repository. [Source metadata](../references/qiita-uvm-sources.json) records the update time and hash of the article text reviewed.

## 2. Trace stimulus and observations

Stimulus starts at the test and reaches the DUT through the sequence, sequencer, and driver. Verdicts and coverage start from the acceptance, responses, and state observed by the monitor. A generated value alone does not count as accepted or passed.

| Role | What to trace | Where to look first |
| --- | --- | --- |
| Test and environment | Configuration, component construction, connections, and run conditions | `build_phase`, `connect_phase`, and configuration handoff |
| Sequence and sequencer | Operation sequence and arbitration of issue order | Item construction, `start_item`, `finish_item`, and the target sequencer |
| driver | Conversion of operations into signals | Drive edge, acceptance and response, holding during stalls, and `item_done` |
| monitor | Actual behavior | Acceptance conditions, observation before and after update, and independent snapshots |
| scoreboard | Comparison against expectations derived from the specification | State, order, timing, cancellation, comparison count, and unmatched items |
| Coverage and SVA | Reaching required conditions and checking values and timing relationships | Observation time, mandatory targets, checker enablement, and failure reporting |

In [Basic UVM example](../../examples/local-uvm/tb/uvm_apb_pkg.sv), follow `apb_test` to `apb_env`, `apb_agent`, and `apb_driver`. On the observation side, trace `apb_monitor` to `apb_scoreboard`. Also check how a virtual interface connects static modules and interfaces to dynamic class objects.

## 3. Item handoff and what completion means

```mermaid
sequenceDiagram
  accTitle: Passing an item from a sequence to a driver
  accDescr: The sequence prepares an item, the driver drives the DUT, and the driver signals item_done. Check observed acceptance, responses, and comparisons as distinct completion conditions.
  participant S as sequence
  participant Q as sequencer
  participant D as driver
  participant U as DUT
  participant M as Monitor and checks
  S->>Q: start_item waits for a grant
  S->>S: Set values or randomize
  S->>Q: finish_item sends the item
  Q->>D: get_next_item
  D->>U: Drive
  U->>M: Acceptance, response, and state
  D->>Q: item_done
  Q->>S: finish_item returns
  Note over S,M: Distinguish item processing from completion of all responses and comparisons
```

With the basic `get_next_item`/`item_done` protocol, report completion exactly once for each received item. Define when `item_done` occurs according to whether the driver handles only acceptance or also the response. If responses or comparisons remain downstream, check outstanding work after the sequence returns. [Official sequence implementation](https://github.com/accellera-official/uvm-core/blob/main/src/seq/uvm_sequence_base.svh)

Leaving the previous valid asserted while waiting for the next item can cause the same data to be accepted twice. Depending on the protocol and back-to-back transfer requirements, return to idle before waiting in `get_next_item` or use `try_next_item`. Hold the request stable during stalls. The monitor counts edges where the acceptance condition, such as valid and ready, holds.

Driver handoffs, DUT acceptances, output results, and scoreboard comparisons have distinct counts. When one item represents multiple beats, define the matching unit and its ID.

## 4. What phases and objections control

Configure and construct components in `build_phase`, connect them in `connect_phase`, and perform time-consuming operations in phases such as `run_phase`. Use `check_phase` to check outstanding work after execution and `report_phase` for reporting. Build proceeds from parent to child, while connection proceeds from child to parent. Use these directions to locate configuration handoffs. [Official common phases](https://github.com/accellera-official/uvm-core/blob/main/src/base/uvm_common_phases.svh)

Use objections to keep the simulation running for the necessary interval. Check for early exit if an objection was never raised, a hang if it was never dropped, and termination before the final response or SVA consequent. Dropping an objection alone does not establish a pass.

[Passive migration example](../../examples/local-uvm-migration/tb/migration_pkg.sv) holds its objection until replay of the original input completes. It separately requires the observed and compared counts to match the plan. The completion notification uses `uvm_event.wait_on()`. It can return even if the notification has already occurred. When reusing the event, define its reset and the execution interval it represents. [Official event implementation](https://github.com/accellera-official/uvm-core/blob/main/src/base/uvm_event.svh)

## 5. Distinguish the roles of factory and configuration

| Mechanism | What it changes | What it checks |
| --- | --- | --- |
| Factory type override | Class type to instantiate | Register the override before the applicable `type_id::create` and identify which creation sites it affects.  |
| Factory instance override | Type used at a particular instance creation site | Check that the hierarchy and instance name match the target and other instances keep their original types.  |
| `uvm_config_db` | Values, configuration objects, and handles such as virtual interfaces | Check the types, names, and scopes for set/get, when retrieval occurs, and that failure stops the run.  |

Create components intended for substitution through the factory. Use direct construction with `new` for objects outside the override mechanism, such as ports and implementation ports. Check the effective type and behavior to establish that an override took effect.

As the number of settings grows, group them in per-agent configuration objects. Assign ownership of the virtual interface, active/passive mode, checker enablement, stall conditions, and other settings. Distributing one configuration to several agents through a broad `*` can cause them to share the wrong interface or handle. [Configuration and coordination design](uvm-practical-design.md#1-ownership-scope-of-configuration-objects-and-agents)

The runnable example substitutes `corrupt_monitor` through the factory and verifies that the scoreboard detects its corrupted observations. Record DUT mutants separately from diagnostic errors introduced into the verification environment.

## 6. Analysis ports and observation objects

An analysis port's `write()` function sends the same observation to multiple subscribers. Keep operations that consume simulation time out of this function. If needed, pass them through a FIFO to a task. The port permits zero subscribers, so check counts to prevent a disconnected scoreboard from producing a pass. [Official analysis port implementation](https://github.com/accellera-official/uvm-core/blob/main/src/tlm1/uvm_analysis_port.svh)

Passing a class handle does not copy an observed value. If the same object is modified for the next observation, its value can also change in the matching queue or another subscriber's history. Create a new object for each observation or implement a copy of what subscribers must retain. Even with `clone()`, check that copy handles all custom fields.

When several monitors report observations from the same edge, callback arrival order cannot define DUT operation order. See [How to derive expected results](uvm-practical-design.md#3-when-configuration-change-and-data-acceptance-overlap-on-the-same-edge) for matching a configuration and data to the same acceptance edge.

## 7. Suggested reading order and runnable scope

| Order | Guide or example | What to check |
| --- | --- | --- |
| 1 | [UVM and RAL](../../examples/local-uvm/README.md) | Components, frontdoor access, monitor-driven comparison, planned counts, and detection of incorrect implementations.  |
| 2 | [Passive/active migration and identical-input replay](../../examples/local-uvm-migration/README.md) | Configuration, driver ownership, factory overrides, agreement on 14 items and 20/21 targets across old and new environments, sequence/driver replacement, and added RAL checks.  |
| 3 | [Randomized UVM](../../examples/local-uvm-random/README.md) | SystemVerilog constraints, randomize success and failure, native bins based on actual acceptance, and seed reproducibility.  |
| 4 | [UVM design and reuse](uvm-practical-design.md) | Coordination across agents, when a configuration takes effect, subsystem ownership, SVA, and closure decisions.  |
| 5 | [Coordinating APB configuration, GAIN, and ready](../../examples/local-uvm-coordination/README.md) | Virtual sequences, simultaneous acceptance and expected results, ordering of two monitor reports, stalls and cancellation, and native bins.  |
| 6 | [Child environments and top-level RAL](../../examples/local-uvm-hierarchy/README.md) | Shared driver and passive child environments, submaps, base address changes, independent readback, and RAL mirrors.  |
| 7 | [Multiple clocks and independent resets](../../examples/local-uvm-multiclock/README.md) | Observation timestamps and notification order, reset generations, cancellation, stale responses, recovery, and reset release order.  |
| 8 | [Multiple outstanding requests and out-of-order responses](../../examples/local-uvm-outstanding/README.md) | Matching with IDs and tokens, ID reuse, cancellation on reset, an independent ledger, and checks against the actual SVA database.  |
| 9 | [Migration guide](uvm-migration-guide.md) and [Application procedure](uvm-verification.md) | Map the method to local requirements and existing assets. Record mandatory configurations, detection capability, and outstanding checks.  |
| 10 | [13 public CPU, IP, and VIP reference examples](open-source-dv-environments.md) | Review plans, environments, and comparisons in CPU projects and in PULP AXI, LiteDRAM, Corundum, NVDLA, Caliptra, and related projects. Record the UVM, SystemVerilog class, cocotb, Migen, or other flow, pinned revision, tool requirements, and verified scope.  |

Separate runnable examples cover coordination of configuration, data, and ready, RAL submaps for multiple IP blocks, and multiple clocks with separate resets. The multiclock example covers three fixed clock configurations and the notification orders exercised. It does not establish behavior under arbitrary clock stoppage or physical CDC/RDC safety. See also [Executed scope and proposed designs](uvm-practical-design.md#7-distinguish-executed-checks-from-design-proposals).

## 8. Diagnose symptoms

| Symptom | What to inspect first |
| --- | --- |
| Simulation ends near time zero | Selected test, objections, observed and compared counts, and the single completion record.  |
| Sending an item never returns | Driver startup, item handoff, `item_done`, acceptance and response conditions, and the wall-clock limit.  |
| Configuration lookup fails | Set/get types, target path, setting name, actual hierarchy, and registration before lookup.  |
| An override leaves behavior unchanged | Whether the object was constructed through `create`, registration time and target, actual instantiated type, and diagnostic input.  |
| The report shows zero errors but it is unclear whether checks ran | Analysis connections, comparison counts, unmatched items, mandatory targets, and failure when the checker is disabled.  |
| An SVA violation leaves the UVM error count at zero | Connection between the SVA action and UVM reporting, plus the outer runner's exit-code and failure-label checks.  |
| Coverage percentages disagree | Target bins, instances, aggregation rule, tool version, and [Calibration results](uvm-practical-design.md#6-distinguish-closing-coverage-gaps-from-reporting-a-percentage).  |
| Top-level RAL accesses the wrong IP | Child offsets and top-level base addresses, submaps, adapter, and independent readback.  |
| Responses mismatch only after a one-sided reset | Retention and cancellation contract at reset, ID reuse, generation and observation time, and responses remaining at the remote endpoint.  |

See [UVM glossary](../glossary.md#4-uvm-and-the-verification-environment) for definitions and [FAQ on UVM migration and subsystem coordination](../faq.md#16-uvm-migration-subsystem-reuse-and-multiple-clocks) for answers to specific questions.

Choose UVM based on the intended reuse and the operational benefits. Automated comparisons, SVA, functional coverage, and constrained random stimulus are also available in other environments. Track adoption of UVM separately from completion of verification against requirements.
