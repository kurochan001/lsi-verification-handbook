# Measuring fault injection detection rates with an explicit denominator

[日本語](README.ja.md)

This is a training material that conducts a fault injection campaign from start to finish using the RTL of [Lockstep monitoring](../local-lockstep-monitor/README.md). The exercise separately checks fault-list generation, injection, classification of results into four categories, detection rate and its interval, and the justification for exclusions made before injection.

**This is a campaign for training material. It is not a claim of diagnostic coverage (DC) or ASIL under ISO 26262.** The exercise defines its own classification labels, denominators, and exclusion rules. They have not been checked against the applicable clauses of ISO 26262-5 (2018).

The subject RTL (`examples/local-lockstep-monitor/rtl/lockstep_monitor.sv`) is not edited and is referenced as is. The files in this example are only the runner, model, testbench, and exclusion ledger.

## Flow

```mermaid
flowchart LR
  accTitle: Flow of the fault injection campaign
  accDescr: Extract flip-flops from the circuit to build the fault list. Record structural exclusions, inject and classify faults in both RTL and model, and report the resulting rates and intervals with their denominators.
  Y["Extract flip-flops using Yosys"] --> L["Fault list: all bits × 3 types × all cycles"]
  Y --> K["Connectivity analysis: whether faults reach the observed outputs"]
  K --> X["Exclusion ledger (with reasons and hashes)"]
  L --> S["Extraction (smoke) / Full coverage (nightly)"]
  X --> S
  S --> R["RTL: injection via force and rewriting"]
  S --> M["Same fault in independent models"]
  R --> C{"Column matches every cycle"}
  M --> C
  C --> Q["Four categories"] --> T["Rate with a stated denominator and an exact confidence interval"]
```

## Subject and observed output

Both cores (`acc0` and `acc1`) perform the same operations. The lockstep monitor compares the values listed below and asserts `error` and enters the safe state on a mismatch. Only the cores' next values are compared; the output registers (`result`, `done`) are not compared.

| Category | Signal | Handling in classification |
| --- | --- | --- |
| Functional output | `result`, `done` | Compare with golden execution every cycle |
| Safety mechanism alarms | `error` | Treat rising edges not present in golden execution as "detected" |
| State notifications | `safe`, `error_code` | Not used for classification (the effect of `safe` appears in the functional output as an unacceptable operation) |

## Fault list

- **Target bits**: Extract the flip-flop cell and its output name from the netlist after running `proc` and `opt_clean` in Yosys. There are 7 registers and 29 bits (`acc0`, `acc1`, and `result` each have 8; `error_code` has 2; `error`, `safe`, and `done` each have 1).
- **Reasons for not doing it by hand**: Picking up the `reg` declaration in the RTL also includes the combinational variables `next0` and `next1` (16 bits) inside `always @*`. They are not flip-flops, so even if injected, they are overwritten in the next evaluation, inflating the denominator. The runner cross-checks the extraction results against the model state (`STATE` in `model.py`) written from the specification.
- **Fault types**: There are three types: single-cycle inversion (inverting the value immediately after the rising edge of that cycle, which is cleared by the next update) and stuck-at-0 and stuck-at-1 faults that persist (fixing the value from that cycle until the end).
- **Injection time**: All 21 cycles of the golden run.
- **Population**: 29 bits × 3 fault types × 21 cycles = 1,827 faults.

## Injection method: Rewriting in the simulator and `force`

We chose injection in the simulator rather than adding injection ports to the RTL copy.

- **Reason for choice**: The circuit under test is the distributed RTL itself, as confirmed by its matching hash. The injection logic does not affect normal operation and is absent from the synthesized circuit. The fault list is also extracted from the same RTL.
- **Method**: For a one-cycle inversion, the testbench changes the bit through a hierarchical reference. Stuck-at: Stuck-at sets `force` to that bit and `release` before the next fault. `campaign.py` generates both forms of injection from the extracted register list and saves them in `injector.svh` in the output directory.
- **Readback**: Read the bit back immediately after each injection. For an inversion it must be the complement of its original value. For a stuck-at fault it must equal the forced value.
- **Weakness**: Relies on hierarchy names and the simulator's `force`. Names change in the netlist after synthesis, so they cannot be used as-is. The Icarus Verilog 14.0 development build supported writing through a variable bit-select and applying `force` to a constant bit-select. Not executed in kirimasim.

## Workload

The testbench issues 12 operations using the handshake, with idle cycles between operations. The operations include LOAD, ADD, XOR, and an illegal opcode. The testbench reacts as follows. `Workload` in `model.py` reproduces the same behavior line by line. The golden-run trace checks that they agree.

- After issuing the operation, wait for `done`. If it does not arrive after waiting for 4 cycles, it ends as "stalled".
- Upon seeing `error`, issue `recover` in the next cycle. If it is an illegal instruction alert, proceed to the next operation; otherwise, retry the same operation. If the retry exceeds 2 times, it ends as "abandoned".
- If it exceeds 96 cycles, it ends as "capped".

The golden execution takes 21 cycles, and there is one alert due to an illegal instruction.

## Classification rules

Compare the sequence of golden execution and fault-injected execution cycle by cycle. Apply them in order from top to bottom.

| Order | Category | Condition |
| --- | --- | --- |
| 1 | Timeout | Execution stalled or reached the limit. Do not consider an execution that does not end as safe even if an alert is raised. |
| 2 | Safety mechanism detects | A rising edge of an alert not present in the golden occurs at the same cycle or earlier than the cycle where the functional output first diverges. |
| 3 | Not detected and the output differs | Functional outputs differ, an alarm present in the golden run is missing, or the runs have different lengths. |
| 4 | No effect | None of the above (functional output and alerts match in all cycles, and execution completed to the end). |

A transition to a safe state where `result` becomes 0 in the same cycle as the alarm is counted as 2.

## Pre-exclusions and ledger

From each bit of each flip-flop, trace forward through the netlist to determine the reachable outputs. Since a cell's input is considered to affect all outputs, the traced range is wider than reality, and items determined to be unreachable are truly unreachable. Exclude bits that do not reach any of the three observed outputs (`result`, `done`, `error`).

- **Result**: Exclusions involve only 2 bits of `error_code`, and this register reaches only its own output. The number of faults is 126.
- **Ledger**: `exclusions.json` lists the bits to exclude, reachable outputs, reasons, and the hash of the subject RTL. The runner re-analyzes each time, confirming that it matches the ledger and that the RTL hash has not changed. If the subject RTL is changed, this example fails until the ledger is reviewed.
- **Simulation backing**: The 126 excluded faults are simulated each time, and it is confirmed that all have "no effect".
- **Target**: 1,827 − 126 = 1,701 faults.

## Rate definition and interval

| Rate | Numerator | Denominator |
| --- | --- | --- |
| Detection rate | Safety mechanism detects | Affected faults = detected + undetected with discrepancy + timeout (only for the target faults) |
| Percentage of unaffected | No effect | Target faults |

Count timeouts on the undetected side.

### Population value

Values obtained by classifying all 1,701 target faults in the model (in nightly runs, execute all faults on the RTL and verify consistency with the model).

| Category | Number of faults |
| --- | --- |
| No effect | 355 |
| Safety mechanism detects | 714 |
| Not detected and the output differs | 546 |
| Timeout | 86 |

The detection rate is 714/1,346 = 53.0%, and the unaffected rate is 355/1,701 = 20.9%.

The breakdown by register (in the order of stuck-at/transition faults) is as follows, revealing where weaknesses lie.

| Register | Detected | No effect | Discrepancy | Timeout |
| --- | --- | --- | --- | --- |
| `acc0` | 104 / 228 | 48 / 78 | 16 / 30 | 0 / 0 |
| `acc1` | 104 / 258 | 64 / 78 | 0 / 0 | 0 / 0 |
| `result` | 0 / 0 | 0 / 46 | 168 / 290 | 0 / 0 |
| `done` | 0 / 0 | 0 / 2 | 21 / 21 | 0 / 19 |
| `error` | 20 / 0 | 0 / 11 | 0 / 0 | 1 / 31 |
| `safe` | 0 / 0 | 4 / 24 | 0 / 0 | 17 / 18 |

- At least 80% of the differences are in `result`. This is because the comparator compares the core's next value but does not compare the output register.
- Part of `acc0` differs without the discrepancy being detected. Resynchronization of recovery (`acc1 <= acc0`) copies `acc0` without verification, so if `acc0` flips during the safe state, an incorrect value spreads to core 1 and `result`.
- One stuck-at fault in `error` times out. Because the workload repeats recovery and cannot proceed to the operation.

### Interval (smoke) at extraction

For smoke, 300 faults are selected without duplication from the 1,701 target faults, determined by the seed. Based on the classified count, an exact binomial interval (Clopper-Pearson, two-sided, α/2 in each tail, α=0.001) is applied.

- **Results for seed 17**: Detection rate is 126/230=54.8%, interval is 43.8–65.5%. The proportion of no impact is 70/300=23.3%, interval is 15.9–32.1%. Both include the population value.
- **Interval width**: The half-width for the detection rate is approximately 3.29 × √(p(1−p)/230) = 0.108. To halve the width, four times the number of faults are required.
- **Probability of false rejection**: Each verdict uses two intervals, so the target for their combined probability is at most 0.002. Sampling without replacement has less dispersion than the binomial distribution, making the interval conservative.
- **Empirical probability measurement**: Use only the model’s classifications and repeat the same check with 2,000 fixed seeds. It missed once. The upper limit is 12. At the specified probability of 0.002, the expected count is 4 and the probability of more than 12 occurrences is below 1%. Since this check fixes the seed, it produces the same result every time.

The nightly run exercises all 1,827 faults in RTL, compares them against the model, and also samples faults with three seeds.

### When the comparator is weakened (nightly)

An exhaustive campaign on the existing mutation 1 (the comparison ignores bit 0) reduces the detection rate from 53.0% to 50.4%, with the number detected falling from 714 to 670. Which bit's detection decreased can be traced in `faults.json`.

## Fixed faults (17)

Faults manually classified and assigned termination behavior from the golden execution cycles (0 LOAD, 1 ADD, 2–3 idle, 4 XOR, 5 ADD, 6 idle, 7 LOAD, 8 ADD, 9 illegal instruction, 10 return, 11 XOR, 12–13 idle, 14 ADD, 15 LOAD, 16 ADD, 17 idle, 18 XOR, 19–20 subsequent idle). Requires that the classifications in both the RTL and the model match the manually assigned classifications.

| Fault | Category | Termination behavior | Scenario |
| --- | --- | --- | --- |
| `acc1[3]` inversion, 6 | No effect | Complete | Overwritten and cleared by the next LOAD |
| `acc1[2]` inversion, 2 | Detected | Complete | Detected by the next XOR; the final value is correct after return and re-execution |
| `done` stuck-at-1 | Discrepancy | Complete | Misses completion, executes the same ADD twice |
| `safe` inversion, 2 | Timeout | Stall | Silently stops accepting operations |
| `acc1[0]` stuck at 1, 0 | Detected | Give up | Inconsistent on each retry |
| `error` inversion, 2 | Detected | Complete | False alarm |
| `acc0[4]` inversion, 9 | Discrepancy | Complete | Resynchronization on recovery can propagate an error introduced in the safe state |
| `result[5]` inversion, 12 | Discrepancy | Complete | Output registers are not compared |
| `error_code[1]` inversion, 9 | No effect | Complete | Excluded bits |
| `error` stuck-at-1, 3 | Timeout | Upper limit | Recovery repeats without progressing |
| `acc0[0]` inversion, 0 | Detected | Complete | Bit 0 (excluded from comparison due to mutation 1) |
| `acc1[0]` inversion, 2 | Detected | Complete | As above |
| `done` stuck-at-0, 0 | Timeout | Stall | Completion does not arrive |
| `result[7]` stuck at 1, 0 | Discrepancy | Complete | Output differs from the first cycle |
| `acc0[6]` inverted, 19 | No effect | Complete | Not used after the last operation |
| `acc1[5]` stuck-at-1 | Detected | Complete | Comparison of upper bits |
| `acc0[3]` stuck at 1, 0 | Detected | Complete | The alert fires early, but the incorrect value persists until the end after recovery (final `result` is 142, golden is 126) |

The final case shows that even if the classification is 'detected', the result is not necessarily correct. The classification is determined by the time of the first alert, and the correctness of the system's response after the alert (here, resynchronization and retry) is a separate issue.

## Configuration

| File | Description |
| --- | --- |
| `run.py` | Runner. Plan fixation, extraction, ledger cross-checking, injection, cross-checking, classification, aggregation, evidence |
| `campaign.py` | Netlist parsing, connectivity analysis, fault-injection generation, classification, exact confidence intervals, and aggregation |
| `model.py` | Model written from the subject specification, workload reflecting testbench responses, fault application, population |
| `tb/fault_campaign_tb.sv` | Testbench that sequentially executes all faults in a single run and writes per-cycle columns |
| `exclusions.json` | Exclusion ledger |
| `requirements.json` | 6 requirements and 25 targets |
| `tests/test_campaign.py` | 17 self-tests |

## How to run

Icarus Verilog and the fixed version of YoWASP Yosys are required.

```sh
python3 examples/local-fault-campaign/run.py --out artifacts/fault-campaign-smoke
python3 examples/local-fault-campaign/run.py --profile nightly --out artifacts/fault-campaign-nightly
python3 -m unittest discover -s examples/local-fault-campaign/tests -v
```

You can specify Yosys with `--yosys` and simulators with `--iverilog` and `--vvp`. `--demo-bug N` (1–4) demonstrates failures by running mutations N on a normal plan.

The output directory retains `manifest.json`, `summary.json`, `junit.xml`, `yosys/netlist.json`, `cones.json`, the generated `injector.svh`, `faults.txt` and `trace.txt` for each run, per-fault records `faults.json`, the summary `campaign.json`, and `coverage.json`. Approximately 1 MB for smoke tests and approximately 3 MB for nightly tests.

## JUnit and mutations

smoke has 26 cases, nightly has 32 cases.

| Type | Count | Description |
| --- | --- | --- |
| Normal-case verification | 13 (nightly 19) | Tools, extraction, fault register, validation of exclusions, golden run, known-answer checks for classification and counting, fixed faults, sampling and intervals, interval calibration, totals and targets. Nightly runs the exhaustive sweep, measures the detection rate for mutation 1, and adds seeds |
| Subject mutations | 4 | 1 and 2 (comparison and containment errors) are `FC_MODEL`, 3 and 4 (return value and illegal instruction errors) are `FC_GOLDEN` |
| Injection errors | 3 | 1: Register mix-up (`FC_MODEL`), 2: Not inverted (`FC_INJECT`), 3: Create a list from `reg` declarations (`FC_INVENTORY`) |
| Classifier and aggregation errors | 5 | Mutation 1 classifies a timeout as having no effect, 2 ignores alarm order, 3 compares only the last row, and 5 counts an alarm that never occurred as a detection (`FC_CLASSIFY`). Mutation 4 includes excluded faults in the denominator (`FC_ACCOUNT`). |
| Ledger errors | 1 | Reject the ledger where `done[0]` was incorrectly excluded, showing that 61 of the 63 faults are not impact-free |

Classifier errors are found using 9 manually determined synthetic sequences (`run.py` of `KNOWN`) The same classifier processes both the RTL trace and the model trace. Comparing their classifications cannot reveal a defect in the classifier itself.

## Additional injected faults

In a working copy, one error was injected into the subject RTL, testbench, and this example's code respectively, and smoke was executed In a copy with a modified subject RTL, the ledger hash is updated (as if reviewed) to verify whether errors can be found through behavioral inspection alone

| Fault | Main confirmations that failed |
| --- | --- |
| RTL: Core 1 is not resynchronized on recovery | Fixed faults, extraction |
| RTL: Comparison is only on the lower 4 bits | Fixed faults, extraction |
| RTL: Core 1's XOR is OR | Golden run, evidence for exclusions, and stuck-at faults |
| RTL: Does not output `done` with XOR | Golden run, evidence for exclusions, and stuck-at faults |
| RTL: Sets notification of illegal instruction to 1 | Golden run, evidence for exclusions, and stuck-at faults |
| RTL: Do not drive `result` to 0 in the safe state | Fixed faults, extraction |
| Testbench: The wait limit is one too long | Fixed faults, extraction |
| Testbench: Injection is one cycle late | Evidence for exclusions, stuck-at faults, and sampling |
| Testbench: Does not return the number of retries after completion | Fixed faults, extraction |
| Connection analysis: Does not trace flip-flop inputs | Ledger |
| Classifier: Detects only when the alarm is strictly earlier | Classifier known answers, stuck-at faults |
| Interval: set α to 0.5 | Extraction interval |

All 12 failed the smoke test. In the first version, only the sampled faults exposed the comparison restricted to the low four bits and the failure to reset the retry count. The fixed faults missed both defects. The fixed fault set now includes a flip of `acc1[5]` to exercise comparison of higher bits and a stuck-at-1 fault on `acc0[3]` to generate repeated alarms. The fixed cases now expose both defects.

## Verification scope and limitations

- **Fault models**: only single-bit inversions and stuck faults of flip-flops. Does not handle combinational logic, wiring, clock, and reset faults, simultaneous multi-bit faults, or transient faults of varying durations.
- **Population**: pertains to 21 cycles of one workload. The rate is the value in this workload, not an inherent property of the circuit. Changing the workload changes the rate.
- **Exclusions**: Based solely on structural reachability. Faults unreachable from the value range (e.g., unused value ranges) are simulated without exclusion.
- **Model independence**: The model was written from the specification table in the subject README, but by the same person who read the subject RTL. The testbench behavior is a direct reflection of the model. If both share the same misunderstanding, it will not be found in the comparison. Manual classification of fixed faults is one of the countermeasures.
- **Category**: The times of the first alarm and the first mismatch determine the classification. It does not assess the correctness of the response after an alarm (see the stuck-at-1 case for `acc0[3]`).
- **Section**: The intervals capture sampling error only. They do not account for bias in workload selection.
- **Standard**: This work has not been cross-checked against ISO 26262 terminology such as safe, residual, or latent faults, or against its method for calculating diagnostic coverage. Do not use the classification and rates in this example as standard metrics.
- **Unexecuted**: This example has not been run on Linux, with kirimasim, or through the integrated runner.

## Verification record

On 2026-11-21, the following were verified on macOS arm64, Python 3.13, Icarus Verilog 14.0 development version, and YoWASP version Yosys 0.70.

- smoke (seed 17): 26 passed, approximately 8 seconds. nightly (`--timeout 60`, seeds 17–19): 32 passed, approximately 9 seconds.
- Among all 1,827 faults, the RTL’s per-cycle columns and termination matched the model.
- 17 self-tests passed (approximately 23 seconds). The self-tests create a temporary directory under `/tmp` and also verify handling relative paths to the YoWASP version of Yosys.
- All 12 of the above "additional injected faults" failed in smoke.
