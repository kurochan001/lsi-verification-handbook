# PULP AXI random stimulus and comparison environment

[日本語](README.ja.md)

Example of verifying AXI4/AXI4-Lite connection IPs using SystemVerilog verification classes and monitors without UVM. Learn about crossbars, ID/data width conversion, multiple outstanding requests, and per-channel backpressure. From [Comparison of public DV environments](../../docs/method/open-source-dv-environments.md), compare with existing VIPs and small-scale examples.

## Reference revisions

Read [pulp-platform/axi / `d436bd4936ba1c49cd87521df54580c5159114d3`](https://github.com/pulp-platform/axi/tree/d436bd4936ba1c49cd87521df54580c5159114d3). This is a fixed version for reading obtained on 2026-11-03 and does not mean that operation has been confirmed for all configurations.

## Suggested reading order

| Order | Source | What it checks |
| --- | --- | --- |
| 1 | [README](https://github.com/pulp-platform/axi/blob/d436bd4936ba1c49cd87521df54580c5159114d3/README.md), [Bender.yml](https://github.com/pulp-platform/axi/blob/d436bd4936ba1c49cd87521df54580c5159114d3/Bender.yml) | DUT role, AXI4+ATOPs scope, dependencies, and build targets |
| 2 | [src/axi_test.sv](https://github.com/pulp-platform/axi/blob/d436bd4936ba1c49cd87521df54580c5159114d3/src/axi_test.sv) | Responsibilities of the driver, random master/slave, monitor, and scoreboard with a memory model |
| 3 | [test/tb_axi_xbar.sv](https://github.com/pulp-platform/axi/blob/d436bd4936ba1c49cd87521df54580c5159114d3/test/tb_axi_xbar.sv), [tb_axi_xbar_pkg.sv](https://github.com/pulp-platform/axi/blob/d436bd4936ba1c49cd87521df54580c5159114d3/test/tb_axi_xbar_pkg.sv) | Multiple ports, IDs, address regions, tracking of requests and responses, comparison, and aggregation at termination |
| 4 | [scripts/run_vsim.sh](https://github.com/pulp-platform/axi/blob/d436bd4936ba1c49cd87521df54580c5159114d3/scripts/run_vsim.sh), [.gitlab-ci.yml](https://github.com/pulp-platform/axi/blob/d436bd4936ba1c49cd87521df54580c5159114d3/.gitlab-ci.yml) | Configuration and seed enumeration, split execution, logs, and pass/fail acceptance criteria |

### Do not stop merely by placing a comparator

Even comparators with similar names have different startup APIs and inspection targets. Verify the classes that the TB actually generates and connects.

| Comparator | Start monitoring | Target to follow |
| --- | --- | --- |
| Generic `axi_scoreboard` | Enable necessary checks and call `monitor()` once after reset deassertion | Check memory expected state, read data, responses, IDs, etc. |
| Crossbar-specific `axi_xbar_monitor` | The TB starts the `run()` method | Correspondence of input/output port requests and responses, counts of expected, executed, and failed items |

The generic model sets `check_en` to 0 via the constructor and `reset()`. When reusing, ensure there are no incomplete requests and re-enable necessary checks via `enable_all_checks()`, etc.

The fixed version of the generic `axi_scoreboard` assumes INCR bursts or single beats and warns that writes with ATOPs are unsupported. Do not directly apply AXI4+ATOP support for the entire IP group to this model's comparison scope. Also, reads of uninitialized addresses are allowed to expect unknown values, so test cases that verify value correctness define the initial memory state and writes.

The crossbar tracks which output port each input port request targets and ensures that response IDs return to the original request. `print_result()` also treats zero executed items as errors in addition to the number of failures. During reuse, include matching of expected and executed item counts, remaining queues, warnings, errors, and timeouts as completion conditions.

## Reading exercise

1. Draw the address map for two masters and two slaves on paper and organize how requests using the same ID are distinguished within each range.
2. Find the settings that independently delay the AW, W, B, AR, and R channels, and find the maximum number of outstanding transactions.
3. Record observation points and termination conditions for "wrong output destination", "incorrect response ID", and "last response not returned".
4. Map all combinations of configuration and seed, CI split destinations, and the combinations executed this time.

Random slave data is not necessarily an independent expected value for any address. Separate the model and pass criteria used in connection and order checks, and in checks that cross-check read-back values after writes. See also [Management of random search](../../docs/method/random-search-management.md).

## Tools, licenses, and verification scope

The regression script from the pinned revision uses Questa’s `vsim`. Also record resolution results from Bender and `common_cells`, `common_verification`, `tech_cells_generic`, etc. [scripts/run_verilator.sh](https://github.com/pulp-platform/axi/blob/d436bd4936ba1c49cd87521df54580c5159114d3/scripts/run_verilator.sh) is a path for `--lint-only`, and this script does not interpret its success as the success of a random TB execution.

What was confirmed this time is the fixed source, comparison path, and settings. Upstream TB build and simulation, and functional coverage convergence are unconfirmed. The main distribution condition is [SHL-0.51](https://github.com/pulp-platform/axi/blob/d436bd4936ba1c49cd87521df54580c5159114d3/LICENSE), and the dependencies to be obtained and the display of each file are also retained. We keep upstream code outside this repository's Git history and exclude reference examples from the integrated nightly count.
