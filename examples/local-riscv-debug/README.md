# Checking debug halt, resume, and single-step using JTAG and an ISS

[日本語](README.ja.md)

An external debugger halts the processor, reads and writes registers, advances one instruction at a time, and resumes execution. If the halt position is off by even one instruction, instructions are skipped or the same instruction is executed twice after resuming. This material adds minimal debug features to the [Comparison of the RISC-V core and the ISS](../local-riscv-iss/README.md) core and operates the debug module from the [JTAG TAP](../local-jtag-tap/README.md). Even with the debugger in the loop, it verifies that the sequence of retired instructions matches the sequential execution of the ISS.

It is a partial implementation for educational purposes that mirrors the concepts of the RISC-V Debug Specification. It is not a compliant implementation. The broader context is in [Processor verification workflow](../../docs/method/processor-verification.md).

## Configuration

```mermaid
flowchart LR
  accTitle: The path from the debugger to the core, and the two comparison points
  accDescr: The Python model converts debugger operations into JTAG scan sequences and expected responses, and has the ISS reflect writes at debug stop points to generate expected retirement sequences. The testbench scans data through the JTAG pins. The debug transfer module receives DMI registers on the TAP, and the debug module issues halt requests, resume requests, and register accesses to the core. The testbench compares scan responses and the instructions retired by the core against expected values.
  M["Python model<br/>Scan sequences and expected responses"] --> T["Testbench<br/>Driving JTAG pins"]
  I["ISS + debugger model<br/>Expected retirement sequences"] --> T
  T -->|&quot,TCK, TMS, TDI&quot,| D["debug_dtm<br/>TAP plus dtmcs and dmi"]
  D -->|&quot,dmi request&quot,| B["debug_module<br/>dmcontrol, abstractcs, command, and data0"]
  B -->|&quot,Stop・resume・registers&quot,| C["rv32i_core (DEBUG=1)<br/>Debug mode, dcsr, and dpc"]
  D -->|"TDO"| T
  C -->|&quot,Retired instructions&quot,| T
```

| File | Role |
| --- | --- |
| [`rv32i_core.sv`](../local-riscv-iss/rtl/rv32i_core.sv) (shared) | Parameter `DEBUG` adds debug mode, `dcsr`, `dpc`, and single-step execution |
| [`rv32i_debug_core.sv`](rtl/rv32i_debug_core.sv) | Instantiate the core with `DEBUG=1` and name the debug signals |
| [`debug_module.sv`](rtl/debug_module.sv) | Debug module Five registers and abstract commands for register access |
| [`debug_dtm.sv`](rtl/debug_dtm.sv) | Debug transfer module Add `dtmcs` and `dmi` to the existing TAP |
| [`debug_system.sv`](rtl/debug_system.sv) | The DUT connecting the above three |
| [`model.py`](model.py) | The part that converts debugger operations to scan and the debugger model called from the ISS |

The shared core and TAP are extended without changing the port list used by other examples Only with `DEBUG=1` does the core use the upper bits of the interrupt signal `irq` to carry halt, resume, register-write, register-number, and value requests. The upper bits of `halted` carry debug-mode status, register-number validity, and the read value. The TAP places signals for external data registers on the upper parts of `pin_in` and `pin_out` only when `EXT=1`. Both default to 0, and the operation and port widths of the default configuration do not change. Additional ports would produce warnings for unconnected pins in other examples that instantiate the core.

## Specification (contract)

### Core debug mode

| Item | Operation of this material |
| --- | --- |
| Entry conditions | Any of: a halt request is present, one instruction execution has completed, `dcsr.ebreakm` is 1 and an EBREAK is reached |
| Entry point | Before the first instruction to arrive in the MEM stage. Discard that instruction and subsequent ones without doing anything, and `dpc` points to that instruction. |
| Cancelled instructions | After resume, execution restarts from the instruction that would have raised an exception or the point at which the interrupt would have been taken. |
| Memory wait | Accesses already received by memory stop after completion. |
| Resumption | Execute from `dpc`. The pipeline starts empty. |
| Execute one instruction. | When execution resumes with `dcsr.step` set to 1, halt after one instruction retires or one exception is taken. During this, no interrupts are taken (`stepie` is fixed at 0). |
| EBREAK | If `ebreakm` is 0, proceed to the end of the program as usual. If 1, enter Debug mode, and `dpc` points to the EBREAK itself. Resuming as-is causes it to stop at the same location again. |
| Cause | `dcsr.cause` is 1 for EBREAK, 3 for halt request, and 4 for single-step execution |

The registers readable and writable during Debug mode are as follows:

| ID | Register | Read and write |
| --- | --- | --- |
| 0x1000〜0x101f | x0〜x31 | x0 reads as 0 and writing to it has no effect |
| 0x7b0 | `dcsr` | Writable are `ebreakm` (bit 15) and `step` (bit 2). `debugver` is 4, `cause` (bits 8:6) is read-only, and `prv` is fixed at 3 (M mode) |
| 0x7b1 | `dpc` | The lower two bits are not retained (instructions are aligned to 4-byte boundaries) |

Other numbers (including CSRs such as `mstatus`) are not exposed to the debugger.

### Debug module

| Address | Register | Implemented scope |
| --- | --- | --- |
| 0x04 | `data0` | Abstract command arguments and results |
| 0x10 | `dmcontrol` | `haltreq` (31), `resumereq` (30, restarts only once when written), `dmactive` (0) Ignore `resumereq` simultaneous with `haltreq`, and `resumereq` during operation Setting `dmactive` to 0 returns to the initial state `haltreq` and `resumereq` read as 0 (the specification states that `haltreq` may be written with any value and reads as 0) |
| 0x11 | `dmstatus` | `version` = 3, `authenticated` = 1, `anyhalted`, `allhalted`, `anyrunning`, `allrunning`, `anyresumeack`, `allresumeack` |
| 0x16 | `abstractcs` | `datacount` = 1, `cmderr` (bits 10:8, cleared by writing 1), `busy` (bit 12) |
| 0x17 | `command` | Register access only (`cmdtype` = 0). `aarsize`＝2, `transfer`, `write`, `regno` |

`cmderr` is determined in the following order. Do not start a new command while it is non-zero.

| Value | Condition |
| --- | --- |
| 1 | Written to `command`, `data0`, or `abstractcs`, or read from `data0` during command execution. |
| 2 | Commands not supported by this module (`cmdtype` is non-zero, `aarsize` is not 2, `postexec`, `aarpostincrement`), or CSRs present in the core but not forwarded to the debugger (e.g., `mstatus`). |
| 3 | Registers not present in the hart (floating-point registers, CSRs not present in this core). The specification mandates that if the reason for a register access failure is this, set it to 3. |
| 4 | Issued a command to transfer registers while the hart is active. |

The abstract command becomes `busy` for `CMD_CYCLES` (default 512) clock cycles. This simulates a time-consuming implementation, such as one that executes an instruction sequence to process commands. It is set longer than a single scan, allowing the next write to arrive during execution.

### Debug transfer module

The existing TAP has a 4-bit instruction register. The 5-bit codes (0x10, 0x11) specified in the standard cannot be used, so the following codes were assigned for instructional purposes.

| Instruction | Signedness | Data register |
| --- | --- | --- |
| IDCODE | 0001 | 32 bits. Remains the existing TAP |
| `dtmcs` | 1000 | 32-bit, read-only. `version`＝1, `abits`＝7, `idle`＝1 |
| `dmi` | 1001 | 41 bits: address 7, data 32, operation 2 (0 none, 1 read, 2 write). In Capture-DR, returns the address, the value of the previous read, and status 0. |

TCK is derived from the clock, with a period four times that of the clock. The debug module returns its response well before the next scan, so there is no scenario where `dmi` becomes busy. `dtmcs` does not implement `dmireset` or `dmihardreset`.

### Selected

| Item | Selection |
| --- | --- |
| Overlap of halt request with exceptions and interrupts | Halt takes priority. Exceptions and interrupts occur after resumption |
| Interrupt during execution of one instruction | Not accepted. When stopping execution of one instruction and resuming, it is accepted before the next instruction |
| The position where execution of one instruction ends is EBREAK (`ebreakm`=1) | The cause is execution of one instruction (4). EBREAK has not been executed yet |
| A stop request and the completion of one instruction execution occur simultaneously | The RTL prioritizes the stop request (3) This combination cannot be generated from this debug module and has not been verified |
| A command to the active hart and an unsupported number | Check the hart state (4) first |
| Core reset | Separate from the debug module The core can issue a halt request before starting to run. |

## What to verify

### Two comparisons.

The testbench [`debug_tb.sv`](tb/debug_tb.sv) performs two tasks in parallel.

- **Retirement comparison**: Compares the instructions retired by the core, in order, with the trace (PC, instruction word, written registers and values, memory accesses, trap causes) generated by the ISS. Finally, all words of the data memory and the retirement count are also cross-checked.
- **Debugger script**: Streams JTAG scans one by one and compares the returned bit sequences with expected values. Polling (reading until `dmstatus` and `abstractcs` become the expected values) has an upper limit on the number of attempts; if not reached, it is a failure.

### How to derive expected results

Expected values are created without mirroring the state machines of the core or the debug module.

- **Scan bit sequence**: [`model.py`](model.py)'s `Script` converts the debugger's operations (reading registers, issuing commands and waiting for completion, resuming) into `dmi`'s 41-bit value and the value expected to be returned in the next scan. Bit positions are cross-checked by the self-test against manually calculated values.
- **Position-determined stop**: A halt before the core starts, a halt at EBREAK through `ebreakm`, and single-stepping from that point each have a known stopping position in the program. The ISS calls `Debugger` before executing one instruction, and `Debugger` performs debugger operations (including writing to registers and `dpc`) there. The ISS continues execution with the written value, so the retirement sequence after the debugger's changes becomes the expected value. The ISS also masks interrupts during single-step.
- **Stop position is undetermined**: When a halt request arrives while a program is running, cycle-level timing determines which instruction it stops before. The Python model cannot predict that location. Here, registers and `dpc` are not rewritten. The testbench compares the value read from `dpc` with the PC of the next instruction in the expected retirement trace. It compares each register read with the value written by instructions that have already retired. Regardless of where it stops, if there are missing or duplicate instructions, this comparison or the subsequent retirement comparison will detect it.

### Fixed scenario

In the fixed scenario, about 14,000 instructions retire and the core enters debug mode 52 times.

| Scenario | What to check |
| --- | --- |
| Transfer module | IDCODE and `dtmcs` values |
| Stop before starting | Issue a halt request before releasing the core reset. Stops before the first instruction, `dpc` is 0, cause is 3. The program stores and uses the value written to x5 |
| Halt on EBREAK | Stops at EBREAK after setting `ebreakm` to 1. The cause is 1. Reads the register, rewrites x6, and advances `dpc` to the next instruction. |
| Command error. | Exercise four unsupported command types, a CSR the module does not forward (`cmderr` = 2), and two registers absent from the hart (`f0` and `tselect`, `cmderr` = 3). Check that a pending error blocks commands, that a second command and a data write are handled while busy, and that operation resumes once the error is cleared. |
| Four single-instruction executions. | In order, the four steps execute a normal instruction, a taken branch (`dpc` holds the target), a load, and a misaligned load that raises an exception. In the last case, `dpc` points to the handler. |
| Interrupt and one instruction execution | Raise the interrupt line and stop, then advance the permitted instruction and the next instruction one by one. No interrupt is received. When stopping execution of one instruction and resuming, it is accepted before the next instruction |
| Re-stop at the same location | Resuming without moving `dpc` causes a stop again at the same EBREAK. Move `dpc` to a different label next, and verify that the intervening instructions are not executed. |
| Stop requests during execution (6 times) | Issue requests with varying delays during a loop with loads and stores, an exception on each iteration, a branch taken every other iteration, and interrupts. |
| Commands while running | The command while the hart is active becomes `cmderr`=4 |
| One instruction execution after a halt request (4 times) | Stop in a loop without interrupts, and compare `dpc` with the PC of the next retirement after each one-instruction execution 1 to 4 times |
| Halt requests shifted by one clock cycle (20 times) | Raise the interrupt line each time at the same location in a short loop, issuing requests delayed by one clock cycle each time. To create overlaps with the cycles where interrupts are expected |
| Roll back the EBREAK | Finally, return `ebreakm` to 0 and terminate the program with the final EBREAK. |

The testbench records which pipeline stage the stop request overlapped with by observing the core's internal signals during the cycle entering debug mode. The four cases are during a branch-misprediction flush, just before a faulting instruction, just before an instruction at which an interrupt would be taken, and after a memory stall. Achievement of these four targets has been verified in both configurations.

### Random scenarios

Insert three EBREAKs into the middle of the ISS's random instruction sequence (with loops). At each EBREAK, perform an operation determined by the seed (reading a written register, writing to x1–x9, executing 1–3 instructions, or resuming without moving `dpc`). The EBREAKs in the loop stop each time they are reached. Place a loop without interrupts after the instruction sequence, issuing two stop requests during execution (one with one instruction executed).

### Requirements and goals

[Requirements catalog](requirements.json) lists 6 requirements and 29 targets. Both configurations reach 29 targets with fixed scenarios only.

### Mutation

| ID | Location | Fault | Detection label |
| --- | --- | --- | --- |
| 24 | Core | `dpc` points to the next instruction after the discarded one (one instruction is skipped). | `DBG_DPC` |
| 25 | Core | One instruction execution advances by two instructions. | `DBG_DPC` |
| 26 | Core | Resumption starts one before `dpc` (the same instruction is executed twice). | `ISS_FLOW` |
| 27 | Core | Do not look at `ebreakm` (EBREAK retires as is). | `ISS_FLOW` |
| 28 | Debug module | The abstract command reads and writes the adjacent register (with the least significant bit of the number inverted). | `DBG_DATA` |
| 29 | Debug module | Accepts writes during command execution. | `DBG_CMDERR` |

`--demo-bug 1..6` selects mutations 24 through 29 in this order. Mutation cases are executed in short scenarios excluding long loops. This is because all six types are detected by position-specific stops.

In separate self-tests we edit the debug RTL at ten sites to check that the comparisons fail. The injected defects include accepting an interrupt during a single step, allowing a discarded access to reach memory, failing to acknowledge resume, and failing to retain an error. Rewrites the expected values to also verify that check labels `DBG_DPC`, `DBG_DATA`, `DBG_DTM`, `DBG_CMDERR`, `DBG_STATUS`, and `ISS_MEM` operate.

## Run the example

It runs only with Icarus Verilog.

```sh
python3 examples/local-riscv-debug/run.py --out artifacts/riscv-debug
python3 examples/local-riscv-debug/run.py --profile nightly --out artifacts/riscv-debug-nightly
python3 -m unittest discover -s examples/local-riscv-debug/tests -v
```

Use [Shared procedure](../local-common/README.md). There are two configurations: `debug` (no prediction) and `debug-predict` (dynamic branch prediction). smoke uses a fixed scenario with one random seed (120 instructions in the random portion), while nightly uses three random seeds (500 instructions). The fixed scenario simulates about 400,000 clocks, so this example sets its `--timeout` default to 60 seconds. JUnit reports 18 smoke cases and 22 nightly cases. There are 11 self-tests.

## Evidence

Save evidence of common procedures (`manifest.json`, `builds.json`, per-case `vectors.txt`, `simulation.log`, `wave.vcd`, `result.json`, `coverage.json`, `summary.json`, `junit.xml`). `vectors.txt` contains the program, the expected retirement column, and all lines of the debugger script. Cross-check completion counts: number of retirements, loads, stores, entries into debug mode, and scan counts. The waveform includes JTAG pins, debug module status, and retirement signals, but does not include the clock.

## Scope and exclusions

On 2026-11-21, with Python 3.14 on macOS arm64 and Icarus Verilog 14.0 development version, 18 smoke and 22 nightly cases across 2 configurations, 29 targets, 6 detected mutations, and 11 self-tests succeeded. Additionally, random 400-instruction sequences with seeds 1, 2, 3, 7, 8, 9, 99, 1234, and 4242 also passed. Verilator 5.052 with `--lint-only -Wall`, using the four RTLs in this example and the core `DEBUG=1` configuration, has no new warnings (one pre-existing unused `localparam` warning exists in the incorporated TAP). Yosys 0.70 for YoWASP can synthesize `debug_system`, and no latches remain. This example has not been run on Linux or with kirimasim.

The following items are outside the scope of this exercise.

- **Non-compliant.** is a teaching material that copies part of the RISC-V Debug Specification. The instruction register encodings differ from the specification, and the example omits many optional features and several fields. The results of cross-checking against the specification are in the "Cross-checking against the specification" section below.
- **Features not implemented**: Program buffer, system bus access, triggers, multiple harts and `hartsel`, authentication, `ndmreset` and `hartreset`, halt on reset (`resethaltreq`), `keepalive`, abstract commands to CSRs and memory, `dmi` busy state, and `dmireset`.
- **Privilege**: M-mode only. `dcsr.prv` is fixed at 3, and the combination of `PRIV=1` configuration (U-mode, PMP) and `DEBUG=1` has not been verified.
- **Clock**: Assumes TCK is derived from the clock. Clock-domain crossings with an asynchronous TCK are outside the scope of this example.
- **Limits of independence**: The ISS and debugger models are self-developed and have not been cross-checked with external debuggers (such as OpenOCD).
- **Halt request during execution**: This confirms the time range during which the stop request was issued. These tests do not cover every possible cycle-by-cycle overlap. There are no formal proofs.
- **Performance counters**: Branches discarded when entering debug mode are also counted. This example does not compare them.
- **Stop during WFI** and a halt request coincident with single-stepping have not been checked.

## Cross-checking with the specification

On 2026-11-21, the register definitions and text of the ratified RISC-V Debug Specification 1.0 (repository tag `1.0`, commit `5695c0aaa7a3`) were checked against the subset implemented here. Section numbers are counted from the chapter structure of the main text of that version. The main text is not copied.

Points of agreement:

- **DMI register addresses** (3.14): `data0`＝0x04, `dmcontrol`＝0x10, `dmstatus`＝0x11, `abstractcs`＝0x16, `command`＝0x17.
- **Bits of `dmcontrol`** (3.14): `haltreq`＝31, `resumereq`＝30, `dmactive`＝0. Ignoring `resumereq` simultaneously with `haltreq`, `resumereq` not taking effect on a hart that is not halted, and resetting the module to its initial state by setting `dmactive` to 0.
- **Bits of `dmstatus`** (3.14, 3.13): `allresumeack` and `anyresumeack` = 17 and 16, `allrunning` and `anyrunning` = 11 and 10, `allhalted` and `anyhalted` = 9 and 8, `authenticated` = 7, `version` = 3 (value representing version 1.0).
- **`abstractcs`** (3.14): `busy` = 12, `cmderr` = 10:8 (writing 1 clears it), `datacount` = 3:0. Writing to `command` or `abstractcs`, or reading/writing `data0` during execution sets `cmderr` to 1, or to 4 if the hart is not in the expected state.
- **Register access format** (3.7.1): `cmdtype` = 31:24 (0 indicates register access), bit 23 is reserved, `aarsize` = 22:20 (2 indicates 32-bit), `aarpostincrement` = 19, `postexec` = 18, `transfer` = 17, `write` = 16, `regno` = 15:0. The numbers are GPRs 0x1000–0x101f and CSRs 0x0000–0x0fff, and `dcsr` and `dpc` are traceable by CSR number.
- **`dcsr` and `dpc`** (4.9): CSR numbers 0x7b0 and 0x7b1. `debugver` = 31:28 (4 means "as per this specification"), `ebreakm` = 15, `cause` = 8:6, `step` = 2, `prv` = 1:0 (only M mode, so 3). Value of `cause` (EBREAK = 1, halt request = 3, execute one instruction = 4).
- **Priority of stop causes** (4.9): The specification order has higher priority for halt requests, EBREAK, and single-step execution. The example's `cause` gives a halt request priority over EBREAK. When the one instruction being single-stepped is itself EBREAK, it records EBREAK as the cause.
- **Single-step execution, halt, and resume** (4.5, 4.7, and 4.8): interrupts are disabled during single-step (`stepie` = 0). If the stepped instruction takes an exception, execution halts before the first instruction of the handler. Resume starts at `dpc`.
- **`dtmcs` and `dmi`** (6.1.2): `dtmcs`'s `version` = 3:0 (1 is version 0.13 and 1.0), `abits` = 9:4, `idle` = 14:12, `dmistat` = 11:10. `dmi` has address bits 34 and above, data bits 33:2, and operation bits 1:0 (0 none, 1 read, 2 write). State 0 of the re-read state is success).

Points found and fixed during cross-checking:

- **Read of `dmcontrol.haltreq`**: The specification states that any value may be written, and reading returns 0. This example was reading back the written value, so it was fixed to return 0.
- **Access to registers not present in the hart**: If the access fails because the hart does not implement the register, the specification requires `cmderr` to be 3 (exception). This example set all values to 2. Access to a register absent from the hart reports error 3. Access to a CSR present in the core but hidden from the debugger reports error 2. We added `f0` (0x1020) and `tselect` (0x7a0) to the directed scenarios. Reverting to the pre-fix behavior confirms that the fixed scenario fails with `DBG_CMDERR` and `DBG_STATUS`.

Points left unchanged:

- **Signedness of the instruction register**: The specification's `dtmcs` and `dmi` are 5-bit instructions (0x10 and 0x11), but the existing TAP instruction register is 4 bits, so 1000 and 1001 are used (6.1.2).
- **Not implemented** includes the hart-reset indicators `allhavereset` and `anyhavereset` in `dmstatus`, `ackhavereset` in `dmcontrol`, `ndmreset` and `hartreset`, `dmireset` and `dtmhardreset` in `dtmcs` together with `errinfo` (0 means unimplemented), and the busy and failed states of `dmi`.
- **Writing to `haltreq` and `resumereq` during abstract command execution**: The specification states it should be ignored (recommended). This implementation does not ignore those writes. The debugger script does not include that scene, so it has not been fixed.

## Primary sources

- [RISC-V Debug Specification](https://github.com/riscv/riscv-debug-spec): Cross-checked with the approved version 1.0 (tag `1.0`, commit `5695c0aaa7a3`) (see "Cross-checking with the specification" above). The debug module (Chapter 3), Sdext (Chapter 4), and debug transfer module (Chapter 6) correspond. The main text is not copied.
- [The RISC-V Instruction Set Manual](https://docs.riscv.org/reference/isa/): Handling of EBREAK, exceptions, and interrupts. The core-side specification is in [Exception and interrupt example](../local-riscv-traps/README.md).
- IEEE Std 1149.1: TAP state transitions. Using existing [JTAG TAP example](../local-jtag-tap/README.md). The main text is not copied.
