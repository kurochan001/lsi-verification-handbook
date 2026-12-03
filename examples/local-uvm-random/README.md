# Constrained randomization and native covergroups in UVM

[日本語](README.ja.md)

Reuse the [Existing UVM APB example](../local-uvm/README.md) agent, driver, monitor, and independent scoreboard, and connect new tests and subscribers. Local teaching material using SystemVerilog `rand`, `constraint`, `randomize()`, and actual coverpoint and cross.

## Random stimulus and observation coverage

Send to APB after randomize succeeds, and pass the actual completion observation to the independent scoreboard and native covergroup.

```mermaid
flowchart TD
  accTitle: Random stimulus and observation coverage
  accDescr: Send to APB after randomize succeeds, and pass the actual completion observation to the independent scoreboard and native covergroup.
  R["rand, constraint, randomize"] --> V{"Success, legal value?"}
  V -- "Yes" --> D["Existing UVM driver"] --> U["APB RTL"] --> M["monitor: observe actual completion"]
  V -- "No" --> F["Transmission abortion and failure"]
  M --> S["Independent scoreboard"]
  M --> C["Subscriber covergroup"] --> B["Cross-check 24 bins of coverage.dat"]
```

Secure boundaries with 12 fixed operations, then add random operations. Achievement of 24 bins does not represent the convergence performance of random stimulus alone.

| Coverage categories | Breakdown and pass criteria | Confirmation unit |
| --- | --- | --- |
| For bus | Address 4 + Direction 2 + Response 2 + Address × Direction 8 | 16 bin |
| For contention | Event 2 + Clear 2 + Cross 4 | 8 bin |
| Per normal run | Pass of independent comparison and hit of all 24 bins | Not compensated by union of configurations and seeds |

## Checks performed

Randomize reads, writes, addresses, data, and events. Constrain addresses to 0/4/8/12, PENDING write data to 0–15, and events to 0/1/3/15. Compare allowed error responses, including writes to RO and undefined addresses, in the scoreboard. After generation, verify constraint satisfaction, detect `randomize()` failures, and abort transmission.

The monitor passes the actual APB completions observed to the subscriber. The bus uses coverpoints with four address bins, two direction bins, two response bins, and eight address-by-direction bins. Contention coverage adds two event bins, two clear bins, and four cross bins, giving **Total 24 bins**. Treat wait 0/2 as separate runs, and require hits in all 24 bins in each normal run. Do not fill gaps with the union of both configurations.

First, secure the necessary bins with 12 fixed operations, then add random histories of 16 smoke operations and 100 nightly operations × 3 seeds. This is not a result claiming that 100% was achieved solely through random exploration. This is not a teaching material for evaluating data distribution or statistical quality.

## Run the example

Uses Verilator 5.052, C++20 build environment, Accellera UVM 2020-3.2, and Z3. Prepare [UVM setup](../local-uvm/README.md) and [Fixed environment including Z3](../local-formal-common/README.md). There is no need to recreate the existing environment.

```sh
python3 examples/local-uvm-random/run.py \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2 \
  --solver /tmp/lsi-bus-formal-venv/bin/z3 --out artifacts/uvm-random
python3 -m unittest discover -s examples/local-uvm-random/tests -v
```

The executable files for `--solver` and `--verilator` resolve to absolute paths by searching at startup. Even when a relative path is specified, it is not affected by changes to the simulation working directory.

`--profile nightly`, `--seed`, `--timeout`, `--build-timeout`, and `--verilator` can be specified. The seed is 0 to 2147483644. Re-run with the same seed in an independent process, and also require matching of the generated operation sequences. Include the same version of the tool, solver, and source as a reproduction condition.

## Negative tests and evidence

In addition to the existing 3 RTL mutations, try an inline constraint for `addr==1` that conflicts with address constraints, and disable subscriber sampling. The former requires `CRV_RANDOMIZE`, and the latter requires `CRV_COVERAGE` and a non-zero exit. These two are not included in the RTL mutation detection rate.

Read the actual covergroup counter of `coverage.dat`, confirm a fixed set of 24 names with no duplicates and all hits. Do not pass based solely on the display of `get_inst_coverage()`. A normal run also requires transfer count, read/write count, error count, generation count, UVM reports, and VCD. Only allow the two known warnings that appear in the existing configuration without DPI.

Save the hashes of the source and external libraries, build, tool version, solver, generation operation, breakdown of native bins, and results of normal runs and negative tests. JUnit reports 17 smoke cases and 21 nightly cases, including the build, individual runs, and per-configuration checks of coverage bins. Negative test observations do not add to the coverage of a normal run.

References [Verilator covergroup collection](https://verilator.org/guide/latest/simulating.html) and [Coverage format](https://verilator.org/guide/latest/exe_verilator_coverage.html). This is not an example of certifying commercial VIP, full APB conformance, or compatibility between different library versions.
