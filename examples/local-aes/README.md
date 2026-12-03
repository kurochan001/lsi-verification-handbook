# Verifying an AES-128 core with published vectors, an independent model, constant latency, and zeroization

[日本語](README.ja.md)

This is a learning material to verify the AES-128 encryption core from the following four perspectives.

- **Value**: The ciphertext matches the published example in the appendix to FIPS 197 and the output of an independent model written using only the standard library.
- **Time**: The number of clocks from acceptance to result and the sequence of visible signals (ready, busy, out_valid, and progress) are independent of the key and data.
- **Erasure**: The state, round key, and round constant are 0 after cancellation (cancel), reset, or acceptance of the result.
- **Output gating**: While there is no result, the output pins never expose an intermediate state.

Time and erasure are verified not only by simulation but also by formal proofs comparing two replicas (self-composition).

**Out of scope**: Does not address resistance to side channels such as power and electromagnetic waves, countermeasures against fault injection attacks, or masking. The 'constant time' verified here refers to the clock-unit property of digital pins. This example makes no claim of certification or conformance. Decryption, AES-192, and AES-256 are not addressed.

## Specification

| Pins | Direction | Meaning |
| --- | --- | --- |
| `clk`, `rst_n` | Input | Clock and synchronous reset (active low) |
| `start`, `key[127:0]`, `block[127:0]` | Input | If `start` is 1 on the `ready` clock, `key` and `block` are accepted |
| `cancel` | Input | Cancel and clear at any time during processing, result holding, or waiting. If the same clock as `start`, `cancel` takes priority |
| `out_ready` | Input | The clock for receiving the result |
| `ready` | Output | Accepted (not during processing or result holding) |
| `busy`, `progress[3:0]` | Output | During processing and the round number (1 to 10. Waiting and holding are 0). Both are public information |
| `out_valid`, `out_block[127:0]` | Output | The result and the ciphertext. While `out_valid` is 0, `out_block` is 0 |

The byte order follows FIPS 197. In the 128-bit value, byte `i` occupies bits `[127-8i -: 8]`, and byte `4c+r` is in column `c`, row `r`.

- **Time**: Takes in `block ^ key` and the key on the accepted clock, and processes one round per clock for the subsequent 10 clocks. Advance the round key by one on that clock. Counting the acceptance clock as the first, `out_valid` goes high on the 11th clock and remains high until `out_ready`. Accept the next input starting from the clock after the one on which the input was received.
- **Erasure**: In the final round, set the round key and round constant to 0. On the clock on which the result is received, also set the state to 0. Both `cancel` and reset clear all three to 0. An idle core retains no data, not even a single bit.
- Even if `key` and `block` change during processing, calculations use the accepted values. Ignore `start` during processing and holding.

## Configuration

| File | Description |
| --- | --- |
| [`rtl/aes128_core.sv`](rtl/aes128_core.sv) | Core (1 module). Mutation is the `MUTATION` parameter. In `` `ifdef FORMAL ``, proof auxiliary invariants and datapath abstraction |
| [`model.py`](model.py) | An independent model written solely with the standard library, and example values from FIPS 197 |
| [`run.py`](run.py) | Plugin for the common simulation runner. Timing diagram of public signals (`Plan`), fixed scenario, random |
| [`tb/aes_tb.sv`](tb/aes_tb.sv) | Testbench that performs per-clock comparison and verification of clearing with per-row input and expected values. |
| [`formal.py`](formal.py), [`aes_ct_formal.sv`](aes_ct_formal.sv) | Self-synthesis proof. Plugin for the common formal runner. |
| [`requirements.json`](requirements.json) | 6 requirements and 22 targets |
| [`tests/test_example.py`](tests/test_example.py) | 13 self-tests. |

## How to run

```sh
python3 examples/local-aes/run.py --out artifacts/aes-smoke
python3 examples/local-aes/run.py --profile nightly --out artifacts/aes-nightly
python3 examples/local-aes/run.py --demo-bug 1 --out artifacts/aes-demo   # Exit code 1.
artifacts/toolchains/formal-venv/bin/python examples/local-aes/formal.py --out artifacts/aes-formal
python3 -m unittest discover -s examples/local-aes/tests
```

The formal environment is the same as [Common formal runner](../local-formal-common/README.md).

## How to derive expected results

The expected values are divided into three layers.

1. **Public examples**: Only a few examples from the appendix of FIPS 197 (2001 edition) are used. The encryption example in Appendix B, the AES-128 example in Appendix C.1, the key expansion example in Appendix A.1 (keys for the 1st and 10th rounds), and the S-box example in Section 5.1.1 ({53}→{ed}). The appendix and section numbers are from memory and have not been cross-checked against the main text. The values are verified by having the following independent models produce the same values.
2. **Independent model** ([`model.py`](model.py)) uses a different implementation from the circuit.

   | Part | Model | Circuit |
   | --- | --- | --- |
   | S-box | A table obtained by exhaustive search for the inverse in GF(2^8) and calculating the affine transformation as a bitwise expression | Computing the 254th power as a product of powers, and the exclusive OR of rotated copies |
   | ShiftRows and MixColumns | The 4x4 table of `[row][column]` and multiplication in a general field | Bit extraction and `xtime` |
   | Key expansion | Compute all 44 words in advance | Compute one round key per clock cycle |

   The self-test also verifies that the S-box is recomputed in Python using the same 254th-power method as the circuit, and that it matches the model table.
3. **Timing table of public signals** (`run.py`'s `Plan`): Without looking at the key or data, generate the expected values for `ready`, `busy`, `out_valid`, and `progress`. Since the testbench compares the core to this timing table every clock cycle, it verifies that the control sequence is identical for any input. The self-test verifies that two timing tables with different keys and data for the same public input match in the control sequence but differ in the ciphertext sequence.

## Requirements and goals

| Requirement | Description | Goals |
| --- | --- | --- |
| AES-VECTORS | Ciphertext from the appendix example of FIPS 197 | Results from Appendix B and Appendix C.1 |
| AES-DATA | Ciphertext identical to the model for any key and block | All-zero and all-one keys and blocks |
| AES-TIME | Time and control sequences independent of key and data | Result after 11 clocks, changes in input during processing |
| AES-FLOW | Accept, ignore, hold, continuous | Idle standby, processing and `start`, hold, accept on the next clock after receipt |
| AES-CANCEL | Processing, holding, standby `cancel`, and reset | 4 scenarios of `cancel`, 2 scenarios of reset |
| AES-ZERO | Erasure during waiting and holding | Erasure after `cancel`, reset, and result reception |

Reaches all 22 targets using only the fixed scenario (184 lines). Randomly mixes `start`, input changes, holding, `cancel`, and reset during processing, using uniform 128-bit keys and blocks. smoke is 12 operations × 1 seed, nightly is 60 operations × 3 seeds.

## Judgment labels

| Label | Verdict |
| --- | --- |
| `AES_TIMING` | Control signals differ from the timing chart during processing of accepted operations or at the clock of the first result. or the result is not 11 clocks |
| `AES_FLOW` | at other clocks, the control signals differ from the timing table |
| `AES_ZERO` | during wait, any of the state, round key, or round constant is non-zero or during hold, the round key or round constant is non-zero (the testbench reads the core's internal registers) |
| `AES_LEAK` | `out_valid` is 0 but `out_block` is not 0 |
| `AES_DATA` | the ciphertext at the result clock differs from the model |

all comparisons are performed using `!==`, and X is a failure

## Mutation

| ID | Fault | scheduled label | Formal verification |
| --- | --- | --- | --- |
| 1 | Finish an all-zero block in 5 rounds (data-dependent timing) | `AES_TIMING` | Counterexample for `ap_timing` |
| 2 | `cancel` does not clear the round key | `AES_ZERO` | Counterexample for `ai_idle_clear` |
| 3 | Reset does not clear the state | `AES_ZERO` | Counterexample for `ai_idle_clear` |
| 4 | Outputs state to `out_block` during processing | `AES_LEAK` | Counterexample for `ai_gate` |
| 5 | One element of the S-box ({53}) is different | `AES_DATA` | Out of scope |
| 6 | The direction of ShiftRows is reversed | `AES_DATA` | Out of scope |
| 7 | One of the MixColumns coefficients is 1 instead of 3 | `AES_DATA` | Out of scope |
| 8 | Double the round constant without reduction (incorrect starting at round 9) | `AES_DATA` | Out of scope |
| 9 | Perform MixColumns in the final round | `AES_DATA` | Out of scope |

All nine types are detected with the expected labels in the fixed scenario.

- **Mutation 1 is not found with random inputs**: The uniformly sampled 128-bit blocks in the random run never include an all-zero block. The plan includes a diagnostic (`random-misses-mutation1`) that runs mutation 1 with random inputs only and verifies it passes. The fixed scenario detects the fault because it includes an all-zero block. The formal check searches across all inputs for a counterexample without requiring a handpicked input value.
- **Mutation 8** computes the round constant following 0x80 incorrectly, so only the round 9 and 10 keys differ.

## Formal: Comparison of two replicas

[`aes_ct_formal.sv`](aes_ct_formal.sv) provides the same public inputs (`rst_n`, `start`, `cancel`, `out_ready`) to both cores, and sets the key and block arbitrarily and independently.

- **`ap_timing`**: `ready`, `busy`, `out_valid`, and `progress` match at all clocks.
- **Auxiliary invariants within the core**:
  - `ai_round`: The number of rounds is 10 or less.
  - `ai_idle_clear`: During the wait state, the state, round key, and round constant are zero.
  - `ai_valid_clear`: During hold, the round key and round constant are 0, and the round is 0.
  - `ai_gate`: If `out_valid` is 0, then `out_block` is 0.

  Prove it as an assertion, not as an assumption.
- **Abstraction of the data path**: For the proof, replace the results of the round calculation and key expansion with arbitrary values on every clock (`anyseq` inside `` `ifdef FORMAL ``). With this replacement, the property becomes a stronger claim than the actual circuit: it holds for any data path. In the version retaining the data path, the inductive step did not finish even after exceeding 1 minute. The ciphertext value is excluded from this proof; simulation compares it with the model.

| Task | Method | Result |
| --- | --- | --- |
| `constant-time-proof` | k-induction (depth 3) | Proven |
| `scenario-cover` | Reachability (depth 16) | Reached four targets: producing a result, `cancel` during processing, holding the result, and accepting new input on the clock after the result is taken. |
| `detect-mutation1`〜`4` | Bounded verification (depth 16) | Counterexample to the expected property |
| `timing-proof-misses-mutation7` | k-induction | Proven (the timing proof does not expose the incorrect value) |

The proof depth is 3. Since invariants in the core are checked from the second clock, one extra step is required. The common formal runner accepts values 1 through 4 for `--demo-bug`. Each selects a mutation that must make the proof fail in this example.

## Additional injected faults

In addition to existing mutations, 12 small errors were introduced into the working copy of the RTL, and smoke was executed.

| Fault | Smoke results |
| --- | --- |
| `xtime` has a different reduction constant | `AES_DATA` |
| `ready` does not observe hold | `AES_TIMING` (due to clock mismatch with the first result) |
| Do not clear the state even after receiving the result | `AES_ZERO` |
| The final round decision is 9 | `AES_TIMING` |
| Do not clear the round constant at the end | `AES_ZERO` |
| One bit of the accepted key is different | `AES_DATA` |
| Omit RotWord | `AES_DATA` |
| Omit the initial AddRoundKey | `AES_DATA` |
| Ignore the `cancel` being held | `AES_FLOW` (fixed scenario) |
| One coefficient in the fourth row of MixColumns is incorrect | `AES_DATA` |
| `progress` is shifted by one | `AES_TIMING` |
| Build the gate for `out_block` using `busy` instead of `out_valid` | Still passes |

11 items failed with the fixed scenario The last item is an error that does not cause a difference in operation During the wait state, the state is 0, so even if `busy` outputs the state, `out_block` remains 0 As long as the erasure is correct, the operation is the same; if the erasure is incorrect, `AES_ZERO` will detect the error

## Verification scope and limitations

- Encryption only Does not handle decryption, AES-192, AES-256, or other operating modes (CBC, CTR, GCM, etc.). Supports only a configuration of one round per clock.
- Does not cover resistance to side channels (power, electromagnetic waves) or countermeasures against fault injection attacks. Constant time here is measured in clock cycles at the interface. It establishes no data-independence property for combinational delay or current draw.
- Erasure applies to the registers of this core. Does not handle external wiring or the memory on the side driving the inputs of `key` and `block`.
- Formal proofs are in an abstracted form of the data path. We checked the ciphertext for the supplied inputs against published examples and an independent model. This is not a proof for all inputs.
- The model and circuit are written by the same person using the same interpretation of the standard. The external reference is limited to the example values in the appendix of FIPS 197. The main text and appendix numbers of FIPS 197 have not been cross-checked. Compatibility with the 2023 revised edition has not been verified.
- It has not been executed via Linux, kirimasim, or the integrated runner.

## Verification record

On 2026-11-21, the following were verified on macOS with Python 3.13, Icarus Verilog 14.0 development version, Verilator 5.052 (lint), YoWASP version Yosys 0.70 and SBY, and Z3 4.15.3.

- smoke (seed 17, 3, 100): 13 JUnit tests, 22/22 targets, 9 mutation types detected with expected labels, 1 diagnosis passed. Approximately 3 seconds.
- nightly (`--timeout 60`): 15 JUnit tests. Approximately 11 seconds.
- Seven formal tasks: as shown in the table above. Each task took 20–30 seconds, about 3–4 minutes in total, while other runs were active.
- 13 self-tests.
- Verilator `--lint-only --Wall` reported zero lint warnings in all ten configurations of the mutation parameter, 0 through 9. In the initial version where signal names were `abort`, a warning (`SYMRSVDWORD`) was issued because the names were the same as general C++ keywords, so they were changed to `cancel`.
- 12 additional injected errors: as shown in the table above.
