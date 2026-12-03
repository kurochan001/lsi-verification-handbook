# Running formal verification for AHB-Lite and AXI4-Lite locally

[日本語](README.ja.md)

A tutorial that adds safety proofs, bounded data checks, reachability, and mutation detection to the execution examples of [AHB-Lite](../local-ahb/README.md) and [AXI4-Lite](../local-axi/README.md). Executed using Yosys, SymbiYosys (SBY), and Z3 without commercial EDA licenses. Treated as a separate verification plan and evidence from random simulation.

## Pose different questions for the same configuration.

Separate safety proofs, data BMC, and reachability into distinct tasks, and verify the checker's sensitivity to mutations and overconstraints.

```mermaid
flowchart TD
  accTitle: Pose different questions for the same configuration.
  accDescr: Separate safety proofs, data BMC, and reachability into distinct tasks, and verify the checker's sensitivity to mutations and overconstraints.
  R["Three AHB configurations and two AXI-Lite configurations"] --> H["Fix the RTL, harness, and assumptions."]
  H --> P["Safety: prove"]
  H --> B["Data: BMC with depth 12"]
  H --> C["Normal goal: cover"]
  H --> N["Mutation and permanent reset diagnosis"]
  P --> E["Judgment and evidence per configuration and task"]
  B --> E
  C --> E
  N --> E
```

Distinguish between completion of prove and data comparison up to finite depth. Even if prove for permanent reset passes, it is not treated as a result confirming normal operation.

## 1. Setup and execution

Use a POSIX environment and Python 3.10 or later. Install the verified package from [requirements](tools-requirements.txt) into a temporary virtual environment. Use the fixed versions of YoWASP and Z3 from the existing FIFO example; do not install them system-wide.

```sh
python3 -m venv /tmp/lsi-bus-formal-venv
. /tmp/lsi-bus-formal-venv/bin/activate
python3 -m pip install -r examples/local-bus-formal/tools-requirements.txt
python3 examples/local-bus-formal/run.py --out artifacts/bus-formal-all
```

Run from the repository root. If reusing an existing virtual environment, do not overwrite it; activate that environment and verify the package version. [YoWASP](https://yowasp.org/) is an unofficial distribution of the WebAssembly version. Save the actual versions of the package, tools, and Python.

```sh
python3 examples/local-bus-formal/run.py --bus ahb --configuration ahb-wait3 --out artifacts/formal-ahb-wait3
python3 examples/local-bus-formal/run.py --bus axi --configuration axi-delay2 --out artifacts/formal-axi-delay2
python3 -m unittest discover -s examples/local-bus-formal/tests -v
```

The default is all 5 configurations. For AHB, you can select `ahb-wait0`, `ahb-wait1`, or `ahb-wait3`; for AXI, you can select `axi-delay0` or `axi-delay2`. The 12 self-tests can be run without a formal tool and are separate from the commands that execute actual proofs.

## 2. Tasks and scope of guarantees

Execute the following 9 tasks in each configuration and output JUnit **45 tests** for all 5 configurations.

| Task | Required outcome | Meaning of results |
| --- | --- | --- |
| safety-proof | prove PASS and induction completion | Prove the following safety properties unboundedly under assumptions |
| data-bmc | bmc PASS, default depth 12 | No counterexamples up to that depth for target properties including data and response comparisons |
| scenario-cover | Achievement of all goals and witness | Obtain paths to AHB 8/AXI 12 goals |
| detect-mutation1〜4 | Expected assert FAIL and counterexample | Sensitivity check of the verification environment to detect the four existing mutation types |
| overconstrained-proof | prove PASS | Result when always assuming reset as a diagnosis |
| detect-overconstraint | No normal target reached through depth 12 | Detection that normal operation cannot be confirmed with the above overconstraint |

`--bound 12` is the default for BMC and cover. Can be changed in the range of 12 to 100. The deeper the setting, the more execution time and memory are consumed. In prove mode, 12 limits the induction search. A PASS with completed induction proves the property beyond 12 cycles.

For data-bmc and the mutation BMC runs, interpret the results within the configured search depth. With the long waits in `ahb-wait3` and `axi-delay2`, depth 12 permits only one write and the subsequent readback. Data defects depending on two or more writes are confirmed with a configuration having short waits or at `--bound 20` or higher.

`--timeout` sets a separate timeout for each tool fetch and each SBY task. The default is 120 seconds. Shorten the internal SBY limit slightly, and also stop the process group on the outside. TIMEOUT and UNKNOWN are not converted to success. An existing directory specified by `--out` will not be overwritten.

## 3. What to Prove and Compare

### AHB-Lite

In normal prove, the **3 Properties** of response timing, reset response, and transition from the first half to the second half of ERROR are proven. In BMC, data comparison `ap_data` is added, and a total of 4 properties are checked.

The harness records the accepted address, size, direction, and elapsed time, and compares the expected ready and ERROR responses. In the data phase, it does not follow the current HADDR, but maps the accepted request to HWDATA.

The 8 covers are: normal write, normal read, pipeline, ERROR first half, ERROR completion, narrow-size write, reset during transfer, and subsequent read recovery. Instead of a harness that proves all burst rules of HTRANS and HBURST, it checks the acceptance and response contracts of the existing circuit. Allow invalid addresses and oversized HSIZE values in the stimulus so that the example’s specified error behavior is checked.

### AXI4-Lite

In normal prove, prove **11 properties**, which adds five inductive auxiliary invariants to the six properties of READY and VALID generation timing, B/R response holding, causal relationship between responses and preceding requests, and reset. In BMC, add comparison of data/response content `ap_payload` and inspect a total of 12 properties.

The auxiliary conditions are: mutual exclusion between DUT read processing and RVALID, range of the wait counter, consistency of write processing, BVALID, and accepted slots, and consistency between the range of elapsed time in the reference model and the wait state. The four conditions on the DUT side are added as asserts that are valid only at the time of RTL `FORMAL` definition. **These conditions must be proved as well. Do not introduce them as assumptions**. The circuit operation during normal simulation is not changed.

The 12 covers are: AW-first, W-first, simultaneous, B-wait, R-wait, WSTRB=0, concurrent read/write, error response, reset with one-sided request, reset during response pending, recovery, and write to the same address while waiting for R.

Although some AXI4-Lite implementations can handle multiple in-flight transfers, this circuit limits acceptance to one per direction. This is not a verification example for AXI4 multiple beats, IDs, or out-of-order.

### Method for tracking data

Select one word out of four registers with an arbitrary constant `watched_index` and hold the reference value. Reflect writes to the selected word only in the specification lanes and compare reads of that word. Also compare IDs and error responses.

Because the selection value is not constrained to a specific number, the solver can choose any erroneous word to search for a counterexample. This is not the result of checking only a specific single address. Data-value comparison is bounded model checking (BMC). The result establishes data integrity only through the checked depth. AXI read values are saved upon AR acceptance and are treated as values prior to the write on the same edge. This priority is a register specification unique to this educational material.

## 4. Input assumptions and model limitations

The input assumptions for normal tasks are only the following. After compilation, it is cross-checked against fixed names and counts.

- Common: Reset on the first sampling edge.
- AHB: Hold valid next address and control presented during normal wait states. Write data is also held during wait states. The next request may be canceled after ERROR.
- AXI: Hold VALID and content while raising VALID and waiting for READY for AW/W/AR.

Reset after the first instance, arrival order of AW/W, address, data, WSTRB, and BREADY/RREADY are arbitrary. The proof makes no fairness assumption that the receiver eventually asserts READY. A proof that the response remains stable establishes no eventual transfer if the other endpoint holds READY=0 indefinitely.

Converts the model to observe asynchronous resets at sampling edges using `async2sync` in a single-clock, two-valued model. Reset pulses between edges, recovery/removal, X/Z, CDC, and post-implementation timing are excluded. This example uses immediate assert, assume, and cover statements. It does not demonstrate support for all SVA syntax. [SBY's Verilog extension](https://yosyshq.readthedocs.io/projects/sby/en/stable/verilog.html)

## 5. Mutation and overconstraint diagnosis

| Mutation | Counterexamples required for AHB | Counterexamples required for AXI |
| --- | --- | --- |
| 1 | ap_data: Address and data mismatch | ap_payload: dependency on WDATA after acceptance |
| 2 | ap_data: lane ignored | ap_payload: WSTRB ignored |
| 3 | ap_response: 1-cycle ERROR | ap_valid: BVALID disappearance during wait |
| 4 | ap_data: read LSB inversion | ap_payload: pending RDATA change |

The additional assume of constant reset is included only in the two diagnosis tasks. The proof passes even though none of the normal-operation cover targets is reached. This miss is a finite-depth result. It cannot establish that an arbitrary unreached target is unreachable. Here, actual assumptions are also verified to identify the cause.

```sh
python3 examples/local-bus-formal/run.py --bus ahb --configuration ahb-wait0 --demo-bug 1 --out artifacts/formal-intentional-failure
```

This demo injects mutation 1 into the normal model as well and expects the regression to return exit code 1. In AHB, it can be confirmed that the data BMC fails even if the safety proof passes. Normal cover and mutation detection cases are executed with the original circuit and dedicated mutations, respectively.

## 6. Judgment and Evidence

The output directory contains `manifest.json` with all tasks, assumption and property names, configurations, search depths, package versions, and input hashes. It also stores `tools.json` and its log for the version query, `coverage.json` for each configuration, the results in `summary.json`, and `junit.xml`. For each task, retain the RTL and harness copies, generated SBY configuration, compiled model, all logs, status, VCD and witness for counterexamples/reachability, and individual `result.json`.

From `inventory.json`, cross-check the actually configured parameters, assert/assume/cover against the fixed plan, and reject missing, added, or duplicate-named entries. For prove, require completion of induction. For BMC, require the engine to finish. For cover, require a trace for every goal. For each mutation, require the expected assertion to fail and save both its VCD and its witness. Do not count detection of unrelated crashes, violations of only other asserts, or missing evidence as success.

Aggregate cover for the normal model only by configuration; do not add observations from diagnostics or mutations. The formal AHB 8/AXI 12 goals and the simulation AHB 21/AXI 39 goals are separate plans. Formal reachability does not fill in simulation-side unmet goals. [SBY configuration documentation](https://yosyshq.readthedocs.io/projects/sby/en/stable/reference.html)

## 7. Run results

On 2026-10-27, using the fixed versions of YoWASP, Z3, and Python 3.14.7, 27 AHB 3 configuration tasks and 18 AXI 2 configuration tasks, totaling 45 tasks, produced the expected results. Confirmed 48 normal reachability goals, 20 mutation counterexamples, and diagnostics for 5 configurations of overconstraints. In the AHB demo-bug 1, safety proofs passed, data BMC failed, and the regression ended with exit code 1. The 12 self-tests for judgment and evidence also succeeded.

Extended random verification to include AHB burst, BUSY, and reset during operation, and AXI long response wait, and reset with AW only, W only, B pending, and R pending. Smoke and nightly runs for all 5 configurations have succeeded.
