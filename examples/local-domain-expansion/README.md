# Running 12 verification topics together

[日本語](README.ja.md)

Each example provides runnable RTL in two configurations, a Python model for expected results, observation goals tied to requirements, and four mutants. Each child run records the waveform, stimulus, and detection label for failing cases.

| Topic | Behavior checked |
| --- | --- |
| [PLIC](../local-plic/README.md) | Tie-breaking between interrupts of equal priority, claim and completion, and retriggering |
| [Pipelined multiplier](../local-mul-pipe/README.md) | The product and its valid bit pass through the specified number of stages together |
| [RVWMO store-buffering litmus test](../local-rvwmo-litmus/README.md) | A forbidden outcome with fences and a reachable example without them |
| [IOMMU](../local-iommu/README.md) | Address translation, permission errors, and TLB invalidation |
| [Flash control](../local-flash-ctrl/README.md) | Serial programming and erase, write enable, busy time, and XIP reads |
| [RTC](../local-rtc/README.md) | Time updates, alarms, and timestamp capture for external events |
| [Clock switching](../local-clock-switch/README.md) | Input clock selection, stopping and restarting clocks, and updating the division ratio |
| [CAN FD](../local-canfd/README.md) | Transmit-frame bit stuffing, CRC, and bit-rate switching |
| [USB line coding](../local-usb-linecode/README.md) | NRZI for token and data packets, bit stuffing, and receive errors |
| [2×2 mesh NoC](../local-noc-mesh/README.md) | XY routing, stalled output ports, and draining accepted packets |
| [JTAG–APB](../local-jtag-apb/README.md) | APB transfers through the TAP, wait states, and error readback |
| [Hardware semaphore](../local-hw-semaphore/README.md) | Ownership acquisition and release, fence notifications, and limits on interrupt counts |

## Run the example

Use a fresh directory for output. Each example can also be run separately with its own `run.py`.

```sh
python3 tools/run_regression.py --example local-domain-expansion --profile smoke --out artifacts/domain-smoke
python3 tools/run_regression.py --example local-domain-expansion --profile nightly --out artifacts/domain-nightly
python3 -m unittest discover -s examples/local-domain-expansion/tests -v
```

For each configuration, smoke runs one directed case, one random seed, and four mutants. Nightly increases the random seed count to three. The 12 child examples run 144 smoke or 192 nightly cases. Adding 24 per-configuration coverage verdicts gives 168 smoke or 216 nightly JUnit cases. The parent JUnit report retains 12 verdicts, one for each child.

After the last child completes, the aggregate runner reconciles all exit statuses, profiles, seeds, run and mutation detection counts, coverage, JUnit, and source hashes. The RVWMO and pipelined multiplier examples invoke formal verification from their respective unit tests. Each README defines the protocol features and timing covered by that circuit.
