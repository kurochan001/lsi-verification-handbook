# Checking a PRBS generator, checker, and self-synchronizing scrambler with a bit-level model and proofs

[日本語](README.ja.md)

High-speed serial links use a pseudo-random bit sequence (PRBS) for testing and a scrambler to mix the data being transmitted. Both are applications of linear feedback shift registers (LFSRs); the actual circuit is a parallel version that processes multiple bits per clock cycle. This example is instructional material that verifies the following four circuits in both 1-bit and parallel versions.

- PRBS generator and checker that synchronize without matching the seed
- Self-synchronizing (multiplicative) scrambler and descrambler

There are three verification methods. The example checks against a bit-level Python model on every clock, verifies the period length, and formally proves equivalence between the one-bit and parallel implementations.

The related topic [LBIST example](../local-lbist/README.md) uses LFSRs as stimulus for in-circuit testing. This example addresses synchronization methods when the channel has errors, bit shifts, or stuck-at-zero faults.

## Specification

All polynomials are of the form `x^N + x^TAP + 1`. In bit sequence notation, the new bit is the exclusive OR of the bit N positions ago and the bit TAP positions ago. The parallel version processes `W` bits per clock, with bit 0 of the word being the first bit in time order.

| Name (common name) | N | TAP | Circuit used |
| --- | --- | --- | --- |
| PRBS7 | 7 | 6 | Generator and checker |
| PRBS15 | 15 | 14 | Generator and checker |
| PRBS31 | 31 | 28 | Generator and checker |
| Polynomial of the scrambler used in 64b/66b encoding | 58 | 39 | Scrambler / Descrambler |

The source lists only names. Not cross-checked against section numbers in the standard documents (ITU-T O.150, IEEE 802.3).

### PRBS generator ([`prbs_gen.sv`](rtl/prbs_gen.sv))

- `enable` advances `W` bits to `data` in one clock cycle. Holds on zero clock.
- On reset, sets all history (the previous N bits) to 1.
- `seed_load` replaces the history with `seed`. Loading the seed takes priority over `enable`. The `k-1` bit of `seed` is the bit output k bits ago.
- When the history becomes all zeros, the new bit is also zero, and it cannot escape from this state (lockup). `zero` indicates this state. It can be escaped by reset or loading a non-zero value.

### PRBS checker ([`prbs_check.sv`](rtl/prbs_check.sv))

Predict and compare the received bit from the N bits received immediately before it. It is not necessary to know the transmitter's seed, and even if bits are misaligned, it self-corrects after N bits.

- The first N bits after reset only fill the history and are not checked.
- When `LOCK` (32) consecutive bits are checked without errors, `locked` is set to 1.
- For each bit that differs from the prediction, the corresponding bit of `err` is set to 1. Count error flags in `count` only while the checker is in sync. The counter saturates at its maximum value.
- When `LOSS` (8) error flags accumulate during synchronization, synchronization is lost. If `LOCK` consecutive bits without errors occur midway, the accumulated count is reset to 0.
- When the history is all zeros, the prediction is also zero. When the input is stuck at zero, the checker drops synchronization and excludes those bits from its error-free count. `stuck` indicates this state.
- The checker holds its state on cycles when `valid` is 0. Bits within one word are processed in the same order as running the 1-bit version `W` times.

A 1-bit error on the channel results in three error flags (the erroneous bit itself, after the TAP bit, and after N bits). Therefore, `LOSS` is set sufficiently larger than 3.

### Self-synchronizing scrambler ([`ss_scrambler.sv`](rtl/ss_scrambler.sv)) and descrambler ([`ss_descrambler.sv`](rtl/ss_descrambler.sv))

- Scrambler: `s[n] = d[n] ^ s[n-TAP] ^ s[n-N]`. The history consists of sent bits, and all bits are set to 1 on reset.
- Descrambler: `d[n] = r[n] ^ r[n-TAP] ^ r[n-N]`. The history consists only of received bits, with no feedback.
- Both hold on clocks where `valid` is 0.

The following properties arise from this structure. All are test targets.

- **Synchronization acquisition**: Regardless of the starting state, the descrambler outputs the original data after receiving N bits.
- **Bit shift**: Even if one bit is lost in the communication channel, the data sequence returns to the same bit-shifted state after N bits.
- **Error propagation**: A 1-bit error in the channel results in a 3-bit error in the data (at bit 0, TAP, and N bits later).
- **Lockup**: If the data continues to match the feedback, the transmitted bit becomes 0, and the history becomes all zeros. From there, 0 data remains output as 0. A single 1 in the data allows it to escape. Since the reset value is set to 1, the 0 data immediately after reset is scrambled.

## Configuration

| Configuration | PRBS | Bit/clock | Number of rows in the fixed scenario |
| --- | --- | --- | --- |
| `p7-w1` | PRBS7 | 1 | 1,055 |
| `p7-w8` | PRBS7 | 8 (word longer than history) | 143 |
| `p15-w8` | PRBS15 | 8 | 163 |
| `p31-w16` | PRBS31 | 16 | 114 |

The scrambler and descrambler polynomials are N=58 and TAP=39 for all configurations. The testbench instantiates the checker with `LOCK=32`, `LOSS=8`, and a six-bit counter that saturates at 63.

[`scrambler_prbs_tb.sv`](tb/scrambler_prbs_tb.sv) arranges four circuits in parallel, with one row representing one clock cycle for all circuits. `data`, `err`, and `dout` are combinatorial outputs, so they are evaluated before the clock; `zero`, `locked`, `count`, and `stuck` are evaluated after the clock; and `!==` compares with the expected value. The expected value is generated by [`model.py`](model.py).

## Independent expected results

[`model.py`](model.py) is a model that processes one bit at a time. It holds the bit sequence as a time-ordered list and directly implements the recurrence relation that the nth bit is determined by the (n−TAP)th bit and the (n−N)th bit. The RTL computes a vector formed by concatenating history and new bits in one clock cycle. Differences in notation cause mismatches in bit order or history updates to appear as discrepancies.

Events occurring on the channel (errors, bit drops, stuck-at-zero) are generated on the bit stream and then divided into `W`-bit chunks. The bit sequence for a fixed scenario is constructed in the same way regardless of configuration; only the division method changes.

The period length is verified in the following two ways (self-test).

- For PRBS7 and PRBS15, count until the state returns to the initial state (127 and 32,767). For PRBS7, also check that one period contains 64 ones and 63 zeros, with a maximum run of seven ones and six zeros.
- PRBS31 is too long to count, so verify it using the power of `x` modulo the polynomial. Because 2^31 − 1 is prime, the period is exactly 2^31 − 1 if `x` raised to that power equals 1 and `x` itself is not 1. Apply the same calculation to PRBS7 and PRBS15, and verify that it matches the counted results.

We have not checked whether the N=58 scrambler polynomial generates a maximum-length sequence. The tests in this example do not depend on that property.

## Requirements and goals

There are 9 requirements, and the target is 29 ([`requirements.json`](requirements.json)). All four configurations reach all 29 using only the fixed scenario. The tests explicitly exercise these cases without relying on random stimulus to reach them.

| Requirement | Description | Number of targets |
| --- | --- | --- |
| `SP-GEN` | Priority of generator operation, hold, and load | 3 |
| `SP-GEN-ZERO` | All-zero state and `zero`, and escape by loading a seed | 3 |
| `SP-CHK-LOCK` | Acquire synchronization, lose synchronization at `LOSS` and resynchronize, do not lose synchronization at `LOSS`−1, hold | 6 |
| `SP-CHK-SLIP` | Resynchronize after a 1-bit shift | 1 |
| `SP-CHK-COUNT` | Count only during synchronization, stop at the upper limit | 3 |
| `SP-CHK-ZERO` | Do not synchronize with a stuck-at-zero | 1 |
| `SP-SCR` | Scrambler operation, hold behavior, scrambling zero data, lockup, and recovery | 5 |
| `SP-DSC` | Descrambler synchronization acquisition, error propagation, resynchronization after a shift, hold | 6 |
| `SP-RESET` | Reset during operation | 1 |

The fixed scenario passes the boundary both at "exactly" and "one before"

- **Loss of synchronization**: Scenarios where the error flag maintains synchronization with exactly 7 (`LOSS`−1) errors, and scenarios where it loses synchronization with exactly 8 errors.
- **Time to acquire synchronization**: Insert one error while out of synchronization, and place the `LOCK`-th error-free bit counted from the last flag so that it becomes the first bit of the word. A circuit that synchronizes one bit early is detected because `locked` rises one word early even in parallel configuration.
- **Counter**: Scenarios where the upper limit of 63 is reached exactly, and scenarios where subsequent errors leave it unchanged at 63.
- **All-zero detection**: Load a seed with only one bit set to 1 at either end of the history, and verify that `zero` is 0.
- **Hold**: In all four circuits, include cycles where `valid` (`enable`) is 0 and the input carries a different value.

The random test simultaneously applies random `valid`, errors (1–1.5%), dropped bits, runs of zeros, and seed loads (20% of seeds are zero) to the four circuits. Smoke tests use 400 lines × 1 seed; nightly tests use 3,000 lines × 3 seeds.

## Deliberate implementation faults

There are 12 types of mutations. In fixed scenarios, verify that they fail with the expected labels.

| Mutation | Description | Label |
| --- | --- | --- |
| 1 | The generator tap is off by one. | `GEN_DATA` |
| 2 | The generator advances without `enable`. | `GEN_DATA` |
| 3 | No `zero` is output. | `GEN_ZERO` |
| 4 | The generator's history update is one bit old (only when `W` is 2 or greater) | `GEN_DATA` |
| 5 | Count errors that occur while the checker is not synchronized | `CHK_COUNT` |
| 6 | The checker counts a zero history as error-free (synchronizes to a stuck-at-zero) | `CHK_LOCK` |
| 7 | The checker does not lose synchronization due to an error | `CHK_LOCK` |
| 8 | The scrambler's history takes data instead of the transmitted bits | `SCR_DATA` |
| 9 | The descrambler's tap is off by one | `DSC_DATA` |
| 10 | The descrambler advances without `valid` | `DSC_DATA` |
| 11 | The scrambler's history update is one bit old (only when `W` is 2 or greater) | `SCR_DATA` |
| 12 | The checker loses synchronization after seven error flags, one flag too early. | `CHK_LOCK` |

Mutations 4 and 11 are errors in updating the history of the parallel version; the circuit does not change in the 1-bit version (`p7-w1`). Every run includes the diagnostic cases `survive-mutation4` and `survive-mutation11` to show that, in this configuration, the same directed scenario can still pass and hit all 29 goals. This is a contrast: no matter how many 1-bit version tests pass, the correctness of the parallel version remains unknown. In the three parallel configurations, both are detected.

## Formal verification

[`formal.py`](formal.py) proves by k-induction that, for each of the four circuits, the result of running the 1-bit version `W` clock cycles is the same as the result of running the parallel version one clock cycle. The targets are all states, all input words, `valid` outcomes, and reset timing.

[`scrambler_prbs_formal.sv`](scrambler_prbs_formal.sv) arranges the same module with `W=1` and `W=W`. Hold the word and its `valid` for `W` clock cycles; for the 1-bit version, pass 1 bit of the word per clock, and for the parallel version, pass the entire word at the last clock.

- `ap_word`: The `W` bits collected from the 1-bit version's output equal the parallel version's word output.
- `ai_state`: At each word boundary, the two circuits must have the same history. For the checker, their counters and `locked` must also agree.

`ai_state` is an auxiliary invariant condition, but prove it as an assertion rather than an assumption. The induction depth is 10 (1 word + 2 clocks). Since a word boundary falls within any 10-clock interval, equality of states at the boundary leads to matching of subsequent outputs.

To compare states, each of the four RTL modules exposes `f_state` only during proofs (inside `` `ifdef FORMAL ``). It does not exist in simulation and lint. The fixed version of Yosys cannot read hierarchical references, so it is in this form.

| Configuration | Polynomial | W |
| --- | --- | --- |
| `n7-w8` | N=7, TAP=6 | 8 |
| `n31-w8` | N=31, TAP=28 | 8 |
| `n58-w8` | N=58, TAP=39 | 8 |

Execute 10 tasks for each configuration. Four proofs (generator, scrambler, descrambler, and checker), one reachability task, and five mutation counterexamples. Inject mutations only into the parallel version and search for counterexamples with bounded checks from reset (depth 48).

| Mutation | Target | The shortest counterexample that breaks the property |
| --- | --- | --- |
| 1 | Generator | `ap_word` |
| 4 | Generator | `ai_state` (output is correct in the first word, but the state shifts first) |
| 8, 11 | Scrambler | `ai_state` |
| 9 | Descrambler | `ap_word` |

The depth to a counterexample varies polynomially. At N=58, both taps read the reset value for the first 39 bits after reset. A tap or history fault therefore does not become externally visible until the fifth word. The checker's mutations do not produce differences until the history is filled (the 59th bit for N=58), so they are not included in formal mutation testing and are verified via simulation.

This proof only shows that the two formulations of the same recurrence relation are consistent. Verification that the polynomial is the intended one and that the synchronization rules conform to the specification is handled by cross-checking the model in simulation and checking the period.

## Run the example

```sh
python3 examples/local-scrambler-prbs/run.py --profile smoke --seed 17 --out artifacts/local-scrambler-prbs-smoke
python3 examples/local-scrambler-prbs/run.py --profile nightly --seed 17 --out artifacts/local-scrambler-prbs-nightly
python3 examples/local-scrambler-prbs/formal.py --out artifacts/local-scrambler-prbs-formal
python3 -m unittest discover -s examples/local-scrambler-prbs/tests
```

`run.py` uses only Icarus Verilog. `--configuration` verifies a single configuration, and `--demo-bug 1` through `12` verify failures with mutations introduced into normal tests. Run `formal.py` in the Python environment for formal verification. `--demo-bug` is constrained to 1–4 by the common runner and proceeds to the generator proof.

JUnit: 60 smoke tests and 68 nightly tests (4 configurations). The breakdown is two normal cases in smoke or four in nightly, 46 mutation detections, two diagnostics for missed faults, and four coverage-goal checks. Formal: 30 tests (3 configurations × 10 tasks). There are 21 self-tests.

## Verification scope and limitations

- This is a circuit for instructional purposes. Only polynomials of the form `x^N + x^TAP + 1` and the ordering where bit 0 comes first are handled. Bit order per standard, inverted PRBS, and polynomials with more than three terms are not handled. Not cross-checked against the standard document.
- The checker's `LOCK` and `LOSS` are rules of this courseware. Does not address the statistical meaning of error-rate measurement (how many bits to count to state which error rate with which confidence).
- Stuck-at faults other than to 0 (e.g., stuck-at to 1) are counted as normal errors and not treated specially.
- The formal parallel width is only 8. The 16-bit width is only cross-checked against the model via simulation (`p31-w16`) because the checker's proof did not complete within 5 minutes locally.
- The proof uses single-clock, synchronous reset, and two-valued logic.
- Frame synchronization, 64b/66b headers, and encoding (e.g., 8b/10b) are out of scope.
- Does not handle additive (frame-synchronization-type) scramblers.
- Not executed with kirimasim or Linux.

## Verification record

On 2026-11-21, the following were executed using macOS arm64, Python 3.13.15 (formal 3.14.7), Icarus Verilog 14.0 development version, YoWASP version Yosys 0.70 and SBY, and Z3 4.15.3.

- `run.py` smoke (60 tests) and nightly (68 tests, execution with `--timeout 60`): Passed. All four configurations have 29 targets, and all targets are reached using only fixed scenarios. Smoke passed with seeds 3, 5, 17, and 1000.
- `formal.py`: 3 configurations and 30 tasks proceeded as planned (12 proofs, 3 reaches, 15 counterexamples). With other heavy jobs running concurrently, the full run took about seven and a half minutes. Each checker proof took 65–96 seconds, and the other proofs took about 10 seconds each.
- 21 self-tests passed, with no skips.
- In Verilator 5.052 with `--lint-only --Wall`, the four modules produced zero warnings even when `W` was 1, 8, or 16, and the checker and generator used PRBS15 and PRBS31 polynomials.

Separate from the planned mutations, 13 small errors were introduced into the working copy of the RTL and subjected to the four-configuration fixed scenarios. In the initial run, two passed in some configurations.

- Fault: the `zero` check ignores the most recent history bit. It passed in all three parallel configurations. Added a load that sets only the 1 bit at both ends of the seed to the fixed scenario and confirmed that `GEN_ZERO` is achieved in all configurations.
- An error that synchronizes 1 bit early: passed with `p31-w16` (because `locked` is only visible at word boundaries). Added a scenario where the synchronization timing occurs at the first bit of the word and confirmed that `CHK_LOCK` is achieved in all configurations.

After adding these cases, the directed scenarios detect 12 of the 13 mutants in each of the four configurations. The remaining one is an error that does not reset the error count to zero when desynchronizing with an all-zero history. That count is used only during synchronization and is always reset to zero when synchronizing, so externally visible behavior does not change.

The proof for the 16-bit width checker did not complete within the 300-second upper limit under the same conditions (the proofs for the other three circuits with 16-bit width completed in 5 to 7 seconds). Therefore, the formal configuration is unified to an 8-bit width. It has not been verified whether induction fails when the auxiliary invariant `ai_state` is removed.

This example has not been run on Linux or with kirimasim.
