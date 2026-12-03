# Exhaustive and formal verification of 8b/10b encoding, decoding, and word alignment

[日本語](README.ja.md)

8b/10b encoding is a method that transmits 8-bit data as 10-bit encoded symbols. It balances the number of 0s and 1s to eliminate DC components and prevents long sequences of identical bits, enabling the receiver to extract the clock. This example is instructional material that verifies three circuits: the encoder, the decoder, and word alignment using commas, by checking the following items.

- Results of encoding all data symbols (256) and all control symbols (12) with both running disparities (the sign of the difference between 1s and 0s transmitted so far).
- Results of feeding all 1024 possible 10-bit combinations into the decoder with both disparities (accepted, disparity violation, code violation).
- Properties of the code sequence (number of 1s per code, cumulative difference, consecutive identical bits, positions where commas appear).
- Proof by induction that "decode(encode(x)) = x" and the reverse that "the codes accepted by the decoder are only those sent by the encoder."

Examples closer to the physical layer of serial communication are found in [Link with CRC, acknowledgments, and retransmission](../local-retry-link/README.md) (frames and retransmission) and [UART](../local-uart/README.md) (bit sampling). This is the first example that handles line codes themselves.

## Specification

Bit names follow convention. 8-bit data is `HGFEDCBA` (`A` is bit 0), 10-bit code is `abcdei fghj`, and `a` is sent first. In this example, the code is placed in `code[9:0]`, and `code[9]` is `a`. The codewords are written in binary in transmission order. The lower 5 bits (`EDCBA`, hereinafter x) are expanded to 6 bits, and the upper 3 bits (`HGF`, hereinafter y) are expanded to 4 bits. Data codes are written as `D.x.y`, and control codes as `K.x.y`.

### Encoder ([`enc_8b10b_comb.sv`](rtl/enc_8b10b_comb.sv), [`enc_8b10b.sv`](rtl/enc_8b10b.sv))

- In the cycle of `valid`, `code` is output from `data`, `k`, and the current disparity using a combinational circuit. Disparity `rd` (0 is negative, 1 is positive) becomes negative on reset and updates after the `valid` cycle.
- For the 6-bit part, the number of 1s is three (balanced), or four when negative and two when positive. Only `D.7` selectively uses `111000` and `000111` based on the disparity. The same logic applies to the 4-bit part, where `D.x.3` selectively uses `1100` and `0011`.
- The four-bit part of `D.x.7` is normally `1110` or `0001`. If combining it with the end of the six-bit part would produce five equal bits in a row, use `0111` or `1000` instead (x = 17, 18, or 20 for negative disparity, and 11, 13, or 14 for positive disparity).
- The control codes are `K.28.0` through `K.28.7` and `K.23.7`, `K.27.7`, `K.29.7`, `K.30.7`, totaling 12. For any other value with `k` asserted, set `k_err` to 1 and `code` to 0, and leave running disparity unchanged.

### Decoder ([`dec_8b10b_comb.sv`](rtl/dec_8b10b_comb.sv), [`dec_8b10b.sv`](rtl/dec_8b10b.sv))

- In the `valid` cycle, `data` and `k` and two violations are output by the combinational circuit from `code` and the current disparity.
- `code_err`: A code group the encoder never emits at either running disparity. Set `data` and `k` to 0.
- `disp_err`: A valid code group that the encoder may send only at the opposite running disparity. Decode the value.
- Update the disparity based on the number of 1s in the received 10 bits, regardless of whether it was accepted (6 or more is positive, 4 or less is negative, 5 is held).

The handling after a violation (how to update the disparity, setting `data` to 0) is the specification determined by this textbook.

### Word alignment ([`comma_align.sv`](rtl/comma_align.sv))

- Receives 1 bit per cycle (`bit_valid` when `bit_in`) If the first 7 bits of the most recent 10 bits are a comma (`0011111` or `1100000`), treat those 10 bits as a word boundary.
- After the boundary is determined, outputs `word` and a 1-cycle `word_valid` every 10 bits. If a comma is found at a position different from the current boundary, shift the boundary and output `realigned` for 1 cycle.
- While `align_en` is 0, ignore commas at positions different from the boundary.
- After reset, the receiver cannot recognize a comma until it has received at least 10 bits.

## Configuration and how to create expected values

The expected values are generated from [Python model](model.py) written in a style different from the RTL.

| | Form |
| --- | --- |
| Encoder RTL | A table listing the 6-bit and 4-bit codes for each value |
| Model encoding | Generate code groups by rule. With three ones, append a zero. With two, append a one. With one or four, use the designated pattern and its complement. Only the six exceptions are listed individually. |
| Decoder RTL | Decode the 6-bit and 4-bit groups separately. Accept the pair only if their disparities are consistent and the rules for alternate `.7` and control codes are satisfied. |
| Model decoding | Encode every data and control character at both running disparities with the model. Build a lookup table from each 10-bit code group to its character, then use it to decode. |

Both the RTL table and the model rules were written by the same person recalling the same well-known encoding. The two independent references are the following two types.

- **The three widely printed encodings**: `K.28.5` is `0011111010`/`1100000101`, `D.21.5` is `1010101010`, `D.10.2` is `0101010101`. The self-test cross-checks against the model.
- **Properties of the encoding table itself** checks that every codeword has four, five, or six ones. A codeword with more ones than zeros is used only when the running disparity is negative and reverses its sign. Each 10-bit codeword identifies at most one character. Across all character combinations, runs of identical bits never exceed five, and a comma occurs only at the beginning of `K.28.1`, `K.28.5`, or `K.28.7`. Self-tests verify all cases.

The testbench ([`linecode_tb.sv`](tb/linecode_tb.sv)) drives three circuits with one-clock-per-line vectors and compares all outputs to the model values every cycle using `!==`. Separately, there are two monitors that do not use the model. For the bit sequences sent by the encoder, there must be no more than five consecutive identical bits (`LC_RUN`), and the cumulative difference between 1s and 0s must remain within ±1 (`LC_DISPARITY`).

The configuration is one of `codec`. Execute fixed scenarios (4,549 lines) and random tests (smoke uses 1 seed, nightly uses 3 seeds).

## Requirements and goals

There are 7 requirements and 23 targets. All targets are reachable using only fixed scenarios; random tests are not relied upon for this (self-tests verify this).

| Requirement | Description | Goals |
| --- | --- | --- |
| `LC-ENCODE` | Encode all data codes and all control codes with both disparities. Control requests that are not control characters: `k_err` | All data × both disparities (512 cases), all control × both disparities (24 cases), invalid control requests (244 cases), hold during cycles without characters |
| `LC-BALANCE` | A run of bits equal to the sign disparity | Both forms of `D.7`, alternate `.7`, a run of five identical bits within one code group, and a run of five across two groups |
| `LC-DECODE` | Decode all 1024 codes with both disparities | 2048 cases, code violations, disparity violations |
| `LC-ERROR` | Handling of transmission errors | Single-bit inversion at all bit positions, continued decoding after a violation, delayed disparity violations |
| `LC-ALIGN` | Alignment by comma | No comma for less than 10 bits, first comma, both polarities, boundary comma, realignment, cycles without bits |
| `LC-ALIGN-ENABLE` | Stopping alignment | Ignoring commas while stopped, false comma that can appear after `K.28.7` |
| `LC-RESET` | Reset during operation | Initialization of disparity and alignment state |

If the encoder's running disparity differs from the one to be tested, send one unbalanced code (`D.3.0`) to reverse it. Set the decoder's running disparity by feeding it one code group with either six ones or four ones.

## What was learned from the encoding table

The self-test results were counted exhaustively.

- The encoder emits 464 distinct 10-bit codes. Of the balanced codes, 72 are used with both running disparities.
- For both disparities, the breakdown of the 1,024 possibilities is: 268 accepted, 196 disparity violations, and 560 code violations.
- **About one third of single-bit errors go undetected at the point where they occur.** Of the 5,360 possibilities (all characters × both disparities × 10-bit positions), there are 1,848 code violations and 1,592 disparity violations; the remaining 1,920 possibilities (about 36%) are accepted without error as a different character. All 1,920 possibilities shift the decoder's disparity relative to the encoder's. Therefore, they appear as disparity violations in subsequent codes, but it is not known which code contained the error. The fixed scenario includes one case where incorrect data passes without violation and a violation occurs three characters later.
- **Commas appear only after `K.28.7`, at positions shifted from the boundary.** Across every pair of characters, the only comma spanning two codewords starts at bit offset 5 in `K.28.7`, for example when the following character is `D.3.0`. The fixed scenario shows that if alignment is allowed, the boundary moves to an incorrect position when accepting this sequence, whereas if alignment is disabled, it does not move. This is the reason `K.28.7` is not used in normal communication.

## Deliberate implementation faults

| Mutation | Circuit | Description | Simulation label | Property for which formal verification finds a counterexample |
| --- | --- | --- | --- | --- |
| 1 | Encoder | Always use `111000` for `D.7` instead of selecting between encodings | `LC_CODE` | `ap_roundtrip` |
| 2 | Encoder | Do not use an alternative `.7` in place of `D.20.7` | `LC_CODE` | `ap_roundtrip` |
| 3 | Encoder | Disparity update ignores the 4-bit portion | `LC_ENC_RD` | `ap_rd_step` |
| 4 | Encoder | Do not use two's complement for `K.28.1`, `.2`, `.5`, and `.6` when negative | `LC_CODE` | `ap_roundtrip` |
| 5 | Decoder | Does not report disparity violations | `LC_DISP_ERR` | `ap_accept` |
| 6 | Decoder | Accepts an alternative `.7` after any data | `LC_CODE_ERR` | `ap_other` |
| 7 | Decoder | Do not update running disparity on a code violation | `LC_DEC_RD` | `ap_dec_rd` |
| 8 | Alignment | Do not treat `1100000` as a comma | `LC_WORD` | Out of scope |
| 9 | Alignment | Ignore `align_en` | `LC_WORD` | Out of scope |

The simulation detects all nine types with fixed scenarios. Executions with mutations are not counted in coverage.

## Formal verification

[`formal.py`](formal.py) uses [Common formal runner](../local-formal-common/README.md) to verify the properties of [`linecode_formal.sv`](linecode_formal.sv). The targets are the encoder and decoder, and do not include word alignment. There are 12 tasks.

| Task | Method | Description |
| --- | --- | --- |
| `codec-proof` | k-induction (depth 2) | Prove the eleven properties below without a depth bound for every character, both running disparities, and all character sequences, including idle cycles and reset. |
| `scenario-cover` | Reachability | Eight coverage targets: commas of both polarities, the positive form of `D.7`, alternate `.7`, five identical bits spanning two code groups, a false comma, a disparity violation, and a balanced code group that is rejected. |
| `detect-mutation1`〜`7` | Bounded. | For each mutation, an counterexample of the table property. |
| `forward-misses-mutation5`〜`7` | k-induction | Record that the forward property holds even when mutations are injected into the decoder. |

The properties are divided into two directions.

- **Forward (encoder to decoder)**:
  - `ap_roundtrip`: Decoding the encoder's output returns the original `data` and `k`, with no violations.
  - `ap_k_err`: `k_err` is asserted only when `k` is asserted for an input that is not a valid control character.
  - `ap_disparity` and `ap_rd_step`: A codeword contains four, five, or six ones. Six ones are possible only with negative running disparity and four only with positive running disparity. Disparity follows accordingly.
  - `ap_run`: No run of identical bits exceeds five, whether it lies within one code group or spans the boundary with the previous group.
  - `ap_comma`: Comma appears only at the beginning of the three control codes. A comma spanning two codes occurs only when the previous one is `K.28.7`.
- **Backward (any 10-bit → decoder → encoder)**: The harness places no constraints on inputs `free_code` and `free_rd`, so the property covers all 1,024 codewords at both running disparities.
  - `ap_accept`: The code accepted by the decoder without violation matches the result of encoding the decoded character with the same disparity.
  - `ap_other`: The code with a disparity violation matches the result of encoding with the opposite disparity.
  - `ap_dec_rd`: The decoder's disparity is determined solely by the number of 1s in the 10-bit code.

Two auxiliary properties are provided to prove the property spanning two codes by induction. `ai_previous` states that both the previous codeword saved by the harness and the encoder's current running disparity match the results of encoding the previous character. `ai_rd_equal` states that the disparities of the encoder and decoder match. Neither is an assumption; both are proven simultaneously as assertions. The only assumption is the reset at the first cycle (`as_initial_reset`).

Forward properties feed only the "code sent by the encoder" to the decoder. Therefore, even with mutations 5, 6, and 7 injected into the decoder, proofs relying solely on forward properties hold. These three tasks record that "even if round-trip is proven, it is unknown whether the decoder rejects extra codes." Backward properties and the simulation test of all 1024 codes verify this.

Mutation 6 can violate either `ap_accept` or `ap_other` depending on how the counterexample is chosen. Initially, the plan was to use the `ap_other` counterexample obtained on macOS, but in the 2026-11-21 Linux CI, the same fixed version of the tool selected a `ap_accept` counterexample, resulting in a failure as a counterexample of an unexpected property. Therefore, for mutation 6's task only, `ap_other` among the backward properties was enabled (`SIDE=3`), ensuring that the planned property is violated by any counterexample. The content of the tasks and properties for the others has not been changed.

## Run the example

```sh
# Simulation (Icarus Verilog)
python3 examples/local-linecode-8b10b/run.py --out /tmp/linecode-smoke
python3 examples/local-linecode-8b10b/run.py --profile nightly --out /tmp/linecode-nightly

# Formal (YoWASP version of Yosys/SBY, Z3). Run in the Python environment for formal verification.
python examples/local-linecode-8b10b/formal.py --out /tmp/linecode-formal

# Self-tests
python3 -m unittest discover -s examples/local-linecode-8b10b/tests
```

`--seed` sets the random start seed, `--iterations` sets the random length (default is smoke 400, nightly 3000. The number of lines is about four times that), and `--demo-bug 1..9` can be used to inject mutations into normal tests to verify they fail (exit code 1). The output directory retains `manifest.json`, per-case vectors/logs/waveforms, `coverage.json`, `summary.json`, and `junit.xml`. JUnit reports 12 simulation cases for smoke and 14 for nightly, and 12 formal cases. There are 21 self-tests.

## Verification scope and limitations

- The encoding table implements the 8b/10b scheme described by Widmer and Franaszek in their 1983 paper. The 1000BASE-X clause of IEEE 802.3 contains the same table. The table in this example was written from the encoding rules and from memory, without consulting the published table. The tables and clause numbers in the papers and standards are **Not cross-checked**. The external references are limited to the three encodings listed above and the properties of the encoding table. This is not a verification of compliance with the standard.
- The decoder's behavior after a violation (disparity update, output values) is specified by this instructional material. Not cross-checked against the standard's receiver-side rules.
- Word alignment is the minimal method that determines boundaries upon finding a single comma. The example excludes repeated confirmation of alignment, loss-of-sync detection, and resynchronization based on a code-violation count.
- The entire receive path connecting the alignment circuit and the decoder (from serial bits to characters) is not verified as a single test. The encoder-to-decoder path is verified on a word basis, and alignment is verified on a bit basis, separately.
- Formal verification covers only the encoder and the decoder. Only simulation detects mutations 8 and 9 in the 8b/10b alignment circuit.
- Serializers, clock recovery, bit error rate, combinations with scramblers, and other line codes such as 64b/66b are out of scope.
- It is a single-clock, synchronous-reset circuit.

## Verification record

On 2026-11-21, I verified with macOS arm64, Python 3.13 (formal is 3.14), Icarus Verilog 14.0 development version, YoWASP version Yosys 0.70 and SBY, and Z3 4.15.3.

- Simulation: smoke (seeds 17, 3, 5) and nightly (seeds 17 to 19) passed, and all 23 targets were reached. Nightly is executed with the command limit (`--timeout 60`) passed by the integration runner. `--demo-bug 3` returned exit code 1.
- All 12 formal tasks produced the expected outcomes: one proof, one reachability witness, seven counterexamples, and three cases where the forward-only proof still passed. Under high load overlapping with other executions, the proof took about 60 seconds and the total about 5 minutes. The time under no-load conditions has not been measured.
- Self-test: 21 items passed (including tests using Icarus and formal tools).
- The 5 RTL modules had 0 warnings for all mutations 0–9 using `--lint-only --Wall` in Verilator 5.052. `check_tb_races.py` had 0 candidates for this example.
- We added 13 small errors to a working copy of the RTL, in addition to the existing mutations, and ran the smoke test. Four were in the encoder, four in the decoder, three in alignment, and two in the disparity registers. Initially, 12 failed in the fixed scenario, and 1 (an error detecting a comma when the receiver had 9 bits) remained passing. This was because there was no scenario providing 9 bits that would look like a comma when combined with the 0s introduced by reset immediately after reset. This scenario and the target `align/needs-ten-bits` were added to the fixed scenario, and it was confirmed that all 13 failed in the fixed scenario.
- During development, using `case` inside `always @*` for the combinational lookup table caused Icarus to produce an X code for the first character after reset (value 0). This is believed to be because the input did not change from time 0, and the block was never evaluated. Converted the table into a function for use with `assign`, and X no longer appears.

This example has not been run on Linux or with kirimasim. Execution via the integration runner (`tools/run_regression.py`) has not been performed because it predates registration.
