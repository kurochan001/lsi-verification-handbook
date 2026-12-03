# Interrupt core teaching specification, revision r1

[日本語](spec.ja.md)

S01: Drive the inputs so they are stable at the falling edge and accept them on the rising edge. When reset is inactive and an event and a clear are accepted together, set takes priority and PEND becomes 1.

S02: When reset is inactive and only an event is accepted, set PEND to 1. IRQ_EN does not inhibit updates to the pending state.

S03: When reset is inactive and only a clear is accepted, set PEND to 0.

S04: When reset is inactive and neither operation occurs, retain the value of PEND.

S05: Sampling the active-low synchronous reset clears PEND to 0. Reset takes priority over all other operations.

S06: IRQ is the logical AND of PEND and IRQ_EN. The SVA properties check each state update using the sample taken at the next rising edge.

This teaching specification follows the interrupt SVA example. Its scope excludes bus acceptance pulse generation, X/Z behavior, glitches and physical timing.
