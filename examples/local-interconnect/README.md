# AXI4 integration with two masters and two targets

[日本語](README.ja.md)

This is a local exercise that connects two [Existing AXI4 RAM](../local-axi4/README.md)s to a new interconnect and verifies transfer destinations, response destinations, IDs, conflicts, arbitration, and Backpressure.

## Connections between two requesters and two targets

Maintains ownership per target and read/write direction, and returns the final response to the original requester.

```mermaid
flowchart LR
  accTitle: Connections between two requesters and two targets
  accDescr: Maintains ownership per target and read/write direction, and returns the final response to the original requester.
  M0["Master 0"] --> X["Address decoding and direction-based arbitration"]
  M1["Master 1"] --> X
  X --> T0["RAM 0：0x0000〜0x1FFF"]
  X --> T1["RAM 1：0x2000〜0x3FFF"]
  T0 --> R["Returns B and R responses according to ownership"]
  T1 --> R
  R --> M0
  R --> M1
```

Writes to the same region and read/write pairs are rejected at generation time in this plan. Handled in another memory-order example.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Two requesters with the same ID | Returned distinguished by owner | BID, RID, and response destination |
| Same-target conflict | After one master completes, give the other master priority. | Arbitration order per direction |
| Unassigned region | Return the defined response for DECERR. | Beat count and completion. |

## Connections and restrictions.

The master-side relative byte address is 15 bits. Assign 0x0000 to 0x1FFF to RAM 0 and 0x2000 to 0x3FFF to RAM 1, passing the lower 13 bits to each RAM. 0x4000 to 0x7FFF is unassigned and results in DECERR. For writes, return B after receiving W for the specified number of beats; for reads, return R for the specified number of beats.

It is a subset of 32-bit aligned INCR, 1 to 4 beats, and 2-bit ID. Each master can have up to one pending write and one pending read. Each target also maintains an owner per direction, and proceeds to the next only after the transaction completes up to the final response. W is accepted from the owner determined by AW. WVALID can be held even if it precedes AW, until acceptance.

ID is passed through to the target as-is. Two masters using the same ID can be distinguished because responses are returned according to the per-target owner. The structure does not allow extending IDs of multiple masters to concurrently issue multiple requests to the same target. Different targets or read/write directions can operate concurrently.

Arbitration is round-robin per target and direction. When one master's response completes, give the other master priority next. The arbitration method is a specification of this implementation and does not mean that AXI requires this method.

## Expected values and verification items

Python applies write strobes to a byte-reference memory of two units and generates read values, responses, and completion counts. A single vector drives up to two masters simultaneously, varying the start times of AW/W and the response wait.

The SystemVerilog side records accepted upstream requests independently and compares each address at the actual target port. Verify the arbitration order from the published grant trace and ledger, and inspect BID/RID, RESP, each R data and RLAST, and holds during B/R waits. After AW/AR acceptance, change the upstream address, length, and ID to different values, and also verify that the interconnect holds the values at the time of acceptance and passes them to the target. The wait loop has a limit of 600 clocks.

Combinations of writing to the same memory range simultaneously, or reading and writing to the same range, require separate expected values corresponding to the execution order among masters. This plan rejects them at generation time. This is not the result of verifying the overall memory ordering among different masters.

Fixed cases include read/write to both targets, contention on the same target, concurrent read/write, same ID, partial/zero strobes, preceding W, response wait, unassigned DECERR, and SLVERR due to RAM 4KiB boundary violations. Boundary violations are negative tests that add invalid requests.

Fairness is confirmed by the next selection when both are waiting, and by stimuli with finite waits completing. A master that refuses its response indefinitely can block the other master's transfers to the same target. The fairness guarantee excludes that case.

[Requirements catalog](requirements.json) has 5 requirements and 14 targets. The four types of mutations are: incorrect response destination, swapped decode destination, incorrect modification to fixed priority, and inversion of W data.

## Run the example

```sh
python3 examples/local-interconnect/run.py
python3 examples/local-interconnect/run.py --profile nightly
python3 -m unittest discover -s examples/local-interconnect/tests -v
```

Use [Shared procedure](../local-common/README.md). The configuration is `two-by-two`; smoke tests use 48 pairs × 1 seed; nightly tests use 500 × 3 seeds; the fixed 11 pairs are in a separate category. JUnit reports seven smoke cases and nine nightly cases. Reset is used for initialization and does not include regression cases for reset during operation.

Filled in the test gaps found in the 2026-11-21 review. Previous masters always lowered valid after acceptance and did not issue the next request while incomplete, so the conditions for lowering `awready` and `arready` were not checked. The monitor now checks that the corresponding ready signal stays low while a master’s write or read is outstanding (`IC_READY`). For an odd request ID, the stimulus changes the request values after acceptance and keeps valid asserted until the response. Added `ready/write-busy` and `ready/read-busy` (from 12 goals to 14 goals). Errors such as always setting ready to 1 in the working copy, ignoring `rbusy`, and only accepting when valid is asserted all fail the smoke test `IC_READY`. The number of JUnit cases and self-test cases remains unchanged.

This example excludes full AXI4 attribute coverage, R-channel interleaving, out-of-order completion, exclusive accesses, cache coherency, an arbitrary number of masters, and formal proof. Refer to [Arm AXI specification](https://documentation-service.arm.com/static/5f915b62f86e16515cdc3b1c) and [AMD arbitration description](https://docs.amd.com/r/en-US/pg059-axi-interconnect/Transaction-Arbitration); decoding, ownership management, and arbitration policies were created for instructional purposes.

## Also verify conflicts within the same region.

[Another example of read/write ordering](../local-memory-order/README.md) uses this RTL as-is and also handles writes to the same region and read/write interactions. Cross-checks target and requester data using an independent scoreboard that follows the RAM capture edge. This is a separate plan from the 14 objectives and input constraints on this page.
