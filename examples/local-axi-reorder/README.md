# AXI4 response reordering and per-ID ordering

[日本語](README.ja.md)

Connect a buffer for new B responses and read bursts to the existing [AXI4 RAM](../local-axi4/README.md). Verify that the shared memory is preserved and that response ordering within the same ID is maintained even when B/R responses of different IDs are swapped.

## Buffer and ordering rules

```mermaid
flowchart TD
  accTitle: Response scheduler that preserves ordering for the same ID
  accDescr: Fetch responses from the existing RAM into the buffer and return them by selecting from the head of each ID.
  M["Requestors: AW, W, and AR"] --> U["Existing AXI4 RAM: shared memory"]
  U --> B["Store B responses and completed R bursts"]
  B --> Q["Only the oldest transaction with the same ID is considered as a candidate"]
  Q --> S["Select the new transaction among the candidates"] --> O["Hold B and R responses and return them to the requester"]
  E["release_enable"] --> S
```

It supports 32-bit data, 2-bit ID, 8 KiB size, and aligned INCR bursts of 1 to 4 beats The buffer holds 2 or 4 transactions per direction, and W data flows to the existing RAM in the order of AW acceptance On R, the arbiter selects a response after the entire burst has been buffered and retains the selection through the last beat. The example implements neither interleaved R responses nor W-data interleaving.

`release_enable` is the scheduling input for this course material 0 stops selection of new responses but does not retract already-present VALID. The test collects all responses before setting the signal to 1. It considers the head transaction for each ID and selects the one accepted most recently. This selection policy is not a mandatory rule of AXI. It does not add ordering guarantees between reads and writes.

| Aspect | Stimulus | Verdict |
| --- | --- | --- |
| Same ID | Using the same ID multiple times | Acceptance order within the same ID and data of each beat |
| Different IDs | Hold multiple responses before selecting | Observe reordering in both B and R channels |
| Response wait | Stop BREADY and RREADY | Hold VALID, ID, RESP, data, and LAST |
| Partial and zero writes | Change WSTRB | Compare independent byte memory with full RAM |

Python calculates the scheduled order from per-ID queues The SystemVerilog checker verifies ID, RESP, and LAST and compares data with an independent reference memory. Initial values depend on address, and it also detects address swaps. Each configuration has 10 targets and five mutation types: corruption of BID, corruption of RID, reversal within the same ID, RDATA inversion, and withdrawal of a response when `release_enable` goes low. The testbench lowers `release_enable` while a response is being issued and verifies that VALID and the content are held.

## A concrete example returning four responses

The reception order is A→B→C→D, and the IDs are 0→1→0→1. After capturing all responses, candidates are selected from the head of each ID, so the selection policy of this material results in B→D→A→C. B and R each independently apply this rule.

![Preserve the order of ID0 from A to C and ID1 from B to D; this handbook's policy returns them in the order B, D, A, C](../../docs/figures/axi-id-order.svg)

Transactions with the same ID are placed in the same stage and assigned a return number. The B→D→A→C sequence in the figure is the order determined by this handbook's candidate selection policy. AXI does not require all implementations to return responses in this order.

| Return order | Selection candidates | Selected transaction | Relationships maintained within the same ID |
| --- | --- | --- | --- |
| 1 | A and B | B (ID1) | D cannot return before B |
| 2 | A and D | D (ID1) | B to D is complete |
| 3 | A | A (ID0) | C cannot return before A |
| 4 | C | C (ID0) | A to C is complete |

Each row in the table represents one transaction. If R has multiple beats, return up to RLAST of the selected transaction before selecting the next one. Hold selection and response while READY is 0, and do not advance the return order.

## Execution and scope

```sh
python3 examples/local-axi-reorder/run.py --out artifacts/axi-reorder
python3 examples/local-axi-reorder/run.py --profile nightly
python3 -m unittest discover -s examples/local-axi-reorder/tests -v
```

Use [Shared procedure](../local-common/README.md). Both profiles include four directed batches. Smoke adds 16 batches, and nightly adds 100 for each of three seeds. JUnit has 16/20 items, and self-tests have 6 items. Reset initializes the buffer and RAM together. Unsupported attributes, bursts longer than four beats, arbitrary target reordering or malformed responses, physical timing, and full AXI compliance are outside the scope.

The ordering reference is [Arm AXI Specification Chapter A6](https://documentation-service.arm.com/static/602a9df190ee6824a1e02b98). The original text and external RTL are not reproduced; the existing textbook RAM is reused.

The ordering of responses is managed by relative positions within the unreturned buffer, and positions are compacted upon return. To avoid issues where sequence numbers overflow during long executions, ordering is also cross-checked in tests that repeatedly reuse slots without resetting.
