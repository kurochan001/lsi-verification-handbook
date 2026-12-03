# Coordinating configuration, data, and ready across multiple UVM agents

[日本語](README.ja.md)

Drive APB configuration, data input, and receiver-ready signals from three active agents along the same clock sequence. The virtual sequence starts each sequence in parallel, aligns observations from the two monitors by edge ID, and determines configuration adoption timing, data, cancellation, and termination.

A tutorial that runs the [Practical UVM design](../../docs/method/uvm-practical-design.md) GAIN example with real RTL, native UVM, a Python reference model, SVA, and functional coverage.

## 1. Target specification

Input x and GAIN are unsigned 8-bit. Use the **GAIN before update** of the input acceptance edge, multiply with sufficient width, and saturate to `min(255, x × GAIN)`. The APB write on the same edge is used for the next input.

| Accepted edge | GAIN before update | Things to do simultaneously | The result of that input | GAIN after update |
| --- | --- | --- | --- | --- |
| k | 3 | x=7, write 5 to GAIN | 21 | 5 |
| k+1 | 5 | x=7 | 35 | 5 |

The datapath is a single-stage ready/valid pipeline. While waiting for output, hold valid and the value, and simultaneously accept the output and the next input. An input or output transfer is accepted on a rising clock edge when `rst_n=1` and the corresponding valid and ready signals are both high. Do not accept on the edge capturing the low-active synchronous reset; clear GAIN and output valid, and cancel the result before output acceptance.

Use existing register RTL for APB settings, and set the lower 8 bits of CONFIG as GAIN. Wait is fixed to 0. The verification of the entire APB specification and all addresses is delegated to [The original APB example](../local-apb/README.md); this example verifies the interaction between settings and the data path.

## 2. Drive, Observe, and Judge

```mermaid
flowchart TD
  accTitle: Mapping between the three agents and edge-level observations
  accDescr: The virtual sequence concurrently starts APB settings, data input, and ready control. The setting and data monitors send edge-by-edge observations, and the collector matches them against expected values after aligning both.
  V["virtual sequence"] --> C["The APB setting agent <br/> also drives reset"]
  V --> I["Data input agent"]
  V --> R["Ready control agent"]
  C --> D["APB register + <br/>GAIN pipeline"]
  I --> D
  R --> D
  D --> CM["Setting monitor <br/> also notifies edges without transfers"]
  D --> DM["Data monitor <br/> observes before and after acceptance and update"]
  CM --> J["Map records of the same edge <br/>"]
  DM --> J
  J --> S["Cross-check with independent expected values <br/> determine hold, cancel, and count"]
  S --> F["Sample native covergroup"]
```

The driver drives only the signals it is responsible for. The configuration agent handles APB and reset, the data agent handles input valid and data, and the ready agent handles output ready. The module side performs initialization at time 0 and clock generation.

Each monitor sends a record for every edge as a new object, regardless of whether a transfer occurred. The collector processes only the next edge ID when both are available, and updates GAIN after determining the expected input values. The monitor callbacks do not apply settings in the order they arrive.

Two sequences, configuration monitor to data monitor and data monitor to configuration monitor, are created with delays of 1 ns and 2 ns before being published. The input sequence and observation edges are the same. Both sequences require a full-cycle comparison with the independent Python model and matching of the normalized observation sequence. Invalid data bus values are not counted as comparison targets.

The trace records ready/valid and data before and after updates, and the expected GAIN on the scoreboard side. The reference model updates expected GAIN on observed APB handshakes. It never copies CONFIG from the DUT.

Verify that the number of accepted transactions equals the number of outputs plus the number of cancellations due to reset plus the number of incomplete transactions, and require that the number of incomplete transactions is zero at the end. Missing observations or comparisons, extra records, and unconnected signals are not passed based solely on normal termination.

## 3. Coverage and SVA

| Measurement | Required set |
| --- | --- |
| GAIN classification | 4 bins: 0, 1, intermediate, 255 |
| Input classification | 3 bins: 0, 1, 2 or more |
| Presence or absence of saturation | 2 bin |
| Concurrence of configuration write and input acceptance | 2 bin |
| GAIN classification × input classification | 12 bin |
| Total native covergroup | 23 bin |
| native SVA cover | Four targets: simultaneous acceptance, output pending, held reset, and cancellation result |

Reach all bins with a known boundary sequence, then add random operations with a seed. For each normal execution, cross-check the native DB bin set, positive counters, source and hierarchy, and the number of SVA actions. Do not pass based on API coverage percentage alone.

SVA assertions check valid and data hold during output pending. Output discard after reset and the timing of GAIN adoption are also checked using a scoreboard and Python model that use edge observations. Pass only accepted inputs to the covergroup; do not supplement normal results from failure or diagnosis cases.

## 4. Verify detection capability with intentional errors

In both monitor orders, perform the following.

| Case | Planned detection |
| --- | --- |
| Apply the new GAIN of simultaneous writes to the current input | `COORD_DATA` |
| Do not saturate; truncate to the lower 8 bits | `COORD_DATA` |
| Do not cancel the output on reset | `COORD_RESET` |
| Leave the data monitor unconnected | `COORD_COUNTS` |
| Miss one edge of the configuration monitor | `COORD_COUNTS` |
| Stop covergroup sampling | `COORD_COVERAGE` |
| Corrupt only SVA observation data | `COORD_STABILITY` |

Require the expected label and non-zero exit code; do not treat timeouts or build failures as detection successes. The first three are RTL mutations; the rest are verification environment diagnostics.

## 5. Run the example

Prepare POSIX, Python 3.10 or later, Verilator 5.052, a C++20 compiler, make, and Accellera UVM 2020-3.2. Perform [UVM setup](../local-uvm/README.md#library-preparation) and execute at the repository root.

```sh
python3 examples/local-uvm-coordination/run.py \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2
python3 examples/local-uvm-coordination/run.py --profile nightly \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2
python3 -m unittest discover -s examples/local-uvm-coordination/tests -v
```

smoke: 1 seed × 2 sequences, 200 random operations per seed, 19 JUnit tests. nightly: 3 seeds × 2 sequences, 2,000 random operations per seed, 25 JUnit tests. Add initialization, boundary, and final drain operations separately. Do not use SV's `randomize()`; replay the saved Python-generated inputs. For constraint-based randomization itself, see [UVM randomization example](../local-uvm-random/README.md).

The expected overall exit code for the normal regression with `--demo-bug 1` and `--sva-off` is 1. `--out` specifies a new directory. Save all inputs, tool/UVM/execution source versions, build, log/VCD/native DB, normalized trace, comparison/cancellation counts, and JUnit.

Verification is limited to the saved synchronous 0/1 behavior, single-clock, one-stage pipeline. This is not an example proving arbitrary callback delays, multi-clock, 4-value X/Z, deep outstanding, physical timing, or full-product UVM reuse.

The smoke and nightly checks upon addition and sensitivity verification are consolidated in [Record from 2026-10-31](../../PROVENANCE.md#verification-workflow-expansion-20261031).
