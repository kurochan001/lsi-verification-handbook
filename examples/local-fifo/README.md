# Randomized verification of a FIFO

[日本語](README.ja.md)

An example that verifies a synchronous FIFO using Python and Icarus Verilog. The scoreboard compares data values, order, and occupancy, combining directed tests and random tests for boundary conditions. Executes six configurations with varying depths and data widths.

This is a topic following [IRQ and CDC examples](../local-irq-cdc/README.md). Process execution/pause and log termination criteria reuse [`run.py`](../local-irq-cdc/run.py) from the same example. Obtain and execute this entire repository.

## Distinguish between requirements and accepted operations.

Determine write/read acceptance based on empty/full status before the edge, and compare values, order, and occupancy using a reference queue.

```mermaid
flowchart TD
  accTitle: Distinguish between requirements and accepted operations.
  accDescr: Determine write/read acceptance based on empty/full status before the edge, and compare values, order, and occupancy using a reference queue.
  I["wr_en, rd_en, data"] --> A["Acceptance decision based on empty/full before the edge"]
  A --> D["DUT FIFO"] --> C["Compare rd_valid, rd_data, and count"]
  A --> Q["Independent reference queue"] --> C
```

When the FIFO is full, it rejects a write even if a read occurs in the same cycle. Differs from the ready/valid FIFO example and its acceptance rules.

<a id="1-fifoの仕様"></a>

## 1. FIFO specification

[`sync_fifo.sv`](rtl/sync_fifo.sv) is a single-clock FIFO for explanation. Verify with depths 1, 3, 8 and data widths 8, 16. A depth of 3 is configured so that pointer wrapping does not depend on powers of two.

- An active-low synchronous reset clears the occupancy count, output data, and read-valid signal to 0. Data held in the FIFO is discarded.
- Writes are accepted when the FIFO is not full immediately before the edge and `wr_en=1`.
- Reads are accepted when the FIFO is not empty immediately before the edge and `rd_en=1`. Accepted data is output to `rd_data` after the edge, and `rd_valid=1` is set.
- Simultaneous reads and writes in a state that is neither empty nor full are both accepted, maintaining the occupancy count. Read data is the head data that was held previously.
- Simultaneous requests when empty accept only writes. No bypass that passes input directly to the output.
- Simultaneous requests when full accept only reads. Writes are not accepted even if space becomes available at that edge.
- On cycles with no read, `rd_valid=0` and `rd_data` hold their previous values.

Handling of simultaneous requests is defined by the specification of this example. Since this is not a rule common to all FIFOs, align acceptance conditions and output timing when applying to actual IP. Asynchronous FIFOs, CDC, physical buses, UVM, SVA, and formal verification are not included in the scope of this example.

A separate [Formal verification example](../local-fifo-formal/README.md) uses the same RTL. Record the simulation results, the scope of the control proof, and the depth of the bounded data checks separately.

<a id="2-スコアボードとカバレッジ"></a>

## 2. Scoreboard and coverage

[`fifo_tb.sv`](tb/fifo_tb.sv) uses a reference queue that removes the first entry and shifts up the remainder, independently of the RTL's circular pointer. Provide inputs on the clock falling edge, and compare occupancy, full/empty, `rd_valid`, and output data after the rising-edge NBA update. Also compare that unaccepted writes and reads have not changed the state.

Output `COVER` records only for cycles where all required comparisons passed. Cross-check against the mandatory goals of [`requirements.json`](requirements.json); if any are unmet even when all cases pass, fail the regression.

| Aspect | Mandatory objective |
| --- | --- |
| State × Operation | Under empty, full, and intermediate states: hold, write request, read request, and simultaneous request |
| Data | Read back and compare zero, all-ones, and alternating-bit patterns |
| Reset | Reset during empty and data-hold states; transfer after deasserting reset during hold |
| Repeated transfers | Repeat writes and reads equal to the depth, and compare transfers including pointer wraparound |
| Request suppression | Write requests when full, read requests when empty |

Since depth 1 has no intermediate states, the corresponding 1 requirement and 4 targets are excluded, and the reason is recorded in `coverage.json`. Depth 1 has 7 requirements and 18 targets; depths 3 and 8 have 8 requirements and 22 targets. Judgments are made per configuration, and unmet targets are not covered by the union of the 6 configurations. This target count is an explanatory plan and does not represent coverage of all data values or all operation sequences. It aggregates observation records from procedural checkers, not measurements of the covergroup DB.

## 3. Run locally

Python 3.10 or later in a POSIX environment, `iverilog`, and `vvp` are used. No additional Python packages are required. Run from the repository root.

```sh
python3 -m unittest discover -s examples/local-fifo/tests -v
python3 examples/local-fifo/run.py --depth 3 --width 8
python3 examples/local-fifo/run.py --depth 8 --width 16 --profile nightly --seed 73
```

| Profile | Normal circuit cases | Mutation detection | Requirement and coverage determination | Number of JUnit tests per configuration |
| --- | --- | --- | --- | --- |
| smoke | 1 boundary test + 1 random seed, 200 cycles | 3 tests | 1 test | 6 tests |
| nightly | 1 boundary test + 3 random seeds, 2000 cycles each | 3 tests | 1 test | 8 items |

Each random case also includes an initial reset and a process to read out the held data at the end. The cycle counts in the table represent the length of the randomly generated portion. `nightly` uses the specified seed value and the next two values. `--cycles 500` can also specify the length of the random portion.

An example of normal output is as follows.

```text
PASS     d3-w8-boundaries: 85 checked cycles
PASS     d3-w8-random-seed17: 205 checked cycles
DETECTED d3-w8-detect-mutation1: expected mutation detected by FIFO_DATA_ORDER
DETECTED d3-w8-detect-mutation2: expected mutation detected by FIFO_COUNT
DETECTED d3-w8-detect-mutation3: expected mutation detected by FIFO_RESET
Coverage: 22/22 required goals
Regression: PASS
```

The output destination defaults to `artifacts/fifo-local-timestamp/`. When specified with `--out`, a new directory is selected. Existing results are not overwritten.

## 4. Items to verify with random verification

In the random portion, generate write/read requests, data, and resets during operation. Mix boundary patterns and random values in the data, and compare including the behavior that write requests are rejected when full and read requests do not enable output when empty. Data discarded by the reset is also discarded by the reference queue according to the same specification.

Save the seed and all generated input sequences to the manifest and `vectors.txt`. If the tool or generator version changes, do not assume that the same input sequence can be reproduced using only the seed. Ensure mandatory conditions are verified with fixed boundary tests, and expand the combinations of values, order, and resets in random tests.

## 5. Detection of Intentional Faults

In addition to the normal circuit, apply the following three types of mutations to the same boundary test.

| Mutation | Intended fault | Required failure label |
| --- | --- | --- |
| 1 | Invert the least significant bit of read data | `FIFO_DATA_ORDER` |
| 2 | Accepts writes even when full | `FIFO_COUNT` |
| 3 | Ignore resets during data hold | `FIFO_RESET` |

If detection by the intended checker is confirmed, mark the mutation detection item as passed. Compilation failure, timeout, a different failure label, or missing completion records do not count as detection success. Coverage obtained from mutations is not added to the achievement of normal functionality.

Run the following to inject a defect into the normal circuit and confirm that the regression fails.

```sh
python3 examples/local-fifo/run.py --demo-bug 1
```

This command exits with a non-zero status. The same can be confirmed with `--demo-bug 2` and `--demo-bug 3`. Failures of the normal circuit and successes of the intended mutation detection are recorded separately.

## 6. Run 6. 6 configurations

Run one configuration each with `--depth` and `--width` for the 6 configurations of depth 1/3/8 × width 8/16. Use case names and class names that include the configuration to avoid mixing up results. Select nightly with `--profile nightly`, seed with `--seed`, and failure demos with `--demo-bug 1`, etc. JUnit is for result display; pass/fail of regression testing is reflected in the exit code.

<a id="7-保存する証跡と確認範囲"></a>

## 7. Evidence to Save and Scope of Verification

Save the `manifest.json` containing the input hash, configuration, seed, and all input sequences, the tool version, build results, per-case logs, VCD waveforms, judgments, requirement snapshots, `coverage.json`, `summary.json`, and `junit.xml` to the output destination (default is `artifacts/fifo-local-timestamp/`).

On timeout or SIGTERM/SIGINT, stop the running process group. An interrupted run retains its partial evidence. The final JUnit report and summary may be incomplete. Container and package tags alone do not ensure strict version pinning, so the actual tool version is also recorded.

On 2026-10-26, smoke and nightly tests for all 6 configurations were executed on macOS with Python 3.14.7 and the development version of Icarus Verilog 14.0. For each configuration, the mandatory 18/22 targets and detection of three types of mutations were confirmed, and the runner's 10 tests also passed. This does not demonstrate results for application to the product FIFO, performance/timing/physical verification, or generalization to all parameters.

On the same day, smoke tests for all 6 FIFO configurations and the runner's 10 tests also succeeded in the Debian environment with Python 3.11.2 and Icarus Verilog 11.0. Cross-checked the detection of 18/18 targets at depth 1, 22/22 targets at depths 3 and 8, and three types of mutations from each component's `summary.json`. The verification of all 2000 cycles × 3 seeds for nightly was performed on macOS as described above.

Refer to [Configurations of the first 11 examples](../../README.md#初期の11例の構成) for the configurations of all 11 examples.

## Expansion to ready/valid communication

[Random verification example for ready/valid communication](../local-stream/README.md) checks acceptance when valid and ready are asserted together, data stability while the receiver waits, and replacement of an item on simultaneous send and receive when the buffer is full. This FIFO example differs from the specification that does not accept writes even during simultaneous reads when full. Determine the meaning of ports and acceptance conditions in accordance with the specification of the target circuit.
