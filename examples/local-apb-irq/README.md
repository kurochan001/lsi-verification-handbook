# APB and interrupt integration

[日本語](README.ja.md)

This example verifies setting a mask from APB, event occurrence, interrupt output, acknowledgment via W1C, and interrupt release. Instantiate [Existing APB register circuit](../local-apb/rtl/apb_regs.sv) unchanged and derive one interrupt output for all four sources from their pending state and mask. No commercial tools are required; Python and Icarus Verilog are used.

## 1. Integrated circuit specification

| Byte address | Name | Usage in this example |
| --- | --- | --- |
| `0x00` | CONFIG / MASK | The low four bits enable the individual interrupt sources. 1 enables, 0 masks. The upper 28 bits are also readable and writable but do not affect interrupts. |
| `0x04` | ID | Fixed value `0x41504233`, read-only. |
| `0x08` | PENDING | The lower 4 bits indicate the event hold state. W1C. Upper bits read as 0; writes are ignored. |
| Others | Unassigned and unaligned. | Error response. No state changes due to bus writes. |

The mask affects only the interrupt output. Events occurring while masked are held in the PENDING state, and the interrupt is output when the mask is later released. Re-applying the mask does not clear the held state.

The next state of each bit is cleared by a completed W1C operation, then set by the event in that clock cycle. If a clear and an event overlap on the same bit, the event takes priority. The interrupt is `|(PENDING & MASK)` and follows the post-register-update state as combinational logic. Even if a mask update and an event overlap on the same transfer-complete edge, the output is derived from the updated mask and the held state.

If several enabled sources are pending, clearing only some of them leaves the interrupt asserted. Clear or unmask all active causes. Synchronous reset clears the mask and the held state to zero and deasserts the interrupt.

APB SETUP and ACCESS, waits of 0, 1 or 3 cycles, and error responses follow [Specifications for the APB standalone example](../local-apb/README.md#1-target-and-register-specifications). Event capture continues independently of bus operations even during SETUP, wait states, or error response clocks. Event inputs are assumed to be clock-synchronized. When handling asynchronous inputs, CDC is verified separately.

```mermaid
flowchart LR
  B["APB operations: mask setting, W1C, and read"] --> R["Existing apb_regs"]
  E["Four synchronous event sources"] --> R
  R --> P["PENDING: Retained even while masked"]
  R --> M["MASK: Lower 4 bits of CONFIG"]
  P --> I["IRQ is the logical OR of enabled pending sources"]
  M --> I
```

This example simulates software configuration and acknowledgment via bus operation sequences. It is not configured to execute a CPU or actual firmware. Use PENDING in the APB circuit as the sole stored pending state, without adding a second copy through the existing single-source `irq_pending` module.

## 2. Interactions to verify

| Item | Stimulus and pass conditions |
| --- | --- |
| Hold during mask → release | Inject an event during mask and confirm hold by reading PENDING. IRQ asserts when enabled |
| Remask | Release only IRQ while leaving the pending state intact |
| W1C and re-assertion | For each interrupt source, exercise every combination of mask, clear, and event and compare the latched state and IRQ. |
| Multiple causes | Enable two causes, maintain the IRQ after clearing the first one, and release it upon the final clear |
| Mask update and event | Generate an event on the same completion edge as the update to enable/disable, and compare the state after the update |
| Bus wait, error, and event | Do not miss events during SETUP, wait states, or error responses, and do not cause side effects from incomplete writes |
| Reset and recovery | Reset during the IRQ output to release it, and then have the IRQ assert again with a new event PREADY and PSLVERR must be 0 during reset. |

The SystemVerilog reference model compares APB responses, read values, CONFIG, PENDING, and IRQ every clock cycle. W1C calculates expected values through bit-by-bit updates, and IRQ calculates them by scanning the validity of each bit. Internal signals of the implementation and IRQ outputs are not used to generate expected values. It also monitors request holding during the SETUP phase and wait states of transfers.

The testbench compares CONFIG and PENDING at observation outputs of the integrated circuit. Observing the registers directly also reveals incorrect intermediate updates that APB reads alone would miss. The checker compares the response signals before the rising clock edge, then compares the registers and IRQ after the NBA updates.

The main cross of `requirements.json` is **4 interrupt sources × 2 mask states × 2 clear states × 2 event states = 32 targets**. Record this cross only if each bit has a prior hold state. Including ordering, simultaneous operation, multiple sources, event phase, and reset gives 9 requirements and 44 targets for wait=0 and 10 requirements and 45 targets for wait=1/3. In the wait=0 configuration, exclude the wait-state coverage target and record the reason.

This is an exhaustive coverage of the selected explanatory targets. Aggregate observations only after all checks in the passing normal cases finish. Coverage from another configuration or a mutation case cannot fill gaps. Fail regression if mandatory targets are missing. Not measurement values from the SVA or covergroup DB.

## 3. Run locally

Prepare Python 3.10 or later and Icarus Verilog's `iverilog` and `vvp`, and execute from the repository root.

```sh
python3 examples/local-apb-irq/run.py --wait 1
python3 -m unittest discover -s examples/local-apb-irq/tests -v
python3 examples/local-apb-irq/run.py --wait 3 --profile nightly --seed 73
```

| Profile | Normal cases | Mutation cases | Mandatory target determination | JUnit / Configuration |
| --- | --- | --- | --- | --- |
| smoke | Boundary 1 + Random 1, 200 seed transfers | 3 | 1 | 6 |
| nightly | Boundary 1 + Random 3, 2,000 seed transfers | 3 | 1 | 8 |

The randomized transfers vary the address, read/write direction, data, and reset. They also vary which events occur on the SETUP, wait, and completion cycles. Hit the required coverage crosses with directed tests and use random sequences to explore different histories. The configuration does not fill all 32 targets with random trials alone.

Specify the number of random transfers for one seed with `--transactions`, and the starting seed with `--seed`. For exact reproducibility, cross-check all saved inputs, source hashes, and tool versions. `--out` does not overwrite existing directories.

Because it depends on process execution and termination judgment for existing APB RTL and the IRQ example, keep the entire `examples` set. The runner and checker for this example are extended based on the APB standalone example.

## 4. Detect intentional defects

| Mutation | Defect in the interface | Expected detection label |
| --- | --- | --- |
| 1 | Do not pass masked events to PENDING | `APB_IRQ_PENDING` |
| 2 | Ignore the mask when generating IRQ | `APB_IRQ_OUTPUT` |
| 3 | Holds the IRQ and does not clear it even after W1C | `APB_IRQ_RELEASE` |

Do not introduce mutations into the existing APB RTL; execute the three types of mutations in the interface separately. The normal regression must also detect the three types of mutations with the specified comparison. Next is a demo that introduces defects into the normal case as well and verifies exit code 1 and JUnit failure.

```sh
python3 examples/local-apb-irq/run.py --wait 1 --demo-bug 1
```

A surviving mutation fails the test. A build failure, timeout, unexpected error or exit without a completion record is a verdict error. The runner's 12 tests verify three configurations, mutation detection, seed and input reproducibility, missing targets, coverage contamination prevention, detection of broken responses or master inputs, and prevention of evidence overwrites.

## 5. Execution and evidence per configuration

Execute the three configurations of wait=0/1/3 one by one using `--wait`. Failures can be selected with `--demo-bug 1/2/3`, and seeds with `--seed`. The runner returns a non-zero exit code for failures, and JUnit is used for result display.

Save manifests, source hashes, tool versions, build results, per-case inputs, logs, VCD waveforms, observations, unmet items, exclusions, aggregations, and JUnit reports to the output destination (default `artifacts/apb-irq-local-timestamp/`).

## 6. Run results

On 2026-10-26, the runner's 12 tests and all three nightly configurations were verified using Python 3.14.7 and the Icarus Verilog 14.0 development version. Each configuration achieved the 44/44 or 45/45 target and detected three types of mutations. Nightly runs 2,000 transfers each for seeds 17 through 19.

On 2026-10-26, all three smoke configurations also passed with Icarus Verilog 11.0. The archived `summary.json` and `manifest.json` show that each configuration reached all 44 or all 45 goals, detected the three mutation types, and completed the five planned cases.

When deploying to products, cross-check interrupt polarity, level/pulse methods, CPU-side acknowledgments, priority and shared interrupts, CDC, and the order constraints of the actual register specifications and software. Also refer to [Cross-validation among features](../../docs/method/feature-interaction-verification.md) and [Continuous regression](../../docs/method/continuous-regression.md).

## Cross-model measurement and selection of additional cases

[Local comparison example](../local-apb-irq-coverage/README.md) reuses the unmodified RTL, catalog, boundary tests, and random tests from this example. It separately measures two-factor targets that include the prior PENDING value, high-priority coverage crosses, and timing at offsets of one edge before and after. Select additional candidates from actual observations and compare execution volume for detecting the original 44/45 targets and six types of erroneous implementations using re-execution that does not reuse learning results.

The testbench adds optional `+TRACE=path` output and `REGISTER_MUTATION` (default 0) for assessing detection capability. The usual command, output, and JUnit counts are maintained.
