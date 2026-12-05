# SPICE and RTL co-simulation

[日本語](spice-cosimulation.ja.md)

Verify the relationship between the analog circuit response and digital control by feeding results back and forth. [Example of RC voltage control execution](../../examples/local-spice-cosim/README.md) runs the ngspice shared library, the C++ connection layer, and the RTL on Verilator within the same host program.

In [ngspice shared library API](https://ngspice.sourceforge.io/shared.html), the caller can pass the circuit, control the analysis, and receive the results. This example uses callbacks for the external voltage source and analysis points. The circuit equations are solved by ngspice, and the C++ RC analytical solution is used for cross-checking the results.

![An RC circuit connecting an ideal voltage source to a resistor and capacitor, and the feedback path of control by the ADC, RTL, and DAC](../figures/spice-rc-loop.svg)

The solid lines in the figure represent connections in the circuit template, and the dashed lines represent value exchange via C++. Map ground 0 to nodes `dac` and `filtered`, then verify the contracts at the following times.

## Define the boundary first

| Boundary | Contracts in this example | Perspectives to add in actual projects |
| --- | --- | --- |
| Timing | Control period 10µs, boundary detected at SPICE's adopted analysis points | Clock phase, delay, jitter, different rates |
| Digital to analog | Ideal DAC at 0V or specified supply voltage, held from immediately after the boundary | Output resistance, rise, saturation, level conversion |
| Analog-to-digital | Ideal ADC with 3.3V reference, nearest rounding and range clamping | Sample window, comparator, noise, metastability |
| Reset | Clear RTL state, continue R and C states | Power-off, discharge path, reset propagation |
| Numerical error | Gear method, maximum time step 0.5 µs, absolute error within 0.2 mV | Convergence, time step variation, PDK, PVT, AC noise analysis |

Register digital clock boundaries with `ngSpice_SetBkpt`. Use `SendData` to receive only accepted solver time points and `GetVSRCData` to return the drive values from the RTL. Do not advance the RTL clock during Newton iterations or for rejected analysis points.

```mermaid
sequenceDiagram
  accTitle: Order of analog observation and digital update
  accDescr: Perform transient analysis with the old drive up to boundary T, convert the voltage to ADC, update the RTL, and then pass the new drive to the next time interval.
  participant S as ngspice
  participant C as C++ connection and inspection
  participant R as RTL
  S->>C: Adopted voltage at boundary T
  C->>C: Compare RC analytical solution and DAC voltage
  C->>R: ADC code, settings, and clock
  R-->>C: New drive
  C->>C: Compare control rules and ADC code
  S->>C: Query voltage sources after T
  C-->>S: Voltage converted from the new drive
```

This order reflects control derived from observations at time T to after T. The analog-side time step must be finer than the control cycle; aligning time, units, and update order is important.

## Decouple expected values from connection failures.

In an RC circuit, the endpoint voltage of the interval where the input is held constant can be calculated with `Vnext = Vin + (Vprev - Vin) * exp(-dt/(R*C))`. This example compares the analytical solution with all accepted points returned from SPICE. Use the specification's set values for the reference model's R and C; do not read back the netlist of the design under test to align expected values.

Check the ADC conversion rule, hysteresis control, and actual DAC output voltage separately. Inject errors in RTL control, circuit constants, and ADC/DAC disconnections, and verify that each fails in the planned checks. Distinguish between numerical mismatches, connection mismatches, and failures to start the analysis engine.

## Reset and termination conditions

Even when the RTL is reset, the capacitor charge does not necessarily disappear immediately. This example continues the same transient analysis and resumes control from a state where the voltage is maintained. Reinitializing the analog circuit at each reset could mask reset defects, so the example keeps the transient analysis running.

Verify that all planned clock boundaries are reached, the final analysis time, the number of analog analysis points, and the number of queries to the external voltage source. Do not consider completion based solely on visual inspection of waveforms; move tolerance, planned count, and control rules to automated determination.

## Scope and introduction

This example is a textbook using a linear RC circuit and an ideal converter. Do not treat this as verification results covering transistor-level circuit behavior, real-device nonlinearity, or PVT. When adding devices, review model usage conditions, simulation convergence, reference data, and acceptable numerical error margins.

Refer to [Fixed ngspice procedure](../../tools/ENVIRONMENT.md#ngspice-and-the-spice-co-simulation-example) for introduction and [Patch notes](../../tools/patches/README.md) for version and initialization compatibility fixes. We also verify startup methods that do not load user settings using the actual API.

## SPICE example added on 2026-11-21

Five examples use a pinned version of ngspice. All model cards and Liberty files are synthetic examples written for this repository. No real PDK is used.

| Example | What to verify | Criteria for judgment |
| --- | --- | --- |
| [Validating a real-number model of a SAR ADC](../../examples/local-rnm-sar-adc/README.md) | To what extent the real-number model may be used. Missing output codes caused by capacitor mismatch, and insufficient settling at high clock rates | Compare the ADC output codes and voltages from the exact calculation, the real-number model, and ngspice. Predict the allowable period with an equation and verify by sweeping |
| [Automated pass/fail checks for SPICE regressions](../../examples/local-spice-regression/README.md) | A method for evaluating analysis results as regressions each time | Compare the RC circuit with the analytical result. For the inverter and ring oscillator, check the recorded ranges and agreement between two measurements. Also check corner ordering and the Monte Carlo acceptance region. |
| [Relating Liberty timing to SPICE](../../examples/local-liberty-vs-spice/README.md) | Source of delay, setup, and hold values used by STA | Criteria for pass/fail of binary search (delay degradation), monotonicity with respect to transition time and load, and matching with equations |
| [Supply ramp and power-on reset](../../examples/local-por-sequence/README.md) | Supply startup, momentary voltage dips, and power cycling, together with synchronous deassertion of the RTL reset | Cross-checking detection delay, reset pulse width boundary, and minimum pulse width against analysis values, and passing detection output events to the RTL |
| [I²C open-drain signaling and sampling time](../../examples/local-i2c-open-drain/README.md) | Does the bus voltage rise through the pull-up resistance and bus capacitance in time for RTL sampling? | Cross-check the SDA voltage against the exponential equation for each interval, pass the time it exceeds the threshold to the RTL, and compare the captured value |

All five examples fail if analysis does not finish or converge, a measurement cannot be taken, or a measured value is nonfinite. Since ngspice may return exit code 0 even for terminated transient analyses, do not judge based on the return value alone; examine the final time and messages Re-solve with different solver settings (maximum step, integration method, `reltol`) and verify that the results fall within the tolerance

## Closing the loop inside the HDL run with a VPI bridge

The examples above advance the analog side and the RTL in separate steps: C++ or Python decides when each side runs, and values pass between them at clock boundaries. [The SAR ADC closed through a SPICE circuit](../../examples/local-ams-sar-adc/README.md) takes a different route. The [kirimasim-ams](https://github.com/kurochan001/kirimasim-ams) VPI bridge runs a [kirimaspice](https://github.com/kurochan001/kirimaspice) transient analysis inside the HDL simulator, so the HDL scheduler decides the order of events.

- **Time**: The analog side advances one fixed step ahead of the HDL. When a D/A input changes before that step ends, the bridge rolls the step back, solves up to the change and goes on with the new value. An A/D crossing reaches the HDL after its own delay. The `+ams_stats` line counts the synchronizations, the replays and any late A/D value.
- **Connection**: The circuit and the HDL meet only at named objects in one scope: one-bit D/A inputs, A/D outputs written to a `reg`, `real` variables that drive sources and `real` variables that receive node voltages. Name and width errors are found when the run starts.
- **Ending and errors**: The analog stop time ends the HDL run. After a bridge error the host may still exit with 0, so the runner reads the log for the bridge's diagnostic.
- **Hosts**: The bridge uses only standard VPI, so the same testbench and circuit run on kirimasim and on Icarus Verilog. Bit-for-bit agreement between the two hosts separates scheduling differences from circuit results.

Expected values still come from closed forms that do not read the netlist. The fixed step and the backward Euler step after each corner set the voltage tolerances. The example derives them from the step and the time constants.
