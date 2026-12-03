# Four advanced RAM exercises

[日本語](README.ja.md)

This material proceeds from [RAM port comparison](../local-ram-ports/README.md) and [Asynchronous image pipeline](../local-video-async/README.md).

- [Partial write of ECC-equipped RAM](../local-ecc-rmw/README.md): Reflects specified bytes into the corrected old word and recalculates ECC.
- [Double buffering for images](../local-video-double-buffer/README.md): Runs drawing and display on separate clocks, transferring ownership at frame boundaries.
- [Asynchronous FIFO with synchronous RAM](../local-sync-ram-fifo/README.md): Verifies valid/ready data retention, including read wait and prefetch.
- [Unaligned access and endianness conversion](../local-unaligned-memory/README.md): Verifies transfers crossing word boundaries, byte enables, and errors occurring mid-split.

Running the following single command at the repository root allows regressing all four examples together.

```sh
python3 tools/run_regression.py --example local-ecc-rmw --example local-video-double-buffer --example local-sync-ram-fifo --example local-unaligned-memory --profile nightly --jobs 2 --out artifacts/memory-integration-nightly
```

Each example has SystemVerilog RTL and a self-checking testbench, and runs with Python 3, Icarus Verilog, and vvp. No additional Python packages are required. See [Regression procedure](../../tools/REGRESSION.md) for preparation of the overall runner and how to read the results.

## Common checks and evidence

[sim.py](sim.py) reuses [Existing evidence aids](../local-exploration-common/evidence.py) and [Process checks](../local-irq-cdc/run.py). The circuits and expected values for each example are not shared; they are placed in their respective lessons.

Normal tests require exit code 0, a single `RESULT PASS checks=N`, and a single `COUNT steps=N` matching the planned count. Mandatory targets are aggregated only from successful normal tests. Intentional misimplementations require a specified `CHECK_FAIL` and non-zero exit, or a mismatch in independent pixel and timing comparisons against the completed image log. Build failures, unrelated abnormal terminations, timeouts, and missing or corrupted image logs do not constitute detection success.

Each example can use `--profile smoke|nightly`, `--seed`, `--timeout`, `--iverilog`, `--vvp`, `--waves`, and `--out`. nightly runs seed, seed+1, and seed+2. The ECC and unaligned-access cases also increase the number of random operations. The FIFO case increases the number of transfers. Three seeds vary the image content and the gaps between valid input pixels. Reproducible with the same version, configuration, and seed.

Saves `manifest.json`, the tool version acquisition log, build log, per-case input and execution logs, `result.json`, `coverage.json`, `summary.json`, and `junit.xml` to the output destination. When `--waves` is specified, `trace.vcd` is saved for each case. Keeps images in PPM and CSV formats, and FIFO occupancy in CSV format. `--out` specifies a new directory and does not overwrite existing results. Records hashes of the input, RTL, reference model, requirements, and shared utilities, and rejects source changes during execution.

The total JUnit results for the four examples are 54 smoke tests and 84 nightly tests. This includes 16 types of intentional misimplementations, mandatory targets per configuration, and tool and source verifications. This is a count distinct from the circuit's operands or pixel counts.

The self-tests for the four teaching materials and shared auxiliaries total 23. In addition to known values, also verify rejection of X, incorrect expected values, image modifications, corrupted logs, missing waveforms, and unrelated abnormal terminations. See [Run record](../../PROVENANCE.md#memory-integration-four) for the revision tested, the results and the scope still unverified.
