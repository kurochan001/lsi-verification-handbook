# Verifying routing and backpressure in a 2×2 mesh NoC

[日本語](README.ja.md)

Four nodes form a square. They deliver 12-bit packets by routing east first, then north. Set each input FIFO to `buf1` (one entry) or `buf2` (two entries). Check that each accepted packet reaches the correct output exactly once, even under congestion.

```mermaid
flowchart LR
  accTitle: Directed links in the 2×2 mesh
  accDescr: Traffic from node 0 to node 3 passes through node 1. There are also directed links from 0 to 2 and from 2 to 3.
  N0["0"] -->|East| N1["1"]
  N0 -->|North| N2["2"]
  N1 -->|North| N3["3"]
  N2 -->|East| N3
```

## Circuit and expected results

- Nodes are numbered `2*y+x`. A packet contains a two-bit destination, two-bit source, four-bit sequence number, and four-bit data field. Deliver a packet addressed to its own node through the local output. Drop a packet at injection if its route would require movement west or south.
- Each router has three input FIFOs and three output holding stages. When inputs request the same output, round-robin arbitration selects one. After service, priority passes to the input following the one selected. On the receive side, registered link-FIFO full flags provide flow control.
- The Python queue model calculates input acceptance and link stalls from the state before each edge. The testbench compares those pins on each row and records the destination, source, sequence number, and data of every accepted packet. At delivery, match the packet against the table and remove it. This distinguishes misdelivery, corruption, and extra deliveries. While an output stalls, check that valid and the entire data word stay stable.
- Once all outputs are open and injection and delivery stop, fail if packets remain undelivered for more than 200 cycles. Reset clears the outstanding delivery table. Send new packets after reset release. Directed tests exercise local delivery, one and two hops, unreachable destinations, concurrent streams, downstream stalls, consecutive deliveries, and reset.

[Requirements catalog](requirements.json) lists 13 goals covering routing, flow control and head-of-line blocking, bounded drain time, and reset. `live/cyclic-drain` observes simultaneous streams from multiple sources in this example. The network has directed links and a single virtual channel. It does not prove deadlock freedom for arbitrary cyclic networks.

## Mutants and detection results

1. Force the four east-link data bits to zero. Expected data comparison reports `MESH_DATA`.
2. Leave valid asserted after a packet transfers at the local output. Duplicate delivery reports `MESH_BP`.
3. Disable arbitration at the local output. The first isolated packet misses its drain deadline and reports `MESH_LIVE`.
4. Invert the destination X bit in the routing calculation. Checking the delivery destination reports `MESH_ROUTE`.

## Running the example and verification scope

```sh
python3 examples/local-noc-mesh/run.py --out artifacts/noc-mesh-smoke
python3 examples/local-noc-mesh/run.py --profile nightly --out artifacts/noc-mesh-nightly
python3 -m unittest discover -s examples/local-noc-mesh/tests -v
```

Both configurations were run with Icarus Verilog on 2026-11-23. For each configuration, smoke runs one directed sequence, 200 random iterations with one seed, and four mutants, for six cases in total. Nightly runs 1,000 iterations for each of three seeds, giving eight cases per configuration. The totals were 12 smoke and 16 nightly runs, with 14 and 18 JUnit cases including the coverage verdicts. Each configuration reached 13/13 goals and detected 4/4 mutants. There are six self-tests. The model covers synchronous packet transfers. Independent clock domains and physical link encoding are outside scope.
