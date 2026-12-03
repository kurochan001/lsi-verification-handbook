# Mirafra mBits APB and AXI4 verification IP

[日本語](README.ja.md)

Read the bus VIP released by Mirafra [mBits](https://mirafra.com/opensource/mbits/) and learn how to reuse stimulus, BFM, monitor, and comparison. Here, two fixed versions of APB and AXI4 are referenced. See also [Environment comparison](../../docs/method/open-source-dv-environments.md).

## Reference revisions

| VIP | Repository and fixed commit |
| --- | --- |
| APB | [apb_avip / `b9e0f885b85d7425d665fe544afa2f75b07a728d`](https://github.com/mbits-mirafra/apb_avip/tree/b9e0f885b85d7425d665fe544afa2f75b07a728d) |
| AXI4 | [axi4_avip / `86b46171c534dfa5521ecfe9329184d7b0d72898`](https://github.com/mbits-mirafra/axi4_avip/tree/86b46171c534dfa5521ecfe9329184d7b0d72898) |

This is an example of how to read a public VIP, not an example of verifying a single DUT named Mirafra. Verify the structure that separates the BFM on the HDL side from the UVM class on the HVL side, independently of the measured acceleration values.

## Read from APB to AXI4

| Where to start | Fixed version files | What it checks |
| --- | --- | --- |
| Minimum test for APB | [apb_regression.list](https://github.com/mbits-mirafra/apb_avip/blob/b9e0f885b85d7425d665fe544afa2f75b07a728d/src/hvl_top/testlists/apb_regression.list) | Actual class names such as `apb_32b_write_test`. Do not append extensions or duplicate `.list` |
| APB driving and comparison | [apb_master_driver_bfm.sv](https://github.com/mbits-mirafra/apb_avip/blob/b9e0f885b85d7425d665fe544afa2f75b07a728d/src/hdl_top/master_agent_bfm/apb_master_driver_bfm.sv), [apb_scoreboard.sv](https://github.com/mbits-mirafra/apb_avip/blob/b9e0f885b85d7425d665fe544afa2f75b07a728d/src/hvl_top/env/apb_scoreboard.sv) | Phase, wait and error, monitor observation and expected value basis |
| AXI4 modes | [README.md](https://github.com/mbits-mirafra/axi4_avip/blob/86b46171c534dfa5521ecfe9329184d7b0d72898/README.md), [makefile](https://github.com/mbits-mirafra/axi4_avip/blob/86b46171c534dfa5521ecfe9329184d7b0d72898/sim/questasim/makefile) | `MODE=b2b`, `slave`, and `master`. What is the DUT and which agent is active |
| AXI4 comparison | [axi4_scoreboard.sv](https://github.com/mbits-mirafra/axi4_avip/blob/86b46171c534dfa5521ecfe9329184d7b0d72898/src/hvl_top/env/axi4_scoreboard.sv), [Regression list](https://github.com/mbits-mirafra/axi4_avip/blob/86b46171c534dfa5521ecfe9329184d7b0d72898/src/hvl_top/testlists/axi4_back_to_back_regression.list) | AW/W/B, AR/R, ID, multiple in-flight, out-of-order, memory and data comparison, remaining items at completion |

The fixed AXI4 `b2b` is the path connecting the active master and active slave VIPs. Even if communication integrity is checked, distinguish it from the execution that verified the target product's RTL and independently generated expected values. When connecting to the DUT via `slave`/`master`, independently model the product's register, memory, and side-effect specifications, and map protocol checking to functional comparison.

`MODE` switches the compilation target package, and the fixed version procedure also changes the selection of compilation file lists. Save not only the commit, but also the selected mode, the actual file list, and the change diff.

## Execution conditions and checks upon application

Upstream [APB README](https://github.com/mbits-mirafra/apb_avip/blob/b9e0f885b85d7425d665fe544afa2f75b07a728d/README.md) supports Questa and Xcelium, and the source includes other commercial settings. Use the Makefile for Questa for AXI4 guidance. Separate the published SV/UVM source from the execution conditions of simulators, coverage, and accelerators.

In this reference example, we verified the acquisition of the fixed version, the source test list, and the configuration. Full UVM, build and execution with Verilator, emulation, and conformance and speed across the entire protocol are unverified. Map the wait, ordering, and comparison requirements learned in [Local APB](../local-apb/README.md) and [AXI4](../local-axi4/README.md) to the VIP's function table, configuration, and checkers.

In the adopted configuration, verify whether intended illegal transfers, comparison mismatches, timeouts, and result losses can be detected. Do not pass by suppressing all VIP warnings or by having both ends avoid reporting the same error. Retain the MIT LICENSE and copyright notice of the acquired version.
