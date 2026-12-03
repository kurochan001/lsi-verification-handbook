# Proving SoC connectivity from a connection table

[日本語](README.ja.md)

This is a tutorial for verifying wiring that connects blocks and terminals at the SoC top level. Integration can still introduce errors after each block passes its own tests. Examples include swapped interrupt numbers, incorrect tie-offs on unused inputs, debug outputs that are missing or remain enabled, and miswired resets. The example specifies connectivity in a CSV table, generates a checker from that table, and uses formal verification to prove every listed connection.

## Generating a check circuit from the table and proving it

```mermaid
flowchart LR
  accTitle: Generation of a check circuit from the connection table and proof
  accDescr: Generate a check circuit from the connection table and the terminal list read by Yosys. Detect table omissions and width mismatches during generation. The SoC top level flattens blocks by replacing them with black boxes consisting only of terminals, and extracts the terminals of the blocks appearing in the table as external terminals. Prove all rows of the table with SBY.
  T["Connection table<br/>connectivity.csv"] --> G["generate.py<br/>Check for missing or duplicate connections, width mismatches, and unused signals"]
  Y["Terminal list extracted by Yosys"] --> G
  G --> C["Checker circuit<br/>conn_check.sv"]
  R["soc_top.sv"] --> F["Flatten with black boxes<br/>Expose the block ports"]
  B["ip_blackbox.sv<br/>Outputs may take arbitrary values on every cycle"] --> F
  F --> S["Prove all rows with SBY"]
  C --> S
```

Verification covers only the wiring in [`soc_top.sv`](rtl/soc_top.sv) and its small amount of logic: port selection, constants, and a single register stage on the interrupt path to the CPU. The eight blocks are replaced with modules containing only the terminals of [`ip_blackbox.sv`](ip_blackbox.sv). Since the output of the black box takes an arbitrary value every cycle, the proof holds regardless of how the block operates. It is assumed that the contents of the blocks are verified in their respective unit tests.

## Connection table

Each row of [`connectivity.csv`](connectivity.csv) becomes one generated assertion. The table has 26 rows.

| Column | Description |
| --- | --- |
| `id` | Row name. assert is named by appending a lowercase `id` to `ap_`. |
| `to` | Connection destination. Block input or SoC output; multiple entries can be written separated by spaces. |
| `from` | Connection source. Block output, SoC input, width-specified constants, and their concatenations. |
| `when` | Condition under which the row holds. If blank, it always holds. |
| `delay` and `reset` | If `1`, it matches the `from` from one cycle earlier. However, if `reset` is 0 one cycle earlier, it is 0 |
| `note` | Description. Comments for the generated test circuit |

| Row type | Number of rows | Example |
| --- | --- | --- |
| Clocks and resets | 3 | Route the external reset pin only to the synchronizer. All other blocks use the synchronized reset. |
| Assignment of interrupt numbers | 7 | Number 0 is reserved for "no interrupt" and fixed to 0 |
| Interrupts to the CPU | 1 | Delay the output of the interrupt controller by one register stage |
| DMA transfer requests and GPIO inputs | 3 | Fix the requests for unused DMA channels to 0 |
| Pin switching and debugging | 12 | Specify the connection destination for both cases using two rows: the condition and its negation |

Interrupt numbers are assigned as follows:

| ID | 0 | 1 | 2 | 3 | 4 | 5 | 6 and 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cause | None (fixed to 0) | Timer | UART | GPIO | DMA completion | DMA error | Unused (fixed to 0) |

The pin is switched between `pinmux_o` and `debug_en_o` of the system control block.

| Pins | Condition | Output / Output enable | Input destination |
| --- | --- | --- | --- |
| 0 | `pinmux_o[0]=1` | UART transmit / Always output | GPIO |
| 0 | `pinmux_o[0]=0` | GPIO | GPIO |
| 1 | `pinmux_o[1]=1` | 0: Do not output | UART receive and GPIO |
| 1 | `pinmux_o[1]=0` | GPIO (UART receive is idle 1) | GPIO |
| 2 | `debug_en_o=1` | 0: Do not output | Debug TDI and GPIO |
| 2 | `debug_en_o=0` | GPIO (TDI is 0) | GPIO |
| 3 | `debug_en_o=1` | Debug TDO: Always output | GPIO |
| 3 | `debug_en_o=0` | GPIO (Do not output TDO) | GPIO |

## Inspect the table at generation

[`generate.py`](generate.py) reads the RTL in Yosys, extracts the widths of blocks and SoC ports, cross-checks them against the table, and then writes [`conn_check.sv`](conn_check.sv). The generated files are registered, and self-tests verify that the results regenerated from the table match. The beginning of the generated files contains the SHA-256 hashes of the table and RTL. Before running the proof, `run.py` checks this information. If the table or RTL has changed and the generated files are stale, it stops. This is to avoid accepting old verification circuits as passing.

| Errors to detect | Reason |
| --- | --- |
| Bits of block inputs and SoC outputs that are not in the table | Wiring without specifications remains unverified |
| Two or more rows with overlapping conditions exist for the same bit | Limited to two rows of conditions `c` and `!c`, or one row with no conditions |
| The widths of `to` and `from` differ | Verilog comparisons silently extend widths, causing the check to differ from the intent |
| Bits of blocks never used in the table and SoC inputs | High possibility of missing connections. Detect even a single-bit omission on a bus |
| Wrote block inputs and SoC outputs to `from`, `when`, and `reset` | Rows comparing destinations do not verify any wiring |
| Non-existent port names | Prevent changes to the verification target due to name errors |

Formal verification shows that each row of the table holds, but does not show omissions in the table itself Therefore, omissions are caught at the generation stage Note that if the table incorrectly transcribes the specification, the verification will merely confirm that error

## Verify regardless of how the wiring is written

Verification that traces connections between destinations and sources structurally becomes difficult to judge when logic is inserted in between For example, in `soc_top.sv`, the output enable for port 3 is written as `debug_en || gpio_oe[3]`. Although the notation differs from "1 when debug is enabled, GPIO value when disabled," the values match under either condition. Since formal verification checks for value equality, it is unaffected by notation differences, and conditional connections or fixed values can be handled using the same method.

## Extract internal ports with Yosys

The check circuit must reference the ports of blocks inside the flattened SoC. The Verilog parser in the open-source version of Yosys cannot handle SystemVerilog `bind` or hierarchical references (such as names like `u_irq.src_i`). Therefore, after flattening the SoC, use the `expose` command to extract the ports of the blocks listed in the table as external ports and rename them to `soc_probe`. The generated check circuit connects to each port extracted by `soc_probe`.

```text
read -formal -sv soc_top.sv ip_blackbox.sv
chparam -set MUTATION 0 soc_top
hierarchy -top soc_top
proc
flatten
expose w:u_rst.clk_i w:u_sys.clk_i ...
rename soc_top soc_probe
read -formal -sv conn_check.sv
```

Pass this procedure via the [Shared formal verification procedure](../local-formal-common/README.md) `prepare` hook. Match post-compilation parameters against `soc_probe`, not the check circuit.

## Task

6 tasks, 6 JUnit tests.

- `connectivity-proof`: Prove 26 asserts using k-induction (depth 3). Because the wiring is combinational, most connection-table entries can be proved at depth 1. The CPU interrupt check compares against the previous cycle. At depth 1 the registers can take arbitrary values in the initial induction state, so the inductive step does not close. The induction itself closes at depth 2, but the assert on this line is evaluated one step after capturing the value with the clock. Therefore, depth 3 is required to demonstrate errors on this line (such as forgetting to deassert reset) as counterexamples in the base case. At depth 2, this error becomes UNKNOWN instead of FAIL.
- `scenario-cover`: Verify that the six conditions appearing in the table (`pinmux_o[0]`, `pinmux_o[1]`, `debug_en_o`, and their negations) and the state where the CPU interrupt is 1 are reached. If a condition is always false, its row performs no checks.
- Four types of mutations: at BMC depth 8, request the counterexample of the intended assertion.

| ID | Faulty implementation | Expected counterexample |
| --- | --- | --- |
| 1 | Swap the timer and UART interrupts | `ap_irq1_timer` (`ap_irq2_uart` also violated simultaneously) |
| 2 | Fix the UART receive to 0 when no receive is assigned | `ap_uart_rx_idle` |
| 3 | Output TDO on pin 3 even when debug is disabled | `ap_pad3_gpio` |
| 4 | Connect the DMA reset to the pin reset before synchronization | `ap_rst` |

In mutation 2, the receive line remains at 0, and the UART determines that start bits are continuously arriving. In mutation 3, the debug circuit output is exposed on the pin even in products where debug is disabled. Neither error is found in unit verification; it appears only when combined.

## Run the example

Use the fixed version of [Shared formal verification procedure](../local-formal-common/README.md).

```sh
. artifacts/toolchains/formal-venv/bin/activate
python3 examples/local-connectivity/run.py
python3 examples/local-connectivity/generate.py --check
python3 -m unittest discover -s examples/local-connectivity/tests -v
```

`generate.py --check` verifies whether the registered `conn_check.sv` matches the table. Regenerate with `generate.py` when the table is changed. `--demo-bug 1..4` introduces mutations into proof tasks and verifies that proofs fail. There are 12 self-tests, and 8 of them that check the table require Yosys.

## Verification scope

On 2026-10-31, 6 tasks succeeded with Python 3.14.7 and the Yosys, SBY, and Z3 versions from YoWASP ([Shared formal verification procedure](../local-formal-common/README.md) fixed version). Each task takes about 2 seconds. Introducing four types of mutations into proof tasks caused all of them to fail. All 12 self-tests also succeeded. When errors (removing reset, using reset before synchronization) were introduced into the CPU interrupt row, proofs failed with counterexamples from `ap_cpu_irq`.

The targets are wiring and small logic on the wiring. Does not handle block internals, clock quality or division/stopping, reset release timing and clock domain crossing, analog pins, or scan chains. The black box ports are defined for this example; in actual projects, the port list is extracted from each block's RTL. The `from` and `to` columns of the connection table handle only names, bit ranges, width-specified constants, and their concatenations.
