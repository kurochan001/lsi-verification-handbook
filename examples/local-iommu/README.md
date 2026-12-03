# DMA address translation and TLB invalidation

[日本語](README.ja.md)

This small IOMMU-style unit translates virtual page numbers to physical frame numbers (VPN to PFN) for four masters. Distinct diagnostic labels cover one-cycle TLB hits, a two-cycle walk on a miss, write permission faults, TLB invalidation on a table update, and request handling under backpressure during a walk.

## Circuit contract

```mermaid
flowchart LR
  accTitle: IOMMU-style address translation unit
  accDescr: Look up each request in the TLB. On a miss, walk the table for two cycles, then return a response after checking permissions. A table update invalidates matching TLB slots.
  RQ["req_valid / req_vpn / req_write"] --> TLB["TLB (slot count set by the TLB parameter)"]
  TLB -->|Hit: next cycle| RS["gnt / pfn / fault"]
  TLB -->|Miss| WK["Table walk (two cycles)"]
  WK --> TB["Four page table entries<br/>valid, vpn, pfn, writable"]
  WK -->|Load into TLB| TLB
  WK --> RS
  UP["Table update tup_*"] --> TB
  UP -->|Invalidate matching slots| TLB
```

| Condition | Required behavior |
| --- | --- |
| TLB hit | Assert `gnt` in the following cycle. If a write targets a non-writable slot, report `fault=10` |
| TLB miss | Respond after a two-cycle table walk. Load a matching table entry into the TLB |
| No valid entry in the table | Return `fault=01` for a miss. Leave the TLB unfilled |
| Permission denied | `fault=10`. `pfn` is readable. Only `req_write` distinguishes reads from writes |
| Request during a walk | `gnt` stays low. Retain the accepted request. After completion, the unit can respond through its own TLB hit path |
| Table update | Invalidate TLB slots matching the old or new VPN. **Invalidate even a slot filled on the same edge as the update**, preventing stale hits |
| Already registered response | A later update cannot change it. A `fault=00` response cannot turn into `10` |
| Out-of-range update | If `tup_sel` is 4 or greater, both the table and TLB retain their state |

Reset clears the table, the TLB, and the walk state.

## Walk and TLB states

```mermaid
stateDiagram-v2
  Idle --> PageWalk: TLB miss (hold request)
  PageWalk --> Idle: Register response after two cycles
  Idle --> Idle: Hit (respond next cycle)
  PageWalk --> PageWalk: Ignore additional incoming requests
```

A response pulses `gnt` for one cycle. On a TLB hit, the matching entry determines permission. Once registered, the response is unaffected even by a table update in that same cycle. When a table update and a slot fill coincide on an edge, invalidation takes priority.

## Independent expected results and testbench structure

The Python model independently maintains four table entries, TLB slots, walk state, the held request, and response registers. Every cycle it computes `busy`, `gnt`, `pfn`, `fault`, and the TLB pins (slot valid and VPN packed into eight bits) for comparison with the RTL. Directed scenarios cover hits, walks on a miss, denied writes, misses on invalid table entries, invalidation and refill, updates during a walk, requests under backpressure, updates in the response cycle, out-of-range updates, and reset followed by reconfiguration.

| Configuration | Number of TLB slots |
| --- | --- |
| `tlb1` | One (always refill the same slot) |
| `tlb3` | Three (round-robin replacement) |

[Requirements catalog](requirements.json) has five requirements and 14 goals. Checking TLB slot valid bits and VPNs at the pins every cycle catches missed invalidations even when the response itself is unchanged.

## Deliberate implementation faults

| ID | Faulty implementation | Expected detection label |
| --- | --- | --- |
| 1 | A TLB hit ignores writability, so a prohibited write does not fault | IOMMU_FAULT |
| 2 | A table update leaves a stale TLB hit valid | IOMMU_STATE |
| 3 | A walk finishes in one cycle and responds one cycle early | IOMMU_XLAT |
| 4 | The unit translates an invalid table entry | IOMMU_XLAT |

The check order is `gnt` and `pfn` (IOMMU_XLAT), then `fault` (IOMMU_FAULT), then state pins (IOMMU_STATE), giving deterministic diagnostic labels. Mutant 2 fails on the TLB pins in the row after the update. Mutant 4 fails on response `pfn`. The same procedure reproduces both failures.

## Run the example

```sh
python3 examples/local-iommu/run.py --out artifacts/local-iommu-smoke
python3 examples/local-iommu/run.py --profile nightly --out artifacts/local-iommu-nightly
python3 -m unittest discover -s examples/local-iommu/tests -v
```

In addition to directed scenarios, smoke runs 200 operations with one seed and nightly runs 1,000 operations for each of three seeds. Each configuration has six smoke or eight nightly cases. The JUnit totals include all 12 or 16 regression cases plus two per-configuration coverage verdicts.

## Verification scope

On 2026-11-23, both configurations passed smoke (12 regression cases, 14 JUnit cases, 14/14 goals, 4/4 mutants detected per configuration) and nightly (16 regression cases, 18 JUnit cases) with Python 3.14.7 and Icarus Verilog 14.0 development. All 10 self-tests also passed. Each run records verdicts and counts in `summary.json` and per-configuration coverage goals in `coverage.json`.

The example implements a teaching interface distinct from commercial SMMU or IOMMU specifications. Large pages, multilevel tables, ATCs, parallel request issue, interrupts and event reporting, address space IDs, cache attributes, mutual exclusion on shared tables, and scoreboard matching of multiple outstanding transactions are outside scope. The observable walk latency is always two cycles and does not branch on table contents.
