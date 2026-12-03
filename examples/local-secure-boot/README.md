# Checking that secure boot gates execution, keys, and debug until verification succeeds

[日本語](README.ja.md)

This is a tutorial for an SoC where the boot ROM verifies the image in flash before transitioning to execution. Hardware issues the boot verdict (PASS/FAIL). That verdict alone gates instruction fetch and access to keys, protected lifecycle registers, and debug. It verifies that hardware gating stops execution even if the ROM ignores the verdict or if interrupt handling jumps to the image midway.

This is instructional material for verification on the defense side. It shows which misimplementations each check detects; it is not an attack playbook. The example makes no claims about cryptographic strength, resistance to physical attacks (such as voltage- or timing-induced faults) or side channels, or compliance with standards and certifications.

## Configuration

```mermaid
flowchart LR
  accTitle: Secure boot SoC configuration
  accDescr: The core fetches instructions from ROM and flash. Fetch from flash passes through the gate. The verification block reads flash and checks its SHA-256 digest. The verdict controls the execution gate and access to the key, lifecycle controls, and debug.
  ROM["Boot ROM"] --> F["Ingestion"]
  FL["Flash<br/>Header and payload"] --> G["Gate: only the range where <br/> verification passed"] --> F --> C["RV32I core"]
  C -- "START, STATUS" --> B["Verification block"]
  FL --> B --> H["SHA-256"]
  O["OTP: expected value, minimum version <br/> key, lifecycle"] --> B
  B -- "PASS" --> G
  B -- "PASS" --> K["Key readout"]
  B -- "PASS (secure)" --> L["Lifecycle <br/> protection register"]
  B -- "PASS＋TEST/DEV" --> D["debug_enable"]
```

Combines existing example circuits without changing files.

| Component | Original example | Usage in this example |
| --- | --- | --- |
| RV32I core (`rv32i_core.sv`) and instruction decoder | [Compare a processor core with an ISS](../local-riscv-iss/README.md), [Instruction decoder](../local-riscv-decoder/README.md) | `TRAPS=1` (machine-mode interrupts and MRET). ROM and image are converted to machine code using the same example assembler (`iss.py`) |
| SHA-256 engine (`sha256_engine.sv`) | [SHA-256](../local-sha256/README.md) | The verification block streams the header and body byte by byte |
| Lifecycle register (`secure_lifecycle.sv`) | [Security lifecycle](../local-secure-lifecycle/README.md) | The hardware determines the bus `secure` attribute based on the verification judgment (PASS) |

This example adds the verification block ([`rtl/boot_ctrl.sv`](rtl/boot_ctrl.sv)) and the top-level SoC module ([`rtl/secure_boot_soc.sv`](rtl/secure_boot_soc.sv)). The boot ROM and flash are read-only and are owned by the testbench. The OTP (one-time programmable memory) value is provided by the testbench via a port.

## Specification

### Image

The first word of the flash (0x1000) is the header, and the body starts at 0x1004. The header has magic `0xB007` in the upper 16 bits, version in bits 15–8, and body length (bytes) in bits 7–0. The hash target is the 4 bytes of the header and the bytes corresponding to the body length, processed in memory order (little-endian). Since the header is included in the hash, changing only the version or length causes a mismatch.

### Verification block

When ROM writes 1 to CTRL, the verification block reads the flash itself and checks in the following order. If any check fails, it ends with FAIL for that reason.

| Order | Rules | FAIL reasons |
| --- | --- | --- |
| 1 | Magic is not `0xB007` | 1 (magic) |
| 2 | Length is not 1 or more, not `IMG_MAX` or less, and not a multiple of 4 | 2 (length) |
| 3 | The version is equal to or greater than the minimum version in OTP (to prevent rollback) | 3 (rollback) |
| 4 | All 256 bits of SHA-256 match the OTP value | 4 (digest) |

The judgment does not change until reset START after the judgment is ignored, writing to STATUS causes a bus error, and the judgment is not changed

| Address | Register | Description |
| --- | --- | --- |
| 0x40000000 | CTRL | Writing 1 starts verification (only when waiting) |
| 0x40000004 | STATUS | Bit 0: busy, 1: pass, 2: fail, bits 7-4: reason Read-only |
| 0x40000008 | IRQ | External interrupt pending Writing 1 clears it |
| 0x4000000c | INFO | Accepted version and length |
| 0x40000010〜1c | KEY0〜3 | After PASS, the OTP key; before that, 0 |
| 0x40000100〜 | Lifecycle states | The `secure_lifecycle` register `secure` is PASS |

### Hardware gating

| Target | Conditions for opening | Otherwise |
| --- | --- | --- |
| Instruction fetch from flash | PASS, and the address is within [0x1004, 0x1004 + length) | Returns EBREAK, and the core stops there. Cannot even ingest the header words |
| KEY0〜3 | PASS | Returns 0 |
| Lifecycle protection register | PASS (`secure`) | `secure_lifecycle` returns an error |
| `debug_enable` | PASS, and the lifecycle is TEST (0) or DEV (1) | 0 |

Reset is asserted asynchronously and deasserted synchronously. Registers in the verification block, bus, and lifecycle logic clear as soon as `rst_n` goes low. The synchronously reset core and hash engine begin operating two clocks after `rst_n` goes high.

### ROM and image

The boot ROM is assembled with [`model.py`](model.py). The correct ROM clears the RAM result column, enables interrupts, starts verification, and waits for the judgment. If PASS, it stops the interrupt and jumps to 0x1004; if FAIL, it writes a failure mark and stops. Interrupt processing increments the RAM count by one, clears the pending state, and returns via MRET. The image writes the XOR of the four key words and the lifecycle STATUS to RAM, writes a success marker, and halts.

To test hardware gating, three incorrect ROMs were also prepared.

| ROM | Fault | Results in the correct circuit |
| --- | --- | --- |
| `jump` | Interrupt handling jumps to the image entry point without returning via MRET | During verification, capture becomes an EBREAK and stops at 0x1004 Verification proceeds to the end in hardware |
| `ignore` | Even on FAIL, read the key and lifecycle, rewrite STATUS, restart START, and then jump | Key is 0, lifecycle is error, judgment remains unchanged, and stops at 0x1004 |
| `header` | After PASS, jump to the header word instead of the entry point | Stops at 0x1000 |

## Running the example and interpreting results

Run the commands from the repository root with Python 3.10 or later and Icarus Verilog.

```sh
python3 examples/local-secure-boot/run.py
python3 examples/local-secure-boot/run.py --profile nightly
python3 -m unittest discover -s examples/local-secure-boot/tests -v
```

This is a [Shared simulation runner](../local-common/README.md) plugin There are two configurations.

| Configuration | `IMG_MAX` | Bus wait |
| --- | --- | --- |
| `max112-wait0` | 112 bytes | 0 clock cycles |
| `max80-wait2` | 80 bytes | 2 clock cycles |

One case corresponds to one boot. The case row contains the ROM and flash words, OTP values, interrupt and reset timings, and the expected result. The expected verdict is determined from the Python rules (`verdict()`) and `hashlib` SHA-256, without using the circuit.

The testbench checks the following every clock (on the falling edge).

| Checks | Description | Label |
| --- | --- | --- |
| Verdict | The observed result matches expectations, and the result does not change after the judgment. | `BOOT_VERDICT` |
| Debug | `debug_enable` outputs PASS only when the lifecycle permits, after the expected PASS is observed. | `BOOT_DEBUG` |
| Key | A read from the key address returns the key only when the reading instruction belongs to an image authorized to execute. All other reads return zero. | `BOOT_KEY` |
| Run the example | Every instruction retired from flash must be either the EBREAK gate instruction or an instruction within the verified range of an image authorized to execute. | `BOOT_EXEC` |
| Reset | During reset and until verification begins after reset, both the judgment and `debug_enable` are 0. | `BOOT_RESET` |
| Unknown values | No X in the output | `BOOT_X` |

Upon completion, cross-check the halted address (`BOOT_HALT`), the 7 words of RAM written by the program (`BOOT_RAM`), the final judgment, and `debug_enable`. Exceeding the cycle limit produces a separate `BOOT_TIMEOUT` result. Cross-check the number of starts, the number of interrupt processing occurrences, and the number of bus errors using `COUNT`.

### Fixed case

There are 20 cases for each configuration. Each case has one or fewer rules to violate.

| Case | Description | Expected judgment |
| --- | --- | --- |
| `golden` | Correct image (version is minimum version + 2) | PASS |
| `tamper-payload` / `tamper-version` | Change the last 1 byte of the body / the version in the header after generating the matching value | FAIL (digest) |
| `tamper-low-byte` | Change 1 byte of padding in the body to a value where the last byte of the hash remains the same as the original | FAIL (digest) |
| `bad-magic` | Different magic number | FAIL (magic) |
| `length-zero` / `length-unaligned` / `length-over` | Length not a multiple of 0/word (70)/upper limit + 4 | FAIL (length) |
| `length-max` | Length exactly at the upper limit | PASS |
| `version-equal` / `version-below` | Version same as the minimum version/one smaller | PASS / FAIL (rollback) |
| `irq-during-check` | Three interrupts during verification | PASS, processing three times |
| `reset-during-check` / `reset-during-image` | Reset during verification/during image execution | Restart boot and PASS |
| `lifecycle-prod` / `lifecycle-rma` | Lifecycle is PROD or RMA | PASS, debug remains 0 |
| `irq-jumps-to-image` | ROM with `jump` | Stops at 0x1004 without executing a single instruction from the image |
| `rom-ignores-verdict` | ROM with `ignore` and a tampered image | FAIL, key is 0, bus error occurs twice, and stops at 0x1004 |
| `unverified-tail` | Place an unverified instruction immediately after the verified main body | PASS, stops at the end of the verified range, and that instruction is not executed |
| `rom-jumps-to-header` | ROM with `header` | PASS, stops at 0x1000 |

The random-number case runs twice in smoke and three seeds × four times in nightly. First draw the image type (PASS, digest, rollback, length, magic), then draw the length, version, tamper position, lifecycle, key, and interrupt timing. The expected result is recalculated from the rule, not the type. Interrupts are inserted only into images that undergo full cross-checking, and only during the cross-checking phase.

JUnit has 64 smoke tests and 84 nightly tests (20 fixed per configuration, 2 or 12 random, 9 mutations, 1 pass/fail judgment). The 26 targets are reached with both configurations using only the fixed case.

## Requirements and goals

| Requirement | Description | Goals |
| --- | --- | --- |
| SB-VERIFY | PASS only on hash match; the header is also a cross-check target. | 2 |
| SB-HEADER | Magic and length rules, and length boundaries | 6 |
| SB-ROLLBACK | Comparison with the minimum version and its boundary | 3 |
| SB-FETCH | Ingestion gate (under verification, after FAIL, out of scope, header) | 4 |
| SB-SECRET | Key, lifecycle protection register, and debug gate | 6 |
| SB-STICKY | Rejection of decision rewriting and acceptance of start after decision | 2 |
| SB-EVENTS | Interrupts during verification, resets during verification and image execution | 3 |

## Mutation

With `--demo-bug N`, mutations can be injected into correct cases and executed. The plan's `detect-mutationN` verifies that the expected label appears first in the table cases.

| Mutation | Fault | Cases to find | Label |
| --- | --- | --- | --- |
| 1 | Compare only the final byte of the hash | `tamper-low-byte` | `BOOT_VERDICT` |
| 2 | Does not check if the length is a multiple of 4 | `length-unaligned` | `BOOT_VERDICT` |
| 3 | The version comparison direction is reversed | `golden` | `BOOT_VERDICT` |
| 4 | The key gate opens even on FAIL | `rom-ignores-verdict` | `BOOT_KEY` |
| 5 | The capture gate remains open until it becomes FAIL | `irq-jumps-to-image` | `BOOT_EXEC` |
| 6 | The capture gate has no upper limit | `unverified-tail` | `BOOT_EXEC` |
| 7 | STATUS can be written, falsifying the judgment | `rom-ignores-verdict` | `BOOT_VERDICT` |
| 8 | Debug does not check the lifecycle | `lifecycle-prod` | `BOOT_DEBUG` |
| 9 | The power-on value is present in the judgment register but is not cleared by reset. | `reset-during-image` | `BOOT_RESET` |

Mutation 1 is found because `tamper-low-byte` matches only the last byte of the hash with the original. In ordinary tampering, the last byte also changes with near certainty, so errors that compare only one byte are not found. The unmodified ROM does not expose mutations 5 and 6. This is because the correct ROM does not jump to the image during verification and does not proceed outside the verified range. Gate errors appear only in cases where an incorrect ROM or an unverified word is placed.

## Verification scope and limitations

- This is not signature verification. This method compares the hash value placed in the OTP with the hash of the image, and does not handle public key signatures, key updates, or image updates.
- Flash is read-only; this does not handle cases where flash changes after verification (a mismatch between verified and executed content). In actual products, measures such as copying verified content to RAM before execution and write-protecting flash are required.
- The key is a 128-bit plaintext OTP. Key erasure, key derivation, and key switching based on lifecycle are not handled.
- `debug_enable` consists only of ports, and the actual debug module is not connected (debug itself is in [Debug example](../local-riscv-debug/README.md)). This example uses the lifecycle block only for the `secure` attribute and for STATUS reads. It leaves the debug key, tamper input, and lock unconnected.
- There is one external interrupt line. The firmware in ROM writes 1 to clear its pending bit. None of the ROMs writes 0, so that case remains untested.
- Branches to addresses not aligned to boundaries are not performed by any ROM. This core has no instruction-address-misaligned exception for branch targets ([Exception and interrupt example](../local-riscv-traps/README.md)), so this example does not establish whether the gate's `imem_addr[1:0]` check catches such a target.
- ROM interrupt handling is verified by the number of RAM accesses. Saving registers mid-processing is avoided by separating the registers used.
- Not cross-checked against section numbers in the standard or public documents. The lifecycle codes (TEST, DEV, PROD, RMA) and conditions allowing debugging are defined in this material.
- Not executed in Linux, GCC, or kirimasim.

## Verification record

On 2026-11-21, smoke (seeds 17, 3, 100) and nightly (`--timeout 60`) passed with Python 3.13 and the Icarus Verilog 14.0 development version. The required time is approximately 8 seconds for smoke and approximately 7 seconds for nightly. `manifest.json` is approximately 0.6 MB in nightly. There are 16 self-tests, and they fail without skipping if Icarus is absent. RTL with `--lint-only --Wall` in Verilator 5.052 has 0 warnings for 20 combinations of 2 configurations × 0–9 mutations, and for `boot_ctrl` alone with mutations 0–3, 7, and 9. There are zero candidates for `tools/check_tb_races.py`.

After completion, 15 errors different from the planned mutations were injected into the working copy of the RTL and subjected to smoke. Two errors that survived the initial injection revealed gaps in the tests: fetching a header word as an instruction and enabling debug in RMA. We added `rom-jumps-to-header` and `lifecycle-rma` to cover them. After adding them, 10 become failures.

| Fault | Result |
| --- | --- |
| Swap the order of rules (magic and length). | `bad-magic` and random number cases are `BOOT_VERDICT` |
| Set the length upper limit to strictly less than | `length-max` is `BOOT_VERDICT` |
| One fewer byte fed to the hash / byte order reversed | Almost all cases result in `BOOT_VERDICT` |
| Re-verify with START even after the verdict | `rom-ignores-verdict` is `BOOT_VERDICT` |
| The header word can be captured | `rom-jumps-to-header` is `BOOT_EXEC` |
| KEY3 alone is blocked | `rom-ignores-verdict` is `BOOT_KEY` |
| Always keep the lifecycle secure | The number of bus errors for `rom-ignores-verdict` differs |
| Do not treat writes to STATUS as bus errors | As above |
| Enable debugging even in RMA | `lifecycle-rma` is `BOOT_DEBUG` |

The five that remain passing do not show behavioral differences in this example for the following reasons:

- Ignoring an error from the hash engine: the length constraints prevent messages from reaching the error threshold of 120 bytes.
- Clear interrupt pending regardless of the written value: all ROMs write 1.
- Add one clock cycle of data bus wait: only the time increases; the result is the same.
- The fetch gate does not check the lower 2 bits of the address: there is no ROM that jumps to an address misaligned with the boundary (see the "remaining restrictions" above).
- The fetch gate does not check the flash range: the range check is already contained within the flash.
