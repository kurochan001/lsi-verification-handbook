# Measuring functional coverage with Verilator

[日本語](README.ja.md)

An example of measuring [DRAM](../local-dram/README.md), [SHA-256](../local-sha256/README.md), and [Packet switch](../local-packet-switch/README.md) using SystemVerilog's `covergroup`, `coverpoint`, and `cross`. In addition to the target aggregation from existing `COVER` logs, native `coverage.dat` from Verilator is obtained.

Functional coverage is used to verify whether conditions and combinations selected from the specification have been reached. Existing expectation comparison is also executed simultaneously, and both the correctness of the results and the reachability status are set as pass criteria. It differs from the percentage of code lines, branches, and functions executed.

## Cross-checking independent of observation

```mermaid
flowchart LR
  accTitle: Cross-checking of expectations independent of native functional coverage
  accDescr: Run the RTL with vectors, compare with the scoreboard, and measure the covergroup for the same observation period. Cross-check the DB with separately computed expected hit counts per bin, and adopt only the normal cases that pass.
  V["Input and expected-result vectors"] --> T["RTL and existing scoreboard"]
  T --> C["Sample the pin observations into a covergroup"] --> D["coverage.dat"]
  V --> R["Independent event aggregation"]
  D --> J["Cross-check the bin set, hit counts, and functional comparison"]
  R --> J
```

Sample the actual pins from the wrapper. Because the existing testbench completes input stabilization and expected-value comparison 1 ns after the falling edge, observe at the subsequent 2 ns point and count the values before acceptance on the next rising edge. Do not count during reset.

| Target | coverpoint, cross | Number of bins / configuration |
| --- | --- | --- |
| DRAM | Two banks, four command types (ACT, READ, WRITE, PRE), eight bank/command combinations, two response-hold cases during REF, and both response-ready states | 18 |
| SHA-256 | 9 length categories at request acceptance, 2 result types, 2 states of ready, 4 combinations of result × ready | 17 |
| Switch | 2 outputs, 2 with/without suffix, 2 states of ready, 8 combinations of output × suffix × ready | 14 |

SHA-256 length categories are 0, 1–54, 55, 56, 57–63, 64, 65–118, 119, 120–127. To count accepted requests, requests canceled by reset are also included in the input length measurement. Result coverage is counted only for the period during which `digest_valid` was asserted.

Responses and switch outputs count each cycle while being presented. Because overlapping hits for wait cycles are included, the sum of bin counters is not the number of completed transactions. Since DRAM REF is independent of banks, it is separated from the bank×command cross.

For the switch, fixed stimuli that delay the main body and tail of both outputs are added, and then existing scenarios are executed. All three examples reach mandatory bins using only fixed scenarios. This is not a result indicating convergence achieved solely with random stimuli.

## Run the example

Uses Python 3.10 or later, Verilator 5.052, a C++20 compiler, and make. This example does not require UVM, commercial simulators, or solvers. Follow [Official Verilator documentation](https://verilator.org/guide/latest/simulating.html#covergroup-coverage) and [Scope](https://verilator.org/guide/latest/languages.html#coverage), and measure with `--coverage-user`.

```sh
python3 examples/local-functional-coverage/run.py
python3 examples/local-functional-coverage/run.py --profile nightly
python3 examples/local-functional-coverage/run.py --example sha256
python3 -m unittest discover -s examples/local-functional-coverage/tests -v
```

`--example` can specify `all` (default), `dram`, `sha256`, `packet-switch`, as well as `--seed`, `--verilator`, `--jobs`, `--timeout`, `--build-timeout`, and `--out`. Reject if the output destination already exists. Build both configurations of each example separately. Smoke runs the directed case and one random seed. Nightly runs the directed case and three random seeds. Require every bin to be hit in **One by one** of the normal runs. Coverage from other configurations or seeds cannot fill gaps in an individual run.

Treat compilation warnings as failures. We made the comparison widths explicit for file handles and SHA-256 lengths in the three existing testbenches, without blanket suppression of warnings.

## Pass conditions and measurement detection power

Cross-check the native DB bin names, counts, sources, and cross types against the fixed plan. In addition to checking that every bin exists and is hit, require **Exact match with the expected hit count per bin** using counts derived independently from the vectors. Displaying 100% coverage is not sufficient for passing.

For each configuration, also execute cases with reduced stimulus and cases where `sample()` is disabled. For both controls, the RTL functional comparisons and completion checks must pass. The coverage database must show the expected unhit bins, and the coverage check must reject the run. These are diagnostics of the coverage environment and are not added to the RTL mutation detection rate. Hits from diagnostic cases do not compensate for uncovered bins in normal cases.

Crashes, build failures, missing databases, invalid bin sets, and unexpected hit counts are not counted as successful detection of uncovered bins. Self-tests include rejection for ungenerated bins, duplicate bins, counters from other sources, missing cross attributes, and cases where all bins have positive values but the counts differ.

Save `manifest.json`, tool versions, build and execution logs, vectors, waveforms, `coverage.dat` for each case, `result.json` including expected and measured values, `executions.json`, `summary.json`, and `junit.xml`. JUnit has 36 smoke and 48 nightly cases across all 3 examples. This is a separate tally from the 100 existing Icarus common runner examples in JUnit.

On 2026-10-31, with Verilator 5.052, all 6 configurations passed smoke and nightly tests, diagnostics for insufficient measurement and invalidation succeeded, and 8 self-tests passed. The existing [Example using 24 UVM bins](../local-uvm-random/README.md) also passed by re-executing the smoke tests (17 JUnit cases) for both configurations.

## Verification scope

This is a teaching example that measures the explicitly specified bin set. This is neither an example where all existing `COVER` targets were replaced with covergroups nor one where native measurement was added to all 100 common runner examples. Existing Icarus runs continue to check four-state behavior and X propagation. Distinguish from results that have confirmed compatibility with all SystemVerilog syntax and commercial databases, UCIS interoperability, code coverage, and full specification coverage. For how to create the plan, refer to [Functional coverage methodology](../../docs/method/functional-coverage.md).
