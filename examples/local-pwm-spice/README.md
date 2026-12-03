# Comparing ADC sampling times after an RC-filtered PWM output

[日本語](README.ja.md)

Even when the same PWM is input to the RC circuit, the capacitor voltage changes within the period. In this example, the capture time is shifted from charging to discharging to verify how the ADC code changes. Use the RTL for [ADC triggering from center-aligned PWM](../local-pwm-adc/README.md) and [ADC conversion control](../local-adc-conversion/README.md) as is.

## Signal flow and timing

1. Observe the actual PWM output over all clocks in Icarus and verify that it matches the independently calculated PWM and trigger events. The clock has a 10µs period, and one PWM period is 16 clocks (160µs).
2. Convert the observed PWM to a piecewise linear voltage source with 0V/2.4V segments. Assuming each edge is at time T, the voltage source change begins at T and transitions to the new value with a 2 ns ramp. Solve the RC circuit with 1 kΩ and 47 nF/100 nF in ngspice.
3. At each clock time, convert the capacitor voltage calculated by ngspice to the nearest integer microvolt. Re-run the RTL with the same PWM settings and reproduce the voltage at that time in the ADC. The ADC captures after 2 clocks from startup and outputs the code after an additional 4 clocks. 1 LSB is 12500 µV.

SPICE time 0 is the rising edge of the first reset input line. The time handled by the ADC is expressed as the number of clocks elapsed from that point. What is read at T is the capacitor voltage immediately before charge/discharge begins due to the PWM update at that time. Provide the clock time as a breakpoint on the ngspice side, and fail if the solution at the specified time is not found. The initial voltage is 0V.

## Expected values and detected errors

- On every clock, compare the PWM output and the trigger event with the values expected at that point in the period. Derive the ADC code from the voltage at the time it should actually be sampled, and cross-check the resulting time and count.
- Derive the expected capacitor voltage from the ideal PWM value. Use the analytical solution for a linear input to a first-order RC circuit during the 2ns ramp section, and use the exponential response during the flat section. At every clock, the result must be within 0.5 mV of the ngspice reference, with both charging and discharging observed.
- For the same PWM waveform, startup with an up-count of 1 or 5 shall be compared. The two samples are taken at the equivalent of counts 3 and 7, respectively, 40 µs apart. It is required that the PWM waveforms of both cases match over all periods, and that the final conversion codes differ by 3 or more.
- Another test changes the duty cycle and ADC trigger position at the period boundary. Changes can be reproduced with the seed.
- Deliberately doubling the resistance fails `ANALOG_RC`. Replaying the voltage from one clock earlier to the ADC fails `ADC_CODE`. An error is determined to have been detected only if this label matches. Tool failures and CSV omissions are regression errors.

In the last PWM cycle of the standard test, the conversion code for a time constant of 47µs was 144 for early capture and 81 for late capture. For a time constant of 100µs, the values were 113 and 89. These are integer codes on an 8-bit conversion model equivalent to 3.2V. It reproduces the fact that results vary depending on the capture time even with the same duty cycle.

## Run instructions and output

Uses Python 3, Icarus Verilog, vvp, and [Fixed ngspice shared library](../../tools/ENVIRONMENT.md#ngspice-and-the-spice-co-simulation-example). Specifies `lsi-ngspice-config` created with the provided preparation script.

```sh
python3 examples/local-pwm-spice/run.py \
  --ngspice-config artifacts/toolchains/ngspice/install/bin/lsi-ngspice-config \
  --seed 42 --waves --out artifacts/pwm-spice-wave

python3 tools/run_regression.py --example local-pwm-spice --profile nightly \
  --tool-bin artifacts/toolchains/ngspice/install/bin --out artifacts/pwm-spice-nightly
```

Runs two types of time constants. Smoke tests use 12 PWM cycles and 1 duty-change seed; nightly tests use 24 cycles and 3 duty-change seeds. JUnit includes 15 smoke tests and 19 nightly tests, covering goals, fault injection, tool and source verification for each configuration.

- `rc47us/early/comparison.csv` and `rc47us/late/comparison.csv` allow comparison of PWM, startup, capture time, analytical solution, ngspice voltage, and ADC code. For example, read the voltage on the row where `sample=1` and check the result four rows later, where `adc_valid=1`.
- `plant.cir` is the generated circuit; `ngspice.csv` is the solution per clock time. Specifying `--waves` saves `pwm/trace.vcd` and `adc/trace.vcd`.
- [run.py](run.py) handles the execution plan and judgment; [solve.py](solve.py) handles ngspice execution; [model.py](model.py) handles expected values; [pwm_spice_tb.sv](tb/pwm_spice_tb.sv) handles RTL input and observation. [Requirements and goals](requirements.json) lists 3 requirements and 6 targets.

The execution scope is a unidirectional connection where ADC results do not return to the PWM. Evaluation of the ADC sample-and-hold circuit, input load, noise, and the power stage of a real PWM requires corresponding circuit models and measurements. Refer to [Run record](../../PROVENANCE.md#pwm-spice) for the executed tools and results.
