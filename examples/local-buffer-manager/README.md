# Conservation properties for linked-list buffer management

[日本語](README.ja.md)

Network switches and communication receive circuits manage buffers to hold data by number. Free buffers are placed in the free list, buffers for received packets are linked to per-destination queues, and they are returned after transmission is complete. Lists are typically connected using a 'next number' table (next-pointer) for each buffer. Mistakes in this management cause the following issues.

- **Leak**: A released buffer never returns to the free pool. The number of free buffers keeps falling until processing stops.
- **Double free**: Returning the same buffer twice allows two packets to use the same buffer.
- **Link break**: Forgetting to write the "next number" causes the queue to connect to another list midway.

In all cases, symptoms appear only after a long time has passed since the occurrence, making these errors difficult to detect through output comparison alone. In this material, the invariant that "each buffer resides in exactly one of the following: the free list, one of the queues, or held by the reader" is verified via cycle-by-cycle simulation checks and formal proofs over all input sequences.

Management of physical registers with a similar structure is described in [Rename table, free list, and ROB example](../local-rename-rob/README.md). That one uses a bitmap-based free list, while this one uses a linked list. The positioning across the entire memory is described in [Memory verification procedure](../../docs/method/memory-verification.md).

## Specification

[`buffer_manager.sv`](rtl/buffer_manager.sv) holds NB buffers and NQ queues. The free list and all queues share a single linked list of 'next index' tables `nxt`, each having a head, a tail, and a count.

| Operation | Input | Behavior | When not accepted |
| --- | --- | --- | --- |
| Enqueue | `enq_valid` and `enq_q` | Connect the buffer at the head of the free list (`enq_id`) to the tail of queue `enq_q` | Free list is empty (`enq_ready` is 0) |
| Dequeue | `deq_valid` and `deq_q` | Detach the buffer at the head of queue `deq_q` (`deq_id`) and hold it | Queue is empty (`deq_ready` is 0) |
| Return | `rel_valid` and `rel_id` | Return the held buffer to the end of the free list | The buffer is not held (`rel_ready` is 0) Make no changes |

The decisions are as follows

- **Operations in the same cycle**: The three operations may arrive in the same cycle, and each observes the state at the beginning of the cycle Buffers returned in that cycle are not used for injection in the same cycle A buffer cannot be returned in the same cycle in which it was taken.
- **Enqueue and dequeue of the same queue**: When there is only one element in the queue, that one element is dequeued and a new one is enqueued. Both the head and the tail now point to the newly enqueued buffer.
- **When the free list has one element or is empty**: When one element is dequeued from a free list with one element and one element is returned simultaneously, the returned buffer becomes both the head and the tail. The same applies when returning to an empty free list.
- **Rejection of double free**: Do not accept returns of free buffers (including second returns) or buffers in the queue. The circuit remembers held buffers one bit at a time.
- **Reset**: Synchronous reset. All buffers are arranged in order in the free list, the queue is empty, and there are no held buffers.
- **Visibility of ready**: `enq_ready`, `deq_ready`, and `rel_ready` output values corresponding to their inputs (`deq_q` and `rel_id`) even in cycles where valid is 0. The testbench compares this value with the model even in cycles without valid.

## Configuration

| File | Description |
| --- | --- |
| [`rtl/buffer_manager.sv`](rtl/buffer_manager.sv) | The target circuit. In `` `ifdef FORMAL``, formal properties |
| [`tb/buffer_manager_tb.sv`](tb/buffer_manager_tb.sv) | One-cycle stimulus per line and table checks every cycle |
| [`model.py`](model.py) | Expected values. Written using only Python lists and sets, with no table for the "next number" |
| [`run.py`](run.py) | [Shared simulation runner](../local-common/README.md) plugin |
| [`formal.py`](formal.py) | [Shared formal verification procedure](../local-formal-common/README.md) plugin |
| [`requirements.json`](requirements.json) | 6 requirements and 17 targets |
| [`tests/`](tests/test_example.py) | 15 runner and model self-tests |

Simulation configuration: `b16-q4` (16 buffers, 4 queues) and `b8-q2` (8 buffers, 2 queues).

## How to run

```sh
python3 examples/local-buffer-manager/run.py --out artifacts/buffer-manager
python3 examples/local-buffer-manager/run.py --profile nightly --out artifacts/buffer-manager-nightly
python3 examples/local-buffer-manager/formal.py --out artifacts/buffer-manager-formal
python3 -m unittest discover -s examples/local-buffer-manager/tests -v
```

For formal verification, use the fixed-version YoWASP-based Yosys and SBY environment ([Shared formal verification procedure](../local-formal-common/README.md)).

## What simulation checks

[`model.py`](model.py) maintains a free list as a first-in-first-out list, a queue as a list, and held buffers as a set. The order of the free list is determined by the specification (returned buffers go to the end), so the buffer number to be injected can be predicted, and the testbench compares the numbers directly.

The testbench compares outputs immediately after providing inputs for each cycle, and after the clock, it traverses all lists using the circuit table (output ports for checking). The traversal does not use the model.

| Check label | Description |
| --- | --- |
| `BM_FULL`, `BM_EMPTY`, and `BM_RELEASE` | Whether to accept or reject injection, extraction, and return is the same as the model. |
| `BM_ID` | Buffer numbers for accepted injections and extractions |
| `BM_LINK` | Per cycle: the last element reached by traversing each list by its count is the end of that list. |
| `BM_DOUBLE` and `BM_LEAK` | Every cycle: buffers exist in two or more locations or in no location |
| `BM_COUNT` | Every cycle: the number of free list entries and each queue matches the model |
| `BM_RESET` and `BM_X` | After reset: no buffers are held, and outputs and tables contain no X |
| `BM_TIMEOUT` | A line does not finish (label distinct from the check) |

When a link breaks, leaks and duplicate locations usually occur simultaneously, so `BM_LINK` is reported first.

### Directed scenarios and goals

The fixed scenario has 72 lines in `b16-q4` and 46 lines in `b8-q2`. The cases include dequeuing from an empty queue, appending at the tail, returning a buffer twice, and attempting to return a queued or already-free buffer. They also cover simultaneous enqueue/dequeue at occupancies one and two, exhausting the free list and rejecting the next enqueue, return to an empty free list, enqueue and return with one free entry, all three operations together, holding every buffer, reuse after return, and reset with buffers in use.

In the simultaneous injection and extraction scenario, new buffer numbers are arranged to differ from the old "next number" of the tail buffer. The table immediately after reset is linked in number order, so simply injecting them in order may leave some links missing, yet the correct number remains by chance, making the error invisible.

[Requirements catalog](requirements.json) has 6 requirements and 17 goals; either configuration reaches all 17 goals with fixed scenarios alone. Random stimulus can issue the three operations simultaneously, each with its own probability. Three quarters of returns select a currently held buffer. The remaining quarter selects an arbitrary buffer number. Check six counts: input rows, accepted enqueues, accepted dequeues, accepted returns, rejected returns, and resets.

## Seven errors and the tests that find them

| ID | Fault | Simulation | Formal counterexamples |
| --- | --- | --- | --- |
| 1 | Returning a buffer that is removed from the held set but not linked to the free list (leak) | `BM_LEAK` | `ai_cover` |
| 2 | Receiving a return for a buffer that is not currently held (double free) | `BM_RELEASE` | `ap_release_held` |
| 3 | When inserting into a non-empty queue, do not link from the old tail to the new buffer. | `BM_LINK` | `ap_tail` |
| 4 | When simultaneously inserting and removing from a single queue, set the head to 'the next buffer after the removed one'. | `BM_LINK` | `ap_tail` |
| 5 | Handle removal from an empty queue. | `BM_EMPTY` | `ap_deq_nonempty` |
| 6 | Handle insertion into an empty free list. | `BM_FULL` | `ap_enq_room` |
| 7 | When simultaneously inserting and returning in a single free list, set the head to 'the next buffer after the removed one'. | `BM_LINK` | `ap_tail` |

- **Mutation 1** does not appear in the output for a long time. Space decreases one by one, and insertion stops only when it is exhausted. The conservation-law check finds the error in the cycle where it was forgotten to be returned.
- **Mutations 4 and 7** is an error only in the case where the list becomes empty and one item is inserted in the same cycle. For lists with more than one item, advancing the head to the next is correct, so the same approach applies.
- For **Formal mutation 1**, the expected failure is the global auxiliary invariant `ai_cover` (every buffer is accounted for), rather than the property for one selected buffer (`ap_no_leak`). This is because the solver searching for a counterexample may choose a buffer different from the leaked one.

`--demo-bug 1`~`7` can introduce an error into the plan for the normal circuit.

## Properties to prove formally

[`formal.py`](formal.py) proves the properties in the RTL’s `` `ifdef FORMAL`` block. The initial reset is the only input constraint. The three operations can occur with any value, even in the same cycle.

The properties are written for one freely chosen buffer `f_b` (`anyconst`). Traverse each list by its count, add the number of times `f_b` is encountered and whether it is held, and count the locations.

| Checks | Description |
| --- | --- |
| `ap_no_leak` and `ap_no_double` | The location of the chosen buffer is exactly one. |
| `ap_tail` | For a non-empty list, the last element traversed is the tail. |
| `ap_release_held`, `ap_deq_nonempty`, and `ap_enq_room` | Accept a return only for a held buffer, a dequeue only from a nonempty queue, and an enqueue only if the free list is nonempty. |

A property about the selected buffer alone is insufficient for induction. In unreachable states, the lists of other buffers may be corrupted, and the location of a buffer selected from them may change. Therefore, four auxiliary invariants for all buffers are proved as assertions in the same task. They are not specified as assumptions (assume).

| Auxiliary | Description |
| --- | --- |
| `ai_distinct` | No list encounters the same buffer twice. |
| `ai_disjoint` | Lists do not overlap with each other, and lists do not overlap with held buffers. |
| `ai_cover` | Every buffer exists somewhere. |
| `ai_counts` | The sum of counts is NB, and no individual count exceeds NB. |

`scenario-cover` checks that five scenarios are reachable: a rejected enqueue, simultaneous enqueue and dequeue on one queue, simultaneous enqueue and return with one free list, a rejected return, and three simultaneous operations on different queues.

### Provable size

The proof uses Z3-based k-induction (depth 2. It uses a one-step induction argument and covers input sequences of arbitrary length.

| Configuration | Buffer queue | Proof |
| --- | --- | --- |
| `b4-q2` | 4 and 2 | Holds (approx. 30 seconds) |
| `b4-q4` | 4 × 4 | Proven (approx. 2 minutes) |

For the two eight-buffer configurations (8/2 and 8/4), the inductive step did not finish within a few minutes. The properties remain unproved for those configurations. The 8-buffer and 16-buffer cases are verified using simulation only. At depth 1 this setup supplies no induction hypothesis about preceding cycles, so that depth cannot be used.

## Verification scope and limitations

- **Excluded items**: Buffer contents (data), multiple input/output ports, queue priority, discard policy when full, error correction, RAM-based table implementation, and read latency.
- **Environmental assumptions**: A buffer cannot be returned in the same cycle in which it was taken. This promise is enforced by the circuit, and the testbench generates stimuli based on this premise.
- **Proof size**: The unbounded proof covers configurations with up to four buffers. Traversing the structure takes work proportional to the buffer count, so larger configurations cost more to check.
- **Independence**: The same person wrote the model and RTL using the same specification. Each cycle, the checker recomputes buffer-conservation counts directly from the circuit tables, independently of the reference model.

## Verification record

Confirmed on 2026-11-21 with macOS arm64, Python 3.13, Icarus Verilog 14.0 development version, Verilator 5.052 (lint only), YoWASP version Yosys 0.70 and SBY, and Z3 4.15.3.

- smoke (seeds 17, 3, 100) and nightly (`--timeout 60`) passed. JUnit reports 20 cases for smoke and 24 for nightly. Per configuration, there is one directed case, one random case for smoke or three for nightly, seven mutations, and one verdict covering requirements and goals. Both configurations achieved 17/17 targets.
- Formal verification: all 18 cases (2 configurations × 9 tasks) proceeded as scheduled. 2 proofs, 2 reachability checks, and 14 mutation counterexamples. Under high load, the overall process took approximately 4 minutes; proofs took approximately 30 seconds for `b4-q2` and approximately 2 minutes for `b4-q4`.
- All 15 self-tests passed (no skips).
- The RTL, with `--lint-only --Wall`, has zero warnings for both configurations and the four-buffer configuration with mutations 0 through 7.

Twelve errors not in the plan were inserted one by one into the copied RTL and applied to the smoke functional cases (fixed scenario and random).

| Result | Count | Description |
| --- | --- | --- |
| The fixed scenario detected both configurations. | 9 | Examples include an incorrect tail, count, or link order after reset, taking the enqueue ID from the tail, failing to mark a dequeued buffer as held, returning a buffer without valid, miscounting simultaneous operations on one queue, mishandling a return to an empty free list, or treating a one-entry queue as empty. |
| Fixed as a test omission. | 1 | The initial fixed scenario missed the error where simultaneous insertion and extraction of two queues did not link. Because the new buffer number happened to be the same as the old tail's "next number." The order was changed so that it is found by the fixed scenario. |
| Items that remain passed | 2 | Reset values for the head and tail of an empty queue Not used while the count is 0, and overwritten on the first insertion, so there is no difference in behavior |
