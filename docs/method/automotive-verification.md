# Automotive verification

[日本語](automotive-verification.ja.md)

Define requirements, observation points, and pass criteria for vehicle communication, execution progress, and fault response. Proceed from [Communication protection unit test](../../examples/local-e2e-guard/README.md) to [Small ECU](../../examples/local-automotive-ecu/README.md) to connect the protection circuit, and verify that the unit detection reaches actual command suppression.

<a id="車載で信頼性が重視される理由"></a>

## Reasons for prioritizing reliability in in-vehicle systems

In-vehicle electronic circuits are required to have reliability that maintains functionality over specified usage conditions and periods. Depending on the mounting location, they are subject to high and low temperatures, repeated temperature changes, vibration, humidity, and power supply fluctuations, requiring consideration of long-term usage including driving, parking, and startup. Additionally, functional stoppages due to faults can cause inconvenience to users and repair burdens, and in safety-related functions such as braking and steering, they may lead to danger.

Determine the required level based on functionality, mounting location, usage conditions, and the impact of faults. For example, a stale or incorrect value has different consequences on an instrument display and in a control command. Assign lifetime, environment, and safety requirements to each IP in correspondence with its role within the system.

<a id="信頼性品質可用性機能安全を分ける"></a>

### Separate reliability, quality, availability, and functional safety.

The following are perspectives for creating a verification plan. Address both requirements: improving reliability to suppress fault occurrences, and functional safety to suppress hazards when faults occur.

| Aspect | Items to verify | Examples of verification |
| --- | --- | --- |
| Reliability | Whether the required functions can be maintained under specified conditions and duration | Usage time, temperature and voltage history, degradation, failure rate, and component and connection lifetimes |
| Quality and quality assurance | Whether the product conforms to requirements and whether such conformity is substantiated by activities such as development, manufacturing, and change management | Design reviews, verification, manufacturing variations, outgoing inspections, and traceability of processes, revisions, and changes |
| Availability | Whether functions can be utilized when needed | In addition to failure frequency, the time required for detection, recovery, repair, and maintenance |
| Functional safety | Whether hazards arising from malfunctions of safety-related electrical/electronic (E/E) systems can be mitigated as required | Fault detection, containment of the effects, shutdown or degraded operation within the deadline, and recovery conditions |

Refer to [Public overview of ISO 26262-5](https://www.iso.org/standard/68387.html) for the scope of functional safety and development activities. Selection of components with high reliability and verification of system fault responses map to their respective requirements and evidence. For designs that shut down on fault, in addition to determining whether the shutdown is safe, confirm required functional continuity and recovery time as well.

```mermaid
flowchart TD
  accTitle: Two perspectives: reliability and functional safety
  accDescr: Separate evaluations that suppress faults from those that mitigate hazards during faults based on application, environment, usage period, and fault impact, and map requirements to evidence.
  R["Application, mounting environment, usage period, and fault impact"] --> L["Reliability: Suppressing fault occurrence"]
  R --> S["Functional safety: Mitigating hazards during faults"]
  L --> P["Evaluation of design, components, processes, lifespan, and environment"]
  S --> F["Evaluate detection, containment, shutdown or degraded operation, and recovery"]
  P --> E["Evidence aligned with requirements and evaluation scope"]
  F --> E
```

<a id="rtl検証と実部品製品評価をつなぐ"></a>

### Connecting RTL verification with actual component and product evaluations

| Target | Main verification and evaluation | Relationship with this material |
| --- | --- | --- |
| RTL functionality | Conditions, order, boundaries, state transitions during errors, cancellation, deadlines, and outputs | Verify using independent models, assertions, coverage goals, and fault injection |
| Implementation operating conditions | Timing according to process, voltage, and temperature (PVT), power supply and reset, CDC/RDC, etc. | Combine implementation, constraint, and cell analysis and evaluation with RTL logic verification |
| IC component qualification | Stress testing based on failure mechanisms, electrical and functional characteristics before and after testing | Evaluation of actual components based on AEC-Q100, etc. Use evidence different from that of RTL tests |
| Deployment environment, such as an ECU | Resistance to electrical, mechanical, and climatic loads depending on the mounting location | Environmental evaluation based on ISO 16750 series, etc. Targets include boards, housings, and connections |
| Reliability during the service period | Usage conditions and time allocation, degradation and failure modes, and the basis for failure rate and lifespan | Map component information, reliability tests, and analysis. Separate from the success rate of test cases |
| Safe behavior during failures | Deadlines from detection to output and system response, monitoring independence, fault causes, and recovery | In this example, confirm digital detection, cancellation, and output inhibition on the same clock |

For the role of AEC-Q100, refer to [Explanation of Renesas's qualification assessment](https://www.renesas.com/en/products/automotive-products/aec-q100); for the evaluation of the mounting environment, refer to [ISO 16750-1 Public Overview](https://www.iso.org/standard/77578.html). Since EMC is not included in the scope of ISO 16750-1, plan EMC as a separate evaluation. Specify the version of the adopted standard, target components, customer requirements, and mounting conditions, and separately verify the component qualification and the achievement of safety requirements for the ECU and vehicle.

In deployment to actual projects, record the following in the verification plan.

- **Usage conditions and duration**: Define the mission profile, including temperature and voltage, operating modes and time allocation, number of start/stop cycles, and expected usage duration.
- **Mapping of requirements and responsibilities**. Separate requirements for logic functions, implementation conditions, component qualification, manufacturing quality, environment and lifetime, and safety responses. Identify who evaluates each requirement and what evidence is needed.
- **Margin during normal operation**. Check boundary conditions, load, clock, reset and power states, and the required performance and timing.
- **Response during fault conditions**. Assign response deadlines that account for missed detections, false positives, faults in the monitor itself, common causes, shutdown, degraded operation, and recovery.
- **Basis for metrics**. Record the population and assumptions behind failure rate, lifetime, and diagnostic coverage. Report these separately from functional coverage and the detection rate for deliberately introduced faults.

Tests for watchdogs and end-to-end protection verify that they can detect and respond to specified anomalies. These are not tests to measure reductions in physical failure rates or resistance to temperature, vibration, and aging degradation. Passing every target and detecting all planned mutations in this example cannot establish a real component’s lifetime or field failure rate. Link these evaluations to [Product warranty activities](#5-link-to-product-warranty-activities).

## 1. Define the verification boundary

| Target | What to check | Where to start in this repository |
| --- | --- | --- |
| Data between ECUs | CRC, Data ID, number, duplication/missing, update deadline | [End-to-end communication guard](../../examples/local-e2e-guard/README.md) |
| Monitoring and output within the ECU | Windowed watchdog, command range, cancellation, fault hold, recovery | [Small ECU](../../examples/local-automotive-ecu/README.md) |
| Arithmetic and memory faults | Comparison, correction and detection, containment, resynchronization and scrubbing | [Lockstep](../../examples/local-lockstep-monitor/README.md), [ECC memory](../../examples/local-ecc-memory/README.md) |
| Sensors and actuators | Fetch, arithmetic deadline, PWM, abnormal stop and restart | [Motion I/O](../../examples/local-motion-io/README.md), [Closed-loop control](../../examples/local-motion-control/README.md) |
| Power supply and analog connections | Voltage response, conversion, time and initialization | [RC circuits and SPICE](../../examples/local-spice-cosim/README.md) |
| Data link layer of automotive buses | Frame format, stuffing, CRC/checksum, bit rate switching, header and response, bit errors | [CAN 2.0A](../../examples/local-can/README.md), [CAN FD transmission](../../examples/local-canfd/README.md), [LIN responder node](../../examples/local-lin/README.md) |

CAN/CAN FD, LIN, and automotive Ethernet differ in frame format, arbitration, timing, and error handling. The 48-bit protected frame in the training material handles the portion after the communication controller and does not verify compliance with these bus standards. Examples of the bus itself are not for verifying compliance with the standard.

| Example | Scope | Out-of-scope items |
| --- | --- | --- |
| [CAN 2.0A](../../examples/local-can/README.md) | 3-node frame arbitration, error handling, error counters, resynchronization | CAN FD, physical layer |
| [CAN FD](../../examples/local-canfd/README.md) | Bit sequence of a single transmitter. FD DLC, CRC17/CRC21, stuffing count, fixed stuffing, speed switching via BRS | Arbitration, ACK observation, retransmission, physical layer delay |
| [LIN](../../examples/local-lin/README.md) | Response node. Break detection, synchronization, parity of protection ID, classic/enhanced checksum, response space, release on bit error | Physical layer, baud rate correction, response time upper limit, schedule table, sleep and wake-up |

Existing [Ethernet example](../../examples/local-network-echo/README.md)s are also distinguished from automotive Ethernet and TSN implementations.

LIN is a scheme in which the commander sends a header and one node determined by the ID responds. In verification, require the boundary between the dominant length that must not be received as a header (data 0x00 is the longest at 9 bits) and the length that must be received (break), the type of checksum determined per ID (classic for diagnostic frames), and the node stopping due to an error when reading back the bits it sent from the bus. After an error, also verify that it can be re-received at the next break.

## 2. Shift communication protection determination to the decision

In [AUTOSAR E2E requirements](https://www.autosar.org/fileadmin/standards/R18-10_R4.4.0_R1.5.0/CP/AUTOSAR_SRS_E2E.pdf), the approach of combining sequence numbers, CRCs, identifiers, and receive timeouts is organized. This example uses a unique specification to learn verification perspectives and does not include AUTOSAR implementation code or the standard text.

| Verification items | Stimulus | Observations and pass conditions |
| --- | --- | --- |
| Data corruption | Inverting each bit of the protection scope | Discarding due to CRC check failure on the target, without updating the output or expected sequence number |
| Misdelivery | Different Data IDs and correct CRC | Reject the frame for the ID mismatch even when its CRC passes. |
| Duplicates and order | Same numbers, skipped numbers, and wraparound | Determine according to defined order rules. Do not automatically synchronize to incorrect numbers |
| Stop updates | Stop normal frames and continue only with invalid frames | Determine the deadline from when a valid command took effect. Additional arrivals do not extend it. |
| Wait for reception and output. | Lower ready and continue valid input. | Frame hold, output hold, no false acceptance, and completion only once after release. |
| Initialization | Reset/flush during incomplete state. | Confirm cancellation and history initialization, and match the restart number between the transmission and reception sides. |

Cross-check the CRC-8/SAE-J1850 parameters and known values with [CRC RevEng catalog](https://reveng.sourceforge.io/crc-catalogue/all.htm#crc.cat.crc-8-sae-j1850). Even if the CRC polynomial is the same, if the initial value, final XOR, Data ID insertion method, or counter range differ, it will not result in the same E2E profile. Verify that the profile, version, and transmit/receive settings match those adopted in the actual product.

CRC and sequence numbers cannot authenticate retransmissions that span sequence number rollovers or CRC recomputation by a malicious sender. Do not mark functional safety fault protection and security protection such as SecOC as complete within the same check item.

## 3. Define the boundaries of the window and deadline

Normal watchdogs monitor delays, while windowed watchdogs also check for service that is too early. See also [TI's explanation of windowed watchdogs](https://www.ti.com/document-viewer/lit/html/SSZTAF7/GUID-9341B028-6BC0-4376-BB5D-46222BF57B82). This example uses logic monitoring on the same clock and does not reproduce the electrical characteristics of external ICs or independent oscillators.

| Boundary | Pass criteria for small-scale ECUs |
| --- | --- |
| MIN−1 / MIN | The former is an early failure; the latter's service is normal. |
| MAX−1 / MAX | A service at exactly MAX is normal. If there is no request up to MAX, a failure occurs at that edge. |
| Just before or exactly at the command deadline. | Separate input acceptance from reflection, and allow normal reflection exactly at the deadline. |
| Service and invalid frames. | Even if CPU progress is indicated, the communication update deadline is not extended. |
| Simultaneous occurrence of failure and reflection. | Give faults priority and cancel pending commands |
| ack and new faults | Retain the cause and reset the IRQ Do not resume output with ack alone |

The Python model computes deadlines from the absolute time of the last service or command application, independently of the RTL's up- and down-counters. Place fixed boundary tests first, then add random tests

## 4. Trace from fault detection to output suppression

```mermaid
sequenceDiagram
  accTitle: When a fault occurs between inspection pass and instruction reflection
  accDescr: Even if a command has passed the guard and entered the queue, a fault on its commit edge takes priority and cancels the command.
  participant G as Communication protection
  participant Q as Outstanding transaction queue
  participant S as ECU monitoring
  participant O as Output
  G->>Q: Passed frame inspection
  S->>S: Detect external fault at the next edge
  S->>Q: Cancel incomplete commands
  S->>O: enable=0, command=0
  S->>S: Hold the cause and IRQ
```

Record the injection point, duration, detection label, reaction deadline, output, and release condition in the fault injection table. The training material executes five types of misimplementations for each example per configuration and requires detection by the specified checker. Do not adopt build failures, other exceptions, or mere halts as intended detections.

Confirm not only detection pass but also `checks_passed=applied+cancelled+reset_cancellations`. Test requests without recovery permission, requests with residual fault input, and simultaneous presentation of recovery and ARM, and verify that previous commands do not appear late after recovery.

<a id="5-製品の保証活動へつなぐ"></a>

## 5. Link to product warranty activities

Use [ISO 26262 overview](https://www.iso.org/publication/PUB200262.html) as an entry point to map vehicle-side hazard events and requirements, hardware and software responsibilities, adopted safety mechanisms, and analysis and verification evidence. HARA, ASIL, FMEDA, and FTTI are consolidated in [Glossary](../glossary.md#21-automotive-systems).

| Items to retain in the plan | Verification items to add from training materials to the product |
| --- | --- |
| Policy for shutdown or degraded operation | Determine from the vehicle's situation whether an output of 0 is safe and whether braking, holding, or continued operation is required |
| Time allocation | Accumulate from fault occurrence, detection, communication, output suppression, to the response of the drive circuit and machinery |
| Fault models | Include single and multiple, common cause, latent faults, clock and power, and the monitoring circuit itself |
| Analysis and measurement | Explicitly state assumptions about failure rates, target sets, and diagnostic mechanisms, and distinguish them from the achievement rate of functional goals |
| Configuration and version | Fix the E2E configuration, clock, monitoring window, control software, communication load, and environmental conditions |

The logic simulation and mutation detection in this example do not prove ASIL achievement, diagnostic coverage, or standard certification. When evolving to UVM, use [Reuse of the upper-level environment](uvm-practical-design.md) and [Item expansion from requirements](spec-to-test-items-walkthrough.md), combining communication, services, and faults as independent stimulus sequences. Before counting a large number of non-existent combinations, prioritize simultaneous faults and boundaries with [Selection of cross-conditions](cross-test-selection-walkthrough.md).
