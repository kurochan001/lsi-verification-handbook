# Verifying internal scan and ATPG patterns for stuck-at fault detection

[日本語](README.ja.md)

[JTAG TAP](../local-jtag-tap/README.md) handles boundary scan of chip pins, [MBIST](../local-mbist/README.md) handles memory cell faults. This example generates patterns that control and observe internal flip-flops via scan chains and detect single stuck-at faults (stuck-at-0/1) in combinational logic. ATPG is an abbreviation for Automatic Test Pattern Generation. The basic scan structure refers to [OpenROAD DFT documentation](https://openroad.readthedocs.io/en/latest/main/src/dft/README.html).

## Load-Capture-Unload

```mermaid
flowchart LR
  accTitle: Verify ATPG patterns on actual scan chains
  accDescr: Exhaustively search inputs in Python and select patterns that detect faults. Shift initial state into the RTL, execute functional operation for one clock cycle to capture results, and shift out. Observe the response difference between fault-free and faulty conditions via the serial output.
  A["Enumerate all 64 inputs<br/>14 single stuck-at faults"] --> P["Select 3 patterns using a greedy algorithm."]
  P --> L["Shift in 4 bits."] --> C["Run one functional clock<br/>Capture the response"]
  C --> U["Shift out 4 bits."] --> O["Observe the difference from the fault-free response."]
```

The circuit has 4 flip-flops and a 2-bit primary input. If `scan_enable=1`, shift; if 0, capture the outputs of the combinational logic. With `forward`, shift out from `q[3]`; with `reverse`, shift out from `q[0]`. Reset sets all flip-flops to 0.

[`atpg.py`](atpg.py) exhaustively examines all 16 initial states × 4 primary input combinations. Targeting 14 faults (sa0/sa1 for each of the 7 named internal nodes), it searches for inputs that produce capture values different from the fault-free case. It sequentially selects inputs that detect the largest number of remaining faults and groups them into 3 patterns. It is not an algorithm that proves the minimum number of patterns.

Intentionally, node `n5` is set to logic 0. The sa0 fault on `n5` is redundant and does not change the response of any of the 64 inputs. The generated patterns detect **13 of the 14 faults, and all 13 detectable faults**. Redundant faults are not included in detection success. The target is a single fault at the specified node output, not a fault list that covers all gate terminals, wire branches, and scan cells.

The testbench performs load-capture-unload in RTL and compares both the internal state and the serial output. The detection count is the number of distinct faults for which **Actual `scan_out`** during unload differs from the fault-free value. The number of detections from the Python model is not output directly to the log. The expected value for no-fault conditions is calculated using a consolidated logical expression, while the expected value for fault conditions is calculated using the fault model of named nodes.

## Running the example and the faults it detects

Run the commands from the repository root with Python 3.10 or later and Icarus Verilog.

```sh
python3 examples/local-scan-atpg/atpg.py
python3 examples/local-scan-atpg/run.py
python3 examples/local-scan-atpg/run.py --profile nightly
python3 -m unittest discover -s examples/local-scan-atpg/tests -v
```

The first command displays the number of inputs, number of faults, number of detectable faults, redundant faults, and selected patterns in JSON. `run.py` generates patterns each time and always attempts the normal 64 inputs and all 14 faults × 3 patterns. Thereafter, random functional/shift operations are added.

The configurations are `forward` and `reverse`. JUnit has 14 smoke tests and 18 nightly tests; the target for normal cases is 10, and `COUNT detectable_faults=13` for each case is also cross-checked. Use [Shared procedure](../local-common/README.md) for judgment and evidence.

| Mutation | Fault | Detection label |
| --- | --- | --- |
| 1 | Reverse the shift direction. | `SCAN_SHIFT` |
| 2 | Operate functionally while ignoring scan_enable. | `SCAN_SHIFT` |
| 3 | Does not update the state even when captured | `SCAN_CAPTURE` |
| 4 | Disconnect fault injection to `n3` | `SCAN_CAPTURE` |

Mutation 4 is an error in the verification fault model, not the DUT. `--demo-bug 1..4` introduces errors in normal cases and verifies exit code 1. The seven self-tests check agreement between the fault-free expression and the node model for all 64 inputs, the faults each pattern detects, **Execute all 64 inputs × 14 faults in RTL for both shift directions**, and serial order for asymmetric bit patterns.

On 2026-10-31, two configurations of smoke/nightly and seven self-tests succeeded with Python 3.14.7 and Icarus Verilog 14.0 development version. Linting all RTL configurations and mutations 0–4 with Verilator 5.052.

## Verification scope

A small-scale digital educational material with explicitly written scan circuits and fault injection points. This example does not demonstrate scan insertion with OpenROAD or constitute manufacturing test sign-off. Post-synthesis fault list extraction, fault equivalence, multiple faults, transition faults, bridge faults, at-speed testing, test power, and ATE waveforms are out of scope. Transition faults and real-speed capture are handled in [Transition fault example](../local-transition-fault/README.md). `fault_*` is a verification port for instructional materials, not a product test access method.
