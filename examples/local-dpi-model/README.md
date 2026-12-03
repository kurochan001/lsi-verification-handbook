# Comparing DPI-C and file interfaces to a C reference model

[日本語](README.ja.md)

Writing the reference model in C allows using the code employed for software and algorithm evaluation directly as the RTL expected value. DPI-C (Direct Programming Interface) is the standard method for calling C functions from a SystemVerilog testbench. This tutorial uses a small checksum circuit as a subject to verify the following three points.

- **Connection method**: Mapping between `pure` and `context`, import, export, open arrays, multiple instances via handles, and correspondence between 2-state and 4-state types.
- **Alternatives for simulators that do not support DPI**: A method that executes the same C model first to write expected values to a file, then performs cross-checking in an Icarus Verilog testbench. Verify that both methods produce the same results.
- **Errors in the C model itself**: Simulation alone cannot distinguish between model errors and circuit errors. The C model is independently verified using a separately written Python model and publicly available check values.

Its position within HW and software integration is addressed in [HW/SW integrated verification procedure](../../docs/method/hw-sw-integration-verification.md). The approach of calling the C++ reference model directly from the Verilator C++ harness is handled in [C++ reference model example](../local-cpp-reference/README.md). The difference from this material is that the testbench is in SystemVerilog and the boundary with C is DPI.

## The circuit subject

[`packet_sum.sv`](rtl/packet_sum.sv) computes the CRC-16 and byte count of the byte sequence.

| Signal | Direction | Meaning |
| --- | --- | --- |
| `valid`, `data[7:0]`, `last` | Input | `valid` receives one byte in one clock cycle. If `last` is 1, the packet ends with that byte. |
| `done` | Output | It goes high for one clock cycle on the clock edge following the receipt of the last byte of the packet. |
| `crc[15:0]`, `length[7:0]` | Output | The CRC and byte count of the immediately preceding completed packet. It holds the value until the next packet ends. |

- The CRC polynomial is 0x1021, and processing proceeds from the most significant bit. The CRC uses neither bit reflection nor a final XOR. Run two configurations with the initial-value parameter `INIT` set to 0xFFFF and 0x0000.
- The byte count saturates at 255.
- The reset is synchronous and active-low. Discard packets in transit and reset the output to 0.
- While `valid` is 0, `data` and `last` do not affect the result.

## Three implementations and their independence

| Implementation | File | CRC calculation method |
| --- | --- | --- |
| RTL | [`rtl/packet_sum.sv`](rtl/packet_sum.sv) | Combinational circuit that processes 1 byte in 8 shifts |
| C reference model | [`model/packet_model.c`](model/packet_model.c) | Method that indexes a 256-element table (once per byte) |
| Python model | [`model.py`](model.py) | Processes 1 bit at a time. Buffers the packet byte sequence and computes all at once |

The C model calls `pm_cycle` once per clock cycle, computing the output port values (including hold and reset). The state is in the `packet_model` structure, and `pm_new` is used per instance. There are also implementations that receive the entire packet as an array of `pm_block`.

All three were written by the same person reading the same specification. Although the calculation method and state management have been changed, misinterpretations of the specification may be shared. For the nine-character string “123456789,” the published CRC check values are 0x29B1 with an initial value of 0xFFFF and 0x31C3 with an initial value of 0x0000. These values supply an external check on the polynomial.

## DPI connection

The functions used by [`tb/dpi_tb.sv`](tb/dpi_tb.sv) and [`model/packet_dpi.c`](model/packet_dpi.c) are as follows.

| Function | How to use this material | Verification method |
| --- | --- | --- |
| Import of `pure` | `dpi_crc_step`: One-byte calculation whose result is determined solely by the arguments. Perform convolution on the testbench side and compare with the model's result. | `SUM_PURE` |
| Handle (`chandle`) | Hold the pointer returned by `dpi_new` for each DUT instance. | Overlap packets of different lengths across two channels. |
| Import and export of `context` | `dpi_cycle` calls back `dpi_note_packet` in the testbench at the end of each packet. | Total number of calls and byte count (`SUM_EXPORT`) |
| Open array | `dpi_block` receives a 300-element array and a 9-element array with the same function | Per-packet recalculation (`SUM_BLOCK`) and expected value (`SUM_KNOWN`) |
| 4-value argument | Pass `data` as `logic [7:0]` and count the number of indeterminate bits on the C side | Handling of indeterminate values below |
| 2-value output argument | Receive `done`, `crc`, and `length` as `bit` and `byte unsigned` | Comparison per clock |

Exported functions can only be called within imports marked with `context`. `pure` imports are bound by the rule that calls with identical arguments may be omitted or combined; therefore, they are not applied to functions that read or write state.

[`tb/dpi_probe_tb.sv`](tb/dpi_probe_tb.sv) is a small testbench that verifies how types appear on the C side one by one. Expected values are fixed in the `PROBE` of [`run.py`](run.py).

| SystemVerilog types | C-side types | Items to verify |
| --- | --- | --- |
| `byte`, `shortint unsigned`, `int`, `longint`, `real` | `signed char`, `unsigned short`, `int`, `long long`, `double` | Sign and overflow (subtracting 1 from -128 yields 127, adding 1 to 0xFFFF yields 0) |
| `bit [7:0]`, `bit [39:0]` | Array of `svBitVecVal` (one word every 32 bits) | A 40-bit value arrives and returns split across two words |
| `logic [7:0]` | `svLogicVecVal` (a pair of `aval` and `bval`) | Number of indeterminate bits, indeterminate values returned by C |
| `string`, `chandle` | `const char *`, `void *` | Length, pointer round-trip |
| `byte unsigned a []` (open array) | `svOpenArrayHandle` | Two declarations of `[4]` and `[7:2]`, element count and index range |
| Exported functions and tasks | `extern` functions | Calls back from `context` imports, caller scope name |

### Handling of unknown values

DPI's 4-value types are a means to pass X and Z to the C side. However, this only works if the simulator has X. Verilator is a 2-value simulator, so the following result occurred (Verilator 5.052).

- Passing `8'bxxzz_1010` as an argument of `logic [7:0]` makes the C-side `bval` 0, and the number of unknown bits appears to be 0.
- The value returned by the C side with `bval` set is such that `bval` is discarded on the SystemVerilog side, leaving only the `aval` value.

This result is fixed as `logic_in_unknown=0` and `logic_out=00001111` for type checking. This is not an error in the DPI standard nor a bug in Verilator; it is a property where X disappears before and after the boundary in simulators that do not support X.

Therefore, the input rule of this material, "when `valid` is 1, `data` must not have an indeterminate value," is verified as follows.

| Stimulus | Icarus (file method) | Verilator (DPI method) |
| --- | --- | --- |
| `data` is X while `valid` is 0 | Pass. It can be confirmed that it does not affect the result. | Pass. However, since X is read as 0, this does not confirm that 'X also has no effect'. |
| When `valid` is 1, `data` is X | Fail (detected) with `SUM_X_INPUT` | It passes. Indeterminate bits do not reach the C side. |

The 'it passes' case in the bottom right is also verified every time with the `dpi-x-blind` check. If Verilator's behavior changes in the future and this check fails, it is a signal to review the indeterminate value policy. Checks involving unknown values must be performed using a four-value simulator.

## Method via file

Icarus Verilog 14.0 does not implement DPI. Therefore, the same C model is first executed as a standalone program.

```mermaid
flowchart LR
  V["Stimulus<br/>vectors.txt"] --> D["Verilator<br/>dpi_tb and C model (DPI)"]
  V --> C["packet_cli<br/>(same C model)"]
  C --> X["Expected values<br/>expected.txt"]
  V --> I["Icarus<br/>file_tb"]
  X --> I
  D --> OD["Observation values"]
  I --> OI["Observation values"]
  OD --> A{"Match?"}
  OI --> A
  V --> P["Python model"]
  X --> Q{"Match?"}
  P --> Q
```

- [`model/packet_cli.c`](model/packet_cli.c) reads the stimulus file and writes out the per-clock expected values, the per-packet `pm_block` results, and the counts.
- [`tb/file_tb.sv`](tb/file_tb.sv) reads stimulus and expected values one row at a time and compares them at the same times and with the same labels as the DPI implementation.
- The two testbenches write the per-clock observations (`done`, `crc`, `length`) to a file. The runner verifies that the observations from both methods match on all lines and that the five types of erroneous implementations are detected with the same label.

The differences between the two methods are as follows.

| Aspect | DPI method | File-based method |
| --- | --- | --- |
| When to call the model | During simulation. Can also be used for stimuli that determine the next input after observing the DUT output | Before simulation. Only when stimuli do not depend on the DUT response |
| Unknown values | A two-state simulator cannot expose this | Can be verified directly with a 4-value simulator |
| Required items | A simulator with DPI implementation, and C compilation and linking | Only file input and output. Usable with any simulator |
| Model state | Located within the simulator process. You decide how to handle resets and multiple instances | A new process for each execution |
| Investigation of discrepancies | The C function can be stopped and inspected at waveform times | Compare the expected-value file and the observed-value file line by line |

Since the stimulus for this circuit does not depend on the DUT response, the same checks can be performed with either method.

## Finding errors in the C model

Up to five types of test errors can be injected into the C model (`pm_set_fault`). Verifies that the comparison with the Python model reports each as a discrepancy of the intended type.

| Fault | Description | Report on comparison with Python |
| --- | --- | --- |
| 1 | Different polynomial used for the table (0x8005) | `MODEL_CRC`, `MODEL_BLOCK` |
| 2 | Maintain state in a single static variable rather than per-instance | `MODEL_DONE`, `MODEL_LEN`, `MODEL_CRC`, `MODEL_COUNT` |
| 3 | Does not clear the byte count on reset | `MODEL_LEN` |
| 4 | `pm_block` drops the final byte | `MODEL_BLOCK` |
| 5 | `valid` advances the byte count even on zero clocks | `MODEL_LEN` |

Demonstrate three cases that cannot be determined by simulation alone

| Checks | Description | Result |
| --- | --- | --- |
| `model-fault-1-dpi-known-answer` | Simulate the model with Error 1 and the correct RTL | Stops at `SUM_KNOWN` immediately after start. Because the public check values are verified within the simulation as well |
| `model-fault-3-dpi-ambiguous` | Model with error 3 and correct RTL | Fails at `SUM_LEN`. Same label as RTL implementation error 3; it is impossible to distinguish which one is in error |
| `model-fault-2-single-channel-miss` | Create only one instance of the model with error 2 and compare | No discrepancies. When using two instances, it is reported |
| `model-fault-5-common-mode-miss` | Model with Error 5 and RTL with the same error (Implementation Error 3) | The simulation passes. Only the comparison with Python reports `MODEL_LEN` |

The last line explains why the reference model is verified with a different implementation. If the model and circuit have the same error, their comparison reports nothing.

## What to verify

There are 6 [`requirements.json`](requirements.json) requirements, and the target is 30.

| Requirement | Description | Goals |
| --- | --- | --- |
| `DPI-STREAM` | Each clock, `done`, `crc`, and `length` match the C model via DPI | 1-byte packets, checksum packets, consecutive packets, gaps in the middle of packets, packets exceeding 255 bytes, resets in the middle of and between packets |
| `DPI-INSTANCE` | For each DUT instance, the model state is independent | Intervals where only one operates, intervals where packets of different lengths overlap, Handle |
| `DPI-BINDING` | Import, export, open arrays, and type correspondence for `pure` and `context` | Three functions of the connection and five items for type verification |
| `DPI-UNKNOWN` | Handling of unknown values | Recording of X while `valid` is 0, detection in file mode, and the fact that it is invisible in DPI mode |
| `DPI-ROUTES` | Both methods yield the same observations and the same detection results | Consistency of observations and consistency of error implementation detection |
| `DPI-MODEL` | Verify the C model itself | Comparison with Python, inspection values (standalone and within simulation), detection of five types of errors, and the three diagnostics in the table above |

Stimuli consist of a fixed sequence (296 clocks) and random sequences (smoke uses 1 seed, nightly uses 3 seeds). `goals` in [`run.py`](run.py) derives the targets from the stimulus sequence. A target counts as reached only when the C/Python comparison passes, both implementations run successfully, and their observed values agree for that sequence.

### Intentional misimplementation

Selected using the RTL `MUTATION` parameter. Verify that detection occurs with the same label in both DPI and file methods.

| Mutation | Description | Detection label |
| --- | --- | --- |
| 1 | The least significant bit of the polynomial is missing (0x1020) | `SUM_CRC` |
| 2 | CRC is not reset to the initial value even after the packet ends | `SUM_CRC` |
| 3 | Byte count is incremented even in clocks where `valid` is 0 | `SUM_LEN` |
| 4 | With a reset mid-packet, the CRC in progress remains | `SUM_CRC` |
| 5 | At the 4th byte, output `done` even without `last` | `SUM_DONE` |

The DPI-style testbench instantiates all six DUTs (normal and mutations 1–5) and selects the group to compare using `+MUTATION` This allows completing the Verilator build once per configuration The file-based approach builds with Icarus for each mutation

## Run the example

Prepare Python 3.10 or later, Verilator 5.052, a C++ compiler and make, a C compiler (`cc`), and Icarus Verilog 14.0, then run from the repository root Preparation is in [Execution environment](../../tools/ENVIRONMENT.md)

```sh
python3 examples/local-dpi-model/run.py --out artifacts/dpi-model-demo
python3 examples/local-dpi-model/run.py --profile nightly --out artifacts/dpi-model-nightly
python3 -m unittest discover -s examples/local-dpi-model/tests -v
```

`--configuration init-ffff|init-0000|all`, `--seed`, `--verilator`, `--cc`, `--iverilog`, `--vvp`, `--jobs`, `--timeout`, `--build-timeout`, and `--out` can be specified The tool preserves existing output.

JUnit reports 58 smoke cases and 74 nightly cases. The breakdown is as follows.

| Category | Count | Description |
| --- | --- | --- |
| Common | 4 | Building the C-model program, building and running type checks, and inspection values |
| Per configuration (2 configurations) | 22 / 30 | 2 build methods, 4 per stimulus column (C and Python comparison, DPI method, file method, observation match), 5 types of misimplementation × 2 methods, 2 cases of undefined values |
| Model errors | 9 | 5 types of detection and 4 diagnostics |
| Verdict | 1 | Requirements and goals |

There are 18 self-tests. The checks cover the Python model, derivation of stimulus and targets, comparison labels, the C model built and run with `cc`, and the file-based testbench run with Icarus. They also check that missing Verilator causes a failure. Self-tests do not use Verilator.

## Evidence

The output directory saves the manifest (input hash), tool version, build log, per-stimulus-column `vectors.txt`, `expected.txt`, `model-summary.txt`, two-method observations, logs, waveforms, per-check results (`executions.json`), achieved targets (`coverage.json`), `summary.json`, and `junit.xml`.

## Features that did not run with Verilator 5.052

We tested small before deciding on connections, and adopted a form that does not use the following three. All are identifiable at the build stage.

| Descriptions attempted | Result | Alternatives in this material |
| --- | --- | --- |
| Passing a dynamic array (allocated with `new` for `byte unsigned d []`) as an argument to an open array | Internal error: "Passing dynamic array or queue as actual argument to DPI open array is not yet supported" | Fixed-length array and an argument for the number of elements to use |
| Time delay (`#`) within an exported task | 「Unsupported: Timing controls inside DPI-exported tasks」 | Limit exports to functions and tasks that do not consume time. Place time-advancing processing on the SystemVerilog side |
| Write a vector bit-select (`v[0]`) to the read destination of `$fscanf` | The generated C++ code cannot be compiled | Read into scalar variables and then assemble |

Additionally, in the header generated by Verilator, the return type of exported tasks was `void`. Since the standard specifies that imported/exported tasks return `int`, verify the C-side declarations when porting to other simulators. Verilator compiles `.c` files as C++, so the C code in this material is written to also compile as C++ (casting the return value of `malloc`, `extern "C"`).

## Scope and exclusions

- Only Verilator 5.052 executed the DPI. We did not run DPI on a four-state simulator to exercise an actual X reaching `svLogicVecVal`. The right column of the above "Handling of Unknown Values" shows results from a 2-value simulator.
- Type mappings are limited to those listed in the table. This example excludes structures, packed arrays of arrays, multidimensional open arrays, `time`, `shortreal`, output and inout strings, and bulk transfers using `svGetArrayPtr`.
- Exported tasks used in a time-consuming manner (advancing simulation time from C) do not operate as described above and are not handled.
- Multiple instances are supported only via the Handle method. Maintaining C state per scope using `svGetScope` and `svPutUserData` is not handled. Type checking is limited to obtaining the scope name.
- This example does not cover mutual exclusion when multiple threads or simulation processes share the C model.
- The file method is limited to cases where stimulus does not depend on the DUT response. This approach cannot express stimulus that reacts to a DUT response, such as retransmission or a reaction to backpressure.
- The Python model was written by the same person from the same specification. The external reference contains only two check values for the polynomial. The three implementations interpret byte-count saturation and the relationship with `done` in the same way.
- C compilation was verified on the local macOS (Apple clang). The presence or absence of warnings with GCC was not verified locally.

## Primary sources

- IEEE Std 1800-2017, Chapter 35 (Direct Programming Interface), Annex H (DPI C Layer), and Annex I (`svdpi.h`). The detailed subclause numbers have not been verified against the referenced document. The body of the standard is not reproduced.
- [Verilator DPI explanation](https://verilator.org/guide/latest/connecting.html). The unsupported features listed in the table above were verified with the local 5.052 build.
- The CRC check values are from the widely published CRC parameter list: "CRC-16/IBM-3740" (initial value 0xFFFF, check value 0x29B1) and "CRC-16/XMODEM" (initial value 0x0000, check value 0x31C3).

## Verification record

On 2026-11-21, smoke (58 tests), nightly (74 tests), single configuration runs (36 tests), and self-tests (18 tests) succeeded on macOS arm64 with Python 3.13, Verilator 5.052, Icarus Verilog 14.0 development version, and Apple clang. For the RTL, all 12 configurations of `INIT` two-state and `MUTATION` 0–5 resulted in zero warnings from Verilator's `--lint-only -Wall`. This example has not been run on Linux.
