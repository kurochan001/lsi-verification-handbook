# Checking CIC decimator width and wraparound against an exact integer model

[日本語](README.ja.md)

A CIC (Cascaded Integrator-Comb) filter lowers the sample rate using only cascaded integrators and comb filters, without multipliers. Three points are easy to get wrong in verification.

- **Register width**: The maximum output amplitude is the input amplitude multiplied by (ratio × delay) raised to the number of stages. If one bit is missing, the result is corrupted only for inputs near the maximum amplitude.
- **Integrator folding**: Because the integrator continuously adds DC, it will always overflow. The calculation relies on two's-complement wraparound giving the correct final result as long as the final width is sufficient. Saturation causes corruption.
- **Decimation phase**: Even if the output sample index is off by one, many inputs produce plausible values.

This example checks a small CIC decimator for bit-exact agreement with an exact integer model whose structure differs from the circuit. No tolerance is allowed in the judgment. [Fixed-point FIR example](../local-dsp/README.md) handles fixed-point rounding and saturation. See [Arithmetic verification guide](../../docs/method/arithmetic-datapath-verification.md) for their role in the verification flow.

## Specification

[`cic_decimator.sv`](rtl/cic_decimator.sv) contains `STAGES` integrator stages, decimation by `RATE`, and `STAGES` comb stages whose differential delay is `DELAY` output samples. The input is a signed 8-bit value (`IN_W`).

| Signal | Behavior |
| --- | --- |
| `in_valid` and `in_data` | In a clock cycle where `in_valid` is 1, one sample is received. There are no cycles in which reception is not possible (no backpressure). `in_data` in cycles where `in_valid` is 0 is not used. |
| `sync` | Resumption of synchronization. Discard the history (integrator and comb delay) and make the next received sample the first in the period. Samples issued in the same cycle are not received and are discarded. |
| `out_valid` and `out_data` | After resumption, output one sample for every `RATE` received samples. On the cycle after receiving the `RATE`th sample, assert `out_valid` for one cycle. `out_data` is meaningful only on cycles when `out_valid` is 1 |
| `rst_n` | Asynchronous reset. Reset history and phase to initial values even mid-cycle. |

Assuming samples received after resumption (reset or `sync`) are x[0], x[1], …, the kth output is the value at n = k×`RATE`＋`RATE`−1 of a sequence obtained by applying a moving sum of length `RATE`×`DELAY` `STAGES` times. Samples prior to resumption are treated as zero.

### Width determination method

Applying the moving sum once increases the amplitude by a factor of up to `RATE`×`DELAY`. Since it multiplies by `STAGES`, the gain is G = (`RATE` × `DELAY`) raised to the `STAGES` power. The minimum input is −(2^(`IN_W`−1)). The minimum output is therefore −(2^(`IN_W`−1)) × G. To represent this in two's complement,

`OUT_W` ＝ `IN_W` ＋ ⌈log2 G⌉

bits are required (⌈ ⌉ denotes ceiling). This circuit does not truncate intermediate stages, so all integrators and comb registers use this width. This is the same concept of CIC bit growth as shown by Hogenauer; the equation is re-derived for this example. It has not been cross-checked against the original paper.

| Configuration | Number of stages | Ratio | Latency | Gain G | `OUT_W` | DC range that fits within a width one bit narrower |
| --- | --- | --- | --- | --- | --- | --- |
| `n3-r4-m1` | 3 | 4 | 1 | 64 | 14 | −64〜63 |
| `n2-r5-m2` | 2 | 5 | 2 | 100 | 15 | −81〜81 |

`n3-r4-m1` has a gain that is a power of two, and the DC of the minimum input (−128) matches exactly the 14-bit minimum (−8192). `n2-r5-m2` is a case where the gain is not a power of two.

### Intermediate aliasing

Because the integrator holds the cumulative sum of the inputs, if DC persists, it will definitely exceed the `OUT_W`-bit range. The circuit neither detects overflow nor saturates. It continues adding with wraparound. Addition and subtraction are correct modulo 2 raised to the power `OUT_W`. The final output always fits in `OUT_W` bits, so wraparound does not affect the result. This property relies on all stages having the same width.

## Independent expected results

`Model` in [`run.py`](run.py) is a reference model structured differently from the circuit.

- It has neither an integrator nor a comb filter. Apply a moving sum of length `RATE` × `DELAY` to the received sequence of samples `STAGES` times.
- Python integers have no fixed word length, so their arithmetic does not wrap around. If the output value does not fit within `OUT_W` bits, raise an exception. In other words, the model verifies each time that the width is sufficient.

The self-test cross-checks this model against two other methods. One is the coefficients (impulse response) derived from the power of the moving-sum polynomial. The second Python model mirrors the circuit structure and computes the integrator and comb using fixed-width arithmetic that wraps at `OUT_W` bits. The agreement of the three verifies that the "folded structure" and the "non-folded sum" yield the same value before running the circuit.

The testbench [`cic_tb.sv`](tb/cic_tb.sv) reads a vector of one clock per line and compares `out_valid` and `out_data` to the expected value before the clock. The comparison is performed with `!==`, so if the valid output is X, it is a failure. Timing errors are reported with the label `CIC_VALID`, and value errors with `CIC_DATA`. For cycles where `in_valid` is 0, a non-zero value (0x5a) is provided to `in_data` to verify it is unused.

## Stimulus

| Case | Description |
| --- | --- |
| `boundaries` | Fixed scenario. Arrange the intervals in the table below separated by `sync`. 525 lines with `n3-r4-m1`, 849 lines with `n2-r5-m2` |
| `small-signal` | Fixed scenario using only the edge (values in the table above) that fits within a width one bit smaller. Hold the DC input until the first integrator wraps around. |
| `random-seed<n>` | Random operation sequence. Mix reset, `sync` (with and without sampling), idle cycles, DC at maximum amplitude, sign inversion of maximum amplitude, and uniform random samples. smoke: 40 operations × 1 seed; nightly: 300 operations × 3 seeds |

The `boundaries` section is as follows. Each goal is reached using only this fixed scenario, without relying on randomness.

| Section | Purpose |
| --- | --- |
| Idle cycles with no input | Input does not arrive when the receiver is ready |
| DC at the minimum value (−128) and DC at the maximum value (+127) | The minimum and maximum values of the output. Continue until the first integrator reaches the wrap-around length |
| Alternate between the maximum positive and negative amplitudes on each sample | Alternating maximum amplitude |
| Swap the maximum amplitude every `RATE`×`DELAY` samples | The output swings near both positive and negative extremes |
| Positive and negative DC inputs one unit beyond the range that would fit with one fewer bit | The minimum amplitude that does not fit |
| DC (positive/negative) at the edge that exactly fits | The maximum amplitude that fits |
| The cumulative sum of the first integrator exceeds half the range in DC (positive/negative) at the last sample of the period | Observe the error caused by narrowing only the first integrator at its output. |
| Sequence of zeros | If 0 is input, 0 is output |
| A sequence of small values with idle cycles in between | Do not count cycles without reception into the phase |
| During a cycle, output samples while `sync` | Discard history and samples, and realign the phase |
| During a cycle, reset while history remains | History and phase return to initial values |

Since there is no backpressure, "continuing to issue requests during processing" corresponds to the normal interval where samples are provided consecutively.

## Requirements and goals

[`requirements.json`](requirements.json) has five requirements and 14 goals. In addition to passing all normal cases, it requires reaching all targets for each configuration.

| Requirement | Goals |
| --- | --- |
| `CIC-WIDTH` (width) | `range/min`, `range/max` (matching the minimum and maximum values the output can take), `msb/positive`, `msb/negative` (outputs that do not fit in a width one bit smaller) |
| `CIC-WRAP` (wraparound) | `wrap/integrator` (the first integrator wrapped around), `wrap/output-after-wrap` (the output after wrapping passed the cross-check) |
| `CIC-PHASE` (phase) | `phase/first-output`, `phase/gap`, `phase/sync-realign`, `sync/discard-sample` |
| `CIC-RESET` | `reset/midstream` |
| `CIC-ARITH` (value) | `result/zero`, `result/positive`, `result/negative` |

Only for `wrap/integrator` does the testbench read the first integrator inside the circuit to determine the result. This observation only records whether adding two numbers of the same sign changes the sign. It is not used to decide pass or fail.

## Deliberate implementation faults

There are seven types of mutations. Run `detect-mutation<n>` using the `boundaries` vectors and require it to fail with the expected label.

| Mutation | Description | Label |
| --- | --- | --- |
| 1 | Reduce the width of all registers by 1 bit | `CIC_DATA` |
| 2 | Make the integrator saturate without wrapping | `CIC_DATA` |
| 3 | Read one less comb filter delay (do not subtract in the delay-1 configuration) | `CIC_DATA` |
| 4 | The phase is shifted by one sample after resumption. | `CIC_VALID` |
| 5 | `sync` does not re-align the phase (discards history). | `CIC_VALID` |
| 6 | `in_valid` also integrates during cycles where it is 0. | `CIC_DATA` |
| 7 | Reduces the width of only the first integrator by 1 bit. | `CIC_DATA` |

### The error of reducing the width by 1 bit appears differently depending on which part is reduced.

Mutation 1 and mutation 7 are both "missing 1 bit" errors, but the conditions under which they are detected differ. This example verifies this difference by adding two additional cases each time.

| Case | Vector | Result |
| --- | --- | --- |
| `detect-mutation1` | `boundaries` | Detection. With a DC maximum amplitude, the output exceeds a narrow width range. |
| `survive-mutation1-small-signal` | `small-signal` | **Passes (missed)**. Verify that it passes as a diagnostic case. |
| `detect-mutation7` | `boundaries` | Detected |
| `detect-mutation7-small-signal` | `small-signal` | Detected |

- **Mutation 1 (uniformly reducing the width of all stages)**: Since the entire system is calculated correctly with a remainder of one bit less width, the output becomes "the correct value folded into a narrower width". As long as the correct output fits within the narrow width, the error is not visible. `small-signal` uses amplitudes up to the edge of the fitting range and continues the DC signal until the first integrator folds back, yet it still passes. Of the 14 total targets, only the 4 targets of `CIC-WIDTH` (`range/min`, `range/max`, `msb/positive`, `msb/negative`) require an output where this error is visible.
- **Mutation 7 (removing only the first integrator)**: The first integrator accumulates its inputs, so even a small sustained DC input eventually exceeds a narrow register's range. A value that wraps at that stage reaches the wider downstream stages with an error equal to the weight of the most significant bit. This shift propagates through the subsequent stages and inverts the most significant bit of the output.

However, whether mutation 7 is visible at the output depends on the relationship between the timing and phase of the wraparound. In the fixed scenario of the first version, this mutation passed in `n3-r4-m1`. This is because samples where the DC exceeded half the range always fell on the first cycle. The resulting offset appears only with even weights at the output time, and even multiples of the MSB weight cancel out modulo the modulus. The fixed scenario adds an interval where the cumulative sum exceeds half the range at the last sample of the period (`run.py` of `crossing`), ensuring visibility in both configurations. The self-test verifies that this interval exceeds the range at that time.

This is a reference value for relying solely on random numbers. With 100,000 uniformly random input samples, 454 of 25,000 outputs exceeded the narrower range for `n3-r4-m1`, compared with 0 of 20,000 for `n2-r5-m2`. These counts came from a single separate run with seed 1. With the latter configuration, a test using uniform random inputs alone is very unlikely to detect mutation 1. The random tests for this example mix a DC component at maximum amplitude, so mutation 1 was detected in all six seeds with 300 operations.

## Run the example

```sh
python3 examples/local-cic-decimator/run.py --out artifacts/local-cic-decimator-smoke
python3 examples/local-cic-decimator/run.py --profile nightly --seed 17 --out artifacts/local-cic-decimator-nightly
python3 -m unittest discover -s examples/local-cic-decimator/tests
```

The only required tool is Icarus Verilog. `--configuration` allows focusing on a single configuration. `--demo-bug 1` to `7` introduce mutations into normal cases and verify that regression ends with exit code 1. `--iterations` is the number of random test iterations, and `--seed` is the starting seed. `--out` specifies a new directory.

The output is in [Shared runner](../local-common/README.md) format, including `manifest.json`, per-case `vectors.txt`, `simulation.log`, `wave.vcd`, `result.json`, `coverage.json`, `summary.json`, and `junit.xml`. For JUnit, there are 26 smoke tests and 30 nightly tests across two configurations (per configuration: 2 fixed + 1/3 random + 8 mutation detection + 1 diagnosis + 1 goal judgment).

There are 13 self-tests. Verify consistency among the three model derivation methods, that the width is necessary and sufficient, boundary values within the acceptable range, properties of fixed scenarios, names and labels in the plan, execution and evidence for all configurations, the exit code of `--demo-bug`, and labels when expected values are rewritten and when output is set to X. If Icarus Verilog is not found, it fails without skipping.

## Verification scope and limitations

- Only configurations that do not truncate intermediate stages are supported. Hogenauer truncation (a method that reduces width by discarding lower bits in later stages) and its noise estimation are not handled. With pruning, widths differ between stages. The argument that wraparound cancels because all stages use the same width no longer applies directly.
- Only decimation is supported. Interpolation, compensation filters for passband droop, and frequency response evaluation are not handled. Evaluation is based solely on bit matching; tolerance and statistics are not used.
- There is no backpressure. The output does not wait for the receiver and is produced for one cycle.
- The width and folding properties were verified through execution with two configurations and 8-bit input, and by model cross-checking. This is not a proof for arbitrary numbers of stages, ratios, or delays. Formal verification is not included.
- `out_data` is not checked in cycles where `out_valid` is 0. As shown in the verification records below, errors that change only that value pass.
- Since gain is calculated as a 32-bit integer, configurations where (`RATE`×`DELAY`)^`STAGES` exceeds 2^31 are excluded.
- The same person wrote all three calculations from the same specification: the circuit, the moving-sum model, and the Python integrator-and-comb model. Not cross-checked against external implementations.

## Verification record

Verified on 2026-11-21 with macOS arm64, Python 3.13, and Icarus Verilog 14.0 development version. This example has not been run on Linux or with kirimasim.

- Smoke (seeds 17, 3, 5, 99) and nightly (seed 17) passed, with 14/14 targets for both configurations. Across both configurations, the tests recorded 16 detections with the expected failure labels for seven mutation types, including mutation 7 in `small-signal`. As expected, two diagnostics also showed mutation 1 surviving in `small-signal`. Execution time was a few seconds for both smoke and nightly.
- 13 self-tests passed.
- RTL produced zero warnings for `verilator --lint-only --Wall` (5.052) across two configurations and mutations 0 through 7. There are zero candidates for `tools/check_tb_races.py`.
- In addition to existing mutations, 12 small errors were introduced into a working copy of the RTL and subjected to smoke testing. The fixed scenario rejected ten mutants in both configurations. The faults include failing to lower `out_valid`, retaining integrator or comb-delay state under `sync`, integrating a sample coincident with `sync`, storing the wrong value in later comb stages, using the pre-sample integrator in the comb, connecting integrators through a register, shortening the period after the first interval, and zero-extending a signed input. The two that remained passing were an error that updates `out_data` every sample and an error that changes the reset value of `out_data`; in both cases, only `out_data` changes in cycles where `out_valid` is 0. Since the specification does not define the meaning of the value, it was judged to be an error that does not affect the behavior.
