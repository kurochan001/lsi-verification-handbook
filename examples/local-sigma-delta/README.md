# Evaluating a delta-sigma modulator and CIC with bit-exact checks and an SNR floor

[日本語](README.ja.md)

Write first- and second-order Delta-sigma modulators (1-bit quantization) in a Real-number model (RNM), downsample them with the [CIC decimator example](../local-cic-decimator/README.md) RTL, and evaluate the signal-to-noise ratio (SNR). Check all bit-defined outputs for exact agreement. Judge SNR against the upper and lower bounds derived from the formula's prediction and the recorded spread.

The modulator is an operational model written in `real` in SystemVerilog ([`tb/sd_modulator_rnm.sv`](tb/sd_modulator_rnm.sv)). Transistor circuits and SPICE are not used. The procedure for determining the applicable range by comparing the operational model with SPICE circuits is handled in [SAR ADC example](../local-rnm-sar-adc/README.md). This example focuses on evaluating performance when the output of that model is processed by a digital circuit. All numerical values are for the conditions of this handbook and do not represent the characteristics of actual product ADCs.

Details on how to distinguish between verification methods are in [Arithmetic datapath verification guide](../../docs/method/arithmetic-datapath-verification.md). The writing style that separates bit matching from allowable error follows [IIR filter example](../local-iir-biquad/README.md), and the writing style for statistical evaluation follows [Example of error correction](../local-fec-ber/README.md).

## Specification

### Modulator

The input is a 16-bit signed value divided by 2^15 (−1 or greater and less than 1). Each clock, the sign of the final integrator is determined as a 1-bit output `y` (+1 or −1), and then the state is advanced. When the state is exactly 0, it is +1.

| Order | State update | Noise transfer function |
| --- | --- | --- |
| First order | `s1 ← s1 + x − y` | `1 − z⁻¹` |
| Second-order | `s1 ← s1 + x − y`, `s2 ← s2 + s1 − 2y` (`s1` on the right-hand side is pre-update) | `(1 − z⁻¹)²` |

The only coefficients are 1 and 2, and the input code is divided by 2^15. Every state can therefore be represented as a fraction with denominator 2^15. Since the magnitude of the values stays within tens, rounding does not occur in double-precision floating-point. Therefore, the testbench's `real` and Python's `float` produce the same bit sequence on any computer. The self-test verifies this property.

The reset is asynchronous and returns the state to 0.

### CIC

Pass the modulator output as a 2-bit signed value (+1 and −1) to [CIC decimator RTL](../local-cic-decimator/rtl/cic_decimator.sv) every clock. Use the RTL without modification, changing only parameters. The decimation ratio is 32 (oversampling ratio 32), and the delay is 1. Set the number of stages to order + 1.

| Configuration | Order | Number of CIC stages | Width of the CIC output |
| --- | --- | --- | --- |
| `order1` | 1 | 2 | 12 bits |
| `order2` | 2 | 3 | 17 bits |

Even with inputs restricted to +1 and −1, the CIC integrator wraps on DC inputs or sufficiently long sequences. The CIC property that the result is correct if the final stage width is sufficient is documented in the original example's README.

## The judgment is divided into three.

1. **Modulator bit sequence**: The testbench compares the real-number model output every clock cycle with the Python model in [`model.py`](model.py) (`SD_BITS`).
2. **CIC output**: Compare the timing of `out_valid` (`SD_VALID`) and the output value (`SD_CIC`) against an integer model built from cascaded moving sums. A model with no integrator, comb, or word length, written differently from the circuit.
3. **SNR, idle tone, overload**: After the common runner finishes, [`run.py`](run.py) calculates these metrics from outputs recorded in the simulation log and adds the verdicts to `junit.xml` and `summary.json`. Also verify that the log window matches the model window at that time.

Items 1 and 2 are bit-matching, so any difference results in failure. Item 3 is a performance judgment; the basis for the upper and lower limits is described in the next section.

## Upper and lower limits of SNR and their basis

### Measurement method

The nominal input is a sine wave with an amplitude of 0.5. The frequency is set so that exactly 5 cycles fit into the 256 outputs after decimation (measurement window). Discard the outputs (stage count + 2) before the CIC moving sum is filled. The period matches the window exactly, so no window function is used.

Compare the signal bin power from the window's discrete Fourier transform (written using only the standard library) with the sum of the power of all bins other than the DC and signal bins. Harmonics are counted as noise.

### Theoretical formula

Quantization error is treated as white noise with power Δ²/12. Since the output is +1 or −1 with 1 bit, Δ = 2. When the out-of-band is cut by an ideal low-pass filter, the in-band noise power is the following value for an Lth-order modulator with oversampling ratio M.

`N = (Δ²/12) · π^(2L) / ((2L + 1) · M^(2L+1))`

The signal power is `A²/2`. With an amplitude of 0.5 and M=32, the first order is 35.72 dB and the second order is 58.10 dB.

### Linear prediction including CIC

The actual filter is a CIC, not an ideal low-pass filter. It slightly attenuates the signal and noise at the band edge, leaving some out-of-band noise. The remaining noise aliases into the band during decimation.

Shape the same white noise with the noise transfer function and the CIC response `|sin(πfM) / (M sin(πf))|^S`, then numerically integrate from −1/2 to 1/2. The noise power after decimation is the value of this integral. The signal is smaller by the amount of the CIC response. This prediction is 37.87 dB for first order and 63.20 dB for second order.

### Recorded envelope and margin

The white noise assumption does not hold, especially for first order. First-order quantization error is strongly correlated with the input and takes a periodic shape. Therefore, using only the model, the difference between measurement and prediction was examined for 150 conditions each (`model.recorded_envelope`). Conditions: amplitude 0.1 to 0.6 (up to 0.7 for first order), signal bins 3 to 31, phase is random.

| Order | Minimum of measurement minus prediction | Maximum |
| --- | --- | --- |
| First order | −0.36 dB | +8.54 dB |
| Second-order | −5.56 dB | +0.89 dB |

The upper and lower limits are obtained by adding this width to the prediction and further adding a 1 dB margin on both sides.

| Configuration | Theoretical formula | Prediction | Lower limit | Upper limit | Measurement |
| --- | --- | --- | --- | --- | --- |
| `order1` | 35.72 dB | 37.87 dB | 36.51 dB | 47.41 dB | 41.44 dB |
| `order2` | 58.10 dB | 63.20 dB | 56.64 dB | 65.09 dB | 60.03 dB |

This judgment does not involve probability. Since the modulator has no noise source, the SNR for the same input is the same value each time. Variation depends on input conditions, and the envelope records this variation. The self-test recalculates the envelope and verifies that it matches the recorded value. Changing the model changes the envelope, causing the self-test to fail.

The upper limit is also checked. Errors that miscalculate the SNR to make the signal appear larger cannot be found by the lower limit alone.

### Errors invisible to SNR alone

Many modulator errors leave the SNR within the upper and lower limits. The values calculated by introducing errors into the model with the same input are as follows.

| Fault | First order | Second-order |
| --- | --- | --- |
| None | 41.44 dB | 60.03 dB |
| Feedback coefficients (first-order: 0.5y; second-order: 1.5y to the second integrator) | 39.96 dB | 56.53 dB (0.1 dB below the lower limit) |
| When the state is exactly 0, decide -1 | 41.46 dB | 60.03 dB |
| Integrator leakage (0.99x) | 42.26 dB | 60.67 dB |
| Input gain (0.98x) | 42.30 dB | 60.01 dB |

All of them find bit sequence comparisons. In the short mutation sequences, mutation 2 first disagrees on the first clock. The other mutations first disagree 131 to 276 clocks after the input changes from zero to the maximum code. SNR is a performance metric and does not replace a correctness check of the circuit.

### When the circuit and the model have the same error

Conversely, there are errors that are not visible in bit matching but are found by SNR alone. Reducing the number of CIC stages by one in both the circuit and the model keeps all bits matching, but the SNR drops to 24.08 dB for first-order and 47.15 dB for second-order. Both significantly violate the lower bound. This is an example that violates the design rule that the number of CIC stages must be at least order + 1. The plan's `shared-fewer-stages` applies in this scenario; verify that the simulation passes and only the SNR check reports a failure.

## Idle tone and overload

### Idle tone

Apply a DC input (code 683, approximately 1/48 of full scale) and measure the largest non-DC bin of the window in dB relative to the full-scale sine wave bin (dBFS).

| Configuration | Measurement | Verdict |
| --- | --- | --- |
| `order1` | −41.5 dBFS | −50 dBFS or higher (verify that a tone appears within the band) |
| `order2` | −77.5 dBFS | ≤ −65 dBFS (verify that the tone is small) |

In a first-order modulator, the output becomes a periodic pattern for a DC input, and if the period is long, the tone falls within the band. In a second-order modulator, the tone becomes much smaller for the same input. The judgment values provide 8 dB and 12 dB margins for the measurement. The tone's position and magnitude vary depending on the DC value, and this judgment is a record for this single value.

### Overload

Apply a sine wave with an amplitude of 0.99, close to full scale. Also record the maximum absolute value of the last integrator's state within the window.

| Configuration | SNR | Maximum state | Verdict |
| --- | --- | --- | --- |
| `order1` | 38.64 dB | 1.984 | The peak state magnitude stays below 2, and SNR meets or exceeds the nominal floor of 36.51 dB. |
| `order2` | 36.95 dB | 66.717 | The peak state magnitude exceeds 10, and SNR falls below the nominal floor of 56.64 dB. |

The magnitude of the first-order state stays below 2 whenever the input magnitude is below 1. When the second-order state was measured by varying the amplitude in the prototype, it grew to 8.43 or less up to 0.9, 14.96 at 0.95, and 66.72 at 0.99 The decision threshold of 10 leaves a margin above the largest state magnitude measured at input amplitudes up to 0.9. This material does not verify whether the second-order modulator can be said to "diverge" What can be stated is that the state grows significantly with this input, and the SNR falls well below the nominal lower limit

## Architecture and plan

| Case | Type | Description |
| --- | --- | --- |
| `boundaries` | Normal | Start at zero (decision with the state exactly zero), maximum and minimum input codes, DC input that causes CIC wraparound, negative DC, a small alternating signal, reset mid-period, and a short sine wave |
| `sine-nominal` | Normal | Nominal sine wave. Used for SNR decision |
| `dc-idle` | Normal | DC. Used for idle tone decision |
| `overload` | Normal | Sine wave with amplitude 0.99. Used for overload decision |
| `random-seed*` | Normal | Sequence mixing hold, random, short sine wave, and reset. smoke: 2,000 lines × 1 seed; nightly: 6,000 lines × 3 seeds |
| `detect-mutation1`〜`8` | Mutation | The eight types in the next section. Execute with a short sequence starting from zero, containing only maximum and minimum values and a DC component where the CIC wraps around. |
| `shared-fewer-stages` | Diagnosis | When the number of CIC stages is reduced by one in both the circuit and the model. The simulation passes. |

Each input row specifies reset, the input code, the expected output bit, the expected `out_valid` and `out_data`, and the measurement-window marker for one clock cycle. The measurement window marker is applied from the line producing the first output of the window to the line producing the last output.

## Deliberate implementation faults

| ID | Location | Fault | Label |
| --- | --- | --- | --- |
| 1 | Modulator | Feedback coefficients (first-order: 0.5y; second-order: 1.5y to the second integrator) | `SD_BITS` |
| 2 | Modulator | When the state is exactly 0, decide -1 | `SD_BITS` |
| 3 | Modulator | Integrator leakage (0.99x) | `SD_BITS` |
| 4 | Modulator | Input gain error (0.98x) | `SD_BITS` |
| 5 | CIC | Saturates instead of wrapping (mutation 2 of the CIC example) | `SD_CIC` |
| 6 | CIC | Loses the comb delay (mutation 3 as well) | `SD_CIC` |
| 7 | CIC | The decimation phase is delayed by one sample (mutation 4 as well) | `SD_VALID` |
| 8 | CIC | Has one fewer stage | `SD_CIC` |

Items 5 through 7 use the `MUTATION` of the CIC example's RTL. The testbench misinterprets the numbers.

## Requirements and goals

There are 6 requests and 14 targets ([`requirements.json`](requirements.json)). Both configurations reach all targets with only normal cases.

| Requirement | Description | Goals |
| --- | --- | --- |
| SD-MOD | The modulator bitstream matches the model | `mod/plus`, `mod/minus`, `mod/zero-decision`, `input/max`, `input/min` |
| SD-CIC | The CIC output matches even after integrator wrapping | `cic/output`, `cic/positive`, `cic/negative`, `cic/wrap`, `cic/output-after-wrap` |
| SD-RESET | Reset restores state and history even mid-operation | `reset/midstream` |
| SD-SNR | The SNR of the nominal sine wave falls within the upper and lower limits | `snr/window` |
| SD-IDLE | The DC input tone matches the per-order criteria | `idle/dc` |
| SD-OVERLOAD | At amplitude 0.99, the second-order state grows and SNR degrades, while the first-order state remains below 2 | `overload/window` |

`cic/wrap` occurs when the testbench's 64-bit nonwrapping integrator value exceeds the range representable in the output word. The checker does not inspect the circuit's internal state. `snr/window`, `idle/dc`, and `overload/window` indicate that the testbench has witnessed the measurement window. The runner performs the judgment of the window values themselves after execution.

## Run the example

```sh
python3 examples/local-sigma-delta/run.py --out artifacts/sigma-delta-smoke
python3 examples/local-sigma-delta/run.py --profile nightly --out artifacts/sigma-delta-nightly
python3 -m unittest discover -s examples/local-sigma-delta/tests -v
```

Icarus Verilog is required. ngspice is not used. The default for `--timeout` is 30 seconds (the measurement case involves approximately 8,400 clock cycles of real-number calculations). The results remain in `snr.json` (SNR, tone, overload, and stage-count diagnostic values and upper/lower limits), in addition to the common runner's evidence.

JUnit reports 38 smoke cases and 42 nightly cases. For each configuration, there are 14 cases (16 for nightly), 1 requirement/goal judgment, and 4 post-execution judgments (`snr-nominal`, `idle-tone`, `overload`, `shared-fewer-stages`). The JUnit name for the check is `<configuration>-check-<check>`, designed not to overlap with the simulation case name (e.g., `order1-overload`). In the first version, names overlapped, preventing the integrated runner from determining which JUnit case to assign to the summary item, resulting in a failure.

## Verification scope and limitations

- The modulator handles only first-order and second-order 1-bit quantization. It does not handle multi-bit quantization, higher-order configurations, or continuous-time modulators.
- The real-number model (RNM) does not include thermal noise, clock jitter, finite integrator gain, or comparator offset. The SNR value includes only quantization noise.
- The upper and lower envelopes are records of 150 conditions in the model. The checks do not extend to amplitudes above 0.7 for the first-order modulator, amplitudes above 0.6 for the second-order modulator, or frequencies outside the tested window.
- The theoretical formula and linear prediction are those written in this material and have not been cross-checked against the formulas in the literature.
- The idle tone is recorded at a single DC value.
- The CIC uses `in_valid` in only one way, always as 1, except during reset. Inputs with cycles that are not accepted are handled by the CIC example.
- It has not been executed via Linux, kirimasim, or the integrated runner.

In the pre-check with kirimasim, the testbench's `wire real` was rejected as "`real` cannot be a net type". IEEE 1800 limits built-in net data types to four-state integral types and their arrays and structures. A `real` net requires a user-defined `nettype` (6.7.1). Section numbers have not been cross-checked against the main text). I did not notice because Icarus accepted it as an extension. We changed the `real` variable to use one continuous assignment and verified that the example passed on both Icarus and kirimasim. Not a bug in kirimasim, so no report was filed.

## Verification record

On 2026-11-21, verified the following with Python 3.13 and the Icarus Verilog 14.0 development version.

- smoke (seeds 17, 3, 100) and nightly (seed 17, `--timeout 60`) passed. JUnit: 38/42 cases; both configurations met the target of 14/14; mutations: 8 types detected with the expected labels in both configurations, totaling 16 cases. The SNR, tone, overload, and stage-count diagnostics passed at the values in the table above. smoke takes about 4 seconds; nightly takes about 6 seconds. `manifest.json` is 8.9 MB for smoke and 12 MB for nightly. Before the mutation cases were split into shorter sequences, the smoke manifest occupied 12 MB.
- All 17 self-tests passed (about 23 seconds, including one smoke run). The self-tests recompute the envelope and verify the state denominator of 2^15, the noise transfer function, agreement between the two CIC models, SNR and tone calculations, and the measurement-window markers. Negative cases include a window that differs from the model, excessive noise, failure of the state to grow under overload, excessive first-order state, a short window, and SNR that stays high despite the wrong stage count.
- The CIC configuration used in this example (`IN_W=2`, `RATE=32`, `STAGES=1`, `2`, `3`) produced zero warnings with Verilator 5.052's `--lint-only --Wall`. There were zero candidates for `check_tb_races.py`.
- Separate from existing mutations, 12 small errors were introduced into a working copy and subjected to smoke testing. The injected errors affect the CIC RTL in five cases, the modulator model in four, the testbench in two, and a verdict formula in one.
  - The normal cases failed on nine mutations, with labels `SD_CIC`, `SD_VALID`, or `SD_BITS`: adding in the comb stage, changing the decimation ratio to 31, outputting the preceding stage, retaining the comb delay on reset, adding the updated `s1` to the second integrator in second-order mode, deciding from the sign of `s1` in second-order mode, retaining `s2` on reset, inverting the input sign, and passing −1 to the CIC as −2.
  - One case (counting the window output count as one less) failed to reach the target `snr/window` and failed the requirement/target judgment.
  - One mutation survived: the CIC integrates even on cycles when `in_valid` is 0. In this example, `in_valid` is always 1 except during reset, and the integrator is held at 0 during reset, so there is no difference in behavior.
  - One (counting the DC bin as noise in the SNR calculation) remained passing in smoke tests. This is because all measurement windows have means close to 0, and the differences are negligibly small. Since this was an error in the judgment formula, a test verifying SNR with a composite signal including DC was added to the self-test, and it was confirmed that this error results in -2.5 dB (correctly 40 dB), causing a failure.
