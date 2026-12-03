# Designing UVM environments for configuration, coordination and subsystem reuse

[日本語](uvm-practical-design.ja.md)

This is practical material to proceed from [Guide to the fundamentals](uvm-basics.md). It connects configuration objects, coordination among multiple agents, expectations dependent on configuration, RAL ownership scope, SVA, and coverage convergence. Referencing Qiita's [Practical guide, part one](https://qiita.com/sukimaengineer/items/1fb074acc63fb61aea91) and [Practical guide, part two](https://qiita.com/sukimaengineer/items/5bc4af399d766d2a53c3), it is organized into existing execution examples and original design examples.

<a id="1-設定オブジェクトとagentの所有範囲"></a>

## 1. Ownership scope of configuration objects and agents

When the test determines the configuration, the env distributes settings per agent, and the agent passes necessary handles to the driver and monitor, it becomes easier to trace the source of the configuration. Sharing of configuration should be done intentionally, and after construction, ensure that other tests or other agents do not rewrite the same object.

| Settings | Responsibilities for determination and points to verify |
| --- | --- |
| virtual interface | Identify the corresponding instance and signal direction, and detect a missing handle immediately.  |
| active / passive | Determine the driving responsibility, and conditionally generate and connect the driver and sequencer.  |
| Wait and external response | Separate the DUT specification from the verification environment's load settings.  |
| Enable checker and coverage | Record the target instance and effective setting. Disable the checker or collector in a diagnostic and verify the run does not continue to pass.  |
| External RAL model and map | Determine whether the env creates it or borrows it from a higher level, and decide responsibility for access and prediction.  |

In [Passive migration example](../../examples/local-uvm-migration/tb/migration_pkg.sv), `migration_cfg` groups the target interface, wait configuration, expected observation count, active/passive mode, and comparison enable. The env registers the configuration only for `agent`, and the agent passes the handle directly to the monitor. The diagnostic that incorrectly selects active mode stops before the agent can contend with the existing input replay driver.

## 2. Coordinating multiple agents with a virtual sequence

When coordinating register configuration, input data, and receiver ready control, define their sequencing, concurrency, and completion criteria in the scenario. The virtual sequence itself does not drive pins; it starts the sequences for each role.

| Design questions | Items to decide |
| --- | --- |
| Whether to stream data after configuration or to change it during operation | Distinguish between sequential and concurrent starts, and explicitly specify cases for verifying concurrent acceptance.  |
| Whether to place a virtual sequencer | Compare the necessity of grouping multiple sequencer handles as components with the simplicity of passing handles directly.  |
| Whether to use RAL | Distinguish between the path using sequencers and adapters registered in the reg map and the path for raw operations.  |
| Who drives ready | Decide whether to control via the response agent settings or as a ready pattern sequence.  |
| What to wait for before termination | In addition to the end of the input sequence, confirm acceptance, output, matching, cancellation, and remaining items.  |

In a configuration without a virtual sequencer, pass the required sequencer and RAL handles to the coordinator and begin with `start(null)`. In a configuration with one, the top-level env aggregates each sequencer and passes it to the virtual sequence start point. Confirm the required handles, types, and roles for both; if reconfiguration changes the order of random number calls, also save the actual inputs.

Merely starting concurrently does not provide evidence that the intended simultaneous acceptance or backpressure occurred. Observe the acceptance edge, FIFO state, and actual ready, and map them to [Selecting cross conditions](cross-test-selection-walkthrough.md).

In [Example execution of multiple agents](../../examples/local-uvm-coordination/README.md), the virtual sequence concurrently starts APB configuration, data input, and receiver ready. This example checks simultaneous configuration and datapath activity. Passive and active replay of saved APB inputs are covered in a separate example.

<a id="3-設定変更とデータ受理が同じエッジに重なる場合"></a>

## 3. When configuration change and data acceptance overlap on the same edge

The time when the register mirror is updated is not necessarily the same as the time when the DUT adopts that configuration. If the monitor callback updates the reference state in the order it arrives, the expected value may depend on the simulator's execution order.

In the worked specification, x and GAIN are unsigned eight-bit values. On the edge accepting x, multiply by the pre-update GAIN at sufficient width and saturate the result using `min(255, x × GAIN)`. A GAIN write takes effect after that edge's update.

| Accepted edge | GAIN before update | Operations on the same edge | Expected value for that input | GAIN after update |
| --- | --- | --- | --- | --- |
| k | 3 | Accept x=7, write 5 to GAIN | 21 | 5 |
| k+1 | 5 | Accept x=7 | 35 | 5 |

Calculating with the input of edge k using the new mirror value of 5 yields 35, which is an incorrect expected value. For outputs that appear later, associate them with the expected value determined at acceptance time, rather than using the GAIN value at the time of output.

```mermaid
flowchart LR
  accTitle: Map configuration changes and inputs to the same edge
  accDescr: Aggregate input acceptance and configuration write records at the logical edge, determine and save the expected value from the pre-update configuration, and update to the next configuration
  A["Input acceptance record <br/> clock/reset interval/edge"] --> J["Correlate observations<br/>from the same logical edge"]
  B["Configuration write completion record <br/> identifier at the same time point"] --> J
  J --> E["Determine the expected value<br/>from the pre-update configuration"]
  E --> Q["Save the operation ID and expected value"]
  J --> U["Apply the next configuration<br/>as specified"]
```

Select methods such as aligning edge-by-edge observations in the collector, attaching versioned configuration settings to inputs, and mapping configuration history to the acceptance point. `$time` alone cannot distinguish clocking-block skew from a delay in reporting an observation. Identify the clock domain, reset interval and acceptance edge explicitly. Adding `#0` alone does not guarantee that every observation has arrived.

Also design the conditions under which the collector closes an edge. For example, using a scheme where each monitor notifies "observation complete for this edge" regardless of whether a transfer occurred prevents waiting indefinitely until an actual transfer occurs.

Expectation calculations that do not depend on callback arrival order can be verified using the following small model. This is for verifying the planning model, not for proving the RTL.

```python
from itertools import permutations

def close_edge(gain_before, events):
    events = tuple(events)
    if any(kind not in ("input", "gain_write") for kind, value in events):
        raise ValueError("unknown event kind")
    accepted = [value for kind, value in events if kind == "input"]
    writes = [value for kind, value in events if kind == "gain_write"]
    if any(not 0 <= value <= 255 for value in [gain_before, *accepted, *writes]):
        raise ValueError("unsigned 8-bit values required")
    if len(writes) > 1:
        raise ValueError("one accepted register write per edge in this example")
    expected = [min(255, value * gain_before) for value in accepted]
    gain_after = writes[0] if writes else gain_before
    return expected, gain_after

for arrival_order in permutations([("input", 7), ("gain_write", 5)]):
    expected, gain = close_edge(3, arrival_order)
    assert expected == [21] and gain == 5
    assert close_edge(gain, [("input", 7)]) == ([35], 5)
print("both callback orders: expected values 21, 35")
```

If the specification allows configuration changes during operation, merely stopping inputs does not confirm that interactions have been verified. Separate cases for stopping inputs and cases for determining simultaneous acceptance rules. Coverage dependent on settings also samples the settings at the same acceptance point.

This GAIN specification can also be verified in [Example of coordination between the actual RTL and UVM](../../examples/local-uvm-coordination/README.md). The setting and data monitors notify on every edge, and the collector determines the expected value after gathering the corresponding records. Cross-check the two callback orders, waits, in-progress resets, and cancellations with an independent Python model.

<a id="4-ralとブロック環境を上位で再利用する"></a>

## 4. Reuse the RAL and block environment at a higher level

### 4.1 Separate the mirror prediction from data correctness

Auto prediction uses accesses through the RAL; explicit predictors use the path that reflects bus accesses observed by the monitor into the model. Determine prediction responsibility per map to avoid double updates. For hardware updates, W1C, read-clear, volatile, etc., determine comparison policies individually. [Official register predictor](https://github.com/accellera-official/uvm-core/blob/main/src/reg/uvm_reg_predictor.svh)

Comparison may be skipped depending on the volatile setting. Check the adopted library's `configure` and comparison policy, and decide whether to judge values with another scoreboard or SVA, or to predict from the specification and compare with actual reads. Do not use only the success of `predict()` as evidence that the DUT value is correct. [Official field implementation](https://github.com/accellera-official/uvm-core/blob/main/src/reg/uvm_reg_field.svh)

When using backdoor, prepare known non-zero values and calibrate actual read/write, target path, and status. Verify compatibility between the DPI implementation and the tool, and separately confirm whether the intended hardware was reached even when status is normal. Retain checks for decode, response, and wait performed via frontdoor.

### 4.2 Determine ownership between the top level and the block

| Components and state | Decisions made at the top level | Things retained on the block side |
| --- | --- | --- |
| Driving the interface | Connection of the top-level active agent to the actual circuit | Use a passive monitor at internal observation points. Do not instantiate a driver there.  |
| RAL hierarchy and map | Assignment of child models, address units, offsets, and prediction paths | If necessary, use child models passed from outside and do not create duplicate separate models.  |
| scoreboard | Check handover, ordering, and notifications between blocks | Continuously evaluate the local specifications of each block at correct configuration and observation points.  |
| Coverage and SVA | Interactions and mandatory configurations to add at the upper level | Distinguish instances and retain local goals and enable settings.  |
| Reset, cancellation, and termination | Propagation across multiple blocks and completion rules | Align operation IDs and ranges; do not compensate for deficiencies with successes from other instances.  |

For example, set the base addresses of children A and B to `0x2000` and `0x2400`. With CONFIG at offset `0x00` in each child, the top-level CONFIG addresses equal the corresponding bases. Cross-check the units, widths, and offsets of the upper map and child maps to prevent double addition/subtraction of address translation in the adapter and monitor.

The approach can be based on assembling the model hierarchy and map before calling `lock_model()` at the top level. An already locked child may still be reusable. Check the selected library's `add_submap` implementation and the configuration conditions. [Official map implementation](https://github.com/accellera-official/uvm-core/blob/main/src/reg/uvm_reg_map.svh)

When using interfaces or bind for observing internal signals, confirm that taps do not drive the DUT, and check reset, clock, signal direction, and vif for each instance. Do not directly transfer goals that passed in isolation to top-level pass criteria. [Example of top-level reuse](../../examples/local-uvm-hierarchy/README.md) runs two IP blocks, their child environments, and a hierarchical RAL model in two layouts with the base addresses swapped. Evaluate the applicability of the proposed internal taps or multiclock configurations separately.

### 4.3 Cross-check the generated RAL against the specification

Fix the generator, version, generation options, and original source, and verify the address, width, reset value, access attributes, endianness, volatile/comparison settings, HDL path, and factory registration. Distinguish between consistency among generated artifacts and the correctness of the specification. Proceed to [Example of SystemRDL](../../examples/local-register-spec/README.md) and [Example of generated RTL and RAL binding](../../examples/local-generated-ral/README.md).

<a id="5-アサーションをuvmの判定へ接続する"></a>

## 5. Connect assertions to UVM scoreboarding

Place concurrent SVA in interfaces, modules, etc., and connect them using bind if necessary. Since SVA failures are not necessarily counted automatically in UVM reports, verify the action reporting and the outer runner.

When the consequent of the synchronous-reset assertion fails, [`ap_sync_reset` in the passive migration example](../../examples/local-uvm-migration/tb/top.sv) emits a distinct failure label and a `uvm_error`. Check the number of errors on the UVM side and ensure the process exits with a non-zero status. Diagnose by intentionally breaking only the checker inputs to actually inspect this path.

When using a method to allow expected errors with a report catcher, first restrict the source, ID, severity, count, and case, and treat non-occurrence, excess, and other errors as failures. Do not relax the criteria for normal cases. In the migration examples, the outer runner checks for the expected label and a nonzero exit status. Error cases run separately from normal cases.

Turning checks on or off records the target instance and effective value. Variables in a common package must be handled with care for local control, as changing them simultaneously affects multiple instances. For a control such as `$assertoff`, use a negative case to verify that only the targeted assertion stops and that other checks remain active.

<a id="6-未達を埋めることと割合を表示することを分ける"></a>

## 6. Distinguish closing coverage gaps from reporting a percentage

### 6.1 Add cases for gaps in valid runs

1. Fix the bin, cross, timing relationship selected from requirements, along with configuration, instances, and required hit counts.
2. Aggregate observations and uncovered items only from executions that completed judgment normally.
3. Separate insufficient stimulus, insufficient observation, insufficient checking, unreachable conditions, and specification issues.
4. Add directed sequences or constrained derived items to important boundaries.
5. Confirm misses, comparisons, and completion on re-execution, and also save the effective values and distribution of the added constraints.

When replacing with a type that adds constraints via the factory, also confirm the actual generated type, `randomize()` pass/fail, and the distribution of accepted values. Increasing the probability that random stimulus targets a required bin does not guarantee a hit.

In the transition example, fill in misses remaining in the first case of nominal operation by adding boundary cases, and save step-by-step deficiencies to `coverage-progress.json`. This is a convergence confirmation by adding fixed boundaries. SV constrained-random and native covergroup can be checked separately in [UVM randomization example](../../examples/local-uvm-random/README.md).

<a id="62-binの割合と項目の平均を区別する"></a>

### 6.2 Distinguish the overall bin fraction from the average across coverage items

As a custom calibration example, consider a model where the policy has 2 bins, size has 3 bins, and their cross has 6 bins. If only two samples with size medium are provided for policies 0 and 1, the following reachability results are obtained.

| Items to aggregate | Bins hit / total bins | Reachability rate within each item |
| --- | --- | --- |
| policy | 2/2 | 100% |
| size | 1/3 | 33.33…% |
| policy×size | 2/6 | 33.33…% |

Pooling all bins gives a hit fraction of 5/11 = 45.45…%. If the metric averages the achievement rate of each item with equal weight, `(100 + 100/3 + 200/6) / 3` = 55.55…%. Specify which denominator and weights to use, and do not compare only values under the same term "coverage".

When [Calibration code](../../examples/local-uvm-migration/coverage_probe.sv) was executed with Verilator 5.052, `get_inst_coverage()` for this model was 45.45…%, and `get_coverage()` was 0%. This does not match the equal-weight average of 55.55…%. This is additional verification to avoid generalizing the confirmation results described in the article to other models, APIs, or tool versions. See also [5.052 runtime implementation](https://github.com/verilator/verilator/blob/v5.052/include/verilated_covergroup.cpp).

Evaluate the actual mandatory targets using a fixed bin list, native database counters, and their associated comparisons. Separate the group ratio, simple overall bin ratio, and the union among configurations and instances. Even when changing settings for weights, `at_least`, exclusions, and instance integration, calibrate with a small known sample.

<a id="7-実行済みの範囲と設計案を区別する"></a>

## 7. Distinguish executed checks from design proposals

| Description | Location in this repository |
| --- | --- |
| Configuration object, passive-agent creation, factory override, replay of the same inputs, SVA reporting, and directed boundary cases to close coverage gaps | Run with [Passive migration example](../../examples/local-uvm-migration/README.md).  |
| M3 driving saved inputs via sequence and driver, with additional RAL frontdoor checks after replay | Run with [Example of transition to active mode](../../examples/local-uvm-migration/README.md#active-replay-and-ral).  |
| Single APB RAL frontdoor, auto prediction, explicit prediction and actual read after hardware update | Run with [Basic UVM example](../../examples/local-uvm/README.md).  |
| SV constraints and native covergroup | Run with [UVM randomization example](../../examples/local-uvm-random/README.md).  |
| Simultaneous update of GAIN, virtual sequence for configuration, data, and ready, order of two monitors, and native bin | Run with [Example of coordination among multiple agents](../../examples/local-uvm-coordination/README.md).  |
| Two child environments, top-level RAL and submap, placement changes, top-level virtual sequence | Run with [Subsystem reuse example](../../examples/local-uvm-hierarchy/README.md).  |
| Multiple clocks, separate resets, observations in time order, and per-generation cancellation and recovery | Run with [Top-level UVM example for multiple clocks](../../examples/local-uvm-multiclock/README.md).  |
| Four concurrent outstanding requests, ID reuse, out-of-order responses, cancellation on reset, and independent reconciliation against the register and SVA | Run with [UVM example for unordered responses](../../examples/local-uvm-outstanding/README.md).  |
| Any internal tap, any clock condition including stop | Design proposal of this book. Evaluate separately from the executed configuration.  |

When applying to the product, map the mandatory scope, execution evidence, unconfirmed items, and residual risks to [Migration plan](../templates/uvm-migration-plan.md), [Cross-model recording](../templates/interaction-coverage-plan.md), and [Sign-off record](../templates/signoff-record.md).

## 8. Coordinate multiple clocks and independent resets

The order received from the monitor does not necessarily match the time the circuit accepted and completed. Observe the actual handshake in each domain, and save the edge time and ID to a new observation object. Define how to handle simultaneous events and bound the notification delay so the result is independent of delivery order at the scoreboard.

![Example explanation where the observation time and the arrival order of notifications are reversed. Process completion before reset](../figures/observation-order.svg)

The figure is an explanation using the notification delay conditions of [Multiple-clock example](../../examples/local-uvm-multiclock/README.md), not a measured waveform. If the completion of an accepted request is observed at 100ns and reset at 100.5ns, judging by the arrival order may misclassify correct completions as canceled responses. Decisions are made at actual edge times, including wait times and reordering rules. In the execution example, reset is applied 0.5ns after acceptance and completion to actually cause notification reordering, making the scoreboard's detection of arrival-order processing mandatory. The reordering mechanism is not verified without stimuli that cause order swaps.

For reset, specify whether to retain expected values, discard everything, or cancel only one side. [Runnable example](../../examples/local-uvm-multiclock/README.md) is a contract to discard the channel upon either reset. Advance the generation to cancel incomplete requests, and verify that accepted count = completed count + canceled count + incomplete count. Do not reuse IDs and reject responses for canceled IDs. Simply emptying the expected queue may cause old responses to be incorrectly matched to new requests.

Check the reset-release order at the two ends, the peer's behavior while one side is in reset, and normal transfers after recovery as separate items. The upper sequence coordinates the owners of transmit/receive ready and reset signals to prevent multiple drivers from driving the same signal. Record separately the generation management verified in logic simulation and the results of physical CDC/RDC and reset timing analysis.

## Handling multiple in-flight requests and out-of-order responses

In [UVM execution example with 4 IDs](../../examples/local-uvm-outstanding/README.md), acceptance is registered by ID, and responses are cross-checked by ID, token, expected data, and reset generation. Using a single FIFO comparison causes false positives for out-of-order responses permitted by the specification, so an expected-value ledger per ID is used.

Verify ID reuse after completion/cancellation, responses to old tokens, duplicate responses, and cancellation at reset as separate conditions. If the stimulus waits for all requests to accumulate before returning responses, it exercises only one response order and can hide a mix-up between a transaction ID and a slot number. Vary the ID injection order, and include acceptance during drain, presentation of in-use IDs, acceptance while waiting, and acceptance/completion on the same edge. Maintain the invariant “accepted = completed + canceled + outstanding” throughout the run. Wait for all response comparisons to finish before exiting. Do not rely solely on UVM aggregation; independently recalculate the ledger from observation logs using Python and cross-check the actual SVA coverage DB and counts.

## Responder agents, built-in register sequences, and sequence hierarchies

[Responder agent example](../../examples/local-uvm-reactive/README.md) is the configuration when the DUT is on the request side. The monitor's observed requests are responded to by the sequence, which injects delays, errors, no-response, and violations via callbacks. [Built-in register sequence example](../../examples/local-uvm-reg-sequences/README.md) explains why some registers are excluded and which errors the built-in sequences miss. In the fixed configuration (`UVM_NO_DPI`), HDL path backdoors cannot be used, so custom backdoors are used as a substitute. [Hierarchical sequence example](../../examples/local-uvm-layering/README.md) handles configurations that convert upper-level items into lower-level bus transfers, as well as lock, grab, and arbitration modes. For all three examples, the observed behavior is based on the fixed Verilator and UVM versions; it has not been verified with other simulators.
