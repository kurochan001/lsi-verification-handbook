# APB interrupt controller specification change exercise

[日本語](spec.ja.md)

The example uses the existing APB registers and four interrupt sources. The low four bits of CONFIG enable IRQ delivery. PENDING captures events independently of those enables and is write-one-to-clear (W1C) at offset 8. The synchronous reset, normal and error responses, wait states and read timing follow the original APB example.

- **S-R1** In r1, if a successfully completed W1C and an event address the same bit on the same edge, that bit is set to 1. The event takes priority.
- **S-R2** In r2, a W1C on that edge clears the affected bit to 0. The clear takes priority. An event alone sets the bit, a clear alone clears it, and the bit retains its value when neither occurs.

Only the priority of simultaneous operations changes. This exercise defines r2 for this controller. Other products can specify a different W1C priority. Use the same wait-state configurations, seeds and input sequences for both revisions, and derive each revision's expected results from its specification. Verify r2 independently. A failure reported by the r1 checker against r2 calls for analysis against the new specification.

The automated check covers the single changed requirement in each revision. It requires the eight collision conditions (four sources, each with mask 0 and mask 1) independently at wait settings 0, 1 and 3. The existing testbench continues to compare other behavior on every cycle. Approval of the original requirements catalog and cross-coverage model applies to the original revision.
