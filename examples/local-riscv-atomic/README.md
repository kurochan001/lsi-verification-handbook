# Verifying LR/SC and AMOs with reservation history and litmus tests

[日本語](README.ja.md)

When two harts read and write the same memory value, if the other hart's write occurs between the read and the write, the update is lost. The RISC-V "A" extension defines two mechanisms to prevent this. A pair of load-reserved (LR) and store-conditional (SC), and atomic memory operations (AMOs) that read and write in one instruction. This material verifies which operations cause SC to fail and that no other operations intervene during AMO execution. Furthermore, for small programs such as spin locks built with LR/SC, the set of possible outcomes is cross-checked against the exhaustive search of an abstract model.

The same method as [Store buffer and FENCE examples](../local-store-buffer/README.md) (exhaustive search of the abstract model → result set → providing representative execution traces to RTL) is used. Refer to [Processor verification workflow](../../docs/method/processor-verification.md) for the positioning within the overall processor verification.

## Target circuit and operations

```mermaid
flowchart LR
  accTitle: Operation ports for two harts and shared memory with reservation
  accDescr: Operations for the two harts enter from a single request port with hart numbers attached. LR reads shared memory and creates a reservation for that hart. SC writes and returns 0 if the reservation is valid and the address matches, otherwise, it does not write and returns 1. Writes from the other hart invalidate reservations in the same reservation set. AMO reads in cycle 1 and writes in cycle 2, and accepts no requests during that period. Responses are held per hart.
  H0["Hart 0 operations"] --> P["Request port<br/>hart, operation, address, data"]
  H1["Hart 1 operations"] --> P
  P --> M["Shared memory<br/>4 words"]
  P --> R["Per-hart reservation<br/>valid bit and address"]
  M -->|&quot,A peer's write invalidates the reservation&quot,| R
  R -->|&quot,SC success or failure&quot,| M
  P --> A["AMO<br/>read-then-write (2 cycles)"]
  A -->|Requests are not accepted in the middle.| P
  M --> Q0["Response from Hart 0"]
  M --> Q1["Response from Hart 1"]
```

[`atomic_mem.sv`](rtl/atomic_mem.sv) has a shared memory of 4 words × 32 bits and reservations per hart. The input is a single request port with a hart number, accepting one operation per cycle. **This is not a processor core that executes instructions.** is a circuit that extracts only the effects of LR/SC and AMO on memory and reservations. There is no store buffer, and writes become visible to all harts starting from the next cycle after acceptance.

| Operation | Behavior | Response data |
| --- | --- | --- |
| LOAD | Read word | Read value |
| STORE | Write word | 0 |
| LR | Read word and set reservation for this hart at this address | Read value |
| SC | Write if reservation is valid and address matches LR Reservation for this hart is cleared regardless of success or failure | Success is 0, failure is 1 |
| AMO | Read the old value in cycle 1, and write the operation result in cycle 2 | Old value |

AMO operations consist of 9 types: 32-bit AMOSWAP, AMOADD, AMOXOR, AMOAND, AMOOR, AMOMIN, AMOMAX, AMOMINU, and AMOMAXU. 64-bit instructions are not handled.

There is one response per hart, which is held until that hart receives (`resp_ready`). A hart cannot submit another request while its previous response is still pending. Requests from the other hart are accepted.

## Reservation rules: As specified by the ISA, and as selected in this material

The ISA broadly permits SC to fail. The ISA permits a store-conditional to fail spuriously. In contrast, the conditions under which it must fail are specified. The circuits in this textbook select one specific behavior among them. The testbench determines pass/fail based on this selection, not the ISA.

| Item | Handling of the ISA (a summary of [Section 12.1.2](https://docs.riscv.org/reference/isa/v20260120/unpriv/a-st-ext.html#sec:lrsc) in my own words) | Choices made in this tutorial |
| --- | --- | --- |
| SC without reservation | Always fails | Failures |
| SC after the peer hart writes to the reservation set | Always fails | Fails. Same for STORE, successful SC, or AMO |
| SC after my own SC (regardless of success or failure) | Always fails (the reservation is used only once as a pair with the most recent LR) | Failures |
| SC to an address different from the LR | Always fails if outside the reservation set. Implementation-defined if within | Failure if addresses do not match |
| Size of the reservation set | Implementation-defined (range including the read bytes) | `GRAIN=0` is 1 word, `GRAIN=1` is 2 adjacent words |
| SC after its own STORE/AMO | Implementation-defined | Maintain reservation (succeed) |
| Second LR | The reservation is updated to the new LR | Same |
| Failure without cause | Permitted | Do not occur |
| Failure return value | Non-zero value | 1 |
| Reset | － | Cancel the reservation, response, and in-progress AMO, and set memory to 0 |

This design never fails an SC spuriously. The testbench therefore reports `ATOM_SC` if an SC that should succeed returns failure. Even if this testbench marks another implementation compliant with the ISA as failed, that implementation does not necessarily violate the ISA.

## What to verify

### Expected value: determined from the operation history

The `Plan` of [`run.py`](run.py) generates all outputs per cycle (acceptance of requests, responses from the two harts, and all words of shared memory). Whether SC succeeds is determined by examining the operation record from reset, without mapping the RTL reservation register.

1. Find the most recent LR or SC of that hart. If none, fail. If SC, fail.
2. If the LR address differs from the SC address, it fails.
3. If a write from the peer hart to the same reservation set occurs after that LR, it fails.
4. If none of the above conditions are met, it succeeds.

Calculate the AMO result directly from the definition of each operation (for signed comparisons, convert to signed integers in Python and compare).

### Fixed scenario

After reset, apply the following scenarios in order. The scenario declares the expected success or failure of every SC in advance. A discrepancy with `Plan` is an error.

- An SC that succeeds, and the second SC immediately following it. An SC with no reservation.
- Stores, successful SCs, and AMOs from the other party between LR and SC. Since the other party's failed SC writes nothing, the reservation remains.
- SC to an address different from the LR address. After two successive LRs, SC succeeds at the newly reserved address and fails at the previous one.
- SC (success) after own stores and AMOs.
- Store from the other party to the adjacent word. Succeeds in `GRAIN=0` and fails in `GRAIN=1`. Writes to a different reservation set succeed in both cases.
- 9 types of AMOs. MIN and MAX include values where the magnitude order is reversed between signed and unsigned (such as `0x80000000` and 1).
- In the second cycle of the AMO, issue a request from the same hart as the other party's hart. Both are stalled.
- A scenario where responses from both harts wait simultaneously. Requests from harts with remaining responses are stalled.
- Unknown operation numbers and AMO operation codes (not accepted).
- Reset during the second cycle of the AMO while a reservation is present. SC fails after reset.

### Litmus test

[`litmus.py`](litmus.py) explores all execution orders when two harts execute the same program. Treat one memory operation as one step and try all possibilities for which hart advances next. Both harts increment a shared counter by one, and the final value is the result.

| Program | Operations of each hart | Number of states | Results (counter, hart that failed SC) |
| --- | --- | --- | --- |
| `spinlock` | Read the lock with LR; if non-zero, retry. Write 1 with SC; if it fails, retry. Read the counter and write +1. Write 0 to the lock | 62 | 2 (no failures), 2 (hart 0 failed), 2 (hart 1 failed) |
| `lrsc` | Read the counter with LR and write +1 with SC. If it fails, retry | 17 | The same three cases as above |
| `amoadd` | Add 1 with AMOADD | 5 | 2 |
| `plain` | Read with LOAD, write +1 with STORE | 13 | 1, 2 |
| `taslock` | Read the lock with LOAD; if it is not zero, retry. Write 1 with STORE. Same as `spinlock` | 64 | 1, 2 |

- In `spinlock`, none of the 62 states places both harts in the critical section at once. The critical section runs from reading the counter through releasing the lock.
- In `taslock`, checking the lock and acquiring it are separate operations. In 13 reachable states both contenders are in the critical section. A result where the counter becomes 1 always passes through this overlap.
- There is no result where both harts' SCs fail. One hart's SC fails only when the other hart has already succeeded. The successful hart issues no further SC.

The runner extracts one shortest execution trace per result (12 in total) and provides them to the RTL. At that time, it also verifies that the response predicted by the abstract model and the `Plan`'s expected values match for all operations. The two are models written separately.

The testbench derives the litmus-test outcomes from **The actual RTL response**.

- Read the final counter value from shared memory, record which hart received an SC failure response, and emit `COVER litmus/…`.
- If the counter is not 2 in `spinlock`, `lrsc`, or `amoadd`, then `ATOM_LITMUS`.
- During `spinlock`, record the hart whose SC acquired the lock as its holder. Report `ATOM_MUTEX` if another hart's SC succeeds before the holder writes zero to release the lock.

RTL errors are usually found first by cross-checking responses or memory (e.g., `ATOM_SC`). `ATOM_LITMUS` and `ATOM_MUTEX` are checks to stop if the Python search or expected values were incorrect. We verify that these two work using self-tests.

This is a confirmation for the given real matrix. This does not mean that all execution orders of the RTL were explored.

### Check label

| Label | Checks |
| --- | --- |
| `ATOM_SC` | SC response (success 0 / failure 1) differs from expectation |
| `ATOM_DATA` | Responses of LOAD, LR, AMO, and STORE differ from expectation |
| `ATOM_MEMORY` | One of the shared memory words differs from expectation |
| `ATOM_AMO` | Request was accepted on the second cycle of AMO |
| `ATOM_FLOW` | Request acceptance and presence of response differ from expectation |
| `ATOM_X` | X is present in acceptance, response, and memory |
| `ATOM_LITMUS` and `ATOM_MUTEX` | The litmus test result is impossible for that program |

### Target and count

[Requirements catalog](requirements.json) lists 5 requirements and 40 targets. In both configurations, the fixed scenarios and litmus tests alone (391 rows) reach all 40 targets. The targets for `reason/…` indicate that the requests issued by the scenario with intent for that scenario were accepted. The success or failure of SC is verified by matching the responses.

From the RTL signals, the testbench counts completed rows, accepted LOAD, STORE, LR, and AMO operations, and successful and failed SC responses received. It compares the counts with the plan.

Random stimulus determines the hart, operation, address, data, and response reception each cycle using a random number. The ratio of SC and LR is increased, values at signed boundaries are mixed, and resets are occasionally injected.

## Detection of misimplementation

| ID | Fault | Detection label | Scenario where it is found |
| --- | --- | --- | --- |
| 1 | Does not cancel the reservation on the peer hart's STORE | `ATOM_SC` | LR → peer's STORE → SC |
| 2 | SC does not check the address | `ATOM_SC` | SC to an address different from the LR |
| 3 | A successful SC leaves the reservation intact | `ATOM_SC` | Second SC |
| 4 | Does not hold the memory during the second cycle of AMO | `ATOM_AMO` | Peer's STORE during the middle of AMO |
| 5 | The failed SC writes | `ATOM_MEMORY` | The response is correctly 1, but the memory changes |
| 6 | Compare AMOMIN and AMOMAX as unsigned | `ATOM_MEMORY` | Comparison of `0x80000000` and 1 |

Mutation 5 is not found in tests that only check the response. It can be detected because all words of shared memory are cross-checked every cycle.

Specifying `--demo-bug 1..6` also injects mutations into normal cases. Exit code 1 is the expected result.

## Run the example

Run the commands from the repository root with Python 3.10 or later and Icarus Verilog.

```sh
python3 examples/local-riscv-atomic/litmus.py
python3 examples/local-riscv-atomic/run.py --out artifacts/riscv-atomic
python3 examples/local-riscv-atomic/run.py --profile nightly --out artifacts/riscv-atomic-nightly
python3 -m unittest discover -s examples/local-riscv-atomic/tests -v
```

Use [Shared procedure](../local-common/README.md). The configuration is `word` (`GRAIN=0`) and `pair` (`GRAIN=1`). Add random stimulus of 600 cycles × 1 seed for smoke and 6,000 cycles × 3 seeds for nightly, in addition to the fixed 391 lines (the number of cycles is 3 times the `--iterations` value). JUnit has 18 cases for smoke and 22 cases for nightly.

## Evidence

Evidence of common procedures remains in the output destination.

- `manifest.json`: inputs and expected values for every case, configuration, seed, and the SHA-256 hashes of the source and `litmus.py`.
- Per-case `vectors.txt`, `simulation.log`, `wave.vcd`, and `result.json`.
- `coverage.json`: 40 targets per configuration and the cases that reached them.
- `summary.json` and `junit.xml`: Planned and completed counts, mutation detection, and overall judgment.

There are 13 self-tests. In addition to the common three (seed reproducibility, all configurations and six mutations, `--demo-bug`), verify the following.

- The result set of `plain` counted without exploration (1 and 2) matches the result of exploration.
- The results of `spinlock` and `lrsc` have only three patterns, and the counter is always 2. `spinlock` has no overlapping states, while `taslock` has overlapping states. The number of states for the five programs.
- SC determination from the operation history (no reservation, adjacent word, reads do not affect, after the other party's SC).
- AMO operations, including operands ordered differently by signed and unsigned comparison, overflow, and undefined operation codes.
- All targets are met using only fixed scenarios.
- Additional edits to the RTL exercise checks that no predefined mutation triggers: `ATOM_DATA`, `ATOM_FLOW`, `ATOM_X`, and `ATOM_SC` for an SC that always fails.
- Even with correct operations and consistent expected values, the program stops at `ATOM_LITMUS` and `ATOM_MUTEX` if the result is impossible.
- Applying the `pair` vectors to the `GRAIN=0` circuit triggers `ATOM_SC` in the adjacent-word scenario.

## Verification scope

On 2026-11-21, both configurations were tested on macOS arm64 with Python 3.14.7 and the Icarus Verilog 14.0 development build (`ca6b8d3`). All 18 smoke cases, 22 nightly cases, 40 coverage goals, and 13 self-tests passed. Each configuration detected all 6 mutations, giving 12 detections in total. Seeds 1, 2, 3, and 99 also pass for 4,500 cycles. Verilator 5.052 `--lint-only -Wall` produces zero warnings for all mutations 0 through 6 with `GRAIN` at 0 and 1. We also confirmed that it can be read with the YoWASP version of Yosys 0.70 `synth`. This example has not been run on Linux or with kirimasim.

The following items are outside the scope of this exercise.

- **Integration into the core** excludes instruction decoding, pipelining, LR/SC handling across interrupts or exceptions (including whether a trap clears a reservation), and context switches.
- **The entire memory model** excludes checking the RVWMO axioms, particularly those for paired LR/SC operations, reservation implementation with store buffers or caches, and configurations with three or more harts. Store visibility delays are covered in [Store-buffer example](../local-store-buffer/README.md).
- **Exhaustiveness of the reservation set**: The reservation set size has only two possibilities. Cache line granularity, byte and halfword accesses, unaligned addresses, and implementations that do not check address matches (where SC succeeds if within the set) are not covered.
- **Failure without cause**: this circuit never produces a spurious SC failure. To check an implementation that permits spurious SC failure, the checker must allow SC to fail even when the reference model would predict success.
- **Progress**: It is not verified that spinlocks or LR/SC loops will eventually succeed. The ISA requires eventual success for short loops of a specified form ([Section 12.1.3](https://docs.riscv.org/reference/isa/v20260120/unpriv/a-st-ext.html#sec:lrscseq)), but their conditions and fairness are out of scope. The exploration only uses the fact that states including retries are finite.
- **Ordering specification**: `aq` and `rl` bits of AMO and LR/SC are not handled. All operations of this circuit are executed in a single total order.
- **Proof**: No formal proof. Verification of the result set is performed by exhaustive search of the abstract model and by its representative execution traces.

## Primary sources

- [The RISC-V Instruction Set Manual, Volume I (v20260120) Section 12.1 "A" Extension for Atomic Instructions, Version 2.1](https://docs.riscv.org/reference/isa/v20260120/unpriv/a-st-ext.html) covers LR/SC, reservation sets, and mandatory SC failures in 12.1.2, eventual success of SC in 12.1.3, and AMO operations and semantics in 12.1.4. The main text is not copied; the table above is summarized in my own words.
- [Ibid. Appendix "RVWMO Explanatory Material"](https://docs.riscv.org/reference/isa/v20260120/unpriv/mm-eplan.html): Concept of Store buffering (SB) litmus test.
- The address width, operation ports, response-hold behavior, two reservation-set sizes, and two-cycle AMO operation are specific to this example.
