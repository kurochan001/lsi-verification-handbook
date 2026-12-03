# Caliptra cryptographic and key-management IP verification environment

[日本語](README.ja.md)

This example covers reading the cryptographic key management IP that constitutes the Root of Trust, including known expected values, UVM predictors and checkers, zeroize and reset, functional coverage, and reusability in higher-level environments. Start with the SHA-512 unit test environment as the entry point. See also [Comparison of public DV environments](../../docs/method/open-source-dv-environments.md).

## Reference revisions

Read [chipsalliance/caliptra-rtl / `bcd1a0c2dd897c2f378ad068c28a3452342111d2`](https://github.com/chipsalliance/caliptra-rtl/tree/bcd1a0c2dd897c2f378ad068c28a3452342111d2). This is the fixed version for reading as of 2026-11-03. When applying to actual products, verify the corresponding releases of RTL, ROM, and firmware, as well as the submodule versions.

## Suggested reading order

| Order | Source | What it checks |
| --- | --- | --- |
| 1 | [README execution procedure](https://github.com/chipsalliance/caliptra-rtl/blob/bcd1a0c2dd897c2f378ad068c28a3452342111d2/README.md) | Paths for Verilator, unit TB, and UVM unit and higher-level environments, along with their respective dependencies. |
| 2 | [SHA512_predictor.svh](https://github.com/chipsalliance/caliptra-rtl/blob/bcd1a0c2dd897c2f378ad068c28a3452342111d2/src/sha512/uvmf_sha512/uvmf_template_output/verification_ip/environment_packages/SHA512_env_pkg/src/SHA512_predictor.svh), [Expected vectors](https://github.com/chipsalliance/caliptra-rtl/tree/bcd1a0c2dd897c2f378ad068c28a3452342111d2/src/sha512/tb/vectors) | Processing to read expected values from the SHA mode and test number, including file, length, and selection criteria |
| 3 | [SHA512_environment.svh](https://github.com/chipsalliance/caliptra-rtl/blob/bcd1a0c2dd897c2f378ad068c28a3452342111d2/src/sha512/uvmf_sha512/uvmf_template_output/verification_ip/environment_packages/SHA512_env_pkg/src/SHA512_environment.svh) | Connection of input monitor → predictor → expected value port, and output monitor → measured value port |
| 4 | [sha512_ctrl_cov_if.sv](https://github.com/chipsalliance/caliptra-rtl/blob/bcd1a0c2dd897c2f378ad068c28a3452342111d2/src/sha512/coverage/sha512_ctrl_cov_if.sv) | Coverpoints and crosses for mode, init, next, ready, zeroize, etc., and their enablement at build time |

Do not judge the presence or absence of implementation based solely on the generated predictor template comments. This version includes processing to select the expected file and generate and send expected value transactions. `SHA512_environment` connects the expected values and measured values to `uvmf_in_order_scoreboard`. Track the comparison order, remaining items, missing expected files, and the range of modes and test numbers until the test completion conditions are met.

```mermaid
flowchart TD
  accTitle: Connection between Caliptra SHA-512 expected values and measured values
  accDescr: DUT input observations are passed to the predictor, which generates expected values from expected vectors selected by test number and mode. Passed to the in-order scoreboard along with output observations for comparison.
  D["SHA-512 DUT"] -- "Input observation" --> I["Input monitor"]
  I --> P["SHA512_predictor<br/> selected by mode and test number"]
  V[".rsp expected vector"] --> P
  P -- "Expected result" --> S["in-order scoreboard"]
  D -- "Output observation" --> O["Output monitor"]
  O -- "Measured value" --> S
```

This is a diagram for reading the fixed version of `connect_phase()`. Connect `expected_analysis_export` to the expected stream and `actual_analysis_export` to the observed stream. Check what ensures that corresponding transactions arrive in the same order. Read the coverage measurement path separately from this comparison path.

## Points to consider when reading as a security IP

| Aspect | Questions to expand into verification items |
| --- | --- |
| Cryptographic values | Whether mode, message length, multi-block, and byte order match the expected vectors |
| Erasure of secret state | When a zeroize or reset occurs during an operation, when should you check internal state, result validity, and readiness for the next request? |
| State conflicts | How to stimulate combinations of init/next and ready, and zeroize and processing state, and what to compare |
| Connection to the upper layer | Which observation points receive keys, PCR paths, access permissions, error notifications, and firmware operations |

The table consists of questions for creating verification items from specifications; it is not a list showing that the fixed version has proven all items. A match of hash values alone does not confirm key confidentiality, access control, fault injection resilience, or side-channel countermeasures. Map to [Item expansion from the specification](../../docs/method/spec-to-test-items-walkthrough.md) and [Selecting cross conditions](../../docs/method/cross-test-selection-walkthrough.md) when reading.

## Tools, licenses, and verification scope

The upstream procedure for the fixed version refers to UVM 1.1d, UVM Frameworks, QVIP's AHB model, Avery AXI VIP, etc. Not all dependencies, including commercial VIP, can be obtained from the public repository alone. Although there is an alternative path using Verilator, the file for the covergroup in question is enclosed by `ifndef VERILATOR`, so success on that path cannot be counted as evidence of measurement for the same functional coverage.

The review covered the pinned source, expected-value path, TLM connections, coverage, and run conditions. Execution of cryptographic IP or SoC RTL, full UVM, full-vector verification, and security evaluation/certification have not been performed. Retain the conditions of [LICENSE](https://github.com/chipsalliance/caliptra-rtl/blob/bcd1a0c2dd897c2f378ad068c28a3452342111d2/LICENSE) and each file and external dependency. Do not replicate upstream code under Git management, and do not add it to the integrated nightly.
