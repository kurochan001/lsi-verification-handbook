# Checking token-bucket rate limiting against a bound over any time interval

[日本語](README.ja.md)

The token bucket is a circuit that limits the number of requests passing through by its "depth" and "refill rate". It is used for network bandwidth control and limiting the number of bus accesses. A property often written in specifications is "in any interval, the number of requests passing through does not exceed depth + rate × interval duration." This example proves the property by induction for **All start times and all durations** and also evaluates it over every interval in the simulation. Additionally, it demonstrates errors that this property alone cannot find (errors of passing too few requests, rather than passing too many).

## Specification

[`token_bucket.sv`](rtl/token_bucket.sv) stores the bucket level `tokens` in units of 1/(2^`FRAC`) tokens. Refill rate `rate` is expressed in these units per clock, so rates below one token per clock can be represented. One token (`COST`=2`FRAC` units) is consumed per grant.

On each clock rising edge, it operates in the following order.

| Order | Processing |
| --- | --- |
| 1 | If `rst_n` is 0, set the water level to the maximum depth of that cycle (depth × `COST`). |
| 2 | Add the refill amount and saturate to the depth of that cycle: `avail = min(tokens + rate, depth × COST)` |
| 3 | If `req` is present and `avail` is one token or more, grant. `grant` is the combinational output of the same cycle. |
| 4 | If granted, subtract one token: `tokens = avail − COST` |

Lowering the depth causes saturation at the new depth from that cycle. The refill sum is computed with an adder one bit wider than the water level, without overflow.

| Configuration | Unit (`FRAC`) | Depth (`DEPTH_W`) | Refill (`RATE_W`) | Number of rows in the fixed scenario |
| --- | --- | --- | --- | --- |
| `f4d4r8` | 1 token = 16 units | 0 to 15 tokens | 0 to 255 units | 236 |
| `f2d2r3` | 1 token = 4 units | 0 to 3 tokens | 0 to 7 units | 80 |

`f2d2r3` uses the same widths as the formal configuration. Small values expose the case where adding the refill exceeds the range of the bucket-level register (12 + 7 = 19 ≥ 16).

## Write the interval bound accurately

Let the interval be from start cycle s to end cycle e (with no reset in between). If the number of permits is G, the following holds for this circuit.

```text
COST × G  ≦  cap(s) + rate(s+1) + rate(s+2) + … + rate(e)
```

cap(s) is the depth of the first cycle of the interval × `COST`. The derivation is as follows. In the first cycle of the interval, the available amount is up to cap(s) due to saturation (its replenishment may be lost due to saturation). In each subsequent cycle, the bucket level can increase by at most the refill for that cycle. The total amount used is the increased amount minus the water level remaining at the end of the interval, so the right-hand side has a surplus equal to the remaining water level.

If depth and speed are constant, this is `G ≦ depth  +  floor(rate × (L − 1) ÷ COST)` (L is the interval length). This is a stricter upper bound than the commonly written 'depth + speed × L' by the amount of replenishment in the first cycle. This difference is effective in detecting mutation 3. We also verify that there is an interval that exactly reaches the upper bound (if requests are continuously issued starting from a full state with replenishment, it will reach).

## Two checks

**Simulation**: The plan in [`run.py`](run.py) uses `Bucket` from [`model.py`](model.py), a model based on Python integers without fixed widths, to generate the expected grant and bucket level for each cycle. [Testbench](tb/token_bucket_tb.sv) compares the grant before the rising edge and the bucket level after the edge, bit for bit. Every time a plan is generated, `window_slack` in `model.py` checks the inequality above for every interval in the input rows that does not cross a reset. Any violation stops plan generation. The function uses only the grant sequence, bucket depth, and refill rate to compute the count. It never reads the bucket level. The number of intervals is proportional to the square of the row count, so inputs are limited to a few hundred to a little over a thousand rows.

**Formal verification**: [`rate_limiter_formal.sv`](rate_limiter_formal.sv) chooses the start of the interval using the unconstrained input `f_start`. The initial proposal was "select the start time using `anyconst`", but comparing with time requires an unbounded cycle counter, and induction does not close. Therefore, the interval starts at the cycle where `f_start` first becomes 1 outside reset and ends at the next reset. Since `f_start` is free, a single proof covers all start times and all lengths. The interval length is counted by `f_len` (saturated at 7, used only for the reachability goal).

Hold the difference D between the right and left sides of the inequality above in register `f_slack`, and `ap_window` asserts that D ≥ 0. Since D can grow indefinitely as the interval lengthens, it is capped at max_depth × `COST`. The cap only reduces D (since subsequent changes are only additions and subtractions, the capped value does not exceed the true value), so the true inequality follows from the capped D ≥ 0. Since the state space is finite, k-induction closes.

Induction requires the auxiliary property `ai_slack` (D ≥ water level within the interval). This is not an assumption; we prove it together as an assertion. It holds in the first cycle of the interval (water level is at or below cap(s) minus the amount used), and is maintained thereafter because replenishment and consumption affect both sides equally.

With the `CHECKS` parameter, select the properties to verify.

| `CHECKS` | Properties | Usage scenarios |
| --- | --- | --- |
| 0 | `ap_window`, `ai_slack`, and per-cycle comparison with the wide-reference calculation in the harness (`ap_grant`, `ap_level`, `ap_reset`), with 5 reachability targets. | Overall proof, mutation detection |
| 1 | Only `ap_window` and `ai_slack` | Proof of only the interval bound |
| 2 | Only `ap_window` | Bounded check using only the interval bound |

## Requirements and goals

Directed scenarios alone meet all five requirements and all 16 coverage targets in both configurations ([`requirements.json`](requirements.json)). Goals are labels attached by the Python plan to rows, and the testbench outputs them only when the check for that row passes.

| Requirement | Goals |
| --- | --- |
| `RL-WINDOW` | An interval that reaches the bound exactly while admitting more requests than the bucket depth, and a full bucket that admits exactly its depth without refill and then rejects the next request |
| `RL-TOKEN` | Allow with exactly 1 token, reject with 1 unit short, reject when empty |
| `RL-REFILL` | Saturation at the configured depth, a refill sum at the largest value representable in the level width (2^width − 1), a sum beyond that range, and refill rates of zero, the maximum, and less than one token |
| `RL-DEPTH` | Do not pass at depth 0, saturation at maximum depth |
| `RL-CONFIG` | Reduce depth during operation and immediately saturate, change speed, reset during operation |

## Deliberate implementation faults

| Mutation | Description | Simulation | Formal (all properties) | Only the interval bound |
| --- | --- | --- | --- | --- |
| 1 | Allow even if one unit is missing (water level wraps around to a large value) | Detected by `RL_GRANT` | Counterexample `ap_grant` | Counterexample `ap_window` |
| 2 | Discard carry-out from the sum of replenishments (adder with the same width as the water level) | Detected by `RL_TOKENS` | Counterexample `ap_grant` | **Proven** (proof) |
| 3 | Saturate before adding replenishments (depth can exceed by one replenishment amount) | Detected by `RL_TOKENS` | Counterexample `ap_grant` | Counterexample `ap_window` |
| 4 | Saturate using the previous cycle's depth (depth reduction is delayed by one cycle) | Detected by `RL_GRANT` | Counterexample `ap_grant` | Counterexample `ap_window` |
| 5 | Even in cycles with no requests, use one token if available | Detected by `RL_TOKENS` | Counterexample `ap_level` | **Proven** (proof) |

Mutations 2 and 5 allow **fewer** requests through than they should. These two mutants still satisfy the interval bound because it limits only how many requests may pass. The formal plan runs `window-blind-mutation2` and `5` as diagnostics expected to pass. They demonstrate that the interval upper bound can still be proved without a depth limit for both of these faulty designs. The cycle-by-cycle model comparison detects an implementation that admits too little traffic (`RL_TOKENS` in simulation, `ap_grant` and `ap_level` in formal verification).

Mutant 3 satisfies the commonly used, looser upper bound of “depth + rate × L.” Because it passes more by the amount of replenishment in the first cycle. The self-test verifies this difference with the Python model.

## How to run

```sh
python3 examples/local-rate-limiter/run.py --profile smoke --out artifacts/rate-limiter-smoke
python3 examples/local-rate-limiter/run.py --profile nightly --out artifacts/rate-limiter-nightly
artifacts/toolchains/formal-venv/bin/python examples/local-rate-limiter/formal.py --out artifacts/rate-limiter-formal
python3 -m unittest discover -s examples/local-rate-limiter/tests
```

Simulations use [Shared simulation runner](../local-common/README.md), and formal verification uses [Common formal runner](../local-formal-common/README.md). Smoke tests use 300 cycles × 1 seed; nightly tests use 1,500 cycles × 3 seeds. JUnit has 16 smoke tests and 20 nightly tests (1 fixed per configuration, 1/3 random, 5 mutations, and 1 requirement judgment); formal verification has 26 tests (2 configurations × 13 tasks).

The 13 formal tasks comprise a full proof, an interval-upper-bound-only proof, a cover task, five bounded mutant checks, three bounded counterexamples for mutants that admit too many requests, and two diagnostics where the upper-bound-only proof still passes mutants that admit too few. The bounded check depth is 16, and the induction depth is 3.

## Verification scope and limitations

- A reset in the middle of an interval ends the interval. Because the bucket is full on reset, the interval bound spanning a reset cannot be expressed with this formula.
- Only one request is allowed per cycle. Does not handle fairness among multiple requesters, token borrowing, or priorities.
- The formal configuration consists of two small settings (depth 0–3 and 0–7, refill 0–7 and 0–15 units). The `f4d4r8` simulation configuration has not been formally proved. Properties are written in a form independent of the width parameter, but proof time for large widths has not been measured.
- The interval bound formula is derived in this material and has not been cross-checked against formulas in the standard or literature.
- It has not been executed via Linux, kirimasim, or the integrated runner.

## Verification record

Verified on 2026-11-21 with Python 3.13 (formal 3.14), Icarus Verilog 14.0 development version, Verilator 5.052, YoWASP version Yosys 0.70 and SBY, and Z3 4.15.3.

- Smoke (seeds 17, 3, 100) and nightly (`--timeout 60`, seeds 17–19) passed, and both configurations reached all 16 targets. The nightly `manifest.json` is approximately 1.2 MB.
- In all intervals of both the fixed and random scenarios, the minimum slack of the above inequality was 0 (there were intervals that just met the bound). There were no intervals with negative values.
- All 26 formal tasks proceeded as scheduled. The total time was approximately 3 minutes, with one task taking 5 to 10 seconds.
- In a manual run using `f2d2r3`, removing the auxiliary property `ai_slack` and checking only the interval upper bound with `CHECKS` = 2 left the induction step open at depths 3, 8, and 16. Each result was inconclusive (UNKNOWN). Without knowing the relationship between interval slack and water level, counterexamples can be generated from unreachable states where the water level is high while the slack remains 0.
- All 13 self-tests (including execution on Icarus and execution of 2 formal tasks) passed. Without the formal tool, the process fails without skipping.
- RTL lint (Verilator `--lint-only --Wall`) reported zero warnings across four width combinations and mutations 0–5.

Nine unintended errors were injected into a working copy of the RTL, and two fixed scenarios were applied. Seven failed (`RL_TOKENS` five, `RL_GRANT` two). The 2 that remained passing are errors that do not cause a difference in behavior.

| Fault | Result |
| --- | --- |
| Halving the depth capacity, resetting to empty, reducing consumption by one unit, discarding the most significant bit of replenishment, and increasing the saturation value by one token | `RL_TOKENS` |
| Granting permission even when there is no request, and not granting permission when exactly one token is available | `RL_GRANT` |
| Changing the saturation comparison from `<` to `<=` | Passed (when equal, either choice yields the same value) |
| Resetting the register for mutation 4 to zero | Pass (used only for mutation 4) |
