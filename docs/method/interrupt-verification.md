# Verifying interrupts

[日本語](interrupt-verification.ja.md)

Interrupts span five components: the source circuit, the pending and enable registers, the controller that determines priority, the CPU that receives them, and the software that completes the processing. Even if each component is correct in isolation, bugs such as missing interrupts, double processing, asserting when it should not be asserted, and being unable to return after receiving an interrupt occur at the interfaces. This document organizes the interrupt path into stages, clarifying the requirements for each stage and how to verify interface conflicts.

This repository contains numerous examples handling interrupts. These are all small circuits for educational purposes and are not intended to verify compliance with the specifications of specific controllers (such as PLIC, AIA, GIC, or NVIC).

## 1. Divide the path into stages

```mermaid
flowchart LR
  accTitle: From interrupt generation to software completion
  accDescr: A pending bit latches the event from its source. The controller applies enables and masks, then selects one eligible source by priority. The CPU takes the interrupt at an instruction boundary. The handler claims the interrupt, clears its source, and writes completion so that the next interrupt can be taken.
  SRC["Source <br/> level/pulse"] --> PEND["Pending status <br/> W1C and automatic clearing"]
  PEND --> EN["Enable/mask <br/> threshold"]
  EN --> CTL["Selection <br/> priority and tie-breaking"]
  CTL --> CPU["CPU acceptance <br/> instruction boundary, mepc, and mcause"]
  CPU --> SW["Handler <br/> request and cause clearing and completion"]
  SW -.->|&quot,Re-firing and next interrupt&quot,| PEND
```

| Stage | Main requirements | Where to start in this repository |
| --- | --- | --- |
| Source | Level or pulse, conditions and number of transitions | [Timer and watchdog](../../examples/local-timer-watchdog/README.md), [mtime and mtimecmp](../../examples/local-clint/README.md), [UART completion and errors](../../examples/local-apb-uart/README.md), [DMA completion](../../examples/local-dma/README.md) |
| Pending and clear | Do not lose events, priority when W1C overlaps with events, re-firing after clear | [SVA for an interrupt controller](../../examples/local-sva/README.md), [APB and interrupts](../../examples/local-apb-irq/README.md), [Cross coverage between features](../../examples/local-apb-irq-coverage/README.md) |
| Enable and mask | Maintain pending state during masking, trigger upon enabling, and race with mask updates | [APB and interrupts](../../examples/local-apb-irq/README.md) |
| Selection | Priority, tie-breaking, equality at the threshold, claim and completion, and retriggering during service | [Interrupt priorities](../../examples/local-priority-irq/README.md), [PLIC-style controller](../../examples/local-plic/README.md) |
| Clock boundaries | Do not lose pulses from asynchronous clock sources, and synchronization delay | [IRQ and CDC](../../examples/local-irq-cdc/README.md), [Verifying asynchronous crossings](asynchronous-verification.md) |
| CPU acceptance | Instruction boundaries, CSR preservation, instruction cancellation, MRET, nesting, and WFI | [Exceptions and interrupts](../../examples/local-riscv-traps/README.md), [Privilege modes and PMP](../../examples/local-riscv-priv/README.md) |
| Integration in SoC | Driver procedure: correct completion notification and cause clearing | [Image-processing SoC](../../examples/local-image-soc/README.md), [Network SoC](../../examples/local-network-soc/README.md), [Descriptor DMA](../../examples/local-descriptor-dma/README.md) |
| Notification frequency | Interrupt storm suppression window, upper limit | [IRQ acceptance window](../../examples/local-hw-semaphore/README.md) |

## 2. Things to define as requests

Interrupt specifications are not sufficient with only the conditions under which output lines go high. The following is presented in a table.

| Item | Items to decide | Consequences of not defining |
| --- | --- | --- |
| Form of the source | Level (while the condition persists) or pulse (edge) Whether to retain the pulse as pending | Treat the level source as an edge, notifying only once even though the condition persists |
| Clearing of pending | W1C, cleared by read, cleared when the source condition clears, cleared by completion | Pending that clears on read is cleared by debugger or test reads |
| Concurrent operations | When event and clear occur in the same cycle, which takes precedence | When clear wins, the event at that instant is lost |
| Meaning of enable | Does masking prevent the interrupt from becoming pending, or does it suppress only the output? | Whether an old pending request appears or not immediately after enabling varies by implementation |
| Priority | Which value magnitude is stronger, how ties are resolved, the meaning of 0, and whether the threshold includes equality | Implementations may return different interrupt IDs on a claim when priorities are tied. |
| Request and completion | Does a claim clear pending? Can the same source be accepted again before completion? Is an out-of-range completion ignored? | If software forgets to write completion, the interrupt is never delivered again. Double-writing the completion releases a different interrupt |
| Reception boundary | At which instruction boundaries can an interrupt be taken? What happens during a multi-cycle instruction, a stalled load, or a branch flush? | Return address shifts by one instruction, or the instruction is executed twice |
| Upper limit of latency | Maximum number of cycles from occurrence to output, and from output to the handler | Functionally correct, but misses the control cycle |

## 3. Focus on conflicts

Many interrupt bugs occur when two operations overlap in the same cycle or within a short interval. Using the concepts of [Interactions between functions](feature-interaction-verification.md) and [How to select cross conditions](cross-test-selection-walkthrough.md), the following overlaps are fixed as test cases.

| Overlap | What to check | Runnable example |
| --- | --- | --- |
| Event × W1C clear | The specified side wins. Do not lose information from the losing side. | [SVA](../../examples/local-sva/README.md), [APB and interrupts](../../examples/local-apb-irq/README.md) |
| Rewriting of event × mask | Retain events while masked and signal them when enabled. | [APB and interrupts](../../examples/local-apb-irq/README.md) |
| Request × re-firing from the same source | The claimed ID stays the same and the new interrupt remains pending. | [PLIC-style controller](../../examples/local-plic/README.md) |
| Completion × re-firing during service | A request can be made again after completion. | [PLIC-style controller](../../examples/local-plic/README.md), [Priority-based](../../examples/local-priority-irq/README.md) |
| Expiration × Kick-clear | Do not lose expirations in the same cycle; do not double-count | [Timer and watchdog](../../examples/local-timer-watchdog/README.md), [APB + Timer](../../examples/local-apb-timer/README.md) |
| Comparator value update × Current time | Procedure to prevent spurious interrupts from intermediate values during 32-bit updates | [mtime and mtimecmp](../../examples/local-clint/README.md) |
| Interrupt × Exception × Instruction type | Priority, cause misidentification, return address | [Exceptions and interrupts](../../examples/local-riscv-traps/README.md) |
| Interrupts × nesting × WFI | Saving and restoring enablement, waking from wait | [Privilege modes and PMP](../../examples/local-riscv-priv/README.md) |
| Source clock × receiver clock | Pulse omission, range of synchronization delay | [IRQ and CDC](../../examples/local-irq-cdc/README.md) |

## 4. Expected results and pass criteria

Check interrupt behavior throughout the run. A single check that the line was asserted at the end is insufficient.

- **Compare pending and servicing states every cycle**: Even if the output line is correct, if the internal pending state is misaligned, the mismatch will not appear until a request many cycles later. Comparing state through observation pins or a backdoor lets the test stop close to the first mismatch. [Example resembling PLIC](../../examples/local-plic/README.md) compares pending and in-service states on every cycle.
- **Count the number of pulses**: Distinguish a notification that should assert once but asserts twice from one that never asserts. Checking pass/fail based on the "last value" misses duplicate notifications.
- **For level interrupts, compare both the rising and falling times**: The delay from the clear operation to the falling edge is also a requirement.
- **For CPU integration, compare against the instruction retirement trace**: Compare the instruction boundary, the values of mepc and mcause, and the return position after the handler with the ISS. The implementation determines where an interrupt is taken. Pass that point from the core trace to the ISS, and independently check that the interrupt was enabled and was accepted within the permitted time ([Processor verification workflow](processor-verification.md#2-compare-at-the-retirement-granularity)).
- **Also use software procedures as stimulus**: Even if defined in hardware, unnecessary interrupts may be triggered depending on the order written by the driver. [mtime and mtimecmp example](../../examples/local-clint/README.md) streams both the three writes recommended by the RISC-V Privileged Specification and the two writes for the lower and upper parts, and includes in the expected value that an interrupt occurs for only one cycle in the latter case.

## 5. Example of reachability goals

| Goals | What to observe to determine reachability |
| --- | --- |
| Holding during masking | Events received during masking, output after enabling |
| Events simultaneous with clearing | W1C and events in the same cycle, leaving the specified value |
| Selection of equal priority | Claiming an interrupt when two sources of equal priority are pending |
| Threshold equality | Sources with priority equal to the threshold were not output (or were output) |
| Re-firing during request | Firing in the same cycle as the request returned with the next request |
| Invalid completion | State did not change with completions for ID 0, out-of-range, or not in service |
| Equality comparison of the comparison value | Interrupt asserted at `mtime == mtimecmp` |
| Wraparound at 2^64 | Comparison after `mtime` returned to 0 |
| Reception boundary | Acceptance immediately before and after branch, load wait, multi-cycle operation, and MRET |

## 6. Error in verifying the detection output

| Fault | What is needed to find it |
| --- | --- |
| Clear wins over event | Stimulus that aligns event and clear in the same cycle |
| Including (or excluding) equality in threshold comparison | Source with priority equal to the threshold |
| Select the larger ID among equal priorities | Two pending interrupts with the same priority |
| Completion incorrectly clears the pending bit instead of the in-service bit | Re-triggering during service and subsequent completion |
| Make the comparison signed | Comparison values with the most significant bit set to 1 (including reset values of all bits set to 1) |
| Remove the equality condition from the comparison | The exact time when equality is reached |
| Omit the 64-bit carry | `tick` from all bits set to 1 in the lower 32 bits |
| Set the return address to the next instruction | Cross-check that execution returned to the original instruction sequence after receiving the interrupt |

Existing examples include many of these as numbered mutations Following [Mutation testing](mutation-verification.md), identify in advance the check label expected to detect each mutation.

## 7. Items without examples

| Item | Description |
| --- | --- |
| Vector interrupt controller | Vectors per source, hardware save (Cortex-M NVIC, RISC-V CLIC) |
| Multiple contexts | Dispatch to multiple harts and privilege modes, per-context thresholds (PLIC global, AIA APLIC/IMSIC) |
| Message-based interrupts | Interrupts delivered via memory writes (MSI), relationship between write ordering and interrupt arrival |
| Measured interrupt latency | Distribution and upper bound of cycle counts from interrupt occurrence to the handler's first instruction |
| Low power and wake-up | Event retention during clock stop, wake-up causes and ordering ([Low-power verification](low-power-verification.md)) |

## 8. Primary sources

- [The RISC-V Instruction Set Manual](https://docs.riscv.org/reference/isa/): Machine-mode interrupts in Volume II (mip, mie, mcause, mtvec), mtime and mtimecmp, mtimecmp update procedure in RV32.
- [RISC-V ACLINT](https://github.com/riscv/riscv-aclint/blob/v1.0-rc4/riscv-aclint.adoc): Register layout of MTIMER and MSWI, reset values, compatibility with SiFive CLINT.
- [RISC-V PLIC Specification](https://github.com/riscv/riscv-plic-spec): Gateway, priority, threshold, claim, and completion. The PLIC-like example in this repository has not been verified for compliance with this specification.
