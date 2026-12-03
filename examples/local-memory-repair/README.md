# Memory repair with spare rows and columns, fuses, and post-repair retest

[日本語](README.ja.md)

[MBIST example](../local-mbist/README.md) covers up to finding memory faults with a March test. This material continues from there. Determine whether spare rows and columns can cover the faults found. Write the assignments to fuses, reload them after restart to remap the addresses, and verify that the repaired memory passes a retest.

The expected mapping does not replicate the RTL procedure. Python tries all row and column selections to determine only whether repair is possible, and the mapping output by the RTL is judged by whether the fuse contents cover all faults. Exact match of the mapping itself is not required.

The perspective for the entire field is in [Memory verification procedure](../../docs/method/memory-verification.md), and the division of fault models and detection rates is in [DFT verification procedure](../../docs/method/dft-verification.md).

## Flow from test to retest

```mermaid
flowchart TD
  accTitle: Memory test, repair allocation, fuses, and retest after reboot
  accDescr: If the fuses are unprogrammed, march-test all cells in the physical array including spares, and record the fault locations. If there are no faults in the main array, the test ends with a pass. If there are faults, check whether all faults can be covered by fault-free spare rows and columns. If they cannot be covered, report as unrepairable and do not program the fuses. If they can be covered, program the allocation to the fuses only once. After reset, read the fuses, remap accesses to faulty rows and columns to spares, and retest the logical array.
  A["Reset: Read fuses"] --> B{"Lock fuses"}
  B -->|Unwritten| C["Test every cell in the physical array<br/>Include spare rows and columns"]
  C --> D{"Whether the main array has faults"}
  D -->|No| P["PASS"]
  D -->|Yes| E{"Can fault-free spares<br/>cover all faults?"}
  E -->|Cannot be covered| U["UNREPAIRABLE<br/>Do not program the fuses"]
  E -->|Coverable| F["Write allocation to fuse<br/>REPAIRED: Reset required"]
  F --> A
  B -->|Written| G["Test the logic array via swapping"]
  G --> H{"Fault read?"}
  H -->|Do not read| P
  H -->|Read| X["FAILED<br/>Do not perform a second repair"]
```

| Points to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Verdict | Repair repairable faults and report unrepairable faults as unrepairable | `status` and exhaustive determination |
| Assignment | The rows and columns indicated by fuses cover all faults in the main body, and no faulty spares are used | Fuse contents and fault locations held by the testbench |
| Fuses | Write only once. Written bits are not cleared. Do not write when not repairing. | `fuse_prog` times, `fuse_q` transitions |
| Reboot | Read the fuse after reset and enable remapping | `repair_active`, physical cells accessed during retest |
| Retest | Passes after repair. Failures occur due to newly added faults, and no rewrite is performed. | Number of `status` and `fuse_prog` |

## Specifications of the target circuit

### Memory and spares

The memory is an array of 1-bit cells arranged in rows and columns, where addresses are pairs of row and column. The main body consists of `ROWS` × `COLS`, with `SR` spare rows and `SC` spare columns on the outside. The physical array is (`ROWS`+`SR`) × (`COLS`+`SC`).

| Configuration | Main body | Spare rows and columns | Physical array |
| --- | --- | --- | --- |
| `s1x1` | 4×4 | 1:1 | 5×5 |
| `s2x2` | 8×8 | 2:2 | 10×10 |

[Testbench](tb/repair_tb.sv) contains the physical array and its faults. The [`mem_repair.sv`](rtl/mem_repair.sv) module reads and writes one cell at a time by specifying physical rows and columns (`req_valid`, `req_ready`, `req_write`, `req_row`, `req_col`, `req_data`, `read_data`). While `req_ready` is 0, the request does not change.

### Tests

The test is March C−. Write 0 to all cells, then read 0 and write 1, and read 1 and write 0, once each in ascending address order and once each in descending address order, and finally read 0 from all cells. The number of operations is 10 times the number of cells.

- When fuses are unprogrammed, test **All cells in the physical array including spares** (250 operations with `s1x1`, 1,000 operations with `s2x2`). Record the physical cells where faults are read in the fault bitmap.
- When fuses are programmed, test **Logical array** (same size as the main array) through remapping (160 operations, 640 operations).

### Repair determination and allocation

From the fault bitmap, determine in the following order.

1. **Available spares**: If a spare row has a fault anywhere in its physical row, it is not used. The same applies to spare columns. A fault in a cell where a spare row and a spare column intersect disables both that row and that column.
2. **No faults in the main array**: `PASS`. Even if there are faults only in the spares, repair is not needed.
3. **must-repair**: If the number of faults in one main row exceeds the number of available spare columns, that row can only be repaired with a spare row. If there are more such rows than available spare rows, it is `UNREPAIRABLE`.
4. **Allocation search**: Enumerate the row bitmasks starting at 0 to try every set of main-array rows that the spare rows could replace. Select a candidate set of rows if it includes every must-repair row, fits within the available spare rows, and leaves no more faulty columns than there are spare columns. If no mask applies, it is `UNREPAIRABLE`.

Once the row pair is determined, the required columns are uniquely determined. Because it tries every row subset, this allocation method is **Completeness**. Faults that can be repaired by exhaustive search are always repairable. The number of masks to try is 2 to the power of `ROWS` (256 with `s2x2`), so it is not suitable for arrays with a large number of rows. This material focuses on the correctness of the determination rather than the speed of allocation or the circuit size.

### Fuses

[`fuse_bank.sv`](rtl/fuse_bank.sv) is an action model of memory that can be written only once. In the cycle where `prog` is 1, write the bit that is 1 in `d`. The written bit does not return to 0. There is no functional reset, and `blank` is used only by the testbench to represent an "unwritten element."

| Bit | Description |
| --- | --- |
| 0 | Lock. Indicates that a repair has been written. |
| `$clog2(ROWS)`+1 bits per spare row | The low bit is the enable. The remaining bits identify the main-array row to replace. |
| `$clog2(COLS)`+1 bits per spare column | The low bit is the enable. The remaining bits identify the main-array column to replace. |

`s1x1` is 7 bits, `s2x2` is 17 bits. Writing to the fuse occurs only once when a repair is determined to be possible. Do not program the fuses for `PASS` or `UNREPAIRABLE`.

### Restart and remapping

The circuit reads the fuse in the cycle immediately after reset and sets `ready` to 1. **Fuse reading occurs only at this time**. After writing the fuse, `start` is not accepted until reset. The circuit reads back a newly written fuse assignment before using it.

If the lock bit is 1, `repair_active` becomes 1 and access is remapped. If a logic row matches an entry of a valid row, the physical row is the corresponding spare row. The same applies to columns. Cells where both row and column match are cells where a spare row and a spare column intersect.

### Result

| `status` | Name | Meaning |
| --- | --- | --- |
| 0 | `PASS` | Did not read the fault (no fault in the main array when unwritten). |
| 1 | `REPAIRED` | Wrote the mapping to the fuse. Reset is required. |
| 2 | `UNREPAIRABLE` | Available spares cannot cover all faults. |
| 3 | `FAILED` | Read a fault in the post-repair test. Do not perform a second repair. |

## Separate functional verification from manufacturing fault inspection

This material verifies **Function of the repair logic**. Check repair allocation, programming and reading back the fuses, and address remapping against the specification.

**How many manufacturing faults the March test can detect** is a different question. The faults injected in this material are only stuck-at faults (cells fixed to 0 or 1), and March C- always detects them. Detection of transition faults, coupling faults, and address aliasing is handled by [MBIST example](../local-mbist/README.md). Do not interpret this course's pass/fail as the detection rate for the fault model.

## Expected results and pass criteria

[`model.py`](model.py) tries all combinations of the main body's row and column sets within the available number of spares. If there is at least one combination where all faults fall into a row or column, it is "repairable". Do not use the RTL must-repair rules or mask counting. The self-test also compares the result with an alternative method (select rows, then count the remaining columns) on 800 random fault patterns.

The testbench judges the RTL assignment as follows:

| Check label | Description |
| --- | --- |
| `REPAIR_VERDICT` | Do not assign `REPAIRED` to repairable faults. Do not assign `PASS` to the main body without faults. |
| `REPAIR_UNREPAIRABLE` | Do not make unreparable faults `UNREPAIRABLE` |
| `REPAIR_FUSE` | The number of writes differs, there is no lock, the same row was assigned to two spares, the written bits were erased, or writes were performed without repairing |
| `REPAIR_SPARE` | A spare with a fault was used |
| `REPAIR_COVER` | There is a core fault that does not fall into any row or column indicated by the fuses |
| `REPAIR_REBOOT` | After writing the fuses, `start` was accepted without reset |
| `REPAIR_LOAD` | The `repair_active` after reset does not match the fuses |
| `REPAIR_REMAP` | The retest accessed cells in the repaired core's row or column |
| `REPAIR_RETEST` | The retest results differ |
| `REPAIR_COUNT` | The number of operations is not 10 times the number of cells |
| `REPAIR_X` | X is present in the output Read an X cell |
| `REPAIR_RANGE`, `REPAIR_START`, `REPAIR_READY`, `REPAIR_DONE`, `REPAIR_RESET`, `REPAIR_TIMEOUT` | Out-of-range addresses, start/ready/done/reset states, and timeout |

The memory cells are reset to X for each test Since March tests write to all cells first, a correct circuit does not read X If the swap differs between write and read, it reads an unwritten spare cell and is found as X

Passing retests is verified not only by MBIST results but also by accessed physical cells. If there is at least one access to a repaired row or column, the result is `REPAIR_REMAP` even if it passes.

"Faults added later" are placed by the testbench. Read the fuses and force the first cell whose row and column are both unrepaired to 1. Locations are selected to match RTL assignments, so expectations do not depend on assignments.

## Fixed patterns and goals

The fixed scenario consists of 13 patterns. Since it is created from `SR` and `SC`, it has the same meaning in both configurations.

| Name | Fault | Expectation |
| --- | --- | --- |
| `clean` | None | `PASS` |
| `single` | One item at (1, 2) | Repair (positions that cannot be covered if rows and columns are swapped) |
| `must-row` | `SC`+1 items per row With wait | Repair (requires a spare row) |
| `shared-columns` | `SR`+1 rows fail in the same `SC` column | Repair (fix by column. Rows are insufficient) |
| `row-and-column` | `SC`+1 in one row and `SR` in another column | Repair (both row and column) |
| `diagonal` | `SR`+`SC`+1 diagonally | Unrepairable |
| `must-overflow` | `SR`+1 rows, each with `SC`+1 | Unrepairable (too many must-repair rows) |
| `bad-spare-row` | Fault in a spare row. `SR` rows, each with `SC`+1 | Unrepairable (one spare row short) |
| `bad-spare-row-column` | Fault in a spare row. One in the main array | Repair |
| `bad-spare-column` | Fault in a spare column. One in the main array | Repair |
| `spares-only` | Faults only in spare rows and columns | `PASS` |
| Subsequent fault | After repairing one, another one | After repair, retest is `FAILED` |
| Mid-process reset | Reset after 3 operations and retry. With wait | Repair |

Random stimuli vary the number of faults (0 to spare count + 3), location (clustered in one row, clustered in one column, scattered, including spares), fixed values, waits, mid-test resets, and faults introduced later.

[Requirements catalog](requirements.json) lists 6 requirements and 19 targets. Both configurations reach 19 targets with fixed scenarios alone. Targets are counted only from passed normal cases.

In self-test, all 697 patterns with 3 or fewer faults in the `s1x1` body are executed. In 601 cases, the result was `PASS` or a successful repair. The remaining 96 cases, with three faults and no pair sharing a row or column, were unrepairable. The RTL verdicts matched exhaustive search.

## Detected misimplementations

| ID | Fault | Check label | Patterns found |
| --- | --- | --- | --- |
| 1 | The mutant changes the must-repair test to “greater than or equal to,” requiring a spare row even when the available spare columns would cover its faults exactly. | `REPAIR_VERDICT` | `shared-columns` |
| 2 | Returns `REPAIRED` without reporting unrepairable status and without writing anything | `REPAIR_UNREPAIRABLE` | `diagonal` |
| 3 | Applies column swapping only to reads, not to writes | `REPAIR_REMAP` | Retesting `single` |
| 4 | Swaps rows and columns when writing to fuses | `REPAIR_COVER` | `single` |
| 5 | Does not read fuses after reset | `REPAIR_LOAD` | Restarting `single` |
| 6 | Does not detect spare faults | `REPAIR_UNREPAIRABLE` | `bad-spare-row` |

For `single` in configuration `s1x1`, mutation 1 chooses a different repair allocation from the original circuit, using a spare row in place of a column. The allocation covers every fault, so it passes. This shows that the judgment is based on validity rather than assignment matching. Mutation 1 fails when it reports a repairable fault as unrepairable.

`REPAIR_SPARE`, `REPAIR_FUSE`, `REPAIR_REBOOT`, `REPAIR_COUNT`, and `REPAIR_RETEST` do not work with the six types above. The self-test verifies that each works by rewriting the RTL and vectors.

## Run the example

It runs only with Icarus Verilog. Run from the repository root.

```sh
python3 examples/local-memory-repair/run.py --out artifacts/memory-repair
python3 examples/local-memory-repair/run.py --profile nightly --out artifacts/memory-repair-nightly
python3 -m unittest discover -s examples/local-memory-repair/tests -v
```

Use [Shared procedure](../local-common/README.md). The configurations are `s1x1` and `s2x2`. Alongside the 13 fixed patterns, smoke runs 16 random patterns with one seed and nightly runs 80 patterns for each of three seeds. `--demo-bug 1..6` injects mutations into normal verification. JUnit reports 18 smoke cases and 22 nightly cases. There are 12 self-tests.

## Evidence

The output directory retains the same items as the common procedure.

- `manifest.json`: SHA-256 hashes for all case vectors, configurations, seeds, RTL, testbenches, `model.py`, and requirement catalogs.
- Per-case `vectors.txt`, `simulation.log`, `wave.vcd`, and `result.json`. A vector row includes the fault mask, stuck value, faults introduced later, wait, mid-run reset, expected verdict, expected retest outcome, and must-repair category.
- `coverage.json`: 19 targets per configuration and the cases that achieved them.
- `summary.json` and `junit.xml`: planned and completed counts, normal passes, mutation detections, and judgments per configuration.

The completed count covers six categories (`steps`, `clean`, `repaired`, `unrepairable`, `retests`, `late_faults`); the testbench counts values starting from `status`, which are cross-checked against Python's planned counts.

## Scope and exclusions

On 2026-11-20, with Python 3.14 on macOS arm64 and the Icarus Verilog 14.0 development version, 2 configurations of smoke/nightly, 19 targets, detection of 6 types of mutations, and 12 self-tests succeeded. The 2 RTL files can be read with Verilator 5.052 `--lint-only -Wall` with 0 warnings (3 parameter configurations) and with YoWASP version Yosys 0.70 `synth` without latches. This example has not been run on Linux or with kirimasim.

The following items are outside the scope of this exercise.

- **Actual memory**: Does not handle SRAM macros, word-unit configuration, column multiplexing, or spare physical placement. Cells are 1 bit, and rows and columns are mapped directly to addresses.
- **Actual fuses**: Does not handle electrical writing of eFuses or anti-fuses, write verification and retries, read sense circuits, or power loss during writing. The behavioral fuse model allows bits to change only from 0 to 1. It reads and programs all bits in parallel.
- **Operational scope of repair**: This example does not cover testing at every power-up and storing the allocations in volatile registers (soft repair), repair in multiple passes, or additional repairs after shipment. Repair is performed once; faults occurring after repair are treated only as failures.
- **General solution for allocation**: Exhaustive enumeration of row subsets is practical for an array of this size. Does not cover allocation methods such as branch-and-bound or greedy algorithms used for large arrays, nor the evaluation of missed allocations. The number of spares used is not guaranteed to be minimal.
- **Fault model and detection rate**: Only stuck-at faults are injected. This example does not cover the fault detection capability of March tests, at-speed testing, or temperature and voltage conditions.
- The example does not cover **Coexistence with ECC, yield analysis, test time, and connection to test equipment**.
- **Array size**: The testbench vectors assume a physical array of at most 128 cells. Counting takes 2 to the `ROWS` power cycles.

## Primary sources

- [Microchip AN1229](https://ww1.microchip.com/downloads/en/AppNotes/01229B.pdf): Notation and procedure for March tests (March C−). The source is the same as for [MBIST example](../local-mbist/README.md).
- S.-Y. Kuo and W. K. Fuchs, "Efficient Spare Allocation for Reconfigurable Arrays," IEEE Design & Test of Computers, vol. 4, no. 1, 1987: formulation of the spare-row and spare-column allocation problem and the must-repair principle. The paper's prose and figures are not reproduced here. This example uses its own allocator. For a small array, it enumerates every candidate subset of rows.
- A. J. van de Goor, *Testing Semiconductor Memories: Theory and Practice*, on the classification of memory fault models. Since it is a book, the content is not quoted.
