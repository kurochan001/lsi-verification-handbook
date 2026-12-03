# Comparing Icarus and Verilator with identical inputs

[日本語](README.ja.md)

For [Fixed-point DSP](../local-dsp/README.md) and [AXI4-Stream FIFO](../local-axis/README.md), run both simulators with identical vectors. Compare each result against the specification and compare the simulators with each other. Matching of the two results alone does not confirm compliance with the specification.

## Specification matching and backend comparison

Drive both simulators with the same input. Each run must first pass comparison with its reference model. Then compare the sequences of valid observations across simulators.

```mermaid
flowchart TD
  accTitle: Specification matching and backend comparison
  accDescr: Drive both simulators with the same input. Each run must first pass comparison with its reference model. Then compare the sequences of valid observations across simulators.
  V["Common input vectors"] --> I["Icarus: Reference model matching"]
  V --> R["Verilator: Reference model matching"]
  I --> N["Normalize only valid observations"]
  R --> N
  N --> C["Compare schemas, continuity, and observations"] --> E["Save matches or the first mismatch"]
```

Matching the two execution results alone does not imply specification compliance. Require independent comparison of normal runs first.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| READY and VALID | Compare every clock cycle | Reject missing and duplicate entries |
| Output payload | Compare only the target values during VALID | Normalize invalid lanes |
| X/Z or corrupted logs | Do not treat as a match | Separate comparison and diagnosis |

## Observations to compare

Build the two DSP configurations and the two Stream configurations separately. In a normal run, enable the reference model on both backends and cross-check termination, completion counts, and COUNT. Afterward, compare the `OBS` logs of each clock.

- Compare READY/VALID every clock.
- Include DSP results and clipped values only during output VALID.
- Normalize stream data to valid bytes using TKEEP, and include it together with KEEP/LAST during VALID.
- Do not compare invalid output payloads, internal waveform names, log timestamps, or execution times.
- Also check the observation schema, continuity across all clocks, and missing/duplicate entries. Do not treat comparison targets containing X/Z or corrupted logs as matching.

[Requirements catalog](requirements.json) defines one requirement and three targets. All four configurations require both specification comparisons, complete observation traces, and agreement between the backends.

## Two independent diagnostics

With the DSP's first configuration, also execute the following as a separate case.

1. Disable comparison against expected data on both backends, then invert the output LSB on the Verilator side only. Confirm that the comparator detects a trace difference even when both termination and COUNT are normal. Do not apply this configuration to the normal case.
2. Inject X into the valid input and confirm that the Icarus data checker fails. Do not use this case for matching comparison with Verilator.

Separately, also execute a normal case where only the invalid input's data and coefficient are set to X in both backends. This confirms that differences in rejected values are not mistakenly treated as mismatches. Treat two-state and four-state results separately so a difference in simulation semantics is not reported as a confirmed implementation defect. Do not add diagnostic observations to the coverage of normal runs.

## Run the example

Use POSIX, Python 3.10 or later, Icarus, Verilator, a C++ compiler, and make.

```sh
python3 examples/local-differential/run.py
python3 examples/local-differential/run.py --profile nightly
python3 -m unittest discover -s examples/local-differential/tests -v
```

Execute with [Common host procedures](../local-host-common/README.md). smoke uses fixed stimuli for each example plus 32 random operations × 1 seed; nightly uses 300 × 3 seeds. DSP operations are arithmetic, Stream operations are packets, and the compared checks are the number of vectors per clock. JUnit reports 16 checks for smoke and 24 for nightly, covering normal cases, diagnostics, and verdicts for the four configurations.

Save the build, input, execution logs, and VCD for each backend, along with the first mismatch position of `comparison.json`. There are 5 tests that check the comparator, schema, tool absence, and actual backend. The checks cover a subset of SystemVerilog syntax and X-propagation behavior. They do not provide a formal equivalence proof.
