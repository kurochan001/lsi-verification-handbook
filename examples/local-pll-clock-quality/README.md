# Measuring PLL output pulse width, period, and jitter

[日本語](README.ja.md)

Even if the PLL clock advances and `LOCKED` is High, short pulses or period shifts may occur. In this exercise, a testbench-generated PLL clock drives the existing [Lock and stop monitoring circuit](../local-pll-recovery/README.md). An independent check uses the times of its clock edges to decide pass or fail.

## Measurement rules

The first rising edge within the set measurement interval is taken as the reference time R₀. If the rising edge is Rᵢ, the falling edge is Fᵢ, and the nominal period is P, each metric is as follows.

- The High width is Fᵢ − Rᵢ, and the Low width is Rᵢ₊₁ − Fᵢ. By measuring the widths separately, it is possible to detect cases where the period remains constant but only the High or Low width becomes short.
- The period pᵢ is Rᵢ − Rᵢ₋₁. Verify that the difference from the nominal period P is within 800 ps.
- TIE (Time Interval Error) is Rᵢ − (R₀ + i × P). Verify that the difference from the ideal time advanced at the nominal period starting from the first edge is within 1000 ps. Errors accumulated due to frequency deviation are included in this judgment. Period fitting to the waveform is not performed.
- The difference between adjacent periods is pᵢ − pᵢ₋₁. Verify that the absolute value is within 1200 ps. Detects cases where the difference is too large, even if the two periods are individually within tolerance.

The two configurations have nominal periods of 20 ns and 34 ns. The minimum width of either phase, high or low, is 8 ns in the first configuration and 13.5 ns in the second. Time precision is 1 ps. Values exactly on the limit pass. These are values from the instructional material.

## Startup and measurement interval

Monitors lock and stop using a 10 ns clock that operates continuously. At startup, set `LOCKED=0`, and verify that the downstream remains in reset even when a short pulse is applied. Start the measurement interval after providing sufficient normal edges. Within the interval, also verify that `LOCKED`, `clock_permit`, and `work_reset_n` are High and the stop notification is Low.

The measurement instrument does not use the Low/High specified values in the stimulus table, but uses actual simulation edges and `$time`. Cross-check the interval's rising/falling edges and all stimulus rows; do not pass results where measurement was interrupted midway. The first rising edge establishes the reference. Low-pulse widths and periods before it are excluded.

## Self-judgment and error cases

The positive directed test passes at each exact limit, including the minimum high and low pulse widths and the upper bounds on period, TIE, and the difference between successive periods. In seed-based tests, vary the rising offset and pulse width within a safe range. The following five reach different checkers for each configuration.

1. Shorten only the High width by 1 ps below the minimum value. The judgment is `PLL_SHORT_HIGH`.
2. Shorten only the Low width by 1 ps below the minimum value. The judgment is `PLL_SHORT_LOW`.
3. Generate a period that is 801 ps longer than the nominal period. The judgment is `PLL_PERIOD`.
4. Increase the period by 250 ps each time to shift the phase. The period and cycle-to-cycle checks pass. The 1250 ps time interval error trips `PLL_TIE`.
5. Apply a period of nominal period + 700 ps immediately followed by a period of nominal period − 700 ps. Individual periods are within tolerance, but the adjacent period difference of 1400 ps becomes `PLL_CYCLE_STEP`.

In all error cases, maintain lock, operation enablement, and downstream reset deassertion until the detection point. Require a nonzero exit with the expected failure label. Tool errors and timeouts do not count as detections.

## Run instructions and output

It can be executed from the repository root using Python 3, Icarus Verilog, and vvp.

```sh
python3 examples/local-pll-clock-quality/run.py --out artifacts/pll-quality-smoke
python3 examples/local-pll-clock-quality/run.py --profile nightly --seed 42 --out artifacts/pll-quality-nightly
python3 examples/local-pll-clock-quality/run.py --configuration p20ns --demo-bug 4 --out artifacts/pll-tie-demo
```

Since the last command also adds errors to normal verification inputs, an exit code of 1 is the expected result. The smoke/nightly JUnit reports contain 16/20 items. Verify [3 requirements, 7 observation targets](requirements.json) for each configuration. [run.py](run.py) performs regression, [model.py](model.py) provides clock stimulus, and [pll_clock_quality_tb.sv](tb/pll_clock_quality_tb.sv) performs measurement and cross-checking.

There are 8 self-tests for the runner and the model. Recalculate five quantities from the stimulus pulse width to verify that normal stimuli exactly meet each upper limit, each anomaly exceeds the targeted upper limit, short pulses fall outside the measurement interval, planned names and labels are correct, seed reproducibility holds, all configurations are executed with evidence, and the exit code of `--demo-bug` is confirmed. A period anomaly (+801 ps) results in a 1202 ps difference with the next period, and the testbench reports it as a period violation first. The review on 2026-11-21 revealed that this example lacked self-tests, so they were added.

```sh
python3 -m unittest discover -s examples/local-pll-clock-quality/tests
```

`p20ns-boundaries/wave.vcd` includes `pll_clk`, `measure`, `clock_permit`, and `work_reset_n`. Next to the waveform, `wave.vcd.edges.csv` records measured time, High/Low width, period, TIE, and adjacent period difference in ps. On a rising-edge row, `pulse_ps` is the duration of the preceding low phase. On a falling-edge row, it is the duration of the preceding high phase. Period, TIE, and adjacent period difference for unmeasured items are 0. In `p20ns-detect-phase-drift/simulation.log`, you can check the values at threshold exceedance and each state.

Clock disturbances are provided by the testbench. Phase noise, RMS jitter, electrical edges, post-implementation timing, and on-chip measurements of the actual PLL are separate verifications. Refer to [Run record](../../PROVENANCE.md#pll-clock-quality) for the tool version and execution results.
