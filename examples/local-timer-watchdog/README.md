# Timer and watchdog boundaries and conflicts

[日本語](README.ja.md)

Compare single-shot/periodic timer interrupts and watchdog kick/timeout using independent reference models every clock cycle. This local example tests both 4-bit and 8-bit counters using directed boundary and contention scenarios, random inputs, and four mutation types.

## Independent expiration prediction and two notification paths

Python maintains virtual time and expiration schedules, predicting remaining counts and notifications via calculations separate from the RTL subtraction counters.

```mermaid
flowchart TD
  accTitle: Independent expiration prediction and two notification paths
  accDescr: Python maintains virtual time and expiration schedules, predicting remaining counts and notifications via calculations separate from the RTL subtraction counters.
  I["load, enable, periodic, kick, clear"] --> U["Timer and watchdog RTL"]
  I --> M["Virtual time and expiration schedule model"]
  U --> O["Remaining count, expiration, IRQ, reset request"]
  M --> C["Compare every clock cycle"]
  O --> C
```

The timer IRQ and watchdog reset request are independent outputs. The reset request is not configured to be fed back to the circuit itself.

## 1. Circuit specification

They are two down-counters on the same clock. All inputs are captured on the rising edge, and an active-low synchronous reset is used. Each reload input has the same width as the counter. It has no register bus; load, clear, and kick are input directly.

| Behavior | Specification |
| --- | --- |
| Reset | Reset both counters, the held reload value, IRQ, expiration notification, and reset request to 0. |
| Timer load | Retain the reload value and load it into count regardless of enable. Takes priority over an expiration on the same clock edge |
| Timer enable. | If count > 0, decrement by 1. Expire on the clock edge transitioning from 1 to 0. |
| Single-shot. | After expiration, stop at 0 and do not re-notify until reload. |
| periodic | If periodic=1 at expiration, reload the retained reload value. Period 1 expires on every active clock edge |
| reload=0 | Stopped state Does not issue an expiration event |
| enable=0 | Holds the count and does not expire However, load and IRQ clear are valid |
| IRQ | Holds on timer expiration and clears via clear_irq If both occur simultaneously, expiration set takes priority |
| Watchdog load | Retain and load the reload value regardless of enable, taking priority over kick and timeout |
| Watchdog kick | Restart with the retained reload value when enable is 1 Takes priority over simultaneous timeout Ignored when enable is 0 |
| Watchdog expiration | Output watchdog_reset_request for one clock cycle on the clock edge transitioning from 1 to 0 Does not auto-reload |

The `timer_expired` is 1 at each clock when it expires. The **If periodic and reload=1, it can remain continuously 1.** IRQ is held, so compare including the expiration signal to determine whether the next event occurs. The watchdog can be restarted via kick even after expiration. The timer IRQ and watchdog expiration are independent and simultaneous occurrence is allowed.

`watchdog_reset_request` is **Only the reset request output**. The example has no connection that automatically resets either the watchdog itself or the timer. Does not include a window watchdog, independent oscillator, lock, prescaler, or product-specific safety mechanisms. These specifications vary by product; do not treat the above as general product specifications.

## 2. Expected values and checks

The RTL subtracts the remaining count. The independent Python model maintains virtual time, which advances only for clocks where enable=1, and **Expiration time (deadline)**. The remainder is calculated as "expiration time − virtual time", so the RTL counter implementation is not directly copied. Every clock, cross-check the two remainders, IRQ, watchdog reset request, and timer expiration.

In the fixed scenario, explicitly perform the following:

- reload=0/1/max, single-shot stop, periodic reload, continuous expiration with period 1, hold and resume during disable.
- Simultaneous occurrence of timer expiration and IRQ clear, IRQ-only clear, and reload immediately before timer expiration.
- Kick during watchdog stop, kick immediately before expiration, kick after expiration, contention between load and kick, and suppression of re-notification after timeout.
- Simultaneous expiration of the timer and watchdog, reset during operation, new expiration after reset, and return to the wait state.

Additional random inputs modify enable, periodic, load, reload, kick, clear, and reset. Reload candidates are 0, 1, 2, maximum, maximum minus 1, and uniformly distributed random values. Load has a probability of approximately 1/5 for the timer and 1/8 for the watchdog; kick is approximately 1/4; clear is approximately 1/3; and reset is approximately 1/40. These are exploration distributions and do not serve as alternatives to fixed scenarios.

[Requirements catalog](requirements.json) lists 5 requirements and 20 targets. Each width must meet every goal. The total numbers of expirations and reset requests must match their expected counts, and comparisons must complete for every input cycle.

## 3. Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | The timer expires even when the remaining count is 2. | TIMER_STATE |
| 2 | Prioritize IRQ clearing over simultaneous expirations. | TIMER_IRQ |
| 3 | Ignore valid kicks. | WDG_STATE |
| 4 | The periodic timer stops without reloading. | TIMER_STATE |

`TIMER_STATE` compares the timer remaining count and the expiration signal; `WDG_STATE` compares the watchdog remaining count and the reset request. Passing mutation detection requires the corresponding label and a non-zero exit code.

## 4. Run the example

Follow [Common preparation and evidence description](../local-common/README.md) and run the commands from the repository root.

```sh
python3 examples/local-timer-watchdog/run.py --out artifacts/timer-smoke
python3 examples/local-timer-watchdog/run.py --configuration width4 --seed 42 --iterations 500 --out artifacts/timer-width4
python3 examples/local-timer-watchdog/run.py --profile nightly --out artifacts/timer-nightly
python3 -m unittest discover -s examples/local-timer-watchdog/tests -v
```

The configurations are named `width4` and `width8`. The fixed scenarios use 92/572 clocks each; smoke uses 200 random clocks × 1 seed; nightly adds 2000 × 3 seeds. Each random case adds a leading reset and a trailing reset with two wait clocks, so the number of tests is iterations + 4.

A successful run produces **7 items** smoke and **9 items** nightly JUnit cases per configuration, totaling **14/18 tests** across the two configurations (one fixed case, one/three random cases, four mutations, and one verdict).

```sh
python3 examples/local-timer-watchdog/run.py --configuration width4 --demo-bug 2 --out artifacts/timer-intentional-failure
```

This command also gives the unmodified circuit the wrong priority. The expected result is a failure with exit code 1 and `TIMER_IRQ`.

## 5. Run results

On 2026-10-27, I locally verified smoke/nightly for both configurations (20 targets each), four types of mutations each, and six self-tests using the Icarus Verilog 14.0 development version and Python 3.14.7. This is not a result of proving arbitrary infinite input sequences, nor of confirming safety or reset reachability in an actual system.
