# Writing an LSI specification that can be verified

[日本語](lsi-specification-writing.ja.md)

Write an LSI specification so designers, verification engineers, embedded software developers, and integrators derive the same expected result from the same conditions. Along with feature names and normal behavior, document design intent, input acceptance, boundaries, simultaneous operations, errors, initialization and recovery, and observation points.

When preparing a specification, use this guide and [Fill-in template](../templates/lsi-specification.md). Once the specification is available, see [Worked example of deriving verification items from a specification](spec-to-test-items-walkthrough.md) and [Verification procedure](spec-to-verification-method.md) to derive verification items. This repository proposes an outline and recording method. Organizations and products can use a format suited to their needs.

## 1. Identify the readers and scope of the specification

First distinguish the roles of the product specification, external IP specification, implementation design document, and verification plan.

| Document or information | What it defines | What a verifier needs |
| --- | --- | --- |
| Product or system specification | Intended use, external requirements, functions, performance, and operating environment | Requirements allocated to the IP and conditions to verify at the higher level |
| External IP specification | Interfaces, observable behavior, configurations, and constraints | A contract from which to derive stimulus and expected results |
| Implementation design document | Pipeline, internal state, shared resources, implementation choices, and rationale | Traceability to external requirements and invariants to check internally |
| Verification plan | Which requirements to verify with each method, configuration, and condition | Links among requirements, checkers, coverage targets, evidence, and owners |

Even when these share a file, mark the role of each statement. Specify external latency or capacity when it is a requirement. An internal register name or state encoding does not become part of the external contract simply because the current RTL uses it. When a particular implementation is required, such as a safety mechanism, CDC architecture, or cell type, state why, where the constraint applies, and who verifies it.

<a id="2-設計意図規定前提を分けて書く"></a>

## 2. Distinguish design intent, requirements, and assumptions

### 2.1 Use design intent to explain what matters in verification

Document the problem to solve, intended use cases, property to protect, alternatives, and tradeoffs. This helps the verifier identify boundaries, conflicts, and misuse cases where the design choice matters, as well as normal behavior.

For example, explain that set takes priority over a simultaneous clear so software cannot erase a new notification when it clears an old one. A verifier can then target simultaneous acceptance, offsets of one cycle before and after, masking, and conflicts with reset. A one-bit pending state cannot retain the number of events that occurred. If every event must be counted, specify that requirement separately and evaluate an implementation that can meet it.

A design intent record should include at least the following information.

- Intent ID, applicable feature and configuration, background, and the problem the user faces.
- Property to protect and the requirement IDs that define it.
- Decision, alternatives considered, and tradeoffs in capacity, area, delay, power, or other constraints.
- Assumptions required, limits of the guarantee, decision owner, rationale, and revision.

### 2.2 Keep design intent from becoming a hidden requirement

| Statement type | What to document | Treatment |
| --- | --- | --- |
| Normative behavior and requirements | Behavior, values, timing, and constraints the implementation must satisfy | Assign a requirement ID and revision and state a testable acceptance criterion |
| Design intent and rationale | Why the requirement is needed and why the choice was made | Link to the relevant requirements. Explanatory text alone cannot add an acceptance criterion |
| Environmental assumptions | Inputs, sequences, frequencies, and other conditions the environment must provide | Identify who supplies each condition, who checks it, and how violations are handled |
| Informative examples and recommendations | Waveforms or typical uses that aid understanding | Mark normative and informative material and define behavior beyond the examples in the main text |
| Open questions | Undecided values, priorities, or configurations | Give each an issue ID, impact, owner, and deadline. Approval requires a decision, not a guess |

Expressions such as “fast,” “appropriately,” or “usually” cannot serve as acceptance criteria on their own. Translate them into the necessary bounds, conditions, and exceptions. If the intent conflicts with a requirement, figure, or table, resolve the conflict as a specification question before deciding how to check it.

[Appendix C of NASA's requirements writing guidance](https://www.nasa.gov/reference/system-engineering-handbook-appendix/) discusses clarity, verifiability, and documenting rationale and assumptions. The LSI outline and circuit examples below were developed for this repository.

<a id="3-検証項目へ展開しやすい章立て"></a>

## 3. Organize the specification to support verification

Build the table of contents around user operations, externally observable features, and their contracts. An RTL module list alone gives readers little guidance. Use internal block diagrams to show how features map to implementation. [Fill-in template](../templates/lsi-specification.md) uses the following structure.

| Chapter | What it covers | Starting point for verification items |
| --- | --- | --- |
| S00 Document control and reader guidance | Document ID and revision, terminology, normative and informative content, referenced specifications, and precedence | Which revision and statements govern a verdict |
| S01 Purpose, design intent, and use scenarios | Background, system requirements, block diagram, rationale for choices, and guarantee limits | Required properties and conditions where each design decision matters |
| S02 Scope, configurations, and modes | Parameters, legal ranges, options, and exclusions | Plans for each configuration and prohibited configurations |
| S03 Interfaces and data formats | Pins, direction, width, domain, acceptance and completion, units, signedness, and byte order | Inputs, outputs, and observation times |
| S04 Functional requirements by feature | Normal behavior, boundaries, retention, conflicts, errors, initialization, and completion | Stimulus and expected results for each requirement ID |
| S05 Register and memory map | Addresses, access attributes, reset values, side effects, and reserved regions | CSR accesses, partial writes, and simultaneous updates |
| S06 State, timing, performance, and simultaneous operations | State transitions, priorities, latency, bandwidth, and arbitration | Temporal relationships, cross conditions, and progress |
| S07 Clocks, resets, and power | CDC/RDC, stopping and resuming, reset types, and what to retain or discard | Startup, interruption, recovery, and asynchronous boundaries |
| S08 Errors, protection, and test modes | Errors, fault responses, privileges, DFT, and debug | Rejection, notification, containment, and return to functional operation |
| S09 Arithmetic, numerical limits, and capacity boundaries | Precision, rounding, saturation, overflow, and maximum length | Boundary values and independent reference models |
| S10 Observation points and verification mapping | States, notifications, counters, and links between requirements and checks | Missing observations, check methods, and reachability |
| S11 Implementation, physical, and quality conditions | Target technology, clock and PVT conditions, power criteria, and owners | Verification scope beyond RTL |
| S12 Changes, open questions, and reviews | Requirement revisions, impacts, issues and resolutions, and approval status | Invalidating and rechecking stale expected results and evidence |

A small IP can combine sections. For any inapplicable section, record the reason so readers can distinguish an exclusion from an empty field. Use the same order for each function in S04 to make comparisons easier. Start with purpose and related intent, then applicable conditions, acceptance, normal operation, boundaries, conflicts, errors, reset and recovery, and finally results and observation points.

From each function, link to its priority table and the requirements for interacting functions so readers can find simultaneous behavior in context. For example, let readers find DMA configuration, start acceptance, boundary splitting, waiting for responses, abort, and completion notification separately.

## 4. Write a requirement in terms of conditions and results

Frame the requirement as a question. **For which design and configuration, from what prior state, is which operation accepted and when, and where and by what time must the resulting value, state, or response be observable** Separate claims that can pass or fail independently, and state all conditions they require.

| Information for each requirement | What to record |
| --- | --- |
| Identity and rationale | Stable requirement ID and revision, higher-level requirement, design intent, and source section, figure, or table |
| Applicability and assumptions | Configuration, mode, preconditions, what the environment must provide, and who checks it |
| Acceptance and behavior | Acceptance condition such as valid/ready, clock and edge, state update, and response |
| Values and timing | Width, units, signedness, allowed range, start and end points, and inclusive or exclusive bounds |
| Conflicts and exceptions | Priority for simultaneous operations and related requirements for errors, reset, retention, cancellation, and recovery |
| Observation and status | Observation points such as pins, CSRs, and transactions, the check method, and unresolved questions |

Use persistent, meaningful requirement IDs. Basing an ID solely on the section number breaks traceability when content moves. Assign source IDs to prose, figures, tables, and CSR definitions. Keep each rule in one authoritative place and reference it elsewhere. When splitting, merging, or retiring requirements, preserve the mapping and avoid reusing old IDs.

## 5. Clarify ambiguous statements

| Ambiguous wording | What to clarify |
| --- | --- |
| Complete promptly after receiving a request | Specify the acceptance edge, what counts as a response, minimum and maximum latency, and the numeric timing conditions during stalls or stops |
| Do not operate while busy | Identify who must respect the constraint, which operation is prohibited, and what happens if it arrives, such as rejection, retention, or an error |
| Can transfer up to the maximum length | Give the units, inclusive upper bound, behavior at zero, maximum, and maximum plus one, and what happens if address addition overflows |
| Clear the interrupt | Define the mechanism such as W1C, update time, priority when an event is accepted simultaneously, and when IRQ reflects the change |
| Initialize on reset | Define reset types, synchronous or asynchronous behavior, values, what is retained or discarded, in-flight work, and the first acceptance after release |
| State remains unchanged on error | Identify which states and memory regions are protected and whether responses or error counters still update |
| Return the lower data bits | Define signedness for the input and calculation, intermediate width, rounding, truncation, saturation, and output bit positions |
| Do not use reserved bits | Give the read value and write behavior, distinguish reserved addresses, and state forward-compatibility conditions |

Distinguish guarantees after violation of an environmental assumption from invalid requests that the design must detect and answer. An unspecified case does not make every output a verified result. Formal assumptions must not rule out all abnormal inputs that can actually occur. Pass the scope and rationale for each excluded condition to the integrator.

<a id="6-意図から検証項目へつながる記入例"></a>

## 6. Worked example linking intent to verification items

### 6.1 Background and scope

**Intent INT-IRQ-001 (informative rationale)**. Preserve a new notification if an event arrives when software clears a pending event. Masking suppresses only notification and preserves pending state.

The example is a one-bit interrupt core. Inputs `event` and `clear` are synchronous signals accepted on the rising edge of `clk`. `rst_n` is an active-low synchronous reset, and `irq_en` enables notification in the same clock domain. The observation points are PEND for pending state and IRQ for notification. The scope excludes generating CSR bus acceptance, capturing asynchronous pulses, counting events, X/Z behavior, and physical glitch guarantees.

`clear` represents a synchronous request generated by the higher level after successful completion of a W1C write. The higher-level specification must require that stalls and error responses generate no clear request. The example IDs in this section do not revise the existing requirements catalog.

### 6.2 Required behavior

| Requirement ID | Applicability and acceptance | Required result |
| --- | --- | --- |
| REQ-IRQ-RESET r1 | `rst_n=0` on the rising edge of `clk` | Set post-update PEND to 0 regardless of event, clear, and irq_en |
| REQ-IRQ-SET r1 | With `rst_n=1`, accept event=1 and clear=0. Applies to irq_en=0 and irq_en=1 | Set post-update PEND to 1 |
| REQ-IRQ-CLEAR r1 | With `rst_n=1`, accept event=0 and clear=1 | Set post-update PEND to 0 |
| REQ-IRQ-PRIORITY r1 | With `rst_n=1`, accept event=1 and clear=1 on the same rising edge | Set post-update PEND to 1. Set takes priority over clear |
| REQ-IRQ-HOLD r1 | With `rst_n=1`, accept event=0 and clear=0. Includes both values of irq_en and changes between them | Retain PEND |
| REQ-IRQ-OUTPUT r1 | During the valid interval after combinational outputs settle | IRQ equals PEND AND irq_en |

These requirements give the following state-update priority, from highest to lowest. Reset, set, clear, then hold. Set priority is a requirement of this example. Other W1C circuits can specify different priorities. Multiple events while PEND=1 coalesce into one pending state.

### 6.3 Illustrate timing with figures and tables

The output values below are measured after the state update at each rising edge and after combinational outputs settle. The irq_en column also gives its value at the observation point. A synchronous reset clears PEND on a clock edge.

| Rising edge | rst_n | event | clear | irq_en | PEND after update | IRQ after update | Purpose |
| --- | --- | --- | --- | --- | --- | --- | --- |
| k0 | 0 | 1 | 1 | 1 | 0 | 0 | Reset priority |
| k1 | 1 | 1 | 0 | 0 | 1 | 0 | Retain while masked |
| k2 | 1 | 0 | 0 | 1 | 1 | 1 | Notify when enabled |
| k3 | 1 | 1 | 1 | 1 | 1 | 1 | Event and clear coincide |
| k4 | 1 | 0 | 1 | 1 | 0 | 0 | Accept clear only |
| k5 | 1 | 0 | 0 | 1 | 0 | 0 | Retain state |

The table illustrates one sequence and does not enumerate every combination. The simulator's NBA region and `#1` are means of observation in the verification environment. They do not specify physical output delay. See [Existing worked verification item example](spec-to-test-items-walkthrough.md#6-specify-expected-results-and-observation-timing) for the relation to SVA sampling.

### 6.4 Starting points for verification items

| Requirements and intent | Conditions to exercise | What to compare or observe |
| --- | --- | --- |
| PRIORITY and INT-IRQ-001 | For PEND=0/1 and irq_en=0/1, exercise simultaneous acceptance and offsets of one cycle in either direction | Simultaneous acceptance leaves PEND=1. For adjacent edges, apply the accepted operations in their edge order. Also compare intermediate results |
| SET, HOLD, and OUTPUT | Event while masked, unmasking, and masking again | Preservation of PEND while notification alone is suppressed and resumed |
| RESET and normal operation | Starting from PEND=1, apply reset together with an operation and accept another operation immediately after release | Reset has priority, no stale notification appears, and the first new operation is accepted |

Use design intent to broaden the conditions exercised, but trace expected results to stated requirements. If an outcome can only be inferred from intent, revise the specification before making it an acceptance criterion.

## 7. LSI details that are easy to overlook

- **Register**. Define addresses, bit positions and widths, access attributes such as RO/RW/W1C, values for each reset type, read side effects, byte strobes, conflicts with hardware updates, unimplemented addresses, reserved bits, and multiword coherence.
- **Bus and memory**. Specify request acceptance, response and ownership, stability during stalls, ordering and IDs, partial updates, boundary splits, which changes have committed on error, and visibility to caches and DMA.
- **Numerical and data formats**. Define signedness, endianness, fixed-point binary point position, intermediate width, rounding, saturation or wraparound, special values, and polynomial, initial value, and bit order for CRC and related functions.
- **State and performance**. Specify state-transition prerequisites, priority of simultaneous events, the clock and endpoints used to measure latency, load and ready conditions, and progress assumptions needed for unbounded completion.
- **Clocks, resets, and power**. Specify synchronization relationships, CDC/RDC, release order, requests while stopped, partial resets, retention or cancellation of in-flight work, and initialization after power returns. See [Verifying asynchronous crossings](asynchronous-verification.md).
- **Protection and DFT**. Define privileges and lifecycle states, error responses and recovery, entry into test mode, effects on functions, state destroyed, exit, and return to operation. See [DFT verification workflow](dft-verification.md).
- **Implementation and physical conditions**. Give the ASIC or FPGA target, synthesizable RTL restrictions, cells and memories, criteria for frequency, PVT, power, and other factors, and the stage and owner for each check. See [Synthesizable RTL guidelines](synthesizable-rtl-guidelines.md) and [Product development checks](spec-to-verification-method.md#14-additional-checks-for-semiconductor-product-development) for the respective details.

Link each topic from the relevant functional section and describe its requirements beyond listing its name. Even for a simple numeric quantity, give enough information to select minimum, maximum, just-outside, and state-dependent boundary cases.

## 8. Manage authoritative sources, figures, tables, and changes

Generate register tables, RTL, and software definitions from a machine-readable source such as SystemRDL or Hjson to reduce inconsistencies. RTL and checkers generated from the same source can agree even when the source itself is wrong. Retain the basis for the specified behavior, an independent review, and checks of the generator.

Give each figure or table an ID, a legend, the clock and observation time, valid conditions, and its status as normative or informative. One waveform example cannot implicitly define the behavior of conflicts or errors it does not show. Return discrepancies between prose, tables, and figures to the specification owner for resolution.

In the change history, record the requirement IDs, old and new meanings, rationale, applicable revision, affected configurations, and compatibility. Before changing RTL and aligning the specification to observed behavior, check the impact on reference models, SVA, coverage, generated CSRs, software, and existing evidence. Even when only design intent changes, review whether its linked requirements remain valid. See also [Specification change exercise](../../examples/local-spec-change/README.md).

## 9. Review whether verification items can be derived

1. Someone other than the designer can explain the main use scenarios and design intent.
2. Each function has an acceptance condition, expected result, observation point, timing, and applicable configuration.
3. Results are defined for normal behavior, boundaries, errors, simultaneous operations, reset, stopping, and recovery.
4. Readers can identify who satisfies and who checks each external assumption, and distinguish open questions from acceptance criteria.
5. A reviewer can draft several verification items for key requirements and write the expected results without consulting RTL. Return gaps to the specification owner.
6. Implementation constraints, physical evaluation, and software checks each have an owner and a document.
7. Readers can trace IDs, revisions, figures, tables, generator inputs, open issues, and change history.

Use reviewers' ability to arrive at the same expected result as a criterion for the review. Test counts and requirement counts alone do not establish that a specification is adequate. OpenTitan's [Development stages](https://opentitan.org/book/doc/project_governance/development_stages.html) and [Verification methodology](https://opentitan.org/book/doc/contributing/dv/methodology/index.html) show how a real project connects design specifications, verification plans, and reviews.
