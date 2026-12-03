# Checking a synthesizable self-checking testbench at RTL and post-synthesis

[日本語](README.ja.md)

In FPGA prototyping and hardware evaluation, simulation testbenches cannot be used. This example is a "synthesizable testbench" in which stimulus generation, response compression, and pass/fail determination are all written in RTL. An LFSR provides stimulus to a small ALU, a MISR compresses all responses into a 16-bit signature, and a comparator converts the final signature into a 1-bit pass/fail result. It has no delays, file operations, or `$display`, so the same description can be used for both simulation and FPGA.

There are three things to verify.

- **It is synthesizable and the structure is preserved**: Synthesize to generic gates with Yosys and verify that the number of flip-flops exactly matches the number of registers in the design. Circuits that are not observed are removed during synthesis; if the count decreases, it means part of the testbench is not present on the hardware.
- **The same results must be obtained with the netlist**: Simulate the synthesized netlist using the same testbench and expected values as the RTL.
- **What is observable and what is not**: In hardware, it is often the case that only pass/fail bits are observable. Distinguish between the "on-chip observability" of only pass/fail and the "full observability" that includes stimulus, response, and signature, and show cases where errors become invisible due to signature aliasing.

On FPGAs, emulators, and actual chips, nothing is executed. The differences between simulation and evaluation of prototypes and actual chips are summarized in [Prototyping and post-silicon validation](../../docs/method/prototyping-and-post-silicon.md). [LBIST example](../local-lbist/README.md) handles LBIST for manufacturing tests. This example focuses on self-checking during prototype verification. It adds post-synthesis netlist checks, compares two levels of observability, and calculates the probability of signature aliasing by counting error patterns.

An advanced tutorial for connecting this self-checking circuit to the top-level design for iCE40 is available at [FPGA implementation and hardware validation on iCEBreaker (dedicated CI; hardware validation is unconfirmed)](../manual-fpga-icebreaker/README.md).

## Specification

| Component | Behavior |
| --- | --- |
| LFSR (16-bit) | With right shift, the new bit 15 is the exclusive OR of bits 0, 2, 3, and 5 (x^16 + x^14 + x^13 + x^11 + 1). Cycle through all 65,535 nonzero states. Starts from seed `SEED` at each start, advancing by one for each pattern |
| ALU (test target) | Inputs are `a = lfsr[7:0]`, `b = lfsr[15:8]`, and `op = {lfsr[12], lfsr[3]}`. Opcode 0 adds. Opcode 1 subtracts, with a set carry bit indicating no borrow. Opcodes 2 and 3 perform AND and XOR, respectively, with carry zero. Store the 9-bit result `{carry, value}` into a register. |
| MISR (16-bit) | Shift left, and when bit 15 is output, return `0x1021` and add the 9-bit response to the lower bits. Initial value is 0 |
| Control | Start with idle `start`. Apply `PATTERNS` patterns one per clock, with the ALU result entering the signature one clock later. Assert `done` on the clock following the last response, and assert `pass` only when the final signature matches `GOLDEN`. Ignore `start` during `busy`. Reset returns everything to 0. |

`fault_xor` is an input for verification that introduces errors into the ALU response. Connect to 0 in the actual hardware.

There are two configurations.

| Configuration | Items to execute | Number of patterns | Type | Expected signature |
| --- | --- | --- | --- | --- |
| `rtl-p64` | RTL | 64 | `0xace1` | `0xdca2` |
| `netlist-p40` | Netlist synthesized with Yosys | 40 | `0x1d2b` | `0x38d0` |

The expected signature is computed by the runner from the Python model and passed as parameter `GOLDEN` to the RTL, or to `chparam` before synthesis.

## Synthesis and structural verification

In `netlist-p40`, create the netlist for each mutation using the following procedure.

1. Determine the number of patterns, type, expected signature, and mutation in `chparam`.
2. In `synth -flatten`, flatten to generic gates, remove initial values, and retain only `$_DFF_P_` without reset (synchronous reset becomes the preceding logic).
3. Check that the number of `$_DFF_P_` cells in `stat` equals 16 for the LFSR, 16 for the signature, nine for the ALU result, the bit length of `PATTERNS` for the pattern counter, and four for control (`busy`, `done`, `pass`, and response capture). For 40 patterns, there are 51.
4. If they do not match, fail the build (all cases of that netlist become errors and do not pass).

The self-test synthesizes a copy rewritten so that the signature is not connected to the output, verifies that Yosys removes the signature register, and confirms that this build is rejected.

In simulation, the netlist and Yosys's `simcells.v` are run with the same testbench. Since the parameters determined by synthesis are not in the netlist, the testbench switches to a parameter-less connection in `generate`.

## Independent expected results

`model.py` is a model that rewrites the specification as a "list".

- The stimulus is a list of LFSR states starting from the seed. The response is a list of ALU results for each state, and the signature is the value obtained by concatenating the list in order.
- Calculate the expected value at each clock from the number of clocks elapsed since start. The reference model does not reproduce the circuit's counters or capture flags.
- The expected signature `GOLDEN` is also generated from this model. The self-test cross-checks the ALU integer operations and signature calculation using a different implementation.

The testbench provides inputs for each row and compares the outputs before the edge. All judgments are based on bit-wise matching.

| Visible indication | Items to compare | Failure label |
| --- | --- | --- |
| Both | `busy`, `done`, and `pass` must not be unknown. | `ST_X` |
| Both | `busy` and `done` | `ST_DONE` |
| Both | `pass` | `ST_PASS` |
| Only full observability. | The LFSR value, response, and signature, including checks that they contain no unknown values | `ST_STIMULUS`, `ST_RESPONSE`, `ST_SIGNATURE` |

## Stimulus

- **`scenario`**: In all observability modes, pass through start, `start` between `busy`, restart after completion, reset during execution, and reset after completion. Then, using on-chip observability, pass through error-free execution, execution with one error, and execution with two unrelated errors, before returning to full observability. All targets are reached with only this fixed scenario.
- **`random-seed*`**: From the seed, mix full observability execution, mid-execution reset, and error-bearing execution in on-chip observability (error count, position, and value are random). Smoke has 4 operations; nightly has 12 operations × 3 seeds.

## Requirements and goals

5 requirements and 14 objectives (`requirements.json`).

| Requirement | Goals |
| --- | --- |
| `ST-STIMULUS` | All four ALU operations appear. |
| `ST-SIGNATURE` | Responses with the carry bit set, and feedback from the signature's most significant bit |
| `ST-VERDICT` | Pass for error-free execution, fail for error-injected execution. |
| `ST-CONTROL` | `start` during `busy`, restart after completion, and reset both during execution and after completion |
| `ST-VIEW` | On-chip observability and full observability. |

## Deliberate implementation faults

| Mutation | Description | scheduled label |
| --- | --- | --- |
| 1 | Forget the `+1` for subtraction. | `ST_RESPONSE` |
| 2 | Drive the AND operation's carry output from the adder carry | `ST_RESPONSE` |
| 3 | The selection between AND and XOR is swapped | `ST_RESPONSE` |
| 4 | The LFSR feedback position is shifted by one | `ST_STIMULUS` |
| 5 | The carry bit of the response is not included in the signature | `ST_SIGNATURE` |
| 6 | The number of patterns is counted as one less | `ST_DONE` |
| 7 | Pass/fail is determined by the signature before the final response is included | `ST_PASS` |

All mutations are detected with the expected labels for both configurations in `scenario`. In the netlist configuration, the RTL with mutations is re-synthesized and executed.

Additionally, there are three cases that differentiate the visibility.

- **`detect-mutation1-chip-view`**: Executes mutation 1 (ALU error) using only on-chip observability. The response is not observable, but the signature changes, so `pass` becomes 0 and it is found with `ST_PASS`.
- **`detect-aliasing-full-view`**: Corrupt two responses such that their errors cancel in the signature (see below). With all observability points, the first erroneous response causes `ST_RESPONSE`.
- **`survive-aliasing-chip-view`**: Executes the same error using on-chip observability. The final signature matches the expected value, and `pass` becomes 1. A diagnostic to verify that it ends with a pass.

## Signature aliasing

One step of the MISR adds the response to a reversible linear mapping. Consequently, **If there is only one error, the final signature must change**. Self-test verifies that the signature changes for representative error values (1, 2, `0x100`) at all pattern positions in both configurations, and for all values from 1 to 511 at the first and last positions.

Two or more errors may cancel each other out. After one step, the first error `e` becomes `fold(e, 0)`. If the next response differs by exactly that value, the difference returns to 0. In this example, `e = 0x0a5`; the next error is `0x14a` (`model.cancelling_fault`). If `e` causes the difference to extend into bit 10 (for example, `0x1ff`), one response cannot cancel it out.

If all error patterns occur with equal likelihood, the aliasing ratio is determined by counting. With an n-bit signature and m total input bits (response width × number of patterns), among the 2^m − 1 non-zero error patterns, the number that do not change the signature is 2^(m−n) − 1. The ratio is approximately 2^−n, which is about 1.5×10^−5 for the 16-bit example. The self-test counts all patterns with a 4-bit MISR: 1-bit × 8 times, 2-bit × 6 times, and 3-bit × 4 times, and verifies that the results exactly match this formula (e.g., for 1-bit × 8 times, 15 out of 255 patterns).

This ratio is the value under the assumption that error patterns occur uniformly. Actual faults produce specific patterns, so do not estimate the detection probability using this ratio. The property that a single error is always detected is more practical.

## Run the example

```sh
python3 examples/local-synth-testbench/run.py --out artifacts/local-synth-testbench-smoke
python3 examples/local-synth-testbench/run.py --profile nightly --out artifacts/local-synth-testbench-nightly
python3 -m unittest discover -s examples/local-synth-testbench/tests
```

The required tools are Icarus Verilog and the YoWASP version of Yosys (`--yosys`, default is `yowasp-yosys`). `simcells.v` is searched for from the Yosys installation location, and can also be specified with `--cell-library`. Configuration can be narrowed down with `--configuration`. `--demo-bug 1` to `7` introduce mutations into normal cases and verify that the exit code becomes 1.

The output is in the format of [Shared runner](../local-common/README.md). In the netlist configuration, `netlist.v`, `synthesis.log`, and `stat.txt` remain in the directory for each mutation, and the number of flip-flops is recorded in the `preparation` section of `builds.json`. Across two configurations, JUnit reports 26 smoke cases and 30 nightly cases. Per configuration, these comprise one directed case, one random case in smoke or three in nightly, nine mutation detections, one diagnostic, and one coverage-goal check.

There are 13 self-tests. The self-tests check the LFSR period, agreement between the ALU and integer arithmetic, coverage of every operation and carry in each configuration, an independent signature calculation, guaranteed detection of a single error, two errors that cancel, and exhaustive enumeration of a four-bit MISR. They also check case and flip-flop counts, structural verdicts, execution of all configurations with evidence and `--demo-bug`, seed reproducibility, and rejection of a synthesis result that eliminates the signature. If Icarus or Yosys is not found, it fails without skipping.

## Verification scope and limitations

- Synthesis is limited to Yosys's generic gates. Synthesis, placement and routing, timing, and board-level operation with FPGA tools have not been verified.
- Structural verification is limited to matching the number of flip-flops. Errors where part of the combinational logic becomes a constant and disappears are not found by counts (they are found by netlist simulation).
- When used on hardware, separate connections are required, such as outputting `done` and `pass` to LEDs or pins, and extracting signatures via debug reads. This example has no higher-level counterpart.
- The ratio of aliases is a count under the assumption of uniform errors. Detection probabilities per fault model are not addressed.
- It does not test all ALU inputs. It only covers all operations and carries within the range of 40 to 64 patterns.

## Verification record

On 2026-11-21, smoke (seed 17, 3) and nightly (`--timeout 60`, approx. 21 seconds) passed with Python 3.13, Icarus Verilog 14.0 development version, and YoWASP version Yosys 0.70, and both configurations reached all 14/14 targets. In the netlist configuration, the flip-flop count was 51 as expected in all 8 synthesis runs (mutations 0 through 7). One synthesis takes approximately 4 seconds. All 13 self-tests also passed. RTL with Verilator 5.052 `--lint-only --Wall` had zero warnings in configurations with mutations 0 through 7 and `PATTERNS=40`.

Eleven out-of-plan errors were injected into the working copy of the RTL, and 10 of them failed the smoke test.

| Fault | First failing check |
| --- | --- |
| Discard carry from addition | `ST_RESPONSE` |
| Invert carry from subtraction | `ST_RESPONSE` |
| Set signature polynomial to `0x1023` | `ST_SIGNATURE` |
| Add response to upper part of signature | `ST_SIGNATURE` |
| Do not clear signature at start | `ST_SIGNATURE` |
| Do not clear `pass` at start | `ST_PASS` |
| Do not clear `done` on reset | `ST_X` (value never determined after power-on) |
| Swap the bits that select the operation | `ST_RESPONSE` |
| Run the LFSR in reverse | `ST_STIMULUS` |
| Narrow the pattern counter by 1 bit | `ST_STIMULUS` |
| Set the response capture flag to 1 always | Remains passing. `busy` is 1 from the start except for the first clock, and returns to 0 on start, so there is no difference in operation |
