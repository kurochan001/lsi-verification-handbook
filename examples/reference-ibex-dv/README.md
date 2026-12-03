# Ibex DV environment

[日本語](README.ja.md)

This is an example of reading the Ibex SV/UVM verification environment in the order of stimulus, monitor, ISS comparison, and plan. Proceed from [Comparison and reading of the external environment](../../docs/method/open-source-dv-environments.md). This page is **Example of reading upstream code**. The repository’s nightly suite does not run the full Ibex DV environment.

## Reference revisions

- Repository: [lowRISC/ibex](https://github.com/lowRISC/ibex)
- Fixed commit: [`f4515520c0045bb8ef1e72d46ed82499a6ac5f18`](https://github.com/lowRISC/ibex/tree/f4515520c0045bb8ef1e72d46ed82499a6ac5f18)
- Entry points: [core_ibex README](https://github.com/lowRISC/ibex/blob/f4515520c0045bb8ef1e72d46ed82499a6ac5f18/dv/uvm/core_ibex/README.md), [Verification description](https://github.com/lowRISC/ibex/blob/f4515520c0045bb8ef1e72d46ed82499a6ac5f18/doc/03_reference/verification.rst)

## Tracing the environment from one test

| Suggested reading order | Fixed version files | What it checks |
| --- | --- | --- |
| Test selection | [testlist.yaml](https://github.com/lowRISC/ibex/blob/f4515520c0045bb8ef1e72d46ed82499a6ac5f18/dv/uvm/core_ibex/riscv_dv_extension/testlist.yaml) | `riscv_arithmetic_basic_test`, generation options, iteration count, and test names on the generation and RTL sides |
| 2. Environment configuration | [core_ibex_env.sv](https://github.com/lowRISC/ibex/blob/f4515520c0045bb8ef1e72d46ed82499a6ac5f18/dv/uvm/core_ibex/env/core_ibex_env.sv) | Generation and connection of instruction/data responses, IRQ, cosim, and scoreboard |
| Observation and comparison of instructions | [ibex_cosim_scoreboard.sv](https://github.com/lowRISC/ibex/blob/f4515520c0045bb8ef1e72d46ed82499a6ac5f18/dv/uvm/core_ibex/common/ibex_cosim_agent/ibex_cosim_scoreboard.sv) | RVFI FIFO, Spike initialization, DPI calls for retired instructions, and reset handling |
| Boundary with the model | [spike_cosim_dpi.cc](https://github.com/lowRISC/ibex/blob/f4515520c0045bb8ef1e72d46ed82499a6ac5f18/dv/uvm/core_ibex/common/ibex_cosim_agent/spike_cosim_dpi.cc) | C++/SV boundary, configuration to the model, and how comparison results are returned |
| 5. Tools and configuration | [rtl_simulation.yaml](https://github.com/lowRISC/ibex/blob/f4515520c0045bb8ef1e72d46ed82499a6ac5f18/dv/uvm/core_ibex/yaml/rtl_simulation.yaml), [ibex_configs.yaml](https://github.com/lowRISC/ibex/blob/f4515520c0045bb8ef1e72d46ed82499a6ac5f18/ibex_configs.yaml) | Selected configuration, simulator, DPI, and coverage settings |

First, separate the generation by RISCV-DV and the execution of the generated program by Ibex RTL using the minimum arithmetic test. Then, trace how IRQ, debug, memory errors, etc., are handled and expanded from simple instruction log comparison.

The instruction and data memory agents are the side that responds to requests issued by the CPU. Read the instruction sequence instructing CPU operation and the timing of external responses and error stimuli according to their respective responsibilities.

## Conditions for execution

The fixed quick-start describes Xcelium, and the reference material describes VCS, providing two paths for simulator configuration. For execution, verify the selected UVM-compatible simulator and license, the RISC-V toolchain, and the lowRISC `ibex_cosim` Spike fork.

Expressing the format from the upstream README with the target test name yields the following. This is **Example command for full DV not executed this time**. It assumes the setup steps in `dv/uvm/core_ibex/` and the upstream instructions have been completed.

```text
make --keep-going IBEX_CONFIG=opentitan SIMULATOR=xlm ISS=spike ITERATIONS=1 SEED=1 TEST=riscv_arithmetic_basic_test WAVES=0 COV=0
```

Successful execution with `COV=0` does not mean coverage closure. Before using standard Spike as-is, align the fork, handling of ISA/CSR/NMI, and build conditions.

Verilator also supports [Simple system path](https://github.com/lowRISC/ibex/tree/f4515520c0045bb8ef1e72d46ed82499a6ac5f18/examples/simple_system), whose verification scope differs from the core DV environment examined here. No RTL simulations were run for this document.

## Correspondence with small-scale teaching materials

After comparing results and exceptions in [Small-scale RISC-V](../local-riscv-iss/README.md) and confirming the separation of model and timing checks in [C++ reference model](../local-cpp-reference/README.md), it becomes easier to trace the roles of the remaining interface, reset, and termination conditions even when an ISS is added.

The obtained fixed-source and file paths have been verified. The upstream LICENSE and per-file notices are retained; the source is not re-licensed under this repository's license.
