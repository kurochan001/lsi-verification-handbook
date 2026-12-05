# Verifying APB registers with SystemVerilog UVM and RAL

[日本語](README.ja.md)

Verify existing [APB registers](../local-apb/README.md) with the actual SystemVerilog UVM class library. This is not an example of emulating UVM in Python. Executed with Verilator 5.052 and Accellera UVM 2020-3.2. For status, refer to [Verilator official release notes](https://verilator.org/guide/latest/changes.html) and [Accellera distribution information](https://www.accellera.org/downloads/standards/uvm).

For procedures to migrate from an existing environment, refer to [UVM migration guide](../../docs/method/uvm-migration-guide.md). This example and the non-UVM side have different mandatory goals and wait configurations, so they are used as a starting point to check the correspondence with old requirements and identify gaps. Examples that use the same saved input to check passive observations and old-new differences are split into [UVM migration execution example](../local-uvm-migration/README.md). You can also read from [UVM fundamentals and reading guide](../../docs/method/uvm-basics.md).

## Double cross-checking between the RAL and an independent scoreboard

The RAL frontdoor is converted to actual APB, and the monitor's observations are compared with expected values derived from the specification.

```mermaid
flowchart TD
  accTitle: Double cross-checking between the RAL and an independent scoreboard
  accDescr: The RAL frontdoor is converted to actual APB, and the monitor's observations are compared with expected values derived from the specification.
  T["UVM test and sequence"] --> R["RAL frontdoor"] --> A["Adapter, sequencer, and driver"] --> U["APB RTL"]
  U --> M["monitor"] --> S["Independent scoreboard"]
  T --> P["Explicitly predict the specification value after the event"] --> R
  R --> C["Compare actual read with mirror using UVM_CHECK"]
```

Do not copy DUT PENDING to explicit predict Predict alone does not determine pass/fail; also require scoreboard and actual read

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Normal bus operations | Frontdoor and auto prediction | Return status and scoreboard |
| Event and W1C race condition | Explicitly predict specification values after completion | Subsequent actual read-back comparison |
| Reset | Perform DUT drive and RAL reset separately | Initial value and mirror matching |

## Configuration and judgment

The agent has a sequencer, driver, and monitor, and passes the virtual interface via `uvm_config_db`. The monitor observes the actual APB completion and events, and the state after the edge. The scoreboard independently updates expected values for CONFIG and PENDING, and matches read values, error responses, and states including SETUP and waiting.

Register CONFIG (RW), ID (RO), and PENDING (W1C) in the RAL. Normal frontdoor access uses auto prediction. After a hardware event and W1C conflict, explicitly predict PENDING from the specification model after the bus operation ends, and compare with actual reads in the subsequent `mirror(UVM_CHECK)`. Do not directly copy the DUT's PENDING value to the mirror. Do not rely solely on `predict()` as a pass criterion; also require scoreboard comparison and actual reads. This is not an alternative implementation that connects a `uvm_reg_predictor`.

Reset driving to the DUT and the RAL's `reset()` are performed separately. Check the return status of each front-door access. Generate the data sequence using a fixed algorithm with a seed; do not use the SystemVerilog constraint solver or `randomize()`.

On 2026-11-07, I changed the adapter `bus2reg` argument name from `item` to `bus_item`. When overriding virtual methods, the argument names must also match the original declaration. Verilator does not reject the difference, but it became an error in [Verification with kirimasim](../../docs/case-study-kirimasim/README.md#when-kirimasim-supports-uvm). The verification content has not changed.

<a id="ライブラリの準備"></a>

## Library preparation

Use a build environment that supports POSIX environments, Python 3.10 or later, Verilator 5.052, and C++20. Do not incorporate the UVM library into Git; explicitly prepare it in an external directory. `run.py` is not automatically downloaded.

```sh
python3 examples/local-uvm/setup_uvm.py --out /tmp/lsi-uvm-library
python3 examples/local-uvm/run.py \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2 \
  --out artifacts/uvm-apb
```

Setup verifies [Accellera's official archive](https://www.accellera.org/images/downloads/standards/uvm/1800.2-2020.3.2%20Release.gz) against SHA-256 `4664ac015f23c72106dd785906aa874d70932ea63f74b85de1e32fa5339c15eb` before extracting it. Existing output directories are preserved. The previously obtained archive can be passed via `--archive` (verification is the same). `--fetch <file>` only downloads the archive and writes it to a new file once its SHA-256 matches, which CI uses to keep it in a cache. If verification fails, it displays the Hash, byte count, and initial format of the received content. Leave the library LICENSE, NOTICE, and DEVIATIONS as distributed and verify them at use. No external code is reprinted in this repository.

## Regression testing and evidence

With both APB wait 0 and 2 configurations, perform read/write, ID, W1C and event priority, prohibited access, and post-reset mirror verification, requiring 9 targets each. smoke repeats CONFIG write and mirror verification with 8 data items; nightly does so with 50 data items × 3 seeds.

```sh
python3 examples/local-uvm/run.py --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2 --profile nightly
python3 -m unittest discover -s examples/local-uvm/tests -v
```

Run the three existing RTL mutations (a premature update in SETUP, incorrect W1C priority, and a state update on a prohibited write) separately from the diagnostic run with an incorrect expected ID. The final diagnosis is not included in the RTL mutation detection rate.

A normal run requires the scheduled number of transfers, reads, writes, and error responses, a single completion record, zero UVM_ERROR/FATALs, and a VCD. Because the default UVM fatal termination may result in a process exit code of 0, convert UVM_FATAL to `$fatal(1,...)` using a report catcher. A negative test requires a single scheduled CHECK_FAIL label and a non-zero exit code.

For the `UVM_NO_DPI` configuration that does not use DPI, allow exactly one instance each of the known `NO_DPI_USED` and `NO_VISIT_CHECK` warnings. Unknown UVM warnings or a different count constitute a failure. The results do not cover name checks or other operations that require DPI. Save compile-time warnings to `build.log`; do not treat them as lint warning-free.

Save SHA-256 hashes of all teaching materials and external library src files to `manifest.json` and `uvm-source.json`; save tool versions to `tools.json`; save logs, VCDs, and pass/fail results for each run. JUnit reports 13 smoke cases and 17 nightly cases. Each total includes one build plus normal runs, negative tests, and coverage-goal checks for each configuration. The scope excludes a native covergroup database, commercial verification IP, full APB conformance, and migration of the UART verification environment to UVM.
