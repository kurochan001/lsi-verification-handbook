# ADC input sampling, quantization, and conversion completion

[日本語](README.ja.md)

Use a digital behavioral model of an 8-bit ADC to check which voltage is sampled, which code represents it, and when the code is returned. The ideal ADC [SPICE co-simulation example](../local-spice-cosim/README.md) encodes voltage at each control edge. In this material, request acceptance, input capture, and conversion completion occur on separate edges. A SPICE model is not required for execution.

## Conversion timing and code

Let T be the rising clock edge at which `start && start_ready` holds. Sample `vin_uv` on the rising edge `ACQUIRE` cycles after T. Another `CONVERT` cycles later, register both `result_valid` and the conversion code. With standard `ACQUIRE=2` and `CONVERT=4`, the voltage captured at T+2 becomes the result at T+6.

`vin_uv` is a signed input given in integer µV. This example saturates `floor(vin_uv / LSB_UV)` to 0–255. For `LSB_UV=1000`, 999 µV is 0, 1000 µV is 1, 254999 µV is 254, and 255000 µV or more is 255. Negative voltages become 0. This rounding and transition boundary are pedagogical specifications.

- `busy` indicates input capture wait and conversion wait. While the result is held, even though `busy=0`, the result buffer is occupied and `start_ready=0`.
- If a `start` is not accepted, the circuit asserts `overrun` on that edge and preserves the sample in progress or result being held. If result acceptance and a new start overlap, reject the new start if the result is held immediately before that edge.
- Accept the result when `result_valid && result_ready` holds. Hold the code and valid while `result_ready=0` holds.
- Discard the ongoing conversion and unaccepted result with a synchronous active-low reset. Verify that no old conversion completion occurs after deassertion.

## Tests

Python determines capture and completion deadlines using absolute cycle numbers and generates expected codes by binary-searching voltage transition boundaries. Do not replicate the RTL timer or integer division. The testbench observes acceptance immediately before the edge and checks results after NBA updates. X/Z values fail the test.

For each transition boundary of the eight-bit ADC, apply voltages on both sides, including values 1 µV away. Check negative inputs, out-of-full-scale inputs, and saturation at both limits. Apply different voltages at request, before and after capture, and upon completion. Also verify re-request during conversion and result wait, reset during capture wait, conversion, and result hold, and continuous operation with a seed.

The four faulty implementations capture the input too early, on the request edge, shift a voltage threshold by 1 µV, clear the result while it is waiting to be accepted, or overwrite it when a new request arrives while the converter is busy. The first two are detected by the expected code; the latter two are detected by comparing valid and the conversion progress.

## Running the example and reading waveforms

```sh
python3 examples/local-adc-conversion/run.py --out artifacts/adc-smoke
python3 examples/local-adc-conversion/run.py --profile nightly --seed 42 --out artifacts/adc-nightly
```

[adc_capture.sv](rtl/adc_capture.sv) contains the conversion model, [adc_capture_tb.sv](tb/adc_capture_tb.sv) the self-checking testbench, [model.py](model.py) the expected values, and [requirements.json](requirements.json) the three requirements and eight verification goals. Test with two configurations: capture/conversion set to 2/4 cycles and 1/1 cycle. The smoke/nightly JUnit counts are 14/18. In `acq2-conv4-boundaries/wave.vcd`, you can sequentially verify `start`, `vin_uv`, `sampled_code`, `busy`, `result_valid`, and `result_ready`.

There are 8 self-tests for the runner and the model. Cross-check the expected code against another calculation method (integer truncation and upper/lower limits), and verify the result timestamp, re-request and reset, plan name and label, seed reproducibility, execution and evidence for all configurations, the exit code of `--demo-bug`, and that the testbench fails when the expected value is rewritten. The review on 2026-11-21 revealed that this example lacked self-tests, so they were added.

```sh
python3 -m unittest discover -s examples/local-adc-conversion/tests
```

This model serves as a teaching tool for voltage codes and control. Settling, input load, noise, offset, gain error, and INL/DNL of the sample-and-hold circuit are evaluated separately using circuit models and measurement results.  [Analog Devices ADC static characteristic data](https://www.analog.com/media/en/training-seminars/tutorials/mt-010.pdf)

Refer to [Run record](../../PROVENANCE.md#pll-adc-pwm) for the simulator used and the verification results.
