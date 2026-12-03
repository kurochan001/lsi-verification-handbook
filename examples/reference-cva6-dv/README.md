# CVA6 verification environment

[日本語](README.ja.md)

This is an example of reading the CVA6 configuration and execution path, the UVM environment, and the connections for comparison via RVFI. Consult [Overall comparison](../../docs/method/open-source-dv-environments.md) together with [Ibex DV](../reference-ibex-dv/README.md). This is **Reference example for reading**, not a runner that adds CVA6 to the integrated nightly.

## Reference revisions

- Current repository URL: [openhwfoundation/cva6](https://github.com/openhwfoundation/cva6). Verifying the transfer from the old `openhwgroup/cva6`.
- Fixed commit: [`742dc82a0c706e0a3bfb98b709fd3ee06d50d12a`](https://github.com/openhwfoundation/cva6/tree/742dc82a0c706e0a3bfb98b709fd3ee06d50d12a)
- Entry points: [root README](https://github.com/openhwfoundation/cva6/blob/742dc82a0c706e0a3bfb98b709fd3ee06d50d12a/README.md), [verif README](https://github.com/openhwfoundation/cva6/blob/742dc82a0c706e0a3bfb98b709fd3ee06d50d12a/verif/README.md)

The root README for this version guides the read-only lock of master and migration to main. For this source walkthrough, we pinned the master commit we could fetch. It provides no execution evidence for the migration target or for newer releases.

## Separate the execution paths first.

| Path | Target for reading | Points to distinguish. |
| --- | --- | --- |
| Verilator / Spike | [cva6.yaml](https://github.com/openhwfoundation/cva6/blob/742dc82a0c706e0a3bfb98b709fd3ee06d50d12a/verif/sim/cva6.yaml), [cva6.py](https://github.com/openhwfoundation/cva6/blob/742dc82a0c706e0a3bfb98b709fd3ee06d50d12a/verif/sim/cva6.py) | `veri-testharness` and `spike`, program trace, and comparison mode |
| Instruction generation. | [cva6-simulator.yaml](https://github.com/openhwfoundation/cva6/blob/742dc82a0c706e0a3bfb98b709fd3ee06d50d12a/verif/sim/cva6-simulator.yaml) | SV simulator settings on the generator side. Do not equate with tool settings for running the CPU RTL. |
| UVM environment | [uvme_cva6_env.sv](https://github.com/openhwfoundation/cva6/blob/742dc82a0c706e0a3bfb98b709fd3ee06d50d12a/verif/env/uvme/uvme_cva6_env.sv), [Environment description](https://github.com/openhwfoundation/cva6/blob/742dc82a0c706e0a3bfb98b709fd3ee06d50d12a/verif/docs/UVM_verif_env.md) | Generation and connection of agents, reference models, scoreboards, and coverage |
| Startup by configuration | [smoke-tests-cv32a65x.sh](https://github.com/openhwfoundation/cva6/blob/742dc82a0c706e0a3bfb98b709fd3ee06d50d12a/verif/regress/smoke-tests-cv32a65x.sh) | Read the target configuration, tool installation, environment variables, and the program to be executed |

For the fixed version, there is a path to choose Verilator or Spike. However, selecting this alone does not imply that instruction generation in SV, all UVM features, and commercial-style coverage plans can be executed simultaneously. Identify the paths for directed programs, instruction generation, RTL/ISS, and coverage.

Do not simply copy the generic `smoke-tests.sh` description from the root README; instead, check the configuration-specific scripts and their contents present in the fixed version. The scripts also include setup, build, and clean processes. This document does not execute these.

## Trace the UVM configuration and connections.

1. From `uvme_cva6_env_c`, locate the agents for clock/reset, AXI, core control, RVFI, ISA coverage, interrupt, and CV-X-IF.
2. In `create_env_components()`, verify which configurations cause the reference model and scoreboard to be generated.
3. In `connect_scoreboard()`, trace the RVFI and reference model paths when `tandem_enabled`.
4. Distinguish between different enable conditions with different names, such as `scoreboard_enabled`, and verify whether the current comparison and collection are valid.
5. Align XLEN, ISA, privilege levels, CSRs, retirement port count, reference model, and comparison order.

A class declaration alone does not show that its comparison actually runs. In addition to the document diagrams, trace the conditions and connections of the verified implementation code.

## Dependencies and verification scope

[install-spike.sh](https://github.com/openhwfoundation/cva6/blob/742dc82a0c706e0a3bfb98b709fd3ee06d50d12a/verif/regress/install-spike.sh) refers to the CORE-V vendorized Spike by default. Also record the versions of [.gitmodules](https://github.com/openhwfoundation/cva6/blob/742dc82a0c706e0a3bfb98b709fd3ee06d50d12a/.gitmodules) and the submodule. The installation result of Spike for Ibex alone does not imply that the CVA6 model conditions are aligned.

In this reference example, fixed SHA acquisition and the above source and settings were verified. Introduction of all dependencies including submodules, execution of RTL/ISS, full UVM, and coverage measurement have not been performed.

The CVA6 root LICENSE contains a Solderpad notice, and the referenced SV files, scripts, and documents each have their own SPDX identifiers. Upstream conditions are preserved and are not consolidated or replaced with a single Apache-2.0 or the LLVM exception of this repository.

Proceeding from [Small-scale RISC-V](../local-riscv-iss/README.md), [UVM top-level reuse](../local-uvm-hierarchy/README.md), and [Multiple incomplete items and out-of-order execution](../local-uvm-outstanding/README.md) allows specific confirmation of enabling configuration, connections, order, and comparison.
