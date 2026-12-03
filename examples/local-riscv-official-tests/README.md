# Checking a core and a custom ISS against public riscv-tests programs

[日本語](README.ja.md)

The processor example in this repository compares the core with a custom instruction set simulator (ISS). If the core and ISS are written with the same reading, both being wrong in the same direction will still result in a matching comparison. The example runs 40 `rv32ui` programs from the public third-party [riscv-tests](https://github.com/riscv-software-src/riscv-tests) suite on both the core and the ISS to check basic RV32I instructions. Since the tests determine pass/fail independently, they serve as a reference independent of the ISS.

The positioning lies in the public test programs [Processor verification workflow](../../docs/method/processor-verification.md)'s instruction to 'prepare independent expected values.' This is not a RISC-V compatibility certification.

## Process from acquisition

```mermaid
flowchart LR
  accTitle: Process of acquiring public test programs and executing them on the core and ISS
  accDescr: The preparation script fetches riscv-tests and riscv-test-env at a fixed commit, cross-checks the SHA-256, and extracts them. The runner preprocesses each test source with this example's environment header, assembles it with llvm-mc, and uses the example's minimal linking procedure to produce a single image. Run the same image on both the core testbench and the custom ISS, and cross-check the tohost value and the sequence of retired instructions.
  P["riscv_tests.json<br/>Commit and SHA-256"] --> S["setup_riscv_tests.py<br/>Fetch, verify, and extract"]
  S --> H["Downloaded files<br/>Outside the repository"]
  H --> C["Preprocessing<br/>This example’s riscv_test.h"]
  C --> A["llvm-mc<br/>Assemble"]
  A --> L["link.py<br/>Placement and relocation"]
  L --> I["Image"]
  I --> R["Core (three configurations)<br/>official_tb.sv"]
  I --> M["Custom ISS (2 modes)"]
  R --> J["tohost = 1<br/>Matching retirement sequences"]
  M --> J
```

## What to fetch and licenses

The fetched source will not be reposted to this repository. The commit and archive SHA-256 are fixed in [`riscv_tests.json`](riscv_tests.json).

| Items obtained | Commit | Archive SHA-256 | License |
| --- | --- | --- | --- |
| [riscv-tests](https://github.com/riscv-software-src/riscv-tests) | `3df703cd52d5f0d8224e3c50bf03c6cb70efff98` | `26f60be0…70282981` | Included `LICENSE`: 3-clause BSD form of the Regents of the University of California |
| [riscv-test-env](https://github.com/riscv/riscv-test-env) (`env` submodule pointed to by the above commit) | `6de71edb142be36319e380ce782c3d1830c65d68` | `c261a872…eec66edf` | Included `LICENSE`: same form |

The license was verified by reading each `LICENSE` file. The beginning of each `.S` is a single line referencing that file. The size obtained is approximately 590 KB.

The build reads `isa/rv32ui/*.S`, its actual `isa/rv64ui/*.S`, and `isa/macros/scalar/test_macros.h`. The upstream environment `env/p/riscv_test.h` and `env/encoding.h` are used only for confirming [Selection of environment headers](#selection-of-environment-headers). The aggregated hash value of these 87 files is also fixed, and if even one changes, execution will fail.

## Target tests

Of the 42 `rv32ui` tests, 40 are executed.

| Category | Tests |
| --- | --- |
| Operations (register-to-register) | `add` `sub` `and` `or` `xor` `sll` `srl` `sra` `slt` `sltu` |
| Operations (immediate) | `addi` `andi` `ori` `xori` `slli` `srli` `srai` `slti` `sltiu` `lui` `auipc` |
| Branches and jumps | `beq` `bne` `blt` `bge` `bltu` `bgeu` `jal` `jalr` |
| Loads and stores | `lb` `lbu` `lh` `lhu` `lw` `sb` `sh` `sw` `ld_st` `st_ld` |
| Others | `simple` |
| Out of scope | `fence_i`: This test modifies instructions and executes them. It requires FENCE.I from the Zifencei extension. This core supports only RV32I. |
| Out of scope | `ma_data`: Check that misaligned loads and stores read and write the correct values. This core treats them as alignment violation exceptions. The specification permits either implementation. |

If the `rv32ui` package contains tests other than these 42, execution fails. To notice that tests have been added upstream.

## Build and simple linking

The fixed environment has an assembler (`llvm-mc`) but no linker (`ld.lld`). Therefore, create the image in the following three stages.

1. **Preprocessing**: `clang -E -P -x assembler-with-cpp -D__riscv_xlen=32`. Use clang only as a C preprocessor. Apple clang cannot generate RISC-V code, but it can be used for preprocessing. If clang is unavailable, use `cc`.
2. **Assembly**: `llvm-mc -triple=riscv32 -mattr=-relax,-c -filetype=obj`.
3. **Placement and relocation**: [`link.py`](link.py) reads one object file, places its sections at fixed addresses, and resolves relocations.

The scope of `link.py` is as follows. Anything else is treated as an error without skipping.

| Item | Scope |
| --- | --- |
| Sections | `.text.init` (address 0), `.tohost`, `.text`, `.data` (4 KiB boundary), `.bss`. Place them in this order. |
| Relocation | `R_RISCV_PCREL_HI20`, `PCREL_LO12_I`, `PCREL_LO12_S`, `HI20`, `LO12_I`, `LO12_S`, `BRANCH`, `JAL`, `R_RISCV_32` |
| Symbol | Undefined weak symbols are at address 0. Undefined symbols are an error |
| Magnitude | Images exceeding 64 KiB are an error |

Of the 40 tests, the actual relocations present are two types: `PCREL_HI20` and `PCREL_LO12_I` (347 each). Other types are verified in self-tests.

The upstream linker script places the image starting at 0x80000000. Since this core starts execution at address 0 after reset, this example places the image at address 0. Test code handles addresses relatively, so absolute address relocation does not occur (if it does, it is an error).

<a id="環境ヘッダーの選択"></a>

## Selection of environment headers

riscv-tests is designed to delegate startup, termination, and pass/fail reporting to the `riscv_test.h` macro, with replacements for each target. The upstream standard is `env/p`. First, we tried the upstream version as-is, and decided to use the minimal [`env/riscv_test.h`](env/riscv_test.h) of this example for the following reasons. The test bodies (`rv64ui/*.S` and `test_macros.h`) remain unchanged from upstream.

| Reason | Things verified |
| --- | --- |
| The core lacks `mhartid`. | Upstream initialization reads `mhartid` first. This core takes an illegal-instruction exception. Because `mtvec` is still zero, execution returns to address 0 and repeats the sequence. We built and ran `add` on the `PRIV=1` core using the unchanged upstream environment. This instruction triggered the first exception (cause 2), the next retirement was at address 0, and the test timed out. |
| The ISS cannot execute FENCE. | Upstream pass/fail macros execute FENCE first. The shared ISS stops with this instruction as unsupported. |
| ISS termination conditions. | The shared ISS terminates execution on EBREAK. The upstream environment repeats the same write after writing to `tohost`. |

The first reason is that the runner verifies each time (checking `upstream-env-blocked`). If this check fails due to `mhartid` being added to the core, it is a signal to review whether the upstream environment can be switched to. Upstream initialization handles other unimplemented CSRs (including `mnstatus`, `satp`, and `medeleg`) by first pointing `mtvec` at the following instruction so the trap skips the access. Initialization is therefore expected to proceed if the `PRIV=1` core implements a `mhartid` read that returns 0. I have not tested beyond that point.

The minimal environment operates as follows.

| Macro | Behavior |
| --- | --- |
| `RVTEST_CODE_BEGIN` | Set all registers to 0 and point `mtvec` to the exception handler. Start the test in machine mode. |
| `RVTEST_PASS` | Set `gp` (test number) to 1 and issue ECALL. |
| `RVTEST_FAIL` | Set `gp` to (failed test number × 2 + 1) and issue ECALL. |
| Exception handler. | If `mcause` is not ECALL (11), add 0x400 to `gp`. Write `gp` to `tohost` and stop with EBREAK. |

Compared with upstream, this environment runs only in machine mode, accesses only the `mtvec` and `mcause` CSRs, omits FENCE, and stops at EBREAK.

## Verdict

Run the same image with the three core configurations and the two ISS modes.

| Configuration | Core | ISS to compare |
| --- | --- | --- |
| `traps` | `TRAPS=1` | Mode with exceptions |
| `predict-wait` | `TRAPS=1`, dynamic branch prediction, and one wait cycle on every data access | As above |
| `priv` | `TRAPS=1` and `PRIV=1` (M/U mode with memory protection), one-cycle wait | Privileged mode |

[Testbench](tb/official_tb.sv) has a single memory (64 KiB) for instructions and data. The conditions for a test to pass with a given configuration are all of the following.

- The core writes to `tohost` exactly once and then stops.
- The value of `tohost` is 1.
- All retired instructions (PC, instruction word, written registers and values, memory accesses) match the ISS record.
- The test finishes within 20,000 cycles, with no X values on the retirement signals or memory requests.

On the ISS side, it also verifies that `tohost` is 1 and that there is exactly one write to it. The ISS imports the shared file without modification, expanding only the data memory size to 64 KiB in this example.

## Verify the detection.

| Checks | Description | Expectation |
| --- | --- | --- |
| `detect-wrong-data` | Rewrite one word of data in the `lw` image. | Both the core and the ISS set `tohost` to 5 (test 2 failed), and their retirement traces match. |
| `detect-bad-relocation` | Offset the simplified link's low-12-bit calculation by 4 | `lw` does not pass |
| `mutation-<number>` | Execute 40 tests with the core's existing mutations | The set of noticed tests matches the fixed table |

Mutations are executed with configuration `predict-wait` smoke has 6 types (1, 3, 5, 10, 12, 13), nightly has all 17 types The results are as follows, fixed in [`riscv_tests.json`](riscv_tests.json)

| Mutation | Description | In public tests | Tests that detect |
| --- | --- | --- | --- |
| 1 | Also transfer results destined for x0. | Detected | 2 tests with self-checking. All 40 tests in the comparison of retirement with the ISS |
| 2 | In use immediately after a load, do not leave a cycle empty. | Detected | `lb` `lbu` `lh` `lhu` `lw` `ld_st` |
| 3 | Calculate the JALR target using the value before forwarding | Detected | `jalr` (timeout) |
| 4 | Do not re-hold the forwarded value during memory wait states | Detected | `sb` `sh` `sw` `ld_st` `st_ld` |
| 5 | Resume from the target on a mispredicted branch | Detected | 34 tests (mostly timed out) |
| 6 | Cancel subsequent instructions even if the taken prediction was correct. | **Not detected** | None (performance errors that do not change results) |
| 7 | Static prediction direction is reversed | **Not detected** | None (not used in this configuration) |
| 8 | Prioritize IF prediction over EX refetch. | Detected | 6 branch tests |
| 9 | Zero-extend LB and LH | Detected | `lb` `lh` `sb` `sh` `ld_st` `st_ld` |
| 10 | Write SB/SH to the least significant lane | Detected | `sb` `sh` `ld_st` `st_ld` |
| 11 | Select load bytes using only bit 1 of the address | Detected | `lb` `lbu` `sb` `ld_st` `st_ld` |
| 12 | Pass the pre-extension word only on the forwarding path from WB | Detected | 8 load/store tests |
| 13 | Save the address of the next instruction to the exception mepc | **Not detected** | None (this environment does not read mepc and does not execute MRET) |
| 14 | Do not check mstatus.MIE when accepting interrupts | **Not detected** | None (do not use interrupts) |
| 15 | Write to rd even for misaligned loads | **Not detected** | None (do not perform misaligned accesses) |
| 16 | Do not stall the instruction immediately after reading a CSR | **Not detected** | None |
| 17 | Receive interrupts during memory wait states | **Not detected** | None (do not use interrupts) |

There are two things that can be read.

- `rv32ui` verifies the meaning one instruction at a time and basic forwarding/usage immediately after a load. No errors in exceptions, interrupts, or performance (mutations 6, 7, 13–17) are found. These are within the scope of verification by comparison with the ISS or performance counters, such as [Exception and interrupt example](../local-riscv-traps/README.md) and [Branch predictor example](../local-branch-predictor/README.md).
- Mutation 1 is detected in only 2 tests via self-checking, but all 40 tests show discrepancies when the retirement trace is compared with the ISS. Public tests compare the result register at the end, so they pass if intermediate value errors do not affect the final result.

Mutations 18 and later (privilege and memory protection) are not targeted because this environment runs only in machine mode.

## Run the example

Icarus Verilog, `llvm-mc`, and a C preprocessor (clang or `cc`) are required. First, prepare the artifacts. Connecting to the network is the only step in this preparation.

```sh
python3 examples/local-riscv-official-tests/setup_riscv_tests.py --out artifacts/toolchains/riscv-tests
python3 examples/local-riscv-official-tests/run.py --out artifacts/riscv-official
python3 examples/local-riscv-official-tests/run.py --profile nightly --out artifacts/riscv-official-nightly
python3 -m unittest discover -s examples/local-riscv-official-tests/tests -v
```

- `--riscv-tests-home`: Prepared location. The default is `artifacts/toolchains/riscv-tests`. If no artifacts are present, it guides the setup command and exits with exit code 1. It does not pass without artifacts.
- `setup_riscv_tests.py --archives <directory>`: Uses an archive obtained in advance (filename is `<commit>.tar.gz`). Hash matching is the same.
- `--clang`, `--llvm-mc`, `--iverilog`, `--vvp`: Tool locations. If `llvm-mc` is not in PATH, it also searches the default Homebrew location. The runner records the LLVM version used for each run and accepts multiple versions.
- `--profile nightly`: Execute all 17 types of mutations. The 40 tests and 3 configurations are the same for smoke.
- `--timeout`: Time limit in seconds for one tool invocation. The default is 30.

The 17 self-tests run even without artifacts. The simple link is verified with small assembly written in the test, and the preparation script is verified with the archive created in the test.

## Evidence

Git does not track `artifacts/`. Save the following to the output destination.

- `manifest.json` records the plan (tests, configurations, mutations, and pinned commit), the list of check IDs, and SHA-256 hashes of the example sources and shared core and ISS sources.
- `tools.json`: versions of clang, llvm-mc, iverilog, and vvp.
- `sources.json`: locations of artifacts, fixed values, and SHA-256 hashes of the 87 files read during build.
- `build/`: Preprocessed assembly, object file, and hexadecimal image for each test. `images.json`: SHA-256 hash, size, address of `tohost`, and number of relocations for the image.
- `traps/`, `predict-wait/`, `priv/`: logs for each test and the sequence of retired instructions. `results.json`: verdict, number of retired instructions, and cycle count.
- `upstream-env/`: `add` built with the upstream environment as-is, and the record of its execution.
- `negative/`, `mutation<number>/`, `mutations.json`: results of negative tests and mutations.
- `requirements.json`, `summary.json`, `junit.xml`.

JUnit reports 214 smoke cases and 225 nightly cases. The breakdown is: tool and artifact inspection 3, build 40, ISS 40, core 120, upstream environment 1, negative cases 2, mutations 6 or 17, requirement and input cross-checking 2. [Requirements catalog](requirements.json) has 6 requirements.

## Verification scope

On 2026-11-21, 214 smoke cases, 225 nightly cases, and 17 self-tests passed on macOS arm64 with Python 3.14, an Icarus Verilog 14.0 development build, `llvm-mc` from Homebrew LLVM 23.1.4, and Apple clang 21 for preprocessing only. For all 40 tests, `tohost` was 1 across all 3 core configurations and 2 ISS modes, and the retirement columns also matched. The longest test had 967 instructions and 1,512 cycles. Preparation took about 2 seconds (including artifact acquisition), smoke about 1 minute, and nightly about 1 minute 20 seconds (local values run in parallel with other work).

The following items are outside the scope of this exercise.

- **This is not a compatibility certification.** [riscv-arch-test](https://github.com/riscv/riscv-arch-test) (RISC-V Architectural Test Suite) has not been executed.
- **It has not been compared with external ISSs.** Comparisons with Spike or Sail model execution records have not been performed. The custom ISS has only been verified to pass the same 40 tests.
- **The upstream environment `env/p` has not been used.** The main body of the tests remains upstream, but the startup and shutdown are from this example. Execution in U-mode and CSR initialization performed by the upstream environment have not been verified.
- **The image is placed starting from address 0.** The upstream address is 0x80000000.
- **Only `rv32ui`.** Tests for `rv32mi` (machine-mode exceptions and CSRs), `rv32si`, compressed instructions, multiplication and division, and floating-point instructions are outside the scope of this example.
- **The test scope focuses on the semantics of one instruction at a time.** As the table above shows, the tests miss errors in exception handling, interrupts, and performance.
- The tests have not been run on Linux or with the GCC preprocessor (`cc -E`). Not executed in kirimasim either.

## Regarding arch-test, Spike, and Sail

This material is limited to reading only the following three items. None of them have been executed.

- **riscv-arch-test**: A compatibility test from RISC-V International. According to the README, the current framework `act4` generates self-verifying tests tailored to the target configuration. Generation requires a Sail model and a new compiler, and the repository is approximately 600 MB. The previous framework (RISCOF) was a method where tests produced signatures (contents of fixed memory ranges) and compared them with the reference model's signatures. Only the README was reviewed.
- **Spike** ([riscv-isa-sim](https://github.com/riscv-software-src/riscv-isa-sim)): A widely used instruction set simulator. The `tohost` mechanism of riscv-tests originates from the mechanism Spike uses to communicate with the host.
- **Sail model** ([sail-riscv](https://github.com/riscv/sail-riscv)) expresses the specification as executable code and serves as the arch-test reference.

The next step is to execute the same image on Spike or Sail and compare the per-instruction records with those of a custom ISS. Errors in the custom ISS can be detected more finely than by self-judgment of the tests.

## Primary sources

- README of [riscv-tests](https://github.com/riscv-software-src/riscv-tests): Test configuration, the concept of the environment (TVM) for each target, and macros provided by `riscv_test.h`. The main text and source code are not reproduced.
- [riscv-test-env](https://github.com/riscv/riscv-test-env): `p/riscv_test.h` and `p/link.ld`: The upstream standard environment and layout.
- [The RISC-V Instruction Set Manual](https://docs.riscv.org/reference/isa/), Volume I (RV32I, Zifencei, and handling of misaligned accesses) and Volume II (`mhartid`, `mtvec`, and `mcause`).
- RISC-V ELF psABI relocation definitions ([riscv-elf-psabi-doc](https://github.com/riscv-non-isa/riscv-elf-psabi-doc)): relocation types and calculations handled by `link.py`.
- README of [riscv-arch-test](https://github.com/riscv/riscv-arch-test).
