# Triggering an ADC at a specified point in center-aligned PWM

[日本語](README.ja.md)

This tutorial creates an ADC conversion start event from the count position of center-aligned PWM. Following [Complementary PWM and dead time example](../local-motion-io/README.md), you can learn how to specify the sampling time using PWM. The ADC reuses the RTL and independent model from [Standalone tutorial](../local-adc-conversion/README.md). You can also refer to examples of PWM trigger settings on actual hardware.  [ADC trigger using TI ePWM](https://software-dl.ti.com/C2000/docs/C2000_driverlib_api_guide/f2838x/build/html/modules/epwm.html)

How the ADC code changes depending on the capture time can be confirmed in [SPICE exercise of passing PWM through an RC circuit](../local-pwm-spice/README.md).

## One-period rule

If `HALF_PERIOD=5`, the count values are `0, 1, 2, 3, 4, 5, 4, 3, 2, 1`. The period is 10 clocks, and the counter visits each endpoint, 0 and 5, exactly once per period. With the compare value set to 2, `adc_start` asserts only when the ascending count reaches 2. The ADC does not start when the descending count reaches 2. The ADC captures the voltage `ACQUIRE` cycles after accepting the start event.

- `cfg_duty` is 0 to `HALF_PERIOD`. 0 is always Low, and the maximum value is always High. For an intermediate duty setting d, the output is high while the counter is less than d. The high phase therefore lasts `2*d-1` clock cycles per period.
- `cfg_sample` ranges from 1 to `HALF_PERIOD-1`. Store the settings in shadow registers first, then apply both values together on the edge that starts the period. Valid settings at the same edge as the start of the period take effect from that period. Invalid values are rejected and `cfg_error` is output.
- `enable=0` suppresses the next ADC start, and the PWM goes Low at the next clock edge. The period count is reset to the initial position, and settings are retained. An ongoing ADC conversion continues and can be canceled by synchronous reset.
- The PWM period advances even while the ADC is processing the previous conversion or result. If the next trigger arrives while the ADC is still busy, the ADC rejects it and reports `overrun`. Even at 0% or 100%, if enabled, a trigger event is issued at the set position.

## Tests

Python determines the position within the period and the direction from the elapsed time remainder, and predicts the PWM output, enable setting, ADC trigger, and conversion result for each edge. The testbench checks the trigger event as seen by the ADC just before the edge. It checks the registered PWM and ADC outputs after the nonblocking assignments settle.

Verify the rising condition, falling suppression, simultaneous disable with the compare value, 0%/100%, simultaneous/mid-period/invalid settings, overrun while waiting for ADC results, cooperative reset during conversion, and setting changes with a seed. The mutants trigger on both the ascending and descending counts, apply a setting midperiod, trigger one count off, miss a new setting at a period boundary, or trigger while disabled.

## Running the example and reading waveforms

```sh
python3 examples/local-pwm-adc/run.py --out artifacts/pwm-adc-smoke
python3 examples/local-pwm-adc/run.py --profile nightly --seed 42 --out artifacts/pwm-adc-nightly
```

[pwm_adc_trigger.sv](rtl/pwm_adc_trigger.sv) implements PWM and trigger RTL, [pwm_adc_tb.sv](tb/pwm_adc_tb.sv) connects the ADC and checks its behavior, [model.py](model.py) supplies expected results, and [requirements.json](requirements.json) lists the four requirements and twelve coverage targets. The two configurations use periods of 16 and 10 clocks. JUnit reports 16 smoke tests and 20 nightly tests. Aligning `period16-boundaries/wave.vcd` with `level` and `up`, `active_sample`, `adc_start`, `busy`, and `result_valid` allows tracking the delay from which side the trigger occurred to when the value appears.

The runner and model self-tests are 9 items. Verifies that the trigger occurs once per carrier wave period, duty cycles of 0% and 100%, rejection of invalid settings, the ADC-side column matches the re-execution of the ADC model, plan names and labels, seed reproducibility, execution and evidence for all configurations, the exit code of `--demo-bug`, and that the testbench fails when the expected value is rewritten. The review on 2026-11-21 revealed that this example lacked self-tests, so they were added.

```sh
python3 -m unittest discover -s examples/local-pwm-adc/tests
```

PWM and ADC are connected with the same clock. Evaluation of the PWM power stage, gate driver, analog current waveform, and optimal sampling position is a separate check. Refer to [Run record](../../PROVENANCE.md#pll-adc-pwm) for the simulator used and the verification results.
