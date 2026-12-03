# Evaluating C, cocotb, and differential test results

[日本語](README.ja.md)

This is the shared runner for [C driver](../local-c-driver/README.md), [cocotb](../local-cocotb/README.md), and [Simulator differences](../local-differential/README.md). Refer to each example's README for required tools.

## Raw execution results and aggregated judgment

Aggregate by cross-checking C, cocotb, and differential verification execution results against conditions such as termination, count, request, and waveform.

```mermaid
flowchart TD
  accTitle: Raw execution results and aggregated judgment
  accDescr: Aggregate by cross-checking C, cocotb, and differential verification execution results against conditions such as termination, count, request, and waveform.
  P["Input and build plans per example"] --> R["Execute C, cocotb, and differential"] --> C["Cross-check termination, RESULT, and COUNT"]
  C --> G["Judge coverage of normal runs by configuration"] --> E["Aggregated JUnit and summary"]
  R --> D["Raw JUnit, VCD/FST, and comparison trace"]
```

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Normal | Exit code 0, single completion record, and COUNT match | All mandatory targets by configuration |
| Negative test | Expected failure label and a nonzero exit status | Categorized by injection target |
| JUnit | Distinguish between aggregated pass/fail determination and raw results | Do not double-count the same test |

## Common options

Run `run.py` from the repository root for each example. Specify the search volume with `--profile smoke|nightly`, `--seed` (default 17), and `--iterations`. nightly uses seed, seed+1, and seed+2. Do not skip fixed tests and scheduled negative tests.

`--timeout` sets a default 120-second limit for version acquisition and each execution command (per backend in the differential example), and `--build-timeout` sets a 180-second limit for native builds. Select the executable with `--iverilog`, `--vvp`, `--verilator`, and `--cc`. For cocotb with Icarus, specify a pair named `iverilog`/`vvp` in the same directory. Do not switch to another tool on PATH when the specified file is missing.

`--out` must name a new directory. The runner uses tools and packages already installed. Missing dependencies, build failures and timeouts fail the run.

## Pass and evidence

Normal cases require exit code 0, a single `RESULT PASS checks=N`, the expected count, and a match of all COUNTs without duplicates. Expected negative tests require the expected single CHECK_FAIL label and a non-zero exit code. Do not treat other crashes or unexpected assertions as success.

Normal run coverage is aggregated only from passed normal cases, and requires all mandatory targets for each configuration. Observations from diagnostics or mutation tests cannot cover gaps in normal-run coverage. Because the injection targets for negative tests differ across examples (RTL, C code, expected values, backend configurations, etc.), do not aggregate the counts into a single RTL mutation detection rate.

Save the SHA-256 hashes of the source, requirement, and runner; all cases and expected values; configuration and seed `manifest.json`; version acquisition log and `tools.json`; build/execution logs; per-case `result.json`; `coverage.json`; `summary.json`; and `junit.xml`. Retain example-specific VCD/FST files, C compilation records, JUnit output by cocotb, and comparison traces in subdirectories.

The parent JUnit report counts test cases and per-configuration coverage verdicts. Count each test once. Its cocotb JUnit entry and its runs on two backends provide additional evidence for that test.

```sh
python3 -m unittest discover -s examples/local-host-common/tests -v
```

These are 14 tests to confirm that failures, undetected mutations, errors, insufficient coverage, and empty plans, in addition to determination failures, missing counts, irrelevant crashes, schedule violations, timeouts, absent compilers, and output destination protection, are reflected as overall failures in the JUnit. Treat this separately from the verification of the actual RTL for each example.
