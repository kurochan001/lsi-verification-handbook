# PLL lock acquisition, clock-stop detection, and recovery

[日本語](README.ja.md)

Model the PLL with the clock and `LOCKED` behavioral models, and verify the startup and recovery of the circuit using the PLL. AON is an abbreviation for "always-on monitoring clock". The AON monitors the PLL and controls downstream operation enablement and reset. Continue from [Clock stop and reset teaching materials](../local-clock-reset/README.md) to monitoring with an independent clock.

Use [PLL clock measurement exercise](../local-pll-clock-quality/README.md) to check period, pulse width, and jitter after lock.

## Clock and reset contract

1. Synchronize `pll_locked` to the AON side in two stages and wait until the number of consecutive High observations reaches `LOCK_CYCLES`.
2. Clock progression is verified separately. The always-on domain toggles `probe` for each request. The PLL domain returns `ack` on a local rising edge. Requests and responses are each synchronized in two stages.
3. When both the lock condition and response confirmation are satisfied, `clock_permit` on the AON side goes High. The downstream `work_reset_n` is deasserted on the second PLL clock edge thereafter.
4. If lock loss is observed synchronously, or if no response is returned within `TIMEOUT` AON edges, the operation permit is dropped. Since the downstream reset assertion is asynchronous, it does not wait for a PLL edge. If the response is observed at the same edge as the deadline determination, the response takes priority.
5. Clear the `clock_missing` raised by a stopped clock when the next response is confirmed. It recovers automatically when lock and clock activity are aligned. The response circuit is initialized by the system reset and can respond even while the downstream is in reset.

Even if the PLL side is faster than the AON side, because requests are handled one by one, it avoids the problem of thinning out and observing a signal that simply toggles every edge. Set the normal timeout value to match the upper limit of the clock ratio and the round-trip delay of the synchronization stage. For the 10ns AON in this example, the PLL period is 34ns/4ns, `LOCK_CYCLES` is 5/7, and `TIMEOUT` is 24/16 cycles. The monitor's own system reset also deasserts synchronously to each local clock.

## What to verify

Python generates the clock supply, lock input, and expected states as a time series. The TB oscillates the PLL clock independently and, after the stop request, holds it Low at the scheduled edge. During observation on the AON side, the output is compared with the expected state. The deassertion edge of the downstream reset is observed separately from the PLL clock, and it is confirmed to match the second rising edge after permission.

- Verify that a running clock alone cannot start the circuit, a short lock pulse does not release reset, and a sustained lock allows startup.
- It distinguishes between the case where only the lock is dropped while the PLL clock continues to run, and the case where the PLL clock is stopped while `LOCKED` remains High. In the latter case, a fixed test cross-checks the stop detection and downstream reset within `TIMEOUT+4` AON cycles from the stop input.
- Verify that a small downstream workload resumes after relock, after clock restart, and after a system reset while the clock is stopped. Random tests vary the order and duration of stop and loss-of-lock events.
- Four mutations skip the lock qualification interval, ignore loss of lock, ignore timeout, or bypass synchronous deassertion of the downstream reset. Each is detected by its corresponding check.

## Running the example and reading waveforms

```sh
python3 examples/local-pll-recovery/run.py --out artifacts/pll-smoke
python3 examples/local-pll-recovery/run.py --profile nightly --seed 42 --out artifacts/pll-nightly
```

[pll_guard.sv](rtl/pll_guard.sv) implements monitoring and reset control, [pll_guard_tb.sv](tb/pll_guard_tb.sv) supplies the behavioral model and checks, [model.py](model.py) specifies directed and random test conditions, and [requirements.json](requirements.json) lists three requirements and nine coverage goals. The smoke/nightly JUnit counts are 14/18. For example, in `slow-pll-boundaries/wave.vcd`, you can sequentially trace `pll_clk`, `pll_locked`, `probe`, `ack`, `clock_missing`, `clock_permit`, and `work_reset_n`.

There are 7 self-tests for the runner and the model. Verify that each of the 9 goals in the fixed scenario occurs once and matches each row, the composition and seed reproducibility of random intervals, the plan names and labels, execution and evidence for all configurations, the exit code of `--demo-bug`, and that the testbench fails when expected values are rewritten. The review on 2026-11-21 revealed that this example lacked self-tests, so they were added.

```sh
python3 -m unittest discover -s examples/local-pll-recovery/tests
```

The PLL core's oscillation and frequency tracking are provided by the testbench as a scenario. Physical validity of jitter, phase noise, and lock time, re-initialization procedures for specific macros, and CDC/RDC constraints and post-implementation timing are separate checks. When using individual PLLs, whether a reset is required after loss of lock also follows the specifications of the target macro.  [AMD lock verification example](https://docs.amd.com/r/en-US/pg046-aurora-8b10b/Step-3-MMCM-Lock-Check)

Refer to [Run record](../../PROVENANCE.md#pll-adc-pwm) for the simulator used and the verification results.
