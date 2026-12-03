# Gate-level and timing verification

[日本語](gate-level-and-timing-verification.ja.md)

After RTL verification is complete, organize the process to confirm that the synthesized circuit behaves identically and operates at the specified frequency. Lint, synthesis, equivalence checking, gate-level simulation (without delay / with SDF), static timing analysis (STA), and constraint verification each examine different aspects. No single method can replace the others.

Start with [Post-synthesis netlist simulation](../../examples/local-gate-sim/README.md), [Gate-level simulation with delays](../../examples/local-gate-timing/README.md), [OpenSTA example](../../examples/local-sta/README.md), and [FIFO equivalence checking](../../examples/local-equivalence/README.md). The cell library in this repository is fictional and intended for educational purposes; it does not represent actual manufacturing process values.

## 1. What each method checks

```mermaid
flowchart LR
  accTitle: Verification responsibilities from RTL to netlist
  accDescr: Run lint on the RTL before synthesis. Prove logical equivalence between pre- and post-synthesis designs using equivalence checking. Use zero-delay gate-level simulation to check initialization and X handling in the netlist, and STA to examine timing on all paths under the selected constraints. Verify the assumptions of the constraints themselves using assertions and simulation with delays.
  R["RTL"] --> L["Lint<br/>Sources of discrepancies with synthesis"]
  R --> S["Synthesis"]
  S --> N["Netlist"]
  R --> E["Equivalence checking<br/>Prove logical equivalence"]
  N --> E
  N --> G["Gate-level simulation<br/>Without delays: initial values and X"]
  N --> T["STA<br/>Timing on all paths"]
  C["Constraints (SDC)"] --> T
  T --> D["SDF"]
  D --> GS["Gate-level simulation<br/>With SDF: assumptions behind the constraints"]
  N --> GS
  C --> V["Constraint verification<br/>Check assumptions behind timing exceptions in RTL"]
```

| Method | What it finds | What it cannot find |
| --- | --- | --- |
| lint | Constructs interpreted differently in synthesis and simulation (incomplete sensitivity lists, unintended latches, width mismatches) | Discrepancies with the specification. Constructs outside the ruleset |
| Equivalence checking | Logical differences between the RTL and netlist, and between netlists before and after changes. For all inputs. | Errors in the reference (RTL) itself. Timing. Items excluded from the mapping. |
| Gate-level simulation (without delays). | Dependency on initial values, differences in handling of X, circuits that are not reset, the impact of synthesis directives, and connections of the test circuit | Differences that occur due to stimuli that were not provided. Timing |
| STA | Setup and hold violations on all paths under constraints. Paths without constraints | Errors in the constraints themselves (incorrect false paths and multi-cycle paths). Functionality at asynchronous boundaries |
| Gate-level simulation (with SDF) | Incorrect exception specifications, errors in clock handling, timing of reset deassertion and clock switching, and glitches | Paths where stimulus did not propagate. Cannot replace STA. |
| Constraint verification. | Whether the exception prerequisites (enable interval, fixed setting values) hold in the RTL. | Prerequisites not specified in the constraints. |

## 2. Define the verification boundary

| Target | What to check | Where to start in this repository |
| --- | --- | --- |
| Logic before and after synthesis. | Matching, mapping, and exclusion for all inputs. | [RTL-to-netlist equivalence](../../examples/local-lec-netlist/README.md) and [FIFO equivalence](../../examples/local-equivalence/README.md) (RTL-to-RTL comparison) |
| Discrepancies occurring only in the netlist | Synthesis directives, simulator-specific code, initial values, and dependency on execution order | [Post-synthesis netlist simulation](../../examples/local-gate-sim/README.md) |
| Timing | Setup and hold checks, missing constraints, and paths that have disappeared | [OpenSTA example](../../examples/local-sta/README.md), [STA across modes and corners](../../examples/local-sta-modes/README.md) |
| Constraint preconditions | Multi-cycle paths, false paths, and clock delays | [Gate-level simulation with delays](../../examples/local-gate-timing/README.md) |
| Static checks | Warning classification and exclusion ledger | [Shared lint checks](../../examples/local-lint/README.md), [Lint and warning management](lint-and-waivers.md) |
| Test circuit | Scan shift and capture, signature | [Internal scan and ATPG](../../examples/local-scan-atpg/README.md), [LBIST](../../examples/local-lbist/README.md) |
| Asynchronous boundaries | Synchronizers, reset deassertion | [Asynchronous verification](asynchronous-verification.md) |

Define each comparison or analysis by RTL revision, synthesis scripts and tool version, cell library and corner, constraints, operating modes (functional, scan, low power), and parameter configuration. If any of them change, the results cannot be carried over.

## 3. Break down the requirements

| Requirement area | Example requirement | How to verify |
| --- | --- | --- |
| Logical equivalence | In functional mode, the netlist output matches the RTL for all inputs and all time points | Equivalence checking Explicitly state mode assumptions (e.g., scan enable = 0) |
| Validity of assumptions | Removing a mode assumption produces a counterexample. Check that the original assumptions have not made the check vacuous | Execution without assumptions and confirmation of reachability |
| Initial values | After reset, the state deterministically resolves without depending on initial values | Simulation of the netlist with initial values removed, checking X |
| Handling of X | X hidden in RTL does not reach the output in the netlist | Checking X at all outputs at the gate level |
| Timing | Meeting setup and hold times across all corners and modes | Static timing analysis (STA) per mode and corner |
| Comprehensive coverage of constraints | No paths without constraints and no endpoints without clocks | Check STA constraints (such as `check_setup`) |
| Exception rationale | Each false path and multicycle path must have a valid reason and a method to verify it | Exception ledger, RTL assertions, and SDF-annotated simulation |
| Mandatory paths | Important paths are not eliminated by exceptions or constant propagation | Path existence check |
| Synchronizers | Configure timing checks so a first-stage synchronizer violation does not propagate an X through subsequent stages | A list of flip-flops with checks removed and the rationale for each. |
| Engineering Change Order (ECO). | Only the intended behavior changes. The behavior designated for preservation remains equivalent | Equivalence checking with separated scopes. |

<a id="4-xの楽観と悲観"></a>

## 4. X optimism and pessimism

The propagation of X differs between RTL and gate-level. Neither matches the actual circuit.

| Scenario | RTL simulation | Gate-level simulation | Actual circuit |
| --- | --- | --- | --- |
| `if (x) a = 1; else a = 0;` | Takes the else branch and yields 0 (X optimism hides the unknown) | X depending on the logic of the selection | Either 0 or 1 |
| `sel ? d : d` (both have the same value) | Depends on the expression syntax | May become X (pessimistic) | d |
| Flip-flop without reset | If an initial value is specified, that value | X | Either 0 or 1 |
| Setup violation | Does not occur | A timing check can produce X | After metastability, 0 or 1 |

- **X optimism** can mask a defect in RTL simulation by making an X disappear. Even if an uninitialized register determines control, RTL appears to work.
- **X pessimism** can produce a spurious gate-level failure when an X propagates even though the outcome is determinate. Even in circuits where values are actually determined, the simulator continues to propagate X.

The countermeasure is to not rely on just one approach. In RTL, add X checks (assertions, X-propagation options, undefined initial values in formal verification). At the gate level, first verify that the entire design reaches a known value upon reset, and investigate the causes of pessimistic failures individually. Although initial values can be randomized, this does not replace X checks.

### Initial values

Whether post-synthesis flip-flops have initial values depends on the target. In FPGAs, bitstreams typically provide initial values; in ASICs, they do not. Circuits relying on RTL `initial` or initial values at declaration will not function in ASIC netlists. The [Example of a post-synthesis netlist](../../examples/local-gate-sim/README.md) detects dependence on initialization by running the netlist with initial values removed.

### Synchronizers and timing checks

Setup and hold violations are to be expected at the first stage of a synchronizer receiving an asynchronous input. If timing checks output X here, all downstream stages become X, and the simulation loses meaning. Therefore, only the first stage of the synchronizer is excluded from checks (using library-specific cells or simulator settings). The exclusion targets are recorded in the ledger and cross-checked against the results of CDC structural analysis. Over-exclusion causes actual violations to become invisible.

## 5. Priority coverage crosses

| Cross | Errors the test detects |
| --- | --- |
| Operating mode × Corner | Checking only functional mode or only one corner |
| Setup × Slow, Hold × Fast | Checks observed at only one corner |
| Exception specification × RTL change | Old exceptions remaining after RTL fix |
| Reset deassertion × clock phase | Recovery/removal violation |
| No initial value × output before reset | X propagating out before reset |
| Scan mode × functional path | Misrouting of functional path during scan insertion |

## 6. Independent expectations and detection capability

Use the same expectations for gate-level simulation as for RTL verification. Run the RTL and netlist with the same testbench and expectations, and look for failures that occur only in the netlist. Design the testbench to determine the verdict from ports without relying on internal signals or a particular cycle count.

STA has no expected response vector. Use a negative case to establish that the flow reports violations when they are present.

| Negative case | Expected report |
| --- | --- |
| Shorten the period | Setup violation |
| Insert delay into the clock | Hold violation |
| Remove one constraint | Endpoint without constraints |
| Insert excessive false paths | Disappearance of a required path |
| Modify the RTL to break the multi-cycle path assumption | STA passes. SDF-based simulation and STA with correct constraints fail |
| Change one gate in the netlist | Counterexample from equivalence checking |
| Remove the functional-mode assumption from the equivalence check | Counterexample (confirming that assumptions are active) |

[Example with delays](../../examples/local-gate-timing/README.md) shows three errors that pass STA, pass delay-free simulation, but fail only when SDF is applied. For each, we also verify that STA reports violations with correct constraints.

## 7. Related runnable examples

| Item | Runnable example | Scope |
| --- | --- | --- |
| Lint and waiver register | [Shared lint checks](../../examples/local-lint/README.md) | Verilator lint RTL for all examples |
| RTL equivalence | [FIFO equivalence](../../examples/local-equivalence/README.md) | SBY miter method Netlist after synthesis was not compared |
| RTL-to-netlist equivalence | [Comparison after synthesis, scan insertion, and ECO](../../examples/local-lec-netlist/README.md) | Assumptions for functional mode, identification of erroneous flip-flops |
| Logic discrepancies visible only in the netlist | [Post-synthesis netlist simulation](../../examples/local-gate-sim/README.md) | No delays. Four types of errors |
| SDF delays and timing checks | [Gate-level simulation with delays](../../examples/local-gate-timing/README.md) | One corner. Checks are performed by cell models |
| STA | [OpenSTA example](../../examples/local-sta/README.md) | Synthetic Liberty library. Ideal clock. No wiring parasitics |
| STA across modes and corners | [Four combinations: functional/scan and slow/fast](../../examples/local-sta-modes/README.md) | Constraints and setup/hold per mode Synthetic Liberty library |
| Scan and fault detection | [Internal scan and ATPG](../../examples/local-scan-atpg/README.md), [LBIST](../../examples/local-lbist/README.md) | Hand-written scan circuit Stuck-at faults |
| Transition fault | [launch-on-capture](../../examples/local-transition-fault/README.md) | Compare at-speed and slow capture with SDF back-annotation |
| Structural CDC/RDC analysis | [Enumeration and classification of crossings](../../examples/local-cdc-structural/README.md) | A limited set of rules extracts crossings from a Yosys netlist |
| Estimate power from switching activity | [VCD and OpenSTA](../../examples/local-power-estimate/README.md) | Comparing the effects of clock gating using a synthetic library |
| Equivalence of automatically generated mutations | [Comparison of detection capability by MCY](../../examples/local-auto-mutation/README.md) | Judgment of whether a mutation is equivalent to the original circuit |
| Proof of connectivity | [Formal verification of connectivity](../../examples/local-connectivity/README.md) | SoC wiring |

### Items without examples

| Item | Description | State |
| --- | --- | --- |
| Source of Liberty values | Measure delay, setup, and hold from transistor-level circuits | [Runnable example available](../../examples/local-liberty-vs-spice/README.md). The circuit and model cards are fictional; comparisons with existing instructional Liberty libraries are limited to orders of magnitude |

## 8. Additional checks for a production implementation

| Additional checks | Description |
| --- | --- |
| Actual libraries and corners | Handling of all process-voltage-temperature (PVT) corners and variations (such as OCV) |
| Post-place-and-route | STA including wiring parasitics, clock tree, and signal quality |
| Equivalence checking coverage | Each stage: synthesis, scan insertion, clock gating, low-power element insertion, placement and routing, and ECO Leave no unproven points |
| Static CDC and RDC | Structural and constraint consistency using dedicated tools |
| Scope of gate-level simulation | Reset and startup, clock switching, test modes, asynchronous boundaries, and paths with specified exceptions Select according to purpose |
| Constraint quality | Exception ledger and review, contradictions among constraints, consistency across modes |
| Manufacturing test | Simulate ATPG patterns, measure fault detection, and conduct at-speed testing ([DFT verification](dft-verification.md)) |
| Physical verification | DRC, LVS, power analysis, reliability |

## 9. Primary sources

- IEEE Std 1800 (SystemVerilog): X propagation rules, `specify` and timing checks. IEEE Std 1497 (SDF): Format for the handoff of delays and timing checks. This guide does not quote the text of either standard.
- [OpenSTA](https://github.com/parallaxsw/OpenSTA): The STA tool used in this repository and its command descriptions.
- [Yosys documentation](https://yosyshq.readthedocs.io/projects/yosys/en/latest/): Commands for synthesis and equivalence checking. [EQY](https://yosyshq.readthedocs.io/projects/eqy/en/latest/quickstart.html): Partitioning and cross-checking for equivalence checking.
- [Checking for gaps in the verification plan](verification-gap-review.md) identifies the scope of equivalence (SCOPE-EQUIVALENCE) and physical verification (SCOPE-PHYSICAL).
- [RTL description for synthesis](synthesizable-rtl-guidelines.md): Writing style to avoid discrepancies between synthesis and simulation.
