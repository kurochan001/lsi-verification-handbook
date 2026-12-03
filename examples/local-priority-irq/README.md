# Verifying claim and complete operations for prioritized interrupts

[日本語](README.ja.md)

Connect APB to an instructional interrupt controller with four sources and one destination. In addition to simple interrupt pending, cross-check priority, threshold, in-progress state, and software claim/complete.

## Separate notification and claim selection.

Select candidates from valid pending and apply the threshold only to IRQ notifications. Claim moves the selected factor to in-progress.

```mermaid
flowchart TD
  accTitle: Separate notification and claim selection.
  accDescr: Select candidates from valid pending and apply the threshold only to IRQ notifications. Claim moves the selected factor to in-progress.
  E["Factor event"] --> P["Retain pending"]
  P --> S["Select candidates using ENABLE and priority."]
  S --> T{"Does priority exceed the threshold?"}
  T -- "Yes" --> I["IRQ notification"]
  S --> C["claim read: independent of threshold"]
  C --> V["Remove pending and set in_service"]
  V --> D["Clear in-service on complete write"]
```

If there are no selection candidates, claim is 0. New events for the same in-service cause follow the capture rules in the text.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Candidates at the same priority level | Prioritize smaller IDs | claim ID and state |
| candidates at or below the threshold | IRQs can be claimed without being issued | Separate notification and selection checks |
| Events being processed | Apply the level/edge rules from the main text | Concurrent satisfaction with complete |

## Training material specification

The register addresses are 0x00 ENABLE, 0x04 THRESHOLD, 0x08 PENDING (RO), 0x0C IN_SERVICE (RO), and 0x10 CLAIM/COMPLETE. The four PRIORITY registers occupy 0x20 through 0x2C. Interrupt source IDs range from 1 to 4 and priorities from 0 to 3. Sources with priority 0 are never selected. If the priorities are the same, the smaller ID is prioritized.

IRQ asserts only when the highest priority among enabled pending interrupts is **Large** than the threshold. On completion of a read at 0x10, claim returns the ID of the highest-priority enabled pending interrupt source, independently of the threshold. If there are no candidates, it is 0. Claiming an interrupt source removes it from the pending set and marks it in service. The complete is the write of the ID to 0x10, and only the ID that is actually being processed is cleared. Invalid IDs, RO writes, and undefined addresses result in errors with no side effects.

The `level` configuration captures an input high and becomes pending again if high after completion. The `edge` configuration captures rising edges and discards new edges that arrive during servicing. Evaluate a new event on the same edge as complete using the in-service state before the update. If it comes from the source being claimed on that edge, include it in the claim. Pending interrupts during masking are retained.

This design follows [OpenTitan description](https://opentitan.org/book/hw/top_earlgrey/ip_autogen/rv_plic/doc/theory_of_operation.html) and [RISC-V claim rules](https://docs.riscv.org/reference/plic/v1.0.0/plic-claims.html). Has its own small register map and event policy; PLIC full-standard compliance is not certified.

## Checks and execution

Python generates expected values from sets and priorities, and cross-checks APB responses, IRQs, pending states, and in-service states every cycle. Level has 1 APB wait, edge has 2 waits, with 12 targets each. Both profiles include the directed scenarios. Smoke adds 32 operations, and nightly adds 250 operations for each of three seeds. Both directed and random cases write the read-only PENDING and IN_SERVICE registers and check that the access returns an error and leaves the state unchanged.

The four types of mutations are reverse-order selection at the same priority, threshold equality errors, failure to set the in-service state, and disappearance of pending during masking.

```sh
python3 examples/local-priority-irq/run.py
python3 examples/local-priority-irq/run.py --profile nightly
python3 -m unittest discover -s examples/local-priority-irq/tests -v
```

Use [Common preparation, evidence, and judgment](../local-common/README.md). JUnit for 2 configurations has 14/18 items, self-tests have 5 items. CPU exception acceptance, actual nesting processing, and arbitrary clock boundaries are out of scope.
