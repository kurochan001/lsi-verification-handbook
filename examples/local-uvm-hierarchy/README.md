# Reusing child UVM environments and hierarchical RAL at a higher level

[日本語](README.ja.md)

Connect two register IPs to a single APB bus and operate them from the top-level virtual sequence via the hierarchical RAL. Reuse the existing `apb_block`, `apb_monitor`, and independent `apb_scoreboard`; do not create drivers or sequencers for the child environments. Place only one set at the top level.

## 1. Hierarchy and placement

```mermaid
flowchart TD
  accTitle: Top-level driving and two passive child environments
  accDescr: The top-level virtual sequence uses the hierarchical RAL and raw sequences. One set of driver and sequencer drives the shared bus, while the two child environments perform local observation and independent comparison.
  V["Top-level virtual sequence<br/>start null"] --> M["Top-level RAL map<br/>Two child submaps"]
  V --> RAW["Raw sequence for unassigned accesses"]
  M --> Q["Common sequencer and driver"]
  RAW --> Q
  Q --> D["APB decode and two IPs"]
  D --> C0["Child environment 0<br/>Existing monitor and scoreboard"]
  D --> C1["Child environment 1<br/>Existing monitor and scoreboard"]
```

| Configuration | Base for IP0 | Base for IP1 | Wait |
| --- | --- | --- | --- |
| layout0 | `0x00` | `0x40` | IP0=1, IP1=2 cycles |
| layout1 | `0x40` | `0x00` | Same |

The local offset of each IP is CONFIG=`0`, ID=`4`, PENDING=`8`. Call `add_submap` on the upper map and operate including the locked existing child model. Set the common sequencer, adapter, and auto prediction only on the upper map. Map the child physical interface and model using a typed configuration object.

Use the same child code in both configurations and verify at startup that the actual RAL addresses match the physical layout. Pass the decoded local address to the child monitor.

## 2. Independent judgment

The virtual sequence calls `start(null)` and coordinates RAL accesses with raw sequences running on the physical sequencer. It writes different values to both IPs and reads them back, also detecting alias wiring where writes to one IP overwrite the other. It also verifies reset, conflicts between W1C and events, and error responses to unassigned addresses.

The CONFIG expected value is held independently before the write. Prediction of PENDING by hardware events is derived from the contract of the given events, and does not pass by copying actual values from the DUT or scoreboard. It uses both mirror comparison and explicit expected-value comparison.

Each normal run performs `2×iterations+9` explicit read and response comparisons. Each child observes `3×iterations+6` transfers and also uses the existing scoreboard to compare state on every cycle. Cross-check the number of driver-owned items, comparisons, transfers, and fixed WARNINGs along with UVM ERROR/FATAL.

The functional goals are six goals for each IP’s read-back, PENDING, and reset, plus one goal for unmapped responses. Assert control hold during wait in native SVA, and cross-check the three covers for acceptance and reset of both IPs against the number of DB entries and actions. The logs for functional goals and native covers are separate sets.

## 3. Execution and Diagnosis

Prepare Python 3.10 or later, POSIX, Verilator 5.052, C++20, make, and [Fixed-version UVM](../local-uvm/README.md#library-preparation).

```sh
python3 examples/local-uvm-hierarchy/run.py \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2
python3 examples/local-uvm-hierarchy/run.py --profile nightly \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2
python3 -m unittest discover -s examples/local-uvm-hierarchy/tests -v
```

smoke uses 1 seed and iterations=4 for 16 JUnit items; nightly uses 3 seeds and iterations=20 for 20 items. Execute three types of RTL mutations and three types of verification environment diagnostics in both placements.

| Intended errors | Mandatory detection |
| --- | --- |
| Update IP1's CONFIG quickly with SETUP | `UVM_CONFIG` |
| Change IP1's W1C to clear priority | `UVM_PENDING` |
| Misroute accesses destined for IP1 to IP0 | `HIER_READ` |
| Leave child 1's scoreboard unconnected | `HIER_COUNTS` |
| Misplace RAL's submap arrangement | `HIER_MAP` |
| Only the addresses viewed by SVA are corrupted | `HIER_STABILITY` |

Requires expected labels and non-zero exit Normal regressions with `--demo-bug 1` and `--sva-off` are expected to fail overall The output saves placement, seed, source, UVM version, build, all logs, VCD, and native DB

The target uses a single clock, common reset, single master, and synchronous 0/1 operation Reuse for any SoC with different clocks, multiple masters, or interrupt taps requires separate applicability assessment and verification Used together with the description of [Practical testbench design](../../docs/method/uvm-practical-design.md) for higher-level reuse
