# Rechecking an APB interrupt specification change with identical inputs

[日本語](README.ja.md)

[Exercise specification](spec.md) defines what happens when a W1C write and an event are accepted together. In r1 the set wins, and in r2 the clear wins. Do not modify the original repository RTL; execute both versions using the source created in the save location. This is the part that operates [Capstone exercise](../../docs/capstone-apb-irq/README.md) change management.

## 1. Items to change and items to keep

| Target | Treatment |
| --- | --- |
| RTL | Change only the r2 conflict bits to clear priority.  |
| Independent expected results | Change the per-bit update order to the r2 specification.  |
| Native SVA | Check the next state of r1/r2 with a different truth table.  |
| Input | Save and use the same wait, seed, boundary sequence, and random sequence in both versions.  |
| Requirement, item, evidence | Assign different IDs to both versions and request 8 conflict targets for each wait configuration.  |

The next state focusing on 1 bit is as follows. Assume reset is inactive. A clear occurs when a W1C write completes successfully and writes a 1 to the bit in question. P represents the PENDING value before the update.

| event | clear | r1: set takes priority | r2: Clear priority |
| --- | --- | --- | --- |
| 0 | 0 | Keep P | Keep P |
| 1 | 0 | 1 | 1 |
| 0 | 1 | 0 | 0 |
| 1 | 1 | 1 | 0 |

The change is in the last line. Because the expected value changes even with the same conflicting input, verify the RTL, reference model, and SVA against the specification of each version.

If the original source has changed from the assumed form, do not silently apply string substitution; instead, stop with an error requesting an adapter review. Diagnosis combining the r2 and r1 checkers must detect `APB_IRQ_PENDING` at each wait.

## 2. Execution and Measurement

Prepare POSIX, Python 3.10 or later, Icarus Verilog, Verilator 5.052, C++20, and make. The UVM library is not required.

```sh
python3 examples/local-spec-change/run.py --out artifacts/spec-change
python3 examples/local-spec-change/run.py --profile nightly --out artifacts/spec-change-nightly
python3 -m unittest discover -s examples/local-spec-change/tests -v
```

smoke uses boundary + 1 seed and 50 random operations; nightly uses boundary + 3 seed and 500 operations each. Run wait=0/1/3 on both versions; JUnit reports 34/46 items. Requires response/state/IRQ comparison across all cycles, TRACE observation, confirmed lines, and VCD.

Verilator native execution uses inputs that concatenate the same test cases for wait=1 on each version. Inspect the 4-bit next-state and IRQ SVA, 7 native covers, and register RTL line counters from the DB and actions. Each version is built separately with its own DB; do not mix rates. Line coverage targets only the register RTL, not full code coverage of the IRQ wrapper or rates for all configurations. Also save uncovered line counters.

Register mutation specifications via `defparam` in the existing Icarus testbench are excluded during native normal execution. This is because Verilator rejects re-specifying child parameters that are explicitly connected. The normal value 0 is retained and does not alter the operation of the circuit under verification.

## 3. Reject old judgments

- r2 RTL + r1 procedural checker: Detects the planned mismatches at each wait.
- Correct RTL + reference model + inverted version of SVA: Detects `CAP_PRIORITY`.
- Runs normal comparison but disables SVA: Confirms that 7 covers become 0 and mandatory reachability is not satisfied.
- Evidence of the old plan hash: Generic item matching rejects it as `STALE_PLAN`.

Diagnostic failures and intermediate reachability are not added to normal results. The two entries in [Plan JSON](plan.json) cover the change request and the competing events (four interrupt sources × mask 0/1) in three wait configurations. The automation does not cover reapproval of the original full requirements catalog and cross-coverage model for r2.

`evidence.json` and `traceability/` store the item-by-item comparisons. `r1/` and `r2/` store the Icarus inputs and results. `native/` stores the SVA, line coverage, and diagnostics for each version, and `stale-evidence.json` stores the reasons for rejection. It also retains the versions of the specification, original RTL, checker, and adapter, as well as the hashes of the generated source and original logs.
