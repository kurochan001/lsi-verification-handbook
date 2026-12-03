# NVDLA computation traces and memory comparison environment

[日本語](README.ja.md)

An example of reading a deep learning inference accelerator by separating it into input data, weights, register operations, interrupt waits, and output memory comparisons. Tracks both the numerical format of computation results and the control for transferring data to complete processing. See also [Comparison of public DV environments](../../docs/method/open-source-dv-environments.md).

## Referenced version and generation

Reads [nvdla/hw / `8e06b1b9d85aab65b40d43d08eec5ea4681ff715`](https://github.com/nvdla/hw/tree/8e06b1b9d85aab65b40d43d08eec5ea4681ff715)'s `nvdlav1`. [README](https://github.com/nvdla/hw/blob/8e06b1b9d85aab65b40d43d08eec5ea4681ff715/README.md) describes this branch as a fixed-configuration NVDLA 1.0. Does not mix configurable RTL of other generations or the v2 UVM procedure into the installation procedure for this version.

## Suggested reading order

| Order | Source | What it checks |
| --- | --- | --- |
| 1 | [conv_8x8_fc_int16/input.txn](https://github.com/nvdla/hw/blob/8e06b1b9d85aab65b40d43d08eec5ea4681ff715/verif/traces/traceplayer/conv_8x8_fc_int16/input.txn) | Input and weight loads, register write/read, interrupt waits, output dumps, and expected files |
| 2 | [input_txn_to_verilator.pl](https://github.com/nvdla/hw/blob/8e06b1b9d85aab65b40d43d08eec5ea4681ff715/verif/verilator/input_txn_to_verilator.pl) | Conversion from text operations to binary traces and handling of data files |
| 3 | [verif/verilator/nvdla.cpp](https://github.com/nvdla/hw/blob/8e06b1b9d85aab65b40d43d08eec5ea4681ff715/verif/verilator/nvdla.cpp) | CSB configuration and read-back comparison, AXI memory response, trace execution, and output byte comparison |
| 4 | [verif/verilator/Makefile](https://github.com/nvdla/hw/blob/8e06b1b9d85aab65b40d43d08eec5ea4681ff715/verif/verilator/Makefile), [cmod/](https://github.com/nvdla/hw/tree/8e06b1b9d85aab65b40d43d08eec5ea4681ff715/cmod) | Verilator build conditions, RTL artifacts, and the responsibilities of the separately existing C model |

The Verilator C++ harness is responsible for bus response, trace replay, and result comparison. Do not equate the C model that computes operations independently with the C++ harness simply because it is written in C++. Since the published trace uses an expected output file, its generation source, numerical format, rounding, saturation, and placement basis are also tracked.

```mermaid
flowchart TD
  accTitle: NVDLA trace replay and output memory comparison
  accDescr: The C++ harness replays the operations in input.txn and performs CSB configuration and interrupt waiting. Load inputs and weights into the AXI response model's memory, and compare the output region updated by the RTL with the expected file.
  T["Operation sequence of input.txn"] --> H["C++ harness<br/>TraceLoader and CSBMaster"]
  H -- "Configuration and readback" --> D["NVDLA RTL"]
  D -- "Interrupts" --> H
  H -- "load_mem and dump_mem" --> M["Memory of the AXI response model"]
  I["Input and weight files"] --> M
  D <-->|&quot,AXI request and response&quot,| M
  M -- "Byte of the output region" --> C["Output comparison"]
  E["Expected output files"] --> C
```

The figure is configured for reading the fixed version. The operation C model is not included in this comparison path. The unit test for the I/O fix described below supplies replacement bus responses. It does not run the complete RTL design shown in the diagram.

## Reading exercise

Select `conv_8x8_fc_int16` and set it as the next verification item.

| Item | Stimulus and observation | Organize as pass conditions |
| --- | --- | --- |
| Input preparation | Input and weight files and transfer destination | Element type, byte count, address, layout, and stride match the operation settings |
| Settings | CSB write/read and mask | Distinguish between comparison target bits and reserved bits, and verify that the read-back values match |
| Complete | `wait` and interrupt status and clear | Verify completion of the target process and the state after clear within a time limit |
| Operation result | `dump_mem` and expected file | The values and ranges of the target region match, and the input and weight regions are not corrupted. |

`nvdla.cpp` returns output mismatch and CSB read mismatch as separate exit codes. On the other hand, when paying attention to the interrupt-waiting loop and adopting it for regression, prepare handling for the outer time limit, forced termination, and incomplete status. It serves as practice to individually verify that "the trace has been read", "the results match", and "it completed within the time limit".

<a id="出力ファイル処理の不具合と修正例"></a>

## Defects and correction examples in output file processing

The fixed version of `TraceLoader::axievent()` determines the return value of `creat()` using `if (!fd)`. It skips comparison with a valid file descriptor 0, while overlooking negative values indicating failure. Furthermore, it does not inspect the return values of `write()` and `close()`, and does not reflect the failure to save the output file in the pass/fail result. In a child process that closed standard input, I reproduced the issue where `test_passed` becomes 1 even when the data differs from the expected value, without performing a comparison.

Next is **Fix diff for this fixed version**. Keep the original version, place `nvdla-dump-io.patch`, which is another copy of `nvdla.cpp` with the diff saved, in the same directory, and apply it with `patch -p0 < nvdla-dump-io.patch`. Keep the original copyright notice and LICENSE. Fail on file creation, 1-byte write, and close failures, and perform data comparison even with file descriptor 0. The change has neither been submitted nor incorporated upstream.

```diff
--- nvdla.cpp
+++ nvdla.cpp
@@ -610 +610,2 @@
-			if (!fd) {
+			if (fd < 0) {
+				_test_passed = 0;
@@ -616 +617,6 @@
-				write(fd, &da, 1);
+				if (write(fd, &da, 1) != 1) {
+					fprintf(stderr, "AXI: FAIL: could not write one output byte\n");
+					matched = 0;
+					_test_passed = 0;
+					break;
+				}
@@ -626 +632,5 @@
-			close(fd);
+			if (close(fd) < 0) {
+				perror("close(dumpmem)");
+				matched = 0;
+				_test_passed = 0;
+			}
```

Extracted methods from the original and fixed versions, and confirmed 8 conditions in a C++ unit test environment that substitutes bus responses: normal, data mismatch, normal/mismatch with file descriptor 0, creation failure, write failure, 0-byte write, and close failure. In the descriptor 0 case, the actual file is used, and I/O failures are injected via return values. The original version differed from the expected judgment and comparison counts across 6 conditions, while the fixed version succeeded in all 8 conditions. The check exercises file I/O and selected comparison branches. Its scope excludes NVDLA RTL, arithmetic, and the full set of traces. See also [Review records](../../PROVENANCE.md#noncpu-review-20261103).

## Tools, licenses, and verification scope

This version's Verilator path uses a C++ compiler, Perl, make, and generated RTL adapted to the configuration. The Makefile has fixed assumptions for `nv_full` and output destinations, so it is not guaranteed to apply directly to the current tool. Dependencies of the path using the C model are also verified separately.

What was verified this time includes the fixed source, trace, comparison/exit path, and the 8 C++ unit test conditions for the aforementioned I/O fix. Construction of the RTL/arithmetic C model, inference, full DV, and convergence of functional coverage have not been executed. Retain the conditions of [NVIDIA Open NVDLA License and Agreement v1.0](https://github.com/nvdla/hw/blob/8e06b1b9d85aab65b40d43d08eec5ea4681ff715/LICENSE) and individual files; do not replace them with this repository's license. The complete upstream source tree is not vendored in this repository, and the example is not counted in the integrated nightly suite.

For local execution, refer to [AI accelerator circuits](../README.md#ai-accelerator-circuits) and [C++ reference model](../local-cpp-reference/README.md).
