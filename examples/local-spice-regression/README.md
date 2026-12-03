# Automating SPICE regression verdicts

[日本語](README.ja.md)

This material determines pass/fail by comparing measured values with expected values, rather than by visual inspection of waveforms. An RC filter, inverter delay, and ring oscillator are simulated with a fixed version of ngspice under varying conditions, and judged by analytical values, recorded ranges, corner order, and Monte Carlo pass counts. Non-converging simulations, simulations that do not finish, waveforms that cannot be measured, and non-finite values must always be marked as failures.

**The transistor model is a level-1 model card created for this material. It is not an actual process design kit (PDK).** The numerical values for delay and frequency are from the material and do not represent actual process characteristics. The expected ranges are also values measured with this model and the fixed version of ngspice.

See [SPICE co-simulation procedure](../../docs/method/spice-cosimulation.md) for their role in the verification flow. An example of interleaving RTL and SPICE with synchronized timing is [RC circuits and SPICE](../local-spice-cosim/README.md), and an example of replaying SPICE results into RTL is [PWM and ADC](../local-pwm-spice/README.md). This example has no RTL.

## Topic

| Topic | Circuit | Quantities to measure | Source of expected values |
| --- | --- | --- | --- |
| RC filter | Apply a 1 V step to the resistor and capacitor | Voltage at all analysis points, the time to reach 50%, and the rise time from 10% to 90% | Equations (`1-exp(-t/RC)`, `RC·ln2`, `RC·ln9`) |
| Inverter delay | Single-stage CMOS inverter with 20 fF load | Propagation delay between the input and output 50% crossings (falling output `tphl`, rising output `tplh`), and output amplitude | Recorded range, two measurement methods, rough manual calculation |
| Ring oscillator | Five-stage inverter ring 10 fF load per stage | Period (average over 6 cycles) | Recorded range, two measurement types, ratio to stage delay |

There are three RC pairs (1 kΩ·100 nF, 47 kΩ·10 pF, 220 Ω·1 µF), with time constants from approximately 0.5 µs to 220 µs.

## Conditions (corners)

| Axis | Value |
| --- | --- |
| Process | `ff` (threshold −50 mV, gain ×1.15), `tt`, `ss` (threshold +50 mV, gain ×0.85) |
| Temperature | −40 ℃, 25 ℃, 125 ℃ |
| Power supply | 1.32 V, 1.2 V, 1.08 V |

There are three named corners. `fast` is `ff`, −40 °C, 1.32 V; `typ` is `tt`, 25 °C, 1.2 V; `slow` is `ss`, 125 °C, 1.08 V. Use these three settings to check the ranges and ordering (`fast` < `typ` < `slow`) for both the inverter and ring oscillator.

Inverters execute all 27 combinations of the three axes. Verify that the order of slower process yielding slower results and lower power yielding slower results holds for all 27 temperature and condition combinations.

Increasing temperature does not always change the delay in the same direction. In this model at 1.08 V, the rising-output delay at −40 °C is about 7% longer than at 125 °C. At 1.32 V, the falling-output delay is about 23% longer at 125 °C. As temperature rises, mobility decreases and the threshold also decreases; thus, at lower power, the threshold effect dominates. Among the 27 combinations, the slowest rising delay occurs at `ss`, −40 °C, and 1.08 V, not at the named `slow`. This example verifies both facts each time. Deciding that "high temperature is the slowest" and running only one SPICE corner will miss the worst-case conditions.

## Verdict

| Label | What to look for |
| --- | --- |
| `RC_TAU` | The RC waveform and the two times match the expression's value. |
| `MEAS_METHOD` | The ngspice `meas` and the value derived separately from the waveform match. |
| `INV_DELAY`, `RING_FREQ` | The delay and period fall within ±2% of the recorded values. |
| `INV_SWING` | The output swings across the full power supply range. |
| `INV_ESTIMATE`, `RING_STAGE` | The ratio to the hand-calculated estimate or stage delay falls within the specified range. |
| `CORNER_ORDER`, `CORNER_WORST`, `CORNER_INVERSION` | Corner ordering, the worst case across 27 combinations, and reversal of the temperature dependence |
| `SETTINGS_SENSITIVE` | Even with strict analysis settings, the results do not shift by 1% or more |
| `MC_YIELD`, `MC_REPRODUCE` | The number of Monte Carlo passes falls within the acceptance region The same results are obtained with the same seed |
| `SPICE_CONVERGENCE`, `SPICE_TIMEOUT`, `SPICE_MEASURE`, `SPICE_NONFINITE`, `SPICE_NETLIST`, `SPICE_FATAL`, `SPICE_ERROR` | Failure of the analysis or measurement itself |

### Compare with the analysis values (RC)

At every analysis point, compare the RC waveform with `1-exp(-t/RC)`. The maximum absolute difference must be at most 0.1 mV. The measured 50% crossing time and rise time each agree with the corresponding formula within 0.1%. The measured differences were approximately 3 µV in waveform and 0.0004% in time. Since the expected values are determined independently of ngspice, errors in tool settings or usage appear directly as differences.

### Comparison with recorded ranges (inverter, ring oscillator)

There is no closed-form solution for this transistor circuit. The expected values are those measured with a fixed version of ngspice and recorded in [`expected.json`](expected.json). This is a regression check. It confirms that it is the same as before, but not that it is correct. Therefore, the following three are combined.

- **Two measurement methods**: Compare the ngspice `meas` value with the value obtained by linear interpolation of the crossing time from the same waveform in Python (the difference is 0.1% or less). Typographical errors in measurement formulas are detected here.
- **Rough manual calculation**: Estimate the falling delay as "half the amplitude divided by the saturation current". Since the input slope, parasitic capacitance, and linear region are ignored, the measured value becomes approximately 1.5 to 1.7 times the estimate. The judgment criterion is 1.0 to 2.5 times. This is a sanity check to find errors in units or digits, and it works even if the recorded value itself is incorrect (in self-testing, we verify that it stops at `INV_ESTIMATE` when a value 10 times larger is recorded).
- **Ratio to stage delay**: Compare the ring period with "stage count × (`tphl` + `tplh`)" derived from the inverter delay of the same SPICE corner. Because load and input slew differ, the ratio is approximately 1.0 to 1.3, and the judgment range is 0.7 to 1.7.

The basis for setting the range to ±2% is the following measurement. I selected a value sufficiently wider than the behavior when analysis settings were changed, and narrower than errors in conditions and components.

| Items changed | Variation in measured values |
| --- | --- |
| Changed the maximum step from 5 ps to 1 ps, and the integration method to the trapezoidal rule (strict setting) | 0.6% in delay, 0.1% in period |
| Change the `reltol` relative error tolerance from 10^-4 to 10^-2 | Less than 0.01% In this circuit, the step upper limit determines the accuracy |
| Change the `slow` temperature from 125 °C to 85 °C | 3.1% in rise delay |
| Change the gain of the slow process from 0.85x to 0.88x | 3.0% |
| Increase the load of each stage of the ring by 10% | 5.0% in period |
| Increase inverter load by 15% | 8.7% |

Initially, the range was set to ±5%, but the errors in rows 3–5 of the table above were passed. Narrowed to ±2% and confirmed that all items fail (the additional errors introduced later).

The output amplitude is required to be 0.99 to 1.15 times the input amplitude. Slightly exceeding 1 is due to the input change coupling to the output through the gate-drain capacitance (measured as 1.06 to 1.09 times).

### Analysis settings

The default settings are `reltol` at 10⁻⁴, integration method Gear, and maximum step size 5 ps. For each of the RC inverter and ring, run even with strict settings (`reltol` is 10 to the power of -6, trapezoidal rule, time step 1 ps), and verify that the difference in measured values is 1% or less. If the results depend on the settings, stop here before comparing with the range.

## Do not treat failures as passes.

ngspice returns 0 even for terminated transient analyses. For `diagnose-return-code` in this example, verify each time that the circuit does not converge, the return value of the analysis command is 0, the message contains a record of termination, and the final time has not reached the scheduled end time. A check that considers only the exit status can incorrectly pass a truncated waveform using only the measurements available in its first portion.

The operator ([`solve.py`](solve.py)) checks the following in order for each job and sets the result to the first one that matches.

| Status | Result | Negative cases to verify |
| --- | --- | --- |
| Cannot read the netlist | `SPICE_NETLIST` | Uses a model name that is not defined |
| The message is truncated, or the final time does not reach the end time | `SPICE_CONVERGENCE` | Sets the iteration limit and tolerance to extreme values |
| The waveform contains non-finite values, or the measured value is non-finite | `SPICE_NONFINITE` | Measures the amplitude ratio (0÷0) in a circuit where the input does not change |
| No crossing, `meas` is not satisfied, no vector | `SPICE_MEASURE` | Stops the input and measures the delay |
| The worker does not finish within the time limit | `SPICE_TIMEOUT` | Limit one step to 10^-18 seconds to make the analysis non-terminating |
| The worker finishes without leaving results | `SPICE_FATAL` | Self-test (fake worker) |

Non-terminating analysis negative cases are terminated after 3 seconds When a measurement such as an amplitude ratio is undefined, return NaN. The checker treats that outcome as a failure.

In Monte Carlo, if any trial fails in analysis or measurement, that execution is marked as failed with a failure label A trial with an analysis or measurement error contributes neither a pass nor a fail to the statistical sample.

## Monte Carlo judgment: number of trials, interval, and probability of false failure

### What counts as one trial?

One trial consists of drawing one set of variations for a single inverter. The variations are five independent parameters: n-type and p-type threshold voltages (standard deviation 15 mV), respective gains (4% in log scale), and load (3% in log scale). All random numbers are drawn on the Python side and written to the netlist. ngspice random numbers are not used. With the same seed, the drawn values and analysis results are identical (`monte-carlo/reproducible` verifies that the drawn values match the results of solving the same 20 trials twice). The drawn values are retained in `draws.json` for each trial.

One trial passes if the average of `tphl` and `tplh` is 64.5 ps or less. The trials are independent and each has two possible outcomes, pass or fail, so the number of passes follows a binomial distribution.

### Reference pass rate

The reference is the result of 20,000 trials using a different random number sequence. 18,174 trials passed, yielding a pass rate of 0.9087. Since this value also has an error, take the 99.9% confidence interval (0.9018 to 0.9153, using the Clopper-Pearson method) and construct the acceptance region using the lower and upper bounds of the interval. The standard error of the reference value is 0.0020, about one eighth of the 0.0166 standard error for a sample of 300 trials.

There is no closed-form expression for the reference value. Since the reference itself is based on this model and these ngspice results, changing the model values requires recalculating the reference.

### Acceptance region

The one-sided probability of falsely rejecting a correct circuit must be at most 0.001. Pass if the number of passes is within the following range.

| Profile | Number of trials | Acceptance region for the number of passes | Probability of incorrectly rejecting at the reference pass rate | Pass rate at which rejection can be achieved with 99% or greater probability |
| --- | --- | --- | --- | --- |
| smoke | 300 | 254〜288 | 0.0004 | 0.792 or less, or 0.982 or greater |
| nightly | 1,000 | 872〜941 | 0.0001 | 0.845 or less, or 0.958 or more |

The acceptance region is calculated using the exact binomial distribution (normal approximation is not used). The upper side is also evaluated. This is because an excessively high pass count indicates a change in the model or specification values.

The report also includes the 99% confidence interval (Clopper-Pearson) for the observed pass rate. For seed 17 smoke, 274 out of 300 passed, with an interval of 0.863 to 0.950.

### Choosing the number of trials

- With 300 trials, it can detect a change where the pass rate drops to 0.79 (approximately a 10 mV shift in the threshold mean). It will miss small degradations up to about 0.85.
- At 1,000 trials, the test can detect a pass probability of 0.845 or lower. The error where the threshold standard deviation increases from 15 mV to 22 mV passes with 300 trials but fails with 1,000 trials (the additional error introduced later).
- As the change to be detected gets smaller, the required number of trials grows in inverse proportion to the square of that change. Since the analysis in this example takes one millisecond per trial, the number of trials can be increased. For heavy circuits, this determines the execution time.

### When the seed is changed

The default seed is 17, and the results are the same every time. When the seed is changed, even a correct circuit will fail with the probability shown in the table above. After creating the acceptance region, 300 trials identical to the smoke test were performed with 400 different seeds; the number of passes ranged from 257 to 286, with no results falling outside the acceptance region. The results of 1,000 trials with 100 seeds, identical to nightly, are in the "verification log."

## Run the example

Uses the shared library of the fixed version of ngspice. Preparation is in [Section on the ngspice of the execution environment](../../tools/ENVIRONMENT.md#ngspice-and-the-spice-co-simulation-example) Place `lsi-ngspice-config` into `PATH`, or pass it with `--ngspice-config`.

```sh
python3 examples/local-spice-regression/run.py --out artifacts/spice-regression-smoke
python3 examples/local-spice-regression/run.py --profile nightly --out artifacts/spice-regression-nightly
python3 -m unittest discover -s examples/local-spice-regression/tests
```

`--seed` is the Monte Carlo seed (default 17). Nightly performs 1,000 trials each for seed, seed+1, and seed+2, totaling three seeds. `--timeout` sets the time limit for one worker run (default 30 seconds). `--out` specifies a new directory.

ngspice loads [`solve.py`](solve.py) in a separate process. It sequentially solves multiple netlists in a single invocation, returning a result or failure label for each job. After an unrecoverable error, it fails all remaining jobs in the same process.

The output consists of `manifest.json` (plan, conditions, acceptance criteria, input hashes), `summary.json`, `junit.xml`, per-case directories (`jobs.json`, `results.json`, `solver.log`), representative waveforms (such as `inv-typ/waveform.csv`), and Monte Carlo `draws.json`.

JUnit reports 32 smoke cases and 34 nightly cases. The breakdown is: 1 ngspice installation check, 3 RC, 3 inverters, 3 ring oscillators, 2 SPICE corners, 3 configurations, 1 Monte Carlo (3 for nightly), 1 reproducibility, 12 negative cases, 1 return-value diagnosis, 1 requirement-and-goal determination, and 1 input-change check. Execution time is approximately 10 seconds for smoke (of which 3 seconds are spent aborting non-terminating analyses) and approximately 25 seconds for nightly.

There are 30 self-tests. The self-tests check threshold crossings, delay, period, undefined ratios, RC formulas, range boundaries, and hand calculations. Statistical checks cover the binomial distribution, both ends of the acceptance region, Clopper–Pearson intervals, and repeatable random draws. The tests also exercise netlists, one violation per rule, values at and just outside the acceptance interval, failed trials, abnormal worker exits, and the mapping of plans to goals. Actual ngspice runs cover smoke, matching runs with the same seed, a different seed, a missing tool, failure after shifting a recorded range by 3%, and the failure types workers report.

## Requirements and goals

| Requirement | Description | Goals |
| --- | --- | --- |
| `SPICE-RC` | Cross-check RC steps against expressions at all analysis points and two time points. | 4 |
| `SPICE-MEAS` | Consistency between two types of measurements and rough estimates. | 4 |
| `SPICE-RANGE` | Delay and period fall within the recorded range. | 2 |
| `SPICE-CORNER` | Three named SPICE corners, order, 27 monotonicities, and reversal of temperature direction. | 6 |
| `SPICE-SETTINGS` | Results do not change even when analysis settings are tightened. | 3 |
| `SPICE-MC` | Perform Monte Carlo with a fixed seed, judge using strict acceptance regions, and report intervals. | 3 |
| `SPICE-FAIL` | Do not pass convergence failures, timeouts, missing measurements, non-finite values, or unreadable netlists. Indicates that return values alone are insufficient | 6 |
| `SPICE-DETECT` | Detects errors in components, conditions, and processes with the expected labels | 6 |

8 requirements and 34 goals A goal is considered achieved when normal cases pass or negative cases fail with the expected labels

## Negative case

| Case | Error introduced | scheduled label |
| --- | --- | --- |
| `detect-rc-resistance` | Resistance doubled | `RC_TAU` |
| `detect-inverter-load` | Load is 15% higher | `INV_DELAY` |
| `detect-ring-stage` | Load quadrupled on just one ring stage | `RING_FREQ` |
| `detect-corner-supply` | Forgets to set the power supply of `slow` to 1.08 V (remains at 1.2 V) | `INV_DELAY` |
| `detect-corner-temperature` | Forgetting to set the `fast` temperature to −40 °C (leaving it at 25 °C) | `INV_DELAY` |
| `detect-yield-shift` | The threshold average is 20 mV high | `MC_YIELD` |
| `detect-yield-too-good` | The threshold average is 20 mV low (too many passes) | `MC_YIELD` |
| `detect-no-convergence` | A setting that does not converge | `SPICE_CONVERGENCE` |
| `detect-endless-analysis` | An analysis that does not end | `SPICE_TIMEOUT` |
| `detect-no-crossing` | The input does not move, making delay unmeasurable | `SPICE_MEASURE` |
| `detect-not-finite` | Measuring a ratio that cannot be defined | `SPICE_NONFINITE` |
| `detect-bad-netlist` | A model name that is undefined | `SPICE_NETLIST` |

A negative case fails the run if it passes unexpectedly or fails with any label other than the one specified. Relaxing the range tolerance to ±50% causes four negative examples to go undetected, resulting in a failed execution. Negative examples also verify that the judgment criteria themselves are not relaxed.

## Verification scope and limitations

- The model card is a self-made Level 1. The model omits short-channel effects, actual device capacitances, and correlations among variations. Numerical values cannot be applied to the actual process.
- The expected values for the inverter and ring are records measured with the same tool. Errors common to the tool and the model are visible only through rough manual calculations (with a width up to 2.5 times). Only RC is evaluated using expressions independent of the tool.
- The ±2% range applies to values on hand (macOS, Apple Silicon). This example has not been run on Linux. Even with the same fixed version of ngspice, the last digit of floating-point results may differ, so measured records are rounded to 6 digits. We do not believe that differences larger than the behavior change (0.6%) when settings are altered will appear in the OS, but we have not verified this.
- Only transient analysis is performed. DC operating point, AC, noise, `.step`, and `.alter` sweeps are not used. Netlists are regenerated for each condition.
- Temperature dependence is provided by ngspice's level 1 models. Which power supply experiences a temperature direction reversal depends on the values in this model.
- The Monte Carlo baseline is 20,000 trials. Local variation (per device) and global variation (per chip) are not separated. This example does not cover estimating tail probabilities such as one in a million.
- Negative cases of non-terminating analyses are stopped externally by the operator's process. The time limit within ngspice is not used.
- Termination is distinguished by relying on the text of messages returned by ngspice (e.g., "Timestep too small", "aborted"). Even if the version changes and the text changes, verification of the final time remains.
- Not cross-checked against section numbers of documentation for ngspice users (unmatched).

## Verification record

Executed on 2026-11-21 with macOS (Apple Silicon), Python 3.13, and a fixed version of ngspice (version in [`tools/ngspice.json`](../../tools/ngspice.json) of this repository, shared library). Not executed on Linux or kirimasim (this example does not use a simulator).

- smoke (seeds 17, 3, 99, 23) and nightly (`--timeout 60`, seeds 17–19) passed. For seed 17 Monte Carlo, 274 out of 300 runs and 908, 905, and 901 out of 1,000 runs passed.
- All 12 negative cases failed with the expected labels. The number of passing negative cases with the threshold shifted by 20 mV is 172 out of 300 runs and 554 out of 1,000 runs.
- 30 self-tests passed.
- Acceptance range verification: performed 300 trials each with 400 different seeds; the number of passes was 257–286 (0 items fell outside the acceptance range of 254–288). The number of passes from 1,000 trials each with 100 different seeds was 890–933 (0 items fell outside the acceptance range of 872–941).
- Measured values (`typ`): `tphl` 58.17 ps, `tplh` 64.47 ps, ring period 731.8 ps (approx. 1.37 GHz). `fast` is 36.74 ps, 41.21 ps, 390.3 ps; `slow` is 94.52 ps, 98.65 ps, 1,269 ps.

### Additional injected faults

Introduced one error each into the model values, netlist, measurements, and judgments in the working copy, and ran smoke tests.

| Injected errors | Smoke results |
| --- | --- |
| Reduced n-type gain from 220 µ to 200 µ | Failures (inverter, ring, SPICE corners) |
| Changed p-type threshold from −0.45 V to −0.47 V | Failed (same as above) |
| Increase the inverter load by 5% | Failed (same as above) |
| Increase the inverter load by 10% | Failed (same as above) |
| Change the input slew rate from 50 ps to 60 ps | Failed (same as above) |
| Change the `slow` temperature from 125 °C to 85 °C | Failed (`slow` inverter and ring) |
| Change the gain of the slow process from 0.85x to 0.88x | Failed (`slow`, 27 cases) |
| Increase the load of each stage of the ring by 10% | Failed (ring) |
| Increase the load on only one stage of the ring by 30% | Failed (ring) |
| Set the initial voltage of the RC circuit to 0.05 V | Fail (3 RC groups) |
| Measure the delay at 55% voltage instead of 50% | Fail (inverter, ring) |
| Change the range tolerance from ±2% to ±50% | Fail (4 negative cases are no longer detected) |
| Trust only the return value of the analysis (do not check the truncation and end time) | Fail (non-converging negative cases are no longer detected) |
| Increase the Monte Carlo upper limit from 64.5 ps to 66 ps | Fail (the number of passes exceeds the acceptance range) |
| Do not evaluate the upper side of the pass count | Fail (too many negative examples go undetected) |
| Change the standard deviation of the threshold from 15 mV to 22 mV | **Pass**. Not visible with 300 trials With 1,000 nightly trials, all three seeds fail (860, 855, 862 trials) |
| Change the `reltol` default from 10^-4 to 10^-2 | **Pass**. The measured value moves by less than 0.01% (the upper limit of the step determines the precision). |
| Do not count the point that exactly matches the reference voltage at the falling edge crossing. | **Pass**. In actual waveforms, the point never exactly matches the reference. Mark the self-test as failed. |

The smoke test detected 15 of the 18 injected faults. Of the remaining 3 items, 2 are errors that do not affect operation, and 1 is an error outside the resolution determined by the number of trials. In the first version (range ±5%, no negative examples above the pass count), 8 items passed. The range was narrowed to ±2%, negative examples with too many passes were added, and self-tests for the crossing boundaries were added, resulting in the above results.
