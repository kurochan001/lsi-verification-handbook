# I²C ACK, repeated START, and clock stretching

[日本語](README.ja.md)

Local exercise using an I²C target with a 7-bit address `0x42` and an independent controller BFM. Checks 1-byte write/read, address mismatch, data NACK, repeated start, clock stretching, and reset during transfer on actual SCL/SDA lines.

## Line driving and data cross-checking

The BFM generates SCL/SDA and observes the target's ACK/stretching and actual read data.

```mermaid
flowchart LR
  accTitle: Line driving and data cross-checking
  accDescr: The BFM generates SCL/SDA and observes the target's ACK/stretching and actual read data.
  B["Controller BFM"] --> L["Open-drain SCL/SDA"]
  T["1-byte I2C target"] --> L
  L --> O["Observes ACK, wait, and data"] --> C["Comparison with independent expectations"]
  M["One-byte model that updates only on successful writes"] --> C
```

Arrows indicate driving and observing the lines. After releasing SCL, the controller waits while the line remains low, honoring clock stretching before advancing. Analog waveforms are out of scope.

## 1. Circuit specification

SCL and SDA are open-drain signals driven by the RTL and BFM with only 0 or Z. The testbench uses `tri1` to represent pull-ups. The RTL uses a separate clock, `clk`, to synchronize SCL and SDA through two stages and detect edges, START and STOP. Synchronously reset the internal byte to 0 with active-low reset, and release both signals.

| Operation | Procedures on the bus and the operation of this tutorial |
| --- | --- |
| Write | START, address + W, ACK, 1 byte of data, ACK, STOP. Hold the value when the rising edge of SCL is synchronously detected for the data ACK |
| Read | START, address + R, ACK, 1 byte of held value, controller NACK, STOP |
| Read after write | After the data ACK of the write, issue a Repeated START without a STOP, and send R to the same address to read again |
| Address mismatch | NACK and do not modify internal values |
| Reject data reception | NACK data in the `reject_data=1` for educational purposes and retain the previous value |
| Stretch | After synchronous detection of the SCL falling edge immediately before returning ACK, hold SCL low for the specified `stretch_cycles` |
| Reset during transfer | After address ACK, send up to the upper 4 bits of data and then reset Do not retain intermediate data; reset to 0 |

No register address transfer occurs, and the internal value is only one byte. Data is sent from the MSB, and each read operation always ends with a controller NACK. Continuous multi-byte transfers, 10-bit addresses, arbitration among multiple controllers, General Call, bus clear, and noise filters are out of scope.

The concepts of bus START/STOP, ACK/NACK, Repeated START, and stretching refer to [NXP UM10204 Rev.7.0](https://www.nxp.com/docs/en/user-guide/UM10204.pdf) sections 3.1.4 through 3.1.10. Internal value updates, rejection inputs, reset, and synchronization stages follow specifications unique to this educational material.

## 2. Expected values and checks

The Python reference model does not reimplement the bus state machine and retains **One-byte expected value updated only by successful writes**. Hold on address mismatch and data NACK; output 0 on mid-transfer reset.

The BFM does not use the DUT internal state for expected values, but generates the 8-bit data and the 9th response clock itself. If the line remains Low after SCL is released, wait for High; fail if the tolerance time is exceeded. After cross-checking the SDA ACK value, compare the presence of stretching and the tolerance wait time. Wait for the value to stabilize in the delta cycle immediately after line release, and do not count that as stretching.

Read data is actually assembled from SDA and compared with Python expected values. Internal held values are also compared before and after operations, and signal release after START/STOP or reset is checked. Analog rise of SCL/SDA, capacitance, and measured setup/hold times are not modeled.

With 11 fixed operations, perform read-back of 0, all 1s, alternating, LSB, and MSB; write and read with STOP in between; address mismatch; data rejection; mid-operation reset; and recovery. The counts for normal cases are: 7 writes, 7 reads, 2 target NACKs, 1 reset, and 12 stretches. Since one operation has multiple address/data responses, the stretch count and operation count do not match.

For additional random operations, select write, write + repeated-start read, read, mismatch, rejection, and mid-operation reset, varying data and stretch by 0/20/28 clocks. Append a normal write and read-back at the end. [Requirements catalog](requirements.json) has 4 requirements and 18 targets, and also cross-checks the completion counts by operation and type.

## 3. Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Invert the LSB of the data sent to SDA during read. | I2C_DATA |
| 2 | Do not perform the specified stretch. | I2C_STRETCH |
| 3 | Acknowledge also for different addresses | I2C_ACK |
| 4 | Ignore Repeated Start during transfer | I2C_ACK |

Mutation 1 corrupts transmitted bits while keeping internal values normal, so it can also be confirmed that comparing only internal values is insufficient. Verify the planned label and non-zero exit status; do not count mutation observations toward the normal 18 targets.

## 4. Run the example

Follow [Shared preparation and evidence](../local-common/README.md) and run the commands from the repository root.

```sh
python3 examples/local-i2c/run.py --out artifacts/i2c-smoke
python3 examples/local-i2c/run.py --configuration half12 --seed 42 --iterations 100 --out artifacts/i2c-seed42
python3 examples/local-i2c/run.py --profile nightly --out artifacts/i2c-nightly
python3 -m unittest discover -s examples/local-i2c/tests -v
```

The configurations are named `half8` and `half12`. Set the BFM's normal SCL half-cycle to 8 or 12 base clock cycles. Although the simulation runs with a clk period of 10ns, this time scale is not treated as having verified compliance with electrical timing for Standard-mode, etc.

smoke executes 32 random operations × 1 seed, and nightly executes 256 × 3 seeds, adding one normal operation at the end of each seed. `checks` is the operation count. JUnit per configuration: smoke **7 items**, nightly **9 items** (fixed 1 + random 1/3 + mutation 4 + pass/fail 1). Across the two configurations, the total is **14/18 tests**.

```sh
python3 examples/local-i2c/run.py --configuration half8 --demo-bug 1 --out artifacts/i2c-intentional-failure
```

This command also injects faults into the transmit data of the normal circuit, so the expected result is failure with exit code 1 and `I2C_DATA`.

## 5. Run results

On 2026-10-27, smoke and nightly passed for all 2 configurations with Python 3.14.7 and the Icarus Verilog 14.0 development build. Each configuration met 18 goals and detected 4 types of mutation. All 5 self-tests passed. This is a teaching material for digital operation and does not demonstrate conformance of actual hardware or the entire I²C standard.
