# Checking built-in UVM register sequences and the faults they miss

[日本語](README.ja.md)

The UVM register abstraction layer (RAL) includes built-in sequences that are ready to use simply by writing the model. These include reset value checks, bit-by-bit write and read, cross-checking of two paths (front and back), and memory walks. This example actually runs them on a small register bank to verify the following three points.

- Bugs that built-in sequences find and bugs they do not find.
- Cases where a specification to exclude registers from the target (exclusion) is required, and the rationale for it. What happens when too many are excluded.
- Functions that do not work in a configuration that does not use DPI (`UVM_NO_DPI`), and their alternatives.

It runs with the official Accellera UVM 2020.3.2 and Verilator 5.052. Try this example after [UVM and RAL examples](../local-uvm/README.md). How to generate RAL from specifications is in [Example of generated RAL](../local-generated-ral/README.md), and how to write register specifications is in [Example of register specification](../local-register-spec/README.md). For positioning, refer to [Verification with UVM](../../docs/method/uvm-verification.md).

## Circuit and specifications

[`reg_bank.sv`](rtl/reg_bank.sv) is a wait-free register bank that uses a subset of APB signals. Addresses are in bytes, and one word is 32 bits.

| Address | Name | Access | Width | Reset values | Behavior |
| --- | --- | --- | --- | --- | --- |
| 0x00 | CTRL | Read and write | 8 | 0xA5 | The upper 24 bits return 0. |
| 0x04 | ID | Read-only | 32 | 0x52475351 | Write is accepted but ignored |
| 0x08 | STATUS | Read-only | 8 | 0 | Number of cycles from reset deassertion Value changes on each read |
| 0x0C | IRQ | Write 1 to clear (W1C) | 4 | 0 | Set by input `events` In the same cycle, set wins over clear |
| 0x10 | SCRATCH | Read and write | 32 | 0 | |
| 0x14 | CMD | Write-only | 1 | 0 | Writing 1 resets CTRL, IRQ, and SCRATCH to their reset values. Reading returns 0. |
| 0x40〜0x7C | Memory | Read and write | 32 × 16 words. | None | Does not reset. |

Any other address returns an error response (`pslverr`) and makes no changes.

```mermaid
flowchart LR
  accTitle: A two-tier approach using built-in sequences and dedicated tests.
  accDescr: Built-in sequences and dedicated tests of the register model drive the bus, and the monitor records all accesses. The Python reference model cross-checks the recorded accesses against the specification table and expected counts.
  T["Register model<br/>Built-in sequences and dedicated tests"] --> A["agent"] --> D["Register bank"]
  D --> M["monitor<br/>Records every access"]
  M --> P["Python reference model<br/>Values, error responses, and counts"]
  T -. "Custom backdoor" .-> D
```

## Execution stages

In a single simulation, execute in the following order. The first half is the embedded sequence, and the second half is the dedicated test.

| Stage | Description | Label reported by the library |
| --- | --- | --- |
| `hw_reset` | `uvm_reg_hw_reset_seq`. Compare the value immediately after reset with the model's reset value | `REG_RESET` |
| `access` | `uvm_reg_access_seq`. Write from the table and read from the back, write from the back and read from the table | `REG_ACCESS` |
| `preload` | Write values different from the reset value to CTRL and SCRATCH (preparation) | `REG_SETUP` |
| `bit_bash` | `uvm_reg_bit_bash_seq`. Write by inverting one bit at a time, and read and compare | `REG_BITBASH` |
| `mem_walk` | `uvm_mem_walk_seq`. For every memory word, write and read back the complement of its address, then write and read back the address itself. | `MEM_WALK` |
| `mirror_after_builtin` | Read all registers other than STATUS, and compare with the model's values (mirror) | `REG_MIRROR` |
| `cross_register` | Write all 0s, all 1s, and values generated from the seed to CTRL and SCRATCH, and compare all registers each time | `REG_MIRROR` |
| `unmapped` | Write to and read from all 42 addresses without assignments, and verify error responses and that registers do not change. | `REG_ALIAS` |
| `w1c` | Set 4 bits in `events`, then clear them one bit at a time. Overwrite the set operation in the same cycle as the clear. | `REG_W1C` |
| `soft_reset` | Write 0 and 1 to CMD, and verify that only when 1 is written, the three registers return to their reset values. | `REG_CMD` |
| `mem_unique` | Write different values to all memory words, then read all words. | `MEM_ALIAS` |

Place `preload` before `bit_bash` because bit bash inverts each bit twice, returning the registers to their initial values. Starting with reset values means that the side effect of resetting other registers to their reset values is not visible even when compared with the mirror later.

`UVM_ERROR` and `UVM_FATAL` issued by the UVM library are received by [`reg_seq_pkg.sv`](tb/reg_seq_pkg.sv)'s `stage_catcher`, which converts them to `CHECK_FAIL` with a stage label and a non-zero exit code.

## Independent expected results

Pass/fail is not determined solely by comparisons within the testbench. The monitor does not perform comparisons; it records all completed accesses as `REGLOG` entries. [`model.py`](model.py) checks the resulting trace in two ways.

- **Values and error responses**: A Python reference model implements the table above and checks each read value and error response. It also tracks W1C and event priority, CMD-based resets, memory, and writes via custom backdoors.
- **Access counts per stage**: Check whether the built-in sequences actually accessed their target registers by comparing the observed counts with those derived from the table. For example, bit bash performs two writes and two reads for each target bit. Excluded registers and bits skipped by the sequence appear in the count.

The reference model does not read the UVM register model or the RTL. The expected value for STATUS uses the cycle numbers recorded by the monitor. It verifies that the numbers increase monotonically, but the numbers themselves are the monitor's values.

One execution of the default configuration (`--profile smoke`) involves 986 accesses. The breakdown is: `hw_reset` 5, `access` 4, `preload` 2, `bit_bash` 732, `mem_walk` 47, and dedicated tests 196.

## What built-in sequences find and do not find

In the RTL `MUTATION` parameter, inject 9 types of errors.

| Mutation | Fault | Detection at all stages | Built-in sequences only |
| --- | --- | --- | --- |
| 1 | CTRL reset value is 0xA4 | `REG_RESET` (reset value check) | Detected |
| 2 | Bit 6 of the written word is written to bit 7 of SCRATCH | `REG_BITBASH` (Bit bash) | Detected |
| 3 | Bit 0 of the read-only ID register incorrectly accepts writes | `REG_BITBASH` (Bit bash) | Detected |
| 4 | Only writes to memory, ignoring one bit of the address | `MEM_WALK` (memory walk) | Detected |
| 8 | Cannot write to bit 31 of memory word 3 | `MEM_WALK` (memory walk) | Detected |
| 5 | Writes to SCRATCH also clear bit 0 of CTRL | `REG_MIRROR` (cross-checking all registers after completion) | **Missed** |
| 6 | Unassigned 0x90 is an alias of SCRATCH | `REG_ALIAS` (testing unassigned addresses) | **Missed** |
| 7 | Bit 2 of IRQ is not cleared | `REG_W1C` (tests using events) | **Missed** |
| 9 | Both memory reads and writes ignore one address bit | `MEM_ALIAS` (different values to all words) | **Missed** |

The runner verifies each time that the four "missed" cases end with a pass for the built-in sequence execution alone (e.g., `builtin-only-mutation5`). Matching with the reference model also passes in this execution. This is not because the model is weak, but because no access that would reveal the error is performed even once. The reason is as follows.

- **Mutation 5 (side effects)**: Bit bash and access checks read only the registers that were written. Neither test reads the other registers, even if their contents have changed.
- **Mutation 6 (alias)**: Built-in sequences access only the addresses registered in the model.
- **Mutation 7 (W1C)**: Bits set by hardware cannot be set to 1 via the bus. In the absence of events, the value remains 0, and bit bash only observes that 0 remains 0.
- **Mutation 9 (memory alias)**: The walk reads word k−1 immediately after writing word k. Even if two words share one memory, the expected value is present at the time of reading. Mutation 4, which causes only writes to shift, is detected because the read word is empty.

## Exclusion specifications and rationale

The built-in sequence can exclude registers from the target by names placed in `uvm_resource_db` (such as `NO_REG_TESTS` and `NO_REG_BIT_BASH_TEST`). The following lists what is excluded and what is not excluded under the default configuration of this example.

| Register | Option | Evidence |
| --- | --- | --- |
| STATUS | Declare fields as volatile. Do not place exclusion names. | The value changes each time it is read. If declared volatile, the reset value check does not read this register, and the Bit bash skips these 8 bits. |
| ID (read-only) | Do not exclude. | The bit-bash sequence checks that writing leaves the value unchanged and detects mutation 3. |
| IRQ (W1C) | Do not exclude. | Suppress event injection during the built-in sequence. However, since the content of the check is only that '0 remains 0', a dedicated test is required. |
| CMD (write-only) | Do not exclude from Bit bash | Bit bash skips write-only fields on its own. In actual measurement, only the 31 unused bits were tested, and a 1 was never written to bit 0. |
| ID, STATUS, IRQ, CMD | `NO_REG_ACCESS_TEST` | No backdoor is provided. Even if not excluded, a warning is issued and it is skipped, but this leaves a record that it was intentionally excluded. |

Verify cases requiring exclusion and cases of over-exclusion through contrasting executions.

| Run the example | Settings | Result |
| --- | --- | --- |
| `status-nonvolatile` | Declare STATUS as non-volatile | Fails with `REG_RESET` even though the circuit is correct (false failure) |
| `status-nonvolatile-excluded` | Place `NO_REG_TESTS` on top of that | Pass. Either declaring the register volatile or naming it in the exclusion list prevents this false failure. |
| `events-during-bash` | Insert `events` during bit bash | Fails with `REG_BITBASH` even though the circuit is correct |
| `events-during-bash-excluded` | Place `NO_REG_BIT_BASH_TEST` on IRQ on top of that | Pass. Registers that the hardware can set at any time have a reason to be excluded |
| `over-exclusion-mutation2` | Place `NO_REG_TESTS` on SCRATCH, which does not need to be excluded, and inject 2 mutations | Only execution of built-in sequences passes. Defects in excluded registers are not found. |

Retain exclusions as a ledger with reasons, and map separate tests to verify the excluded registers. The runner verifies that accesses to excluded registers are actually zero via count cross-checking.

## Items that do not run without DPI, and their alternatives.

The UVM examples in this repository combine Verilator and UVM with `+define+UVM_NO_DPI`. At this time, paths through which UVM directly reads and writes registers by HDL hierarchy names (such as `uvm_hdl_read`) cannot be used.

| Run the example | Settings | Result |
| --- | --- | --- |
| `backdoor-hdl-path` | Set only the HDL path for the register. | `uvm_hdl_read` outputs `UVM_FATAL` (`UVM_HDL_READ`) and stops. Recorded as `REG_ACCESS` |
| `backdoor-none` | Do not set any backdoor | `uvm_reg_access_seq` issues one warning per register and skips. The stage ends with "success", but there are 0 accesses |
| Default | Set a custom backdoor that inherits from `uvm_reg_backdoor` | Cross-checking of two paths works for CTRL and SCRATCH |
| `backdoor-crossed` | Deliberately swap the observation points of the custom backdoor | Fails with `REG_ACCESS`. Verification that backdoor-side comparisons are actually effective |

The custom backdoor (`probe_backdoor`) observes register values via the interface, and writes values using the testbench's `force` and `release`. DPI is not used. Instead, wiring for observation and writing must be written by hand for each register, making it unsuitable for designs with many registers. This example provides only two registers.

As indicated by `backdoor-none`, without a backdoor, access verification ends with only a warning and no action. Without checking the number of warnings and the number of accesses, one may falsely believe verification was performed.

The following sequences are not executed.

- `uvm_mem_access_seq`: No memory backdoor is provided.
- `uvm_reg_mem_hdl_paths_seq`: DPI is required to verify HDL paths.
- `uvm_reg_mem_shared_access_seq`: Targets models with multiple address maps, but this example has only one map.
- `uvm_reg_mem_built_in_seq`: Invokes the above sequences collectively. Invoked individually.

## RAL coverage

The register model has hooks called on every access. This example aggregates two types with that hook.

- **Address map** (`UVM_CVR_ADDR_MAP`): Records whether reads and writes occurred for six registers and memory in the `sample` of the block (14 targets).
- **Field values** (`UVM_CVR_FIELD_VALS`): The register’s `sample` records whether CTRL, SCRATCH, and IRQ have each taken values in all three categories: all zeros, all ones, and other (nine targets).

Enable coverage with `uvm_reg::include_coverage` before building the model, and start aggregating with `set_coverage` after building it. If either is forgotten, the hook is called but records nothing. Run `coverage-off` to check that none of the 23 targets is recorded when coverage is disabled.

Aggregate the value classification with the covergroup written in the register class, and verify that all three bins in the Verilator coverage database (`coverage.dat`) are hit. This class-level covergroup does not distinguish which register supplied a sampled value. The per-register target is determined by the `COVER` line in the log.

One point learned from execution is as follows. For each one-word access, `uvm_mem` in UVM 2020.3.2 calls the block’s `sample` at two addresses: the accessed word and its successor. Accessing the last word of memory records an out-of-range address (0x80) once. In this example, out-of-range records are kept separately as `RAL_SAMPLE_OUTSIDE` and are not counted in coverage. When reading memory address coverage in word units, care must be taken regarding this overlap.

## Requirements and goals

[`requirements.json`](requirements.json) has 8 requirements and 34 targets.

| Requirement | Goals |
| --- | --- |
| `REGSEQ-RESET` | Completion of reset value verification |
| `REGSEQ-BITS` | Completion of bit bash |
| `REGSEQ-ACCESS` | Completion of cross-checking of two paths |
| `REGSEQ-MEMORY` | Memory walk, distinct values for all words |
| `REGSEQ-CROSS` | Cross-checking of all registers after completion, interference between registers, unassigned addresses |
| `REGSEQ-W1C` | Clearing one bit at a time, simultaneous clear and set |
| `REGSEQ-COMMAND` | Reset by CMD |
| `REGSEQ-COVERAGE` | Address map 14 targets, field values 9 targets |

Count coverage goals only in `seed*` runs, which have neither a mutation nor a diagnostic control configuration.

## Run the example

Prepare the UVM library as described in [UVM and RAL examples](../local-uvm/README.md#library-preparation).

```sh
python3 examples/local-uvm-reg-sequences/run.py \
  --uvm-home artifacts/toolchains/full/uvm/1800.2-2020.3.2 \
  --profile smoke --seed 17 --out artifacts/local-uvm-reg-sequences-smoke

python3 -m unittest discover -s examples/local-uvm-reg-sequences/tests
```

`--profile nightly` increases the seed count to three and the number of random iterations in `cross_register` from four to 16. The available options include `--verilator`, `--jobs` (default 4), `--build-timeout` (default 600 seconds), and `--timeout` (limit per simulation, default 30 seconds). Build once, embed ten mutation variants into a single executable, and select at runtime via `+MUTATION`.

JUnit reports 26 smoke cases and 28 nightly cases. Breakdown: 1 build, 1 normal execution (3 for nightly), 9 mutations, 4 executions with only built-in sequences, 5 exclusion controls, 3 backdoor controls, 1 with coverage disabled, 1 goal evaluation, 1 source freshness check.

The output directory saves `manifest.json`, `summary.json`, `junit.xml`, build logs, UVM library hash, per-execution logs, waveforms, `coverage.dat`, and `result.json`. `result.json` contains the number of accesses per stage, the hit count of the covergroup, and the IDs of errors reported by the library.

## Verification scope and limitations

- The example has one address map, a fixed 32-bit register width, and zero bus wait states.
- The behavior of the built-in sequence was verified by reading and executing the UVM 2020.3.2 source code. Not cross-checked against the clause numbers in the body of IEEE 1800.2-2020 (unmatched). With other versions of UVM, the skip conditions and warnings may differ.
- There is only one field per register. It does not handle combinations of multiple fields, field-level accesses, byte enables, or read-clear (RC) fields.
- The backdoor test does not exercise DPI access through the HDL path. The custom backdoor covers two registers. It provides no memory access.
- The four types of 'misses' are the results of this circuit and this sequence. For example, mutation 5 would be found if there were a step to read CTRL after bit-bashing. Which errors are missed depends on the register order and values.
- The expected value of the reference model's STATUS depends on the cycle number recorded by the monitor.
- This example needs the UVM class library and is built with Verilator. It does not run on Icarus Verilog. On 2026-12-26 a trial with kirimasim 0.7.3 and UVM 2020.3.1 ran every case. The runs that read covergroup bins stopped at that check, because the coverage file does not name the bins ([status](../../docs/case-study-kirimasim/README.md#when-kirimasim-supports-uvm)).

## Verification record

Confirmed on 2026-11-21 with macOS arm64, Python 3.13, Verilator 5.052, and Accellera UVM 2020.3.2.

- smoke (seeds 17 and 5) and nightly passed, and JUnit had 26 and 28 items.
- All nine mutations were detected with the expected labels, and it was confirmed that four of them are missed when running only the built-in sequences.
- Fifteen self-tests passed. Verifies the table of expected counts, recalculates the reference model, determines pass/fail, reads the coverage database, and checks for command-line errors. UVM build is not performed.
- The RTL has no warnings from `verilator --lint-only -Wall` for all mutations 0 through 9.
- In preliminary small trials, it was confirmed that the covergroup within the class and `force` and `release` via the interface work with the fixed version of Verilator.
- This example has not been run on Linux.

On 2026-12-26 the reference model changed. A four-state simulator shows unknown read data during the first write to a memory word. The model now ignores it on a write and still refuses it on a read. With the new test, 16 self-tests pass. The [record of that day](../../PROVENANCE.md#dram-and-status-20261226) has the runs.

## Reference materials

- Accellera UVM 2020.3.2: `src/reg/sequences/` (names of targets and exclusions for each sequence), `src/reg/uvm_mem.svh` (calls to coverage hooks), `src/dpi/uvm_hdl.svh` (behavior when DPI is absent). The source is not reproduced.
- IEEE 1800.2-2020 (Register Abstraction Layer). The clause number is unmatched.
