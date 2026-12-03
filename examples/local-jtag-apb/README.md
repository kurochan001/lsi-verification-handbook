# Verifying APB transfers initiated through JTAG serial scans

[日本語](README.ja.md)

The teaching TAP shifts two-bit instructions and data LSB first. The test checks APB selection, access, wait states, and responses. The TAP and an eight-byte mock peripheral share TCK. All signals are connected within the RTL simulation.

```mermaid
flowchart LR
  accTitle: From a scan request to an APB response and back
  accDescr: Shift a command in on TDI, then read the completed APB data or error on TDO during the next scan.
  A["TDI and TMS"] --> B["TAP and 32-bit DR"]
  B --> C["SETUP → ACCESS"]
  C --> D["Eight-byte mock peripheral"]
  D --> E["Read value and error"]
  E --> B
  B --> F["TDO"]
```

## Scan format and APB contract

- Reset selects the IDCODE instruction (1), allowing `0xB7071149` to be read. Instruction 2 selects a one-bit BYPASS register. Instruction 3 selects APB access. Instruction 0 also bypasses through one bit. The example uses a 16-state TAP. Its teaching timing samples TDO immediately after the rising shift edge.
- These teaching instruction assignments differ from IEEE 1149.1. The standard assigns the all-ones instruction (3 for a two-bit IR) to BYPASS and changes TDO on the falling edge of TCK. The [JTAG TAP example](../local-jtag-tap/README.md) uses the standard assignment (`1111` is BYPASS for its four-bit IR) and updates TDO on the falling edge. To adapt this example to a standards-compliant product TAP, assign APB access to an opcode other than all ones.
- In the APB instruction's 32-bit DR, bits 31–24 hold the address, 23–16 the write data, bit 2 selects a write, bit 1 starts the request, and bit 0 reports a response error. Transmit reserved bits as zero. At Update-DR, accept the request if start is set and the controller is idle. Capture-DR returns the last successful read data and the latched error.
- APB performs one SETUP cycle, then keeps signals stable in ACCESS until PREADY. The mock peripheral uses the low three address bits for indexing and asserts PSLVERR for a request with the most significant address bit set. A later successful read with bit 7 set in the returned data clears the error. This is the response register contract for this example.
- `w0` has zero fixed wait cycles and `w2` has two. The testbench introduces additional waits in both configurations. Python derives the expected APB transfer from the complete scanned command and predicts the following serial response from an independent memory table. The 13 observation goals include reset, IR, IDCODE, BYPASS, reads and writes, response waits, and error latching and clearing. [Requirements catalog](requirements.json)

## Deliberate implementation faults

1. Capture-DR returns the previous command instead of the response. The TDO comparison reports `JAPB_TAP`.
2. PENABLE remains asserted for one extra cycle after completion. The transfer phase comparison reports `JAPB_ERR`.
3. The error clears every clock. The error-latching check reports `JAPB_ERR`.
4. PWRITE asserts on reads as well as writes. The data and control pin comparison reports `JAPB_DATA`.

## Running the example and verification scope

```sh
python3 examples/local-jtag-apb/run.py --out artifacts/jtag-apb-smoke
python3 examples/local-jtag-apb/run.py --profile nightly --out artifacts/jtag-apb-nightly
python3 -m unittest discover -s examples/local-jtag-apb/tests -v
```

Both configurations were run with Icarus Verilog on 2026-11-23. For each configuration, smoke runs the directed sequence, 20 random transfers with one seed, and four mutants. Nightly uses 80 random transfers for each of three seeds. The totals were 12 smoke and 16 nightly runs, with 14 and 18 JUnit cases. Each configuration reached 13/13 goals and detected 4/4 mutants. The six self-tests include reset during a wait and detection of an incorrect scanned IDCODE. Physical TAP behavior, clock domain crossings, and timing compliance with external devices are outside scope.
