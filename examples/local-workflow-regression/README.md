# Running seven analysis, closure, integration, and UVM examples together

[日本語](README.ja.md)

Run the following local examples in sequence. Each child process must exit successfully, report the planned number of cases, and pass every check through completion.

1. [Automatically minimizing a failing operation sequence](../local-failure-reduction/README.md)
2. [Coverage-guided stimulus adjustment](../local-coverage-feedback/README.md)
3. [AXI4-Lite 64-to-32-bit width conversion](../local-width-converter/README.md)
4. [APB access protection and configuration lock](../local-access-control/README.md)
5. [Memory with ECC and scrubbing](../local-ecc-memory/README.md)
6. [Clock stop and restart and reset control](../local-clock-reset/README.md)
7. [SystemVerilog UVM and RAL](../local-uvm/README.md)

## Aggregation of analysis, 4 circuits, and UVM

In core, select analysis and 4 circuits; in uvm, select the UVM example; in all, launch all 7 examples.

```mermaid
flowchart TD
  accTitle: Aggregation of analysis, 4 circuits, and UVM
  accDescr: In core, select analysis and 4 circuits, in uvm, select the UVM example, in all, launch all 7 examples.
  P["local-workflow-regression"] --> C["core: 6 examples"]
  C --> A["Failure minimization and stimulus adjustment"]
  C --> R["Width conversion, protection, ECC memory, and clock"]
  P --> U["uvm: APB UVM and RAL"]
  A --> E["Details and results per child"]
  R --> E
  U --> E
  E --> G["Completion and success cross-checked against the pass/fail determination of 7 parent items"]
```

The number of RTL executions during exploration is a separate record. Do not double-count the 7 parent items and the 83/111 child items.

| Classification of direct children | smoke JUnit | nightly JUnit |
| --- | --- | --- |
| 4 circuits, 8 configurations | 56 items | 72 tests |
| Reduced stimulus adjustment | 6 + 8 items | 6 + 16 items |
| UVM | 13 items | 17 items |

## Run the example

Commonly use Python 3.10 or later and Icarus. UVM requires Verilator 5.052, a C++20 build environment, and separately prepared UVM 2020-3.2.

```sh
python3 examples/local-uvm/setup_uvm.py --out /tmp/lsi-uvm-library
python3 examples/local-workflow-regression/run.py \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2 \
  --out artifacts/workflow-smoke
python3 examples/local-workflow-regression/run.py \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2 \
  --profile nightly --out artifacts/workflow-nightly
```

Before UVM preparation, specify `--stage core` for the remaining 6 examples; if only UVM, specify `--stage uvm --uvm-home ...`. This is a pass only for the selected range, and unselected examples are not counted as passes. `--child-timeout` sets the time limit in seconds for each child regression. One normal UVM build covers both wait-state configurations and all mutations.

## Count and scope of verification

The parent JUnit has an aggregated pass/fail decision for 7 items; the sum of child JUnit tests is 83 smoke / 111 nightly. The breakdown is 56/72 items for 4 circuits and 8 configurations, 6 reduced items, 8/16 items for stimulus adjustment, and 13/17 items for UVM. The number of RTL executions during exploration is saved separately to `executions.json` for each child. We count each child result once, even when both the parent and a pre-existing regression report the same circuit.

The targets for the four new circuits are 19 for width conversion, 14 for access protection, 11 for ECC memory, and 10 for clock and reset, per configuration. Stimulus adjustment targets 11 for existing Streams and 9 for UVM. Fault models and assumptions/exclusions are documented in each README. 100% represents the achievement rate for each instructional catalog.

Cross-check the `manifest.json` of each output destination, child logs and execution records, and the `summary.json`, `junit.xml`, and detailed evidence of the child. Unexpected termination, an empty plan, or an incomplete run cannot pass. Coverage from negative tests alone cannot qualify a normal run.

```sh
python3 -m unittest discover -s examples/local-workflow-regression/tests -v
```

The additional self-tests total 51 items: 9 for width conversion, 5 each for the other three circuits, 5 for reduction, 4 for stimulus adjustment, 5 for UVM judgment, 9 for common evidence, and 4 for aggregation. The UVM verdict tests do not compile the environment. The regression above separately verifies actual UVM execution.

On 2026-10-27, all 7 examples of smoke/nightly tests and 40 additional tests at the specified time points succeeded with Python 3.14.7, Icarus Verilog 14.0 development version, Verilator 5.052, and Accellera UVM 2020-3.2. We also confirmed that the source SHA-256 recorded in each child manifest matched the files used during that run. The earlier 190 tests are excluded from the additional-test count. Four regression tests for width conversion were added in the overall review, and one check for aggregation result IDs was further added, bringing the total to 45 tests. On 2026-11-12, the number of common evidence checks was increased from 3 to 9, and the current self-tests total 51 tests.

Child results in list format require non-empty unique check IDs, and reject missing IDs, duplicates, and invalid result elements.
