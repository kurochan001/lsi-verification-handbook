# Verifying claim and completion in a priority interrupt controller

[日本語](README.ja.md)

This PLIC-style controller accepts four or six interrupt sources and services them one at a time using priorities, a threshold, and claim and complete operations. Separate diagnostic labels check the interrupt line, claimed ID, in-service state, and lost events.

## Circuit contract

```mermaid
flowchart LR
  accTitle: PLIC-style priority interrupt controller
  accDescr: Per-source priorities and the threshold select a candidate. A claim moves it into service, and completion releases it.
  F["Source pulse sets bit"] --> PD["Pending"]
  PR["Priority register<br/>Zero always masks the source"] --> C["Select candidate"]
  TH["Threshold"] --> C
  PD --> C
  C -->|Claim| IS["In service"]
  IS -->|Completion ID| REL["Release"]
  C --> IRQ["irq"]
```

| Condition | Required behavior |
| --- | --- |
| Candidate | Pending, not in service, with a nonzero priority **strictly greater than** the threshold |
| Claim (read) | Return the 1-based ID of the highest-priority candidate, clear its pending bit, and mark it in service. The lower ID wins a tie |
| Claim with no eligible candidate | Return ID 0 and leave state unchanged |
| Complete (write) | Release the specified ID only if it is in service. Ignore zero, out-of-range IDs, and IDs that are not in service |
| A source retriggers in the claim cycle | Preserve the new event. It can be claimed again after completion |
| `irq` | Assert only while at least one candidate is eligible |

Reset clears all priorities, the threshold, pending bits, and in-service bits to zero.

## Claim and completion states

```mermaid
stateDiagram-v2
  Idle --> Pending: Source pulse
  Pending --> InService: Claim while eligible
  Pending --> Pending: Retrigger in the claim cycle
  InService --> Idle: Complete
  InService --> Pending: Retrigger while in service
```

A claim read returns the ID selected from the state before the update. If that source pulses in the same cycle, the returned ID stays the same and the new event is retained. A new pulse from a source already in service sets its pending bit and waits for the next claim.

## Independent expected results and testbench structure

The Python model maintains the priorities, threshold, pending bits, and in-service bits. It independently computes the read value, `irq`, and both state pins every cycle. Directed scenarios cover claim and release, priority ties, priority equal to the threshold, unconditional rejection at priority zero, retriggering during a claim, invalid completions (zero, out of range, or not in service), pulses outside NS sources, and reset recovery.

| Configuration | Number of sources |
| --- | --- |
| `n4` | Four sources (pulses on sources 5 and 6 are ignored) |
| `n6` | Six sources |

[Requirements catalog](requirements.json) contains four requirements and 12 goals. Checking pending and in-service pins every cycle catches state divergence even before any later read of that state.

## Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | `irq` asserts for a priority equal to the threshold, spuriously signaling an interrupt even though the candidate logic is correct | PLIC_IRQ |
| 2 | Completion clears pending instead of in-service state | PLIC_STATE |
| 3 | A claim returns the higher ID for equal priorities | PLIC_CLAIM |
| 4 | A claim discards a retrigger in the same cycle | PLIC_STATE |

The pending or in-service pin comparison catches mutants 2 and 4 first, so both report `PLIC_STATE`. Checks run in a fixed order: state pins, `irq`, then read data. This makes the diagnostic label deterministic.

## Run the example

```sh
python3 examples/local-plic/run.py --out artifacts/plic
python3 examples/local-plic/run.py --profile nightly --out artifacts/plic-nightly
python3 -m unittest discover -s examples/local-plic/tests -v
```

In addition to directed scenarios, smoke runs 200 operations with one seed and nightly runs 1,000 operations for each of three seeds. Each configuration has six smoke or eight nightly cases. The JUnit totals include all 12 or 16 regression cases plus two per-configuration coverage verdicts.

## Verification scope

On 2026-11-22, both configurations passed smoke (12 regression cases, 14 JUnit cases, 12/12 goals, 4/4 mutants detected) and nightly (16 regression cases, 18 JUnit cases) using Python 3.14.7 and Icarus Verilog 14.0 development. All nine self-tests also passed.

The teaching controller implements a subset of interrupt-controller behavior. Its interface is separate from the PLIC and AIA specifications. There is one context, and one priority write updates all sources. Vectored interrupt level/edge configuration, individual peripherals such as UARTs, multi-context arbitration, and measured interrupt latency are out of scope.
