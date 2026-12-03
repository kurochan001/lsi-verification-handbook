# Measuring and reducing simulation runtime

[日本語](simulation-performance.ja.md)

If regression slows down, first measure the time breakdown. Optimizing by guesswork may fix areas that do not need fixing or reduce the rigor of checks. This document summarizes how to measure the breakdown, how waveform output, 4-state vs. 2-state, and build separation affect time, along with measured values.

## 1. Measure the breakdown separately

The time for one execution is divided into the following three parts.

| Part | Content | Measurement method |
| --- | --- | --- |
| Build | Icarus conversion, Verilator conversion, and C++ compilation | Measure and execute only the build commands |
| Run the example | Time for the simulator to run the circuit | Execute only the built executable |
| Runner | Input generation, log judgment, evidence saving, and child process launch and wait | Run the entire runner in Python's `cProfile` |

**Record both wall-clock time and child process CPU time.** On shared machines, other jobs can cause wide variations in wall-clock time. CPU time (the sum of user and system time) is a value less affected by congestion. In Python, the difference in `resource.getrusage(resource.RUSAGE_CHILDREN)` yields the child process's CPU time.

This is to avoid differences such as **Measure at least three times under the same conditions and use the median.**, where only the first run has a cold cache. Also record the computer's congestion (load average).

## 2. Examples measured locally

Measured under the following conditions (2026-11-21).

- Target: Run `sync_fifo` from [FIFO example](../../examples/local-fifo/README.md) (width 16, depth 16) for 200,000 cycles in a small testbench that generates random reads and writes. The testbench was written for this measurement and is not included in the repository.
- Computer: macOS arm64. Shared with other work; load average is 120–130.
- Tools: Icarus Verilog 14.0 development version (`ca6b8d3`), Verilator 5.052 (`--binary --timing`).
- Median of three runs per condition.

| Condition | Wall-clock time (seconds) | CPU (seconds) |
| --- | --- | --- |
| Icarus: Build | 0.03 | 0.02 |
| Icarus: Run, no waveform | 2.88 | 0.72 |
| Icarus: Run, with waveform (VCD 36 MB) | 5.72 | 1.41 |
| Verilator: Build, `-j 1`, no ccache | 23.0 | 5.83 |
| Verilator: Build, `-j 4`, no ccache | 7.23 | 5.79 |
| Verilator: Build, `-j 4`, with `--trace`, no ccache | 8.13 | 7.12 |
| Verilator: Build, `-j 4`, when ccache is effective | 0.53 | 0.35 |
| Verilator: Run, without `--trace` | 0.29 | 0.071 |
| Verilator: execution without `--trace` does not produce waveforms | 0.22 | 0.070 |
| Verilator: execution with `--trace` produces waveforms (VCD 35 MB) | 0.37 | 0.134 |

Wall-clock time is 3 to 4 times CPU time and fluctuates significantly due to contention. When comparing, use CPU time.

This is what can be read from this example.

- **Writing waveforms nearly doubled the CPU time for the run.** Icarus and Verilator showed the same trend. The VCD was about 36 MB for 200,000 cycles.
- **Even when built with `--trace`, Verilator did not change execution time if waveforms were not output.** Build CPU time increased by about 20%.
- **Parallel builds (`-j 4`) reduced wall-clock time to about one-third while consuming the same CPU time.** parallelism only reduces wait time; it does not reduce the amount of computation.
- **When ccache is effective, Verilator build time becomes nearly zero.** Reusing build results has a substantial effect in regressions that repeatedly build the same sources.
- **For short executions, most of the Verilator time is spent on building.** In this example, building used 5.8 seconds of CPU time and running used 0.07 seconds. Conversely, for Icarus, execution takes up most of the time.

## 3. Waveform output

While waveforms are indispensable for failure analysis, they consume significant time and storage capacity.

- Instead of dumping all signals in every case, the dump scope (`$dumpvars` hierarchy) and duration (`$dumpoff`, `$dumpon`) can be restricted. Examples in this repository save waveforms per case; for long-statistics cases, some dump only the beginning ([Example of error correction](../../examples/local-fec-ber/README.md)).
- It is also possible to re-run only failed cases with waveforms enabled. In such cases, first verify that the failure is reproducible with the same seed and same inputs. Non-reproducible failures leave evidence from the initial execution without waveforms.
- The results must not change depending on whether waveforms are generated. In the above measurement, the sum of the final reads output by the testbench was the same with and without waveforms.

## 4. Four-valued and Two-valued

Icarus operates with four values (0, 1, X, Z), while Verilator operates with two values. In the above measurement, the CPU execution time differed by approximately 10x; however, since Icarus interprets and executes while Verilator converts to C++ and executes, **Two-state versus four-state simulation accounts for only part of this difference.**

- In two-valued simulators, X becomes 0 or 1, and initialization omissions or X propagation are not visible. In this repository, examples requiring X verification are executed with Icarus, and items that might be missed even with four values, such as reset omissions, are verified with [Formal verification](../../examples/local-reset-x-formal/README.md).
- On **Changing the simulator changed the random number sequence even with the same seed.**, even when the same seed was given to `$random(seed)`, the initial values differed between Icarus and Verilator (the sum of reads also differed). Many examples in this repository generate stimuli in Python and pass them via files, so the stimuli do not change when the simulator is changed. When changing the simulator to speed up, first verify that the stimuli are the same.

## 5. How to split builds

- **Reuse builds with the same configuration across test cases.** [Shared simulation runner](../../examples/local-common/README.md) in this repository is built only once per combination of configuration and mutation, and fixed, random, and diagnostic cases are executed with that build.
- **Parallelism reduces the wall-clock time of builds.** The speedup is limited by the number of available cores and decreases when other jobs share the machine.
- **Tools such as ccache speed up builds of the same source.** The cached result cannot be reused when the sources or options change. When measuring, record the results with and without cache hits separately. In the table above, values with ccache disabled (`CCACHE_DISABLE=1`) and values with it enabled are listed separately.

## 6. Examine runner times

Running the FIFO example runner with `cProfile`, out of a total of 0.37 seconds, the startup and wait times for 11 child processes (build and execution) accounted for 0.34 seconds. Python spends about 0.03 seconds generating inputs, evaluating the logs and writing evidence.

```sh
python3 -m cProfile -o fifo.prof examples/local-fifo/run.py --out artifacts/fifo-profile
python3 -c "import pstats; pstats.Stats('fifo.prof').sort_stats('cumulative').print_stats(12)"
```

In this example, speeding up the runner makes little difference overall. In examples with many short cases, child-process startup becomes a noticeable part of the runtime. In that case, you can run multiple cases in a single spawn, but you must separately verify that state does not persist between cases (reset, random state, files).

Verilator provides options to output execution breakdowns (`--prof-exec` and the accompanying `verilator_gantt`, etc.). This was not used in the measurements in this document, and the results have not been verified. For usage, consult the Verilator manual and verify the version you are using.

## 7. Things to observe when speeding up

- When reducing **Do not speed up by reducing the strength of checks.** waveforms, cases, or seeds, record what is no longer verified. Case selection is in [Verification reduction](verification-reduction.md).
- **Verify that the results for the same inputs are identical before and after speeding up.** Check that the verdict counts, JUnit counts, and final outputs match across the two runs.
- **Do not set the time limit too tightly to match the reduced time.** On a busy machine, a run may take several times longer. The CI for this repository passes a command limit of 60 seconds to the integrated runner. [Unified runner](../../tools/REGRESSION.md) and [Continuous regression](continuous-regression.md) explain how to set the limits.

## 8. Scope of this document

The values were measured with one small testbench on one busy computer. If the circuit size, number of signals, testbench implementation, or computer differ, the ratios will change. Use this as a reference for the procedure and re-measure with your own circuit. Commercial simulators are not covered.
