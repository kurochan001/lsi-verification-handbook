# Exploring open-source design verification environments

[日本語](open-source-dv-environments.ja.md)

This guide leads from learning stimulus, observation, comparison, and coverage on small circuits to DV environments for actual CPUs, arithmetic IPs, memories, buses, NICs, and security IPs. Introduces **13 reference examples**, which adds PULP AXI, LiteDRAM, Corundum, NVDLA, and Caliptra to the existing 8 examples. Fix the upstream version for reading, and separate manual exercises from the scope of full DV execution. These reference examples do not increase the integrated nightly regression’s registration count.

## 1. Select based on what you want to learn

| Reference project | Target for reading | Main learning content | Initial entry point |
| --- | --- | --- | --- |
| [Ibex DV](../../examples/reference-ibex-dv/README.md) | Standalone CPU SV/UVM environment | Instruction generation, instruction/data memory responses, IRQ, RVFI, and co-simulation with Spike | testlist → environment class → cosim scoreboard |
| [CVA6](../../examples/reference-cva6-dv/README.md) | Configurable CPU verification | Configuration of XLEN and ISA, Verilator/Spike paths, UVM environment, and settings to enable comparison | Execution settings → UVM configuration → RVFI connection |
| [OpenTitan](../../examples/reference-opentitan-dv/README.md) | DV of IP/SoC using a common foundation | Hjson plan, common environment, agent, RAL, scoreboard, coverage, DVSim | UART plan → execution settings → environment and comparison |
| [CV32 family / CORE-V-VERIF](../../examples/reference-core-v-verif/README.md) | CV32E40P and E40X/E40S with dedicated DV | Core-specific specifications and configurations, OBI, IRQ and debug, RVFI/RVVI, ISS enablement | E40P tests → dependency settings → environment and TB top |
| [CVFPU / cvfpu-uvm](../../examples/reference-cvfpu-uvm/README.md) | UVM using floating-point IP and C++ model | Format, rounding, exception flags, ID, flush, independent numerical comparison and completion | IP configuration → wrapper → scoreboard and reference model |
| [HPDcache](../../examples/reference-hpdcache/README.md) | SystemC and UVM environments for the cache alone | Misses, replacements, partial writes, memory responses, incomplete requests, waits, and ordering | Distinguishing the standalone SystemC testbench from the UVM subsystem |
| [Mirafra mBits](../../examples/reference-mirafra-vip/README.md) | Public AVIP for APB and AXI4 | Separation of HDL and HVL, BFM, master/slave, b2b and application to the DUT, independent comparison | One APB test compared with the AXI4 MODE comparison path |
| [PicoRV32](../../examples/reference-picorv32/README.md) | Small CPU and memory responses | Progressing from simple testbench display to automatic judgment of acceptance, values, counts, and time limits | Icarus exercise requiring no external toolchain |
| [PULP AXI](../../examples/reference-pulp-axi/README.md) | AXI-connected IP and SV verification components | Random master/slave, crossbar ID, outstanding requests, enabling comparison, configuration and seed regression | `axi_test.sv` → crossbar TB, dedicated monitor → regression script |
| [LiteDRAM](../../examples/reference-litedram/README.md) | Python/Migen environment for DRAM control | Refresh timeline, ECC correction and detection, frontend stalls and data comparison | Run the 6 refresh/ECC tests and expand the read range to AXI and PHY |
| [Corundum](../../examples/reference-corundum/README.md) | cocotb environment for NIC, PCIe, and DMA | Packet expectations, queues and completion, integration with the software-side model, configuration matrix and CI splitting | `rx_hash` expected calculation and comparison → NIC-level testbench |
| [NVDLA](../../examples/reference-nvdla/README.md) | AI accelerator trace environment | Input, weights, settings, interrupt wait, output memory comparison, roles of the C++ harness and C model | `nvdlav1` INT16 trace → Verilator harness → exit code |
| [Caliptra](../../examples/reference-caliptra/README.md) | Unit and higher-level DV for cryptographic and key management IP | Expected vectors, connection between predictor and scoreboard, zeroize, functional coverage and dependency on commercial VIP | SHA-512 predictor → environment connection → covergroup → execution conditions |

```mermaid
flowchart TD
  accTitle: From small-scale educational materials to DV in real projects
  accDescr: Progress to environments for CPUs, arithmetic IPs, memories, buses, NICs, and security IPs, mapping requirements, comparisons, coverage, and versions. Also record execution conditions and verification scopes for each reference example.
  L["Small-scale local execution examples"] --> C["CPUs<br/>PicoRV32 and Ibex<br/>CV32 family and CVA6"]
  L --> F["Compute IP<br/>CVFPU and cvfpu-uvm<br/>NVDLA"]
  L --> I["Memory, buses, and NICs<br/>HPDcache and LiteDRAM<br/>Mirafra, PULP AXI, and Corundum"]
  L --> S["Security IP<br/>OpenTitan and Caliptra"]
  C --> E["Map requirements, stimulus, and comparison <br/> reachability and versions"]
  F --> E
  I --> E
  S --> E
```

The CPU entry is [Small-scale RISC-V verification example](../../examples/local-riscv-iss/README.md), and the UVM entry is [Migration guide](uvm-migration-guide.md) and [Practical testbench design](uvm-practical-design.md). Even in large environments, first identify which inputs are accepted, what is observed, and what is compared to expected values.

<a id="2-ソース公開と実行時の依存を分ける"></a>

## 2. Separate source publication from runtime dependencies

Even if the DV environment source is published, it is not guaranteed that all paths can be executed using only open-source tools. The table lists the paths found in the pinned source and documentation reviewed here. It does not establish that the complete DV environment works.

| Environment and paths | Dependencies and verification items | Verification in this repository |
| --- | --- | --- |
| Ibex core DV | UVM-compatible simulators, lowRISC Spike fork, RISC-V toolchain, and instruction generation environment. Fixed README for Xcelium; simulator configuration includes VCS/Xcelium | Verify source, configuration, and connections. Full UVM not executed |
| CVA6 Verilator/Spike path | Target configuration, RISC-V toolchain, specified Verilator version, CORE-V Spike, and dependency sources. Distinguish between directed program execution and SV instruction generation. | Verify settings and scripts. RTL/ISS execution is unverified. |
| CVA6 UVM, generation, and coverage paths. | Verify the selected simulator, reference model, submodule, and feature enablement conditions. The fixed version also includes settings for commercial tools. | Verify environment and conditional comparison connections. Full UVM not executed |
| OpenTitan IP UVM DV | Simulator, DVSim, generator, common library, and per-IP configuration following upstream DV procedures | Review the UART plan, code, and configuration. IP and SoC UVM were not run |
| OpenTitan software execution with Verilator | Different simulation target, build, software, and toolchain | Refer to upstream guidance. Do not interpret as UVM DV execution results |
| OpenTitan plan metadata manipulation | Python and a small number of Python packages. Do not use an HDL simulator | Export CSV, run queries, and compare the results with the upstream Testplan tool |
| CV32 series UVM and ISS paths | Per-core UVM simulators, RISC-V toolchains, generators, ISS, etc. The fixed version of E40P includes a connection to ImperasDV | Check the DV deployment, configuration, and sources for P, X, and S. RTL/ISS and full UVM are not executed |
| CVFPU / cvfpu-uvm | Settings for Questa, Xcelium, and VCS, C++, GMP, MPFR, Bender, etc. Separately verify the versions resolved by the IP and the testbench | Verify the paths for configuration, comparison, ID, and flush. Model construction and full UVM are not executed |
| SystemC path for HPDcache | In addition to Verilator and SystemC, SCV and Perl, etc. Standalone testbench with CPU disconnected | Verify the open-source execution path and prerequisites. Build and execution remain unverified |
| HPDcache UVM path | Upstream guidance for Questa, etc.; configuration, memory model, external dependencies, and known limitations | Verify the source and configuration. Full UVM not executed |
| Mirafra APB and AXI4 AVIP | Makefiles, etc., for commercial simulators. Distinguish between VIP-to-VIP b2b and the roles and functional comparison during DUT connection. | Check the source, regression list, and configuration. UVM, Verilator, and acceleration are not executed. |
| PicoRV32 simple testbench and automated judgment exercise. | Icarus, make, Git, and Python. Do not use the RISC-V compiler or ISS. | Execute the upstream simple testbench, one normal case, and two negative cases that check acceptance, values, counts, and completion. |
| PULP AXI SV class and testbench. | Bender, dependent libraries, and Questa, etc. The fixed-version Verilator script is the lint path | Check source, enable comparison, and CI matrix TB construction and simulation are not executed |
| LiteDRAM Python/Migen unit tests | Python, Migen, LiteX, etc. Check dependencies for generated Verilog, PHY, and full tests separately | Run six refresh and ECC tests using three sources pinned to specific revisions. |
| Corundum cocotb path | Fixed versions: CI uses Python 3.10, Icarus, cocotb 1.7.2, etc. Models for AXI, PCIe, and Ethernet | Verify source, comparison, and configuration. RTL execution, FPGA, and hardware have not been verified. |
| Trace path for NVDLA `nvdlav1` | Generated RTL, Verilator, C++, Perl, make, etc. Do not mix with UVM procedures from other generations. | Read the fixed version and verify I/O modifications using 8 C++ unit test conditions for the alternative bus model. The RTL and computational C model were not run |
| Caliptra cryptographic IP and upper-level DV | Paths including commercial VIPs such as UVM, UVMF, QVIP, and Avery, and a separate Verilator path | Verify SHA-512 expected values, TLM connections, covergroups, etc. RTL, UVM, and security evaluation were not run |

[OpenTitan introduction guide](https://opentitan.org/book/doc/getting_started/index.html) also separates the software execution and DV paths in Verilator. The result that the small-scale UVM in this repository runs on Verilator is treated separately from the basis for directly executing the upstream large-scale environment.

In RISCV-DV, Python execution control and SV instruction generation are distinguished. Using Verilator for the RTL simulation does not mean Verilator also supports the selected instruction-generation mode. Verify the CPU and ISS settings, generator settings, and simulator settings individually.

## 3. Fix the version and path to be read

The target for reading on 2026-11-03 is the following commit. Please reconfirm the introduction conditions and migration destinations of upstream materials with the version being executed.

| Project | Fixed commit | Notes on versions |
| --- | --- | --- |
| lowRISC/ibex | [`f4515520c0045bb8ef1e72d46ed82499a6ac5f18`](https://github.com/lowRISC/ibex/tree/f4515520c0045bb8ef1e72d46ed82499a6ac5f18) | Read `dv/uvm/core_ibex/` |
| openhwfoundation/cva6 | [`742dc82a0c706e0a3bfb98b709fd3ee06d50d12a`](https://github.com/openhwfoundation/cva6/tree/742dc82a0c706e0a3bfb98b709fd3ee06d50d12a) | Migrated from the old openhwgroup URL. With the obtained fixed version of master, the README guides read-only locking of master and migration. |
| lowRISC/opentitan | [`0f8469f729ce8e84993c9987f90af3589172c79d`](https://github.com/lowRISC/opentitan/tree/0f8469f729ce8e84993c9987f90af3589172c79d) | DVSim specifies 1.52.0 in `pyproject.toml`. The planning operation CLI is `util/testplantool/`. |
| openhwfoundation/core-v-verif | [`33917ee5db9ede3779cc658a5004d672320f164c`](https://github.com/openhwfoundation/core-v-verif/tree/33917ee5db9ede3779cc658a5004d672320f164c) | Read the `cv32e40p_v1.8.3` tag for CV32E40P. |
| openhwfoundation/cv32e40x-dv | [`93ce70f1ae2ab2e66716e0c5648d27e67e161c2f`](https://github.com/openhwfoundation/cv32e40x-dv/tree/93ce70f1ae2ab2e66716e0c5648d27e67e161c2f) | Dedicated DV for E40X. |
| openhwfoundation/cv32e40s-dv | [`8b27b963ef08badfa350b4207a45e2c2cadb3001`](https://github.com/openhwfoundation/cv32e40s-dv/tree/8b27b963ef08badfa350b4207a45e2c2cadb3001) | Dedicated DV for E40S. |
| openhwfoundation/cvfpu | [`7093289d00ec842c94ca973e2d5ba9301fb11363`](https://github.com/openhwfoundation/cvfpu/tree/7093289d00ec842c94ca973e2d5ba9301fb11363) | Read version of the compute IP |
| openhwfoundation/cvfpu-uvm | [`2f787402256b76d00e397d72a00b57120db455cf`](https://github.com/openhwfoundation/cvfpu-uvm/tree/2f787402256b76d00e397d72a00b57120db455cf) | Also record the resolution results of the DUT and dependencies on the TB side |
| openhwfoundation/cv-hpdcache | [`9b065ccb7c61c37c0bc36b7bed7eab653bff00b8`](https://github.com/openhwfoundation/cv-hpdcache/tree/9b065ccb7c61c37c0bc36b7bed7eab653bff00b8) | RTL and SystemC unit TB |
| openhwfoundation/cv-hpdcache-verif | [`f46150dd0b68f300255c8dddcec73e0c2c4f961e`](https://github.com/openhwfoundation/cv-hpdcache-verif/tree/f46150dd0b68f300255c8dddcec73e0c2c4f961e) | Read UVM, prefetcher, etc., and known limitations |
| mbits-mirafra/apb_avip | [`b9e0f885b85d7425d665fe544afa2f75b07a728d`](https://github.com/mbits-mirafra/apb_avip/tree/b9e0f885b85d7425d665fe544afa2f75b07a728d) | APB public VIP |
| mbits-mirafra/axi4_avip | [`86b46171c534dfa5521ecfe9329184d7b0d72898`](https://github.com/mbits-mirafra/axi4_avip/tree/86b46171c534dfa5521ecfe9329184d7b0d72898) | AXI4 b2b, master, and slave modes |
| YosysHQ/picorv32 | [`ef203c2b0a3fb793280f5114941416c425c5b461`](https://github.com/YosysHQ/picorv32/tree/ef203c2b0a3fb793280f5114941416c425c5b461) | Archived at the time of verification Used for fixed-versions small exercises |
| pulp-platform/axi | [`d436bd4936ba1c49cd87521df54580c5159114d3`](https://github.com/pulp-platform/axi/tree/d436bd4936ba1c49cd87521df54580c5159114d3) | Read the SV verification class, connection IP, comparison, and regression conditions. |
| enjoy-digital/litedram | [`c048f40e4aa305527b50dee0d96f88d7d20a5cc6`](https://github.com/enjoy-digital/litedram/tree/c048f40e4aa305527b50dee0d96f88d7d20a5cc6) | Unit tests for Python/Migen. Separate the evaluation of generated RTL, PHY, and hardware. |
| enjoy-digital/litex | [`4cfda8a561d2878331ba14b37c09d4f7601c77de`](https://github.com/enjoy-digital/litex/tree/4cfda8a561d2878331ba14b37c09d4f7601c77de) | Dependency sources used in the LiteDRAM small exercise. |
| m-labs/migen | [`e19524c963a8342952840983047557707fbe0b6a`](https://github.com/m-labs/migen/tree/e19524c963a8342952840983047557707fbe0b6a) | Simulation infrastructure used in the LiteDRAM small exercise. |
| corundum/corundum | [`1ca0151b97af85aa5dd306d74b6bcec65904d2ce`](https://github.com/corundum/corundum/tree/1ca0151b97af85aa5dd306d74b6bcec65904d2ce) | Do not confuse fixed-version old cocotb, etc., with the current common environment. |
| nvdla/hw | [`8e06b1b9d85aab65b40d43d08eec5ea4681ff715`](https://github.com/nvdla/hw/tree/8e06b1b9d85aab65b40d43d08eec5ea4681ff715) | `nvdlav1`. Trace environment with fixed configuration 1.0. |
| chipsalliance/caliptra-rtl | [`bcd1a0c2dd897c2f378ad068c28a3452342111d2`](https://github.com/chipsalliance/caliptra-rtl/tree/bcd1a0c2dd897c2f378ad068c28a3452342111d2) | Revision used for the code walkthrough. When applying to products, separately verify the mapping between RTL, ROM, firmware, and submodules. |

In the fixed version of OpenTitan, do not assume `util/dvsim/dvsim.py`; verify [Dependency specification](https://github.com/lowRISC/opentitan/blob/0f8469f729ce8e84993c9987f90af3589172c79d/pyproject.toml). Execution of the EDA flow and result aggregation by DVSim, and extraction and inquiry of the plan by Testplantool, are separate roles. Successful completion of the latter does not mean RTL test success.

Do not replicate the entire upstream source under Git management; reference it via links, manual exercises, and necessary modification diffs. Retain the LICENSE, NOTICE, and SPDX of individual files of the obtained source. In particular, the LICENSE of CVA6 and the conditions of each file are not uniform. This repository’s LLVM exception does not apply to the upstream files.

Listing the inspected version of an IP next to the inspected version of a separate testbench does not establish compatibility between them. In addition to the submodule gitlink, save the actual commits fetched by Bender, etc. Even if the upstream setup contains `--remote` or variable branch names, record the runtime resolution results in the reproduction log.

## 4. Reading the large environment in order

1. **Architecture and plan**: Check the core/IP, ISA/parameters, testlist/testplan, and requirements and corresponding tests.
2. **Stimulus**: Separate the generated programs from stimuli provided externally, such as memory responses, interrupts, and resets.
3. **Observability**: Track the monitor's sampling points, acceptance and completion, and RVFI and bus analysis ports.
4. **Comparison with expected values**: Verify the roles of the ISS, predictor, RAL, etc., the granularity of comparison, and the settings and connections that enable comparison.
5. **Reachability and completion**: Check functional and code coverage, correspondence with the plan, remaining requirements and incomplete tasks, and adoption rules for errors and timeouts.
6. **Reproduction**: Append the source, vendor/submodule, tool, configuration, and versions of inputs and artifacts to the test name and seed.

Check that the scoreboard actually compares the results in the selected configuration. Defining its class alone does not enable the comparison. Read the CVA6 `tandem_enabled` and OpenTitan UART `en_scb`, mapping them to the generation, connection, and execution steps.

For comparison with the ISS, align the handling of the ISA, XLEN, privileges, CSRs, exceptions, interrupts, and memory. We do not swap the lowRISC fork used by Ibex and the Spike referenced by CVA6 by name alone. We also distinguish between comparisons at instruction retirement and matches in cycles and implementation timing.

## 5. Perspectives that can be brought in from small teaching materials

| Topics in this repository | Points to verify upstream |
| --- | --- |
| [Item expansion from the specification](spec-to-test-items-walkthrough.md) | Mapping between testpoint descriptions and the actually selected tests and configurations |
| [Independent reference model](cpp-reference-verification.md) | Basis of the ISS and predictor, independence from the DUT, comparison targets, and synchronization conditions |
| [Migration to UVM](uvm-migration-guide.md) | Reuse of existing checkers, responsibilities of monitors and scoreboards, configuration, and TLM connections |
| [Functional coverage](functional-coverage.md) | Track verification-plan items, tests run, and bin hits separately |
| [Faults and recovery](automotive-verification.md) | Observation points and pass/fail conditions for detection, cancellation, output, cause retention, and recovery |

Before adding upstream ISA, bus, and security features, select one normal minimal case and trace from input to comparison and completion. If the environments share RISCV-DV, an ISS, or vendor libraries, document their common implementations and assumptions before treating their results as independent references.

## 6. Scope of execution verification

13 are reference examples where fixed source configurations were confirmed. [OpenTitan testplan tool](../../examples/reference-opentitan-dv/README.md#a-small-exercise-that-does-not-use-commercial-tools) exported three custom testpoints to CSV, queried the two that matched the conditions, and compared their contents.

During this process, we reproduced a bug where the verification version of the CLI `--fields si_stage` returned `stage`. It also documents an example fix that splits the argument string into a list before passing it to the library, along with a cross-check of the output before and after the fix. This record does not indicate that the fix was submitted to or adopted by the upstream project.

In [PicoRV32 exercise](../../examples/reference-picorv32/README.md#small-exercise-connect-the-display-to-automatic-judgment), the upstream simple TB was executed, and automatic judgment and a time limit were added to the copy. It cross-checks normal 8 stores and 7 loads, and negative examples with +2 program and memory response halts. Negative examples serve as controls for checks and are not counted as detections of unknown CPU defects or RTL mutations.

In [LiteDRAM exercise](../../examples/reference-litedram/README.md#small-exercises-that-do-not-use-an-external-hdl-simulator), 3 refresh tests and 3 ECC tests (normal, 1-bit correction, and 2-bit error detection) were executed. The 6 Migen simulation cases do not include evaluation of all tests, generated Verilog, PHY, actual DRAM, or actual hardware. PULP AXI, Corundum, and Caliptra involve reading fixed source, comparison paths, and conditions.

In [NVDLA I/O correction example](../../examples/reference-nvdla/README.md#defects-and-correction-examples-in-output-file-processing), we reproduced issues where comparisons were missed due to C++ harness output file processing and I/O failures were overlooked. After the methods were extracted, all eight checks using alternate bus responses and injected I/O failures passed. It records the scope of fix diffs and unit verification, rather than building and running the entire RTL, arithmetic C model, or upstream.

Full upstream UVM, CPU ISS comparison, HPDcache testbench construction and execution, OpenTitan chip simulation, and coverage convergence and sign-off are unverified. The 13 reference examples are reading guides and manual exercises for real projects. The unified runner counts only local examples in its 229 registry entries and 195 root jobs.

Acquisition, exercise, documentation review, and audit of existing regressions for the fixed version are consolidated in [Run record](../../PROVENANCE.md#upstream-dv-20261103).

For additional items for CV32 series, CVFPU, HPDcache, Mirafra, and PicoRV32, refer to [Record of extensions](../../PROVENANCE.md#upstream-dv-expansion-20261103).

For the five items other than the CPU and the LiteDRAM exercise, refer to [Record of additions and verifications](../../PROVENANCE.md#noncpu-dv-20261103).
