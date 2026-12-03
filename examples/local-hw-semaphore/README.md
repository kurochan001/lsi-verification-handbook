# Semaphore acquisition, count fences, and IRQ acceptance windows

[日本語](README.ja.md)

This single-clock shared-resource example checks acquisition/release conflicts, eight-bit saturation, and the boundary where two interrupt sources arrive together. The Python reference model maintains a set of owned slots, integer counters, and the absolute cycle at which the active window expires.

## Input and output contract

- **Four semaphore slots**. Accept a claim only when the selected slot is free and return a one-cycle grant. Hold off a repeated claim while the slot is owned. A release frees it. Release takes priority over a simultaneous claim.
- **Two count fences**. For each input, independently count increment pulses up to 255. Assert done when that count reaches 255. Done is a level output that remains asserted until rearmed. When rearm and increment coincide, rearm takes priority and clears that counter and its done flag.
- **IRQ acceptance window**. The first admitted event opens the window. The deadline is WIN cycles after that event. On the deadline cycle, suppress both inputs and close the window. If the KMAXth event passes before the deadline, that event closes the window. If both inputs assert on the same edge, process lane 0 before lane 1. Lane 0 can close the current window and lane 1 can open the next.

```mermaid
flowchart LR
  accTitle: Admitted IRQ count and window deadline
  accDescr: The first event opens a closed window. It closes when the count reaches the limit or the deadline arrives.
  A["Closed"] -->|First admitted event| B["Open and record deadline"]
  B -->|KMAXth event admitted before deadline| A
  B -->|Suppress events at deadline| A
```

`w8k2` sets WIN=8 and KMAX=2. `w16k3` sets WIN=16 and KMAX=3. Each cycle, compare ownership, grant, both counters and done flags, the admitted or suppressed result for each IRQ, and whether the window is open. Directed tests cover extra pulses after 255, rearming just one counter, simultaneous requests at the deadline, and a window reopening on the same edge. [Requirements catalog with 13 goals](requirements.json)

## Mutants and observation points

1. Releasing ownership before the required release produces `SEM_STATE`.
2. Wrapping from 255 to zero and clearing done produces `FENCE`.
3. Holding the window open one cycle too long changes admission at the deadline and produces `IRQ_LIMIT`.
4. Resetting the admitted count to one on every event gives the wrong window state at the KMAXth event and produces `IRQ_LIMIT`.

## Running the example and verification scope

```sh
python3 examples/local-hw-semaphore/run.py --out artifacts/hw-semaphore-smoke
python3 examples/local-hw-semaphore/run.py --profile nightly --out artifacts/hw-semaphore-nightly
python3 -m unittest discover -s examples/local-hw-semaphore/tests -v
```

Both configurations were run with Icarus Verilog on 2026-11-23. For each configuration, smoke runs the directed sequence, 200 random cycles with one seed, and four mutants. Nightly uses 1,000 random cycles for each of three seeds. The totals were 12 smoke and 16 nightly runs, with 14 and 18 JUnit cases. Each configuration reached 13/13 goals and detected 4/4 mutants. There are six self-tests. Owner IDs, fairness between software requesters, and event synchronization across different clocks are outside scope.
