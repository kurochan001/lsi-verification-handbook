# Approved open-source tools and uses for lsi-verification-handbook

[日本語](OPEN_SOURCE_TOOLS.ja.md) · [README](../README.md) · [AI policy](../AI_POLICY.md)

Each example specifies its inputs, expected behavior and checks. Cite that example’s instructions and report what was actually run. A description of a public project is not a reproduction of its results.

The table distinguishes minimum requirements (≥), pinned versions and examples of tested configurations. Use each tool only for the purpose shown.

| Tool | Approved use | Conditions and limits | Evidence |
| --- | --- | --- | --- |
| Icarus Verilog, Verilator, kirimasim | Run the examples selected for each simulator. | Check the example’s README for flags and supported cases. Icarus 14.x is a tested series. | [README](../README.md) · [kirimasim.yml](../.github/workflows/kirimasim.yml) |
| Yosys, SymbiYosys (SBY), Z3 | Prepare designs and check properties in the formal exercises. | Use the pinned environment and record the mode, assumptions and depth. | [README](../examples/local-formal-common/README.md) |
| cocotb | Drive a DUT and check its responses from Python. | Use the exercise’s input and independent expected behavior and record the simulator backend. | [README](../examples/local-cocotb/README.md) |
| Python ≥ 3.12 | Run documentation checks and prepare example environments. | The full environment requires Python ≥ 3.13. Distinguish docs, smoke and full runs. | [README](../README.md) · [Setup](../tools/ENVIRONMENT.md) |

## Other uses and source access

For an unlisted tool or a different use, [ask the maintainers](https://github.com/kurochan001/lsi-verification-handbook/issues/new/choose) first. Include the name, version, purpose and proposed evidence. Prior use in CI does not qualify a result as an expected value.

Running a tool grants no permission to inspect or port its source. Keep GPL or LGPL source out of implementation sessions. Follow the [commercial EDA restrictions and approval process](../AI_POLICY.md).
