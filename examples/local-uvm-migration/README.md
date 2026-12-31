# Migrating to passive and active UVM with saved vectors and checking against the original environment

[日本語](README.ja.md)

Provide the same saved vectors as [APB example](../local-apb/README.md) to the old testbench and the native SystemVerilog UVM environment. The UVM side observes **passive agent**, and executes configuration objects, factory, analysis connections, scoreboard, SVA reporting, and reachability. Python handles startup, matching, and recording, while UVM classes run on Accellera's implementation.

The default passive mode instantiates M1 through M2 of [Migration guide](../../docs/method/uvm-migration-guide.md). `--mode active` runs migration stage M3, which replaces the old procedure with a UVM sequence and driver, followed by additional RAL checks after replay. Indicates the range in [Section 8](#active-replay-and-ral). For virtual sequences of multiple agents, refer to [GAIN collaboration example](../local-uvm-coordination/README.md); for top-level RAL of multiple IPs, refer to [Design documentation](../../docs/method/uvm-practical-design.md).

## 1. Compare the same inputs and observations

```mermaid
flowchart TD
  accTitle: Compare the same saved inputs between the old environment and passive UVM
  accDescr: Provide the saved vectors to the old Icarus environment and the UVM-side module replacer, and cross-check the 14 items of pre- and post-update observations and the achievement of the old goal.
  V["The same saved vectors <br/> input 7 items and clock order"] --> L["Old APB environment of Icarus"]
  V --> R["Module-side replay<br/>No stimulus generation by the UVM driver"]
  R --> D["Same APB RTL"]
  D --> M["UVM monitor<br/>scoreboard"]
  L --> C["Align before and after <br/>cross-check 14 items"]
  M --> C
  C --> G["Check agreement with the original goals, report any missed goals,<br/>and verify that comparison completed"]
```

The inputs to replay are reset, PSEL, PENABLE, write direction, address, data, and events, totaling 7 items. From the old VCD, extract pre-update inputs, PREADY, PSLVERR, read values, CONFIG, PENDING, and post-update CONFIG, PENDING. Cross-check with the same 14 items of the UVM monitor on a per-clock basis.

Since the old side uses Icarus and the new side uses Verilator, the VCD file strings themselves are not compared. For comparison with the UVM trace, align legacy pre-update samples with the instant just before the rising edge and post-update samples with the end of the NBA region. Failures also include differences in inputs, line counts, order, values, and missing final observations.

This is a cross-check of 0/1 behavior for saved cases, not an equivalence proof for arbitrary inputs. X/Z, glitches between samples, physical timing, and CDC are out of scope.

## 2. Items to carry over in UVM

| Components and mechanisms | Implementation and judgment |
| --- | --- |
| Configuration objects | Summarize vif, wait configuration, expected count, active/passive, and comparison enablement in `migration_cfg`, and pass them to the target agent.  |
| passive agent | Generate only the monitor. If a driver or sequencer exists, cause failure before playback starts.  |
| Reference model | Reuse the existing UVM `apb_scoreboard`, adding wait, request hold, response checks, and collection of old targets.  |
| Analysis connection | Connect to the imp for the derived scoreboard. Connecting only to the base class's nonvirtual `write()` would bypass the added checks.  |
| End | Hold the objection and wait for the old regenerator's completion event using `wait_on()`. Separately require that the planned count, observed count, and comparison count match.  |
| factory | Replace with `corrupt_monitor` only during diagnosis to detect faults in the observed values.  |
| SVA | Assert the synchronous reset result in the next sample. The action reports to UVM, and the report's error and non-zero exit are confirmed.  |

The wait configuration is the same as the old example: 0, 1, or 3. Read the old catalog as-is; wait=0 requires 20 targets, and wait=1/3 requires 21 targets. Collect IDs from `MIG_COVER` on the new side and `COVER` on the old side, and confirm that the sets of passed identical cases match. This is a separate set from the nine goals of the basic UVM and RAL examples.

SVA reads two goals, `cp_reset_seen` and `cp_reset_done`, from the native DB, and cross-checks the presence of source, hierarchy, and counter, as well as the number of action log entries. The functional goals for 20/21 use procedural observation logs, while the two SVA goals use native user counters. The 20 or 21 goals in each configuration are not measured using a native covergroup.

Enable SVA fixed for each execution. On/off control during execution and scope control for multiple instances are not included in the scope of this example.

## 3. Fill in uncovered items from minimal stimulus

Execute normal cases in the order of nominal operation, old boundary cases, and saved random sequences. Nominal operation consists only of normal writes and reads to CONFIG. With wait=0, it remains at 4/20; with wait=1/3, it remains at 5/21.

The boundary cases add reads and writes across every address class, representative data, W1C, resets during IDLE, SETUP, and ACCESS, back-to-back transfers, and the applicable wait states. They reach all 20 goals with wait=0 and all 21 with wait=1 or 3. Record the goals still open at each stage in `coverage-progress.json`. A nominal run alone cannot establish that all goals have been met.

This is a convergence check that adds fixed boundary cases. Handle SystemVerilog constrained-random and native bins in [UVM randomization example](../local-uvm-random/README.md).

## 4. Verify detection capability with intentional errors

| Case | Expected detection |
| --- | --- |
| RTL mutation 1: Update CONFIG during SETUP | Old side `APB_STATE`, new side `UVM_CONFIG` |
| RTL mutation 2: W1C takes priority over events | Old side `APB_W1C`, new side `UVM_PENDING` |
| RTL mutation 3: Prohibited writes update CONFIG | Old side `APB_ERROR_SIDE_EFFECT`, new side `UVM_CONFIG` |
| Corrupt monitor observations | Detect errors in factory-replaced observations using `UVM_CONFIG` |
| Leave the scoreboard unconnected | `MIG_COMPARISONS`. Do not pass if only observations are performed and comparisons are zero |
| Set the agent to active | `MIG_OWNERSHIP`. Do not drive simultaneously with the old replays |
| Destroy only SVA observations | `MIG_SYNC_RESET`. Verify the path from native assertions to UVM reports and non-zero exit |

The last four are diagnostics of the verification environment and do not add to the RTL mutation detection rate. Require the expected label and non-zero exit; do not treat timeouts or other anomalies as success. Do not aggregate functional coverage from negative examples.

<a id="5-実行"></a>

## 5. Run the example

Prepare a POSIX environment, Python 3.12 or later, Icarus Verilog, Verilator 5.052, a C++20-compliant compiler and make, and Accellera UVM 2020-3.2. Perform [Library preparation](../local-uvm/README.md#library-preparation) and execute from the repository root. To reuse the code and C++ harness among the examples, obtain the entire repository.

```sh
python3 examples/local-uvm-migration/run.py \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2 --seed 73
python3 examples/local-uvm-migration/run.py \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2 --profile nightly --seed 73
python3 -m unittest discover -s examples/local-uvm-migration/tests -v
```

Default smoke uses wait=1 and runs three normal cases (nominal, boundary, and 200 random operations with one seed) plus sensitivity checks, producing **25 JUnit cases**. Default nightly uses three seeds for each of wait=0, 1, and 3, with 2,000 random operations per seed, producing **91 JUnit cases**. You can select ranges with `--wait all|0|1|3` and `--transactions`. Add separate operations for initialization and termination checks. Count execution, comparison, and build for both environments as separate judgments, and do not treat the JUnit count as an independent requirement count.

`--out` specifies a new directory. Save the source and external UVM hashes, all inputs, tool version, build, logs/VCD/normalized traces/results per case, comparison diffs, progress of uncovered items, and JUnit.

```sh
# Both expect a regression overall exit code of 1.
python3 examples/local-uvm-migration/run.py \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2 --demo-bug 1
python3 examples/local-uvm-migration/run.py \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2 --sva-off
```

The first case introduces a fault only on the new implementation in the normal run. A pass on the legacy implementation cannot mask that fault. The latter fails due to insufficient SVA reachability and sensitivity.

## 6. Attached code to calibrate covergroup ratios.

[`coverage_probe.sv`](coverage_probe.sv) is an independent calibration fixture that does not use UVM. Provides two known samples to policy 2 bin, size 3 bin, and cross 6 bin, and displays the API values and two aggregation methods. Builds separately from the main environment's `tb/top.sv`.

```sh
mkdir -p artifacts/uvm-coverage-probe
verilator --cc --exe --build --timing --coverage-user --top-module top \
  --Mdir "$PWD/artifacts/uvm-coverage-probe/build" \
  "$PWD/examples/local-uvm-migration/coverage_probe.sv" \
  "$PWD/examples/local-uvm-random/sim_main.cpp"
(
  cd artifacts/uvm-coverage-probe || exit
  ./build/Vtop
)
```

The display in Verilator 5.052 was instance=45.454545, type=0, item equal-weight average=55.555556, total bin ratio=45.454545. `matches_weighted=0` is a diagnostic that reports this difference, not a DUT failure. The native DB has 11 bins, of which 5 bins are non-zero. See the [How to read the ratio](../../docs/method/uvm-practical-design.md#62-distinguish-the-overall-bin-fraction-from-the-average-across-coverage-items) for details.

## 7. Verification scope

On 2026-10-31, smoke and nightly runs, three types of RTL mutations, four types of environment diagnostics, `--demo-bug 1`, `--sva-off`, and runner self-tests were confirmed. [Addendum record](../../PROVENANCE.md#organization-of-the-qiita-uvm-series-and-execution-examples-of-passive-migration-2026-10-31) aggregates ranges and evidence.

Verification is limited to synchronous 0/1 observations of saved vectors. The decision to decommission the legacy environment, all UVM APIs, commercial VIPs, RALs for multiple IPs, and proofs of arbitrary inputs and histories are not included. The remainder of the migration is mapped to [Plan template](../../docs/templates/uvm-migration-plan.md).

<a id="active-replay-and-ral"></a>

## 8. Replacement with sequences and drivers, and additional RAL checks

```sh
python3 examples/local-uvm-migration/run.py --mode active \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2
python3 examples/local-uvm-migration/run.py --mode active --profile nightly \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2
```

In active mode, `replay_sequence` converts saved rows to `cycle_item` and passes them to `replay_driver` through the sequencer. The driver drives inputs, resets, and events, and the module-side legacy replayer does not start. It is verified before replay that the driver and sequencer exist and the legacy side does not drive. Incorrect passive settings are rejected by `MIG_OWNERSHIP`.

```mermaid
flowchart LR
  accTitle: Active replay of saved inputs and additional RAL drive paths
  accDescr: Send saved inputs from the sequence to the sequencer and driver, stop the old replacer, and drive the same inputs. Post-replay RAL checks are separate-interval checks using the same sequencer and driver via the adapter.
  V["Saved input"] --> S["replay sequence"] --> Q["sequencer"] --> D["replay driver"] --> U["APB RTL"]
  R["Post-replay: RAL check and comparison"] --> A["adapter"] --> Q
  U --> M["Replay interval monitor<br/>scoreboard"]
```

Maintain the falling-edge drive, rising-edge acceptance, and post-update observation of the same saved row, and cross-check with the old environment for the same 14 items, 20/21 targets, and three types of RTL mutations. Replay the inputs one cycle at a time so that resets during SETUP or ACCESS and cancelled transfers are preserved. This is separated from the stage of changing stimuli to SV random generation.

After playback completes, connect the RAL adapter to the same sequencer and driver, and add CONFIG write, mirror comparison and actual readback, and ID read. Check each status against the expected value, and request `MIG_RAL_COMPLETE checks=3` exactly once. Three items confirm write status, CONFIG actual readback, and ID actual read; reject mirror comparison errors separately from the UVM report.

Comparison of the 14 old and new items is within the playback interval of saved input. The additional RAL interval is determined by a separate completion record and actual read, and does not add to the observation count in the playback interval or the old 20/21 targets. The results do not establish that RAL alone covers every requirement of the old environment, that PENDING prediction has been migrated, or that migration covers every RAL API.

In active mode, in addition to conventional diagnostics, verify `MIG_RAL_COMPLETION` when RAL processing is omitted, and `MIG_RAL_READBACK` when the RAL readback expected value is made incorrect. Smoke tests consist of 27 JUnit tests with wait=1; nightly tests consist of 97 JUnit tests with wait=0/1/3. Count separately from the 25 passive and 91 passive items.

For execution confirmation after adding active, refer to [Additional record on 2026-10-31](../../PROVENANCE.md#verification-workflow-expansion-20261031). On 2026-12-26 one declaration of `top.sv` changed, because it gave a static variable a value without the keyword `static`. The [record of that day](../../PROVENANCE.md#dram-and-status-20261226) has the runs.
