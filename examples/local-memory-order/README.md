# Verifying multiple masters accessing the same address

[日本語](README.ja.md)

The write-write and read-write conflicts in the same region, which were excluded in [Existing interconnect](../local-interconnect/README.md), are handled in a separate verification plan. The example uses the same RTL with two masters and two AXI4 RAMs and retains the exclusions from the original example.

## Timing of write reflection and determination of read values

Using the actual target handshake and read capture timing, an independent byte memory is updated and referenced.

```mermaid
flowchart TD
  accTitle: Timing of write reflection and determination of read values
  accDescr: Using the actual target handshake and read capture timing, an independent byte memory is updated and referenced.
  W["Actual W handshake"] --> D["Cross-checking source, beat, data, and WSTRB"]
  D --> M["Update independent byte memory"]
  R["Scheduled R capture edge"] --> S["Snapshot memory before update"]
  M -. "Map timestamps" .-> S
  S --> C["Compare target-side and requester-side RDATA"]
```

The processing order in the figure is not the software execution order within the same edge. The same edge always captures the value before the update.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| W acceptance | Reflect only valid bytes | Data source is also checked |
| Read and write on the same edge | Read returns the value before the write | Fixed by this RAM specification |
| R response pending | Maintains snapshot | Does not follow subsequent writes |

## Defines the ordering of this RAM configuration

We do not predetermine the expected values in the order of the issued requests. Record requests accepted upstream in an independent ledger. Observe AW, W, AR, and responses at the targets to advance the specification model described below.

- At the target's W handshake, update the byte-addressed reference memory in the lanes selected by WSTRB.
- Read operations take a snapshot at the edge when the RAM latches the R beat into the register after the target accepts the AR.
- For read latching and write at the same edge, the read latches the value of **Before update**.
- While RVALID holds a result, later writes to the same memory cannot change that result.

The read time is managed with an independent scheduled time, beat number, and VALID state, without referencing the DUT's memory or read pointer. It also cross-checks the gaps between R beats of the existing RAM. It is a scoreboard with the target timing contract, and cannot be used as-is with AXI targets of arbitrary latency.

It updates the reference memory after cross-checking the write data against the issuer's pattern, beat number, and strobe. It prevents incorporating incorrect DUT outputs as expected values. It cross-checks not only the RAM side but also the RVALID and RDATA returned to the requester against the planned snapshots. Data corruption during connection is also a failure. The original port checks also cover routing, ID, RESP, LAST, and stability of the response while it is held. As in the original example, after accepting AW/AR, the upstream address, length, and ID are changed to different values.

## Tests

Fixed cases include writes before/after reads, same-edge races, writes during pending R responses, overlapping partial writes from two masters, zero WSTRB, and reads from both masters after a write. Performed on both targets; in random verification, direction, length, ID, data, mask, start delay, and response wait are varied.

[Requirements catalog](requirements.json) has 2 requirements and 9 goals. Negative tests involve three types of RTL mutations (response destination, decode destination, and W data) and one type of **Incorrect expected-value model** that reflects writes first at the same edge. The latter is an example of incorrectly judging correct RTL and is not included in the detection rate calculation for RTL mutations. The number of mutations for the runner is the count of detection confirmations regardless of injection destination.

```sh
python3 examples/local-memory-order/run.py
python3 examples/local-memory-order/run.py --profile nightly
python3 -m unittest discover -s examples/local-memory-order/tests -v
```

Use [Shared procedure](../local-common/README.md). Configuration is `two-by-two`; smoke is 48 pairs × 1 seed; nightly is 500 × 3 seeds. The fixed 12 pairs are in a separate category. JUnit reports 7/9 cases. Among the 6 self-test items, there is also a detection check that intentionally injects RDATA corruption between the target and the requester.

In the 2026-11-21 review, the same test omission as [Example of multiple master connections](../local-interconnect/README.md) was found. The testbench monitor now checks that `awready` stays low while the master’s write is outstanding and `arready` stays low while its read is outstanding (`IC_READY`). The smoke run rejected a working copy modified to hold ready at 1. Stimuli that continue to drive valid even after acceptance are found in the other example. Additionally, the comparison of `RRESP` on the target side was changed to `!==`, which does not overlook X.

These checks verify when a write takes effect in this RAM, when read data becomes final, and how the byte strobes are applied. This does not mean that AXI requires a single memory order among all masters. It does not include plans for cache coherency, memory barriers, exclusive access, out-of-order execution, or reset during operation. Refer to [Arm AXI specification](https://documentation-service.arm.com/static/5f915b62f86e16515cdc3b1c) for general rules and [Original connection example](../local-interconnect/README.md) for the scope of the target circuit.
