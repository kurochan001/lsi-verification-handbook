# Verifying APB registers

[日本語](README.ja.md)

An example that verifies a 32-bit APB register circuit using an input sequence created in Python and a SystemVerilog reference model. No commercial simulator is required to run on Icarus Verilog. Run boundary tests, seeded random transfers, three deliberately faulty variants, and a requirements-and-coverage check.

## Matching order from SETUP to completion

Maintains the state during SETUP and wait, reflecting normal writes only on the ACCESS completion edge.

```mermaid
flowchart LR
  accTitle: Matching order from SETUP to completion
  accDescr: Maintains the state during SETUP and wait, reflecting normal writes only on the ACCESS completion edge.
  S["SETUP: Present the request"] --> A["ACCESS: Hold the request"] --> R{"PREADY？"}
  R -- "0" --> A
  R -- "1" --> C["Cross-check read and error responses"] --> U["Cross-check normal writes and event updates"]
```

For PENDING, an incoming event takes priority over W1C if both occur together. Include side-effect-free error writes in comparisons for normal cases.

<a id="1-対象とレジスタ仕様"></a>

## 1. Target and register specifications

Refer to [Step-by-step migration guide](../../docs/method/uvm-migration-guide.md) when migrating to UVM. Organize the mapping of requirements, goals, and configurations between the UVM example using the same RTL, indicating conditions to retain and checks to add during migration.

Uses signals including PREADY and PSLVERR introduced in APB3. Address width is 8 bits, data width is 32 bits, with a single slave. PSTRB, PPROT, multiple slave selection, and UVM RAL are not implemented. This is not a test to certify compliance with the entire APB standard.

| Byte address | Name | Access | Behavior |
| --- | --- | --- | --- |
| `0x00` | CONFIG | RW | 32-bit configuration value. Reset value 0 |
| `0x04` | ID | RO | Fixed value `0x41504233`. Writes are errors. |
| `0x08` | PENDING | W1C | Lower 4-bit event hold. Clear the bits written with 1. The upper 28 bits read as 0; writes are ignored. |
| Others | Unassigned and unaligned. | Error | Read value is 0; writes have no side effects. |

This peripheral specifies the following operations as its specification.

- Synchronous reset `rst_n=0`, captured on the clock rising edge, initializes CONFIG, PENDING, and wait states. Transfers are not accepted during reset.
- Drive SETUP (`PSEL=1, PENABLE=0`) for one cycle, then enter ACCESS with both signals high. Complete the transfer on the rising edge when `PSEL && PENABLE && PREADY` is asserted.
- `WAIT_CYCLES=0/1/3` waits for ACCESS of each transfer for 0/1/3 cycles. The same wait time is applied to error transfers.
- Setting values and W1C updates occur only upon completion. No side effects from bus writes occur during SETUP or wait states.
- External input `events[3:0]` is sampled every clock. If an event and W1C for the same bit occur simultaneously, **Prioritize events and hold 1**. The read value is the state immediately before the completion edge.
- PSLVERR is set to 1 only in the completion cycle, and 0 otherwise. Error transfers do not change CONFIG or PENDING via bus operations. However, capture of independent events continues.
- For consecutive transfers to the same slave, PSEL can be kept at 1, and PENABLE is reset to 0 for each transfer, inserting SETUP.

APB error responses do not always guarantee 'no side effects'. State retention during errors, read values of 0, priority of W1C and events, and synchronous reset are **Specifications of this explanatory circuit**. The protocol reference is [Arm AMBA APB Protocol Specification (IHI 0024)](https://developer.arm.com/documentation/ihi0024/latest/).

## 2. What to determine

| Checks | Comparison and observation |
| --- | --- |
| Read and write | Five categories: CONFIG, ID, PENDING, unassigned, and unaligned, × read/write Compare responses and states |
| Wait states | Predict PREADY from the reference model's elapsed cycles Detect insufficient or excessive wait times |
| Side effects | Compare the external outputs of CONFIG and PENDING every clock cycle to detect premature updates and updates during errors. |
| W1C | The reference model applies clear and event operations bit by bit. Verify zero writes, full clears, and conflicts on the same bit. |
| Reset | Verify resets during IDLE, SETUP, and ACCESS, and subsequent reads. Check that PREADY and PSLVERR are 0 during reset and that transfers are not completed. |
| Master input sequence | Monitor the transition from SETUP to ACCESS, request holding during wait states, and SETUP between continuous transfers. |

CONFIG and PENDING are functional outputs of the example circuit and serve as observation points. Per-cycle comparisons also catch transient incorrect updates that a subsequent write could hide from bus reads. The DUT uses a masked approach, while the reference model calculates W1C via bitwise updates. This is a procedural checker; it is not an example using SVA or a covergroup database.

`requirements.json` defines 10 targets for address classification × operation, 3 targets for representative data, 3 targets for W1C, 3 targets for reset, 1 target for continuous transfer, and 1 target for wait states. With wait=0, wait states are explicitly excluded and **Requirement 5 items, 20 targets** applies; with wait=1/3, **Requirement 6 items, 21 targets** applies. Each configuration is evaluated independently and is not supplemented by observations from other configurations.

Coverage is output as `COVER` after passing the comparison of that cycle. Aggregation is applied only when the entire normal case is completed and the expected number of checks matches. Mutation cases are not counted toward achieving the normal functionality goal. This target number is a range selected for explanatory purposes and does not cover all items of the product register specification.

## 3. Run locally

Prepare Python 3.10 or later and Icarus Verilog's `iverilog` and `vvp`, and execute from the repository root.

```sh
python3 examples/local-apb/run.py --wait 1
python3 -m unittest discover -s examples/local-apb/tests -v
```

The smoke profile runs one boundary case, one random seed with 200 transfers, three mutation cases, and one coverage check, giving **6 JUnit tests per configuration**. The nightly profile expands random testing to 3 seeds with 2,000 transfers each, giving **8 JUnit tests per configuration**. `--transactions` specifies the number of random transfers per seed. The clock count also includes SETUP cycles, waits, resets, and other overhead.

```sh
python3 examples/local-apb/run.py --wait 3 --profile nightly --seed 73
# Short re-execution. Specify a new directory for the output each time.
python3 examples/local-apb/run.py --wait 1 --seed 73 --transactions 40 --out artifacts/apb-replay-73
```

Input generation can be reproduced with a seed. For strict re-execution, also include the `manifest.json` source hash, tool version, and all input sequences. Since the runner uses [IRQ example process execution and termination judgment processing](../local-irq-cdc/run.py), keep the entire `examples` set, not just `local-apb` alone.

## 4. Verify detection capability with intentional faults.

| `--demo-bug` | Defects | Expected detection label |
| --- | --- | --- |
| 1 | Rewrite CONFIG with SETUP | `APB_STATE` |
| 2 | Prioritize W1C over events when they occur simultaneously | `APB_W1C` |
| 3 | Modify CONFIG with an error write | `APB_ERROR_SIDE_EFFECT` |

Require that three types of mutations are executed separately even in normal regression and can be detected by the specified comparison. The following is a demo that introduces defects into normal cases and verifies exit code 1 and JUnit failure.

```sh
python3 examples/local-apb/run.py --wait 1 --demo-bug 2
```

If a mutation survives, it is a failure. Build failure, timeout, other errors, and exits without completion records do not count as successful mutation detection. Verify with the runner's 12 tests: 3 configurations, 3 types of defects, input reproducibility, missing targets, prevention of mutation coverage contamination, abnormal termination, and prevention of overwriting existing evidence.

## 5. Execution and evidence per configuration

Run the three configurations of wait states 0, 1, and 3 independently, one configuration each, using `--wait`. Failures can be selected with `--demo-bug 1/2/3`, and seeds with `--seed`. The runner returns a non-zero exit code for failures, and JUnit is used for result display.

Save the following to the output destination (default is `artifacts/apb-local-timestamp/`).

- `manifest.json`: settings, seed, planned cases, all clock inputs, source hash.
- `tools.json` and `builds.json`: tool version, build command, and results.
- Per-case directory: `vectors.txt`, logs, VCD waveforms, `result.json`.
- `coverage.json`, `summary.json`, and `junit.xml`: counts of requirement success/failure, unmet/excluded, and completion/mutation detection.

## 6. Run results

On 2026-10-26, the 12 runner tests and all nightly configurations (wait=0/1/3) were checked with Python 3.14.7 and the Icarus Verilog 14.0 development build. Each configuration achieved the target of 20/20 or 21/21, and detected three types of mutations. Nightly runs each of the default seeds 17 through 19 for 2,000 transfers.

On 2026-10-26, smoke tests for three configurations succeeded in the Icarus Verilog 11.0 environment, and using the saved `summary.json` and `manifest.json`, we confirmed that the target was met for each configuration, that three types of mutations were detected, and that the planned five cases were completed.

When applying the design example to a product, add the actual register specifications, reset method, access attributes, byte enable, interrupt connections, and software operation order. Also refer to [Cross-validation among features](../../docs/method/feature-interaction-verification.md) and [Continuous regression](../../docs/method/continuous-regression.md).

[APB and interrupt combination verification example](../local-apb-irq/README.md) connects an interrupt output to this circuit. Continue with verification combining mask, W1C, events, and multiple interrupt sources.
