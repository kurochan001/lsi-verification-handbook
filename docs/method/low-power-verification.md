# Verifying low-power designs

[日本語](low-power-verification.ja.md)

For circuits with switchable power or gated clocks, plan checks of power states, domain boundaries (isolation, retention, and level shifting), startup and shutdown sequencing, clock gating, and wake-up. Start with [Example of low-power control](../../examples/local-power/README.md) and [Example of clock stop and reset](../../examples/local-clock-reset/README.md).

This guide and its examples use RTL behavioral models. Power-aware simulation that loads UPF (IEEE 1801) describing power intent cannot be executed with the open-source tools in this repository. Please check [Checks outside the runnable examples](#2-rtl-behavioral-models-and-power-aware-simulation) first.

## Why low power needs separate verification

Signals in powered-off regions become indeterminate values, neither 0 nor 1. Ordinary RTL simulation does not model power removal. Registers can keep their old values and outputs can still look correct after their domain shuts down. The following errors are not visible unless power behavior is added.

| Fault | What occurs in normal RTL simulation |
| --- | --- |
| Missing isolation | A powered-off domain continues to drive its last value into the always-on domain. Errors are not visible |
| Isolation ordering | Passes because values remain even if power is turned off before isolation |
| Missing retention | A register that should lose its value retains it and masks missing initialization after recovery. |
| Initialization omissions after resume | Even if reset is forgotten, the design continues to operate with the pre-power-off values |
| Dependency on the OFF region | The always-on domain still sees a defined value and can appear to work even when it incorrectly depends on a powered-off signal |

## 1. Define the verification boundary

| Target | What to check | Where to start in this repository |
| --- | --- | --- |
| Power state and transitions | Valid state combinations, transition order, and requests during transitions | [Low-power control](../../examples/local-power/README.md) |
| Power-domain boundaries | Isolation values and timing, retention and restoration, presence of level shifters | Same as above (isolation value 0, with and without retention), [Multiple power domains](../../examples/local-power-domains/README.md) |
| Clock stopping | Drain before stop, retention during stop, first edge after restart | [Clock stoppage and reset](../../examples/local-clock-reset/README.md), [Clock gating](../../examples/local-clock-gating/README.md) |
| Clock source | PLL lock wait, stop detection, and switching | [PLL recovery](../../examples/local-pll-recovery/README.md) |
| wake-up | Retention of wake-up causes, a wake-up racing with shutdown, and asynchronous wake-up sources | [CDC handshake](../../examples/local-cdc-handshake/README.md) (synchronization part) |
| Power-up | Power-on reset, voltage detection | [RC circuits and SPICE](../../examples/local-spice-cosim/README.md) (voltage response part) |

First, create a list of power domains. For each domain, list whether it is always on or switchable, its voltage, retained registers, boundary signals and clamp values, and the location of the control logic, which must be in the always-on domain. Use the table as the source for both the UPF and the behavioral model.

<a id="2-rtlの動作モデルとパワーアウェアなシミュレーションの違い"></a>

## 2. RTL behavioral models and power-aware simulation

| Aspect | RTL behavioral model (this repository) | Power-aware simulation |
| --- | --- | --- |
| How to write power intent | Write power state and X-value injection into the RTL or testbench | Specify domains, supply nets, switches, isolation, retention, and level shifters in UPF |
| OFF representation | Inject X into registers selected by the model | The simulator corrupts register and output values throughout the domain |
| Isolation and retention cells | Write manually as logic | Cells are inserted according to UPF strategies, and their control signals and supplies are checked |
| Supply nets and switches | A single signal such as `power_good` | Voltage on each supply net and the response of each switch |
| Errors the test detects | Control sequencing, clamp values, retention policy, and initialization after restoration within the modeled scope | In addition to the above, mismatches between UPF and the circuit, missing isolation and level shifters, and errors in power supply sources |
| Undetected errors | Registers and paths not described in the model Errors in the UPF description | Electrical effects of actual voltage drops, inrush current, and gradual switch turn-on |

Even if the behavioral model passes, it does not confirm that the UPF is correct. Conversely, even with UPF-based simulation, errors will not be found if the control sequence specification is ambiguous. At the behavioral model stage, fix the following three items.

- The power state table and legal transitions.
- Isolation values for signals at each boundary, and the sequence for isolation, power, reset, and retention.
- A list of registers to retain and registers to initialize after resuming.

<a id="このリポジトリで実行できない範囲"></a>

### Checks outside this repository's execution scope

- Loading the UPF, and simulation with isolation cells, retention cells, level shifters, and power switches inserted from the UPF.
- Static checks of UPF and the circuit (missing isolation or level shifters, incorrect power supply sources).
- Electrical effects of the power grid voltage, inrush current, IR drop, and switch turn-on sequence.
- Equivalence verification between the netlist after inserting low-power elements and the RTL+UPF.
- Power estimation using actual libraries and wiring, and measurements. The [Example of power estimation](../../examples/local-power-estimate/README.md) demonstrates estimating power from switching activity using a synthetic library.

These are verified using commercial simulators, static checkers, and equivalence verification tools that support UPF, or by hardware evaluation. This repository does not run commercial tools, so results are not included.

## 3. Break down the requirements

| Requirement area | Example requirement | How to verify |
| --- | --- | --- |
| Power state table | Only valid state combinations appear. Do not enter combinations not in the table. | State assertions and reachability of all states and all transitions |
| Stop sequence | Stop accepting requests → drain → save state → isolate → assert reset or stop the clock → remove power | Wait for completion of each stage. Mutations with reordered sequence |
| Startup sequence | Power on → wait for stability → reset → restore → release isolation → resume acceptance | Keep isolation asserted until the supply is stable. Do not use before restoration |
| Isolation | During OFF, boundary signals are at a determined value (0, 1, or previous value) | Check the inputs of the always-on domain for X and for the specified clamp values |
| Hold | Registers that are retained must hold the same value after resumption. Registers that are not retained must hold the reset value. | Comparison between before suspension and after resumption. Mutation that excludes one target from retention. |
| Initialization after resumption. | Registers that are not retained must be initialized before use. | Inject X during OFF state, and ensure X does not appear at the output after resumption. |
| Clock gating | No short pulses shall be generated due to changes in the enable signal. State does not change while stopped | Check pulse width of gate output, compare states during stop |
| wake-up | Capture every wake-up event. A wake-up event arriving during shutdown must return the system to operation. The event record persists after its source deasserts | Vary the arrival time of the wake-up event across all shutdown stages |
| Request during transition | New request during stop, stop request during startup | Specify and check whether to reject, stall, or cancel the request |
| Software contract | Items to save before stopping, and items to reconfigure after resuming | Cross-checking between driver procedures and register values |

## 4. Priority coverage crosses

| Cross | Errors the test detects |
| --- | --- |
| Stop request × each stage of processing (waiting, immediately after acceptance, immediately before completion) | Lost in-flight operations or duplicate completions |
| Each shutdown stage × arrival of a wake-up event | Missed wake-ups or a state machine stuck partway through shutdown |
| Each power-down stage × reset | Restart with isolation or retention controls still active |
| Presence or absence of retention × first operation after resume | Use of values before initialization |
| State of region A × state of region B × transfer crossing the boundary | Access to a powered-off domain or an indefinite wait for its response |
| Power-on sequence × dependencies between regions | Region that powers up before its supply source |
| Clock stop × asynchronous input | A wake-up event that cannot be synchronized while the clock is stopped |

## 5. Derive expected results independently

Copying the controller's state machine into the reference model can reproduce its sequencing defect. The expected value is constructed as follows.

- **From the power state table**. Derive the expected power state at each point from sleep and wake requests and observed completions. RTL state encoding is not used.
- **From the saved value ledger**: Record the values when the stop request is accepted and compare them with the values after recovery.
- **Using X propagation**: Inject X into all registers in the powered-off domain and check that X does not reach observation points in the always-on domain. Even without knowing the isolation values, omissions can be detected.
- **Generation from the power intent table**: List the domains, retention settings, and isolation values in a table such as JSON. Use it to generate an X-injection wrapper and an isolation checker. Generating from the table helps catch registers omitted from the model.

Four-state simulation is required. A two-state simulator, such as Verilator in its default mode, cannot observe X escaping the domain.

## 6. Assess fault detection

| Mutation | Check that detects the fault |
| --- | --- |
| Stop without waiting for drain. | Cross-checking the number of accepted requests and the number of completed requests. |
| Powering off before isolation, or releasing isolation too early. | Checking X at the boundary. |
| Isolation values differ (should be 0 but is 1). | Checking values at the boundary. Cannot be seen by checking X alone. |
| Omit one of the items subject to retention | Compare values after resumption |
| Omit initialization of a nonretained register | Inspect X values in outputs after resumption |
| Drop wake-ups in the middle of a stop | Compare wake-up event and recovery counts, and check the timeout |
| Implement clock gating using only AND gates | Inspect the minimum pulse width of gate outputs |

The check on X can only begin from the location where X is inserted. Prepare a mutation that removes one item from the list of registers into which X is inserted, and also verify the list itself that serves as the basis for the checker.

## 7. Related runnable examples

| Item | Runnable example | Scope |
| --- | --- | --- |
| Order of drain, save, isolate, stop, and resume | [Low-power control](../../examples/local-power/README.md) | One region. Isolation value 0. Presence or absence of retention. The example keeps the actual clock running |
| Multiple power domains | [Table of power intent and X injection](../../examples/local-power-domains/README.md) | One always-on domain and two switchable domains. RTL behavioral model of isolation, retention, and resume sequence. |
| Clock gating, clock switching, and odd-ratio division | [Output edge inspection](../../examples/local-clock-gating/README.md) | Detection of short pulses and extra edges. |
| Clock switching and update of the division ratio. | [Glitch-free switching](../../examples/local-clock-switch/README.md) | Freeze the clocks, switch when both are low, and apply a new divide ratio only within the safe window. Voltage changes (the voltage aspect of DVFS) are not handled. |
| Estimate power from switching activity | [VCD and OpenSTA](../../examples/local-power-estimate/README.md) | Comparing the effects of clock gating using a synthetic library |
| Clock stop and resume, overlap with reset | [Clock stoppage and reset](../../examples/local-clock-reset/README.md) | Two regions of the same clock source |
| Wait for the source clock to lock and detect a stopped source | [PLL recovery](../../examples/local-pll-recovery/README.md), [Measurement of PLL output](../../examples/local-pll-clock-quality/README.md) | Digital monitoring circuit. The PLL itself is a behavioral model |
| Synchronous reset release and transfer of asynchronous wake-up events | [CDC handshake](../../examples/local-cdc-handshake/README.md), [Interrupt CDC](../../examples/local-irq-cdc/README.md) | Function of paths passing through synchronizers |
| Relationship with the lifecycle | [Security lifecycle](../../examples/local-secure-lifecycle/README.md) | Power/reset separation is out of scope |

### Items without examples

| Item | Description | State |
| --- | --- | --- |
| Supply ramp and power-on reset | Supply ramp and detector (SPICE), and synchronous reset release | [Runnable example available](../../examples/local-por-sequence/README.md). Assumption that the comparator reference voltage is correct even during power-up |
| Verification using UPF | All of [Checks outside the runnable examples](#checks-outside-this-repositorys-execution-scope) | Not executed in this repository |

## 8. Additional checks for a production implementation

| Additional checks | Description |
| --- | --- |
| Static UPF checks | Missing or unnecessary isolation, level shifting, and retention, control-signal power domains, and supply sources |
| Power-aware simulation | Execute major power scenarios (power-on, entry and exit from each low-power mode, wake-up, resets during transitions) with RTL and UPF |
| Power state coverage | All states and all transitions in the power state table, combined with requests during transitions |
| After insertion of low-power elements | Equivalence checking with netlist and UPF, and gate-level simulation |
| Clocks and resets | Glitches during stop, resume, and switching; CDC and RDC across power domains ([Asynchronous verification](asynchronous-verification.md)) |
| Software integration | Save and restore using the real driver and firmware, with timing constraints |
| Electrical verification | Measure inrush current, IR drop, switch sequencing, retention voltage, recovery time, and power consumption |

## 9. Primary sources

- IEEE Std 1801 (Unified Power Format): descriptions of power domains, power states, isolation, retention, and level shifters. This guide uses the standard's terminology. Its prose was written independently. Access to the standard is required to read it in its entirety.
- [OpenTitan power management description](https://opentitan.org/book/hw/top_earlgrey/ip_autogen/pwrmgr/index.html): Public examples of the sequence of entering and exiting low-power states, recording wake-up causes, and coordinating with clock and reset management.
- [Section 8 of the verification gap review](verification-gap-review.md#8-low-power-and-power-state-transitions) describes how these checks fit this repository's verification plan.
- [Section 14.3 of the general verification procedure](spec-to-verification-method.md#143-low-power-design-and-power-integrity) connects this work with consumption and power-supply analysis and physical measurements.
