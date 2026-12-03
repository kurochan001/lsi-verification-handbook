# CVFPU and its cvfpu-uvm verification environment

[日本語](README.ja.md)

This is an example of reading the arithmetic IP CVFPU (FPnew) and its verification environment cvfpu-uvm separately. Learn about floating-point expected values, exception flags, transaction IDs, and cancellation and completion due to flush and reset. See also [Environment comparison](../../docs/method/open-source-dv-environments.md).

## Reference revisions

| Role | Repository and fixed commit |
| --- | --- |
| Arithmetic IP | [cvfpu / `7093289d00ec842c94ca973e2d5ba9301fb11363`](https://github.com/openhwfoundation/cvfpu/tree/7093289d00ec842c94ca973e2d5ba9301fb11363) |
| UVM verification environment | [cvfpu-uvm / `2f787402256b76d00e397d72a00b57120db455cf`](https://github.com/openhwfoundation/cvfpu-uvm/tree/2f787402256b76d00e397d72a00b57120db455cf) |

The revisions above are intended for separate code-reading exercises. Compatibility between these two versions has not been tested. Records the version of the actual DUT and dependencies resolved by the testbench side.

## Track the operation results and protocol separately.

| Target for reading | Fixed version files | What to look for |
| --- | --- | --- |
| IP configuration | [fpnew_top.sv](https://github.com/openhwfoundation/cvfpu/blob/7093289d00ec842c94ca973e2d5ba9301fb11363/src/fpnew_top.sv), [fpnew_pkg.sv](https://github.com/openhwfoundation/cvfpu/blob/7093289d00ec842c94ca973e2d5ba9301fb11363/src/fpnew_pkg.sv) | Format, operation, rounding, flags, tag, acceptance, response, and flush |
| Testbench DUT | [tb_top.sv](https://github.com/openhwfoundation/cvfpu-uvm/blob/2f787402256b76d00e397d72a00b57120db455cf/top/rtl/tb_top.sv), [Bender.yml](https://github.com/openhwfoundation/cvfpu-uvm/blob/2f787402256b76d00e397d72a00b57120db455cf/Bender.yml) | Configuration of `fpu_wrap`, wrapper source, and actual dependency resolution |
| Comparison | [fpu_sb.svh](https://github.com/openhwfoundation/cvfpu-uvm/blob/2f787402256b76d00e397d72a00b57120db455cf/env/fpu_sb.svh) | Request holding per ID, comparison of response results and exception flags, cancellation, and remaining items |
| C++ reference model | [operations.cpp](https://github.com/openhwfoundation/cvfpu-uvm/blob/2f787402256b76d00e397d72a00b57120db455cf/ref_model_csim/cpp/src/operations.cpp) | Calculations using GMP/MPFR, handling of formats, rounding, special values, and flags |
| Selected tests | [fpu_reg_list](https://github.com/openhwfoundation/cvfpu-uvm/blob/2f787402256b76d00e397d72a00b57120db455cf/simu/fpu_reg_list), [sim_questa.yaml](https://github.com/openhwfoundation/cvfpu-uvm/blob/2f787402256b76d00e397d72a00b57120db455cf/simu/sim_questa.yaml) | Test name, iteration count, transaction count, seed, and termination condition |

For example, for half-precision addition, map normal values, ±0, denormalized numbers, rounding boundaries, infinity, NaN, overflow, and underflow to the specification. Do not rely solely on the host `float` or tolerance; verify that the result bit sequence, flags, NaN rules, input format, and rounding match. Using a reference model does not prove the correctness of that model.

In addition to verifying the computed values, check acceptance, ID, duplicates, missing entries, requests canceled by flush or reset, and unmatched items at termination. Starting with [C++ reference model](../local-cpp-reference/README.md) and [UVM with unordered responses](../local-uvm-outstanding/README.md) helps distinguish which checks cover computation and which cover communication.

```mermaid
flowchart TD
  accTitle: CVFPU requirement ID and numerical comparison path
  accDescr: Retain accepted requests by ID and compute reference results from the request corresponding to the response ID. Cross-check the response value and exception flags, and manage cancellations due to flush or reset.
  Q["Request observation"] --> H["Retain requests by ID"]
  H --> M["Reference the <br/> request corresponding to the response ID"]
  R["Response observation"] --> M
  M --> F["C++/MPFR reference calculation<br/>format, operation, and rounding"]
  F -- "Expected results and flags" --> C["Compare result bit sequence and <br/> exception flags"]
  R -- "Measured results and flags" --> C
  X["Flush and reset"] -. "Process cancellation targets" .-> H
```

The figure summarizes the comparison flow for `fpu_sb`. Even if values match, responses without corresponding requests or handling of cancelled IDs are not necessarily correct, so track both numerical comparison and ID management. The diagram explains the pinned revision. It does not report execution of the full UVM environment.

## Dependency Pinning and Execution Conditions

The pinned README explains CVA6 dependencies, but in reality `Bender.yml` references CVFPU and CORE-V-VERIF, and you select the wrapper from `modules/cva6-cvfpu/`. Do not rely solely on the README name for introduction; cross-check [.gitmodules](https://github.com/openhwfoundation/cvfpu-uvm/blob/2f787402256b76d00e397d72a00b57120db455cf/.gitmodules), Git gitlinks, and Bender resolution results. After using `master`, `develop`, or `submodule update --remote`, please also save the actual commits.

[Upstream README](https://github.com/openhwfoundation/cvfpu-uvm/blob/2f787402256b76d00e397d72a00b57120db455cf/README.md) uses QuestaSim, Xcelium, and VCS for paths, GMP and MPFR for C++ models, and Bender for dependency management. Read the unverified ranges such as rounding modes, formats, and vector operations listed in the upstream, and do not assume that the TB has verified all configurations the IP can generate. The CVFPU-side README also contains known items such as DivSqrt.

This time, we confirmed the fixed source, settings, and comparison paths. Model build, numerical verification, full UVM, porting to Verilator, and coverage closure have not been executed. Retain the upstream license and individual SPDX identifiers; do not replace them with a single repository license.
