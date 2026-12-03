# Proving that reset produces known values from arbitrary initial states

[日本語](README.ja.md)

The register value immediately after power-on is undetermined. RTL simulation represents this as X, but when `if` or `case` conditions are X, the simulator executes the branch on the "false" or "no match" side. If that branch happens to assign the correct value, X disappears and the waveform looks clean. In the actual circuit, the register is either 0 or 1, and the other branch may be taken. This is X optimism.

In this material, for a small pipeline mixing registers with reset and registers without reset, we formally prove the following two items without determining the initial value of any register.

- Within a specified number of cycles from reset, the specified output and register values become determined.
- Unknown initial values in unreset data registers must not propagate anywhere except to `out_data` while `out_valid` is asserted.

Additionally, two errors are shown that pass in simulation starting from X but produce counterexamples in formal verification.

The behavior of reset and clock stop is handled by [Example of clock stop and reset](../local-clock-reset/README.md), and X in powered-off regions is handled by [Example of multiple power domains](../local-power-domains/README.md). The formal verification procedure is described in [Formal verification procedure](../../docs/method/formal-verification.md).

## Circuit under test

[`reset_x_unit.sv`](rtl/reset_x_unit.sv) is a pipeline with `STAGES` stages. It accepts input and outputs after `STAGES` cycles.

| Register | Reset | Point at which the value is determined |
| --- | --- | --- |
| Flush counter `init`, first-stage valid bit `v[0]`, addition-width setting `step`, output counter `count`, and error flag `err` | Yes (synchronous) | Clock edge where `rst` is 1 |
| Valid bits for stage 2 onward, starting at `v[1]` | None | The value from the preceding stage flows in. Stage j is j edges after the reset edge |
| Data register `d[0]` onwards | None | When valid data is written. Until then, it remains undefined. |

Since there is no reset for valid bits from the second stage onward, undefined valid bits remain in the pipeline immediately after reset. The circuit lowers `ready` between the reset edge and the `STAGES-1` edge, and does not output the last valid bit to `out_valid` during that period. This `STAGES-1` cycle corresponds to the "N cycles" in the specification. Reset is sufficient for one cycle.

The output specification is as follows.

| Output | Specification |
| --- | --- |
| `ready` | Goes high `STAGES-1` edges after the reset edge. Zero until then. |
| `out_valid` | One when `ready` is 1 and the last stage is valid. |
| `out_data` | Only meaningful when `out_valid` is 1. May be undefined when 0. |
| `odd` | Parity of `out_data` when `out_valid` is 1. 0 when 0. |
| `count` | A 4-bit counter that increments by 1 per output (or by 2 if `step` is 1). |
| `err` | Becomes 1 if an input arrives when `ready` is 0. Held until reset. |

Observational outputs such as `stage_valid_o` are for checking and are not included in the functionality.

## Unconstrained initial state

With Yosys 0.70 and SBY (smtbmc, Z3), I tried the following two.

- Registers without an initial value specified. smtbmc assigns an arbitrary value in the initial state.
- Registers with `(* anyinit *)` attached. Likewise, the initial value becomes arbitrary.

I checked reachability in a small circuit and confirmed that both registers can become 1 in the first step. This tutorial uses the former. This is because nothing needs to be added to the target RTL. The RTL has neither `initial` nor initial values in declarations (self-tests verify this).

The proof does not assume that reset is asserted first. There are zero assumptions. All checks start only after observing a clock edge with `rst` high (`f_seen`).

## Properties to prove formally

[`reset_x_formal.sv`](reset_x_formal.sv) has two sets of checks. Switched by parameter `VALUES`.

### Compare two replicas (`VALUES=0`)

Place two copies of the same circuit and provide the same inputs. The registers in the two copies start from independently chosen arbitrary values. After reset, if a signal is always equal in both copies, the signal does not depend on the initial value and is determined solely by the inputs. Define this as the definition of "value being determined".

| Checks | Description |
| --- | --- |
| `ap_known_ready` | `ready` are equal |
| `ap_known_stream` | `out_valid` is equal in both copies, and when it is 1, `out_data` is also equal |
| `ap_known_odd` | `odd` are equal |
| `ap_known_count`, `ap_known_err`, `ap_known_step` | The counter, error flag, and settings are equal |
| `ap_known_stages` | The valid bit at stage j is equal after j edges from reset |
| `ai_known_init`, `ai_known_data` | Induction auxiliary. The flash counter equals the elapsed cycle count. Data in valid stages are equal. |

Do not compare `out_data` while `out_valid` is 0. The `cp_unknown_data` reachability check confirms that during this interval the two copies can actually have different values of `out_data`. Undefined values truly exist; they are merely hidden.

### Compare with values (`VALUES=1`)

The two replicas may converge to the same incorrect value. For example, even if the counter reset value is 1, the two replicas match. Therefore, a separate check compares one replica against the value.

| Checks | Description |
| --- | --- |
| `ap_reset_values` | Immediately after the reset edge, `out_valid`, `odd`, `count`, `err`, `step`, and `v[0]` are 0 |
| `ap_ready_time` | `ready` becomes exactly 1 after the `STAGES-1` edge following reset |
| `ap_valid_model`, `ap_count_model`, `ap_err_model` | Matches a small model with a defined initial value |
| `ai_step_model`, `ai_init_model`, `ai_stage_model` | Induction auxiliary |

Both sets are proven unbounded using k-induction (depth 5). The data values themselves are not compared against the model.

## What simulation checks

[`reset_x_tb.sv`](tb/reset_x_tb.sv) provides input one line per cycle and compares the output after the edge with the expected value of [Reference model](model.py) using `!==`. If X appears on an output whose value is determined by the specification, it fails. The reference model holds undefined as `None` and does not compare locations where the specification does not determine a value (`out_data` when `out_valid` is 0, valid bits that have not yet flowed through).

The register values at power-on are tested in four combinations.

| Initial setup | Description |
| --- | --- |
| X | Do not set anything. Normal initial setup for RTL simulation |
| zeros | Start with all registers set to 0 |
| ones | Start with all registers set to 1. |
| mixed | Start with the flash counter at 0, `step` at 1, and `err` at 1. |

The expected values are the same for all four cases. This is because the specification requires that the output does not depend on the power-on value.

### Goals

[`requirements.json`](requirements.json) lists 6 requirements and 21 targets.

| Requirement | Goals |
| --- | --- |
| RX-POWER | Four starting conditions: X, zeros, ones, and mixed. |
| RX-RESET | One-cycle reset, long reset, and reset while data is flowing. |
| RX-FLUSH | The rising edge of `ready`, known values for every stage's valid bit at that edge, and rejection of inputs during a flush |
| RX-DATA | Indeterminacy during invalid `out_data`, pass, continuous, odd and even parity |
| RX-COUNT | Addition width 1 and 2, one cycle |
| RX-ERR | Release in set, hold, and reset |

## Six errors and the tests that find them

| ID | Fault | Simulation from X | Proof (two replicas) | Proof (value) |
| --- | --- | --- | --- | --- |
| 1 | No reset in the counter | `RX_COUNT` | `ap_known_count` | Do not execute |
| 2 | Not constraining `odd` with `out_valid` | `RX_ODD` | `ap_known_odd` | Do not execute |
| 3 | `ready` is one cycle early | `RX_READY` | `ap_known_stream` | `ap_ready_time` |
| 4 | The error flag reset exits only while the flash counter is 0 (`if`) | **Passes** | `ap_known_err` | Do not execute |
| 5 | The reset of setting `step` exits only while the flash counter is 0 (`case`) | **Passes** | `ap_known_step` | Do not execute |
| 6 | The counter's reset value is 1 | `RX_COUNT` | **Passes** | `ap_reset_values` |

### Errors missed by simulation (4 and 5)

Fault 4 clears the error flag on reset only if the flush counter is nonzero.

```systemverilog
if (rst && init != 0) err <= 1'b0;
else if (err)         err <= 1'b1;
else                  err <= refuse;
```

After the first correct reset, `rst` can be 1 while the flush counter is 0 only from the second cycle of an extended reset onward. By then `err` is already 0. It behaves identically to the correct circuit. Differences occur only immediately after power-on. If the flush counter powers up at 0 and `err` at 1, the initial reset leaves `err` uncleared, so `err` stays at 1.

In a simulation starting from X, `init` is X, so the first condition is X. `if` treats X as false, the subsequent `else if (err)` also becomes false due to X, and the final branch assigns 0 to `err`. X disappears within one cycle, matching the expected value. Error 5 causes the same issue with `default` in `case (init)`.

The results for each starting point are as follows.

| Initial setup | Error 4 | Error 5 |
| --- | --- | --- |
| X | Pass (missed) | Pass (missed) |
| ones | Pass (missed). The reset takes effect because the flash counter is not zero. | Pass (missed) |
| mixed | `RX_ERR` | `RX_COUNT` |

Whether the error is found by filling the initial value with 0 or 1 depends on how it is filled. Without choosing an initial fill pattern, formal verification finds a counterexample that starts with the flush counter at 0 and the flag at 1. In the configuration that starts from X, none of the three nightly random seeds detects these two faults.

### Errors missed by two-copy comparison (6)

Even if the reset value is incorrect, both copies will have the same incorrect value. `known-misses-mutation6` records as diagnosis that two-copy checks pass up to depth 12. Value-comparison checks produce counterexamples. "Value determination" and "correct value" are verified separately.

## Run the example

```sh
python3 examples/local-reset-x-formal/run.py --out artifacts/reset-x
python3 examples/local-reset-x-formal/run.py --profile nightly --out artifacts/reset-x-nightly
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-reset-x-formal/formal.py --out artifacts/reset-x-formal
python3 -m unittest discover -s examples/local-reset-x-formal/tests
```

`run.py` uses [Shared simulation runner](../local-common/README.md), and `formal.py` uses [Shared formal verification procedure](../local-formal-common/README.md). The options are as described for both.

There are two configurations. `stages3` has 3 stages and 8-bit data, `stages2` has 2 stages and 4-bit data, and this is the same for simulation and formal verification.

| Run the example | Breakdown of 1 configuration | JUnit |
| --- | --- | --- |
| Simulation smoke | Four directed scenarios (one per startup method), one random seed over 300 cycles, six detections, four diagnostics for missed detections, and one pass/fail check | 32 items |
| Simulation nightly | 3 random seeds (3000 cycles each) | 36 items |
| Formal verification | 2 proofs + 1 reachability + 7 counterexamples + 1 missed diagnosis | 22 items |

`--demo-bug 1..6` (formal is `1..4`) injects errors into the normal check side. In simulation, mutations 4 and 5 fail only the fixed scenario with mixed initial values. The fixed scenario starting from X passes.

## Evidence

Simulation saves per-line inputs and expected values, waveforms, logs for `COVER` and `COUNT`, and `manifest.json`, `coverage.json`, `summary.json`, and `junit.xml`. Formal saves SBY settings and logs per task, a list of loaded assert and cover items, waveforms and witnesses for counterexamples and reachability examples.

## Verification scope

- The target is a small circuit with a single clock and synchronous reset. It does not handle asynchronous reset, reset deassertion timing (recovery/removal), multiple clocks, or multiple reset domains.
- We define "value is determined" as two replicas with arbitrary two-valued initial values matching. We do not represent metastability or voltages that are neither 0 nor 1.
- Proofs are two-valued. We do not use checks that propagate X itself (such as simulator X-propagation extensions or formal features that handle X). We do not handle X pessimism (where a value that is actually determined becomes X in simulation).
- We do not compare data values against the model. Equality between the two replicas and matching in simulation are the only considerations.
- We do not handle initial values of memory (arrays). The data register is a single vector.
- The method to set the power-on value in simulation is hierarchical assignment from the testbench. The simulator's initial-value randomization feature is not used.
- How `if` and `case` handle X is determined by the behavior specified in the IEEE 1800 language standard. The clause number is unmatched.
- The only tools verified are those recorded below. Verilator is used only for linting.

## Verification record

Verification was performed on 2026-11-21 using macOS arm64, Python 3.13.15 (formal 3.14.7), Icarus Verilog 14.0 development version, YoWASP version Yosys 0.70 and SBY, Z3 4.15.3, and Verilator 5.052 (lint only).

- Simulation: 32 smoke and 36 nightly tests passed. Both configurations have 21 goals, 12 detected, and 8 missed diagnoses. It finishes in a few seconds.
- All 22 formal tasks produced the expected result: four proofs, two cover tasks, 14 counterexamples, and two diagnostic runs demonstrating missed faults. The total time is about 40 seconds.
- Ran `--demo-bug 4` and `5` in nightly, and confirmed that fixed scenarios starting with X and random tests passed, while only those starting with mixed failed.
- 23 self-tests passed.
- RTL has 0 warnings for `verilator --lint-only -Wall` across 2 configurations and 0 to 6 mutations.

This example has not been run on Linux or with kirimasim.
