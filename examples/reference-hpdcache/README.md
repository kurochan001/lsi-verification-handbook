# HPDcache SystemC and UVM environments

[日本語](README.ja.md)

This example traces requests, memory responses, expected states, ordering, and stalls with the cache alone, before connecting to the CPU. Distinguish between the SystemC environment on the HPDcache RTL side and a separate UVM environment. See also [External DV comparison](../../docs/method/open-source-dv-environments.md).

## Reference revisions

| Target | Repository and fixed commit |
| --- | --- |
| RTL and SystemC TB | [cv-hpdcache / `9b065ccb7c61c37c0bc36b7bed7eab653bff00b8`](https://github.com/openhwfoundation/cv-hpdcache/tree/9b065ccb7c61c37c0bc36b7bed7eab653bff00b8) |
| UVM environment | [cv-hpdcache-verif / `f46150dd0b68f300255c8dddcec73e0c2c4f961e`](https://github.com/openhwfoundation/cv-hpdcache-verif/tree/f46150dd0b68f300255c8dddcec73e0c2c4f961e) |

The two are fixed versions for reading and are not a pair verified for mutual compatibility. Record the submodule and settings specified by the UVM side as the version of the actual DUT.

## Two entry points

| Path | Files to read | Runtime conditions and items to verify |
| --- | --- | --- |
| SystemC unit testbench | [rtl/tb/README.md](https://github.com/openhwfoundation/cv-hpdcache/blob/9b065ccb7c61c37c0bc36b7bed7eab653bff00b8/rtl/tb/README.md), [Makefile](https://github.com/openhwfoundation/cv-hpdcache/blob/9b065ccb7c61c37c0bc36b7bed7eab653bff00b8/rtl/tb/Makefile) | Verilator 5.018 or later and SystemC 2.3.4 or later, plus **SCV 2.0.1 or later**, Perl, and related tools. Environment for request generation and memory response without connecting a CPU |
| Unit stimulus and comparison | [hpdcache_test_random_seq.h](https://github.com/openhwfoundation/cv-hpdcache/blob/9b065ccb7c61c37c0bc36b7bed7eab653bff00b8/rtl/tb/sequence_lib/hpdcache_test_random_seq.h), [hpdcache_test_scoreboard.h](https://github.com/openhwfoundation/cv-hpdcache/blob/9b065ccb7c61c37c0bc36b7bed7eab653bff00b8/rtl/tb/include/hpdcache_test_scoreboard.h) | Generated requests and actual completions, memory model and expected states, randomization and termination conditions |
| UVM configuration | [README.md](https://github.com/openhwfoundation/cv-hpdcache-verif/blob/f46150dd0b68f300255c8dddcec73e0c2c4f961e/README.md), [hpdcache_env.svh](https://github.com/openhwfoundation/cv-hpdcache-verif/blob/f46150dd0b68f300255c8dddcec73e0c2c4f961e/testbench/env/hpdcache_env.svh) | Cache prefetcher, multiple stimuli, and shared components. Use Questa for upstream guidance |
| UVM comparison and execution plan | [hpdcache_sb.svh](https://github.com/openhwfoundation/cv-hpdcache-verif/blob/f46150dd0b68f300255c8dddcec73e0c2c4f961e/testbench/env/hpdcache_sb.svh), [nightly list](https://github.com/openhwfoundation/cv-hpdcache-verif/blob/f46150dd0b68f300255c8dddcec73e0c2c4f961e/testbench/simu/hpdcache_nightly_test_list) | Tests for load/store, AMO, LR/SC, waits, replacement, etc., and mapping of comparators and configurations |

The execution form on the SystemC side is as follows. Assuming `rtl/tb/` with dependencies and environment variables prepared in **Examples of commands not executed this time**.

```text
make build -j2
make run SEQUENCE=random LOG_LEVEL=1 NTRANSACTIONS=10000 SEED=42
```

The `full` environment of this repository includes SystemC, but does not prepare all dependencies of SCV or HPDcache. The fact that [SoCLib](../local-vci-soclib/README.md) ran is not sufficient to determine that this TB has been introduced.

## Scenarios to compare

Starting from a load after a store to the same address, map adopted configurations and specifications to partial writes, conflicts to the same set, eviction of dirty lines, additional requests during misses, backpressure, memory response ordering, AMO/LR/SC, reset/flush, etc. Also track incomplete information such as MSHR, acceptance/completion/cancellation correspondence, and writes to the external memory side. Do not generalize individual success to consistency after CPU connection or guarantees for the entire SoC.

The fixed UVM README specifies conditional operation in CFG1, disabling of the SV PLRU model, and unverified AXI5 adapters, among other things. The existence of test names or files alone does not confirm that all configurations and functions have been verified. Do not infer the status of the latest version from the fixed version's description.

What was confirmed this time was the fixed source, configuration, and path; the build, execution, and coverage closure of both TBs remain unconfirmed. Retain the Solderpad license on the RTL side and the individual display of the UVM side and external dependencies' LICENSE.
