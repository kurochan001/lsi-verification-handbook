# Verifying bus protocols

[日本語](bus-protocol-verification.ja.md)

Organize verification of APB, AHB, AXI, AXI4-Stream, VCI, and other buses into common protocol-independent perspectives: acceptance and completion, holding during wait, management of incomplete transactions, bursts, and error responses. Summarize which functions are handled and which are not by existing execution examples for each protocol in [Mapping table](#7-protocol-specific-mappings).

The entry points are [APB registers](../../examples/local-apb/README.md), [AHB-Lite](../../examples/local-ahb/README.md), [AXI4-Lite](../../examples/local-axi/README.md), [AXI4](../../examples/local-axi4/README.md), and [AXI4-Stream](../../examples/local-axis/README.md). The examples in this repository are instructional materials that implement selected parts of each standard and do not demonstrate compliance with the entire standard.

## 1. Protocol-independent perspectives

Even if bus names and signals differ, the verification perspectives are common.

| Aspect | Questions | Typical errors |
| --- | --- | --- |
| Acceptance | When is a request considered handed over to the other party? | Misunderstanding of acceptance conditions. Double acceptance during waiting |
| Complete | When is a response considered received? Which request's response is it? | Starting the next request before completion. Incorrect matching of responses. |
| Holding while waiting. | Not changing requests or responses while the other party is waiting. | Changes in address and data during wait, and request withdrawal. |
| Direction of dependency. | Can valid be issued without waiting for ready? Can ready wait for valid? | Deadlock where both parties wait for each other |
| Incomplete management | How many requests can be accepted simultaneously How to stop at the upper limit | Acceptance exceeding the upper limit, miscounting the number of requests |
| Order and ID | Is the response order the same as the request order? Is the order of requests with the same ID preserved? | Errors in reordering of sequences, ID mix-ups |
| Bursts | Number of beats, address progression, marking of the last beat | Position of the last beat, wrapping at boundaries |
| Byte lanes | Which bytes are valid. How to handle invalid bytes | Ignoring strobes, lane positions for narrow transfers |
| Error response | Does the state not change when an error occurs? How to handle subsequent requests | A write passes despite an error. Error in cancellation after an error |
| Reset | How to handle incomplete requests during a reset mid-transfer | Stale responses arriving late after reset |

## 2. Define the verification boundary

| Target | What to check | Where to start in this repository |
| --- | --- | --- |
| Target (slave) alone | Acceptance, waiting, response, and results from registers and memory | [APB](../../examples/local-apb/README.md), [AHB-Lite](../../examples/local-ahb/README.md), [AXI4-Lite](../../examples/local-axi/README.md), [AXI4](../../examples/local-axi4/README.md) |
| Stream | Packet boundaries, valid bytes, and backpressure | [ready/valid](../../examples/local-stream/README.md), [AXI4-Stream](../../examples/local-axis/README.md) |
| Bridge | Protocol conversion, and how to convey waiting and errors | [AHB / AXI-Lite → APB](../../examples/local-bus-bridge/README.md), [Asynchronous APB bridge](../../examples/local-cdc-bridge/README.md) |
| Width conversion | Splitting and combining, strobes, and error aggregation | [AXI4-Lite width conversion](../../examples/local-width-converter/README.md) |
| Interconnect | Decode, arbitration, path retention, response return destination | [2 masters × 2 targets](../../examples/local-interconnect/README.md), [Packet switch](../../examples/local-packet-switch/README.md), [2×2 mesh NoC](../../examples/local-noc-mesh/README.md) |
| Reordering of sequences | Per-ID sequence retention, reordering | [AXI response ordering](../../examples/local-axi-reorder/README.md), [UVM incomplete requests](../../examples/local-uvm-outstanding/README.md) |
| Address map | Decode, aliasing, unassigned | [Address map](../../examples/local-address-map/README.md) |
| Proof of properties | Retention, count, and deadlock freedom | [AHB/AXI formal](../../examples/local-bus-formal/README.md), [AXI4 formal](../../examples/local-axi4-formal/README.md) |

First, list in a table which features of the standard the target circuit implements and which it does not. For features not implemented, also note that the requester does not use those features (assumption). For interconnects and bridges, create this table for each protocol on both sides.

## 3. Break down the requirements

| Requirement area | Example requirement | How to verify |
| --- | --- | --- |
| Acceptance and completion | Accept only one request on edges where the acceptance condition is met | Cross-checking the number of accepted requests and the number of completed requests Configuration with varying wait lengths |
| Holding while waiting. | Maintain valid and content until the peer accepts | Protocol checker (assertion) |
| Direction of dependency. | The response valid is asserted without waiting for ready | Test with ready held low Proof using formal verification |
| Data correctness | Read values are the result of prior writes | Scoreboard based on reference memory (in bytes) |
| Maximum number of in-flight requests | Stop issuing the next request when the limit is reached. Do not exceed the limit | Tests targeting exactly the limit and limit + 1. Assertions on the count |
| Order | Responses with the same ID must follow the order of requests. Responses with different IDs may be reordered within the scope of the specification. | Scoreboard with per-ID queues. |
| Bursts | Per-beat address, last-beat marker, and intermediate waits. | Check the number of beats and the position of markers. Minimum and maximum lengths. |
| Strobe. | Write only valid bytes. | Byte-level patterns. All-zero strobes. |
| Error response | Error transfers do not change state. Response format conforms to the standard. | Reads after an error. AHB two-cycle error response. |
| Reset | Discard incomplete requests on an in-progress reset. No stale responses after resumption. | Reset at each stage. Count after reset. |
| Progress. | If the partner responds fairly, the request will eventually complete. | Completion deadlines, checked by a simulation timeout or a bounded-time formal property, and proofs that rely on fairness |

## 4. Division of labor among checker, scoreboard, and formal.

```mermaid
flowchart TD
  accTitle: Division of labor among checker, scoreboard, and formal in bus verification.
  accDescr: The protocol checker checks signal rules every cycle. The scoreboard cross-checks data, order, and count using a reference memory. Formal methods prove control properties such as invariants and upper bounds on counts for all inputs. Coverage counts reachability into combinations of waiting and concurrent transfers.
  P["Protocol checker<br/>Stability, format, and prohibited combinations"] --> J["Verdict"]
  S["Scoreboard<br/>Data, ordering, IDs, and counts"] --> J
  F["Formal verification<br/>Stability, bounds, and freedom from deadlock"] --> J
  C["Coverage<br/>Wait states, simultaneous events, and boundary cases"] --> J
```

| Method | Suitable items | Unsuitable items |
| --- | --- | --- |
| Protocol checker (assertion) | Signal rules for a single interface. Holds while waiting, prohibited values, response format | Data correctness. Cross-interface mappings |
| Scoreboard | Data values, missing/duplicate entries, ordering, ID mappings, counts | Signal transitions mid-cycle (invisible if correct before and after acceptance) |
| Formal verification | The nature of control (holding, upper limit on the number of items, freedom from deadlock) for all inputs | The values of data passing through large memories Long bursts |
| Coverage | Recording of wait lengths, concurrent transfers, and reachability of boundary values | Determination of correctness |

Protocol checkers can be used as assertions (assert) for DUT outputs and as assumptions (assume) for DUT inputs. Using the same rules in both directions allows you to verify the assumptions made in the block-level proof during the inspection of the connected block ([Dependencies between assumptions and guarantees](../../examples/local-compositional-formal/README.md)).

Even if the checker passes, the data is not necessarily correct. Even if the scoreboard passes, it does not necessarily mean that signals did not change during the wait. Do not limit it to only one direction.

## 5. Priority coverage crosses

| Cross | Errors the test detects |
| --- | --- |
| Request-side wait × Response-side wait | Hold times tested only with one side's wait |
| Read × concurrent write × same address | Ordering errors, reading stale values |
| Outstanding request count × new request × completion in the same cycle | Counting errors, incorrect stopping at the upper limit |
| Each beat of a burst × wait × reset | Remaining intermediate state |
| Errors × burst position × subsequent requests | Error in cancellation after an error |
| Arrival order of address channel and data channel (AXI write) | Incorrect handling when data arrives first |
| ID match/mismatch × response order | Reordering of same-ID sequences |
| Strobe pattern × lower address bits | Lane position error |

## 6. Independent expectations and detection capability

Expected values do not mirror the RTL FIFO or state machine; they are constructed from **Byte-level reference memory** and **Acceptance fact**. Apply accepted writes to the reference memory in order. For a read, use the contents at the point of acceptance or the observation point specified by the design. Even if the wait length changes, the expected data remains unchanged; only the timing changes.

| Mutation | Check that detects the fault |
| --- | --- |
| Retake the address during the wait | Hold-time checker, scoreboard |
| Ignore strobes | Per-byte reads |
| Pass writes through on error transfers | Reads after an error |
| Mismatching response IDs | Scoreboards per ID |
| Asserting the last-beat indicator one beat early | Beat count and indicator position |
| Accept one request beyond the limit on outstanding requests | Assertions on the count |
| Issuing responses after waiting for ready | Timeouts for tests with ready held low, formal verification |

Timeouts are distinguished from detections at the scheduled inspection labels. For a mutant that causes deadlock, require the progress check to stop the run with its expected label. An overall runner timeout does not count as detection.

<a id="7-プロトコルごとの対応"></a>

## 7. Protocol-specific mappings

### Features handled by the execution example

| Protocol | Runnable example | Features handled |
| --- | --- | --- |
| APB | [APB registers](../../examples/local-apb/README.md), [APB and interrupts](../../examples/local-apb-irq/README.md), [Access control](../../examples/local-access-control/README.md) | SETUP and ACCESS, waits by PREADY, PSLVERR, and mid-operation resets. An example of access protection is PPROT |
| AHB-Lite | [AHB-Lite](../../examples/local-ahb/README.md) | Address and data pipeline, wait, IDLE and BUSY, SINGLE and INCR4, three sizes, two-cycle error response |
| AXI4-Lite | [AXI4-Lite](../../examples/local-axi/README.md) | Five independent channels, WSTRB, response holding, concurrent read and write |
| AXI4 | [AXI4](../../examples/local-axi4/README.md) | 1 to 4 beats for INCR, 2-bit ID, two in-flight per direction, in-order response |
| AXI4 (ordered) | [AXI response ordering](../../examples/local-axi-reorder/README.md) | Reordering of response order and maintaining order per ID |
| AXI4 (bundled) | [Interconnect](../../examples/local-interconnect/README.md), [DMA](../../examples/local-dma/README.md) | Decoding, owner management, arbitration |
| AXI4-Stream | [AXI4-Stream](../../examples/local-axis/README.md), [CRC](../../examples/local-packet-crc/README.md), [Stream DMA](../../examples/local-stream-dma/README.md) | TVALID, TREADY, TDATA, TKEEP, TLAST, packet boundaries |
| ready/valid (general) | [ready/valid](../../examples/local-stream/README.md), [Credit-based communication](../../examples/local-credit-link/README.md) | Backpressure, credit-based flow control |
| Simple bus | [Address map](../../examples/local-address-map/README.md) | Decoding, unassigned, aliasing, byte strobe, no side effects on error |
| VCI | [VCI and SoCLib](../../examples/local-vci-soclib/README.md) | Command and response packets, holding while waiting Cycle-accurate SystemC model |
| Bridge | [AHB / AXI-Lite → APB](../../examples/local-bus-bridge/README.md), [Asynchronous APB bridge](../../examples/local-cdc-bridge/README.md), [Width converter](../../examples/local-width-converter/README.md), [JTAG → APB](../../examples/local-jtag-apb/README.md) | Conversion, wait and error propagation, clock crossing, 64-bit to 32-bit. JTAG to APB: request set via scan and readback of response in the next scan. |
| Periphery of the memory map. | [mtime and mtimecmp](../../examples/local-clint/README.md), [64-bit counter](../../examples/local-counter-snapshot/README.md) | Consistent high and low halves when accessing 64-bit registers through a 32-bit bus, and errors on misaligned addresses |
| Formal verification | [AHB/AXI formal](../../examples/local-bus-formal/README.md), [AXI4 formal](../../examples/local-axi4-formal/README.md) | Proof of control properties, bounded data checks, reachability. |
| UVM | [UVM and RAL](../../examples/local-uvm/README.md), [Outstanding requests and out-of-order responses](../../examples/local-uvm-outstanding/README.md) | Agent, scoreboard, and per-ID mapping |

<a id="実行例が扱っていない機能"></a>

### Features not covered by the execution example

| Protocol | Features not covered | State |
| --- | --- | --- |
| APB | PSTRB (partial writes), integration of address decoding with selection among multiple slaves, and every combination of PPROT and PSLVERR | PSTRB is not yet addressed. Byte strobes are handled by [Address map](../../examples/local-address-map/README.md), a simplified bus without APB's two-phase handshake |
| AHB | WRAP bursts, lengths other than INCR4, HPROT, locking (HMASTLOCK), multiple masters, and full AHB arbitration | Not started |
| AXI4 | WRAP and FIXED bursts, narrow transfers (AxSIZE smaller than data width), unaligned start addresses, 5 beats or more (up to 256 beats), and exclusive accesses (AxLOCK) | [Runnable example available](../../examples/local-axi4-full/README.md). Tests that temporally overlap reads and writes are unstarted |
| AXI4 | AxCACHE, AxPROT, AxQOS, AxREGION, USER, and interleaving of read data | Ports omitted. Not started |
| AXI4 (system) | Checking that a burst does not cross a 4 KiB boundary, low-power interfaces, and ACE | Not started |
| AXI4-Stream | TSTRB, TID, TDEST, TUSER, lane reordering, and width conversion | Not started |
| VCI | Concurrent transactions with multiple IDs, LL/SC, and noncontiguous packets | Excluded |
| Other buses | TileLink, Wishbone, OBI, CHI | Wishbone Classic has [Example of an APB bridge implementation](../../examples/local-wishbone-apb/README.md). Others are not started. The OBI environment can be read with [Reference example for CORE-V-VERIF](../../examples/reference-core-v-verif/README.md) |
| Common | Reusable property set (holding while waiting, response within N cycles, data ordering by tag) and the three types of tests (positive case, violation, vacuous satisfaction) | [Runnable example available](../../examples/local-sva-patterns/README.md) |
| Common | Unbounded proof of data integrity tracking any single data item | [Runnable example available](../../examples/local-formal-data-integrity/README.md) |

In open-source projects, [Reference example of PULP AXI](../../examples/reference-pulp-axi/README.md) and [Reference example of Mirafra verification IP](../../examples/reference-mirafra-vip/README.md) serve as entry points for verification environments with broad functionality.

## 8. Additional checks for a production implementation

| Additional checks | Description |
| --- | --- |
| Verification IP | Application of verification IP (VIP) with full standard functionality and protocol checkers. Consistency of configured features to be used ([steps for bringing it in](dram-verification.md#6-bring-in-external-verification-ip)) |
| Configuration matrix | Data width, address width, ID width, maximum in-flight limit, presence or absence of optional signals |
| Consistency with the connected peer | Cross-checking the table of features implemented on both sides Absence of features used by only one side |
| Performance | Bandwidth, latency, arbitration fairness, and behavior under saturation ([Performance monitor](../../examples/local-performance-monitor/README.md)) |
| Execution in the system | Actual master and slave combinations, and actual software access sequences |
| Clock and reset boundaries | Points where the bus crosses clock or reset domains ([Asynchronous verification](asynchronous-verification.md)) |
| Low power and security | Bus stop requests, propagation of protection attributes ([Low-power verification](low-power-verification.md), [Security verification](security-verification.md)) |

## 9. Primary sources

- Arm AMBA specifications: [APB (IHI 0024)](https://developer.arm.com/documentation/ihi0024/latest), [AHB (IHI 0033)](https://developer.arm.com/documentation/ihi0033/latest), [AXI (IHI 0022)](https://developer.arm.com/documentation/ihi0022/latest), [AXI4-Stream (IHI 0051)](https://developer.arm.com/documentation/ihi0051/latest). Existing examples indicate the referenced version and chapter in each README. The text of the standard is not reproduced here.
- [SBY documentation](https://yosyshq.readthedocs.io/projects/sby/en/latest/): Formal execution environment of this repository.
- [PULP's AXI component collection](https://github.com/pulp-platform/axi): Published AXI components and verification environment.
- [Verification with SVA](sva-verification.md), [Formal verification](formal-verification.md), [VCI and SoCLib verification](vci-soclib-verification.md): Related handbooks in this repository.
