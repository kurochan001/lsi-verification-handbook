# Verifying FP16, MXFP8, and MXFP4 block dot products, GEMM, and quantization

[日本語](README.ja.md)

This is an example based on the Qiita article [Design specification article](https://qiita.com/sukimaengineer/items/ead428dd5487ae3cd7da) and the author's mxfp4 repository (private). The import source is fixed to `347edbb8e45454e84945a13c1815e08937feff3f`. 28 files of the RTL and plain SV testbenches are imported into [upstream/](upstream/), and the source and original file SHA-256s are saved to [upstream.json](upstream.json). Since the import source is not public, the specification document, diagrams, UVM environment, reproducer, and Makefile were removed on 2026-11-13. The specification can be read in the Qiita article above.

I also implemented FP16/MXFP8 (E4M3) extension based on Appendix B (draft) of the import source. See [Implementation specification, usage, and verification scope](MULTIPRECISION.md). Including comparison with existing MXFP4 circuits, they can be executed in batch using the runners below.

## Target and configuration

In accordance with the Rev.1.3 specification of the source document, it handles a 136-bit block consisting of 32-element E2M1 and E8M0 scales. Convert E2M1 to an integer with twice the value, and compute the sum of 32 products exactly. Between blocks, round to FP32 and accumulate in ascending order. The 4×4 GEMM uses an output-stationary architecture. Row and column buses broadcast to the processing elements, and data does not pass directly between them.

```mermaid
flowchart LR
  A["A row block, B column block"] --> D["E2M1 decode, integer multiply-accumulate"]
  D --> X["Synthesize scale with extended exponent"] --> C["16 PEs that sequentially accumulate to FP32"]
  C --> O["4×4 output register"]
  F["32 FP32 inputs"] --> M["Maximum absolute value and shared scale"] --> Q["Round-to-nearest-even to E2M1"]
  Q --> B["136-bit MXFP4 block"]
```

| Target | Inspections to perform |
| --- | --- |
| Decode, integer multiply-accumulate, and accumulation | All 256 element products, signs, cancellation, NaN, out-of-range, continuous injection, block order |
| Encoder | All 7 midpoints and preceding/following, positive/negative, all zeros, DAZ, NaN/Inf, input positions, random blocks |
| GEMM | 4×4 KBLK=4 and 1, 2×3 KBLK=3, bit-wise match of all matrix elements, output hold before done, reset and restart during processing, done cycle count |
| Advanced features | FIFO and backpressure, near/far adders, gradual underflow, 3/4 scaling |
| FP16/MXFP8 extensions | Exact FP16 multiplication and balanced FP32 addition tree, E4M3 42-bit multiply-accumulate, 3-mode GEMM, conversion, diagnosis, and output stop |

The following runners execute the plain SV version and rational cross-checking. The source UVM environment is not included, and its results are not counted as passing. The FP16/MXFP8 specifications in Appendix B were drafts in the source. This repository adds [Extended RTL](rtl/) and independent model, 3-mode verification, and corrects the draft rounding boundaries, reference model, and control descriptions.

## Notes on MXFP4 numeric conventions

The destination for integer multiply-accumulate conversion is an internal format with a 24-bit mantissa and signed extended exponent. At extreme scales, the FP32 storage range is exceeded; therefore, rounding and range checking are performed after addition with the accumulator, rather than converting to FP32 first and flushing to zero or infinity. The defaults are input DAZ and result FTZ, rounding is RNE, and NaN is `0x7fc00000`. Gradual underflow is verified with a separate switch.

The exact model must also **Round at each accumulation step**. For example, adding in the order of `2^24, 1, -2^24` yields `+0`, whereas summing all strictly and rounding only at the end yields `1`. [reference.py](reference.py) computes each step using Python's rational numbers and generates expected bit patterns using a different method than the upstream SV reference model.

If any input element is NaN or Inf, the encoder sets scale=`0xff` and all elements to 0. Even if all elements become zero after DAZ, it is an all-zero block regardless of sign. Cross-check 3/4 scaling separately from standard Algorithm 1 and do not claim it is unbiased under RNE. Distinguish the OCP format definition from the numerical conventions, layout, and control rules defined for this example.

GEMM `done` rises at the timing of `1 + KBLK + LAT`, but `c_o` is latched at the end of that cycle. Read access is **From the next cycle onward**. The A/B buffers are not reset; the contract is to start after writing to all addresses and not to rewrite during busy.

## Setup and execution

Use a POSIX environment, Python 3.10 or later, Verilator, and a C++ compiler. PATH's Z3 is also required for constrained randomization. The confirmed version in this repository is Verilator 5.052. No additional Python packages are required. Extensions are executed with the same tool.

```sh
python3 examples/local-mxfp4/run.py
python3 examples/local-mxfp4/run.py --profile nightly
python3 examples/local-mxfp4/run.py --stage multiprecision
python3 -m unittest discover -s examples/local-mxfp4/tests -v
```

Smoke tests reduce the number of upstream trial runs and add 64 random sequences for independent rational number cross-checking. The nightly profile uses the large-run settings from the upstream README and checks 1,024 random sequences against rational arithmetic. Fixed full-range and boundary cases for each rational number configuration are always executed. The extended nightly run also checks all 65,536 pairs of E4M3 values and conversions through FP32 for all 65,536 FP16 encodings. For FP16, midpoints and their surrounding values for all 31,743 pairs of adjacent non-negative finite values are verified in both positive and negative directions.

The default `--stage all` runs the original 12 SV simulations and four rational-reference configurations, plus the extended dot-product and encoder checks and three GEMM configurations. lint, detection of incorrect expected values, and requirement mapping verification produce a total of 26 JUnit tests. `--stage core` covers 19 items for the conventional portion, and `--stage multiprecision` covers 8 items for the extension. Include only one common requirement mapping verification per execution. The 21 self-tests are separate from these.

`--seed` is the default 17, `--iterations` is the number of random sequences for rational number cross-checking, and `--jobs` is the number of parallel C++ builds (default 4). `--timeout` is the duration in seconds per execution (default 600), and `--build-timeout` is the duration in seconds per build (default 300). The nightly class-based tests run 5,000 sequences and can take more than 120 seconds on shared CI. The timeout accommodates the full workload. The tool can be specified with `--verilator`, and the new output destination with `--out`. It does not overwrite existing output destinations. This is a separate execution example from the common runner for Icarus.

## Pass criteria and evidence

Upstream tests do not pass based solely on exit code 0. A single positive check count, zero errors, a single PASS display, and the absence of FAIL, ERROR, and TIMEOUT displays are required. The rational-model checks compare every planned result value, its valid cycle, and the completion count. A control run that supplies incorrect expected bits must fail with `BDP_DATA` in the original path and `MP_RESULT` in the extension. Build failures and timeouts are not counted as detection successes.

[requirements.json](requirements.json) maps each of the 15 requirement groups to the passing normal tests that exercise it. In partial execution, only the requirement group included in the selected range is judged, and requirement groups outside the scope are explicitly indicated. This is not the achievement rate of source code coverage or native covergroups. The output saves the source hash, execution plan `manifest.json`, version information, build/execution logs, rational vectors and VCD, `coverage.json`, `summary.json`, and `junit.xml`. `artifacts/` is outside Git management.

## Corrections at ingestion

- Renamed the confusing names of the reference model arguments `x/y` and local variables `X/Y`, resolving the SIMILARNAME warning in the current Verilator.
- Changed the class's 32-element random array to a packed array with the same element layout, avoiding the UNDRIVEN warning for generated temporary arrays in Verilator 5.052. Constraint-based randomization itself is maintained.
- Set mismatches and simulation timeouts to non-zero exit via `$fatal`.
- Made GEMM tests configurable and added KBLK=1, non-power-of-two 3, and rectangular configurations. Align the NaN insertion position and address width with the configuration. Verify that the output is not updated until the cycle after done, and also verify cancellation due to reset during processing and restart while holding the input buffer.
- Fixed the rectangular GEMM A/B buffers where the common write address width was passed directly to the narrower array. Check the range at the full width, then convert to the index width of each array.
- [Runner](run.py) executes the seven lints from the Makefile of the source with the same targets and options.
- Replaced simulator names in the comments of the three testbenches with "Ghost" (7 locations). Nothing else was changed except for comments.

Apply the same license as this repository (`Apache-2.0 WITH LLVM-exception`, [LICENSE](../../LICENSE)) to the imported files. The import source is a private repository with the same author and lacks license attribution, so it is explicitly stated here.

`upstream.json` records the SHA-256 of each source file (`files_sha256`), the SHA-256 of the tracked file here (`local_sha256`), and the reasons for changes in the 13 files where they differ (`local_changes`). Among the reasons for changes, only the replacement of simulator names can be verified in this repository's history. The remaining items correspond to the corrections recorded above. The source was private and the original files were not retained, so the actual diffs are unavailable for comparison. `rtl/quant_encoder.sv` differs from the original hash at the time of import, but no reason is recorded. The self-test verifies the match between the tracked file and `local_sha256`, and the match between the list of differing files and `local_changes` (added in the 2026-11-21 review). The imported commit lacks a LICENSE file, and no new license attribution was added to the import source files.

## Reference

- [OCP MX Specification v1.0](https://www.opencompute.org/documents/ocp-microscaling-formats-mx-v1-0-spec-final-pdf): Internal precision, order, and quantization rules for E2M1, E8M0, and dot products.
- Upstream original commit `347edbb8e45454e84945a13c1815e08937feff3f` (private repository): Source of the circuit and testbench.
