# RC voltage control co-simulation with RTL and ngspice

[日本語](README.ja.md)

This is a closed-loop example that performs transient analysis of an RC circuit in the actual ngspice shared library and feeds the voltage back to the RTL controller on Verilator. The SPICE-side voltage source is changed by the RTL output, and the result is reflected in the next control input. Also see [Verification procedure](../../docs/method/spice-cosimulation.md) and [C++ reference model example](../local-cpp-reference/README.md).

## Circuit connection

```mermaid
flowchart LR
  accTitle: Closed-loop connection between SPICE and RTL
  accDescr: The RTL drive output is passed to an external voltage source, and the RC voltage analyzed by ngspice is quantized by an ideal ADC and fed back to the RTL.
  RTL["RTL hysteresis controller"] -->|&quot,drive&quot,| DAC["Ideal DAC connection in C++"]
  DAC -->|&quot,External voltage source callback&quot,| RC["Real ngspice R-C circuit"]
  RC -->|&quot,Voltage at the accepted solution point&quot,| ADC["Ideal ADC connection in C++"]
  ADC -->|&quot,ADC code&quot,| RTL
  RC --> CHECK["Cross-check with independent RC analytical solution"]
  RTL --> CTRL["Cross-check control rules for timing and counts"]
```

[plant.cir.in](plant.cir.in) is the circuit template. If `drive` is 1, connect the voltage source to the specified supply voltage; if 0, connect to 0 V, and charge/discharge the capacitor through the resistor. The controller turns ON if the ADC code is at or below the lower limit, turns OFF if it is at or above the upper limit, and holds the previous state if in between. It is OFF during reset or when enable=0.

![Connection of the RC circuit of Vdrive, Rplant, and Cplant, and the filtered voltage returned from the ADC to the RTL](../../docs/figures/spice-rc-loop.svg)

Solid lines indicate node connections of `plant.cir.in`; dashed lines indicate observation and control of the C++ connection points. The ideal ADC reading the voltage of `filtered` is not a circuit model of a real ADC with load or sampling window effects. R and C values are provided for each configuration in the table below.

| Configuration | ADC | R | C | Time constant |
| --- | --- | --- | --- | --- |
| `adc8-rc100us` | 8 bits | 1kΩ | 100nF | 100µs |
| `adc10-rc200us` | 10 bits | 2kΩ | 100nF | 200µs |

The control clock has a 10µs period, and the ADC reference is 3.3V. The ADC clamps to 0 to the reference voltage and rounds to the nearest integer. The DAC is an ideal voltage source, and the voltage at the connection point is observed from the SPICE solution.

## Time contract

Register all digital boundaries with `ngSpice_SetBkpt`. A callback receives each analysis point accepted by the adaptive SPICE solver. At boundary T, sample the voltage, convert it to an ADC code, apply the RTL rising edge, and then update the drive value for times after T. Do not process the voltage at time T by creating it from the new drive value at the same time T.

Even during digital reset, SPICE analysis and capacitor states continue. Do not forcibly replace analog voltages with 0 at reset. Use the synchronous API and run one process and one library per test.

## Environment and execution

Install Verilator 5.052, a C++17 compiler, Python 3.10 or later, and make. Follow [Installation of the fixed ngspice version](../../tools/ENVIRONMENT.md#ngspice-and-the-spice-co-simulation-example) to install ngspice. Target Linux and macOS.

```sh
# Only on the first run. Record the source version, compatible patches, and each build stage.
python3 tools/setup_ngspice.py --jobs 2 --out artifacts/toolchains/ngspice
export PATH="$PWD/artifacts/toolchains/ngspice/install/bin:$PATH"

python3 examples/local-spice-cosim/run.py --profile smoke --out artifacts/spice-smoke
python3 examples/local-spice-cosim/run.py --profile nightly --out artifacts/spice-nightly
python3 -m unittest discover -s examples/local-spice-cosim/tests -v

# Connect to common execution and evidence aggregation.
python3 tools/run_regression.py --example local-spice-cosim --profile nightly \
  --tool-bin artifacts/toolchains/ngspice/install/bin --out artifacts/spice-campaign
```

On macOS, PATH settings for Autotools and Homebrew versions of Bison and Flex are also required. For details, refer to the environment setup procedure. `--ngspice-config` allows separate placement, and `--cxx` and `--verilator` allow specifying executable files. Use a new output directory for each run.

Applies [Compatibility patch](../../tools/patches/README.md) to the initialization suppression API in ngspice 47. Cross-checks the hashes of the original code and the patch, and diagnoses the suppression in the configuration file and the actual RC analysis. Does not modify existing ngspice or user configuration files.

## Inspection and pass criteria

Execute normal closed loop, enable stop and reset, power supply voltage change, upper and lower limit change, and random control. Random tests are 192 observation points × 1 seed for smoke, and 640 observation points × 3 seeds for nightly. Fixed tests are not omitted.

- All adopted analog analysis points are cross-checked against the RC analysis solution for each interval. The absolute tolerance for voltage is 0.2 mV.
- The maximum analysis step is 1/20 of the control period, and the integration method is Gear. Timing at the digital boundary must agree within 1 ps.
- Cross-check the DAC actual voltage, ADC code, and RTL control output respectively.
- Cross-check the counts of planned observation points, reset specification points, enable-disabled points, and drive-value update points to prevent premature analysis termination and missed boundary conditions.
- Fully achieve [5 requirements and 15 targets](requirements.json) for each configuration. Detect the intended defects in two RTL types, circuit constants, ADC connections, and DAC connections using the planned checks, respectively.

Smoke tests have 25 judgments; nightly tests have 29 judgments. `checks` and `COUNT samples` are the counts of observation points where checks were completed at the digital boundary. `resets` is the count of observation points with reset specifications and differs from the pulse count. `disabled` is the count of enable-disabled points; `updates` is the count of drive-value update specifications. Actual analog analysis points, voltage source query counts, and maximum error are saved to `metrics.json`.

## Trace and scope

Each test's VCD records RTL signals, and CSV records SPICE voltage, analysis solution, DAC voltage, ADC, control output, and time. `clock_edge=1` indicates digital observation points, and 0 indicates analog analysis points. Save the circuit actually supplied in `vectors/configuration/test/plant.cir` and the control inputs in `vectors.txt`. Along with build, execution, coverage, and JUnit, `ngspice-source.json` cross-checks the actual library, API headers, version, and patch.

The target is the coordination among ideal R and C, ideal ADC/DAC interfaces, and digital control. PDK transistors, switching power supply stages, noise, jitter, metastability, PVT, and implementation delays are not included. It is not an example that verifies Verilog-AMS language features. The reachability goal is procedural functional recording, which is separate from RTL code coverage.
