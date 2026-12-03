# APB, timer, and watchdog integration

[日本語](README.ja.md)

This local tutorial configures the timer and watchdog via APB and cross-checks counting, interrupts, and reset requests. Uses the [Existing timer and watchdog](../local-timer-watchdog/README.md) RTL as-is and adds APB registers and IRQ masks. Verifies four configurations: width 4 or 8, and wait states 0 or 2.

## From register operations to expiration and notification

Treats APB configuration and core expiration at the same time, and compares register reads, IRQs, and reset requests against an independent model.

```mermaid
flowchart TD
  accTitle: From register operations to expiration and notification
  accDescr: Treats APB configuration and core expiration at the same time, and compares register reads, IRQs, and reset requests against an independent model.
  P["APB BFM"] --> R["Registers and commands"] --> T["Timer and watchdog"]
  T --> I["IRQ pending and masking"]
  T --> Z["Observe reset request"]
  T --> S["Read status and count"]
  M["Expected value model for virtual time"] --> C["Compare APB response, state, and notification"]
  I --> C
  S --> C
  Z --> C
```

The reset request is an output of the design under test. This does not show wiring that actually resets the entire external system.

## 1. Register and acceptance specification

A subset of APB3 signals with 32-bit data and an 8-bit byte address. Completes on the rising edge when `PSEL`, `PENABLE`, and `PREADY` are all 1, reflecting only valid writes. SETUP lasts one clock cycle. ACCESS inserts zero or two wait cycles. SETUP is provided for each transfer even in continuous transfers. Address, control, and write data are held during wait states.

| Address | Name | Attributes | Description |
| --- | --- | --- | --- |
| 0x00 | CONTROL | R/W | bit0: Timer enable, bit1: Periodic, bit2: Watchdog enable, bit3: IRQ output enable |
| 0x04 | TIMER_RELOAD | R/W | Only the lower bits of width 4 or 8 are held; upper bits are read as 0. |
| 0x08 | WATCHDOG_RELOAD | R/W | As above |
| 0x0C | COMMAND | R/W | Writing 1 to a command bit triggers a one-shot operation: bit 0 loads the timer, bit 1 loads the watchdog, bit 2 kicks the watchdog, and bit 3 clears the IRQ. Reads return 0. |
| 0x10 | STATUS | R/O | bit0: internal IRQ hold, bit1: timer_expired, bit2: watchdog_reset_request |
| 0x14 | TIMER_COUNT | R/O | Timer remaining count |
| 0x18 | WATCHDOG_COUNT | R/O | Watchdog remaining count |
| 0x1C | ID | R/O | 0x54494D52 |

Accesses to undefined or misaligned addresses and writes to read-only registers return `PSLVERR=1` on the completion edge. Reads from undefined addresses return 0. Requests in error or before completion are not reflected in the register or COMMAND. However, already enabled counters continue to advance normally even while waiting on the bus.

The upper 28 bits of CONTROL and the upper 28 bits of COMMAND are ignored. CONTROL updates are held after the completion edge, and the core refers to enable/periodic before the update at that edge. A write to RELOAD alone does not load the counter. Loading COMMAND also updates the reload value held by the core.

Synchronous active-low reset returns registers and the core to 0. During reset, PREADY=0 and any incomplete ACCESS request is discarded. Upon resumption, registers are reconfigured. Refer to [Arm APB specification](https://developer.arm.com/documentation/ihi0024/latest) for the basic APB transfer procedure; the above register and error policies are specifications unique to this course material.

## 2. Timer and watchdog behavior and rules for simultaneous events

Inherits the priority of the unit example.

- reload=0 stops the timer, enable=0 holds the count. load is valid regardless of enable.
- The timer expires by decrementing from a remaining count of 1. In periodic mode, expiration reloads the value captured at load time. In one-shot mode, the counter stops at zero. With a period of 1, expiration notifications can remain continuously asserted.
- If expiration and IRQ clear occur simultaneously, the set caused by expiration takes priority. Even if the external IRQ is masked, the internal IRQ is retained and can be read from STATUS. When unmasked, the retained IRQ is propagated to the output.
- For the watchdog, load takes priority over kick, and a valid kick takes priority over a simultaneous timeout. If enable=0, kick is ignored.
- The watchdog issues a one-clock reset request upon expiration and stops, **There is no connection in this material that automatically resets the circuit.**

## 3. Independent expected values and fixed scenarios

Python combines the register acceptance rules with a virtual clock that advances only when enable is asserted and the scheduled expiry times. Do not use the RTL down-counter or internal events as expected values. Compare APB ready, error, and read values at completion before the edge; compare counter, timeout, internal IRQ, external IRQ, and register hold values after the edge.

The fixed scenario includes reading back all registers, truncating upper bits, load during stop, timeout from the maximum value, period 1, IRQ mask and unmask/clear, undefined address, R/O write, and reset and reconfiguration during ACCESS. Conflicts are explicitly aligned as follows.

- Complete the COMMAND clear during the periodic operation with timer reload=1, simultaneously with the new timeout.
- During the same periodic operation, use load to suppress the timeout of that clock.
- Set the watchdog reload to the wait count plus 2, load it while stopped, then enable it so that the next kick command has **Set the remaining count just before completion to 1**.
- Specify watchdog load and kick simultaneously, with load taking priority.
- Load the same value into both counters to trigger simultaneous expiration.

[Requirements catalog](requirements.json) lists 5 requirements and 24 targets. Achieve independently for each width and wait state, and cross-check APB completion/error/wait cycles, timer expiration, and watchdog request counts. Additional randomized tests vary reads and writes, configuration values, commands, idle intervals, error addresses and reset interruptions.

## 4. Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Update CONTROL in SETUP. | APB_TIMER_STATE |
| 2 | Prioritize IRQ clear over expiration. | APB_TIMER_IRQ |
| 3 | Execute COMMAND during SETUP and wait states. | APB_TIMER_STATE |
| 4 | Ignore IRQ output mask | APB_TIMER_IRQ |

Because even a normal standalone core can make mistakes in acceptance and wiring during integration, we cross-check bus responses and internal operations together. Only mutation 2 enables the existing core's instructional mutation; the others are mutations of the APB wrapper. Each case must report the expected label and exit with a nonzero status.

## 5. Run the example

Follow [Shared preparation and evidence](../local-common/README.md) and run the commands from the repository root.

```sh
python3 examples/local-apb-timer/run.py --out artifacts/apb-timer-smoke
python3 examples/local-apb-timer/run.py --configuration width8-wait2 --seed 42 --iterations 100 --out artifacts/apb-timer-seed42
python3 examples/local-apb-timer/run.py --profile nightly --out artifacts/apb-timer-nightly
python3 -m unittest discover -s examples/local-apb-timer/tests -v
```

The configuration names are `width4-wait0`, `width4-wait2`, `width8-wait0`, and `width8-wait2`. smoke executes 40 random operations × 1 seed; nightly executes 300 × 3 seeds. One operation consists of an APB transfer or a reset interruption followed by 0 to 4 wait clocks; `checks` is the number of cycles of the input vector.

JUnit per configuration: smoke **7 items**, nightly **9 items** (fixed 1 + random 1/3 + mutation 4 + pass/fail 1). Across the four configurations, the total is **28/36 items**.

```sh
python3 examples/local-apb-timer/run.py --configuration width4-wait2 --demo-bug 3 --out artifacts/apb-timer-intentional-failure
```

This command also makes the unmodified circuit execute a command too early. The expected result is a failure with exit code 1 and `APB_TIMER_STATE`.

## 6. Verification scope

On 2026-10-27, smoke and nightly passed for all 4 configurations with Python 3.14.7 and the Icarus Verilog 14.0 development build. Each configuration met 24 goals and detected 4 types of mutation. All 7 self-tests passed.

It is a single-clock APB3 signal subset; CPU and real drivers, interrupt controllers, system reset wiring, CDC, additional signals for APB4/5, and product safety are out of scope. Even if the bus and core are normal, software configuration procedures and system-level requirements are verified separately.
