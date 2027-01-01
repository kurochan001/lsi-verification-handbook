# LSI Verification Handbook — From Specification to Sign-off

We use AI to assist development. People decide specifications and acceptance. [AI policy](AI_POLICY.md) · [Contributing](CONTRIBUTING.md) · [Agent guidelines](AGENTS.md)

[日本語](README.ja.md)

[Glossary](docs/glossary.md)  /  [Frequently asked questions](docs/faq.md)

[![License: Apache-2.0 WITH LLVM-exception](https://img.shields.io/badge/License-Apache--2.0%20WITH%20LLVM--exception-blue)](LICENSE)
[![Quality](https://github.com/kurochan001/lsi-verification-handbook/actions/workflows/quality.yml/badge.svg)](https://github.com/kurochan001/lsi-verification-handbook/actions/workflows/quality.yml)
[![Nightly](https://github.com/kurochan001/lsi-verification-handbook/actions/workflows/nightly.yml/badge.svg)](https://github.com/kurochan001/lsi-verification-handbook/actions/workflows/nightly.yml)
[![Kirimasim latest](https://github.com/kurochan001/lsi-verification-handbook/actions/workflows/kirimasim.yml/badge.svg)](https://github.com/kurochan001/lsi-verification-handbook/actions/workflows/kirimasim.yml)
[![FPGA verification](https://github.com/kurochan001/lsi-verification-handbook/actions/workflows/fpga.yml/badge.svg)](https://github.com/kurochan001/lsi-verification-handbook/actions/workflows/fpga.yml)
[![RTL: SystemVerilog](https://img.shields.io/badge/RTL-SystemVerilog-8A2BE2)](examples/README.md)
[![Python: 3.12+](https://img.shields.io/badge/Python-3.12%2B-blue)](#setup-and-execution)
[![Verification: SVA / UVM / Formal](https://img.shields.io/badge/Verification-SVA%20%2F%20UVM%20%2F%20Formal-2e7d32)](#the-verification-workflow)

### Use of commercial simulators and other commercial EDA tools

Commercial software licenses may restrict reverse engineering, use of a product to develop competing products, and publication of comparisons and evaluation results.

To avoid license violations, keep development independent and make verification reproducible, this project prohibits the following activities regardless of the license terms of any individual product.

- Running commercial simulators or other commercial electronic design automation (EDA) tools for the purpose of development, investigation, comparison, or verification within this project
- Comparing behavior, performance or results with those of these products
- Reverse engineering these products or investigating how they work internally
- Asking a third party to perform any of the above activities
- Using or posting output or diagnostics from these products

This prohibition also covers third-party results, anonymized excerpts and summaries. Sharing this material through file attachments or external links is also prohibited.

Base implementation and verification on published standards and specifications, minimal examples you create to reproduce the behavior, analytical solutions, independent reference models and [open-source tools approved by the project](docs/OPEN_SOURCE_TOOLS.md).

## Project overview

This handbook shows how to turn an LSI specification into a verification plan and decide when verification is complete. It connects each requirement to stimulus, observations, expected results, coverage, and evidence for sign-off. It includes step-by-step guides, runnable RTL and testbenches, record templates, case studies, and walkthroughs of public design verification (DV) environments.

**Explore 13 public projects and see how their verification environments work.** Browse the [CPU, arithmetic IP, memory, bus, NIC, and security IP projects](#13-public-verification-environments).

What happens when a FIFO receives simultaneous read and write requests while empty or full? In an interrupt controller, which takes priority when an event coincides with a clear? Use the specification to answer those questions, choose inputs, define expected results, and decide what to check. The examples exercise the required conditions, check correct behavior, and use deliberately faulty implementations to test the checkers.

<a id="読む順序"></a>

<a id="目的から資料を選ぶ"></a>

## Find a guide for your task

[Open-source tools and approved uses](docs/OPEN_SOURCE_TOOLS.md)

Start with the workflow overview, then move through specification, planning, testbench design, regression, and sign-off. The later sections cover circuit types, individual techniques, applications, and project operations. Circuit topics start with checks that apply to a broad range of IP.

### 1. Get an overview and run your first example

| Objective | Where to start |
| --- | --- |
| Understand the verification workflow | [Verification workflow](#the-verification-workflow) / [From specification to sign-off](docs/method/spec-to-verification-method.md) |
| Run an example locally | [Setup and execution](#setup-and-execution) / [Environment setup and diagnostics](tools/ENVIRONMENT.md) |
| Work through an example from specification to sign-off | [APB and interrupt capstone](docs/capstone-apb-irq/README.md) / [Completed sign-off record](docs/capstone-apb-irq/signoff-example.md) |
| Look up terminology and interpret results | [Glossary](docs/glossary.md) / [Find an answer in the FAQ](docs/faq.md#where-to-start-with-a-question) |
| Find examples for your circuit or verification method | [Browse examples by topic](#verification-examples) / [All verification examples](examples/README.md) |

### 2. Write the specification and RTL

| Objective | Where to start |
| --- | --- |
| Write an LSI specification | [Design intent, document structure, and requirements](docs/method/lsi-specification-writing.md) / [Specification template](docs/templates/lsi-specification.md) |
| Write synthesizable RTL | [RTL coding guidelines](docs/method/synthesizable-rtl-guidelines.md) covers latches and multiple drivers, assignments, widths and signedness, clocks and resets, memory inference, and synthesis results |

### 3. Plan the verification effort

| Objective | Where to start |
| --- | --- |
| Derive verification items from a specification | [Turn a paragraph into a verification plan](docs/method/spec-to-test-items-walkthrough.md) / [Worksheet](docs/templates/spec-to-test-items.md) |
| Select which combinations of conditions to test | [Selection criteria and a worked example](docs/method/cross-test-selection-walkthrough.md) / [Decision record template](docs/templates/interaction-coverage-plan.md) |
| Document the plan and results | [Scope](docs/templates/verification-scope.md) / [Sign-off record](docs/templates/signoff-record.md) / [Formal proof plan](docs/templates/formal-proof-plan.md) / [Fault injection plan](docs/templates/fault-injection-plan.md) |

### 4. Build a testbench

| Objective | Where to start |
| --- | --- |
| Plan and run randomized tests | [Procedure](docs/method/constrained-random-verification.md) / [Generating FIFO stimulus in Python](examples/local-fifo/README.md) / [Constrained randomization in SystemVerilog and UVM](examples/local-uvm-random/README.md) |
| Compare RTL against a C++ reference model | [Verification procedure](docs/method/cpp-reference-verification.md) / [Streaming FIR filter](examples/local-cpp-reference/README.md) |
| Apply UVM fundamentals in a testbench | [UVM fundamentals and reading guide](docs/method/uvm-basics.md) / [Configuration, coordination, and reuse](docs/method/uvm-practical-design.md) |
| Design and review the testbench architecture | [Testbench architecture template](docs/templates/testbench-architecture.md) / [Review checklist](docs/templates/review-checklists.md) |
| Reuse test intent at block and SoC level | [Two implementations of a scenario model](examples/local-portable-scenario/README.md) / [Using one driver for TLM-2.0 and RTL](examples/local-tlm-platform/README.md) / [Latency-insensitive comparison](examples/local-latency-insensitive-compare/README.md) |
| Migrate an existing verification environment to UVM | [Step-by-step migration guide](docs/method/uvm-migration-guide.md) / [Migration plan template](docs/templates/uvm-migration-plan.md) |

### 5. Run tests, investigate failures, and manage regressions

| Objective | Where to start |
| --- | --- |
| Investigate lint findings and test failures | [Handling lint warnings](docs/method/lint-and-waivers.md) / [Failure analysis](docs/method/failure-analysis.md) / [Issue report](docs/templates/verification-issue.md) |
| Track repeated stimuli, reproduce runs, and turn failures into regression tests | [Managing randomized searches](docs/method/random-search-management.md) / [Retaining passing cases and scheduling reruns](docs/method/random-search-management.md#do-not-use-past-pass-results-as-a-reason-for-permanent-exclusion) / [Classify inputs and replay a saved run](docs/method/random-search-management-walkthrough.md) |
| Run examples affected by a change | [Selection rules and supporting evidence](tools/AFFECTED.md) |
| Report failures, reruns, and the accepted result | [Run history report](tools/REPORTING.md) / [Rerun a test after a real timeout](examples/local-regression-report/README.md) |
| Use metrics to assess progress toward closure | [Metrics and the closure process](docs/method/verification-metrics-and-closure.md) / [Generate a trend table](examples/local-closure-trend/README.md) / [Analyze a defect that escaped verification](docs/templates/escape-analysis.md) |
| Improve simulation performance | [Measure performance and assess trade-offs](docs/method/simulation-performance.md) |
| Check verification items against test results automatically | [Traceability procedure](docs/method/verification-plan-automation.md) / [Interrupt example](examples/local-plan-traceability/README.md) |

### 6. Assess verification completeness

| Objective | Where to start |
| --- | --- |
| Decide when to exclude uncovered RTL | [Use reachable cases and unreachability proofs to classify gaps](examples/local-coverage-unreachable/README.md) / [Code coverage workflow](docs/method/code-coverage.md) |
| Evaluate test effectiveness with generated mutants | [MCY, functional equivalence, and mutation detection rate](examples/local-auto-mutation/README.md) |
| Prove eventual completion without a fixed deadline | [Fairness and a counterexample that waits forever](examples/local-liveness/README.md) |

### 7. Verify individual circuit types

| Objective | Where to start |
| --- | --- |
| Verify bus protocols | [Common checks and a protocol comparison](docs/method/bus-protocol-verification.md) / [Features outside the examples' scope](docs/method/bus-protocol-verification.md#features-not-covered-by-the-execution-example) |
| Verify interrupts | [From interrupt sources through claim, completion, and CPU acceptance](docs/method/interrupt-verification.md) / [PLIC-style controller](examples/local-plic/README.md) / [mtime, mtimecmp, and the 32-bit update sequence](examples/local-clint/README.md) / [Interrupt priorities](examples/local-priority-irq/README.md) / [APB and interrupts](examples/local-apb-irq/README.md) |
| Verify asynchronous crossings | [Verifying asynchronous crossings](docs/method/asynchronous-verification.md) / [Structural analysis of a netlist](examples/local-cdc-structural/README.md) / [Reconvergence](docs/method/asynchronous-verification.md#reconvergence) / [Asynchronous FIFO](docs/method/asynchronous-verification.md#async-fifo) |
| Verify memory and its support logic | [Functional verification and manufacturing fault tests](docs/method/memory-verification.md) / [DRAM controllers and memory subsystems](docs/method/dram-verification.md) / [ECC memory](examples/local-ecc-memory/README.md) / [MBIST](examples/local-mbist/README.md) / [Repair with spare rows and columns](examples/local-memory-repair/README.md) |
| Verify arithmetic datapaths | [When to use bit-exact, tolerance-based, or statistical checks](docs/method/arithmetic-datapath-verification.md) / [Fixed-point FIR filter](examples/local-dsp/README.md) / [Divider](examples/local-divider/README.md) / [Floating-point adder](examples/local-fp-adder/README.md) |
| Verify hardware/software integration | [From register specification to driver and SoC](docs/method/hw-sw-integration-verification.md) / [Generation from SystemRDL](examples/local-register-spec/README.md) / [C driver](examples/local-c-driver/README.md) |
| Check post-synthesis logic and timing | [Roles of lint, equivalence checking, gate-level simulation, and STA](docs/method/gate-level-and-timing-verification.md) / [Post-synthesis netlist](examples/local-gate-sim/README.md) / [Timing simulation with SDF](examples/local-gate-timing/README.md) / [OpenSTA](examples/local-sta/README.md) / [RTL-to-netlist equivalence](examples/local-lec-netlist/README.md) / [STA across modes and corners](examples/local-sta-modes/README.md) |
| Verify DFT and manufacturing test logic | [DFT verification workflow](docs/method/dft-verification.md) / [Scan and ATPG](examples/local-scan-atpg/README.md) / [LBIST example](examples/local-lbist/README.md) / [Transition faults and at-speed capture](examples/local-transition-fault/README.md) |
| Verify a low-power design | [Low-power verification and limits of UPF execution](docs/method/low-power-verification.md) / [Drain, isolate, retain, and restore](examples/local-power/README.md) / [Multiple power domains and X injection](examples/local-power-domains/README.md) / [Clock gating, clock switching, and odd-ratio division](examples/local-clock-gating/README.md) / [Estimate power from switching activity](examples/local-power-estimate/README.md) |
| Verify a processor | [Verification procedure](docs/method/processor-verification.md) / [Compare a processor core with an ISS](examples/local-riscv-iss/README.md) / [Exceptions and interrupts](examples/local-riscv-traps/README.md) / [Formal checks at instruction retirement](examples/local-riscv-formal/README.md) / [Compare against public test programs](examples/local-riscv-official-tests/README.md) / [Privilege modes and PMP](examples/local-riscv-priv/README.md) / [Debug](examples/local-riscv-debug/README.md) / [Store-buffering litmus test and fences](examples/local-rvwmo-litmus/README.md) / [Pipelined multiplier](examples/local-mul-pipe/README.md) |
| Verify security properties | [Derive verification checks from asset and threat models](docs/method/security-verification.md) / [Access control](examples/local-access-control/README.md) / [Lifecycle states](examples/local-secure-lifecycle/README.md) / [Prove constant-time behavior](examples/local-constant-time/README.md) / [Fault-tolerant state machines](examples/local-fsm-hardening/README.md) / [Trace key information flow](examples/local-secret-flow/README.md) / [Fault injection campaign](examples/local-fault-campaign/README.md) / [Entropy source health tests](examples/local-trng-health/README.md) / [AES-128](examples/local-aes/README.md) / [Secure boot](examples/local-secure-boot/README.md) |
| Verify PLL, ADC, and PWM control | [PLL lock acquisition and recovery](examples/local-pll-recovery/README.md) / [PLL output period, pulse width, and jitter](examples/local-pll-clock-quality/README.md) / [ADC sampling and conversion](examples/local-adc-conversion/README.md) / [PWM-triggered ADC conversion](examples/local-pwm-adc/README.md) |
| Co-simulate SPICE and RTL | [Connecting the models and handling time and tolerances](docs/method/spice-cosimulation.md) / [RC voltage control](examples/local-spice-cosim/README.md) / [PWM, the RC filter, and ADC sampling time](examples/local-pwm-spice/README.md) / [Real-number model of a SAR ADC](examples/local-rnm-sar-adc/README.md) / [SAR ADC closed through a SPICE circuit with kirimasim-ams](examples/local-ams-sar-adc/README.md) / [Automated pass/fail checks for SPICE regressions](examples/local-spice-regression/README.md) / [Liberty and SPICE](examples/local-liberty-vs-spice/README.md) / [Power-on reset](examples/local-por-sequence/README.md) / [I²C open-drain signaling](examples/local-i2c-open-drain/README.md) / [Delta-sigma modulator](examples/local-sigma-delta/README.md) |

### 8. Explore specific verification techniques

| Objective | Where to start |
| --- | --- |
| Verify multiple outstanding requests and out-of-order responses in UVM | [IDs, tokens, and cancellation on reset](examples/local-uvm-outstanding/README.md) |
| Verify an FPGA prototype or product | [FPGA verification workflow](docs/method/fpga-verification.md) / [iCEBreaker synthesis, place and route, and hardware checks with CI support](examples/manual-fpga-icebreaker/README.md) |
| Turn prototype and hardware failures into regression tests | [Prototyping and post-silicon validation](docs/method/prototyping-and-post-silicon.md) / [Synthesizable self-checking testbench](examples/local-synth-testbench/README.md) / [Trace buffer](examples/local-trace-buffer/README.md) |
| Develop UVM responders, register tests, and layered sequences | [Responder agent and callbacks](examples/local-uvm-reactive/README.md) / [Built-in register sequences](examples/local-uvm-reg-sequences/README.md) / [Layered sequences, lock, and grab](examples/local-uvm-layering/README.md) |
| Connect a C reference model through DPI | [DPI-C and file-based integration](examples/local-dpi-model/README.md) |
| Write reusable SystemVerilog assertions | [A property library and three tests](examples/local-sva-patterns/README.md) |
| Prove data integrity, register properties, and reset behavior | [Single-item tracking](examples/local-formal-data-integrity/README.md) / [Generate register properties](examples/local-register-formal/README.md) / [Prove values are defined after reset](examples/local-reset-x-formal/README.md) |
| Shorten long-running counter tests | [Compare width reduction, counter loading, and force](examples/local-long-counter/README.md) |
| Verify communication encoding and framing | [CAN 2.0A](examples/local-can/README.md) / [CAN FD](examples/local-canfd/README.md) / [LIN](examples/local-lin/README.md) / [USB line coding](examples/local-usb-linecode/README.md) / [8b/10b encoding](examples/local-linecode-8b10b/README.md) / [Scrambler and PRBS](examples/local-scrambler-prbs/README.md) / [Additional AXI4 features](examples/local-axi4-full/README.md) / [I2S](examples/local-i2s-audio/README.md) / [Sensor packet receiver](examples/local-sensor-packet/README.md) / [Wishbone-to-APB bridge](examples/local-wishbone-apb/README.md) |
| Check signal processing circuits against tolerances and statistical criteria | [CORDIC](examples/local-cordic/README.md) / [CIC decimator](examples/local-cic-decimator/README.md) / [IIR filter](examples/local-iir-biquad/README.md) / [Error correction and error rate](examples/local-fec-ber/README.md) / [Fixed-point FFT](examples/local-fft/README.md) |
| Connect image processing clock domains with an asynchronous FIFO | [Color keying, YCbCr-to-RGB conversion, alpha blending, and display](examples/local-video-async/README.md) covers pixel alignment with SOF/EOL, prefill, supply rate, display underflow, and recovery |
| Verify RAM port configurations and address units | [Single-port, 1R1W, and true dual-port RAM examples](examples/local-ram-ports/README.md) / [Detect word/byte address errors](examples/local-ram-ports/README.md#word-byte) |
| Run advanced RAM examples | [Four RAM tutorials and a combined regression](examples/local-memory-common/README.md) / [Partial writes with ECC](examples/local-ecc-rmw/README.md) / [Image double buffering](examples/local-video-double-buffer/README.md) / [An asynchronous FIFO with synchronous RAM](examples/local-sync-ram-fifo/README.md) / [Unaligned access and endianness](examples/local-unaligned-memory/README.md) |
| Verify a VCI bus and an external SoCLib model | [Verification procedure](docs/method/vci-soclib-verification.md) / [SoCLib CABA RAM](examples/local-vci-soclib/README.md) |

### 9. Follow an application from IP to SoC

| Objective | Where to start |
| --- | --- |
| Move from an image processing IP to a CPU-based SoC | [Image processing verification](docs/method/image-processing-verification.md) / [Standalone Sobel IP](examples/local-image-sobel/README.md) / [ROM-booted SoC](examples/local-image-soc/README.md) |
| Move from a network IP to a CPU-based NIC | [Network verification](docs/method/network-verification.md) / [ARP and UDP echo IP](examples/local-network-echo/README.md) / [Network SoC](examples/local-network-soc/README.md) |
| Study communication protection and fault response in automotive systems | [Verification procedure](docs/method/automotive-verification.md) / [End-to-end communication guard](examples/local-e2e-guard/README.md) / [Small ECU](examples/local-automotive-ecu/README.md) |
| Study fault response in aerospace and high-reliability systems | [Verification procedure](docs/method/aerospace-verification.md) / [TMR register](examples/local-tmr/README.md) / [FDIR subsystem](examples/local-fdir/README.md) |
| Explore sensing, control, and actuation in robotics | [Verification procedure](docs/method/robotics-verification.md) / [PWM and encoder](examples/local-motion-io/README.md) / [Single-axis closed-loop control](examples/local-motion-control/README.md) |

### 10. Maintain the environment and consult reference projects

| Objective | Where to start |
| --- | --- |
| Run and review an AI-generated verification proposal | [Review procedure](docs/method/ai-verification-review.md) / [Review a flawed proposal](examples/local-ai-review/README.md) |
| Explore verification environments from public projects | [13 public verification environments](#13-public-verification-environments) / [Choose a project and check its tool requirements](docs/method/open-source-dv-environments.md) |
| Inspect results from kirimasim | [Results by version, environment, and example](docs/case-study-kirimasim/results.md) / [Latest run](https://github.com/kurochan001/lsi-verification-handbook/actions/workflows/kirimasim.yml) / [Scope and rerun instructions](docs/case-study-kirimasim/README.md) |
| Check documentation, diagrams, and CI | [Documentation and tool checks](tools/QUALITY.md) / [SVG diagram index](docs/figures/README.md) / [CI on changes and nightly runs](tools/CI.md) |
| Explore case studies and source attribution | [IEEE 1800-2023 verification case study](docs/case-study-ieee1800/README.md) / [PROVENANCE.md](PROVENANCE.md) |

Follow this sequence: **Read a method, try it on a small circuit, then record the plan and results**. When applying a method to your own design, adapt the example requirements and pass criteria to your IP specification and configuration.

The glossary and FAQ also cover [Lint findings and the warning register](docs/faq.md#13-static-checks-and-warning-management), [Failure triage](docs/faq.md#14-failure-analysis-and-reproduction), [Evaluating AI-generated proposals](docs/faq.md#15-ai-assisted-verification), [UVM reuse at higher levels and block-specific reset](docs/faq.md#16-uvm-migration-subsystem-reuse-and-multiple-clocks), and [Specification changes and run history](docs/faq.md#17-specification-changes-proof-dependencies-and-interpreting-run-results). Each points to runnable examples, pass criteria, and the evidence to retain.

```mermaid
flowchart LR
  accTitle: How the guides, examples, and records fit together
  accDescr: Read the method guide, try its stimulus and checks in a runnable example, then use the templates to record your plan and results. The case studies show how teams applied and revised the methods.
  M["Read the method<br/>docs/method"] --> E["Run the RTL and testbench<br/>examples"]
  E --> T["Record plans and results<br/>docs/templates"]
  C["Read a case study<br/>See how the method was applied"] -.-> E
```

<a id="検証の進め方"></a>

## The verification workflow

### Overview

```mermaid
flowchart TD
  accTitle: From specification to verification sign-off
  accDescr: Define requirements and pass criteria, review the stimulus and checks, then use run evidence and coverage gaps to revise the plan.
  R["Specification, requirement IDs, observation points, and pass criteria"] --> P["Independently review stimulus, checkers, and coverage goals"]
  P --> E["Run the tests and save input versions, results, and unmet goals"]
  E --> J["Decide on sign-off using required coverage and residual risk"]
  J -- "Additional verification" --> P
  J -- "Revise the specification" --> R
```

Break the specification down into requirements with observable conditions and expected results. For each requirement, define the stimulus, observation points, and pass/fail checks. Have an independent reviewer check alignment with the specification and the ability to detect faults. Retain evidence for the exact design revision and configuration tested.

### What does each verification method check?

The RTL being verified is the **DUT (Design Under Test)**. The environment that supplies inputs and checks the results is the **Testbench**. The diagram shows a typical simulation environment. Derive expected results from the specification and inputs, then compare them with the observed RTL behavior using a reference independent of the implementation. Each example's README describes its checkers and measurements.

```mermaid
flowchart TD
  accTitle: Stimulus, observation, checking, and coverage in simulation
  accDescr: Apply the same input to the RTL and the reference model. Compare the observed RTL output with the independently computed result. Assertions check signal relationships. Functional and code coverage measure which conditions and parts of the RTL were exercised.
  S["Stimulus generator<br/>Directed cases and random inputs"] --> D["RTL under test<br/>DUT"]
  S --> R["Reference model<br/>Calculate expected results"]
  D --> M["Monitor<br/>Observe I/O, acceptance, and completion"]
  R --> B["Scoreboard<br/>Compare against expected results"]
  M --> B
  D --> A["Assertions<br/>Check values and timing"]
  M --> F["Functional coverage<br/>Measure conditions from the specification"]
  D -. "Measure exercised behavior" .-> C["Code coverage<br/>Lines, branches, toggles, and more"]
```

For example, use a scoreboard to check data values and order, assertions to check that signals remain stable during a stall, and functional coverage to track combinations of empty, full, and simultaneous requests. Each method answers a different question about the design.

| Method | What it checks | How to interpret the result |
| --- | --- | --- |
| Expected-value checks and assertions | Did the observed values, ordering, and timing meet the requirements? | Zero violations can still leave required conditions untested. |
| Functional coverage and cover properties | Did the test reach the specified functions, states, boundaries, and combinations? | Coverage can reach 100% even when outputs are wrong. |
| Code coverage | Which RTL lines, branches, expressions, signal transitions, and state transitions did the tests exercise? | Review missing functionality and gaps in the verification plan separately. |
| Formal verification | Does a property hold under the stated assumptions and model? | Check the property, assumptions, and reachability. Distinguish bounded checking from proof. |

For **Verification sign-off**, trace these results back to the requirements and review required configurations, evidence, unmet goals, exceptions, and residual risks. Coverage percentages and failure counts alone cannot establish that product verification is complete.

### Plan the work and define its scope

| Resource | What it covers |
| --- | --- |
| [Writing an LSI specification that can be verified](docs/method/lsi-specification-writing.md) | Design intent and binding requirements, functional sections, acceptance conditions, expected results and sampling points, boundaries, conflicts and recovery, diagrams, and change control. Includes a [Specification template](docs/templates/lsi-specification.md) |
| [Synthesizable RTL guidelines](docs/method/synthesizable-rtl-guidelines.md) | Synthesizable constructs and implementation-dependent behavior, sequential and combinational logic, widths, FSMs, clocks and resets, RAM, and inference checks |
| [From specification to verification](docs/method/spec-to-verification-method.md) | Extract requirements, select verification methods, arrange independent review, and define completion criteria |
| [Worked example: deriving verification items from a specification](docs/method/spec-to-test-items-walkthrough.md) | A worked example deriving open specification questions, a conditions table, verification items, expected results, and observation points from a short interrupt specification |
| [Automatically match verification items with run evidence](docs/method/verification-plan-automation.md) | Trace sources, requirements, verification items, tests, configurations, checkers, and goals to results. Reject missing or stale evidence. |
| [Review verification scope for gaps](docs/method/verification-gap-review.md) | Lint, reset and X behavior, CDC/RDC, performance, low power, protection, integration, physical design, and manufacturing |
| [Asynchronous verification: CDC, RDC, reconvergence and asynchronous FIFOs](docs/method/asynchronous-verification.md) | Inventory crossings, inspect synchronizers, check relative arrival times and reconvergence, Gray pointers and status flags, reset and recovery from stalls, and identify checks requiring physical analysis |
| [Verifying feature interactions with cross coverage](docs/method/feature-interaction-verification.md) | Concurrent operation, ordering, interruption and recovery, factors, constraints, and priority goals. Includes the [Proposal](docs/feature-interaction-coverage-proposal.md) and [Record template](docs/templates/interaction-coverage-plan.md) |
| [Selecting cross-coverage conditions](docs/method/cross-test-selection-walkthrough.md) | Choose mandatory cases, ordinary pairwise combinations, and priority higher-order crosses. Record unselected cases and add tests based on results and cost. |
| [Reduce verification workload](docs/method/verification-reduction.md) | Reduce boundaries, representative configurations, combinations, and tests while documenting how coverage goals and fault detection are preserved |

The [Interrupt circuit SVA example](examples/local-sva/README.md) breaks the requirement “latch events, clear them using W1C, and assert IRQ only when enabled” into the following items. W1C (write one to clear) clears each bit to which software writes a one.

| Requirement | Stimulus condition | Check and coverage goal |
| --- | --- | --- |
| A set takes priority when an event coincides with a clear | Accept an event and a clear on the same clock edge | Assert that the pending bit is set. Cover the antecedent and the outcome. |
| Hold state when no operation occurs | Generate an interval with neither an event nor a clear | Assert that the pending state remains stable and cover the hold condition. |
| Latch an event regardless of its enable bit | Accept an event while masked, then enable it | Assert the pending bit sets while masked and check the IRQ logic. Cover both masked and enabled cases. |

This example updates state at the acceptance edge. The state-update assertions check the result at the following clock sample. Specify the clock, reset, and sampling point for each requirement so that others can reproduce the check.

### Develop stimulus, checkers, and formal proofs

| Resource | What it covers |
| --- | --- |
| [Constrained-random verification](docs/method/constrained-random-verification.md) | Legal stimulus, distributions, seeds, reproducibility, targeting coverage gaps, and shrinking failing cases |
| [SVA assertions and cover properties](docs/method/sva-verification.md) | Assert, assume, and cover statements, signal sampling, history, reset, and end-of-run handling |
| <a id="目視確認をアサーションに置き換える"></a>[From waveform inspection to automated checks](docs/method/assertion-based-regression.md) | Document each visual check, confirm it detects faults, and add it to regression. Includes a [Migration record](docs/templates/assertion-migration.md) |
| [Applying UVM](docs/method/uvm-verification.md) | Agents, monitors, scoreboards, RAL, requirements traceability, and pass criteria. See also [Fundamentals](docs/method/uvm-basics.md) and [Practical testbench design](docs/method/uvm-practical-design.md) |
| [Migrating an existing environment to UVM](docs/method/uvm-migration-guide.md) | Inventory existing assets, run passive monitors and checkers alongside the original environment, replay stimulus, and compare coverage goals, fault detection, and completion criteria before and after migration |
| [Formal verification](docs/method/formal-verification.md) | Assumptions and initial states, abstraction and decomposition, bounded checks and proofs, counterexamples, and reachability |

Turn a visual check into an assertion by specifying which input is accepted, at what time, and what must happen next. Confirm that the assertion passes for correct behavior and fails for a known fault. Check for unreachable antecedents and disabled checkers, and retain the test in regression with an exit status and supporting evidence. Use waveforms to investigate failures and refine the sampling conditions.

### Track coverage, fault detection, and regression results

| Resource | What it covers |
| --- | --- |
| <a id="機能カバレッジを確認する"></a>[Functional coverage](docs/method/functional-coverage.md) | Derive functions, states, boundaries, and crosses from the specification. Link hits on required bins to the corresponding comparison results. |
| <a id="コードカバレッジを確認する"></a>[Code coverage](docs/method/code-coverage.md) | Measure line, branch, expression, toggle, and FSM coverage. Analyze gaps, add tests, merge databases, and document exclusions. |
| [Mutation testing](docs/method/mutation-verification.md) | Inject deliberate faults to test detection. Distinguish undetected mutants, equivalent mutants, and incomplete runs. |
| [Continuous regression](docs/method/continuous-regression.md) | Plan per-change, scheduled, and sign-off runs. Compare planned and actual results and track resources, reruns, and evidence. |
| [Static checks and warning management](docs/method/lint-and-waivers.md) | Catalog all DUT configurations, track new and resolved warnings, record known findings and waivers, and review them when inputs change |
| [Failure analysis and regression testing](docs/method/failure-analysis.md) | Preserve original evidence, distinguish issues in the RTL, expected results, checker settings, and environment, then test the fix with identical inputs |
| [Verification metrics and closure](docs/method/verification-metrics-and-closure.md) | Track defect discovery, open issues, coverage trends, intermittent pass/fail results, and escaped defects to inform closure |
| [Simulation performance](docs/method/simulation-performance.md) | Profile execution time and assess the effects of waveforms, two-state versus four-state simulation, and build partitioning while preserving the intent of each check |
| [FPGA verification](docs/method/fpga-verification.md) | Requirements for FPGA products, resource inference, startup, place and route, constraints, bitstreams, board validation, and how product verification differs from prototyping |
| [Prototyping and post-silicon validation](docs/method/prototyping-and-post-silicon.md) | Compare FPGA prototypes, emulators, silicon, and simulation. Choose observation methods and turn hardware failures into regression cases. |
| [Reviewing AI-generated verification proposals](docs/method/ai-verification-review.md) | Missing requirements, incorrect use of history, unreachable antecedents, and correlated errors in the DUT and reference model |

The packet-switch example crosses the output port, end-of-packet status, and receiver ready signal to identify which combinations occurred. The code coverage example adds tests and merges coverage databases to exercise gaps from the baseline run, including XOR operations and rejected responses. Investigate each gap to distinguish missing stimulus, unreachable behavior, measurement errors, and omissions in the requirements or implementation.

<a id="検証例一覧"></a>

## Verification examples

Choose a topic for a list of examples with their scope, main checks, and required tools. Each example's README lists its run instructions and pass criteria.

<a id="学びたいことから選ぶ"></a>

### Browse by learning objective

Start with the FIFO to practice applying stimulus, comparing expected results, measuring required conditions, and detecting faults. Then choose an example that matches your objective.

| Learning objective | Guides and examples | What to look for |
| --- | --- | --- |
| Apply the full verification workflow to one IP block | [Capstone exercise](docs/method/verification-capstone.md) / [Specification change example](examples/local-spec-change/README.md) | Trace requirements, verification items, checks, hits, revisions, and change impact to a decision to sign off or defer |
| Verify the interrupt path | [Interrupt verification workflow](docs/method/interrupt-verification.md) / [PLIC-style controller](examples/local-plic/README.md) / [mtime and mtimecmp](examples/local-clint/README.md) | Pending/clear conflicts, equal priorities and thresholds, claim and completion, 64-bit access through a 32-bit interface, and spurious interrupts caused by the driver's update sequence |
| Verify asynchronous transfers and reconvergence | [Verifying asynchronous crossings](docs/method/asynchronous-verification.md) / [IRQ and CDC](examples/local-irq-cdc/README.md) / [Asynchronous FIFO](examples/local-async-fifo/README.md) | Path arrival skew, premature acceptance, loss and duplication, Gray pointers, synchronizer delay on full/empty, and reset and recovery |
| Learn how DFT runs detect faults | [DFT verification workflow](docs/method/dft-verification.md) / [LBIST](examples/local-lbist/README.md) / [Scan and ATPG](examples/local-scan-atpg/README.md) | Pattern generation, signature compaction, fault classification, aliasing, test mode, and recovery |
| Verify RAM configurations and word/byte address conversion | [RAM port comparison](examples/local-ram-ports/README.md) | 32- and 64-bit widths, byte enables, range and alignment, synchronous reads, collisions, and the limits of readback through the original write path |
| Verify automotive bus data-link behavior | [Automotive verification workflow](docs/method/automotive-verification.md) / [CAN FD](examples/local-canfd/README.md) / [LIN](examples/local-lin/README.md) | Bit stuffing and CRC, rate changes, break-length boundaries, protected identifiers, checksum types, and bus release after a bit error |
| Verify control arithmetic together with timing | [Robotics verification workflow](docs/method/robotics-verification.md) / [Individual I/O blocks](examples/local-motion-io/README.md) / [Closed-loop control](examples/local-motion-control/README.md) | Complementary PWM, Gray decoding, PI saturation, plant tracking, computation deadlines and cancellation, and stopping and restarting |
| Verify redundancy, fault containment, and recovery | [Aerospace verification workflow](docs/method/aerospace-verification.md) / [TMR](examples/local-tmr/README.md) / [FDIR](examples/local-fdir/README.md) | Fault models, single-fault guarantees and their limits, a fault coincident with commit, acknowledgment versus recovery, and a full memory rescan |
| Verify networking and packet processing | [Verification procedure](docs/method/network-verification.md) / [Ethernet, ARP, and UDP IP](examples/local-network-echo/README.md) / [CPU-based NIC](examples/local-network-soc/README.md) | A receiver without backpressure, dropping whole frames, FCS and checksums, DMA ownership and IRQs, and CPU-generated replies |
| Verify line-buffered image processing | [Image processing workflow](docs/method/image-processing-verification.md) / [Sobel IP](examples/local-image-sobel/README.md) | Edges, corners, frame boundaries, signed arithmetic, saturation, stalls, and independent per-pixel comparison |
| Verify clock crossings and display in an image pipeline | [Image processing with an asynchronous FIFO](examples/local-video-async/README.md) | YCbCr and alpha, transferring pixels with SOF/EOL, fixed-rate display, bandwidth and buffer depth, errors, and coordinated reset |
| Verify integration of a CPU, memory, buses, and IP | [Small image processing SoC](examples/local-image-soc/README.md) | ROM boot, AHB-Lite/APB/AXI4, DMA, final response and IRQ, and CPU checks of every pixel |
| Derive verification items from a specification | [Completed verification item table](docs/method/spec-to-test-items-walkthrough.md) | Clarify ambiguities. Identify states, boundaries, conflicts, and ordering, and distinguish stimulus from expected results. |
| Manage cross-coverage combinatorial growth | [Condition selection example](docs/method/cross-test-selection-walkthrough.md) / [APB example](examples/local-apb-irq-coverage/README.md) | Decide which cases are mandatory, representative, or unresolved. Preserve higher-order, sequence, and stress cases and add tests for uncovered conditions. |
| Learn randomized verification | [Planning and completion criteria](docs/method/constrained-random-verification.md) / [FIFO in Python](examples/local-fifo/README.md) / [SystemVerilog and UVM example](examples/local-uvm-random/README.md) | Combine directed cases with random tests, validate constraints, reproduce seeds and input sequences, compare independently, target coverage gaps, and shrink failing sequences |
| Carry random search results forward | [Deduplication, reproduction, and regression](docs/method/random-search-management.md) / [Hands-on exercise](docs/method/random-search-management-walkthrough.md) | Distinguish seeds, inputs, and sets of covered bins. Record all trials, minimize and freeze failing inputs, then replay them against a new build. |
| Learn how UVM works and how to design with it | [Learning guide](docs/method/uvm-basics.md) / [Practical testbench design](docs/method/uvm-practical-design.md) | Items, phases, factory, configuration, coordination, RAL ownership, SVA, and closure |
| Explore DV environments for real CPUs, IP, and bus VIP | [Index of 13 reference projects](#13-public-verification-environments) / [Compare by objective](docs/method/open-source-dv-environments.md) | Follow public verification plans, testbench structure, and result comparisons. Identify tools and dependencies required to run each project. |
| Reuse existing verification assets in UVM | [Migration guide](docs/method/uvm-migration-guide.md) / [Replay identical inputs in passive and active modes](examples/local-uvm-migration/README.md) | Trace the original requirements, replace the driver, retain 14 items and 20/21 goals, and add RAL checks |
| Coordinate multiple agents | [APB configuration and GAIN datapath](examples/local-uvm-coordination/README.md) | Virtual sequences, expected results when configuration and data arrive together, observation order, stalls and cancellation, and native coverage bins |
| Reuse child UVM environments at a higher integration level | [Two IP blocks and hierarchical RAL](examples/local-uvm-hierarchy/README.md) | Shared driver, passive child monitors, register submaps, relocation, and a top-level virtual sequence |
| Coordinate multiple clocks and independent resets | [Top-level UVM example](examples/local-uvm-multiclock/README.md) | Timestamp-ordered observations, reset generations, cancellation on one-sided reset, rejection of stale responses, and reset release order |
| Track changes in static analysis findings and warnings | [Shared lint checks](examples/local-lint/README.md) | All DUT and shared RTL configurations, known findings and waivers, and how a warning-free run differs from an unchanged warning baseline |
| Diagnose a failure from its log | [Failure analysis exercise](examples/local-failure-triage/README.md) | For a comparison error, check both the RTL and the expected value against the specification. Distinguish environment failures from disabled checks. |
| Automatically compare RTL inputs and outputs | [Synchronous FIFO](examples/local-fifo/README.md) | Independent reference queue, empty/full states, data ordering, and mutation detection |
| Verify integrated peripherals | [APB, UART, and interrupts](examples/local-apb-uart/README.md) | Trace bus operations through transmission, reception, and IRQ. Check stalls and reset. |
| Automate waveform checks | [SVA for an interrupt controller](examples/local-sva/README.md) | Assert and cover properties, sampling, fault detection, and end-of-run checks |
| Measure conditions derived from the specification | [Native functional coverage](examples/local-functional-coverage/README.md) | Bins and crosses for DRAM, SHA-256, and a switch; hit counts and uncovered cases |
| Identify unexercised RTL | [Code coverage](examples/local-code-coverage/README.md) | Baseline and additional tests, database merging, and annotated source |
| Prove properties over a large input space | [RISC-V instruction decoder](examples/local-riscv-decoder/README.md) | Check legality across all instruction words, outputs for legal instructions, and counterexamples for faulty implementations |
| Manage assumptions and guarantees in compositional proofs | [Sender, receiver, and interconnect contracts](examples/local-compositional-formal/README.md) | Prove that the supplying component satisfies each assumption. Check wiring and dependencies for missing proofs, stale revisions, and cycles. |
| Learn to apply AI to verification | [Usage guide and request records](docs/method/ai-verification-review.md) / [Run saved proposals](examples/local-ai-review/README.md) / [Case study](docs/case-study-ieee1800/README.md) | Extract requirements, develop proposals, and review them independently. Identify incorrect expected values and SVA, then test execution and fault detection. |

Use AI to help organize requirements, propose tests and assertions, and analyze coverage gaps and failures. Compare each proposal with the specification. Use independent review and actual runs to evaluate correctness and fault detection.

<a id="公開プロジェクトの参照例8件"></a>

<a id="公開プロジェクトの参照例13件"></a>

### 13 public verification environments

These reading guides connect small runnable examples to verification environments for production CPUs, IP, and bus VIP. Each guide identifies the pinned revision, suggested reading order, required tools, and scope examined.

| Reference project | What you can learn | What this repository checked |
| --- | --- | --- |
| [Ibex DV](examples/reference-ibex-dv/README.md) | Instruction generation, memory responses, interrupts, RVFI, and co-simulation with Spike | Reviewed the pinned source and configuration |
| [CVA6](examples/reference-cva6-dv/README.md) | Verification paths by CPU configuration, Verilator/Spike, and UVM comparison settings | Reviewed the pinned source and configuration |
| [OpenTitan](examples/reference-opentitan-dv/README.md) | UART verification plan, shared UVM environment, RAL, comparisons, and coverage | Ran Python examples to extract, query, and edit the verification plan |
| [CV32 family / CORE-V-VERIF](examples/reference-core-v-verif/README.md) | DV for E40P, E40X, and E40S, including OBI, IRQ, debug, RVFI/RVVI, and ISS | Reviewed the pinned source and configuration |
| [CVFPU / cvfpu-uvm](examples/reference-cvfpu-uvm/README.md) | Floating-point formats, rounding, exception flags, a C++/MPFR reference model, IDs, and flush | Reviewed the environment and comparison paths |
| [HPDcache](examples/reference-hpdcache/README.md) | Standalone SystemC testbench and UVM subsystem, cache misses, replacement, and outstanding requests | Reviewed the source of both environments |
| [Mirafra mBits](examples/reference-mirafra-vip/README.md) | APB/AXI4 VIP, BFMs, comparisons, and back-to-back, master, and slave connections | Reviewed the source, regression list, and configuration |
| [PicoRV32](examples/reference-picorv32/README.md) | Add automatic value, ordering, count, and timeout checks to a minimal CPU and memory testbench | Ran the upstream testbench, one passing case, and two negative cases with Icarus |
| [PULP AXI](examples/reference-pulp-axi/README.md) | AXI random masters and slaves, crossbar checks, IDs, outstanding requests, stalls, and regression across configurations and seeds | Reviewed the pinned source, checker enablement, and CI conditions |
| [LiteDRAM](examples/reference-litedram/README.md) | DRAM refresh, AXI frontend, ECC correction and detection, and self-checks in Python/Migen | Ran six refresh and ECC tests with Migen |
| [Corundum](examples/reference-corundum/README.md) | cocotb verification of a NIC, PCIe, and DMA, including expected packets, queues, completions, and the configuration matrix | Reviewed the pinned source, comparisons, and CI conditions |
| [NVDLA](examples/reference-nvdla/README.md) | AI accelerator inputs, weights, configuration, interrupts, trace replay, and output memory comparison | Reviewed the pinned revision and checked the I/O fix using eight C++ unit-test conditions. The RTL and computational C model were not run |
| [Caliptra](examples/reference-caliptra/README.md) | Cryptographic and key-management IP, expected vectors, UVM predictors and comparators, zeroization, and functional coverage | Used SHA-512 to review the pinned sources, connections, and tool requirements |

The 13 reference projects are counted separately from registered local examples and nightly jobs. The full upstream DV environments have not been run here. Individual guides record the OpenTitan plan operations, the limited PicoRV32 RTL exercise, six LiteDRAM tests, and C++ unit checks for the NVDLA I/O fix. See also [Compare projects by objective, tool requirements, and license](docs/method/open-source-dv-environments.md).

### Browse by topic

| Topic | Main subjects |
| --- | --- |
| <a id="バスレジスタアドレス"></a>[Buses, registers, and addressing](examples/README.md#buses-registers-and-addressing) | APB, AHB, AXI, VCI, width conversion, address maps, SoCLib models, and AXI4 wrapping bursts, narrow transfers, and exclusive accesses |
| [Bus protocols](docs/method/bus-protocol-verification.md) | Acceptance and completion, stability during stalls, outstanding requests, IDs and ordering, bursts, error responses, and the features covered for each protocol |
| <a id="fifo通信仲裁"></a>[FIFOs, communications, and arbitration](examples/README.md#fifos-communications-and-arbitration) | FIFOs, ready/valid, UART, SPI, I²C, CAN, CAN FD, LIN, USB line coding, 8b/10b, scramblers, PRBS, retransmission, and packet switching |
| <a id="割り込みタイマー周辺機能の結合"></a>[Interrupts, timers, and peripheral integration](examples/README.md#interrupts-timers-and-peripheral-integration) | Interrupts, a PLIC-style controller, mtime and mtimecmp, timers, watchdogs, RTCs, semaphores, and peripheral interconnects |
| [Interrupts](docs/method/interrupt-verification.md) | Source behavior, pending and clear, enables and masks, priority, claim and completion, CPU acceptance, driver updates, and races at interfaces |
| <a id="dmaメモリ順序制御"></a>[DMA, memory, and ordering](examples/README.md#dma-memory-and-ordering) | DMA, DRAM, caches, coherence, visibility and ordering, fence litmus tests, IOMMU-style translation, serial flash, and linked-list buffer management |
| [Memory](docs/method/memory-verification.md) | RAM ports and collisions, byte enables, ECC and scrubbing, MBIST, caches, DRAM, and FIFOs. Distinguishing functional verification from manufacturing fault testing |
| [DRAM controllers and memory subsystems](docs/method/dram-verification.md) | Judging rules, data and progress separately, errors that ordinary checks miss, bringing in external verification IP, sharing start-up software, performance, and where formal verification helps |
| [Asynchronous verification (CDC/RDC)](docs/method/asynchronous-verification.md) | Synchronizer structures, reconvergence, multi-bit and pulse transfers, asynchronous FIFOs, reset crossings, delay injection, and physical constraints |
| [DFT and manufacturing test](docs/method/dft-verification.md) | Internal scan and ATPG, MBIST, LBIST PRPGs, MISRs and aliasing, JTAG, test mode, and recovery |
| <a id="cdcクロックリセット低電力"></a>[CDC, clocks, resets, and low power](examples/README.md#cdc-clocks-resets-and-low-power) | Asynchronous transfer, clock stopping and switching, reset, isolation, retention, and recovery |
| [Low-power design](docs/method/low-power-verification.md) | Power state tables, isolation, retention, level shifters, startup and shutdown sequencing, clock gating, wake-up, activity-based power estimation, and limits of UPF execution |
| [Security](docs/method/security-verification.md) | Asset and threat models, access control, lifecycle states, constant-time behavior, information flow, fault-attack countermeasures, and key zeroization |
| <a id="演算故障注入保護性能dft"></a>[Arithmetic, fault injection, protection, performance, and DFT](examples/README.md#arithmetic-fault-injection-protection-performance-and-dft) | DSP, CORDIC, CIC, IIR, error correction and error rate, SHA-256, AES, ECC, access protection, fault-tolerant FSMs, key information flow, entropy source health tests, secure boot, fault injection campaigns, OTP, MBIST, JTAG and scan, synthesizable self-checking testbenches, and trace buffers |
| [Arithmetic datapaths](docs/method/arithmetic-datapath-verification.md) | Bit-exact, tolerance-based, and statistical checks, fixed-point rounding and saturation, exhaustive tests, boundary cases, random tests, formal verification, and integer and rational models |
| [FPGA implementation and hardware verification](examples/manual-fpga-icebreaker/README.md) | iCEBreaker, ALU self-checks, pin and clock constraints, FPGA synthesis, place and route, and LEDs indicating correct and mutated behavior. Dedicated CI covers implementation. Physical board checks are manual and unverified. |
| <a id="ai用回路"></a>[AI accelerator circuits](examples/README.md#ai-accelerator-circuits) | Systolic arrays, requantization, activation functions, convolution, Top-K, and GEMM |
| <a id="ネットワークパケット処理"></a>[Networking and packet processing](examples/README.md#networking-and-packet-processing) | Ethernet FCS, ARP, IPv4/UDP, NIC and DMA, switching, credits, retransmission, 2×2 mesh NoCs, and token buckets |
| <a id="航空宇宙高信頼システム"></a>[Aerospace and high-reliability systems](examples/README.md#aerospace-and-high-reliability-systems) | TMR, ECC and scrubbing, fault injection, FDIR, deadline monitoring, maintenance, and recovery |
| <a id="ロボティクスモーション制御"></a>[Robotics and motion control](examples/README.md#robotics-and-motion-control) | PWM, quadrature encoders, fixed-point PI controllers, closed-loop control, deadline and progress monitoring |
| <a id="オートモーティブ"></a>[Automotive systems](examples/README.md#automotive-systems) | End-to-end communication protection, CAN FD and LIN data-link layers, windowed watchdogs, command update deadlines, output inhibition, fault latching, and recovery |
| <a id="アナログデジタル協調"></a>[Analog/digital co-simulation](examples/README.md#analogdigital-co-simulation) | Linear RC circuits solved with ngspice, ideal ADCs and DACs, RTL voltage control, time synchronization, comparison with analytical solutions, validation of real-number models, SPICE regression, corner and Monte Carlo analysis, origins of Liberty values, power-on reset, I²C open-drain signaling, and delta-sigma modulation |
| <a id="画像処理"></a>[Image processing](examples/README.md#image-processing) | Line buffers, 3×3 windows, Sobel filtering, a CPU-based image processing SoC, and rational-ratio image scaling |
| <a id="プロセッサ"></a>[Processors](examples/README.md#processors) | RISC-V, ISS comparisons, formal checks at retirement, public test programs, privilege and debug, LR/SC, register renaming and ROBs, decoding, PMP, Sv32 and TLBs, dividers, multipliers, floating-point addition, interrupt sources (PLIC-style controller and mtime), and fence litmus tests |
| [Processor verification workflow](docs/method/processor-verification.md) | Retirement-level comparisons, instruction sequences and hazards, precise exceptions and interrupts, privilege and protection, memory ordering, debug, and performance counters |
| <a id="静的タイミング解析"></a>[Static timing analysis](examples/README.md#static-timing-analysis) | OpenSTA, setup and hold, missing constraints, and missing timing paths |
| [Gate-level verification and timing](docs/method/gate-level-and-timing-verification.md) | Roles of lint, synthesis, equivalence checking, gate-level simulation, STA, and constraint verification. X optimism and pessimism, initial values, post-scan equivalence, and STA across modes and corners. |
| <a id="フォーマル検証等価性反例再現"></a>[Formal verification, equivalence, and counterexample replay](examples/README.md#formal-verification-equivalence-and-counterexample-replay) | Proof, reachability, equivalence, counterexample replay, connectivity, tracking a single data item, generating register properties, and checking that values are defined after reset |
| <a id="svauvm仕様生成ソフトウェア連携検証効率"></a>[SVA, UVM, specification-driven generation, software integration, and verification efficiency](examples/README.md#sva-uvm-specification-driven-generation-software-integration-and-verification-efficiency) | Assertions and property libraries, functional and code coverage, UVM, RAL, responder agents, layering, generation, C, DPI, cocotb, search and reduction, shorter tests, scenario reuse, TLM, latency-insensitive comparison, and closure metrics |
| [Hardware/software integration](docs/method/hw-sw-integration-verification.md) | From a register specification to headers, RAL, and drivers, cocotb, a ROM-booted SoC, interrupt handlers, DMA, and stages of environment bring-up |

See [Verification examples](examples/README.md) for details of all examples and [Counts and run history](examples/README.md#counts-and-run-history) for configurations, run counts, and historical results.

[History of additions moved from the README](PROVENANCE.md#readme-history-20261101) records when topics were added, the counts at each stage, and the checks completed.

<a id="準備と実行"></a>

## Setup and execution

Clone the entire repository and run commands from its root directory. The examples reuse RTL and shared runners from other directories.

In [Environment setup and diagnostics](tools/ENVIRONMENT.md), choose `docs` to edit documentation, `smoke` to run representative examples, or `full` to prepare all examples. Preparing the full environment requires Python 3.13 or later. See [Shared quality checks](tools/QUALITY.md) for internal links, tables, and Mermaid diagrams. [GitHub Actions](tools/CI.md) covers per-change smoke tests and nightly runs of all examples and formal checks.

<a id="最初のシミュレーション"></a>

### Run your first simulation

Use a POSIX environment (macOS or Linux), Python 3.12 or later, and Icarus Verilog (`iverilog` and `vvp`). The tested Icarus versions are in the 14 series. See [Execution environment](tools/ENVIRONMENT.md). In version 12.0, a check failed incorrectly when a concatenation was passed to `$isunknown`. The testbenches avoid this construct, but all examples have not been validated with 12.0. Start with the synchronous FIFO to practice comparing expected results and applying random inputs.

```sh
python3 examples/local-fifo/run.py
```

By default the smoke profile runs **one configuration with depth 3 and data width 8**. It runs boundary and random tests, checks that three deliberate implementation faults are detected, and evaluates all required goals. An excerpt from a successful run follows.

```text
PASS     d3-w8-boundaries: 85 checked cycles
DETECTED d3-w8-detect-mutation1: expected mutation detected by FIFO_DATA_ORDER
Coverage: 22/22 required goals
Regression: PASS
```

`DETECTED` means the intended checker detected a deliberately introduced implementation fault. The runner evaluates this outcome separately from failures in the baseline design. `22/22` counts the required goals reached in this configuration. It does not measure all possible FIFO inputs or operation sequences.

To select a configuration explicitly and run longer randomized tests, use the following command.

```sh
python3 examples/local-fifo/run.py --depth 3 --width 8 --profile nightly --seed 73
```

| Profile | Stimulus for the baseline design | Checks common to both profiles |
| --- | --- | --- |
| smoke | Boundary tests and one seed with 200 random cycles | Comparison with expected results, detection of three mutants, and required goals for the selected configuration |
| nightly | Boundary tests and three seeds with 2,000 random cycles each | Longer operation sequences with the same pass criteria |

The `nightly` profile selects the workload. Separate [CI configuration](tools/CI.md) schedules all examples to run at 03:23 Japan Standard Time. To reproduce a run, save the seed together with the actual input sequence, source revision, and tool versions.

You can also run [AHB-Lite](examples/local-ahb/README.md) and [AXI4-Lite](examples/local-axi/README.md) in the same environment. See [Shared Icarus instructions](examples/local-common/README.md) for options, coverage and JUnit formats, and run evidence.

See also the [kirimasim run records and instructions](docs/case-study-kirimasim/README.md). On 2026-11-03, after two testbench fixes, smoke tests for 80 Icarus examples across 107 configurations passed on both kirimasim and Icarus. Eight nightly configurations covering the FIFO, AXI4, and width converter were also checked. The same guide lists the tools, full target set, failures before the fixes, additional SVA and UVM checks, and unverified areas. GitHub Actions runs the same smoke tests daily against [Latest kirimasim](tools/CI.md#latest-kirimasim). See the table of [Results by version, environment, and example](docs/case-study-kirimasim/results.md).

### Measure assertion and coverage results

These examples require Verilator 5.052, a C++20 compiler, and make. Code coverage also uses `verilator_coverage` from the same distribution.

| Runnable example | Command and checks |
| --- | --- |
| [Automated checks with SVA](examples/local-sva/README.md) | `python3 examples/local-sva/run.py` checks correct behavior, mutant detection, antecedent and completion coverage, and rejection of disabled checks |
| [Native functional coverage](examples/local-functional-coverage/README.md) | `python3 examples/local-functional-coverage/run.py` measures DRAM, SHA-256, and switch coverpoints, crosses, and per-bin hit counts |
| [Investigating code coverage gaps](examples/local-code-coverage/README.md) | `python3 examples/local-code-coverage/run.py` runs additional tests, merges coverage databases, annotates source, and detects missing measurements and functional faults |

Add `--profile nightly` to expand the tests for each example. Functional and code coverage have different targets and denominators. Check observed behavior against expected results as well.

Many Icarus examples compare the testbench's `COVER` log against the requirements catalog. The functional coverage example uses `covergroup`, `coverpoint`, and `cross`. The SVA example uses `cover property`. Both also check native `coverage.dat` output. Check how coverage is measured and which items are required. Keep percentages with different denominators separate.

### Read the results and inspect the evidence

The runner checks comparison results, completion of planned cases, and coverage of required goals. It records passing baseline cases separately from diagnostic cases with deliberate implementation faults or missing measurements. An unrelated crash or timeout does not count as a detected fault.

By default, the FIFO example saves its results under `artifacts/fifo-local-timestamp/`. The main files are listed below. Other examples save similar information. Each README gives the exact file names and layout.

| Evidence | What to inspect |
| --- | --- |
| `summary.json` | Overall status, planned and completed case counts, baseline results, and mutant detection |
| `coverage.json` | Required, reached, and unmet goals for each configuration, with the cases that observed them |
| `manifest.json` | Information needed to reproduce the run, including source hashes, configuration, seeds, and input sequences |
| `junit.xml` | Import results for individual cases into a compatible reporting tool or CI system |
| Per-case logs, input sequences, and VCD waveforms | Trace the input, observed values, and timestamps associated with the failure label |

On failure, check the overall completion status and failure label, then inspect the case log, waveform, and any unmet goals. Review the specification and the basis for the expected result. After the fix, rerun the reproducer and related configurations. Turn known faults into directed tests or assertions so they remain detectable after changes.

When using `--out` to set an output location, choose a new directory. Existing run evidence is preserved. See the [FIFO example](examples/local-fifo/README.md) and the [Shared Icarus instructions](examples/local-common/README.md) for pass criteria and output formats.

### Examples that need additional tools

| Target | Setup and shared procedures |
| --- | --- |
| Formal verification | [Pinned Yosys, SBY, and Z3 environment](examples/local-formal-common/README.md) |
| UVM, RAL, and constrained randomization | [UVM setup](examples/local-uvm/README.md) / [UVM randomization setup](examples/local-uvm-random/README.md) |
| C++ reference models and SPICE co-simulation | [FIR and C++ model](examples/local-cpp-reference/README.md) / [Installing ngspice](tools/ENVIRONMENT.md#ngspice-and-the-spice-co-simulation-example) / [SPICE and RTL](examples/local-spice-cosim/README.md) / [Shared C++ and SPICE co-simulation utilities](examples/local-native-common/README.md) |
| VCI and SoCLib CABA/SystemC | [Building the pinned SystemC version](tools/ENVIRONMENT.md#systemc-and-soclib-example) / [SoCLib example](examples/local-vci-soclib/README.md) |
| SystemRDL, cocotb, and C integration | [Generation from a specification](examples/local-register-spec/README.md) / [cocotb](examples/local-cocotb/README.md) / [Shared host integration utilities](examples/local-host-common/README.md) |
| Evidence management for search, reduction, and UVM | [Shared utilities for fixed plans and run records](examples/local-exploration-common/README.md) |

Each example's README lists additional tools, versions, and setup steps.

<a id="まとめて実行する手順"></a>

### Run examples together

A parent runner can launch related examples together. The aggregate runners include individual examples. Count each result only once when totaling examples or JUnit cases. See each linked guide for required tools, execution stages (`--stage`), and timeout options.

Use [`tools/run_regression.py`](tools/REGRESSION.md) as the common entry point for all examples. It selects smoke, nightly, or formal runs, checks dependencies, handles the configuration matrix, parallelism and timeouts, and checks the results against the sources at the end. Preview the plan with `python3 tools/run_regression.py --list`.

| Aggregate runner | Included examples |
| --- | --- |
| [Seven system verification examples](examples/local-system-regression/README.md) | DMA, multiple masters, asynchronous APB, recovery, low power, AXI4 formal verification, and FIFO equivalence |
| [Seven software, differential, and deadline verification examples](examples/local-advanced-regression/README.md) | AXI4-Stream, a C driver, memory contention, DSP, cocotb, differential verification, and completion deadlines |
| [Seven analysis, closure, integration, and UVM examples](examples/local-workflow-regression/README.md) | Width conversion, access protection, ECC memory, clocks and resets, operation sequence reduction, stimulus tuning, and UVM |
| [Seven UVM randomization, specification generation, and counterexample replay examples](examples/local-soc-regression/README.md) | UVM randomization, SystemRDL, counterexample replay, priority IRQs, ring DMA, credit-based communication, and caches |
| [Seven RAL integration, ordering, DMA, and related examples](examples/local-extension-regression/README.md) | Generated RAL, AXI response ordering, DMA ownership, stream DMA, CRC, counters, and MBIST |
| [12 examples covering interrupts, memory ordering, communications, and related topics](examples/local-domain-expansion/README.md) | PLIC, pipelined multiplier, store-buffering litmus test, IOMMU, flash, RTC, clock switching, CAN FD, USB, NoC, JTAG–APB, and semaphore. Checks mutation detection and coverage across 24 configurations |
| [Six security, performance, CDC, and related examples](examples/local-gap-regression/README.md) | Security, performance monitors, CDC handshakes, JTAG, address maps, and lockstep |
| [Six AI accelerator examples](examples/local-ai-regression/README.md) | Systolic arrays, requantization, activation functions, line buffers, Top-K, and FP16/MXFP8/MXFP4 |

The [Shared utilities and aggregate runners in the examples index](examples/README.md#shared-utilities-and-aggregate-runners) section lists directories for the shared utilities and aggregate runners.

## About this repository

### Configuration

```text
docs/method/                    Verification methodology guides
docs/glossary.md and docs/faq.md    Terminology, methods, and interpreting results
docs/templates/                 Records of plans, migrations, results, and sign-off
docs/case-study-ieee1800/        Case study and index for the application to IEEE 1800-2023
examples/README.md              Index of verification examples by circuit and method
examples/                       RTL, verification environments, shared utilities, and aggregate runners
tools/                          Verification plan matching, regression runners, and case study reference tools
PROVENANCE.md                   Original sources, scope of changes, and run records
```

<a id="手法ケーススタディ参照ツール"></a>
<a id="技術ノート検証に使う言語を検証の題材に"></a>

### Case studies and provenance

The case study uses the SystemVerilog language standard as a specification to document requirements extraction, matching requirements to existing tests, independent verification, and evidence management. The [Case study index](docs/case-study-ieee1800/README.md) explains import and synchronization criteria, figures at the time of review, the suggested reading order, and technical notes.

The [Reference tools from the case study](tools/README.md#case-study-reference-tools) assume the kirimasim-tests layout and require that project to run. The newer [Plan matching and regression tools](tools/README.md) can run independently. [PROVENANCE.md](PROVENANCE.md) records their origins and the scope of verification.

<a id="初期の11例の構成"></a>

The [Appendix to the examples index](examples/README.md#configurations-of-the-first-11-examples) preserves the configurations and counts for the first 11 examples with custom runners. Their results are counted separately from the shared runner and parent aggregate verdicts.

<a id="今後の計画"></a>

### Planned work

1. **Revising the methods**. Incorporate lessons from the case study into the verification guides.
2. **Generalizing the tools**. Starting from [Matching verification items with run results](docs/method/verification-plan-automation.md), make requirements extraction, proposed matches, approval, and integration independent of the standard's section structure and the kirimasim-tests directory layout. The existing matching kit and the newer results-checking tool have different inputs and roles.
3. **Trials on development projects**. Apply the workflow to a small IP block with a register block and one bus interface. Assess missed requirements, acceptance of proposed requirement-to-test matches, defects found, specification issues, fault injection detection rate, and engineering effort.
4. **Applying templates to development projects**. Adapt the verification scope, sign-off, [Issue report](docs/templates/verification-issue.md), and [AI requests and decisions](docs/templates/ai-verification-request.md) templates to the actual owners, configurations, and evidence. The guide's example registers and record templates are proposed workflows. The current matching kit requires its own input format.
5. **Running UVM examples with kirimasim**. The current [kirimasim runs](docs/case-study-kirimasim/results.md) cover examples that do not require UVM. The current selection covers 140 examples across 167 configurations. Run `python3 tools/run_kirimasim_examples.py --list` to see the list. The historical run measured 80 examples across 107 configurations. The daily runs check examples added since then. `python3 tools/run_kirimasim_examples.py --suite uvm` runs the UVM examples; [the documented workflow](docs/case-study-kirimasim/README.md#when-kirimasim-supports-uvm) gives the steps. With the pinned UVM version, all 12 UVM examples [passed](docs/case-study-kirimasim/results.md#uvm-examples): on 2026-12-27 with kirimasim commit `f00035ac2970` on Linux, and on 2027-01-01 with the release 0.7.5 on macOS. The release 0.7.4 passes nine of them, because it does not write the names of covergroup bins that the other three read ([#205](https://github.com/kurochan001/kirimasim/issues/205)). The daily run on Linux reports these examples without using them for its verdict. [Issue 5](https://github.com/kurochan001/lsi-verification-handbook/issues/5) has the history. Check the summary of the [daily run](tools/CI.md#latest-kirimasim) for current results.
6. **Memory controllers and memory subsystems**. [DRAM verification](docs/method/dram-verification.md) covers a controller at the level of its commands, with [an example that has bank groups and overlapping bursts](examples/local-dram-burst/README.md). The PHY boundary, the arbitration of several ports, and a UVM environment with an exchangeable verification IP have no example yet (issues [2](https://github.com/kurochan001/lsi-verification-handbook/issues/2), [3](https://github.com/kurochan001/lsi-verification-handbook/issues/3) and [4](https://github.com/kurochan001/lsi-verification-handbook/issues/4)). [Issue 6](https://github.com/kurochan001/lsi-verification-handbook/issues/6) lists what the guides still mark as not started.

<a id="注意"></a>

### Notes

Each teaching example has a defined scope. For example, the AXI exercises address a subset of the protocol. Logical CDC models do not establish physical metastability behavior, and STA using an illustrative Liberty file cannot establish timing on real silicon. For a product, review the actual specification and configuration and identify the additional analyses and tests needed for sign-off.

- The RTL prioritizes compatibility across Icarus, Verilator, and Yosys. Most RTL uses `reg` and `always @(posedge ...)`. A few files use `always_ff`. The RTL has no delays. Every testbench declares `` `timescale``, while only 27 of 254 RTL files do so. The examples omit `` `default_nettype none``. Verilator lint checks for implicit nets. Production designs should follow their own coding standards.
- The repository excludes the text of standards and external specifications. Restate requirements in your own words and cite the source revision, section, and paragraph.
- For confidential specifications, first establish the permitted AI environment and scope of use.
- AI review still requires a human approver. Record the responsible reviewer and method in the register and report.

## The kirimasim series

This repository is part of the kirimasim series. [kirimasim's README](https://github.com/kurochan001/kirimasim#related-repositories) shows how the repositories relate, and [Revisions run together](https://github.com/kurochan001/kirimasim/blob/main/docs/COMPATIBILITY.md) lists the revisions that have been run with each other. The [security policy](SECURITY.md) says how to report a vulnerability, and the [handoff of 2026-12-07](docs/notes/claude-code-handoff-2026-12-07.md) lists what the review of the series left here.

| Repository | What it is |
| --- | --- |
| [kirimasim](https://github.com/kurochan001/kirimasim) | The SystemVerilog simulator |
| [kirimasim-tests](https://github.com/kurochan001/kirimasim-tests) | Conformance tests of IEEE 1800-2023 for simulators |
| [kirimasim-uvm-tests](https://github.com/kurochan001/kirimasim-uvm-tests) | Conformance tests of IEEE 1800.2-2020 (UVM) for simulators |
| [kirimasim-regress](https://github.com/kurochan001/kirimasim-regress) | Regression testing from a verification plan, with Excel reports |
| [kirimasim-bench](https://github.com/kurochan001/kirimasim-bench) | Speed comparisons of SystemVerilog simulators by one written method |
| [kirimaspice](https://github.com/kurochan001/kirimaspice) | The sister project: a SPICE circuit simulator |
| [kirimasim-ams](https://github.com/kurochan001/kirimasim-ams) | The VPI bridge for mixed-signal simulation with kirimaspice |
| [kirimasim-fmi](https://github.com/kurochan001/kirimasim-fmi) | An FMI 3 co-simulation master |
| [lsi-verification-handbook](https://github.com/kurochan001/lsi-verification-handbook) | A handbook of LSI verification whose runnable examples also check kirimasim (this repository) |
| [kurochan001/slang](https://github.com/kurochan001/slang) | The fork of slang that kirimasim builds its front end from |

## License

Original documentation and code in this repository, and documents and tools copied and adapted from kirimasim-tests, are licensed under the Apache License 2.0 with LLVM Exceptions (`Apache-2.0 WITH LLVM-exception`). See [LICENSE](LICENSE). See [PROVENANCE.md](PROVENANCE.md) for the original sources and revision history. The [Files imported for the MXFP4 example](examples/local-mxfp4/upstream/) came from a private repository by the same author and use the same license.

The [Included SoCLib source files](examples/local-vci-soclib/upstream/) are licensed under LGPL-2.1-only and retain their original copyright notices and license text. See the [Import record](PROVENANCE.md#vci-soclib-20261102) for details.

The original code and changes in the [ngspice initialization compatibility patch](tools/patches/README.md) are covered by the Modified BSD license (BSD-3-Clause). The copyright notices and terms are retained. ngspice itself is built externally. See `COPYING` in the downloaded source for the terms covering its individual components.

IEEE standards and other external documents and software are subject to their respective rights holders' terms. This repository's license does not grant permission to reproduce or redistribute those works.
