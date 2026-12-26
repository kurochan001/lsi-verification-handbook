# Closing a SAR ADC through a SPICE circuit with kirimasim-ams

[日本語](README.ja.md)

This example closes the loop of a successive-approximation (SAR) ADC between RTL and an analog circuit during a single HDL simulation. The SAR control logic is the RTL of [Validating a real-number model of a SAR ADC](../local-rnm-sar-adc/README.md). The sample-and-hold, the DAC and the comparator are a circuit that [kirimaspice](https://github.com/kurochan001/kirimaspice) solves while the HDL runs. The [kirimasim-ams](https://github.com/kurochan001/kirimasim-ams) VPI bridge connects the two.

The real-number model example takes a different approach. There, Python solves ngspice one clock at a time and replays the comparator answers to the RTL. Here, the analog and digital sides advance together, and every comparator answer comes from the circuit at the moment of the trial. The same testbench, circuit and bridge run on two hosts, [kirimasim](https://github.com/kurochan001/kirimasim) and Icarus Verilog, and the example compares their results bit for bit.

The checks cover four points:

1. The SAR logic gives the specified pins on every clock, with the loop closed through the circuit.
2. At a settled clock, the loop gives the ideal code for every code and on both sides of every threshold.
3. The voltages that the bridge records follow the closed-form RC responses, and at a clock too fast for the DAC to settle, the circuit gives the codes that a settling equation predicts.
4. Both hosts give the same pins, the same voltages and the same number of synchronizations.

All circuit values are fictitious values chosen for this course. No PDK or transistor model is used. The switches are ideal elements, and the comparator is an ideal threshold with a fixed delay.

## Circuit and connection

```mermaid
flowchart LR
    TB["Testbench<br>vector file"] -- "rst_n, start" --> SAR["sar_logic<br>(RTL)"]
    TB -- "vin_v (real)" --> BR["kirimasim-ams<br>VPI bridge"]
    SAR -- "d5..d0, sample" --> BR
    BR -- "above" --> SAR
    BR <--> SP["kirimaspice<br>S/H, DAC, comparator"]
    BR -- "dac_v, hold_v (real)" --> TB
```

- **SAR logic** ([`../local-rnm-sar-adc/rtl/sar_logic.sv`](../local-rnm-sar-adc/rtl/sar_logic.sv)): unchanged. On `start` it spends one cycle sampling, tries one bit per cycle from the most significant bit and asserts `done` for one cycle. A trial keeps its bit when the comparator answer `cmp` is 1.
- **Testbench** ([`tb/ams_sar_tb.sv`](tb/ams_sar_tb.sv)): reads one row per clock, applies `rst_n`, `start` and the input voltage at the falling edge, and checks every pin 1 ps after the rising edge. It records each voltage the bridge writes, with its time, as exact bits.
- **Circuit** (written by [`model.py`](model.py) for each run): the sampling switch is a current source controlled by `sample`, with a conductance of 1 mS, charging a 2 pF hold capacitor. The DAC is six binary-weighted resistors and a termination into a 2 pF load, which is 1 kΩ seen from the load. The comparator subtracts the DAC voltage from the held voltage and turns the sign into a digital value.

The bridge connects objects in the testbench scope by name. One-bit D/A inputs (`d5`..`d0` and `sample`) enter the circuit through digital-to-analog bridges. The comparator's analog-to-digital output is written to the `reg above`. `+ams_drive=Vin:vin_v` makes the `real` variable drive the input source, and `+ams_probe` writes two node voltages into `real` variables. kirimasim has no command-line parameter override, so the clock period and the SAR logic mutation are macros (`AMS_PERIOD_PS`, `AMS_MUTATION`), defined in the same way for both hosts.

kirimaspice stops a transient after ITL5 steps, 100,000 by default, and the pinned bridge adds a short step for many points ([kirimasim-ams #1](https://github.com/kurochan001/kirimasim-ams/issues/1), fixed after the pinned commit by [`b2d99281`](https://github.com/kurochan001/kirimasim-ams/commit/b2d9928158e9d717b6c866d868867bf2fbf34a09)). A nightly random run here has about 730,000 points, so `model.py` sets `.options itl5` to ten times the number of points plus 1,000. When the limit is reached, the bridge reports only `transient step failed; rollback before retry`, and the cause is in kirimaspice's own log line ([kirimasim-ams #2](https://github.com/kurochan001/kirimasim-ams/issues/2)).

| Value | Setting |
| --- | --- |
| Reference voltage, resolution | 1.024 V, 6 bits (one step is 16 mV) |
| DAC | 2 kΩ to 64 kΩ in binary weights and a 64 kΩ termination (1 kΩ Thevenin), 2 pF load, τ = 2 ns |
| Sampling | 1 mS switch, 2 pF hold capacitor, τ = 2 ns. A 1 TΩ resistor keeps the held node defined in the operating point |
| Comparator | Threshold 0 V on hold − DAC, 0.5 ns delay on both edges |
| Analog time step | 0.1 ns, fixed (`.tran 1e-10`) |
| Clock period | 20 ns (ten time constants, settled) and 4 ns (two time constants, unsettled) |

## Independent expected results

[`model.py`](model.py) holds the expectations, written without the testbench, the RTL or the solver.

- **Closed forms**: Between clock edges the circuit is linear, so the held input and the DAC output each relax exponentially towards a known target. The model keeps every half cycle as a segment with its starting voltages, so it can give both voltages at any time.
- **Pins**: The model writes the pins of each cycle from the specification of the SAR logic. Each trial's answer comes from the closed form at the instant it is formed, which is the rising edge minus the comparator delay.
- **Before the first edge**: The SAR logic has not been reset and its pins are unknown (X). A digital-to-analog bridge drives X as the midpoint of its levels, so the DAC starts at 0.504 V.
- **Margin**: Every compared decision is at least 1/8 step (2 mV) from the threshold in the model. Threshold inputs sit 3 mV on either side of each threshold. Random sequences draw a conversion again when one of its decisions would fall within the margin.
- **Fast clock**: At 4 ns the DAC has not settled when the comparator decides. The model keeps the mid-step input of every code whose decisions in the settling solution are all outside the margin. That gives 53 of 64 inputs, and 22 of their codes differ from the ideal code.

## Voltage tolerances

The bridge records every committed analog point, so the example compares about 600,000 voltages with the closed forms.

- **Every record (2.13 mV)**: After a corner, where a pin or the input changes, the solver takes one backward Euler step and then trapezoidal steps. The first step is off by about (h/τ)²/2 of the jump, which is 0.125% here. The largest jump is the input range including the outside points (1.124 V). With a factor of 1.5, plus a 20 µV floor, the bound is 2.13 mV.
- **Records that form an answer**: The last corner before a decision is the falling edge, half a cycle minus the comparator delay earlier. The startup error decays by e^(−age/τ) until then. The bound is 38 µV at 20 ns and 1.02 mV at 4 ns, both below the 2 mV margin.
- **Record time**: The bridge rounds the time an analog step reaches up to a whole tick (1 ps). A record for a decision instant can therefore carry the next tick. The pinned bridge does this even to a point on the `.tran` grid when rounding puts it just past a tick ([kirimasim-ams #1](https://github.com/kurochan001/kirimasim-ams/issues/1), fixed after the pinned commit). The example compares the records within one analog step of each decision instant, each with the closed form at its own tick.

The measured worst differences are 1.16 mV for the DAC and 1.22 mV for the held input over all records. At the decision instants the worst difference is 0.06 µV at 20 ns and 82 µV at 4 ns.

## Run the example

[Execution environment](../../tools/ENVIRONMENT.md#kirimasim-ams-and-the-mixed-signal-example) describes how to build kirimasim, kirimasim-ams and kirimaspice at their pinned commits. Add the `install/bin` of that build to `PATH` and run:

```sh
python3 examples/local-ams-sar-adc/run.py --out artifacts/ams-sar-smoke
python3 examples/local-ams-sar-adc/run.py --profile nightly --out artifacts/ams-sar-nightly
```

`--kirimasim-ams-config` names the configuration command, and `--iverilog` and `--vvp` name the Icarus executables. The default `--timeout` is 600 seconds per command. `--waves` also saves the digital waveforms of each run.

Smoke has 24 JUnit tests and nightly has 26. Nightly runs three random sequences of 400 conversions each, where smoke runs one of 60.

| Case | Host | Count | Description |
| --- | --- | --- | --- |
| `slow/codes-*` | both | 2 | 15 conversions at 20 ns: both ends of the range, outside it, and the thresholds where most bits change |
| `fast/settling-*` | both | 2 | The 53 predictable inputs at 4 ns |
| `slow/hosts-agree`, `fast/hosts-agree` | both | 2 | Same pin trace, same voltage records bit for bit in any order, same number of synchronizations and replays |
| `slow/fixed` | Icarus | 1 | 192 conversions: every code at mid-step, both sides of all 63 thresholds and both sides of the range |
| `slow/waveforms`, `fast/waveforms` | Icarus | 2 | Recorded voltages against the closed forms |
| `slow/random-seed*` | Icarus | 1 (nightly 3) | Random inputs, gaps, held `start`, input changes during and after sampling, and resets during a conversion |
| `slow/detect-mutation1`〜`7` | Icarus | 7 | SAR logic mutations, each detected by its planned label |
| `fast/detect-ideal-model` | Icarus | 1 | An expectation that ignores settling fails at the comparator (`AMS_CMP`) |
| `detect-netlist-error-*` | both | 2 | A broken netlist fails through the bridge's diagnostic |
| `coverage` | | 1 | All 26 goals reached |

There are also three checks: `toolchain`, `ams-installation` (an RC step response through the bridge against its exponential) and `source-freshness`.

The output directory holds `manifest.json`, `summary.json` and `junit.xml`. Each run's directory holds its vectors, netlist, pin trace (`trace.csv`), voltage records (`probes.txt`) and log. `kirimasim-ams-source.json` records the SHA-256 of every file of the installation used.

## Requirements and goals

[`requirements.json`](requirements.json) has 7 requirements and 26 goals.

| Requirement | Goals | Reached by |
| --- | --- | --- |
| `SAR-SEQUENCE` | 4 | `slow/fixed` (keep, drop, all zeros, all ones) |
| `SAR-HANDSHAKE` | 6 | `slow/random-seed*` (gaps, back-to-back, held `start`, reset, input changes before and after the end of sampling) |
| `LOOP-CODES` | 5 | `slow/fixed` (every code, both sides of the thresholds, both outside points) |
| `WAVEFORMS` | 3 | `slow/waveforms` |
| `SETTLING` | 3 | `fast/settling-*` and `fast/detect-ideal-model` |
| `HOSTS` | 2 | `slow/hosts-agree` and `fast/hosts-agree` |
| `BRIDGE` | 3 | No late A/D values in any run, and `detect-netlist-error-*` on both hosts |

## Judgment and its basis

| Verdict | Method | Value and basis |
| --- | --- | --- |
| SAR logic pins | Bit match on every clock | X fails (`SAR_UNKNOWN`) |
| Comparator answer | Match on every trial (`AMS_CMP`) | Checked before the pins: a different answer is analog, and a logic error shows in the pins that follow a matching answer |
| Recorded voltages | Within 2.13 mV of the closed form | See "Voltage tolerances" |
| Voltages that form answers | Within 38 µV (20 ns) or 1.02 mV (4 ns) | Startup error decayed since the last corner |
| Two hosts | Byte match of `trace.csv`, and the same records in `probes.txt` in any order | The bridge and the circuit are the same, so the digital scheduling must not change any value. The order of two records in one time step is not defined |
| Bridge | No `late` deposits, no `kirimasim-ams: error` line | The host can exit with 0 after a bridge error, so the log decides |

## Result

- **Settled clock (20 ns)**: All 192 conversions gave the ideal code, including 0 for −0.05 V and 63 for 1.074 V. The least model margin was 2.96 mV.
- **Fast clock (4 ns)**: All 53 kept inputs gave the code that the settling equation predicts. For 22 of them that code differs from the ideal one. For example, the inputs at the middle of codes 27 to 31 convert to 32. In the first trial the DAC rises from 0 V towards 512 mV and has reached only about 83% of that when the comparator decides, so the most significant bit is kept. An expectation that ignores settling fails at `AMS_CMP`.
- **Two hosts**: kirimasim and Icarus gave the same pins, the same 49,348 and 34,450 voltage records, and the same 25,130 and 17,321 synchronizations with 40 and 171 replays.
- **Bridge**: No run had a late A/D value. A netlist with a missing comparator node failed at time 0 on both hosts with the bridge's message, and both hosts exited with 0.

## Why kirimasim runs fewer cases

In kirimasim 0.4.0 and in the latest `main` (0.5.0), each VPI call that takes a handle searches every handle created since the start of the run. On `main`, each value write also scans every callback registered so far ([kirimasim #198](https://github.com/kurochan001/kirimasim/issues/198)). The bridge registers callbacks at every analog step, so the run time grows with the square of its length. With the same results, `slow/fixed` took 2.3 s on Icarus, 1,418 s on kirimasim 0.4.0 and 728 s on `main` (`8053b96f41c1`). #198 was closed on 2026-12-15. This example has not been measured with a kirimasim that has the fix. For now, kirimasim runs the threshold cases and the fast clock, and Icarus runs the full matrix. The two hosts share every check, so extending kirimasim's cases needs only a change to the plan.

## Mutations

The seven SAR logic mutations of the real-number model example are each detected by their planned label.

| Mutation | Description | Label |
| --- | --- | --- |
| 1 | Decide from the least significant bit | `SAR_DAC` |
| 2 | Finish without deciding the least significant bit | `SAR_READY` |
| 3 | Invert the comparator answer | `SAR_DAC` |
| 4 | Do not clear the previous result at the start of a conversion | `SAR_DAC` |
| 5 | Accept `start` during a conversion | `SAR_READY` |
| 6 | Give a result one cycle old in the `done` cycle | `SAR_RESULT` |
| 7 | Do not clear `busy` on reset | `SAR_UNKNOWN` |

## Verification scope and limitations

- **Circuit simplification**: The switches and the comparator are ideal. The model omits charge injection, clock feedthrough, noise, comparator offset and metastability. The reference and the input are ideal sources.
- **Fixed time step**: The analog side uses a fixed step of 0.1 ns, as the bridge requires. The example does not check other integration settings.
- **Inputs at a threshold** are not compared. Every compared decision keeps a margin of 1/8 step.
- **Pinned versions**: The toolchain uses the commits that the pinned job of kirimasim-ams CI tested together when this example was added, including kirimasim 0.4.0. Later on 2026-12-05 that job moved to kirimasim 0.5.0 and kirimaspice `60c52d5`, and the bridge fixed #1. This example has not been run with those commits yet. That job tests Icarus 13.0 with a patch; this example uses the repository's Icarus 14.0 development version, which gave the same results on the bridge's own SAR test.
- **kirimasim coverage** is limited by #198, as described above.

## Verification record

On 2026-12-05 the following were verified on macOS arm64 with Python 3.14, Icarus Verilog 14.0 (development version) and the pinned kirimasim-ams toolchain built by `tools/setup_kirimasim_ams.py`. This example has not yet run on Linux.

- Smoke (24 tests) and nightly (26 tests) passed, in about 21 and 30 seconds.
- 15 self-tests ([`tests/test_example.py`](tests/test_example.py)) and 6 tests of the installation record ([`tools/tests/test_kirimasim_ams.py`](../../tools/tests/test_kirimasim_ams.py)) passed.

Seven faults were planted one at a time in the generated netlist only, and smoke failed for each:

- A larger DAC load (3 pF): codes at 20 ns stay correct, and only `slow/waveforms` fails (150 mV) at that clock. At 4 ns the codes change (`AMS_CMP`).
- An inverted comparator, a reference of 1.0 V, a halved resistor in the least significant branch, a halved sampling switch conductance and a hold leakage of 10 MΩ: `AMS_CMP`.
- A comparator delay of 2 ns: codes at 20 ns stay correct, and the fast clock fails at `AMS_CMP`.
