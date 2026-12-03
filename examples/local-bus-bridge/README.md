# AHB and AXI-Lite bridges to APB

[日本語](README.ja.md)

Create a teaching bridge for AHB-Lite to APB3 and AXI4-Lite to APB3, and connect it to the existing [APB registers](../local-apb/README.md) and [APB timer watchdog](../local-apb-timer/README.md). Check address translation, request–response matching, and peripheral behavior. Passing tests of the bus in isolation cannot establish these properties.

## Bus conversion and connection destination

Convert the upper AHB-Lite or AXI4-Lite to the APB core that processes one request at a time.

```mermaid
flowchart TD
  accTitle: Bus conversion and connection destination
  accDescr: Convert the upper AHB-Lite or AXI4-Lite to the APB core that processes one request at a time.
  A["AHB-Lite"] --> C["Conversion of acceptance, waiting, and response"]
  X["AXI4-Lite"] --> C
  C --> P["APB core: SETUP, ACCESS"]
  P --> R["0x000 to 0x0FF: registers"]
  P --> T["0x100 to 0x1FF: Timer and WDG"]
  T --> I["Observe IRQ and reset requests"]
```

The AHB version and the AXI-Lite version have different configurations. The two inputs in the diagram do not mean two masters connected simultaneously to the same circuit.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Normal transfer | Complete one corresponding APB operation | Address, direction, and data |
| Wait, error | Return APB results using the upper-level rules | Upper-level responses and states |
| Conflicts with peripheral circuits | Compare updates, expirations, and IRQs at the same time point | Register and IRQ |

## Access and bridge policies

The upper-level address is a 10-bit relative byte address; 0x200 to 0x3FF are unassigned. Pass the lower 8 bits to each APB target.

- Base registers: 0x000 is R/W CONFIG, 0x004 is R/O ID (0x41504233), 0x008 is PENDING. External events are fixed to 0.
- Timer: 0x100 is CONTROL, 0x104/0x108 are reload values, 0x10C is COMMAND, 0x110 is STATUS, 0x114/0x118 are counters, 0x11C is ID. Each field is the same as [Original register specification](../local-apb-timer/README.md). The core width is 4 bits.

Since APB3 has no PSTRB, limit to aligned 32-bit accesses. AHB HSIZE≠2, AXI-Lite partial WSTRB, unaligned, and unmapped regions do not pass to APB; return an error. Narrow AHB transfers are valid AHB transfer types, but this bridge does not support them.

For an aligned address in a mapped region, a write with AXI-Lite WSTRB=0 returns OKAY without issuing an APB transfer. In this case, target internal addresses and R/O attributes are not evaluated. Errors for unallocated regions and misaligned accesses are retained. This is not an example implementing APB4 byte writes or read-modify-write operations.

AHB separates address and data, and returns a wait state followed by a two-cycle ERROR. AXI-Lite holds AW and W separately, accepting up to one write and one read at a time. The APB core serializes operations. If a read and a write are both ready to start, it chooses the write first. B/R are held until the upper layer accepts them. A peripheral write takes effect when the APB transfer completes, even if the upstream response has not yet been accepted.

## Checks performed

Python generates per-clock expected values from the upper-layer acceptance history, APB transactions and completion times, basic register values, and the existing timer reference model. The testbench cross-checks the upper-layer response, PSEL/SETUP/ACCESS/address/data, target response, and the updated register/counter/IRQ. [Protocol checker that examines only the port](../local-bus-validation/README.md) is also connected.

Fixed stimuli include reads and writes to both targets, R/O writes and APB errors from undefined registers, unassigned and unsupported requests, overlaps with the AHB next address, simultaneous AW/W/AR and simultaneous B/R acceptance in AXI, waits, IRQ mask and expiration, watchdog expiration, reset during transfer and resumption. Random stimuli vary direction, address, data, AW/W order, response wait, and reset insertion.

The bridge uses an asynchronous reset, and the APB peripheral uses an existing synchronous reset. In this example, reset is always observed with the clock. The specification does not state that the APB peripheral can be initialized with a short pulse. The test checks the watchdog_reset_request output. That output is not wired back to the system reset.

[Requirements catalog](requirements.json) lists 5 requirements and 18 targets. For each configuration, all targets, the upper-level read/write completion count, the APB completion count, and the count of each timeout pulse are required. Even if two responses complete simultaneously, both are counted.

The four types of mutations are target swapping, APB error masking, PWDATA bit inversion, and PENABLE misassertion in SETUP. Check that the run reports the expected label and exits with a nonzero status. Exclude it from normal-run coverage.

## Run the example

Execute from the root according to [Common preparation and evidence](../local-common/README.md).

```sh
python3 examples/local-bus-bridge/run.py --out artifacts/bus-bridge-smoke
python3 examples/local-bus-bridge/run.py --profile nightly --out artifacts/bus-bridge-nightly
python3 examples/local-bus-bridge/run.py --configuration axi-wait2 --seed 42 --iterations 100
python3 -m unittest discover -s examples/local-bus-bridge/tests -v
```

The configurations are `ahb-wait0`, `ahb-wait2`, `axi-wait0`, and `axi-wait2`. The wait count is set by **APB target**, not the total latency of the upper bus. Smoke is 32 operations × 1 seed; nightly is 300 operations × 3 seeds. Iterations refer to the number of upper transactions; even if interrupted by a reset midway, include it as 1 operation.

There are 7/9 JUnit tests per configuration (smoke/nightly), totaling 28/36 tests across all 4 configurations. The Python reference model to be incorporated is also saved as a hash in the manifest as `EXTRA_INPUTS`. On 2026-10-27, smoke and nightly passed for all configurations with Python 3.14.7 and the Icarus Verilog 14.0 development build. Each configuration met 18 goals and detected 4 types of mutation. All 9 self-tests passed.

This is a tutorial for single-clock, simple decoding. It does not include arbitration fairness, multiple masters, CDC, timeout recovery, product bridge compliance, or formal proofs. The general bus rules come from [AHB-Lite](https://documentation-service.arm.com/static/5f914801f86e16515cdc2a27) and [AXI](https://documentation-service.arm.com/static/5f915b62f86e16515cdc3b1c). This example defines its own addresses, supported transfer sizes, zero-strobe behavior and priorities.
