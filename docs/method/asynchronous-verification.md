# Asynchronous verification: CDC, RDC, reconvergence and asynchronous FIFOs

[日本語](asynchronous-verification.ja.md)

Asynchronous verification checks when signals crossing clock or reset domain boundaries become visible to the receiver and which combinations it can observe. Plan separate checks for synchronizer structure, lost and duplicated events, data integrity, reconvergence, asynchronous FIFOs, reset, and recovery.

This guide describes how to plan verification of asynchronous boundaries between clocked domains. Verification of clockless circuits in general and product CDC/RDC sign-off are outside this guide's scope. Starting with `SCOPE-CDC-RDC` in the [Scope record](../templates/verification-scope.md), apply the following items to the target IP or SoC.

<a id="1-ドメインと交差を棚卸しする"></a>

## 1. Inventory domains and crossings

Identify clocks by their source, phase relationship, and mode-dependent switching as well as their RTL names. Treat same-frequency clocks as asynchronous if the phase relationship is unspecified. Document the basis and timing constraints for any synchronous relationship between generated clocks. Registers sharing a clock can still form an RDC if they have different reset conditions.

For each crossing, record the following.

- Crossing ID, source and destination registers or ports, clocks and resets, power domains, and required modes.
- Meaning of the transfer, such as a state level, event, data, pointer, reset, or startup enable.
- Transfer scheme, synchronizer depth and sharing, data hold interval, minimum event spacing, and whether loss or coalescing is permitted.
- IDs of other crossings with which this path reconverges, downstream observation points, and conditions under which their combined values are used.
- Retention, draining, and cancellation on unilateral reset or clock stop, recovery conditions, and links between requirements, analysis, tests, and evidence.

When carrying IP analysis into an SoC, recheck its assumptions against the actual connections, clocks, resets, and modes. The [Accellera CDC/RDC information exchange standard](https://accellera.org/downloads/standards/clock-domain-crossing) provides a reference for exchanging design intent and analysis information. At integration, review connected crossings and newly introduced reconvergence even if the IP passed in isolation.

## 2. Verification topics

The IDs below classify review topics for developing verification items in this guide. They do not identify requirements already registered with the runner or checks that have passed automatically.

| Item ID | Discipline and scope | Principal checks |
| --- | --- | --- |
| ASYNC-DOMAIN | Domains, constraints, and analysis scope | Undefined clocks or resets, generated clocks, functional and test modes, unclassified crossings, and IP boundary assumptions |
| ASYNC-SYNC | Single-bit synchronization structures | Unsynchronized signals, branches from intermediate synchronizer stages, combinational logic before synchronization, duplicated synchronizers, cells, attributes, and depth |
| ASYNC-EVENT | Pulse and toggle transfers | Missed short pulses, minimum spacing, consecutive events, two toggle transitions between captures, loss, and duplication |
| ASYNC-DATA | Multibit transfers and req/ack | Mixed words, data hold, request/acknowledgment round trips, receiver stalls, and conditions for the next transfer |
| ASYNC-RECONV | Reconvergence | Separate synchronization of one signal, recombination of related control or data, changes in arrival order, and early acceptance |
| ASYNC-FIFO | Asynchronous FIFO | Gray pointers, full and empty flags, data ordering, empty/full boundaries, wraparound, synchronization delays, discarding data, and recovery |
| ASYNC-RDC | Reset domain crossings | Asynchronous assertion and synchronous deassertion, different resets within a clock domain, reconvergence on release, and unilateral reset |
| ASYNC-CLOCK | Interaction with clock and power control | Frequency, phase, stopping and restarting, switching, isolation, retention, restoration, and requests or resets arriving while a clock is stopped |
| ASYNC-DYNAMIC | Uncertainty in synchronization latency | Fixed delay differences and per-transition injection, permitted correlation and arrival orders, actual observed latency, and downstream effects |
| ASYNC-PHYSICAL | Implementation and reliability | Synchronizer placement and resolution time, delay and skew on paths such as Gray buses, recovery/removal, and MTBF under the specified conditions |

Several items can apply to the same crossing. For example, FIFO pointer synchronization needs `ASYNC-SYNC`, `ASYNC-FIFO`, and `ASYNC-PHYSICAL`. If unilateral reset is supported, it also needs `ASYNC-RDC`.

<a id="reconvergence"></a>

## 3. Verify reconvergence independently

Reconvergence occurs when separate paths subsequently combine. Even if each path passes through a synchronizer, its new value may appear in a different destination clock cycle. Identify candidates by structural analysis, vary their relative latency, and check how downstream logic consumes the resulting combinations.

| Type of reconvergence | Conditions to exercise | What to check |
| --- | --- | --- |
| One signal synchronized separately in the same receiving domain | A first, simultaneous arrival, B first, both edge polarities, and repeated transfers | A transient mismatch must not produce an incorrect event, permission, or state transition |
| Related control signals synchronized separately | Vary the relative arrival of enable and mode, valid and select, or one-hot controls | Prohibited control combinations must never be consumed as valid |
| Recombination of control and multibit data | Earliest possible control arrival combined with latest data arrival, and receiver stalls | Accept a complete word from a single transfer and meet its hold interval |
| Reconvergence of reset release | Relative release order of independent reset synchronizers and cases with one clock stopped | A mix of active and reset states must not produce a spurious request or stale response |

When two synchronizers sample the same control signal and their outputs feed a common decision, the following differences in relative timing matter.

```mermaid
flowchart LR
  accTitle: Reconvergence after separate synchronization of the same signal
  accDescr: Split the source signal between two synchronizers in the receiving domain and recombine the outputs downstream. This structure illustrates how to check for incorrect decisions in the interval between the two arrivals.
  S["Control signal in source domain"] --> A["Synchronizer A in receiving domain"]
  S --> B["Synchronizer B in receiving domain"]
  A --> J["Downstream comparison, selection, and state transition"]
  B --> J
```

Even when the source changes from 0 to 1 and holds, the receiver can observe `(A,B)=(0,0) → (1,0) → (1,1)`. A circuit counting the XOR of the two signals as an event would consume the transient mismatch as a false event. Also test the opposite arrival order and the transition from 1 to 0. Ordinary RTL simulation leaves this case untested if both paths always update together.

When reviewing a design, consider sharing a signal synchronized once in the receiving domain or transferring related information through a single handshake or FIFO. If the function permits reconvergence, identify the conditions that make masking, waiting for stability, or the protocol sufficient. The [AMD UG906 CDC rules](https://docs.amd.com/r/2022.2-English/ug906-vivado-design-analysis/Understanding-the-Clock-Domain-Crossings-Report-Rules) also distinguish fanout before synchronization from multibit transfer findings. Document why the particular circuit is safe before waiving a finding.

**Use the same synchronization choice on fanout branches that share a synchronizer output**. Check the structure to determine which paths use independent synchronizers and which share one synchronized result. Assess the permitted interval and masks together with actual acceptance, outputs, and state updates. A temporary internal mismatch can be legal.

The existing [IRQ and CDC example](../../examples/local-irq-cdc/README.md) observes nine pairs of path delays in both polarities for 18 targets and checks early acceptance, loss, and duplication. See also [Worked example by receiving clock cycle](verification-gap-review.md#44-observation-targets-and-closure-criteria). This limited digital model holds the source value. Waiting for both paths to agree is specific to this example and cannot resolve arbitrary reconvergence.

<a id="async-fifo"></a>

## 4. Verify asynchronous FIFOs

An asynchronous FIFO transfers data between write and read sides operating on different clocks. The data travels through FIFO memory. Each side synchronizes the pointer it needs from the other side to determine empty or full. This architecture keeps a word together in memory. Synchronizing each data-bus bit independently is a different scheme.

| Item | Stimulus and conditions | Expected results and checkers |
| --- | --- | --- |
| Acceptance and data integrity | Back-to-back writes and reads, coincident edges, stalls, and resumption | Enqueue accepted data in an independent queue. Compare read values and order, and check for loss and duplication |
| Empty and full boundaries | Reading when empty, using the last free entry, writing when full, and reading one entry from a full FIFO | A prohibited operation must leave state unchanged. Check acceptance conditions and valid against the specification |
| Flag synchronization latency | Empty immediately after a write, full immediately after a read, and different synchronizer depths | Account for the allowed delay in receiving the remote pointer and updating the flag |
| Pointers and wraparound | Repeated crossings of empty and full, address wrap, and rollover of the wrap bit | A normal single-step increment must change one bit of the source Gray pointer. With no acceptance it must hold |
| Clock conditions | Faster and slower write clocks, equal periods with a phase offset, jitter, and permitted stop/restart | Preserve data integrity and flag correctness, and drain the FIFO after restart |
| Reset and recovery | Reset with unread data, different release orders, and unilateral reset if permitted | Apply the discard/retain contract. Stale data must not reappear and spurious acceptances must not occur |
| Memory and implementation | Read latency, read-during-write, and delay and skew on pointer paths | The verification model matches the selected memory specification and timing constraints |

**Do not check full and empty flags against instantaneous global occupancy alone.** Until the remote side's progress arrives, empty may conservatively remain asserted even with data to read, and full may remain asserted even with space to write. Check the permitted conservative delay separately from the specified deadline for deassertion. Detect a flag that remains asserted indefinitely.

**Distinguish adjacent source Gray pointer updates from successive destination samples.** Even if the source advances one bit at a time through `000 → 001 → 011`, the receiver can miss the intermediate value and observe `000 → 011`. A blanket assertion that successive receiver samples differ by only one bit would flag this legal case.

![One-bit source updates and skipped values at the receiver](../figures/gray-pointer-sampling.svg)

Gray coding alone does not permit unlimited skew in the routed design. Check the registered source pointer, synchronizers, and implemented delay and skew constraints separately. [AMD Gray-code transfer macro documentation](https://docs.amd.com/r/en-US/pg382-xpm-cdc-generator/XPM_CDC_GRAY) also specifies permitted changes to the inputs and the conditions for use. Apply the macro-specific conditions only to that macro. Other asynchronous FIFOs may have different requirements.

If reset discards data, reconcile `writes_accepted = reads_completed + discarded + remaining` and drain or cancel the remaining entries as specified. If a read request is accepted and its data returned in different cycles, account for outstanding reads in between. The safety of unilateral reset depends on the design. A passing common-reset example provides no evidence for unilateral reset.

The [Existing asynchronous FIFO example](../../examples/local-async-fifo/README.md) covers depths 4 and 8 with synchronizer depths 2 and 3, different clock ratios, phases and jitter, and common reset. Synchronizer depth remains fixed for each configuration. Per-transition metastability-effects injection, unilateral reset, and analysis of physical memory macros or skew are outside the scope.

The [Image pipeline example](../../examples/local-video-async/README.md) places color keying, color conversion, alpha blending, and display in four clock domains and transfers the pixel, alpha, background, and SOF/EOL in the same FIFO entry. First check transfers with a stream receiver that can stall. Then use a fixed-rate display to check prefill, average bandwidth, the data shortfall during the active display interval, and black output on underflow. Continuing through a unilateral reset is unsupported. Apply a coordinated reset to all domains and restart from a new frame.

<a id="5-複数ビットイベントrdcを区別する"></a>

## 5. Distinguish multibit transfers, events, and RDC

Synchronizing the bits of a word independently can combine values from before and after an update. Use a scheme such as req/ack to hold the data and check both the capture point and the point when another transfer is allowed. Check that data is stable at the earliest possible control arrival, remains held while the receiver stalls, and that the design handles a new request before the round trip has completed. Control synchronization alone cannot establish the implementation's data arrival and hold constraints.

A single-bit level synchronizer cannot guarantee capture of arbitrarily short pulses. Check that pulse stretching, toggles, an event counter, a handshake, or the selected alternative supports the specified event rate. A toggle that changes twice before capture can appear unchanged to the receiver. For lossless events, specify minimum spacing, source wait requirements, and buffering capacity.

For RDC, investigate paths where asserting an asynchronous reset on the source alone changes data, as well as reset-release paths. Even with a shared clock, a receiver that stays out of reset can capture that change. Independent release synchronizers for a common external reset can also resume on different cycles. [Altera RDC-50002](https://resources.altera.com/quartushelp/21.3/da_rules/rdc_50002.htm) describes structures that reconverge downstream of multiple reset-release synchronizers.

Check masking during reset, readiness after release, req/ack and FIFO initial values, and the removal of stale responses. Record common initialization, unilateral reset, warm reset, and reset while the clock is stopped as separate conditions.

<a id="6-解析試験を組み合わせる"></a>

## 6. Combine analysis and testing

| Method | What it checks | Evidence for the closure decision |
| --- | --- | --- |
| Static CDC/RDC analysis | Structures for all crossings, synchronizers, reconvergence, clock/reset definitions, and exclusions | Inventory, versions of configurations, constraints and rules, and reasons for unanalyzed, unresolved, or excluded items |
| Ordinary RTL simulation | Frequency and phase, data hold and order, full conditions and stalls, reset, and recovery | Actual acceptances, completions and cancellations, comparison results, and mandatory conditions reached |
| Dynamic CDC and logical delay injection | Relative arrivals caused by capture uncertainty and their downstream effects | Injection targets, model and conditions, selected and observed latency, arrival order at reconvergence, and seed |
| Formal verification | Hold, consistency, and progress under the allowed latency, clock, and environment assumptions | Model, assumptions, reachability, counterexamples, and the distinction between bounded depth and unbounded proof |
| Implementation, timing, and reliability analysis | Cells, placement, resolution time, bus skew, reset-release timing, and MTBF | Target device and conditions, implementation revision, constraints, and analysis results |

Clock jitter, synchronizer depth fixed per run, and injection of synchronization delay per transition are different tests. Use the [Dynamic CDC procedure](verification-gap-review.md#42-randomizing-synchronization-latency-and-injecting-metastability-effects) to check causality, choice of old or new value, correlation across paths, and absence of extra transitions introduced by the model. Ordinary RTL simulation and the random distribution of a delay model cannot establish physical resolution or MTBF.

Choose essential cross-coverage targets from `crossing mechanism × relative clock rates × arrival order × receiver stall × reset/stop timing`. For example, create fixed cases for a nearly full FIFO with its read clock stopped and for one reconverging path arriving first just after reset release. Record prohibited combinations and identify who checks the corresponding assumptions. Define progress conditions such as clock restart or receiver readiness, and their deadlines. A stopped clock need not complete a transfer.

## 7. Start with existing runnable examples

| Where to start | What the example covers | What requires further work |
| --- | --- | --- |
| [Structural CDC/RDC analysis](../../examples/local-cdc-structural/README.md) | Enumerates crossings from a Yosys netlist and classifies missing synchronizers, multibit crossings, reconvergence, and reset release | CDC/RDC sign-off for the implemented circuit, constraint consistency, and synchronizer physical characteristics |
| [IRQ and CDC](../../examples/local-irq-cdc/README.md) | Relative delay and reconvergence on two paths, early acceptance, loss and duplication, and 18 targets | Physical synchronizer characteristics and general reconvergence of related controls and data |
| [Asynchronous FIFO](../../examples/local-async-fifo/README.md) | Gray pointers, flags with synchronization latency, wraparound, clock conditions, and common reset | Per-transition effects injection, unilateral reset, physical memory, and placement and routing |
| [Image processing with an asynchronous FIFO](../../examples/local-video-async/README.md) | Association of pixels and control information, four clocks, fixed-rate display bandwidth and buffer occupancy, period changes, underflow, and coordinated reset | Metastability, implementation constraints on Gray buses, PLLs, and physical display interfaces |
| [CDC handshake](../../examples/local-cdc-handshake/README.md) | Multibit four-phase req/ack, pulse synchronization, and synchronous reset release | Comprehensive RDC analysis and implementation constraints on data hold and arrival |
| [Asynchronous APB bridge](../../examples/local-cdc-bridge/README.md) | Request/response FIFOs, an APB interface, and discarding all outstanding work on unilateral reset | Independent reset in arbitrary FIFOs and sign-off of a product bus |
| [Clock stop and reset](../../examples/local-clock-reset/README.md) | Draining, stopping and restarting, reset while stopped, and synchronized release | Glitches and pulse widths in physical clock cells, and implementation timing |
| [Clock gating](../../examples/local-clock-gating/README.md) | Latch-based gating, enable changes and pulse shape, and retention while stopped | Physical integrated clock-gating cells and STA clock-gating checks |
| [Clock switching](../../examples/local-clock-switch/README.md) | Freezing and switching two clock sources, safely applying a new divide ratio, and checking exact edge counts | Asynchronous phase relationships, metastability, and delay differences in real cells |
| [RTC](../../examples/local-rtc/README.md) | Two-stage synchronization of external events and capture timestamps, and an alarm coinciding with W1C | Crossing to a physical 32 kHz clock and synchronizer reliability |
| [Multiple power domains](../../examples/local-power-domains/README.md) | X injection derived from a power-intent table, isolation and retention, and stop/restart sequencing | UPF-aware power simulation and level shifters |
| [Multiclock UVM](../../examples/local-uvm-multiclock/README.md) | Reset generations, cancellation, rejection of stale responses, release order, and mailbox proofs | Physical CDC/RDC and synchronizer reliability assessment |

Run the following four examples with Icarus. Use a new output directory for each run. These commands exercise the limited logical checks in the table. Static CDC/RDC analysis requires a separate run.

```sh
python3 tools/run_regression.py --profile smoke \
  --example local-irq-cdc --example local-async-fifo \
  --example local-cdc-handshake --example local-cdc-bridge \
  --out artifacts/asynchronous-smoke
```

## 8. Closure decisions and evidence

For each crossing, connect the resolution of static findings with functional requirements, checkers, coverage targets, and observed results. Review at least the following.

1. Classify crossings for every required configuration and mode. Trace each to the signals with which it reconverges and through the downstream logic.
2. Legal normal behavior passes, and related implementation faults produce the expected diagnostic labels. Counting injection or mutation runs alone does not establish coverage.
3. Observe the mandatory relative arrival orders, FIFO boundaries and wraparound, and reset, stop, and recovery. Check loss, duplication, inconsistency, and outstanding items.
4. Identify the scope and assumptions of static analysis, formal verification, and physical evaluation. Record work not performed, unresolved findings, exclusions, and residual risks.
5. Retain the crossing inventory, RTL/constraint/model/tool versions, configurations, clocks, seeds, actual observations, and failure and rerun history.

Link the results to the [Sign-off record](../templates/signoff-record.md). Synchronizer count, zero findings, and a passing simulation each supply only part of the evidence for closing asynchronous verification.
