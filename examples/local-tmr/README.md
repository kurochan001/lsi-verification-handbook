# A TMR control register with majority voting, mismatch detection, and repair

[日本語](README.ja.md)

This is a TMR (Triple Modular Redundancy) example that holds the same value in three registers and outputs the bitwise majority vote. Check masking of a fault in a single redundant channel, mismatch detection, and repair separately from cases outside the fault-tolerance guarantee. Connects to [Verification procedures for aerospace and high-reliability systems](../../docs/method/aerospace-verification.md) and [FDIR subsystem with ECC and watchdog](../local-fdir/README.md).

If reading for the first time, start with [Comparison with normal registers](#comparison-with-normal-registers). Running the three configurations with the same input also allows verification of the difference between SEU and persistent stuck-at faults.

## Configuration and update rules

```mermaid
flowchart LR
  accTitle: Tripled registers and majority-voted output with repair
  accDescr: Hold the written value in all three systems. After updating each system, inject an independent fault mask inversion. Output the majority vote and notify mismatches. During repair, write the majority value back to all three systems.
  W["write_data"] --> A["Register 0 + fault0"]
  W --> B["Register 1 + fault1"]
  W --> C["Register 2 + fault2"]
  A --> V["Bitwise majority vote"]
  B --> V
  C --> V
  V --> O["voted"]
  A --> D["Inconsistencies among the three systems"]
  B --> D
  C --> D
  V -. "Restore via repair_en" .-> W
```

| Item | Contract |
| --- | --- |
| Configuration | Three systems, single clock. The original vector tests use WIDTH values of 8 and 16 bits. The comparison tests use 1, 8, and 32 bits. |
| Reset | Synchronous, active low. Reset takes priority over writes, repair, and fault injection. It clears all three replicas and the repair pulse. |
| Normal write | Retain the same `write_en` in the three systems via `write_data`. Prioritize writes even if they conflict with repair. |
| Output | Majority vote of 0/1 for each bit. If a single system has any bit flip, output the values of the remaining two systems. |
| Mismatch | Output `disagreement=1` if the values of the three systems do not match. This does not mean that the erroneous system can always be identified. |
| Repair | On an edge with disagreement and `repair_en` and no write, return the majority value to all three systems. |
| `repair_attempt` | Indicates a repair attempt in that cycle. For consecutive attempts, it becomes 1 consecutively, and remains 1 even if a re-failure on the same edge leaves a disagreement. |
| Fault injection | XOR `fault0/1/2` to each system after the functional update of each edge. If writing and repairing occur simultaneously, invert the new value. |

The fault mask is a model input for verification. It does not model radiation on silicon or fault-injection pins for flight. If `repair_en=0`, retain the mismatch; if set to 1, attempt repair at the next edge. During repeated injection, the value is inverted even after repair, and the mismatch persists.

The majority vote for each bit is `(q0 & q1) | (q1 & q2) | (q2 & q0)`. For example, if the values of the same bit are `0, 1, 1`, the result is 1. The existing RTL's `q0/q1/q2` corresponds to the A/B/C systems, `voted` to the majority-voted output, and `disagreement` to the current state's `mismatch`. `disagreement` is a combinational output and is not a signal that determines whether correction is possible.

<a id="保証範囲と限界"></a>

## Scope and limitations

| Fault conditions | Results verified by this circuit |
| --- | --- |
| Inversion of only one system | The majority-voted output is correct. Notifies of a mismatch and can be repaired if the fault does not persist. |
| Different bits in different systems are inverted | If at most one system is incorrect for each bit, the majority output is correct |
| The same bit in two systems is inverted | The majority vote may be incorrect Even if a mismatch is detected, the correct minority side cannot be identified |
| Repair using an incorrect majority value | The incorrect value may be aligned across all three systems, causing the mismatch to disappear |
| All three systems are inverted in the same way | Because they agree on erroneous values, inconsistency detection also fails to operate. |
| Faults in the majority voter, clock, reset, etc. | Outside the scope of guarantee for this register triplication. |

In the limiting case, **Erroneous values or undetected faults actually occurring** is confirmed as the expected result. A passing case does not establish tolerance of faults affecting multiple redundant channels. A uniform fault detection rate or reliability is not calculated without defining a fault model.

<a id="通常レジスタとの比較"></a>

## Comparison with normal registers

[Comparison testbench](tb/tmr_compare_tb.sv) runs the following three configurations simultaneously. The standard width of the comparison test and the standard width of [Normal register](rtl/plain_register.sv) are 32 bits. [Existing TMR RTL](rtl/tmr_register.sv), which is reused in FDIR, is not modified; `WIDTH` and `repair_en` are specified and used. The standard width of the existing RTL itself is 8 bits.

| Configuration / Instance name | Operation without write | After a single SEU |
| --- | --- | --- |
| Ordinary register `plain` | Maintains its held value | An incorrect value appears at the output and remains until a normal rewrite |
| Majority voting only `vote_only` | Maintains the value of each path with `repair_en=0` | Even if the output is correct, a mismatch with the internal error remains |
| With automatic repair `auto_repair` | When `repair_en=1` detects a mismatch, it writes back the majority value. | It maintains the output and recovers the internal state at the next repairable clock edge. |

All three configurations update on the clock rising edge and reset all bits to 0 with a synchronous active-low reset. Normal operation follows the priority order: reset → normal write → repair → hold. In normal operation all three replicas agree. Limiting repair in the existing RTL to cycles with a mismatch therefore leaves the stored value unchanged.

**Maintaining the correct output and repairing the internal state are distinct.** Majority voting alone leaves the error in the faulty replica. If it overlaps with the same bit position as the next fault, the protection premise may be lost.

### Injection of SEU and stuck-at faults

SEU enables the specified `fault0/1/2` or `plain_fault` only once for a rising edge while held. Because the RTL XORs the **Internal held values themselves** after a functional update, errors remain even when the mask is returned to 0. This is not a model that temporarily inverts only the output. During reset, XOR is ignored; otherwise, inversion is applied to the results of write, repair, and hold.

Stuck-at faults persistently fix bit 0 of `force/release`, `vote_only.q0`, and `auto_repair.q0` in the comparison testbench to 0 or 1. Clause 10.6.2 of IEEE 1800-2023 does not permit `force` on a variable bit-select, so the example applies `force` to the entire variable in replica 0. The injected value fixes bit 0 and takes its upper bits from the fault-free replica 1. Since both systems undergo the same write and repair operations, the upper bits will have the same values as when they are not fixed. Verify that the bit remains fixed at the fixed value even when attempting repair and normal writes while holding data opposite to the fixed value. Updates to the upper bits and other systems are not hindered. Repeated XOR injection is not treated as a stuck-at fault.

This `force` is a verification operation that takes precedence over normal procedural assignments, including resets, while active. Do not assert reset during a stuck-at test. Always release the forced fault at the end of each test. After `release` on a variable bit, verify that it initially retains its forced value. Releasing the bit does not immediately restore its normal value. On the next rising edge, the version with automatic repair returns to the correct majority value, while the version without repair holds the incorrect value. The version without repair recovers on subsequent normal rewritings.

The fixed value is constant bit 0. Applying `force` to the entire variable allows execution even on simulators (such as kirimasim) that do not accept `force` on bit selections. It also checks behavior after releasing the held value. This hierarchical reference and `force/release` are simulator-dependent parts of the comparison testbench. Both SEU and stuck-at abstract physical 0/1 faults. X injection is used only with a separate checker negative example.

### Timing from injection to judgment

1. At the clock falling edge, set write, reset, and fault mask. Stuck-at start and release also occur at the falling edge.
2. At the next rising edge, update the RTL and the independent reference model. Wait `#1` (1 ns), then judge after NBA update and combinatorial circuit stabilization.
3. Confirm the mismatch immediately after SEU injection and the inversion of the actual held value of the specified system. Do not treat repair as successful before this observation.
4. At the next falling edge, set the fault mask to 0, keep `write_en=0`, and judge repair at the immediately following rising edge. A normal write can make the copies agree again. That agreement does not demonstrate that repair worked.
5. The system without repair also confirms hold over multiple cycles before rewriting. Remove the previous error before moving to an independent test.

The independent reference model `golden` updates only with reset and normal write history. The DUT for normal registers is also a fault injection target, so it is not used as the correct answer. Build the expected internal state from `golden` and the fault mask specified by the testbench. The DUT's majority-vote output is never used as the expected value. Comparisons use `===`, `!==`, and known-value checks; X/Z are not treated as pass.

### Content of the comparison test

| Tests | Expected result |
| --- | --- |
| No faults | Reset, write, and hold match the reference value for all-0, all-1, alternating bits, and their inverses across all three configurations |
| Single SEU in a normal register | The output differs from the reference value, persists for three hold clocks, and recovers on the next normal write |
| Single SEU across all three systems and all bit positions | Without repair, correct output and internal inconsistency are maintained; with repair, all three systems recover on the clock following the write without a new write |
| Multiple bits in one system | If the other two systems are correct, the output is correct With WIDTH=1, the test becomes a 1-bit test |
| Bit 0 of System 0 and bit 1 of System 1 | Since the bits differ, the majority output is correct. Display `NOT_APPLICABLE` when WIDTH=1 |
| Two-system fault on the same bit | Observe a mismatch with the incorrect majority value and pass as `EXPECTED_LIMITATION same_bit_two_lanes` |
| Automatic repair with an incorrect majority value | Confirm with `EXPECTED_LIMITATION wrong_repair` that the error value spreads to all three systems and the mismatch count becomes 0 while remaining different from the reference value |
| Same error across all three systems | Confirm that mismatches become zero even with erroneous outputs using `EXPECTED_LIMITATION three_lanes_same_error`. |
| stuck-at-0 / 1 | Verify holding opposite values, fixing during repair and write, holding immediately after release, and recovery methods per configuration. |
| Random with seed. | Combine normal write, hold, and single SEU. Write normal values before and after independent SEUs to prevent fault accumulation beyond the protection scope. |

Random sequences are generated by a 32-bit xorshift in the testbench. Reproducible with the same simulator, configuration, seed, and step count. `--seed` accepts non-negative integers from existing runners and passes the lower 32 bits to the comparison testbench. Map seed=0 to internal initial value `0x6d2b79f5`. Record the converted seed in `manifest.json`.

On unexpected behavior, the test logs `CHECK_FAIL TMR_COMPARE` in English and exits with a nonzero status. The log gives the seed, cycle, width, configuration, fault type, target, mask, reference value, values from all three replicas, majority-voted value, disagreement, and repair attempt. Cross-check the runner for exit code, completion marker, test count, three types of limit markers, and the presence of VCD.

## Automated checker and requirement

The Python model determines the majority at each bit position by counting the ones. The RTL AND/OR expressions are not copied as-is. Compare output, mismatch, repair pulse, and all states of the three systems every cycle using single inversions of all systems and all bit positions, writes and repairs, simultaneous inversions simulating common cause, reset during processing, and a mask sequence with seed.

[Requirements catalog](requirements.json) lists 4 requirements and 11 observation targets. Aggregate `COVER` logs for normal success cases by configuration. `limit/*` is not an indicator of protection success, but a target for observing out-of-specification behavior. Distinguish from native covergroup DB, code coverage, and formal proof results.

| Mutation | Faulty implementation | Expected detection |
| --- | --- | --- |
| 1 | Change majority voting to OR. | `TMR_VOTE` |
| 2 | Omit state updates for repair. | `TMR_STATUS` |
| 3 | Repair overwrites new writes. | `TMR_VOTE` |
| 4 | Do not notify mismatches. | `TMR_STATUS` |

Fault injection is stimulus to examine the protection mechanism's response, and mutation is a misimplementation to examine the checker's detection capability. Mutation cases are not added to normal coverage, and compilation failures, timeouts, and different failure labels are not counted as detections.

## Run instructions and evidence

Use Python 3, Icarus Verilog, and vvp, and run from the repository root.

```sh
python3 examples/local-tmr/run.py --profile smoke --out artifacts/tmr-smoke
python3 examples/local-tmr/run.py --profile nightly --out artifacts/tmr-nightly
python3 examples/local-tmr/run.py --profile smoke --seed 123 --out artifacts/tmr-seed123
```

In addition to conventional 8/16-bit vector tests, 1/8/32-bit comparison tests are added. JUnit has 17 smoke tests and 27 nightly tests. Nightly increases the seed from 1 to 3, the additional vector rows per seed from 32 to 128, and the random steps of the comparison TB from 64 to 128. Fixed fault locations, priorities, and corner cases are not omitted in either profile.

Save the hash of the source and generated inputs, `vectors.txt`, `expected.hex` for all cycles, `trace.vcd`, logs, the number of completed items, and coverage by configuration. Cross-check the total scheduled line count, injected cycle count, and number of resets during execution; do not treat incomplete results or zero comparison items as passing. Also refer to [Regression runner](../../tools/REGRESSION.md) and [Additional records](../../PROVENANCE.md#aerospace-20261101).

The comparison test saves `simulation.log`, `manifest.json`, `result.json`, and `trace.vcd` to `comparison-bits32/seed17/`. Because the testbench itself determines the expected values, this test has no `vectors.txt` or `expected.hex`. The width of the comparison target is 1 to 32 bits.

Open `trace.vcd` in the waveform viewer and trace `golden`, `plain.q`, `vote_only.q0/q1/q2`, `auto_repair.q0/q1/q2`, `vote_q/repair_q`, `vote_bad/repair_bad`, `write_en`, `plain_fault`, `fault0/1/2`, and `phase_id`. With a single SEU, only one internal system changes after the injection edge, and only `auto_repair` returns to agreement on the next rising edge. `phase_id` indicates 1 for normal operation, 2 for a typical register SEU, 3 for an SEU affecting all systems and all bits, 4 for multiple bits in one system, 5 for different bit positions, 6 through 8 for three types of boundary conditions, 9/10 for stuck-at-0/1, 11 for random, and 12 for the final reset. For stuck-at faults, examine `stuck_active`, `stuck_fixed`, and bit 0, and compare the interval that does not recover despite repair attempts with the recovery after deassertion. The `phase` string is for logging; the VCD uses the `phase_id` number.

To run only the comparison TB and specify WIDTH, seed, and waveform, use the following.

```sh
mkdir -p artifacts/tmr-compare
iverilog -g2012 -s tmr_compare_tb -Ptmr_compare_tb.WIDTH=32 \
  -o artifacts/tmr-compare/tmr.vvp examples/local-tmr/rtl/plain_register.sv \
  examples/local-tmr/rtl/tmr_register.sv examples/local-tmr/tb/tmr_compare_tb.sv
vvp artifacts/tmr-compare/tmr.vvp +SEED=17 +STEPS=64 +WAVE=artifacts/tmr-compare/trace.vcd
```

### Execution confirmation and exclusions

On 2026-11-18, comparison tests and existing tests were executed with Icarus Verilog/vvp 14.0 (devel, `s20260301-411-gca6b8d376`). We checked SEUs, stuck-at faults, protection-limit cases, and seeded random tests at WIDTH=1, 8, and 32. Self-tests also verify reproducibility with the same seed, sequence changes with a different seed, detection of incorrect majority decisions, missing repairs, missing mismatch notifications, and non-zero exit when X enters the internal state. This does not mean that the comparison TB was executed on other simulators.

The targets are inversion of 0/1 in register hold values and persistent fixation of bit 0 in system 0. Faults in common inputs, clocks, resets, the majority voter itself, wiring delays, metastability, and physical characteristics of radiation are not modeled. `disagreement=0` reports agreement among the three replicas. All three can still hold the same incorrect data.

On a physical chip, constrain synthesis to preserve all three RTL replicas and check the synthesized netlist. Also assess physical separation against common-cause faults, routing and timing, and protection of the majority voter. This cannot be verified solely by the RTL functional tests in this material. For product-specific implementation assumptions, also verify primary sources for devices such as [AMD TMR Subsystem design rules](https://docs.amd.com/r/en-US/pg268-tmr/TMR-Design-Rules).
