# Verifying two power domains with X injection and checkers generated from a power intent table

[日本語](README.ja.md)

Registers in powered-off domains lose their values. Ordinary RTL simulation does not model power loss. Registers retain their values when a domain is switched off, which can hide missing isolation or initialization. This tutorial writes power intent in a single table (JSON) and generates from it a wrapper that sets all registers in the domain to X while OFF, and a checker for isolation values, power states, and control ordering. The expected-value model also reads the same table.

The table uses a custom format defined for this tutorial. It is not UPF (IEEE 1801), nor does it replace power-aware simulation that reads UPF. [Verifying low-power designs](../../docs/method/low-power-verification.md) covers the scope of the overall approach and the parts that cannot be executed in this repository.

[Example of low-power control](../local-power/README.md) uses one power domain, an isolation value of zero, and hand-coded X injection to check the sequence from draining pending work through wake-up. This example adds the following points.

| Aspect | [Example of low-power control](../local-power/README.md) | This example |
| --- | --- | --- |
| Area | One | Always-on and two dependent domains (B turns on only when A is on) |
| X injection and checking | Written manually in RTL and testbench | Generated from the power intent table |
| Isolation values | 0 | Three types: 0, 1, and the previous value |
| Hold | Retention enabled or disabled for the entire power domain | Mix of registers that are retained and those that are not within a single region |
| Order | Power-down, save, isolate, and stop for a single region | Injection order between regions, and the order of isolation, reset, and power |

## Generated from the table

```mermaid
flowchart LR
  accTitle: Generate X injection, checker, and expected values from the power intent table
  accDescr: The power intent table specifies regions, registers and whether they are retained, output isolation values, and legal power states and transitions. The generator cross-checks the table with the RTL register declarations, then outputs a single module that handles setting registers to X during the OFF state, checking isolation values, and verifying the order of power states and controls. The expected-value model also reads the same table to determine the values visible to the always-on side from the request and value ledger. The testbench runs the RTL and the generated module together.
  T["power_intent.json<br/>Regions, registers, isolation values, states, and transitions"] --> A["Table and RTL cross-check<br/>Register excesses and deficiencies"]
  R["rtl/pd_domain_a.sv, pd_domain_b.sv"] --> A
  A --> G["gen.py"]
  G --> M["pd_power_model.sv<br/>Injection, isolation values, states, and order"]
  T --> P["model.py<br/>Expected values from requests and ledger"]
  P --> V["vectors.txt"]
  M --> S["Run with Icarus Verilog"]
  V --> S
  D["rtl/pd_top.sv"] --> S
  S --> J["Determine using CHECK_LABEL, COVER, and COUNT"]
```

The module `pd_power_model` output by [`gen.py`](gen.py) has three parts. It is created every time it is built, so it never becomes older than the table.

- **X injection**: While the power domain is 0, apply X to all registers in the table using `force`. When the power returns to 1, `release`. Variables that have been `release` remain X until they are assigned again. Registers not rewritten by reset or restore remain as X.
- **Isolation value check**: Compare the output against the table values (0, all bits 1, or the value visible before isolation) on each clock cycle while isolation is active. If even one bit on an always-on output is X, fail before comparing the values.
- **Power state and sequence check** rejects power states or transitions absent from the table, powering down before isolation, and releasing reset or isolation before the stabilization wait has elapsed. At the point when resume is complete, also compare that retained registers hold their pre-cut values and non-retained registers hold reset values.

## Power intent table

The contents of [`power_intent.json`](power_intent.json) are as follows.

| Area | Register | Hold | Output and isolation value | Required area |
| --- | --- | --- | --- | --- |
| A | `acc` (8 bits) | Yes | `a_sum`: 0 | None |
| A | `scratch` (8 bits), `fired` (1 bit) | No | `a_last`: previous value, `a_idle_n`: 1 | |
| B | `mode` (4-bit) | Yes | `b_mode`: previous value | A |
| B | `count` (8 bits) | No | `b_count`: 0 | |

| Power state | A | B |
| --- | --- | --- |
| `all-off` | OFF | OFF |
| `a-only` | ON | OFF |
| `all-on` | ON | ON |

There are four legal transitions: `a-up` (`all-off`→`a-only`), `b-up` (`a-only`→`all-on`), `b-down`, and `a-down`. The state "A is OFF and B is ON" is not in the table. B uses the output of A (bit 0 of `a_sum`) without isolation, so in this state, values from the OFF region flow into B.

When reading the table, the generator verifies the following:

- There is no state that turns ON a region while the required region remains OFF.
- Each transition switches exactly one domain.
- For signals between domains without isolation, the state where the receiver is ON and the transmitter is OFF must not appear in the table.
- The registers in the table must match the `reg` declared by the domain RTL. If a register is omitted from the table, that register does not become X and is not checked.

## Circuit under test

[`pd_top.sv`](rtl/pd_top.sv) is the always-on domain. It contains the power controller [`pd_ctrl.sv`](rtl/pd_ctrl.sv), a retained copy of the state, and output isolation. [`pd_domain_a.sv`](rtl/pd_domain_a.sv) is a circuit that accumulates values, and [`pd_domain_b.sv`](rtl/pd_domain_b.sv) is a circuit for mode and counter. There is no physical power switch; signals `pwr_a` and `pwr_b` represent the power state.

| Input | Meaning |
| --- | --- |
| `req_a` and `req_b` | Power request for the domain. B turns on only when both `req_a` and `req_b` are 1. |
| `op_valid`, `op_sel`, and `op_data` | Operation request. If `op_sel` is 0, add to A (`acc`) and record to `scratch`; if 1, write to `mode` if bit 7 is 1, or add to `count` if 0. |

Accepts operations only in cycles where `op_ready` is 1. It is 0 while the region is switching or while OFF.

The control order is as follows. Only one region is activated at a time, and the initiated procedure is executed to completion.

| Direction | Sequence (one row per cycle, except for the `SETTLE`-cycle settling wait) |
| --- | --- |
| Stall | Stop acceptance → Save held values → Isolate → Reset → Power off |
| Startup | Power on → Wait for `SETTLE` cycles while in reset → Deassert reset → Restore held values → Deisolate and resume acceptance |

- When stopping both, B first; when starting both, A first.
- Operations accepted in the same cycle as the power-off request are reflected before being saved.
- A global reset turns off both domains and also clears the hold copies. After that, start up according to the request.
- Isolation of the "previous value" is a method that retains the value visible on the last clock before enabling isolation in the registers of the always-active side. Latches are not used.

## How to derive expected results

[`model.py`](model.py) has no control circuit state or cycle count. It only maintains per-domain ON/OFF status, a ledger of register values, and values held during isolation.

- **Power domain request**: Determines the target power state from the request and transitions only through table entries. When switching a domain OFF, record the value last driven by the output configured to retain its previous value. When turning a domain ON, it resets registers that do not hold state to the table's reset values. Registers that hold state retain their ledger values.
- **Arithmetic**: Update the ledger if the target region is ON; reject if OFF.
- **Visible value**: If the region is ON, the operation result; if OFF, the table's isolated value.

The testbench [`pd_tb.sv`](tb/pd_tb.sv) performs one operation, waits for the control circuit to settle, and then compares the five outputs and two power states against the expected values. The number of wait cycles is not counted. The order of steps in the middle is observed by the generated checker per clock.

| Row type | Operation |
| --- | --- |
| 0 | Global reset |
| 1 | One operation. Include whether it accepts or rejects in the expected value |
| 2 | Change the power request and wait until it settles |
| 3 | Issue an operation to that region in the same cycle as the power-off request (accept it and reflect it in the hold state) |
| 4 | Issue an operation to the region being switched one cycle after the request (reject it) |
| 5 | Request power-off and return to the original request 1 to 15 cycles later (turn off once and then restart) |

Types 3 to 5 are limited to requests where only one region switches. If you change the request while two regions are operating consecutively, the result changes at cycle-level timing, making it impossible to determine the expected value in models without cycle counts.

## Errors to detect

There are seven mutations, all of which are errors on the RTL side. For each configuration, execute with a fixed scenario.

| ID | Fault | Check label | Scenarios where it is found |
| --- | --- | --- | --- |
| 1 | Isolation of `a_sum` works only while power is on | `PD_XLEAK` | While A is OFF, X appears on the always-active output |
| 2 | Isolation value of `a_idle_n` is 0 instead of 1 | `PD_ISO` | Value during isolation differs from the table |
| 3 | Does not restore `mode` of B | `PD_RETAIN` | After B resumes, `mode` is not the value before it was turned off |
| 4 | No reset in A's `scratch` | `PD_INIT` | After A starts, A's `scratch` remains X instead of the reset value |
| 5 | B remains ON, stopping A first | `PD_STATE` | State not in the table: A is OFF, B is ON |
| 6 | Do not keep isolation valid until the same cycle as power-off | `PD_SEQ` | Isolation is 0 on the clock before power drops |
| 7 | Even after stopping, operations are accepted until isolation | `PD_ACCEPT` | A's `op_ready` is 1 on the operation one cycle after the request |

Mutation 1 is found only when X injection is present. The procedure to turn A off resets the region before power-down, so `acc` becomes 0. Since 0 is the same as the isolation value of `a_sum`, if X is not injected, the output matches the table value even if isolation is disabled. In self-test, it is verified that removing `acc` from X injection causes mutation 1 to pass. Cross-checking the table against RTL registers is intended to prevent this type of oversight.

Mutation 4 is found on the first boot. In Icarus Verilog, registers without reset are X from the start of simulation. X injection makes the same check effective on the second and subsequent power-ups as well.

`PD_TRANSITION` (transitions not in the table), `PD_POWER` and `PD_DATA` (power and output values after settling), and `PD_TIMEOUT` (not settling within 200 cycles) are not scheduled labels for any mutation. Self-tests alter the expected values or tables to verify that `PD_DATA` and `PD_ISO` trigger even against the unmodified circuit.

## Directed scenarios and goals

The fixed scenario is 35 lines long. It includes 16 accepted operations, 4 rejected operations, 18 power requests, and 3 global resets. [Requirements catalog](requirements.json) has 6 requests and 23 targets; in both configurations, the fixed scenario alone reaches all targets.

| Requirement | Goals |
| --- | --- |
| `PD-STATE` | Three power states and four transitions |
| `PD-ISO` | Isolation values of 0, 1, and the previous non-zero value (checked while the region is OFF) |
| `PD-RETAIN` | `acc` and `mode` return to non-zero values, and `scratch` and `count` return to reset values from non-zero values |
| `PD-ORDER` | Both stop, both start, B request without A |
| `PD-FLOW` | Operation in the same cycle as the request, rejection during switching, rejection while OFF, re-request during stop |
| `PD-RESET` | Global reset during ON, global reset during OFF |

The generated checker outputs the targets for state, transition, isolation value, and hold when the test passes. Random stimulus selects only those available from the model state for operations, power requests, type 3–5 operations, and global resets.

The normal case also requires that the four items of `COUNT` (acceptance, rejection, power request, reset) match the plan.

## Run the example

It runs only with Icarus Verilog. Run from the repository root.

```sh
python3 examples/local-power-domains/run.py --out artifacts/power-domains
python3 examples/local-power-domains/run.py --profile nightly --out artifacts/power-domains-nightly
python3 -m unittest discover -s examples/local-power-domains/tests -v
```

Use [Shared procedure](../local-common/README.md). The configurations are `settle2` and `settle4`, with different numbers of cycles for the settle wait. Add random stimulus of 60 lines × 1 seed for smoke and 400 lines × 3 seeds for nightly to the fixed scenarios. JUnit reports 20 smoke cases and 24 nightly cases. There are 21 self-tests. With `--demo-bug 1..7`, mutations can be injected into normal cases.

## Evidence

In addition to the evidence of common procedures, the following are also retained.

- `<configuration>-m<mutation>/pd_power_model.sv`: X injections and checkers generated in that build. SHA-256 is recorded in `builds.json`.
- `manifest.json`: also includes the table of power intent, generator, and model SHA-256.
- Per-case `simulation.log`: `COVER`, `COUNT`, `CHECK_FAIL` on failure, and line number and timestamp.

## Verification scope

On 2026-11-20, with Python 3.14.7 on macOS arm64 and Icarus Verilog 14.0 development version, 2 configurations of smoke/nightly, 23 targets, and detection of 7 mutations (14 items across 2 configurations) succeeded; self-tests (21 items) succeeded. The four RTL modules produce zero warnings with Verilator 5.052 (`--lint-only -Wall`) (`pd_ctrl` and `pd_top` both have `SETTLE` counts of 2 and 4). Even with Yosys 0.70 (YoWASP version) `synth`, mutations 0–7 can be loaded, and latches are not inferred (69 flip-flops in mutation 0). This example has not been run on Linux.

The following items are outside the scope of this exercise.

- UPF is not read. Even if the table is correct, it does not mean the UPF description is correct. Static checks of UPF against the circuit and simulation with UPF-inserted isolation cells, retention cells, and power switches require suitable commercial tools. This repository does not run them.
- Isolation and retention are written as RTL logic. Actual isolation cells, retention cells (control of save/restore and always-on power), level shifters, power grids, staged power-on of switches, inrush current, IR drop, and retention voltage are not handled.
- Power is provided by single signals `pwr_a` and `pwr_b`. There are no intermediate voltages while the power is falling or rising. Stable waits are counted only in cycles.
- Only the registers listed in the table become X. The outputs of the combinational logic within the region propagate from X in the registers. The propagation of X follows simulator rules, so X may disappear midway ([X optimism and pessimism](../../docs/method/gate-level-and-timing-verification.md#4-x-optimism-and-pessimism)).
- The clock in the region is not stopped. Clock gating is not handled (handled in [Clock gating example](../local-clock-gating/README.md)).
- Table-to-RTL cross-checking reads only the `reg` declaration of the domain module as a string. It does not cover declarations in lower hierarchies, memories, or generate blocks (the `scratch` for mutation 4 is declared outside the generate block).
- Operations of types 3 through 5 are limited to cases where only one domain switches. Operations that change requests while two domains are running consecutively are not included in the stimulus.
- This is not a proof. This confirms the range through which the given stimulus passed.

## Primary sources

- IEEE Std 1801 (Unified Power Format): Used the terms power domain, isolation, and retention. Syntax and body are not used.
- IEEE Std 1800-2023 10.6.2 (`force` and `release`). The X-injection test relies on the rule that, after `release` on a variable, its value persists until the next procedural assignment. Applied `force` to the entire variable, not just part of it.
- [Verifying low-power designs](../../docs/method/low-power-verification.md): Difference between the RTL behavioral model and power-aware simulation.
