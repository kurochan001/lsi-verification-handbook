# Connecting generated RTL and UVM RAL with frontdoor access

[日本語](README.ja.md)

Reuse the [SystemRDL example](../local-register-spec/README.md) generator, source, and independent contract to connect the generated APB RTL and generated RAL via the APB bus interface. In addition to attribute matching of existing examples, this is a local exercise that runs front-door access, mirror comparison, and an independent scoreboard.

## Configuration and judgment

```mermaid
flowchart TD
  accTitle: Bus connection between generated RTL and RAL
  accDescr: Connect the RTL and RAL generated from the same source to the bus, and also cross-check using a different contract and scoreboard.
  S["SystemRDL source"] --> G["Generate RTL and RAL"]
  G --> R["Generated RAL"] --> A["Existing adapter and agent"] --> D["Generated APB RTL"]
  D --> M["Existing monitor"] --> B["Independent scoreboard"]
  C["Handwritten independent contract"] --> V["Cross-check generated metadata"]
  G --> V
```

Do not pass based on RAL match alone; compare DUT response and post-edge state with a handwritten model of CONFIG=8-bit, reset 0x12, ID=0x52444c31, and 4-bit PENDING. Updates during SETUP and wait states are also checked on every clock.

| Operation | RAL side | Independent verification |
| --- | --- | --- |
| CONFIG read/write | frontdoor＋auto prediction＋mirror UVM_CHECK | Address, response, 8-bit retention, state |
| Events and W1C | Explicitly predict from the specification model after operation completion, then read via the bus | Event priority, retention, and clear |
| Reset | Execute DUT drive and RAL reset separately | Initial value and bus read after restoration |
| RO write and undefined address | Execute APB access with a raw sequence | Error response and no side effects |

For each APB wait cycle configuration of 0 or 2, achieving the nine coverage targets for every normal run is mandatory. Smoke consists of 12 fixed transactions plus 12 CONFIG writes and mirror cross-checking; nightly consists of 80 runs × 3 seeds. The data sequence uses a fixed algorithm with a seed, not SystemVerilog constrained randomize.

## Verify the order in which PENDING changes via events

Since PENDING changes not only via bus operations, stop the event, wait for the state to settle, and then pass the independent scoreboard's predicted value to the RAL. The figure shows the flow of a fixed case where W1C and the event overlap. APB wait cycles are omitted.

```mermaid
sequenceDiagram
  accTitle: RAL prediction after the hardware event and readout via the bus
  accDescr: Overlap W1C with the event, predict the mirrored value from the independent model, and then read back via the frontdoor.
  participant T as Test
  participant R as UVM RAL
  participant D as APB RTL
  participant S as Independent scoreboard
  T->>D: Present events=3
  T->>R: Write 3 of W1C to PENDING
  R->>D: APB write via the agent
  D-->>S: Notifications via the monitor <br/> access, event, and status
  Note over D,S: Clear coincides with an event <br/> The event takes priority
  T->>D: Stop updates by setting events=0
  T->>R: Predict using the scoreboard's predicted value
  T->>R: mirror(UVM_CHECK, UVM_FRONTDOOR)
  R->>D: APB read
  D-->>R: Actual register value
  Note over R,S: Verify both mirror matching and independent state matching
```

| Judgment layer | Origin of expected values and inputs | Errors primarily found |
| --- | --- | --- |
| Generated metadata and independent contracts | Handwritten `contract.json` | Generation errors in field width, initial values, and access attributes |
| RAL front-door access and mirror cross-checking | RAL predicted values and reads via the APB bus | Adapter connection and mirror value mismatches |
| Independent scoreboard | Observed operations and events and manually written state update rules | Errors in response, held values, and W1C priority |
| Runner's final judgment | Transfer count, target, UVM severity, and warning ID | Unexecuted checks, insufficient count, and unexpected warnings |

## Negative tests and UVM warnings

Detect three types of mutations in the generated RTL's reset, mask, and W1C priority using the planned STATE/PENDING checkers. In diagnostics that provide incorrect mirror values to normal RTL, require mismatches in UVM_CHECK and failures in the report phase. This is not included in the RTL mutation detection rate.

PENDING is hardware-updateable, so it remains volatile. Only allow 3 warnings of `UVM/FLD/GET_MIRRORED_VAL/VOL` from the UVM 2020-3.2 mirror, 1 each of `NO_DPI_USED` and `NO_VISIT_CHECK` in the existing configuration without DPI, for a total of 5. ERROR/FATAL requires 0 occurrences in a normal run; unknown warnings or count discrepancies are failures. Do not change the attribute to non-volatile to avoid volatile warnings.

## Run the example

Prepare Python 3.10 or later, Verilator 5.052, a C++20 environment, [External UVM 2020-3.2](../local-uvm/README.md), and [Python environment for SystemRDL](../local-register-spec/README.md).

```sh
python3 examples/local-generated-ral/run.py \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2 \
  --rdl-python /tmp/lsi-rdl-venv/bin/python --out artifacts/generated-ral
python3 examples/local-generated-ral/run.py --profile nightly \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2 --rdl-python /tmp/lsi-rdl-venv/bin/python
python3 -m unittest discover -s examples/local-generated-ral/tests -v
```

JUnit reports 15/19 cases. There are 2 self-tests. Save the hashes of the generated files, independent contract, and library source, along with tool versions, build results, logs, transfer counts, and VCD waveforms. Require full goal coverage for each normal run, and do not add observations from negative tests. Do not repost external UVM source code to the repository. Multi-field, RC, generic RAL generation, and full APB conformance are out of scope.
