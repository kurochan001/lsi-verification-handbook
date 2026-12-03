# Ethernet FCS, ARP, and IPv4/UDP echo IP

[日本語](README.ja.md)

Accumulate frames from a byte stream that cannot be stopped, inspect the FCS, header, and destination, and respond to ARP requests or UDP echoes. This standalone IP accompanies [Network verification](../../docs/method/network-verification.md) and is used in [Network SoC](../local-network-soc/README.md), where an actual CPU generates the response.

## Input/output and processing

```mermaid
flowchart LR
  accTitle: Packet IP that buffers an incoming stream without backpressure and allows the transmitter to stall
  accDescr: RX has no ready signal, a two-frame queue holds complete frames. Discard the entire frame if it is full or too long. Check the FCS and the ARP or IPv4/UDP contents. Generate replies only for valid requests and hold the transmit buffer until ready.
  RX["RX valid/data/last/error<br/>no ready"] --> Q["Receive queue for 2 frames"]
  Q --> CHECK["FCS, length, and destination <br/>ARP / IPv4 / UDP check"]
  CHECK --> BUILD["Reply generation <br/>checksum and FCS recalculation"]
  BUILD --> TX["Transmit buffer for 1 frame <br/>valid/ready/data/last"]
  Q --> DROP["Discard entire frame when full or length exceeds limit"]
  CHECK --> REJECT["Discard invalid or out-of-scope frames"]
```

One byte arrives on each rising clock edge for which `rx_valid` is high. Blank cycles are allowed, but `rx_last` is treated as the end of a frame. Assert `rx_error` with a valid incoming byte. The receiver latches it as a link error for the entire frame. Transmission advances only with `tx_valid && tx_ready`, and valid, data, and last are held during pauses.

RX spans from the beginning of the Ethernet destination MAC to the end of the FCS. It does not include the preamble, SFD, IFG, MII/GMII/RGMII, PHY, or auto-negotiation. TX ready is also a textbook frame interface and does not mean that an Ethernet transmission started to the physical wiring can be stopped midway.

<a id="固定した対応範囲"></a>

## Fixed applicable range

| Item | Specification |
| --- | --- |
| Configuration | Maximum 96 or 128 bytes. Minimum 64 bytes. Length includes the Ethernet header and FCS |
| Destination | MAC `02:00:00:00:00:01`, IPv4 `192.0.2.1`, UDP port 1234 |
| Ethernet | Ethernet II, ARP `0x0806` / IPv4 `0x0800`. Only ARP broadcast destinations are accepted |
| FCS | Reversed polynomial `0xedb88320`, initial value `0xffffffff`, final inversion, 4 bytes from the least significant byte |
| ARP | Ethernet/IPv4, request opcode 1, destination is own IP, source MAC matches Reply opcode 2 |
| IPv4 | Version 4, IHL 5, positive TTL, UDP, only the DF flag is allowed Full length and header checksum check |
| UDP | Length 8 or more, consistency with IPv4 total length, destination IP/port check Received checksum of 0 is allowed; otherwise, check including the pseudo-header |
| Reply | Swap MAC/IP/port source and destination, TTL 64, TOS 0, preserve ID/DF and payload Recalculate checksum and FCS |
| Padding | If the Ethernet frame body is shorter than 60 bytes, pad it with zeros. Do not mix into the UDP payload |
| Unsupported | VLAN, IPv4 options/fragmentation, IPv6, TCP, ARP cache, typical MTU, connection to an actual network |

For an odd-length UDP payload, pad the final byte with a zero byte only for the checksum calculation. If the computed result is 0, set the transmitted value to `0xffff`. This is an example of learning the UDP checksum ([RFC 768](https://www.rfc-editor.org/rfc/rfc768.html)) and Ethernet padding ([RFC 894](https://www.rfc-editor.org/rfc/rfc894.html)) with an explicitly limited configuration. This does not demonstrate compliance with specifications for a complete host or Ethernet MAC.

<a id="満杯と破棄の契約"></a>

## Contract for full capacity and discard

If there is no receive slot at the leading byte, discard up to the end. If space becomes available midway through a frame, the receiver still drops the remainder of that frame. If a complete buffered frame is removed on the same edge, its slot can hold the start of a new frame. Even if the maximum length is exceeded, partial frames are not exposed to the queue.

Using two queue slots and one transmit buffer slot, in a continuous input of five stopped frames, the first three are returned and the remaining two are dropped. A separate case restarts transmission partway through the fourth frame. It checks that the fourth stays discarded and the fifth is accepted. Furthermore, it is confirmed in a fixed case that if the head bytes arrive exactly at the edge where an old frame is retrieved, that slot is reused, and if it is one cycle earlier, it is discarded. Cross-check for whole-frame drops, not merely byte losses.

| Counter | Description |
| --- | --- |
| `accepted` | The number of frames exposed to the queue as complete frames. Before protocol checking |
| `full_drops` / `long_drops` | Frames withheld from the queue because it was full at the start of reception or the frame exceeded the size limit during reception |
| `rejected` | Number discarded during checks such as FCS, link, length, format, and destination after publication |
| `transmitted` | Number of replies in which the final byte of the TX was accepted |

Reset initializes the in-progress RX, queue, TX, and each counter. The example does not implement a timeout for a frame that never ends or recovery if the frame boundary itself is corrupted.

## Automatic determination and detection capability

The Python model assembles the header with `struct` and calculates the FCS with `zlib.crc32`. Does not model the RTL shift register or queue state. Also verify the model with the known `123456789` FCS tail `26 39 f4 cb` and the manually calculated checksum vector.

[Requirements catalog](requirements.json) lists 4 requirements and 27 observation targets. Aggregate success logs for normal cases by configuration and require all targets. This is procedural functional coverage, separate from native covergroup DB or code coverage measurement.

| Case | Verification items |
| --- | --- |
| directed | Broadcast/unicast ARP, empty/odd/maximum UDP, received checksum 0, calculation result 0xffff, input padding removal |
| reject | FCS, too short, link (first/middle/last byte), destination (MAC/IP/port, IPv4 broadcast), format (TTL, IP total length, UDP length), IP/UDP checksum, unsupported headers (EtherType, IP options, fragmentation, protocol, ARP fields), ARP source MAC, too long (boundary of maximum length + 1 byte, and + 4 bytes). Subsequent normal reception |
| swap-exact / swap-early | The leading byte at the edge when the slot becomes empty / 1 cycle before |
| overflow / recover | Allow RX to fill without stopping the input. Check that the entire frame is discarded, including when space opens up mid-frame, and that reception recovers for the next frame. |
| reset-rx / reset-tx | Reset during reception / while transmission is stopped, and verify the new frame sequence |
| random | Reproducible payload, length, ID, port, and reception gaps |

| Mutation | Faulty implementation | Expected detection |
| --- | --- | --- |
| 1 | Ignore invalid FCS | `NET_UNEXPECTED` |
| 2 | Reply UDP checksum error | `NET_FRAME` |
| 3 | Missing the last byte of an odd-length payload | `NET_FRAME` |
| 4 | Proceed to the next byte while TX is stopped | `NET_HOLD` |

A failed build, a timeout, or a failure with a different label does not count as detecting the mutant. Also require the number of sent and received packets, total transmitted bytes, number of discarded packets, number of resets, and queue drain counts, and prevent passing with zero comparisons or incomplete results. Compare the model's predicted drop reason for each discarded frame with `last_drop` in arrival order (`NET_REASON`). Check `full_drops`, `long_drops`, and `rejected` separately (`NET_DROP_COUNT`).

The determination of `total<28` is ineffective on its own because `udp_length<8` and `udp_length!=total-20` exist. Removing this term leaves the behavior unchanged, making the resulting mutation undetectable.

## Run instructions and evidence

Use Python 3, Icarus Verilog, and vvp, and run from the repository root.

```sh
python3 examples/local-network-echo/run.py --profile smoke --out artifacts/network-echo-smoke
python3 examples/local-network-echo/run.py --profile nightly --out artifacts/network-echo-nightly
```

With 2 configurations, JUnit has 30 smoke tests and 34 nightly tests. Nightly uses three seeds instead of one and increases the frame count per seed from four to ten. Save `manifest.json`, `executions.json`, per-configuration `coverage.json`, per-case input/expected frame/length `.hex`, `vectors.txt`, VCD, and logs. Include generated inputs in the hash to detect changes after saving. See also [Record of additions and re-verification](../../PROVENANCE.md#network-20261101).

On 2026-11-21, it filled in test gaps found during review. Since there was only one type of frame that was too long (maximum length + 4 bytes), a frame of maximum length + 1 byte has been added to `reject`. The error of the receive queue accepting a frame that exceeds by exactly 1 byte previously passed all tests, but will now fail with `NET_REASON`. The number of cases remains unchanged.

The teaching circuit checks a complete frame and generates its reply using combinational logic. It is not an implementation that guarantees the actual hardware clock frequency, memory inference, area, or line rate.
