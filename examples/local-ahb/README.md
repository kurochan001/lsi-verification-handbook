# AHB-Lite pipelining, wait states, and ERROR responses

[日本語](README.ja.md)

This is a local tutorial that verifies a 32-bit AHB-Lite register circuit using an independent reference model. It handles address-to-data mapping, wait states, byte lanes, 2-cycle ERROR responses, and resets during transfers. It operates with three configurations: 0, 1, and 3 wait states.

## Separates address acceptance from data completion.

Uses the address latched on the edge where HREADY is valid until the corresponding data phase completes.

```mermaid
flowchart LR
  accTitle: Separates address acceptance from data completion.
  accDescr: Uses the address latched on the edge where HREADY is valid until the corresponding data phase completes.
  A["HSEL, valid HTRANS, HREADY"] --> S["Holds address, direction, and size."]
  S --> D["Corresponding data phase"] --> W{"Is HREADYOUT indicating completion?"}
  W -- "No" --> D
  W -- "Yes" --> C["Cross-check the latched address with HWDATA/HRDATA"]
```

The main point is to avoid confusing the next address presented during wait states with the data phase of the ongoing transaction. The tables T0 through T3 below are concrete examples of zero wait states.

## 1. Interface and Registers

Using the AHB-Lite signal subset, assume a single-master, single-slave bus. Return `HREADYOUT` to the bus's `HREADY`, and do not place a response multiplexer. The address is 10 bits, treated as a relative byte address for the 1 KB region selected by HSEL.

| Address | Attributes | Description |
| --- | --- | --- |
| 0x000, 0x004, 0x008, 0x00C | R/W | Four 32-bit registers with an initial value of 0 |
| 0x010〜0x013 | R/O | Each byte of the 32-bit word 0x4148424C for the ID |
| Other regions | Error | Undefined addresses |

In little-endian, HSIZE=0/1/2 is treated as byte/halfword/word. Take the write data from **HWDATA lanes** selected by the low bits of HADDR and by HSIZE, preserving the other bytes. For example, a byte write at address 1 uses HWDATA[15:8]. For reads, HRDATA carries the entire addressed word. The requester selects the lanes it needs.

Unaligned accesses, HSIZE exceeding 32-bit bus width, undefined regions, and writes to ID are set to ERROR. Unaligned accesses and oversized HSIZE are error-case tests that intentionally add protocol-invalid requests. These are not treated as examples of normal AHB transfers.

## 2. Accepts addresses and data separately

On a rising clock edge with `HREADY=1`, capture the address and control only when HSEL=1 and HTRANS is NONSEQ or SEQ. HSEL and the current HADDR are signals for the next address phase, so they are not used for the write destination of the ongoing data phase.

| Rising edge | T0 | T1 | T2 | T3 |
| --- | --- | --- | --- | --- |
| Address phase | write A | write B | read A | IDLE |
| Data phase | None | data A | data B | Read result A |

The above is an example with zero wait states. Writes are reflected on the rising edge when the corresponding data phase completes with OKAY. During wait states, the next valid address and control signals and the current write data are held, and duplicate acceptance of addresses is not performed. HSEL=0, IDLE, and BUSY do not create a new data phase, but already accepted transfers can complete.

Use SINGLE and INCR4 for fixed stimulus, and include BUSY in the middle of INCR4's NONSEQ and three SEQs. The RTL does not manage beat counts by HBURST; it processes each accepted address individually. The scope excludes WRAP and other burst lengths, the HPROT and lock attributes, multiple masters, and interconnects.

## 3. OKAY, ERROR, and reset

A normal transfer completes by inserting WAIT_CYCLES wait states from the start of the data phase. In an error, after the normal wait, two cycles are always returned.

| Response cycle | HREADYOUT | HRESP | Behavior |
| --- | --- | --- | --- |
| First half of ERROR | 0 | 1 | Extend the data phase to allow cancellation of the next address |
| Second half of ERROR | 1 | 1 | Complete as an error without reflecting the write |

The stimulus side that observed the first half of ERROR changes HTRANS to IDLE in the next cycle, cancelling the pending next request Issue that request again as NONSEQ HRESP=0 during additional normal wait states

The active-low asynchronous reset clears all registers and the state tracking accepted transfers, and restores HREADYOUT=1 and HRESP=0. If reset occurs after acceptance but before data phase completion, discard the write

Address acceptance, HTRANS, wait states, and two-cycle ERROR responses refer to chapters 3–5 of [Arm IHI 0033A AHB-Lite specification](https://documentation-service.arm.com/static/5f914801f86e16515cdc2a27). Register configuration, fixed wait count, unused read byte lane values, and error targets follow the course's own specification.

## 4. Independent expected values and checks

Python does not replicate the RTL register array or wait counter; it uses **Byte-granularity memory and absolute-time completion schedule**. Complete the previous transfer and accept the next address on the same edge, and map HWDATA to the transfer in progress at that point.

The testbench compares ready, response, and successful read data before the edge, and all registers after the edge. Verify response lengths also with other elapsed cycle measurements. Each vector takes one clock; the generated stimulus does not advance by observing the DUT response. If the RTL stops or returns an incorrect ready, it fails due to a mismatch with the plan.

The fixed scenario includes continuous write/read, three sizes, IDLE/BUSY/unselected, representative data, four types of errors, next-request cancellation, and reset recovery. Random verification changes address, direction, data, size, and IDLE insertion, and also selects operations such as SINGLE/INCR4, BUSY during bursts, and resetting to interrupt the data phase after acceptance. Intentional illegal requests are also added. The [Requirements catalog](requirements.json) defines four requirements and 21 goals. The checks also compare counts of acceptances, reads, writes, errors, and waits.

## 5. Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Write to the current HADDR during the data phase. | AHB_STATE |
| 2 | Overwrite the entire word even with narrow sizes | AHB_STATE |
| 3 | Complete the ERROR in one cycle | AHB_RESPONSE |
| 4 | Invert the LSB of read data | AHB_DATA |

Verify that the expected checker reports the violation and the run exits with a nonzero status. Observations from mutation detection runs do not count toward the 21 normal-run targets.

## 6. Running the example and verification scope

Follow [Shared preparation and evidence](../local-common/README.md) and run the commands from the repository root.

```sh
python3 examples/local-ahb/run.py --out artifacts/ahb-smoke
python3 examples/local-ahb/run.py --configuration wait3 --seed 42 --iterations 100 --out artifacts/ahb-seed42
python3 examples/local-ahb/run.py --profile nightly --out artifacts/ahb-nightly
python3 -m unittest discover -s examples/local-ahb/tests -v
```

Component names are `wait0`, `wait1`, and `wait3` smoke executes 64 random operations × 1 seed; nightly executes 500 × 3 seeds An operation is SINGLE, INCR4 of 4 beats, or a reset during transfer. BUSY, IDLE, the final four register reads, and additional reset cycles are not included in iterations. `checks` is the number of input cycles.

JUnit per configuration: smoke **7 items**, nightly **9 items** (fixed 1 + random 1/3 + mutation 4 + pass/fail 1). The total for 3 configurations is **21/27 items**.

```sh
python3 examples/local-ahb/run.py --configuration wait1 --demo-bug 1 --out artifacts/ahb-intentional-failure
```

This command introduces an address-mapping fault into the normal DUT as well. The expected result is exit code 1 and a failure from `AHB_STATE`.

On 2026-10-27, smoke and nightly passed for all 3 configurations with Python 3.14.7 and the Icarus Verilog 14.0 development build. Each configuration met 21 goals and detected 4 types of mutation. All 9 self-tests passed. This does not demonstrate compliance with the entire AHB specification, nor does it show proof for arbitrary input sequences or track record of application to products.

## 7. Also execute formal verification

Added [Formal examples for AHB/AXI](../local-bus-formal/README.md). AHB uses the same 3 configurations, proving 3 properties (response, ERROR, reset) unboundedly, and checking 4 properties (including data) at a default depth of 12. The suite also checks eight reachability goals, obtains counterexamples for four mutation types, and runs a diagnostic for overly restrictive assumptions. Refer to the linked page for proof assumptions, scope of application, and tool preparation.

```sh
python3 examples/local-bus-formal/run.py --bus ahb --out artifacts/ahb-formal
```

The formal goals and JUnit are separate from the 21 simulation goals and 21/27 items on this page.

## 8. Additionally verify protocol cross-combination and performance.

In [Additional examples of bus verification](../local-bus-validation/README.md), connect independent checkers and native SVA to all three configurations of the same RTL, and verify 12 cross combinations of direction × size × response, X, short pulse reset, performance, and lint/line/toggle. [APB combination example](../local-bus-bridge/README.md) uses a different bridge RTL. Execute separately from the original 21 goals and formal aggregation.
