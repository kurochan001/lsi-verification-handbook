# ECC fault injection, correction, and detection

[日本語](README.ja.md)

This is a SECDED educational example of a shortened extended Hamming code that maps 8-bit data to a 13-bit codeword. For every data value, check the error-free case, all single-bit errors, and all double-bit errors. A diagnostic also demonstrates the lack of a guarantee for errors affecting three or more bits. This is not an evaluation of actual memory or commercial IP.

## Encoding, fault injection, and independent judgment

It creates decoding inputs and expected values from an independent set of codewords, and separately compares the DUT's encoding output and decoding output.

```mermaid
flowchart TD
  accTitle: Encoding, fault injection, and independent judgment
  accDescr: It creates decoding inputs and expected values from an independent set of codewords, and separately compares the DUT's encoding output and decoding output.
  D["8-bit data"] --> E["DUT encoding output"] --> V["Compare codeword, data, and flags"]
  D --> C["Independent codeword set"] --> X["0/1/2-bit XOR injection"] --> R["DUT decode input/output"]
  C --> V
  X --> M["Decode independently based on distance from codeword"] --> V
  R --> V
```

Separate exhaustive checking within the guaranteed range from diagnostics showing that guarantees cannot be provided for 3 or more bits. This is an example of a combinational circuit without memory elements.

## 1. Circuit specification

Combinational circuit `secded` simultaneously outputs the encoding result `encoded` of `data_in` and the decoding result of another input `received`. It does not include memory elements. Use even parity, and define the codeword positions as follows.

| Position (1-based) | Description | SV index |
| --- | --- | --- |
| 1, 2, 4, 8 | Four Hamming check bits | 0, 1, 3, 7 |
| 3, 5, 6, 7, 9, 10, 11, 12 | From the data LSB to MSB | 2, 4, 5, 6, 8, 9, 10, 11 |
| 13 | Even parity of the entire codeword | 12 |

`corrected_code` is the corrected codeword, and `data_out` is the data extracted from it.

| Input error | Expected result | corrected | uncorrectable |
| --- | --- | --- | --- |
| None | Return the codeword and data as-is | 0 | 0 |
| 1 bit | Correct any position in the data, check, or overall parity | 1 | 0 |
| 2 bits | Detect without correcting | 0 | 1 |

When `uncorrectable=1`, `corrected_code` returns the input as-is, and `data_out` is its raw data portion **Must not be used as valid data** The specification classifies the word as uncorrectable if the syndrome points to unused position 13, 14, or 15, even when the received word has odd overall parity. For normal 0/1/2-bit errors, single-error correction to these unused positions does not occur.

## 2. Stimulus and independently derived expected results

The RTL computes the syndrome using a check expression and inverts the indicated 1 bit. The Python model enumerates all 256 codewords satisfying the parity constraints and determines the expected value from their **Minimum Hamming distance** to the received word. The checker uses a different algorithm to cross-check the RTL correction procedure. The minimum distance of 4 of the codebook is also checked via self-test.

Exhaustive fixed checking is 256 data × (no error 1 + single error 13 + double error 78) = **23,552 patterns**. Compare the corrected codeword, data, two flags, and encoding result each time. Additional random verification modifies the data, error count 0/1/2, and non-overlapping inversion positions.

[Requirements catalog](requirements.json) lists 4 requirements and 97 targets. Require the no-error case, all 13 single-error positions, all 78 pairs of double-error positions, and five representative data values. In addition to achieving the 97 targets, cross-check the completion of 23,552 checks and the counts by error type.

## 3. Diagnostics and mutations outside the scope of guarantee

Diagnosis shows the expected SECDED limits even for a correct circuit.

- `triple-limit`: Inverting bit positions 1, 2, and 3 of the codeword for original data 0 causes a miscorrection to another codeword. In this example, data 1 corresponds to `corrected=1` and `uncorrectable=0`.
- `four-limit`: Applying the same 4-bit inversion as the valid codeword `0x1007` for data 1 to original data 0 allows it to pass undetected as data 1.

Even if these two cases are reproduced, it does not mean that all 3-bit and 4-bit errors were classified and detected. Observations from diagnosis are not counted toward achieving the 97 targets.

The four types of intentional RTL mutations are as follows. The runner verifies that the failure came from the designated checker.

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Do not perform correction inversion | ECC_CORRECTION |
| 2 | Do not output an uncorrectable flag | ECC_FLAGS |
| 3 | Invert bit 0 of the encoding result | ECC_ENCODE |
| 4 | Do not output a correction notification | ECC_FLAGS |

## 4. Run the example

Follow [Common preparation and evidence description](../local-common/README.md) and run the commands from the repository root.

```sh
python3 examples/local-ecc/run.py --out artifacts/ecc-smoke
python3 examples/local-ecc/run.py --profile nightly --out artifacts/ecc-nightly
python3 -m unittest discover -s examples/local-ecc/tests -v
```

The configuration is one of `hamming13-8`. smoke adds 64 random patterns × 1 seed, and nightly adds 1000 × 3 seeds to the exhaustive check. Normal-case JUnit is smoke **9 items**, nightly **11 items** (exhaustive 1 + random 1/3 + diagnostic 2 + mutation 4 + pass/fail judgment 1).

```sh
python3 examples/local-ecc/run.py --demo-bug 1 --out artifacts/ecc-intentional-failure
```

The command above injects a fault into the normal verification run as well. The expected outcome is a failure with `ECC_CORRECTION` and exit code 1.

## 5. Scope and References

On 2026-10-27, smoke/nightly, exhaustive checks, four types of mutations, two diagnostic cases, and six self-tests were confirmed locally using the Icarus Verilog 14.0 development version and Python 3.14.7.

Handles logical bit inversion for one codeword. Burst errors, interleaving, scrubbing, fault persistence, access to actual SRAM, and integration with interrupts and resets are out of scope. In a product, use the encoding, bit layout, and notification behavior specified for that product.

[Microchip EDAC Overview](https://onlinedocs.microchip.com/oxy/GUID-199548F4-607C-436B-80C7-E4F280C1CAD2-en-US-1/GUID-9565AA8F-AC23-457D-B9F3-C0A80C7AF292.html) also explains that SECDED means single-error correction and double-error detection. This example defines its own codeword length, bit layout, and flag and output behavior. It does not reproduce that product's EDAC.
