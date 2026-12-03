# Checking an error-correcting decoder with bit-exact results and error-rate intervals

[日本語](README.ja.md)

This material uses a convolutional code encoder and a hard-decision Viterbi decoder to demonstrate how to apply two types of checks. For the output bit sequence portion determined by the specification, verification is performed via bit-matching against the reference model. For portions determined as properties over many trials, such as the bit error rate on a noisy channel, verification is performed within an interval around independently calculated reference values. The interval, number of trials, and probability of false rejection are determined by formulas and numerical values. This repository contains the first example where pass/fail is determined statistically.

Details on how to distinguish between verification methods are in [Arithmetic verification guide](../../docs/method/arithmetic-datapath-verification.md). [Hamming code example](../local-ecc/README.md) and [ECC memory example](../local-ecc-memory/README.md) correct one codeword at a time. Their checks enumerate all inputs or all error positions. The decoder in this example cannot be verified exhaustively because the correctable error patterns are not confined to a single symbol.

## Specification

The convolutional code has constraint length 3 and rate 1/2. Its generator polynomials are 7 and 5 in octal. For each `u[n]`, it outputs a 2-bit symbol `{c0, c1}`.

- `c0 = u[n] ^ u[n-1] ^ u[n-2]`
- `c1 = u[n] ^ u[n-2]`

The free distance of this code is 5, allowing correction of errors up to 2 bits in proximity.

[`conv_encoder.sv`](rtl/conv_encoder.sv) outputs symbols in combination for each `in_valid` cycle and advances state on the same clock. It resets the state to 0 with a synchronous reset.

[`viterbi_decoder.sv`](rtl/viterbi_decoder.sv) is a hard-decision Viterbi decoder with 4 states. For each received symbol, update four path metrics and four `DEPTH` surviving paths (register exchange method). The rules are as follows.

| Item | Rules |
| --- | --- |
| Branch metrics | The Hamming distance between the received symbol and the symbol that branch should output |
| Initial state | Assume the encoder starts from state 0. After reset, the metric for state 0 is 0, and for others is 8. |
| Path ties | When the metrics of the two paths are equal, keep the side where the input two cycles ago was 0. |
| Metric representation | Subtract the minimum value each time and store as a relative value. |
| Output bits | The oldest bit of the surviving path with the best state. If there are multiple best states, the state with the smaller number. |
| Delay | The bits of the nth symbol are output in the cycle after receiving the (n + `DEPTH` - 1)th symbol, along with `out_valid`. No valid output exists before that point. |
| Idle cycles | Cycles where `in_valid` is 0 do not change state, and `out_valid` is 0. |
| Reset | Return to the initial state with a synchronous reset, and discard bits waiting for output. |

Set `DEPTH` to 9 or higher. Even the largest relative metric is strictly below 16. The implementation stores it in five bits without saturation. We checked this bound by applying 20,000 noise-only symbols to the reference model.

A frame consists of 64 bits of information and 2 bits of zeros (terminator) to reset the state to 0. After termination, provide `DEPTH`−1 error-free 0 symbols to shift out the remaining bits. Insert a reset between frames.

## Configuration and types of checks

The two configurations differ only in survivor-path length.

| Configuration | `DEPTH` |
| --- | --- |
| `depth16` | 16 |
| `depth24` | 24 |

The testbench [`fec_ber_tb.sv`](tb/fec_ber_tb.sv) connects the encoder, channel, and decoder. The channel simply XORs an error pattern onto the encoder output. Driven by vectors, verify the following each clock cycle. Each row of the vector represents one clock cycle or one entire frame (see "Vector Row Format" below).

| Label | What to check | Decision method |
| --- | --- | --- |
| `FEC_ENCODE` | The encoder's symbols match the reference model's values | Bit-exact match |
| `FEC_VALID` | `out_valid` appears only in the expected cycle | Bit-exact match |
| `FEC_UNKNOWN` | Valid outputs are neither X nor Z | Bit-exact match |
| `FEC_DECODE` | The decoded bits match the reference model's values | Bit-exact match |
| `FEC_FER` | The number of erroneous frames falls within the range | Statistics |
| `FEC_BER` | The number of erroneous bits falls within the range | Statistics |

Normal execution has four types per configuration

| Case | Description | Line count and clock count (`depth16`/`depth24`) |
| --- | --- | --- |
| `boundaries` | Fixed scenario. Frames with no errors, idle input cycles, continuous frames, 1-bit and 2-bit errors, 3-bit errors exceeding correction capability, frames where two types of tie-breaking rules determine the output, 40 continuous frames without reset, reset during operation and resumption | 1311/1503 lines 1 line per clock |
| `correctable` | 12-bit frames, all positions of 1-bit errors, and all combinations of 2-bit errors occurring within 7 symbols (323 frames) | 325 lines 9692/12276 clocks |
| `noisy-seedN` | 40 frames transmitted through a channel with a 5% error rate (nightly runs 120 frames with 3 seeds) Compare the decoding results with the reference model bit by bit | Line 42. 3282/3602 clocks |
| `statistic-pNNN` | 600 frames through the channel. Count mismatches between decoded bits and transmitted bits independently of the reference decoder. In the final row, compare the two counts with the expected interval. | Line 603. 49203/54003 clocks |

Since the statistical case has a large number of clocks, only the first 2000 clocks of the waveform are retained. smoke runs a single point at a 5% error rate, and nightly also runs a point at 3%.

### Row format of vectors

Fixed scenarios (`boundaries`) have one row per clock cycle. It has 16 columns for inputs, channel error patterns, encoder and decoder expectations, counting methods, and targets.

The other three types of cases have one row per frame. Frames that start immediately after reset, have no idle cycles, and end with termination, eviction, or reset have a fixed format, so the frame length, data, error patterns, expected symbols, and decoded bits are packed into a single row as bit sequences. The testbench expands this row into columns of the same clock cycle and checks it using the same procedure as a one-clock-cycle row. The content of the check and the values counted do not change. We verify that the `expand` of [`run.py`](run.py) performs the same expansion and matches the pre-packing clock sequence each time a row is created.

The reason for packing is the size of the evidence. The common runner records vectors for all cases into `manifest.json`. With one row per clock, this file became approximately 130 MB in smoke tests. After packing, it is approximately 6 MB. All inputs remain in the manifest and can be regenerated from the seed.

## Independent expected results

[`model.py`](model.py) is the reference model. It is written using only the standard library.

- Decoding is performed by a method separate from the RTL. The RTL retains survivor paths in registers, whereas the model remembers only the preceding state chosen for each state and traces backward from the best state. The tie-breaking rule for branch metrics is written from the table in the specification above.
- The model itself is verified by comparison with an exhaustive search for short frames. The self-test verifies that, for a 7-bit frame with an error injected, the distance of the codeword decoded by the model matches the minimum distance found by an exhaustive search over 128 cases, using 60 test cases.
- The encoder is cross-checked against a manually calculated sequence (1, 0, 1, 1, and termination).

The three implementations (RTL, model, and exhaustive search) are written by the same person from the same specification. No external reference for this code is used.

## Statistical judgment: interval, number of trials, and probability of incorrectly failing

### What counts as one trial?

Viterbi decoder errors occur in bursts. A single decoding error causes subsequent bits to be corrupted together. Therefore, constructing a binomial distribution interval with bits as independent trials makes the interval too narrow, causing a correct decoder to fail.

In this example, a frame is treated as a single trial. Data and noise are regenerated for each frame, and a reset is inserted between them, so frames are independent of each other. There are two metrics to evaluate.

- **Number of error frames**: Number of erroneous frames, even if only one bit is wrong. Since each frame is an independent trial with 'error' or 'no error', the binomial distribution applies directly.
- **Number of erroneous bits**: Sum of the number of erroneous bits per frame. Although it is a sum of independent values, the number of erroneous bits in one frame follows a skewed distribution where most values are 0 and occasionally large values occur.

### Reference value

We obtained the reference values by running the reference model for 100,000 frames with a different seed. The distribution of the number of erroneous bits per frame (frequency for 0 to 64 bits) is recorded in [`expected.json`](expected.json). Independent of RTL execution, but not independent of the model. Therefore, consistency with theory is verified separately.

| Configuration | Error probability | Bit error rate | Frame error rate | Mean, variance, and skewness of the number of bit errors per frame | Unsigned error rate | Theoretical upper bound |
| --- | --- | --- | --- | --- | --- | --- |
| `depth16` | 5% | 0.00749 | 0.1756 | 0.479, 1.713, 3.71 | 0.05 | 0.0737 |
| `depth16` | 3% | 0.00145 | 0.0424 | 0.093, 0.267, 7.39 | 0.03 | 0.00413 |
| `depth24` | 5% | 0.00729 | 0.1706 | 0.466, 1.682, 3.85 | 0.05 | 0.0737 |
| `depth24` | 3% | 0.00147 | 0.0430 | 0.094, 0.268, 7.29 | 0.03 | 0.00413 |

The theoretical upper bound is the union upper bound derived from this code's transfer function. There are 2^(d−5) error paths of distance d, each causing d−4 information bit errors, so the bit error rate is at most Σ (d−4)·2^(d−5)·P_d. P_d is the probability that a path of distance d wins over the transmitted path. The self-test checks that the reference value is below both this upper bound and the uncoded error rate, and above one quarter of the value obtained by counting only the nearest error paths. The upper bound is loose at a 5% error probability (about 10 times the reference value) and about 3 times at 3%. The reference value cannot be determined by this theory alone.

### Section

In one statistical case, 600 frames (38,400 information bits) are executed. For each of the two checks, the two-sided probability of falsely rejecting a correct decoder is at most 0.001. Each tail gets 0.0005.

- **Number of error frames**: For the binomial distribution B(600, q), with reference frame error rate q, use the narrowest interval with at most 0.0005 probability in each tail. Approximations are not used.
- **Number of erroneous bits**: The sum has mean 600μ and standard deviation √(600σ²). The 0.9995 quantile of the standard normal distribution is z = 3.2905. The skewness of the sum is 'skewness of 1 frame / √600', leaving 0.15 at the 5% point and 0.30 at the 3% point. This magnitude shifts the 0.05% point. Therefore, correct the quantile to the first order of skewness (Cornish-Fisher expansion): multiply '±z + (z² − 1) · g / 6' by the standard deviation.

| Configuration | Error probability | Interval of error bit count | Uncorrected normal approximation | Interval of error frame count |
| --- | --- | --- | --- | --- |
| `depth16` | 5% | 190〜402 | 182〜394 | 76〜137 |
| `depth16` | 3% | 20〜104 | 14〜98 | 11〜43 |
| `depth24` | 5% | 183〜393 | 175〜385 | 73〜134 |
| `depth24` | 3% | 20〜105 | 14〜99 | 11〜44 |

The error of the reference value itself is not included in the interval. The standard error of the frame error rate estimated from 100,000 frames is 0.0012, one thirteenth of the 0.0155 standard error for a sample of 600 frames.

### Choosing the number of trials

The number of frames n is determined from the magnitude of degradation to be detected. To reject a decoder whose frame error rate has degraded from q0 to q1 with probability 1−β, the following n is required.

n ≥ ((z_{α/2}·√(q0(1−q0)) ＋ z_β·√(q1(1−q1)))  /  (q1−q0))²

- Mutation 6 (a decoder with a decision depth of 6) has a frame error rate of 0.312 at the 5% point. With q0 = 0.1756, α/2 = 0.0005 (z = 3.29), and β = 0.01 (z = 2.33), n ≥ 300.
- With n = 600, a frame error rate of 0.272 or higher (1.55 times the reference rate) causes the test to fail with at least 99% probability. Degradation smaller than this may be missed with this number of trials.

The error bit count determination has low power of detection for the same mutation, rejecting only 276 to 283 out of 300 seeds (92 to 94%). Errors occur in bursts, so the variance of the sum is large. Therefore, the testbench first determines the number of erroneous frames.

### The seed and the probability of incorrectly failing a test

The default seed is fixed at 17. With the same seed, both noise and data are identical, so the results are the same every time. Statistical judgments do not fluctuate with each execution.

Across random seeds, a single statistical case has at most a 0.002 probability of rejecting a correct decoder. This bound is the sum of the probabilities for the two checks. With a new seed, the probability of rejecting a correct decoder is at most 0.4% for the two smoke cases and 0.8% for the four nightly cases. When a seed change results in a failure, do not first re-run with a different seed; instead, examine the results for the counted value, the interval, and the bit-match cases. If the bit-match case passes, the RTL behaves identically to the model.

We verified with the reference model that this probability conforms to the design. The RTL is not used (the bit-match case separately verifies consistency between the RTL and the model).

| Configuration | Error probability | Number of seeds | Failure (number of erroneous bits) | Failure (number of erroneous frames) | Failure in either case |
| --- | --- | --- | --- | --- | --- |
| `depth16` | 5% | 1000 | 0 | 0 | 0 |
| `depth24` | 5% | 400 | 1 | 1 | 1 |
| `depth16` | 3% | 400 | 2 | 2 | 2 |
| `depth24` | 3% | 400 | 0 | 0 | 0 |

Out of 2200 total trials, there were 3 failures (0.14%), which is consistent with the design value of 0.2% or less. In all 3 cases, both checks failed simultaneously with the same seed (the two numbers are not independent). The self-test retries the range of these 24 seeds each time, verifying that there is at most 1 failure and that mutation 6 fails for all 6 seeds.

## Requirements and goals

[`requirements.json`](requirements.json) lists 9 requirements and 20 targets. Each target is reached by a designated case among the four normal cases. Only `noise/bit-exact-frame` (frames containing errors but correctly decoded) relies on random noise.

| Requirement | Description | Goals |
| --- | --- | --- |
| `FEC-ENCODE` | Encoder symbols | All 8 combinations of states and inputs |
| `FEC-ROUNDTRIP` | Return to the original state if no errors occur | Error-free frames, idle cycles, contiguous frames, and long sequences without reset |
| `FEC-CORRECT` | Errors within the correction capability range | 1 bit in `c0`, 1 bit in `c1`, 2 bits in the same symbol, adjacent symbols, and distant symbols |
| `FEC-BEYOND` | Errors exceeding the correction capability | Consistent with the model but inconsistent with the transmitted sequence |
| `FEC-TIE` | Tie-breaking rules | Path ties, best-state ties |
| `FEC-LATENCY` | Delay | No output until just before the first output, first output |
| `FEC-RESET` | Reset | Reset during output, decoding after resumption |
| `FEC-NOISE` | Bit match under noise | Match for frames containing errors |
| `FEC-STAT` | Error rate | Interval of error bit count, interval of error frame count |

The testbench applies conditions to per-frame targets. Credit the correction target only if the frame has no residual bit errors. Credit `FEC-BEYOND` only if errors remain. If a target is written on a line that does not meet the condition, it stops as a vector error.

## Intentional misimplementation and detection per decision

There are six types of mutations. For each mutation, execute as a case every time to see which decisions reveal it and which do not.

| Mutation | Description | Cases and labels to detect | Undetected decisions |
| --- | --- | --- | --- |
| 1 | The encoder's `c1` uses `u[n-1]` | `boundaries`, `FEC_ENCODE` | None |
| 2 | Retain paths for large metrics | `boundaries`, `FEC_DECODE` | None |
| 3 | The branch metric does not observe `c1` | `boundaries`, `FEC_DECODE` | None |
| 4 | `out_valid` starts one symbol early | `boundaries`, `FEC_VALID` | None |
| 5 | At the path tie, leave the opposite side | `boundaries`, `FEC_DECODE` | All patterns within the correction capability range, error rate |
| 6 | Make the decision at depth 6, delaying the output to the specified latency | `statistic-p050`, `FEC_FER` | Error-free decoding, all patterns within the correction capability range, bit match with the model having the same errors |

"Invisibility" is verified in the following diagnostic cases. In all cases, the mutated circuit ends in a pass.

| Diagnostic cases | Meaning |
| --- | --- |
| `survive-correctable-mutation5` | Mutation 5 correctly corrects all patterns of 1-bit and 2-bit errors. The tie-breaking rule affects the output only for errors beyond the code's correction capability. |
| `survive-statistic-mutation5` | Mutation 5 does not change the error rate. Regardless of which of the same rules is selected, the decoding performance is the same. It is an error because the specification defines the same rule, and it is only visible through bit matching. |
| `survive-correctable-mutation6` | Mutation 6 correctly corrects all patterns within the correction capability range. Insufficient judgment depth only manifests in performance when errors persist. |
| `shared-error-mutation6` | At a decision depth of 6 in both models, mutant 6 and the reference agree bit for bit on the noisy frames. If the circuit and the model share the same error, the bit-match decision passes. |

With a correct model, even the bit-exact comparison with noise detects mutation 6. Statistical decisions are necessary when the specification value (here, depth) itself is insufficient, or when the model and circuit share the same misunderstanding. Neither is fundamentally visible through bit matching. Conversely, statistical decisions miss errors that do not affect performance (mutation 5) or errors that rarely occur. The two decisions cannot substitute for each other.

`--demo-bug N` injects mutation N into normal cases. Items 1 through 5 fail `boundaries`, item 6 fails `statistic-p050`, and the exit code is 1.

## Run the example

Preparation is in [Execution environment](../../tools/ENVIRONMENT.md) The only required tool is Icarus Verilog.

```sh
python3 examples/local-fec-ber/run.py --out /tmp/fec-ber-smoke
python3 examples/local-fec-ber/run.py --profile nightly --out /tmp/fec-ber-nightly
python3 examples/local-fec-ber/run.py --configuration depth16 --seed 3 --out /tmp/fec-ber-seed3
python3 -m unittest discover -s examples/local-fec-ber/tests
```

JUnit reports 30 smoke checks and 36 nightly checks. Per configuration, these comprise four or seven normal cases, six mutation checks, four diagnostics, and one requirements-and-coverage verdict. `--iterations` is the number of frames in the case of noisy bit matches. The number of frames in the statistical case is paired with intervals and fixed by `expected.json`, and is not changed by arguments. The default command time limit is set to 30 seconds only for this example. The statistical case runs for about 50,000 cycles. The shared default timeout of 10 seconds can be too short on a busy machine.

There are 23 self-tests. Self-tests cover four groups. Model checks compare hand-calculated encoder results and exhaustive search, test correction capability, and check the metric bound. Statistical checks cover binomial interval endpoints, normal quantiles, skewness correction, agreement between the reference and theory, and the rejection rate. Plan checks cover seed replay, case names and labels, fixed-scenario targets, frames with ties, and exact reconstruction of the clock sequence from packed rows. RTL checks cover failure at each of four decision boundaries with its expected label, one smoke configuration and its evidence, `--demo-bug`, and invalid arguments. Without Icarus, it fails rather than skipping.

## Verification scope and limitations

- The judgment interval is around the reference value derived from the reference model. Errors common to both the model and the specification (e.g., incorrect selection of the generator polynomial) are visible only when compared with the theoretical upper bound, which is loose.
- The channel is a binary symmetric channel only. Soft decisions, burst errors, erasures, puncturing, and interleaving are not handled.
- Symbols after termination are provided without errors. How an actual receiver knows about termination and frame synchronization are out of scope.
- Insert a reset between frames. Sequences continuing without reset are limited to 40 frames of the fixed scenario and 2 frames without interruption.
- The error rate is limited to two points (5% and 3%). Error rate curves and low error rates (1/10,000 or less) are not measured. Within that range, the number of frames required to obtain the same interval width increases significantly.
- The detectable degradation is approximately 1.55 times or more the frame error rate baseline (with 99% probability). Smaller degradations may be missed.
- The interval of error bit counts is corrected up to the first order of skewness. The tail probabilities of the distribution are not exact and are limited to the range verified by the actual measurements in the table above.
- `DEPTH` has only been verified for 16 and 24. For each tested depth, a search found a directed frame whose output depends on breaking a tie between best states. No such frame is supplied for other depths.
- The decoder has no `ready` and can accept data every cycle. Backpressure is not handled.
- The descriptions of convolutional codes and Viterbi decoding are written in my own words based on generally known content. They have not been cross-checked against specific standard or textbook sections.

## Verification record

Verified on 2026-11-21 with macOS arm64, Python 3.13, and Icarus Verilog 14.0 development version. This example has not been run on Linux or with kirimasim.

- smoke (30 tests) and nightly (36 tests, `--timeout 60`) passed with seed 17. smoke also passes with seeds 3 and 100. Both configurations reach all 20 targets.
- With seed 17, the statistical case counted 276 bit errors in 98 erroneous frames for `depth16` at 5%, and 304 in 102 for `depth24` at 5%. At 3%, `depth16` yielded 53 in 24, and `depth24` yielded 67 in 27. All are within the interval.
- 23 self-tests passed.
- For `manifest.json`, smoke is approximately 5.6 MB and nightly is approximately 6.2 MB (before compressing frames into a single line, smoke was approximately 130 MB). Compression preserves the measured counts, JUnit totals, mutation results, and diagnostic results.
- For RTL, there are 0 warnings from `verilator --lint-only -Wall` for both configurations and mutations 0 through 6.
- Only the reference model was used for the reference values (100,000 frames × 4 points), the check of the failure rate (2,200 seeds total), and the check of detection for mutation 6 (300 seeds × 2 configurations). Mutation 6 caused the determination of the number of error frames to fail for all 600 seeds (the number of error frames was 157 to 218).

### Verification with errors different from existing mutations

Inserted 12 small errors not in the mutation list, one at a time, into the RTL copy and applied the 4 normal cases. The copy was placed in a working location, and the tracked RTL was not changed.

| Injected errors | `boundaries` | `correctable` | `noisy` | `statistic` |
| --- | --- | --- | --- | --- |
| The encoder's state progression is different | Detected | Detected | Detected | Detected |
| The encoder's reset value is different | Detected | Detected | Detected | Detected |
| The post-reset metric does not distinguish the initial state | Detected | Detected | Only `depth16` detected | Pass |
| The mapping of the preceding state is swapped | Detected | Pass | Detected | Pass |
| Do not subtract the minimum value from the metric | Detected | Pass | Pass | Pass |
| The number of received symbols wraps around | Detected | Detected | Detected | Detected |
| `out_valid` does not go low during idle cycles | Detected | Pass | Pass | Pass |
| In the best-case tie, select the state with the larger number | Detected | Pass | Only `depth16` detected | Pass |
| Count distance 2 as 3 | Detected | Detected | Detected | Detected (`FEC_FER`) |
| Output the bit one step before the survivor path | Detected | Detected | Detected | Detected (`FEC_FER`) |
| Do not clear the survivor path on reset | Pass | Pass | Pass | Pass |
| Do not clear `out_bit` on reset | Pass | Pass | Pass | Pass |

10 were detected by `boundaries` in both configurations. The 2 that remained passing are errors that do not cause a difference in behavior. Bits in the old survivor path are pushed out before the first valid output. `out_bit` is meaningful only when `out_valid` is 1.

During this verification, two test gaps were found and supplemented. Errors that do not subtract the minimum value passed all cases if there is no long sequence continuing without reset. Errors in the best-case tie scenario passed all cases in `depth24`. Each adds a 40-frame sequence and a fixed-frame tie per depth to the fixed scenario. Statistical cases alone find only 5 out of 12.
