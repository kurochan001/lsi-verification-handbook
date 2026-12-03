# Verifying a multi-cycle divider with 32-bit simulation and reduced-width proofs

[日本語](README.ja.md)

This is a teaching example of a multi-cycle divider that computes the quotient one bit at a time, used in CPU division instructions. Errors are likely to occur in special results such as division by zero, signed overflow, the sign of the remainder, the boundary condition for ending with a short path, and cycles where processing cancellation and completion overlap. It is rare for 32-bit random numbers to hit these cases. For example, the probability that the absolute values of the dividend and divisor become equal is approximately 2^-32. In this example, 32-bit and 8-bit designs are verified via simulation with boundary values and random stimuli, while 4-bit and 8-bit designs are verified via formal verification for all inputs.

## Special cases take 1 cycle; otherwise, W steps.

```mermaid
flowchart LR
  accTitle: Processing flow of the multi-cycle divider
  accDescr: If the accepted division is division by zero, signed overflow, or the case where the absolute value of the dividend is smaller than the divisor, the result is output in the next cycle. Otherwise, perform the W-step restoring method on the absolute value, then apply the sign at the end. The result is held until it is received. Cancellation and reset discard the ongoing division and unread results.
  I["Acceptance: dividend, divisor, and presence or absence of sign"] --> C{"Division by zero, overflow, and <br/> absolute value smaller than the divisor"}
  C -->|Yes| O["Result in the next cycle"]
  C -->|No| S["W-step restoring method on the absolute value <br/>one step shifts the quotient by one bit"]
  S --> G["Apply signs to the quotient and remainder"]
  G --> O
  O --> H["Hold until received"]
  F["Flush and reset"] -.->|Discard in-progress and unread results| S
  F -.-> H
```

## Specification

Results conform to the definition in the RISC-V [M-extension division instructions](https://github.com/riscv/riscv-isa-manual/blob/main/src/unpriv/m-st-ext.adoc) (Division Operations).

| Condition | Quotient | Remainder | From acceptance to result |
| --- | --- | --- | --- |
| Divisor is 0 | All bits are 1 | Dividend | 1 cycle |
| Signed, minimum value ÷ -1 (overflow) | Dividend | 0 | 1 cycle |
| The absolute value of the dividend is smaller than the absolute value of the divisor | 0 | Dividend | 1 cycle |
| Otherwise | Round toward zero | Same sign as the dividend | W+1 cycles |

The quotient is truncated toward zero and the remainder takes the sign of the dividend, for example as follows:

| Dividend | Divisor | Quotient | Remainder |
| --- | --- | --- | --- |
| 7 | -2 | -3 | 1 |
| -7 | 2 | -3 | -1 |
| -7 | -2 | 3 | -1 |

- **Acceptance**: Accepted by `in_valid && in_ready`. `in_ready` is 1 only when processing is not in progress, there is no unread result, and `flush` is 0.
- **Result**: Hold the quotient and remainder until `out_ready` arrives during `out_valid`.
- **Cancellation**: `flush` discards the in-progress division and unread results. Cancellation still takes priority when it arrives in the same cycle as the final step.
- **Reset**: With synchronous reset, discard the ongoing division and its result.

## Sharing between the two methods

| Method | Width | Scope | What to check |
| --- | --- | --- | --- |
| Simulation ([`run.py`](run.py)) | 32 and 8 bits | All combinations of boundary values and random stimuli | Results, latency, hold, and cancellation at actual widths |
| Formal ([`formal.py`](formal.py)) | 4- and 8-bit | All dividend, divisor, and input columns | Matching of `/` and `%` operators with results for special cases, delay, hold, and cancellation |

The RTL is a single code with width `W` as a parameter. The eight-bit proof rules out width-independent errors in sign handling, short-path conditions, and cancellation priority for every eight-bit input. However, it does not prove correctness for 32 bits. Errors in width-dependent parts, such as counter width and minimum-value constants, are verified with 32-bit simulation.

## Simulation

The Python expected values are written according to the specification text, covering division by zero, overflow, truncation toward zero, and the sign of the remainder. The reference calculation does not use the RTL’s restoring algorithm. The cycle-level model represents acceptance, delay, hold, and cancellation.

The testbench cross-checks `in_ready`, `out_valid`, held values, and valid results every cycle. Record the dividend and divisor categories when the request is accepted. Credit the target only when the corresponding result is checked. Cancellation is distinguished by the number of cycles since acceptance, whether it is intermediate, the final step, or an unread result.

The fixed scenario executes in the following order.

1. All combinations of 10 boundary values (0, 1, 2, 3, 7, maximum value, minimum value, minimum value + 1, -2, -1) for both signed and unsigned types.
2. Pairs with equal absolute values, pairs where the remainder signs differ, and pairs where the most significant bit is 1 in unsigned representation.
3. When delaying the result by 3 cycles (division with W+1 cycles and division with 1 cycle).
4. Cancellation at all points from 1 to W+1 cycles after acceptance, and cancellation of unread results
5. Reset during processing

Random stimuli mix boundary values (30%), pairs with equal absolute values (10%), waiting cycles, cancellations, and rare resets. [Requirements catalog](requirements.json) lists 4 requirements and 16 targets. Both configurations reach 16 goals with fixed scenarios only.

## Formal verification

In `ifdef FORMAL` of [`divider.sv`](rtl/divider.sv), records and properties holding the accepted dividend and divisor are written. The expected values are the Verilog `/` and `%` operators, including the case of division by zero. Signed overflow matches the specification: `/` results are truncated to the width and become the minimum value, while `%` becomes 0.

| Properties | Description |
| --- | --- |
| `ap_quotient` and `ap_remainder` | While the result is valid, the quotient and remainder match the expected values |
| `ap_latency` | The result appears 1 cycle (special case) or W+1 cycles after acceptance |
| `ap_completion` | Without cancellation or reset, the result of the accepted division will definitely appear at the above point |
| `ap_hold` | While waiting, hold the result |
| `ap_flush` and `ap_reset` | On the cycle after cancellation or reset, no division is in progress and no unread result remains. |
| `ai_partial` and 5 others | Relationship between the partial remainder and partial quotient during processing, divisor, sign, elapsed cycles, unfinished division, and current state (auxiliary invariant) |

### Auxiliary invariant and induction depth

The k-induction inductive step shows that if a property holds for a sequence of k cycles starting from any state, it also holds in the next cycle. Any state includes intermediate partial remainders that are not reachable from any division. There are two ways to exclude these. One is to write the relationship between the values being processed as an auxiliary invariant. In this example, `ai_partial` indicates that the quotient and remainder obtained by dividing the processed upper bits by the divisor match the partial quotient and partial remainder, and the remaining lower bits are left in the upper part of `quo`. The other is to set the induction depth longer than a single division. In that case, unreachable intermediate states will inevitably produce incorrect results within the assumed interval, leading to a contradiction.

| Width | Auxiliary invariant | Minimum depth at which induction closes | Proof time |
| --- | --- | --- | --- |
| 4 | None | 7 | Less than 1 second |
| 8 | None | 11 | Approximately 25 seconds |
| 8 | Present | 2 | Approximately 10 seconds |
| 16 | None (depth 18) | Does not complete within 10 minutes | － |
| 16 | Yes (depth 2) | Does not complete within 10 minutes | － |

Without auxiliary invariants, the minimum depth is W+3, which grows with the width. This is because to demonstrate that a result is produced, it is necessary to backtrack from the result point to the acceptance point. With auxiliary invariants, the depth can be kept at 2, but conditions involving multiplication are heavy on the solver; for 16-bit, neither method completed within 10 minutes (measured in the version before adding `ap_completion`). This is why the width is reduced for proof and 32-bit is verified by simulation.

The regression proof uses a depth of 12 with auxiliary invariants included. Since the base case fully includes one 8-bit division, the circuit with `--demo-bug` injected errors becomes FAIL with a concrete counterexample rather than UNKNOWN for induction.

### Task

Six tasks per configuration, totaling 12 JUnit tests.

- `divider-proof`: Proves 15 assertions using k-induction at depth 12.
- `scenario-cover`: Check seven coverage goals: division by zero, overflow, equal magnitudes with opposite signs, a negative dividend and positive divisor with nonzero remainder, unsigned operands with both most significant bits set to 1, holding for three consecutive cycles, and cancellation at the final step.
- Four types of mutations: require counterexamples for scheduled assertions using BMC with depth 16.

## Deliberate implementation faults

| ID | Faulty implementation | Simulation detection label | Formal counterexamples |
| --- | --- | --- | --- |
| 1 | Set the quotient of zero division to 0 | `DIV_DATA` | `ap_quotient` |
| 2 | Assign the sign of the quotient, not the dividend, to the remainder | `DIV_DATA` | `ap_remainder` |
| 3 | Complete in 1 cycle even when absolute values are equal | `DIV_CONTROL` | `ap_latency` (quotient and remainder both fail simultaneously) |
| 4 | Prioritize completion over cancellation occurring simultaneously with the last step | `DIV_CONTROL` | `ap_flush` |

With only the 200 random division operations per seed, each of seeds 17 through 19 detects mutations 1 through 3. Mutation 3 can be detected because 10% of the random stimuli are pairs with equal absolute values. None of the tested seeds detected mutation 4 at 32 bits. Only one tested seed detected it at 8 bits. This is because the cancellation must overlap exactly with the last step. In the self-test, it is confirmed that the cancellation at the last step is not included in the 32-bit random stimuli. Formal verification finds it as a counterexample at the 11th step in 8-bit.

## Run the example

```sh
python3 examples/local-divider/run.py --out artifacts/divider
python3 examples/local-divider/run.py --profile nightly --out artifacts/divider-nightly
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-divider/formal.py
python3 -m unittest discover -s examples/local-divider/tests -v
```

Simulation uses [Shared procedure](../local-common/README.md), and the configurations are `w32` and `w8`. Smoke tests run 200 divisions × 1 seed, and nightly tests run 2000 divisions × 3 seeds, in addition to the fixed scenarios. JUnit has 7/9 cases per configuration and 14/18 cases overall. Formal uses [Shared formal verification procedure](../local-formal-common/README.md), configurations use `w4` and `w8`, and there are 12 JUnit cases. There are 8 self-tests.

## Verification scope

On 2026-10-31, with Python 3.14.7 and Icarus Verilog 14.0 development version, smoke/nightly runs for both configurations, 16 targets, 4 types of mutations, and 8 self-tests succeeded. On the same day, with the YoWASP version of Yosys, SBY, and Z3 (a fixed version of the common formal procedure), 12 formal tasks succeeded. The 8-bit proof took about 30 seconds, and the entire run took about a minute and a half. Introducing four types of mutations into proof tasks caused all of them to fail. A mutation drops the result when both operands are negative by leaving `out_valid` low. Both `ap_completion` and `ai_pending` fail with a counterexample. With Verilator 5.052 `--lint-only -Wall`, there are no warnings for W=4, 8, or 32, or for any mutation from 0 to 4.

This example covers only restoring division, one bit at a time. This example does not cover high-radix division such as SRT, early termination using a leading-zero count, sharing logic with a multiplier, area, or operating frequency. Formal proofs are for 4-bit and 8-bit cases; 16-bit and larger cases did not complete within 10 minutes.
