# From failure analysis to regression after a fix

[日本語](README.ja.md)

Use an event-priority interrupt circuit to triage RTL, expected values, SVA settings, tool deficiencies, and timeouts. After removing intentional errors, re-run with **Content of the same input file** and verify normal completion.

```sh
python3 examples/local-failure-triage/run.py --out artifacts/failure-triage
python3 examples/local-failure-triage/run.py --profile nightly --out artifacts/failure-triage-nightly
```

Python 3.10 or later, POSIX, Verilator 5.052, a C++20 compiler, and make are required. The UVM library is not used. Nightly increases the number of additional random inputs from 32 lines to 256 lines. The parent JUnit report contains 14 checks in each profile.

| Injected issues | Actual evidence and triage |
| --- | --- |
| Set RTL to clear priority | Stop at the `TRIAGE_COMPARE` of the comparator, and RTL does not match the independent Python specification value |
| Set only the expected value to clear priority | Stops at the same comparison label, but RTL matches the specification value, and the reference model does not match |
| Stop SVA and the comparator | Simulation passes, but mandatory native cover hits are missing, and it is rejected as a faulty check configuration |
| Stop only the comparator | Passes and coverage hits, but the number of executed comparisons is less than the number of input lines, rejected as a misconfigured check |
| Specified a non-existent simulator | Records an actual startup failure. RTL pass/fail is unconfirmed |
| Simulation that does not terminate | Stops at the actual wall-clock time limit and terminates child processes. Not counted as detection of a misimplementation |

Judges 1 build, 1 normal run, and 12 items for isolation of each issue and post-fix confirmation. Detect checker misconfiguration using native coverage hits and the number of comparisons actually executed. The requested settings alone are insufficient. The six original issues are intended practice results, but abnormal terminations with different causes, or missing waveforms and observations, are not treated as successes.

Generate `issue.md` in each problem directory. Save inputs, commands, logs, waveforms, and comparison results against specification values in `failure` and `fixed`, and leave input hashes, all plans, JSON, and JUnit at the root. The absence of waveforms during a boot failure is explicitly stated as that state.

The examples share the `irq_pending` RTL from the [IRQ and CDC example](../local-irq-cdc/README.md). Independent expected values are created using the truth-value calculation of 'excluding clear portions from the event set and held state in the specification, then applying reset.' This is a classification for this small contract, not a tool that automatically identifies the root cause of any circuit.

See also [Failure analysis procedure](../../docs/method/failure-analysis.md), [Issue report](../../docs/templates/verification-issue.md), and [Reviewing AI-generated verification proposals](../local-ai-review/README.md).
