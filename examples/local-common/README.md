# Running verification examples with the shared Icarus runner

[日本語](README.ja.md)

Common runner for [ECC](../local-ecc/README.md), [SPI](../local-spi/README.md), [Timer and watchdog](../local-timer-watchdog/README.md), [Asynchronous FIFO](../local-async-fifo/README.md), [I²C](../local-i2c/README.md), [APB, timer, and watchdog](../local-apb-timer/README.md), [AHB-Lite](../local-ahb/README.md), [AXI4-Lite](../local-axi/README.md), [AHB/AXI-Lite to APB interconnect](../local-bus-bridge/README.md), [AXI4](../local-axi4/README.md), [DMA](../local-dma/README.md), [Multiple-master interconnect](../local-interconnect/README.md), [Asynchronous APB bridge](../local-cdc-bridge/README.md), [Timeout recovery](../local-recovery/README.md), [Low-power control](../local-power/README.md), [AXI4-Stream](../local-axis/README.md), [Fixed-point DSP](../local-dsp/README.md), [Conflict within the same region](../local-memory-order/README.md), [AXI width conversion](../local-width-converter/README.md), [Access control](../local-access-control/README.md), [ECC memory](../local-ecc-memory/README.md), [Clocks and resets](../local-clock-reset/README.md), [Interrupt priorities](../local-priority-irq/README.md), [Ring DMA](../local-descriptor-dma/README.md), [Credit-based communication](../local-credit-link/README.md), [Cache and DMA](../local-cache-dma/README.md), [AXI response ordering](../local-axi-reorder/README.md), [DMA ownership](../local-dma-ownership/README.md), [Stream DMA](../local-stream-dma/README.md), [CRC](../local-packet-crc/README.md), [64-bit counter](../local-counter-snapshot/README.md), [MBIST](../local-mbist/README.md), [Security lifecycle](../local-secure-lifecycle/README.md), [Performance monitor](../local-performance-monitor/README.md), [CDC handshake](../local-cdc-handshake/README.md), [JTAG TAP](../local-jtag-tap/README.md), [Address map](../local-address-map/README.md), [Lockstep monitoring](../local-lockstep-monitor/README.md), [INT8 systolic array](../local-systolic-array/README.md), [Requantization](../local-requantize/README.md), [Activation function](../local-activation/README.md), [Convolution line buffer](../local-conv-window/README.md), [Post-synthesis netlist simulation](../local-gate-sim/README.md), [Multicycle divider](../local-divider/README.md), [Comparison of the RISC-V core and the ISS](../local-riscv-iss/README.md), [Branch predictor](../local-branch-predictor/README.md), [Loads and stores](../local-load-store/README.md), [Exceptions and interrupts](../local-riscv-traps/README.md), [PMP checks](../local-riscv-pmp/README.md), [Cache coherence](../local-cache-coherence/README.md), [Internal scan and ATPG](../local-scan-atpg/README.md), [Sv32 page-table walk](../local-sv32/README.md), [TLB](../local-tlb/README.md), [Store buffer](../local-store-buffer/README.md), [Retry link](../local-retry-link/README.md), [DRAM command control](../local-dram/README.md), [DRAM start-up and bursts](../local-dram-burst/README.md), [SHA-256](../local-sha256/README.md), [Packet switch](../local-packet-switch/README.md), [LBIST](../local-lbist/README.md), [PLL lock wait, clock stop detection, and recovery](../local-pll-recovery/README.md), [Measurement of PLL output](../local-pll-clock-quality/README.md), [ADC capture and conversion](../local-adc-conversion/README.md), [PWM-triggered ADC conversion](../local-pwm-adc/README.md), [Gate-level simulation with delays](../local-gate-timing/README.md), [Multiple power domains](../local-power-domains/README.md), [Clock gating](../local-clock-gating/README.md), [Memory repair](../local-memory-repair/README.md), [Transition fault](../local-transition-fault/README.md), [Privilege modes and PMP](../local-riscv-priv/README.md), [Debug](../local-riscv-debug/README.md), [LR/SC and AMO](../local-riscv-atomic/README.md), [Register renaming and ROB](../local-rename-rob/README.md), [Floating-point adder](../local-fp-adder/README.md), [Prove values are defined after reset](../local-reset-x-formal/README.md), [Accelerating long-running counter tests](../local-long-counter/README.md), [CAN](../local-can/README.md), [8b/10b encoding](../local-linecode-8b10b/README.md), [Scrambler and PRBS](../local-scrambler-prbs/README.md), [Additional AXI4 features](../local-axi4-full/README.md), [CORDIC](../local-cordic/README.md), [CIC decimator](../local-cic-decimator/README.md), [IIR filter](../local-iir-biquad/README.md), [Error correction and error rate](../local-fec-ber/README.md), [I2S](../local-i2s-audio/README.md), [Fixed-point FFT](../local-fft/README.md), [Sensor packet receiver](../local-sensor-packet/README.md), [Wishbone-to-APB bridge](../local-wishbone-apb/README.md), [Fault-tolerant state machines](../local-fsm-hardening/README.md), [Trace key information flow](../local-secret-flow/README.md), [Entropy source health tests](../local-trng-health/README.md), [AES-128](../local-aes/README.md), [Secure boot](../local-secure-boot/README.md), [Reusing test intent](../local-portable-scenario/README.md), [Synthesizable self-checking testbench](../local-synth-testbench/README.md), [Trace buffer](../local-trace-buffer/README.md), [Buffer management](../local-buffer-manager/README.md), [OTP](../local-otp-fuse/README.md), [Token bucket](../local-rate-limiter/README.md), [Downscaling and upscaling](../local-image-scaler/README.md), [Delta-sigma modulator and CIC](../local-sigma-delta/README.md), [PLIC-style interrupt controller](../local-plic/README.md), [Pipelined multiplier](../local-mul-pipe/README.md), [Store-buffering litmus test and fences](../local-rvwmo-litmus/README.md), [IOMMU-like translation](../local-iommu/README.md), [Flash control](../local-flash-ctrl/README.md), [RTC](../local-rtc/README.md), [Clock switching](../local-clock-switch/README.md), [CAN FD](../local-canfd/README.md), [USB line coding](../local-usb-linecode/README.md), [2×2 mesh NoC](../local-noc-mesh/README.md), [JTAG → APB](../local-jtag-apb/README.md), [Hardware semaphore](../local-hw-semaphore/README.md), [mtime and mtimecmp](../local-clint/README.md), [LIN](../local-lin/README.md).

## From execution to configuration-based determination

[LBIST example](../local-lbist/README.md) also uses this runner. Check normal operation and detection of stuck-at faults. Record aliasing, in which different responses produce the same signature, as a diagnostic case outside normal coverage.

Generate expected values independent of inputs, and cross-check end state, count, and normal run coverage by configuration.

```mermaid
flowchart TD
  accTitle: From execution to configuration-based determination
  accDescr: Generate expected values independent of inputs, and cross-check end state, count, and normal run coverage by configuration.
  G["run.py for each example: stimulus and expected values"] --> V["vectors.txt"] --> S["Execute RTL and TB with Icarus"]
  S --> R["Cross-check exit code, completion count, and COUNT"]
  R --> C["Aggregate coverage for passed normal cases"]
  C --> E["Pass/fail determination per configuration, JUnit, and evidence"]
  S --> N["Negative test: schedule violation as a separate determination"]
  N --> E
```

The figure shows the dependency between execution and determination. Negative test coverage does not compensate for uncovered normal cases.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Normal cases | Match in termination, comparison count, and item count by type | Log and result.json |
| Pass/fail determination per configuration | Reach the mandatory goal in each configuration | coverage.json |
| Negative test | Scheduled labels match abnormal termination | Do not add to the coverage of normal runs |

## Setup and execution

Use a POSIX environment (macOS/Linux), Python 3.10 or later, and Icarus Verilog on the PATH (`iverilog` and `vvp`). No additional Python packages are required. Run from the repository root.

```sh
python3 examples/local-ecc/run.py
python3 examples/local-spi/run.py
python3 examples/local-timer-watchdog/run.py
python3 examples/local-async-fifo/run.py
python3 examples/local-i2c/run.py
python3 examples/local-apb-timer/run.py
python3 examples/local-ahb/run.py
python3 examples/local-axi/run.py
python3 examples/local-bus-bridge/run.py
python3 examples/local-axi4/run.py
python3 examples/local-system-regression/run.py --stage simulation
python3 examples/local-axis/run.py
python3 examples/local-dsp/run.py
python3 examples/local-memory-order/run.py
python3 examples/local-gap-regression/run.py --stage core
```

Each example runs normal boundary tests, seeded random tests, and four types of negative tests with intentional defects or incorrect expected values. ECC also executes two diagnostic cases outside the scope of guarantee as a separate category. Coverage is a simple implementation that aggregates `COVER` logs output by the testbench, rather than using SystemVerilog covergroups.

Each example's `run.py` creates stimuli and expected values, and `runner.py` in this directory executes and aggregates them. To reuse [Existing IRQ example](../local-irq-cdc/run.py) for process launch, timeout, and termination judgment, do not extract only the example directories; obtain the entire repository.

## Options and reproducibility

```sh
python3 examples/local-spi/run.py --configuration mode3-div4 --seed 42 --iterations 100 --out artifacts/spi-seed42
python3 examples/local-timer-watchdog/run.py --profile nightly --out artifacts/timer-nightly
```

- `--configuration`: default is `all`. Options can be confirmed in each example's README or `--help`.
- `--profile smoke|nightly`: default is smoke. nightly runs three times with the base seed, seed+1, and seed+2, and also increases the default number of random operations. Longer local regression; not automatically scheduled.
- `--seed`: Default is 17. `--iterations` is **Random operation count per seed**. Do not reduce exhaustive checks of ECC or fixed scenarios for each example.
- `--demo-bug 1..4`: Typically, the verification side also specifies the given mutations. To confirm detection of the intended defect as a failure of the normal regression, exit code 1 is the expected result. The four fixed mutation detection cases are also kept separately. For examples where the number of mutations is not four, declare the count in the runner's `MUTANTS`. The declared mutant count sets both the highest selectable mutant number and the number of fixed detection cases.
- `--timeout`: The number of seconds to apply for acquiring the tool version, each build, and each simulation. The default is 10 seconds, which is not the timeout for the entire regression.
- `--iverilog`, `--vvp`: Specify the command name on PATH, or the path to the executable. Relative paths are resolved relative to the directory from which the CLI was launched. Tool installation is not performed automatically.
- `--requirements`: Specify this when trying a different requirements catalog. Can be used for self-verification, such as adding unmet targets. Do not compare results with modified denominators against the standard catalog; verify the catalog version and hash.
- `--out`: New output destination. Existing directories are not overwritten. When omitted, assign a name containing the UTC timestamp under `artifacts/`.

Reproduce using the same source, catalog, Python and simulator versions, configuration, profile, seed, and iterations. Since generated vectors are also saved, they can be used for comparison when the random number generator version changes.

## Pass criteria and evidence

A normal run passes only if the exit code is 0, exactly one `RESULT PASS checks=N` record is present, the expected check count matches, and the `COUNT` records match by type without duplicates. Negative tests require the expected unique `CHECK_FAIL` label and a non-zero exit code. Irrelevant crashes, timeouts, and build failures are not counted as mutation detection successes.

Aggregate mandatory targets from **Only passed normal verification**, and all configurations must each achieve all targets. Observations from mutation runs and from diagnostics outside the ECC guarantee earn no credit toward normal verification targets. The runner exits with status 0 only after all planned cases finish, every case produces its expected result, and every configuration meets all mandatory targets. Here, 100% means that every goal in this example's catalog was met.

Save the following to the output destination.

- `manifest.json`: manifest.json containing all cases, inputs, expected values, configuration, seed, tool arguments, and SHA-256 of the source catalog. Also record plugin `EXTRA_INPUTS` such as the Python reference model to be incorporated.
- `tools.json`, version acquisition log, `builds.json`, configuration- and mutation-specific build logs.
- Per-test-case `vectors.txt`, `simulation.log`, `wave.vcd`, `result.json`.
- `requirements.json`: copy of the requirement catalog used.
- `coverage.json` lists each configuration’s required targets, how many were hit, which remain unhit, and which passing cases hit each target.
- `summary.json`: planned/completed counts, normal successes, mutation detections, diagnostic successes, and overall verdict.
- `junit.xml`: Write each run and **Pass/fail verdict for each configuration** as separate test cases.

Git does not track `artifacts/`. Aggregation results are saved even during normal errors such as build failures; however, if the final file is not completed due to forced termination or disk write failures, investigate using the remaining manifest and logs.

## Verification of the runner itself

```sh
python3 -m unittest discover -s examples/local-common/tests -v
python3 -m unittest discover -s examples/local-ecc/tests -v
python3 -m unittest discover -s examples/local-spi/tests -v
python3 -m unittest discover -s examples/local-timer-watchdog/tests -v
python3 -m unittest discover -s examples/local-async-fifo/tests -v
python3 -m unittest discover -s examples/local-i2c/tests -v
python3 -m unittest discover -s examples/local-apb-timer/tests -v
python3 -m unittest discover -s examples/local-ahb/tests -v
python3 -m unittest discover -s examples/local-axi/tests -v
python3 -m unittest discover -s examples/local-bus-bridge/tests -v
python3 -m unittest discover -s examples/local-axi4/tests -v
python3 -m unittest discover -s examples/local-dma/tests -v
python3 -m unittest discover -s examples/local-interconnect/tests -v
python3 -m unittest discover -s examples/local-cdc-bridge/tests -v
python3 -m unittest discover -s examples/local-recovery/tests -v
python3 -m unittest discover -s examples/local-power/tests -v
python3 -m unittest discover -s examples/local-axis/tests -v
python3 -m unittest discover -s examples/local-dsp/tests -v
python3 -m unittest discover -s examples/local-memory-order/tests -v
python3 -m unittest discover -s examples/local-secure-lifecycle/tests -v
python3 -m unittest discover -s examples/local-performance-monitor/tests -v
python3 -m unittest discover -s examples/local-cdc-handshake/tests -v
python3 -m unittest discover -s examples/local-jtag-tap/tests -v
python3 -m unittest discover -s examples/local-address-map/tests -v
python3 -m unittest discover -s examples/local-lockstep-monitor/tests -v
python3 -m unittest discover -s examples/local-gap-regression/tests -v
python3 -m unittest discover -s examples/local-systolic-array/tests -v
python3 -m unittest discover -s examples/local-requantize/tests -v
python3 -m unittest discover -s examples/local-activation/tests -v
python3 -m unittest discover -s examples/local-conv-window/tests -v
python3 -m unittest discover -s examples/local-ai-regression/tests -v
python3 -m unittest discover -s examples/local-gate-sim/tests -v
python3 -m unittest discover -s examples/local-divider/tests -v
python3 -m unittest discover -s examples/local-riscv-iss/tests -v
python3 -m unittest discover -s examples/local-branch-predictor/tests -v
python3 -m unittest discover -s examples/local-load-store/tests -v
python3 -m unittest discover -s examples/local-riscv-traps/tests -v
python3 -m unittest discover -s examples/local-access-control/tests -v
python3 -m unittest discover -s examples/local-axi-reorder/tests -v
python3 -m unittest discover -s examples/local-cache-dma/tests -v
python3 -m unittest discover -s examples/local-clock-reset/tests -v
python3 -m unittest discover -s examples/local-counter-snapshot/tests -v
python3 -m unittest discover -s examples/local-credit-link/tests -v
python3 -m unittest discover -s examples/local-descriptor-dma/tests -v
python3 -m unittest discover -s examples/local-dma-ownership/tests -v
python3 -m unittest discover -s examples/local-ecc-memory/tests -v
python3 -m unittest discover -s examples/local-mbist/tests -v
python3 -m unittest discover -s examples/local-packet-crc/tests -v
python3 -m unittest discover -s examples/local-priority-irq/tests -v
python3 -m unittest discover -s examples/local-stream-dma/tests -v
python3 -m unittest discover -s examples/local-width-converter/tests -v
python3 -m unittest discover -s examples/local-riscv-pmp/tests -v
python3 -m unittest discover -s examples/local-cache-coherence/tests -v
python3 -m unittest discover -s examples/local-scan-atpg/tests -v
python3 -m unittest discover -s examples/local-sv32/tests -v
python3 -m unittest discover -s examples/local-tlb/tests -v
python3 -m unittest discover -s examples/local-store-buffer/tests -v
python3 -m unittest discover -s examples/local-retry-link/tests -v
python3 -m unittest discover -s examples/local-dram/tests -v
python3 -m unittest discover -s examples/local-sha256/tests -v
python3 -m unittest discover -s examples/local-packet-switch/tests -v
```

The breakdown of the conventional 18 examples consists of 127 tests in total: common 14, ECC 6, SPI 4, timer/watchdog 6, asynchronous FIFO 6, I²C 5, APB interconnect 7, AHB 9, AXI 9, bus bridge 9, AXI4 6, DMA 6, multiple masters 6, asynchronous APB bridge 5, recovery 6, low power 5, Stream 6, DSP 6, and same-region contention 6. In addition to verifying the actual RTL, check for build failures, timeouts, unrelated abnormal terminations, insufficient completion records, incorrect or duplicate counts, missing coverage in normal verification, unmet requirements, catalog duplicates, and output destination protection. These are separate from the 136 self-test cases of the initial 11 runner examples and their JUnit counts.

As of 2026-11-07, the total self-tests for all local examples amount to 909 cases. Among these, the common simulations account for 391 cases across 58 examples, and the main common runner accounts for 24 cases, totaling 415 cases. The remaining 494 items are checks for formal, host integration, UVM, generation, search, and aggregation. This includes 19 items for the rational-number model runners of FP16/MXFP8/MXFP4, 4 items for Top-K, 5 items for the aggregation procedure for AI circuits, 12 items for connectivity, and 9 items for the instruction decoder. Checks are also performed for launching tools with relative paths and spaces, and for launching with the virtual environment's Python preserved. The 6 items using SystemRDL are executed in [Dedicated Python environment](../local-register-spec/README.md#setup-and-execution). Including the 136 items from the initial 11 examples, the total number of example self-tests is 1,044. The total self-tests, including the 218 items in `tools/tests`, amount to 130 groups and 1,262 items. The breakdown up to this point is the value as of 2026-11-07. In the execution on 2026-11-21, which includes examples added thereafter, the total self-tests were 204 groups and 2,402 items (`tools/tests` had 224 items, and examples had 2,178 items).

## AHB/AXI Formal Verification

[Local Formal Example](../local-bus-formal/README.md) is executed in a separate runner. In addition to Python, fixed versions of Yosys, SBY, and Z3 are prepared in a dedicated virtual environment. Safety proofs, data BMC, reachability, mutation detection, and overconstraint diagnostics are evaluated separately, and 45 JUnit tests are saved independently of simulation.

```sh
python3 -m unittest discover -s examples/local-bus-formal/tests -v
```

12 formal verdict tests can be executed without tools. Please check the actual proofs using the execution commands at the linked destination.

## Protocol, cross, X/reset, performance, code coverage

[Additional runner for bus verification](../local-bus-validation/README.md) aggregates native SVA and line/toggle measurement by Verilator with four-state checking by Icarus. The APB bridge and AXI4 can also be called child regressions. Keep the type of work and the JUnit reporting level distinct from both the 45 formal cases and the common runner's 2,202 smoke / 2,748 nightly cases across 115 examples.

```sh
python3 examples/local-bus-validation/run.py
python3 -m unittest discover -s examples/local-bus-validation/tests -v
```

## System examples and additional proofs

[System regression](../local-system-regression/README.md) executes five simulation examples and AXI4 formal FIFO equivalence as child regressions. The remaining two examples use [Common formal runner](../local-formal-common/README.md) and save a different plan, JUnit, and assumptions from this simulation runner. Do not double-count the pass/fail determination of the aggregate runner and the individual results of the children.

## C, cocotb, diff, completion deadline

Alongside the three examples above, [Seven additional verification cases](../local-advanced-regression/README.md) runs the C driver, cocotb, and simulator-differential examples and a completion-deadline proof under explicit progress assumptions. The three examples including C use [Another host runner](../local-host-common/README.md), and the completion deadline uses a common formal runner. Refer to each procedure for additional packages, check units, and negative test injection points. The number of negative tests does not represent a uniform RTL mutation detection rate.

## Failure minimization, coverage closure, protection, and additions to UVM

[Seven local regressions](../local-workflow-regression/README.md) includes four new circuits (width conversion, access protection, ECC memory, clock stop and reset), failure minimization, stimulus adjustment by coverage, and UVM. The four circuits use the common runner, and the remaining examples use [Another evidence auxiliary code](../local-exploration-common/README.md).

```sh
python3 examples/local-width-converter/run.py
python3 examples/local-access-control/run.py
python3 examples/local-ecc-memory/run.py
python3 examples/local-clock-reset/run.py
python3 examples/local-workflow-regression/run.py --stage core
```

After the previous addition, the plan covered 22 examples and 53 configurations, with 373 smoke and 479 nightly JUnit cases. The previous 18 examples and 45 configurations accounted for 317 smoke and 407 nightly cases. Four more examples and eight configurations added 56 smoke and 72 nightly cases. The self-test adds 24 items for the four circuits to the conventional 127 simulation items, totaling 151 items; search and UVM are counted separately. Do not reuse the confirmation results of the original 18 examples as execution results of new examples.

## Priority interrupts, ring-style DMA, credits, and cache

Of [Seven new aggregation procedures](../local-soc-regression/README.md), four circuits run with this common runner. JUnit with 2 configurations each for 4 mutation types, totaling 8 configurations: 56 smoke tests / 72 nightly tests. We also prepare 5 self-tests for each of the 4 circuits.

```sh
python3 examples/local-soc-regression/run.py --stage core
python3 examples/local-soc-regression/run.py --stage core --profile nightly
```

The previous common simulation added 26 examples and 61 configurations, with 429/551 JUnit tests. The simulation and common self-tests total 151 + 20 = 171 tests. The 18 tests for this round's tool integration, counterexample reproduction, and aggregation verification are in a separate category. Including 3 additions to other aggregation runners, the overall plan for local verification up to those additions is 275 tests. The verification corresponding to these seven examples comprises 38 items. Do not reuse the execution results of the conventional examples for the new examples.

## RAL and RTL connections, AXI ordering, DMA, CRC, counters, and MBIST

Of [The seven new examples](../local-extension-regression/README.md), six circuits use this runner. Each example has two configurations and four mutation types. Across all 12 configurations, JUnit reports 84 smoke and 108 nightly cases. The frontdoor of the generated RAL uses a different UVM runner.

```sh
python3 examples/local-extension-regression/run.py --stage core
python3 examples/local-extension-regression/run.py --stage core --profile nightly
```

When these seven examples were added, the common simulation suite had 32 examples and 73 configurations, with 513/659 JUnit cases and 206 simulation and shared self-tests. The new checks, including 2 generated RALs and 4 parent checks, total 41 items, including 5 additional review items. After the six examples below were added, there were 38 examples, 85 configurations, 597/767 JUnit cases, and 251 simulation and shared self-tests. Refer to the above "runner self-check" for the current item count and breakdown.


## Security, performance, CDC, JTAG, address map, lockstep

[6 examples supplementing the verification area](../local-gap-regression/README.md) also uses this common runner. With 2 configurations and 4 types of mutations each, the 12 configurations of JUnit consist of 84 smoke items and 108 nightly items. The normal child runs have these coverage targets: security 15, performance 13, CDC 15, JTAG 14, address map 13, and lockstep 12. The six examples have 45 self-tests, or 49 including the parent’s four.

```sh
python3 examples/local-gap-regression/run.py --stage core
python3 examples/local-gap-regression/run.py --stage core --profile nightly
```

When these six examples were added, the common simulation suite had 38 examples, 85 configurations, and 597/767 JUnit cases. The scope executed upon addition covered smoke and nightly runs for the six examples and 49 verification cases.


## MXFP4 4x4 GEMM and quantization

[FP16/MXFP8/MXFP4 examples](../local-mxfp4/README.md) incorporates the article and the fixed version of the original repository's specification and RTL, extends FP16/MXFP8, and executes them with Verilator. In addition to the upstream verification environment, an independent rational-number model is used to cross-check the dot products, rounding, and quantization midpoints for each mode. Nightly runs also execute conversions for all 65,536 E4M3 element pairs and all FP16 codes. These are not included in the example count, configuration count, or JUnit case count of this common Icarus runner. The 26 cases of the custom runner are pass/fail results for each test group, not parent-child aggregation judgments.

```sh
python3 examples/local-mxfp4/run.py
python3 examples/local-mxfp4/run.py --profile nightly
python3 -m unittest discover -s examples/local-mxfp4/tests -v
```

## Four examples of AI circuits

Among [Aggregation procedure for AI circuits](../local-ai-regression/README.md), four examples—systolic array, requantization, activation function, and line buffer—use this common runner. With two configurations and four types of mutations each, the eight JUnit configurations have 60 smoke tests and 76 nightly tests. This count includes four activation function diagnostics. The coverage targets for Normal run are 18 for systolic array, 19 for requantization, 14 for activation function, and 17 for line buffer, and the four self-tests total 30 cases.

```sh
python3 examples/local-ai-regression/run.py --stage simulation
python3 examples/local-ai-regression/run.py --stage simulation --profile nightly
```

In the activation function example, the vector contains exact function values and tolerances, and the testbench judges based on the error upper bound. Can be handled in the same runner/evidence format as other examples that seek bit-sequence matches. When the AI circuits were added, the common simulation suite had 42 examples, 93 configurations, and 657/843 JUnit cases. Top-K (formal) and MXFP4 (Verilator) use different runners and are not included in this count.

## Four examples that supplement the verification methodology

The three examples [Post-synthesis netlist simulation](../local-gate-sim/README.md), [Multicycle divider](../local-divider/README.md), and [Comparison of the RISC-V core and the ISS](../local-riscv-iss/README.md) use this common runner. [Gate-level simulation with delays](../local-gate-timing/README.md), added later, also uses this common runner and passes compile options (SDF delays) per configuration via the `iverilog_options` hook. [Formal verification of connectivity](../local-connectivity/README.md) uses [Shared formal verification procedure](../local-formal-common/README.md).

| Verification example | Configuration | JUnit (smoke / nightly) | Goals | Self-tests |
| --- | --- | --- | --- | --- |
| Post-synthesis netlist | `rtl` and `gate` | 14 / 18 | 9 | 6 |
| Multicycle divider | `w32` and `w8` | 14 / 18 | 16 | 8 |
| RISC-V core and ISS | `rv32i` | 7 / 9 | 16 | 10 |

Three optional hooks were added to the plugin for the post-synthesis netlist and gate-level timing examples. Examples that do not define these optional hooks continue to behave as before.

- `build_sources(args, configuration, parameters, mutation, directory)`: For each configuration and mutation, return the list of sources to compile and the execution result of their preparation. The post-synthesis netlist example runs Yosys here to create the netlist. If preparation fails, cases using that build become errors and point to the preparation log. If successful, record the preparation result and the SHA-256 of all actually compiled sources in `builds.json`. Since the manifest is created before execution, leave the hashes of the generated files here.
- `add_arguments(parser)`: Add per-example options (`--yosys`, `--cell-library`, etc.).
- `iverilog_options(parameters)`: Return the options to add to `iverilog` for each configuration. An example of gate-level simulation with delays is used to pass `-gspecify`, etc., only to configurations with SDF.

The divider example has formal `formal.py` (4 and 8 bits, 12 JUnit tests) separate from the simulation `run.py`. The common simulation with three additional examples totals 45 examples, 98 configurations, and 692/888 JUnit tests.

## Addition of the processor example

[Branch predictor](../local-branch-predictor/README.md) shares the core testbench and ISS of [Comparison of the RISC-V core and the ISS](../local-riscv-iss/README.md), and switches predictors across configurations `none`, `static`, and `dynamic`. There are 22/28 JUnit tests, 10 targets, and eight self-tests. The fixed `counters` instruction stream runs only with `dynamic`. To use core mutations 5 through 8, this example's `--demo-bug 1..4` selects mutations 5 through 8. Mutations that should pass in configurations not involving prediction are executed as diagnostics. When the branch predictor was added, the common simulation plan covered 46 examples and 101 configurations, with 713 smoke and 915 nightly JUnit cases.

[Loads and stores](../local-load-store/README.md) also shares the same core and testbench, adding byte and halfword accesses. The single configuration, `rv32i`, has 11 goals and eight self-tests. JUnit reports seven smoke cases and nine nightly cases. The `--demo-bug 1..4` for this example selects core mutations 9 through 12. When the load/store example was added, the common simulation plan covered 47 examples and 102 configurations, with 720 smoke and 924 nightly JUnit cases.

[Exceptions and interrupts](../local-riscv-traps/README.md) also shares the same core and testbench, and `TRAPS=1` adds machine-mode CSRs, exceptions, external interrupts, and MRET. The two configurations are `traps` (no prediction) and `traps-predict` (dynamic prediction). JUnit reports 14 smoke and 18 nightly cases, with ten coverage goals and 11 self-tests. This example's `--demo-bug 1..4` selects core mutations 13 through 16. The core uses the circuit proved in [Instruction decoder](../local-riscv-decoder/README.md) to detect illegal instructions, so its sources also include the decoder RTL. When the exception and interrupt example was added, the common simulation plan covered 48 examples and 104 configurations, with 734 smoke and 942 nightly JUnit cases.

## PMP, coherence, and internal scan

[PMP checks](../local-riscv-pmp/README.md), [Cache coherence](../local-cache-coherence/README.md), and [Internal scan and ATPG](../local-scan-atpg/README.md) also use this common runner. Across the three examples, each with two configurations, JUnit reports 42 smoke cases and 54 nightly cases. Their respective self-test counts are 8, 7, and 7, for a total of 22. The targets for normal cases are 16, 12, and 10 respectively. In the scan example, the actual number of detected faults observed from the serial output is also cross-checked with COUNT. After these additions, the plan covers 51 examples and 110 configurations, with 776 smoke and 996 nightly JUnit cases.

## Virtual memory, information flow, and timing analysis

[Sv32 page-table walk](../local-sv32/README.md) uses this common runner. The two configurations cover 22 goals. JUnit reports 14 smoke and 18 nightly cases, and there are eight self-tests. Five handshake and permission-denial goals were added to the original 17 on 2026-11-21. After Sv32 was added, the plan covered 52 examples and 112 configurations, with 790 smoke and 1,014 nightly JUnit cases.

[Constant-time comparison](../local-constant-time/README.md) uses the common formal procedure for 12 tasks and runs 6 self-tests. [OpenSTA example](../local-sta/README.md) executes 10 analyses and 11 JUnit items for evidence inspection, plus 9 self-test items, using the dedicated runner. The JUnit results from these two examples do not contribute to the shared simulation count.

## TLB, memory ordering, and retransmission link

[Integration of TLB and Sv32](../local-tlb/README.md), [Store buffer and FENCE](../local-store-buffer/README.md), and [Link with CRC, acknowledgments, and retransmission](../local-retry-link/README.md) also use this common runner. For each of the two configurations, the targets for normal cases are 21, 18, and 20, respectively. The three JUnit examples account for 42 smoke tests and 54 nightly tests; self-tests total 22 (8, 7, and 7, respectively). Verification of metadata passed to the TLB was added, and the self-test count for Sv32 alone became 8. At the point these three examples were added, the common simulation comprised 55 examples and 118 configurations, with 832 and 1068 JUnit items, respectively.

## DRAM, Hash operation, and packet switch

Run [DRAM command control](../local-dram/README.md), [SHA-256](../local-sha256/README.md), and [Packet switch](../local-packet-switch/README.md) on the same runner. Two configurations each; targets are 18, 15, and 14, respectively. Reach all targets for each configuration using only fixed scenarios, and detect all four mutations in each example. The three JUnit examples have 42 smoke and 54 nightly tests; self-tests have 7 each, totaling 21.

The DRAM checks use a timing monitor on the command pins and an external memory model. The SHA-256 checks compare against a digest from `hashlib`. The switch checks use an independent model of output ownership and input/output scoreboards. Each is an example that verifies the scope defined in the instructional material, not certification of DDR products, cryptographic modules, or the entire NoC.

At the time of addition, the common simulation plan was 58 examples and 124 configurations, with JUnit having 874 smoke and 1122 nightly tests. On 2026-10-31, smoke tests for all 58 examples and nightly tests for the three added examples were re-executed. It does not mean that all 1122 nightly cases of all examples were re-executed at that time. After adding `counters` to the branch predictor, it was 875 out of 1123 cases in 58 cases.

The [DRAM start-up, mode register and burst example](../local-dram-burst/README.md) added on 2026-12-26 also uses this shared runner. It has the two configurations `fast` and `slow`, 26/30 JUnit cases, 37 goals, 10 mutations and nine self-tests. It has no expected command sequence. The device model and the rule checks of the testbench judge the commands with absolute times.

## Combined use with native functional coverage

With [Separate runner for functional coverage](../local-functional-coverage/README.md), you can measure the coverpoint and cross of DRAM, SHA-256, and switch, and the actual `coverage.dat`. Aggregate `COVER` of this common runner and separate them, and cross-check the fixed bin set, all hits, and independent expected counts per bin for each normal run. JUnit has 36 smoke cases and 48 nightly cases, and 8 self-test cases, which are not included in the count of this common runner.

## Combined use with code coverage

The [Code coverage example](../local-code-coverage/README.md) uses Verilator to measure line, branch, expression, toggle, and FSM coverage on a small command-processing circuit. Identify missed targets in the baseline, run additional tests, merge databases from passing runs of the same configuration, annotate the source and check the controls. Smoke: 23 tests; nightly: 27 tests; self-test: 10 tests. These are aggregated separately from the JUnit of this common runner. The functional-goal counts derived from COVER logs have a different purpose and denominator. Report them separately.

## Power domain, clock gating, memory repair, transition fault

The following four examples added on 2026-11-20 also use this common runner.

| Verification example | Configuration | JUnit (smoke / nightly) | Goals | Mutation | Self-tests |
| --- | --- | --- | --- | --- | --- |
| [Multiple power domains](../local-power-domains/README.md) | `settle2` and `settle4` | 20 / 24 | 23 | 7 | 21 |
| [Clock gating](../local-clock-gating/README.md) | `a10-b14-div3` and `a16-b10-div5` | 16 / 20 | 12 | 5 | 12 |
| [Memory repair](../local-memory-repair/README.md) | `s1x1` and `s2x2` | 18 / 22 | 19 | 6 | 12 |
| [Transition fault](../local-transition-fault/README.md) | `at-speed` and `slow` | 15 / 19 | 10 | 4 | 19 |

The multiple-power-domain example uses the `build_sources` hook to add modules generated from the power-intent table to the build. For the transition fault example, similar to [Gate-level simulation with delays](../local-gate-timing/README.md), prepare synthesis, STA, and SDF with `build_sources`, and also use Yosys and OpenSTA. Three cases where the mutation count is not four declare the count in `MUTANTS`. The common simulation plan including the four cases covers 68 cases and 145 configurations; JUnit has 1038 smoke tests and 1328 nightly tests. The counts written in the section above are the values at the time of each addition.

## Five additional processor cases

The following five cases added on 2026-11-21 also use this common runner. The privileged-mode and debug examples share the core, testbench, and ISS from [Comparison of the RISC-V core and the ISS](../local-riscv-iss/README.md). `--demo-bug` selects core mutations starting at 18.

| Verification example | Configuration | JUnit (smoke / nightly) | Goals | Mutation | Self-tests |
| --- | --- | --- | --- | --- | --- |
| [Privilege modes and PMP](../local-riscv-priv/README.md) | `priv` and `priv-predict` | 18 / 22 | 25 | 6 | 15 |
| [Debug](../local-riscv-debug/README.md) | `debug` and `debug-predict` | 18 / 22 | 29 | 6 | 11 |
| [LR/SC and AMO](../local-riscv-atomic/README.md) | `word` and `pair` | 18 / 22 | 40 | 6 | 13 |
| [Register renaming and ROB](../local-rename-rob/README.md) | `rob4` and `free3-rob8` | 18 / 22 | 17 | 6 | 18 |
| [Floating-point adder](../local-fp-adder/README.md) | `small` and `binary32` | 30 / 34 | 25 | 7 | 15 |

Register renaming, the ROB, and the floating-point adder, like the divider, each have their own `formal.py` (16 JUnit cases, 18 cases). With the five examples included, the common simulation plan at that point covered 73 examples and 155 configurations. JUnit listed 1,140 smoke and 1,450 nightly cases.

On 2026-11-21, [Prove values are defined after reset](../local-reset-x-formal/README.md) (2 configurations, 32/36 JUnit tests, 21 targets, 6 mutation types, 23 self-tests) and [Accelerating long-running counter tests](../local-long-counter/README.md) (4 configurations, 37/45 tests, 17 targets, 6 mutation types, 14 self-tests) also use this common runner. Both plans include diagnostic cases that deliberately demonstrate missed mutations. Each also has a separate formal `formal.py` run, with 22 and 20 JUnit cases respectively. The common simulation plan including these two examples had 75 examples and 161 configurations at that time, with JUnit counts of 1209 for smoke and 1531 for nightly.

On the same day, 8 examples for communication and signal processing (CAN, 8b/10b encoding, scrambler and PRBS, remaining AXI4 functions, CORDIC, CIC decimator, IIR filter, error correction and error rate) also use this common runner. The configurations are 2, 1, 4, 1, 2, 2, 5, 2 in order, and the JUnit test counts are 28/32, 12/14, 60/68, 10/12, 26/30, 26/30, 80/90, 30/36 in order. The IIR filter adds 5 frequency response judgment cases to the common runner results. For CORDIC and error correction, `--timeout` default values are changed to 60 seconds and 30 seconds on the example side because sweep and statistical cases are long. The common simulation plan, with eight examples added, had 83 examples and 180 configurations at that time, with JUnit counts of 1481 for smoke and 1843 for nightly.

The four subsequently added examples (I2S, fixed-point FFT, sensor receive packet layer, Wishbone-to-APB bridge) also use this common runner. The configurations are 2, 3, 2, and 2 in order, with JUnit counts of 20/24, 45/51, 26/30, and 42/46 in order. The common simulation plan, with these four examples added, had 87 examples and 189 configurations at that time, with JUnit counts of 1614 for smoke and 1994 for nightly.

The five security and functional safety examples (fault-tolerant state machine, key information flow, health tests for the random number source, AES-128, secure boot) also use this common runner. The configurations are 2, 2, 2, 1, and 2 in order, with JUnit counts of 28/32, 18/22, 26/34, 13/15, and 64/84 in order. The fault-tolerant state machine, key information flow, and AES-128 also have the common formal runner `formal.py`. The common simulation plan, with five examples added, had 92 examples and 198 configurations at that time, with JUnit counts of 1763 for smoke and 2181 for nightly.

The seven examples of SoC, reuse, and prototyping (reuse of test intent, synthesizable self-checking testbench, trace buffer, buffer management, OTP, token bucket, scaling up and down) also use this common runner. The configurations are all two; JUnit counts are 50/90, 26/30, 26/30, 20/24, 20/24, 16/20, and 24/28, respectively. Buffer management and token bucket also have the common formal runner's `formal.py`. The common simulation plan with the seven examples added had 99 examples and 212 configurations at that time, with JUnit counts of 1945 for smoke and 2427 for nightly.

[Delta-sigma modulator and CIC](../local-sigma-delta/README.md) also uses this common runner. With two configurations, JUnit counts are 38/42, adding eight SNR judgment results to the common runner's results. The common simulation plan with this example added has 100 examples and 214 configurations, with JUnit counts of 1983 for smoke and 2469 for nightly.
