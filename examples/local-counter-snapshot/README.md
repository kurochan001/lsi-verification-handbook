# Reading a coherent 64-bit counter over 32-bit APB

[日本語](README.ja.md)

Combines the carry of the lower 32 bits while the counter continues to run with accesses that read the upper and lower parts separately. A snapshot method unique to this instructional material that saves the upper part during a lower part read.

## The point in time of the snapshot

```mermaid
sequenceDiagram
  accTitle: Saving the upper value at the time of the lower part read
  accDescr: Even as the count advances, the next upper part read returns the upper value from the same point in time as the lower part.
  participant H as APB host
  participant C as 64-bit counter
  participant S as Upper part snapshot
  H->>C: COUNT_LO read completion
  C-->>H: Lower value before edge update
  C->>S: Save the upper value at the same point in time
  Note over C: The counter continues including carry
  H->>S: COUNT_HI readout complete
  S-->>H: Return and consume the saved upper value
```

A new COUNT_LO read overwrites the snapshot. A COUNT_HI read consumes the saved value. If no saved value exists, return the current upper value. The host reads one pair in LO→HI order. The interface does not support concurrent use of the same snapshot by multiple hosts.

| Address | Operation | Behavior |
| --- | --- | --- |
| 0x00 / 0x04 | COUNT_LO/HI, RO | Snapshot readout described above |
| 0x08 / 0x0C | LOAD_LO/HI, WO | Retain LO and apply 64-bit updates in a single batch via HI write |
| 0x10 / 0x14 | COMPARE_LO / HI | Buffer the LO value. A write to HI commits the full compare value atomically. Readout is of committed values |
| 0x18 | CONTROL | bit0=count enable, bit1=IRQ enable |
| 0x1C | STATUS | IRQ pending. Clear via W1C to bit0 |

The counter increments by one during enable and wraps around at 64 bits. Pending is set when the next value equals the committed comparison value. LOAD_HI completion takes priority over addition and comparison events. When W1C and a comparison event occur simultaneously, the event takes priority. Setting a past comparison value does not immediately trigger an IRQ.

## Committed read and write across a carry.

The following table shows examples where the upper 32 bits change between LO and HI. APB SETUP and wait cycles are omitted, showing the value at the point when the read completes.

| Observation time | Actual counter | Saved upper bits | Host read value |
| --- | --- | --- | --- |
| Just before COUNT_LO read completion | `0x00000005_FFFFFFFE` | Save `0x00000005` upon this completion | LO=`0xFFFFFFFE` |
| Subsequent addition | `0x00000006_00000002` | Remains `0x00000005` | No read |
| Immediately before the subsequent COUNT_HI read completes | The upper part has already been updated to `0x00000006` | Maintain `0x00000005` until completion | Return and consume HI=`0x00000005` |

The assembled value is `0x00000005_FFFFFFFE`, which is the 64-bit value at the time LO was read. If another COUNT_LO read, reset, or LOAD_HI write occurs in between, the saved value will be overwritten or discarded, thus falling outside the conditions of this procedure.

```mermaid
flowchart TD
  accTitle: Atomic application of LOAD and IRQ priority when events coincide
  accDescr: At completion of the HI write, LOAD commits all 64 bits and suppresses any simultaneous increment and compare event. Comparison events take precedence over W1C.
  L["LOAD_LO write completion"] --> S["Retains only the lower value"]
  S --> H["LOAD_HI write completion"]
  H --> C["Bulk reflection of HI and retained LO, discard snapshot"]
  C --> N["Suppresses addition and comparison events for this clock"]
  E["Clock without LOAD_HI completion"] --> I["If enabled, cross-check with the comparison value before addition and update"]
  I --> M{"Is there a comparison event?"}
  M -->|Present| P["When pending=1, set even simultaneously with W1C"]
  M -->|None| W{"Has the W1C completion for STATUS occurred?"}
  W -->|Present| Z["pending=0"]
  W -->|None| K["Retain pending"]
```

The figure shows the priority rules while reset is inactive. LOAD_LO alone does not load the counter; additions during enable continue. COMPARE likewise stages the low word and commits both halves on the high-word write. The comparison on that completion edge uses the old compare value.

## Verification and execution

Predict APB response, counter, snapshot, and IRQ every clock from Python's arbitrary-precision integers and 64-bit masks. The checks cover LO and HI reads on opposite sides of a low-word carry, full 64-bit wraparound, retention during a partial write, a simultaneous compare event and clear, a LOAD_HI or COMPARE_HI write coincident with a compare event while enabled, and reset. Coverage for carry and full wraparound counts only cases where the boundary is actually crossed with a valid addition, excluding value changes due to LOAD_HI or reset.

```sh
python3 examples/local-counter-snapshot/run.py --out artifacts/counter-snapshot
python3 examples/local-counter-snapshot/run.py --profile nightly
python3 -m unittest discover -s examples/local-counter-snapshot/tests -v
```

Use [Shared procedure](../local-common/README.md). 10 targets each for APB wait 0 and 2. Both profiles include the directed scenarios. Smoke adds 20 operation sequences, and nightly adds 150 for each of three seeds. The tests detect four mutations: returning the current high word instead of the saved high word, incrementing only the low word, giving clear priority over an event, and applying a new value as soon as LOAD_LO is written. 14/18 JUnit cases, six checks. Real-time accuracy, clock error, atomicity of CPU instructions, and compatibility with specific product timers are out of scope.
