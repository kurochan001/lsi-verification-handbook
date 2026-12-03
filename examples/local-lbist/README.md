# Verifying LBIST pseudorandom stimulus, signature compaction, and aliasing

[日本語](README.ja.md)

This is a teaching example that connects an 8-bit LFSR PRPG and an 8-bit MISR to a small combinational circuit with 4 inputs and 4 outputs. Check the 16- and 32-pattern runs, signature comparison, start, completion and abort, and isolation of normal outputs. From [DFT verification procedure](../../docs/method/dft-verification.md), you can also confirm the differences in roles from [Internal scan and ATPG](../local-scan-atpg/README.md), [MBIST](../local-mbist/README.md), and [JTAG](../local-jtag-tap/README.md).

This example is a simplified parallel LBIST that directly applies patterns to a combinational circuit. This is not an example that implements scan insertion or shift/capture clock control. The concepts of preparation/termination sequences and signature verification found in product LBIST refer to [TI's LBIST documentation](https://software-dl.ti.com/mcu-plus-sdk/esd/AM243X/10_01_00_32/exports/docs/api_guide_am243x/SDL_LBIST_PAGE.html). Product registers and circuits are not reproduced.

## 1. Stimulus and response flow

```mermaid
flowchart LR
  accTitle: Stimulus and signature of small-scale parallel LBIST
  accDescr: Drive the combinational circuit with a PRPG using a non-zero seed, and compress the 4-bit actual response into a MISR. The control circuit manages the specified number of patterns and signature comparison upon completion.
  P["8-bit PRPG<br/>Nonzero seed"] --> D["Four inputs and four outputs<br/>Combinational DUT"]
  D --> M["8-bit MISR<br/>Compact the actual responses"]
  M --> R["After the specified number of iterations<br/>Compare with the expected signature"]
```

- PRPG update is `{q[6:0], q[7]^q[5]^q[4]^q[3]}`. Provide the lower 4 bits to the DUT. The generator cycles through 255 nonzero states. Zero is rejected as an initial state because the generator cannot leave it.
- MISR update is `((s << 1) & 0xff) ^ (s[7] ? 0x1d : 0) ^ response`. Parallelize the 4 response bits into the lower 4 bits. The initial signature is 0.
- For each busy cycle, provide the pre-update PRPG to the DUT and incorporate its response into the signature. Compare the next signature, which includes the final response, with the expected signature held at start.
- Even with the same polynomial, the signature changes if the bit order, initial value, input position, or number of updates differ. This is the expected value for circuits using only this definition.

The independent Python model represents the DUT by a truth table covering 16 input patterns and the PRPG and MISR by lists of bits. It does not map intermediate RTL wires; instead, it cross-checks the response, PRPG, signature, and acceptance count every cycle. The expected signature for seed 1 is `0x62` for 16 patterns and `0x04` for 32 patterns.

## 2. Control and test mode contract

| Condition | Expected behavior |
| --- | --- |
| start with test_mode=0 | Do not start. Returns functional output for normal input |
| test_mode=1, idle, start with non-zero seed | Holds the seed and expected signature, with busy=1 Clears the signature, count, and previous results |
| Start with zero seed | Do not start. seed_error=1. Cleared by the next normal start |
| Start and setting changes during busy | Maintains progress without changing the held seed or expected signature |
| Capture responses for the specified number of times | busy=0, done=1. Compare the signature including the last response and set failed |
| After completion, until the next start | Retain done, signature, failed, and count |
| Reset and deassert test_mode during execution | Abort incomplete tests and clear done, signature, and status Do not count aborts as passed completions |
| test_mode=1 | Isolate normal outputs to 0 When released, it returns to the combinational output of normal inputs. |

The reset is an active-low synchronous reset. The number of patterns is fixed by configuration, and counting starts from 16 or 32 cycles after the start. The normal/test input selector is digital. Clock switching and physical glitches are outside the check.

<a id="3-故障とエイリアシング"></a>

## 3. Faults and Aliasing

Inject sa0/sa1 for each of the specified 4 outputs, totaling 8 single stuck-at faults. With seed 1 in both configurations, confirm that the final signature differs from the fault-free case and that the RTL failed flag is set. `COUNT detected_faults=8` is the value obtained by counting the actual failed instances at completion for each fault ID. The target is these eight; it is not a fault set enumerating all internal nodes, terminals, wires, and scan cells.

In another diagnostic case, only bit 0 of the first response and bit 1 of the next response are inverted. In this MISR, the first difference `0x01` becomes `0x02` in the next update, canceling out the second difference `0x02`. **The responses differ twice, yet the final signature matches, resulting in failed=0.** is recorded as a diagnostic case where aliasing was reproduced by confirming both the two differing response differences and the final signature in the RTL.

These two inversions constitute a limited response error model, distinct from the eight permanent stuck-at faults. Observations from the diagnostic case are not added to the 17 targets of the normal case. Do not interpret `failed=0` as 'no faults' or '100% detection rate for manufacturing faults'. Aliasing probability is also not evaluated from this example.

`fault_*` and `response_xor` are fault injection ports for verification only. This does not demonstrate the test access method for actual chips or the ability to inject arbitrary faults on actual hardware.

## 4. Confirmation of execution and detection capability

Use Python 3.10 or later, `iverilog` and `vvp` of Icarus Verilog, and run at the repository root. Use a new output directory for each run.

```sh
python3 examples/local-lbist/run.py --out artifacts/lbist-smoke
python3 examples/local-lbist/run.py --profile nightly --out artifacts/lbist-nightly
python3 tools/run_regression.py --example local-lbist --out artifacts/lbist-campaign
python3 -m unittest discover -s examples/local-lbist/tests -v
```

| Mutation | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | Do not advance the PRPG. | `LBIST_SEQUENCE` |
| 2 | Insert an extra 1 bit into the MISR update. | `LBIST_SIGNATURE` |
| 3 | Completes one pattern earlier. | `LBIST_CONTROL` |
| 4 | Do not set failed even if the signature does not match | `LBIST_RESULT` |

Include three fault-free seeds, an incorrect expected signature, eight faults, restarts and configuration changes during execution, and mid-execution abortion and re-execution in the normal fixed cases. The random interval runs the test four additional times, and nightly runs it 20 times × 3 seeds. `--iterations` is this additional test count. Do not reduce the fixed cases and diagnostics.

The JUnit totals for the two configurations are 16 for smoke and 20 for nightly. Normal runs reach all 17 targets in each configuration. With [Shared runner](../local-common/README.md), cross-check the exit code, label, count, coverage, input hash, and waveform.

The ten self-tests check the period of 255 for every nonzero seed, six fixed signatures, RTL responses for all 16 inputs in the fault-free case and for each of eight faults, aliasing in both configurations, and four mutations. It also verifies that the testbench rejects the error of removing isolation of normal outputs and the error of performing signature comparison before the final response.

## 5. Exclusions and Deployment to Products

It does not include real scan insertion, multiple chains, compressors, phase shifters, X masking, test point insertion, OCC and at-speed capture, transition and bridge faults, test power, or conversion to ATE format. In [DFT verification workflow](../../docs/method/dft-verification.md), expand to the product-side fault set, implementation, timing, and recovery conditions.
