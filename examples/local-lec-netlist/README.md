# Checking equivalence between RTL and post-synthesis, post-scan, and post-ECO netlists

[日本語](README.ja.md)

Synthesis, scan insertion, and ECO (minor wiring fixes) all rewrite the circuit. That the logic remains the same after rewriting is verified by equivalence checking, not simulation. Simulation only covers the range of stimuli provided, whereas equivalence checking compares all inputs and states.

In this material, a small RTL with eight flip-flops is synthesized with Yosys, and a scan chain and ECO are added to its netlist. We verify with twelve comparisons that correct rewriting is proven equivalent and incorrect rewriting is reported at the location of the erroneous flip-flop.

This is an execution example of the part where [Post-synthesis netlist simulation](../local-gate-sim/README.md) states that equivalence checking is used to prove the match between RTL and the netlist. Comparison between RTLs is handled by [FIFO equivalence checking](../local-equivalence/README.md), and positioning within the entire flow is handled by [Gate-level and timing verification](../../docs/method/gate-level-and-timing-verification.md).

## The items to be compared and how they are created

```mermaid
flowchart LR
  accTitle: Netlists generated from RTL and their comparison
  accDescr: Synthesize RTL with Yosys to generate a synthesized netlist. Lower the reset circuitry in the synthesized netlist into explicit logic, then use a Python script to insert the scan chain. Include ECO modifications in the synthesized netlist. Compare the synthesized netlist and the netlist after scan insertion with the original RTL, compare the post-ECO netlist with both the new specification RTL and the original RTL. Verify that the netlist with intentional errors shows mismatches at the flip-flops containing the errors.
  R["event_meter.sv<br/>ALARM_AT=12"] --> Y["Synthesize with Yosys"]
  Y --> S["Synthesized netlist <br/> flip-flops with synchronous reset"]
  S --> L["Unroll reset into logic"]
  L --> I["Scan insertion<br/>netlist.py"]
  I --> C["Netlist after scan insertion"]
  S --> E["ECO<br/>netlist.py"]
  E --> N["Netlist after ECO"]
  R2["event_meter.sv<br/>ALARM_AT=10"] --> Q2["Comparison: new specification"]
  N --> Q2
  R --> Q1["Comparison: scope maintained through synthesis, scan, and ECO"]
  S --> Q1
  C --> Q1
  N --> Q1
```

| Netlist | How to create | What to compare against |
| --- | --- | --- |
| `synth` | Synthesize RTL with Yosys | Original RTL |
| `scan` | Expand the reset of `synth` into logic and insert a multiplexer before each flip-flop | Original RTL (functional mode), delay line (shift mode) |
| `eco` | Rebuild the alarm logic of `synth` with two gates | New specification RTL, original RTL |
| `reset-polarity` and `reset-value` | Change the reset of one flip-flop of `synth` (error) | Original RTL |
| `scan-miswire` and `scan-break` | Miswire one multiplexer during scan insertion (error) | Original RTL, delay line |
| `eco-wrong` | Mixing up one gate in the ECO (error) | RTL for the new specification |

The netlist is generated each time [`run.py`](run.py) runs. Not stored in the repository. The run saves the generated netlist in both JSON and Verilog in `netlists/`, and records the SHA-256 hashes in `netlists.json`.

## Circuit under test

[`event_meter.sv`](rtl/event_meter.sv) counts enabled events up to 15, tracks data-bit parity, and raises an alarm when the count reaches or exceeds the threshold.

| Signal | Direction | Meaning |
| --- | --- | --- |
| `rst_n` | Input | Synchronous reset. Reset all flip-flops to 0 with 0 |
| `en`, `clear`, and `din` | Input | Count, reset the count and parity to 0, bits added to parity |
| `busy` and `full` | Output | Reached 15 and stopped counting |
| `level[3:0]` and `odd` | Output | Current count, parity |
| `warn` | Output | The count from one cycle ago was `ALARM_AT` or greater |

There are eight flip-flops: `state[1:0]`, `count[3:0]`, `parity`, and `alarm`. `alarm` does not feed back to any flip-flop; it only outputs to `warn`. The specification change (ECO) lowers `ALARM_AT` from 12 to 10.

## Synthesis and scan insertion

The synthesis script is as follows. Changing the encoding of the state machine prevents flip-flops from being matched by name, so we stop at `-nofsm`.

```text
read_verilog -sv event_meter.sv
synth -top event_meter -flatten -nofsm
dfflegalize -cell $_SDFF_PN0_ x
abc -g AND,NAND,OR,NOR,XOR,XNOR,ANDNOT,ORNOT,MUX
opt_clean
write_json synth.json
```

Locally, this results in 37 cells (including 8 flip-flops). Yosys folds `clear` into the synchronous reset logic. `alarm` is the only flip-flop whose reset pin connects directly to `rst_n`.

Before scan insertion, expand the reset into logic using `dfflegalize -cell $_DFF_P_ x`. Since the reset enters the logic of the data input, the scan multiplexer placed after it can shift regardless of the reset or `clear` values.

[`netlist.py`](netlist.py)'s `scan_insert` rewrites Yosys's JSON-format netlist.

- Add input `scan_en` and `scan_in`, and output `scan_out`.
- Place one `$_MUX_` before the data input of each flip-flop. Select the original data with `scan_en=0` and the flip-flop before the chain (the head is `scan_in`) with `scan_en=1`.
- The chain order is the order of the names of the nets driven by the flip-flops: `alarm`, `count[0]`~`count[3]`, `parity`, `state[0]`, `state[1]`. `scan_out` is the output of the last flip-flop.

After unrolling the reset, there are 45 cells; after insertion, there are 53 cells, with 8 additional scan multiplexers.

## Compare using two methods

The comparison is performed by running the two methods consecutively within a single Yosys execution.

| Method | Yosys commands | Things that can be determined. | Unknowns |
| --- | --- | --- | --- |
| Inductive proof for each correspondence point | `equiv_make`, `equiv_simple`, `equiv_induct`, `equiv_status` | For each flip-flop and output with matching names, do they match? Locations of mismatches | Specific input sequences |
| Bounded verification from reset | `miter -equiv` and `sat -seq 16` | Is there an input sequence that causes output divergence within 16 steps after reset? If so, waveforms | Beyond 16 steps |

Before comparison, place the RTL and netlist into wrappers `gold` and `gate` that have the same ports. How scan inputs are handled is determined by the connections of the `gate` wrapper.

The pass conditions are as follows.

- **Comparison expecting a match**. `equiv_status` must report every comparison point proved, bounded checking must find no counterexample, and the comparison points must include all eight flip-flops. To prevent comparison points from remaining empty while being marked as "proven," read the nets connected to the `$equiv` cell from the post-proof netlist and cross-check them.
- **Comparison expecting a mismatch** requires the unproven points to match the expected set **Exactly**. Bounded checking must also produce a counterexample starting from reset, with a waveform. If even one unplanned point is unproven, it is a failure.
- In either case, Yosys errors, non-zero exit, timeouts, or executions that did not proceed to the end of the script are errors. These are not counted as detections.

When two names exist for the same net, such as `alarm` and `warn`, both become unproven. If `state[1]` mismatches, `busy` and `full` constructed from combinational logic from there also become unproven. The plan also lists these. Other flip-flops are proven under the inductive hypothesis (all points match up to the previous cycle), so they do not become unproven.

## 12 comparisons

| Comparison | Items to compare | Expected result |
| --- | --- | --- |
| `rtl-vs-synth` | RTL and `synth` | Prove 30 points |
| `rtl-vs-scan-functional` | RTL and `scan`. Fix `scan_en` to 0, leave `scan_in` free | Prove 30 points. Independent of the value of `scan_in` |
| `diagnose-scan-unconstrained` | Identical. `scan_en` is also free | Mismatch in all 8 flip-flops |
| `detect-reset-polarity` | RTL and `reset-polarity` (`alarm` reset changed to active high) | Mismatch in `alarm` |
| `detect-reset-value` | RTL and `reset-value` (`count[0]` reset value changed to 1) | Mismatch in `count[0]` |
| `detect-scan-miswire` | RTL and `scan-miswire` (`state[1]` multiplexer inputs 2 swapped) | Mismatch in `state[1]`, `busy`, and `full` |
| `eco-new-specification` | RTL of `ALARM_AT=10` and `eco` | Prove 30 points |
| `eco-changed-range` | Original RTL and `eco` | Mismatch only with `alarm` |
| `eco-kept-range` | Original RTL and `eco`. Both remove output `warn` | Prove 27 points. `alarm` is not included in comparison points |
| `detect-eco-wrong-gate` | RTL of `ALARM_AT=10` and `eco-wrong` (OR changed to AND) | Mismatch in `alarm` |
| `scan-shift` | `scan`, `scan_out`, and a delay line that delays `scan_in` by 8 clocks. `scan_en` fixed to 1 | No counterexample |
| `detect-scan-chain-break` | Perform the same check with `scan-break` (where `count[3]` directly takes `scan_in`) | Counterexample exists |

### Verify that removing the assumption yields a counterexample

`rtl-vs-scan-functional` is a proof under the assumption that `scan_en` is 0 in functional mode. If the assumption is too strong, anything can be proven. `diagnose-scan-unconstrained` requires that all eight flip-flops mismatch in the same comparison with only the assumption removed. It is confirmed that the assumption actually determines the comparison result, meaning the proof is not empty.

The functional-mode proof inherits the `scan_en=0` assumption. That `scan_en` is held at 0 during functional mode on the actual chip is verified outside the scope of this proof, through pin handling and test control circuit verification.

### An ECO that changes the specification must separate the changed scope from the retained scope.

In an ECO that changes the specification, "equivalence to the original RTL" does not hold. Therefore, the comparison is divided into three parts.

1. **Conformance with the new specification** (`eco-new-specification`): The post-ECO netlist matches the `ALARM_AT=10` RTL in all aspects.
2. **Changed scope** (`eco-changed-range`): Compared to the original RTL, mismatches occur only in `alarm` (and `warn` of the same net). This simultaneously verifies that the changes are actually applied and do not spread elsewhere.
3. **Kept scope** (`eco-kept-range`): When output `warn` is removed from both, the remainder matches the original RTL in all aspects. When `warn` is removed, the `alarm` flip-flop driving only it is eliminated by optimization. If `alarm` feeds back into another flip-flop, its effect survives and produces a mismatch. This also checks whether the logic intended to stay unchanged is truly independent of the modification.

ECO creates `count >= 10` with two gates of `count[3] & (count[2] | count[1])` and rewires the data input of the flip-flop of `alarm`. The old gates remain unloaded, as with wiring-layer-only ECO (39 cells). `eco-wrong` is a mistaken OR replaced with AND, becoming `count >= 14`.

## Requirements and goals

[Requirements catalog](requirements.json) has 5 requirements, and the goal is the 12 comparisons themselves. The runner reports `requirements` after checking that the comparisons in the plan match the catalog goals and have all passed.

| Requirement | Comparison |
| --- | --- |
| LEC-SYNTH | `rtl-vs-synth` |
| LEC-SCAN-FUNCTIONAL | `rtl-vs-scan-functional`, `diagnose-scan-unconstrained` |
| LEC-SCAN-SHIFT | `scan-shift`, `detect-scan-chain-break` |
| LEC-NEGATIVE | `detect-reset-polarity`, `detect-reset-value`, `detect-scan-miswire` |
| LEC-ECO | `eco-new-specification`, `eco-changed-range`, `eco-kept-range`, `detect-eco-wrong-gate` |

## Run the example

Use only Yosys. It works with the fixed version of [Shared formal verification procedure](../local-formal-common/README.md) (YoWASP version of Yosys). `--yosys` can specify the location. SBY and Z3 are not used.

```sh
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-lec-netlist/run.py --out artifacts/lec-netlist
python3 -m unittest discover -s examples/local-lec-netlist/tests -v
```

`--timeout` sets the timeout for each Yosys run in seconds. The default is 120 seconds. There is no distinction between smoke and nightly; the same 12 comparisons are executed each time. Locally, the total is 15 to 35 seconds.

## Evidence

| File | Description |
| --- | --- |
| `manifest.json` | List of planned checks, comparison definitions, synthesis scripts, and input SHA-256 |
| `tools.json`, `yosys-version.log` | Yosys version |
| `netlists/` | Synthesis and reset unfolding scripts and logs, JSON and Verilog for each netlist, `netlists.json` (chain order, flip-flops and aliases, Hash) |
| `<comparison>/compare.ys`, `compare.log` | Executed Yosys scripts and logs |
| `<comparison>/gold.v`, `gate.v`, `gate.json` | Wrapper and compared netlists |
| `<comparison>/equiv.json` | Circuit after proof. Source for reading comparison points. |
| `<comparison>/counterexample.vcd` | Counterexample from reset for a comparison expecting a mismatch. |
| `<comparison>/result.json` | Planned unproven points, actual unproven points, comparison points, bounded-check results, verdicts. |
| `summary.json`, `junit.xml` | 16 verdicts (tool, netlist generation, 12 comparisons, requirements, input unchanged). |

There are 17 self-tests. Verify netlist edits (scan insertion, miswiring, reset changes) and verdict rules without a tool. Verify that tests using Yosys fail for plans that "expect match despite mismatch," "expect mismatch despite match," "expect a different flip-flop," and "omit downstream outputs from the plan." A run where Yosys is not found results in failure, not detection.

## Verification scope

On 2026-11-20, all 16 checks (including 12 comparisons) and all 17 self-tests passed on macOS arm64 using Python 3.14 and YoWASP Yosys 0.70. Proof of 5 matches, detection of 6 mismatches (one of which is a diagnosis by removing an assumption), and 1 shift inspection. The generated `synth`, `scan`, and `eco` Verilog files compiled with the development version of Icarus Verilog 14.0, and I confirmed locally that there were no warnings with Verilator 5.052's default lint (not included in the evidence). RTL `verilator --lint-only -Wall` also has 0 warnings. This example has not been run on Linux.

The following items are outside the scope of this exercise.

- EQY is not included in the fixed version environment of **EQY is not used.**, so comparisons are made using Yosys core `equiv_*` and `miter`, `sat`. For partitioning and cross-checking of large circuits, there is another option called [EQY](https://yosyshq.readthedocs.io/projects/eqy/en/latest/quickstart.html). We do not run commercial equivalence checking tools.
- **The mapping is by name only.** State-machine re-encoding is disabled so the names survive synthesis. We do not handle optimizations that do not result in a one-to-one correspondence, such as retiming, state re-encoding, and flip-flop merging or duplication.
- **Scan insertion is a script for educational purposes.** This example does not cover production scan-insertion tools, scan cells, multiple chains, compression, lockup latches, or test-clock control. What we insert is a generic `$_MUX_`.
- **We do not use a cell library.** The design uses Yosys generic gates. Mapping to a production library, clock-gating insertion, and low-power cells are outside its scope.
- **States before reset are not compared.** The proof begins with the induction hypothesis that corresponding flip-flops matched in the preceding cycle. Bounded verification consists of 16 steps after applying a one-cycle reset from any state. Power-on initial values and X values in outputs before reset are not handled. Comparisons involving X are within the scope of [Post-synthesis netlist simulation](../local-gate-sim/README.md).
- **Shift verification is bounded.** verifies 8 flip-flops in 18 steps. [Internal scan and ATPG](../local-scan-atpg/README.md) covers test patterns that combine scanning and capture.
- Timing, physical wiring, and placement of spare cells used for ECO are out of scope.

## Primary sources

- [Yosys command documentation](https://yosyshq.readthedocs.io/projects/yosys/en/latest/cmd_ref.html): See the entries for `equiv_make`, `equiv_simple`, `equiv_induct`, `equiv_status`, `miter`, `sat`, `dfflegalize`, and `write_json`. The structure of the JSON-format netlist is in the `write_json` section.
- [EQY documentation](https://yosyshq.readthedocs.io/projects/eqy/en/latest/quickstart.html) describes a tool that extends the same approach to larger circuits. This example does not use it.
- The equivalence entry (SCOPE-EQUIVALENCE) in [Checking for gaps in the verification plan](../../docs/method/verification-gap-review.md) calls for fixing the reference and comparison designs, modes, initialization, and exclusions, and separating the scope of an ECO that changes the specification.
