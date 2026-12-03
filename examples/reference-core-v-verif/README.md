# CV32 cores and the CORE-V-VERIF environment

[日本語](README.ja.md)

CV32 is not a single CPU name but a series that includes CV32E40P, CV32E40X, CV32E40S, and others. This section includes examples of reading the plan, environment, reference model, and execution conditions for each core, using the CV32E40P CORE-V-VERIF as the entry point. See also [Comparison of external DV environments](../../docs/method/open-source-dv-environments.md).

## Referenced version and target

| Target | DV repository and pinned commit | Entry point for reading |
| --- | --- | --- |
| CV32E40P | [core-v-verif / `33917ee5db9ede3779cc658a5004d672320f164c`](https://github.com/openhwfoundation/core-v-verif/tree/33917ee5db9ede3779cc658a5004d672320f164c) | `cv32e40p_v1.8.3` tag `cv32e40p/` and common `mk/` |
| CV32E40X | [cv32e40x-dv / `93ce70f1ae2ab2e66716e0c5648d27e67e161c2f`](https://github.com/openhwfoundation/cv32e40x-dv/tree/93ce70f1ae2ab2e66716e0c5648d27e67e161c2f) | `env/`, `sim/`, `mk/` specific to the core |
| CV32E40S | [cv32e40s-dv / `8b27b963ef08badfa350b4207a45e2c2cadb3001`](https://github.com/openhwfoundation/cv32e40s-dv/tree/8b27b963ef08badfa350b4207a45e2c2cadb3001) | `env/`, `sim/` specific to the core |

Do not infer the current placement of all cores solely from the default branch of CORE-V-VERIF; select the target core and the DV-side version as a pair. Only the pinned DV sources were fetched. We did not install each CPU’s RTL, ISS, or full set of external dependencies.

## Start from one case in CV32E40P

| Suggested reading order | Fixed version files | What it checks |
| --- | --- | --- |
| Tests and software | [hello-world/test.yaml](https://github.com/openhwfoundation/core-v-verif/blob/33917ee5db9ede3779cc658a5004d672320f164c/cv32e40p/tests/programs/custom/hello-world/test.yaml) | Selected programs, configurations, and boot conditions. Do not judge that comparison and termination are established based solely on display |
| Revisions of the RTL and related components | [ExternalRepos.mk](https://github.com/openhwfoundation/core-v-verif/blob/33917ee5db9ede3779cc658a5004d672320f164c/cv32e40p/sim/ExternalRepos.mk) | Distinguish between `CV_CORE_TAG` and dependencies on the generator and tool side |
| Environment responsibilities | [uvme_cv32e40p_env.sv](https://github.com/openhwfoundation/core-v-verif/blob/33917ee5db9ede3779cc658a5004d672320f164c/cv32e40p/env/uvme/uvme_cv32e40p_env.sv) | Connections according to clock/reset, OBI memory response, IRQ, debug, and settings |
| Comparison of instructions and states | [uvmt_cv32e40p_tb.sv](https://github.com/openhwfoundation/core-v-verif/blob/33917ee5db9ede3779cc658a5004d672320f164c/cv32e40p/tb/uvmt/uvmt_cv32e40p_tb.sv) | Connections from `USE_ISS` and RVFI to RVVI, and passing CSRs and exceptions to comparison |
| Simulator and ISS | [vsim.mk](https://github.com/openhwfoundation/core-v-verif/blob/33917ee5db9ede3779cc658a5004d672320f164c/mk/uvmt/vsim.mk) | `USE_ISS` and `USE_IMPERASDV`, libraries, and compile-time and runtime specifications |

Do not judge that the entire instruction comparison is enabled based solely on the UVM environment's scoreboard settings. Trace from the TB top, reference model, to the Makefile. Even if the program completes with the ISS removed, distinguish it from execution where comparison with the ISS was confirmed.

Using [uvme_cv32e40x_env.sv](https://github.com/openhwfoundation/cv32e40x-dv/blob/93ce70f1ae2ab2e66716e0c5648d27e67e161c2f/env/uvme/uvme_cv32e40x_env.sv) for CV32E40X and [uvme_cv32e40s_env.sv](https://github.com/openhwfoundation/cv32e40s-dv/blob/8b27b963ef08badfa350b4207a45e2c2cadb3001/env/uvme/uvme_cv32e40s_env.sv) for CV32E40S as entry points, verify core-specific requirements, extensions, security mechanisms, interrupts, and debug conditions. Do not generalize P pass to X or S.

## Execution requirements and scope checked

A UVM-compatible simulator, the target core's RISC-V toolchain, generator, selected ISS, etc., are required. The fixed version has paths to connect to commercial simulators and ImperasDV, so it cannot be assumed that all runtime dependencies are free and open source solely from the public code. [PicoRV32 small exercise](../reference-picorv32/README.md) is different from execution conditions.

In this reference example, we verified acquisition of the fixed version, the above settings, source, and connections. Full UVM, CPU RTL/ISS execution, formal re-verification, and coverage closure are not executed. This example is excluded from the count of registered nightly jobs.

Retain the acquired LICENSE, per-file SPDX, and external dependency displays. When comparing with [Ibex DV](../reference-ibex-dv/README.md), do not exchange the ISS or settings merely because they share the same RISC-V; map the comparison granularity to ISA, CSR, IRQ, and debug.
