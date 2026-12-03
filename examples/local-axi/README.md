# AXI4-Lite independent channels, WSTRB, and response stability

[日本語](README.ja.md)

This is a local tutorial that verifies a 32-bit AXI4-Lite register circuit using an independent reference model. Verify the arrival order of AW and W, all 16 combinations of WSTRB, backpressure on B/R, simultaneous read and write operations, and reset of uncompleted requests. It operates with two configurations of additional response generation delay: 0 and 2.

The design under test is the **AXI4-Lite**. It does not include AXI4 multi-beat bursts, ID, out-of-order execution, exclusive access, or AXI4-Stream. Although Lite can handle multiple uncompleted transfers, this circuit limits acceptance to one per direction and processes reads and writes concurrently.

## Independent acceptance of AW and W, and holding of responses

Updates only when both AW and W are present, saves the value at AR acceptance for reads, and holds B and R separately.

```mermaid
flowchart LR
  accTitle: Independent acceptance of AW and W, and holding of responses
  accDescr: Updates only when both AW and W are present, saves the value at AR acceptance for reads, and holds B and R separately.
  A["AW"] --> H["Holds the write address"] --> J["Write update when both are present"]
  W["W"] --> K["Hold data and WSTRB"] --> J
  J --> B["Hold BVALID until BREADY"]
  R["AR"] --> S["Save the value at acceptance"] --> D["Hold RVALID until RREADY"]
```

This material accepts up to one incomplete request per direction. For reads and writes on the same edge, AR saves the value before update.

## 1. Register and interface

Uses an 8-bit byte address and accepts only addresses aligned to 4-byte boundaries.

| Address | Attributes | Description |
| --- | --- | --- |
| 0x00, 0x04, 0x08, 0x0C | R/W | Four 32-bit registers with an initial value of 0 |
| 0x10 | R/O | ID 0x4158494C |
| Other / unaligned addresses | Error | Read data 0, response SLVERR |

Valid reads and writes return OKAY=0. Accesses to undefined or unaligned addresses and writes to the ID register return SLVERR=2. A rejected write has no effect. Does not include an interconnect that generates DECERR. Has AWPROT/ARPROT inputs but does not use them for access permission checks.

Each bit of WSTRB updates only the corresponding 8-bit lane of WDATA. Supports all 16 combinations; if WSTRB=0 for a valid address, returns OKAY without changing the value. Writing to ID is treated as SLVERR even when WSTRB=0, per our own policy.

## 2. 5 Channels and Acceptance/Response Timing

A transfer occurs on each channel at a rising edge when VALID and READY are both 1. It accepts AW-first, W-first, or simultaneous, and holds the content received first. It does not generate BVALID with only one channel. After write processing begins, it does not accept the next AW/W until the B response is received. For reads, it does not accept the next AR until the R response is received after receiving AR.

Let T be the edge at which the second of the two write-channel requests is accepted. The register update and assertion of BVALID occur at edge **T＋1＋RESP_DELAY**. Reads generate RVALID at T + 1 + RESP_DELAY, where T is the edge of AR acceptance. The exact latency and acceptance rate are design choices for this example. AXI4-Lite does not require these cycle counts.

VALID is asserted when the response is ready, even if BREADY/RREADY is 0. VALID and response content are held until the response is received; the design does not wait for BREADY/RREADY before asserting VALID. Data values for channels with VALID=0 are excluded from comparison.

The read value is **Saved at AR acceptance**. If a write completes on the same edge, the value before the update is returned; even if the same register is updated afterward, the pending RDATA is not changed. This is the conflict specification for this register circuit and does not mean that general AXI ordering guarantees apply to independent reads and writes.

An active-low asynchronous reset clears the registers, any partially accepted AW/W pair, and pending B/R responses. In verification, the requester lowers VALID in sync with the reset and issues a new request after deassertion.

The basic channels and handshakes refer to [Arm IHI 0022E](https://documentation-service.arm.com/static/5f915b62f86e16515cdc3b1c) Chapter A3 and Chapter B1. The register error policy, full WSTRB support, read snapshots, and fixed latency are specifications chosen for this material.

## 3. Independent expected values and checks

Python does not replicate RTL flags or counters and uses **Separate queues for AW/W, byte-granularity storage, and absolute timestamps for responses**. Save the AR value first, and also define priority with write updates on the same edge.

The testbench compares READY, VALID, valid response, and read data before the edge, and compares all registers after the edge. Even with an independent monitor, verify that both AW and W are received before BVALID, AR is received before RVALID, and VALID and data are held during backpressure. The checker also verifies that the requester holds VALID and its payload stable on AW, W, and AR while waiting for READY. Expected values are not derived from the DUT internal state.

The fixed scenario includes the following.

- AW-first, W-first, and simultaneous, along with concurrent acceptance of writes and reads.
- All 16 combinations of WSTRB and read-back, with 0, all-1, and alternating data.
- Immediate acceptance and waiting for B/R responses, and errors for undefined, unaligned, and R/O writes.
- Present the next AW/W/AR even while READY is low in preceding B/R responses, and hold the content until acceptance.
- Acceptance of AR on the same edge as a write, and updating the same register while waiting for an R response.
- Reset with AW only, W only, B pending, and R pending, and normal transfer after resumption.

In random verification, direction, address, data, WSTRB, AW/W start delay of 0 to 8, B/R wait of 0 to 12, concurrent read/write, and PROT are varied. It randomly selects where to reset among AW only, W only, B pending, and R pending, as well as the wait time before that. VALID and content are held until the request is accepted. The generated stimulus follows the plan, so it cannot inadvertently adapt to an incorrect READY from the DUT.

[Requirements catalog](requirements.json) lists 5 requirements and 39 targets. Also cross-check the number of accepted and responded requests, error counts, and response-wait cycles for each channel. Because some requests are discarded on reset, matching the total AW, W, and B counts across all executions is not a pass condition.

## 4. Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Use the current WDATA instead of held data. | AXI_STATE |
| 2 | Ignore WSTRB and update all bytes. | AXI_STATE |
| 3 | Deassert BVALID when BREADY is 0. | AXI_STABILITY |
| 4 | Make pending RDATA follow the current register value. | AXI_STABILITY |

In mutation 1 detection, change WDATA during the VALID=0 period after a W transfer. Legal stimulus for finding dependencies on bus values after acceptance. Mutation 2 is a violation of the specification that this circuit reflects all WSTRB. Ignoring WSTRB does not invariably violate the protocol for every AXI4-Lite register slave.

Each mutation is checked against the planned label and non-zero exit, and is not used for observations that fill the normal 39 targets.

## 5. Running the example and verification scope

Follow [Shared preparation and evidence](../local-common/README.md) and run the commands from the repository root.

```sh
python3 examples/local-axi/run.py --out artifacts/axi-smoke
python3 examples/local-axi/run.py --configuration delay2 --seed 42 --iterations 100 --out artifacts/axi-seed42
python3 examples/local-axi/run.py --profile nightly --out artifacts/axi-nightly
python3 -m unittest discover -s examples/local-axi/tests -v
```

The configurations are named `delay0` and `delay2`. smoke runs 40 random operations × 1 seed, nightly runs 300 × 3 seeds. One operation is a read or a write, and a write may include a concurrent read. The final four register reads and reset are not included in iterations. `checks` is the number of input cycles.

JUnit per configuration: smoke **7 items**, nightly **9 items** (fixed 1 + random 1/3 + mutation 4 + pass/fail 1). Across the two configurations, the total is **14/18 tests**.

```sh
python3 examples/local-axi/run.py --configuration delay2 --demo-bug 3 --out artifacts/axi-intentional-failure
```

This command also introduces response hold bugs in normal circuits, so the expected result is failure with exit code 1 and `AXI_STABILITY`.

On 2026-10-27, smoke and nightly passed for all 2 configurations with Python 3.14.7 and the Icarus Verilog 14.0 development build. Each configuration met 39 goals and detected 4 types of mutation. All 9 self-tests passed. This is not a result showing verification examples for the entire AXI4, conformance to the entire standard, proofs for infinite input sequences, or performance evaluation of actual systems.

## 6. Also execute formal verification

Added [Formal examples for AHB/AXI](../local-bus-formal/README.md). AXI uses the same 2 configurations to prove 11 properties (acceptance, response, hold, causality, reset, and auxiliary invariants) unboundedly, and checks 12 properties (including data and response content) at a default depth of 12. The auxiliary conditions are asserted and proved alongside the other properties. They place no additional assumptions on the inputs. Reaches 12 goals, runs counterexamples for 4 types of mutations, and diagnoses excessive assumptions.

```sh
python3 examples/local-bus-formal/run.py --bus axi --out artifacts/axi-formal
```

RTL `FORMAL`-only assertions normally do not affect simulation. Formal goals and JUnit are separate from the 39 goals and 14/18 cases of the simulation on this page. For assumptions and reset models, and tool preparation, refer to the linked page.

## Additionally verify protocol, cross, binding, and AXI4.

[Additional examples of bus verification](../local-bus-validation/README.md) connects an independent checker and native SVA to both configurations of the same RTL. It checks 22 coverage crosses, including AW/W order × strobe × response stalls, as well as X behavior, short reset pulses, performance, lint, and line and toggle coverage. [APB binding](../local-bus-bridge/README.md) and [AXI4 handling burst IDs](../local-axi4/README.md) are separate RTL designs. Do not directly extend the 39 Lite targets or formal results to the AXI4 verification results.
