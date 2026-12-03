# LSI and IP specification template

[日本語](lsi-specification.ja.md)

Copy this template when specifying an IP block. It accompanies the guide to [writing a specification that can be verified](../method/lsi-specification-writing.md). Sections may be combined when they do not apply. Record the reason. The blank fields represent outstanding decisions and carry no technical requirement, approval or verification result.

## S00 Document control and conventions

- Document ID, name, revision, revision date and status (draft, in review or approved)
- Product, IP, target design revision, author, specification owner and reviewers
- Parent requirements, reference standards and errata with their versions
- Conventions for requirements, design intent, informative examples, environmental assumptions and open decisions
- Correspondence among prose, figures, tables and machine-readable sources, and the procedure for resolving discrepancies
- Terms, abbreviations, units, signedness and numeric notation

## S01 Purpose, design intent and use cases

- Problem the IP solves, who uses it and under which conditions
- Parent requirements and their allocation to the IP, system connections and data flow
- Normal usage and scenarios involving shutdown, abnormal operation and recovery
- Block and sequence diagram IDs, marking each as normative or informative

| Intent ID | Background and property to preserve | Decision, alternatives and trade-offs | Assumptions and limits of the guarantee | Related requirement IDs, owner and revision |
| --- | --- | --- | --- | --- |
| INT-001 | To fill in | To fill in | Undecided | Not registered |

## S02 Scope, configurations and modes

| Configuration or mode ID | Parameters and legal ranges | Available features and constraints | Prohibited configurations and handling | Rationale for exclusion |
| --- | --- | --- | --- | --- |
| CFG-001 | Undecided | To fill in | Undecided | Pending assessment |

| Assumption ID | External condition and scope | Who satisfies it and who checks it | Specified behavior and guarantees on violation | Related requirements and issues |
| --- | --- | --- | --- | --- |
| ASM-001 | Undecided | Unassigned | Undecided | Not registered |

Distinguish violations of environmental assumptions from invalid requests the IP must detect or reject. Track exclusions separately from unresolved applicability.

## S03 Interfaces and data formats

| Signal or interface | Direction, width, signedness and units | Clock and reset domain | Validity, acceptance and completion | Value and stability when stalled or invalid | Requirement ID |
| --- | --- | --- | --- | --- | --- |
| To fill in | Undecided | Undecided | Undecided | Undecided | Not registered |

- Protocol, version and supported feature subset
- Byte and bit order, packet and beat boundaries, and address and length units
- Response ordering, ID matching and reuse, partial responses and cancellation
- Initialization, ownership and error-handling contracts with software and parent IP

## S04 Behavioral requirements by feature

Repeat this section for each feature. Separate independently verifiable requirements and give each one the conditions it needs.

### Feature to specify

- Purpose, related intent IDs, applicable configurations and modes
- Prior state, accepted event, clock and edge
- Normal and boundary behavior, holding and completion conditions, and results on error
- Conflicts with other features and their priority, with references for reset, interruption and recovery

| Requirement ID and revision | Target, applicability and assumptions | Acceptance condition and event | Observable result, value and time | Intent, parent requirement and figure or table ID | Status and issues |
| --- | --- | --- | --- | --- | --- |
| REQ-001 r1 | Undecided | Undecided | Undecided | Not registered | Draft |

## S05 Register and memory maps

- Machine-readable source, generator and versions, and the documentation, RTL and software definitions they produce
- Address units, access width, alignment and endianness
- Partial writes and byte strobes, consistency of multiword accesses and responses to unimplemented addresses

| Address and field | Width, position and access attributes | Value for each reset type | Read/write side effects and when they occur | Conflicts with hardware updates, busy or error conditions | Requirement ID |
| --- | --- | --- | --- | --- | --- |
| To fill in | Undecided | Undecided | Undecided | Undecided | Not registered |

Specify read values and write handling for reserved bits, and document reserved addresses separately. Derive the table from its authoritative source to avoid maintaining divergent copies. Review the rationale for the behavior itself.

## S06 States, timing, performance and simultaneous operations

- State diagram and transition table IDs, meaning and outputs of each state, and policy on invalid states
- Definitions of start, acceptance, completion and drain, clock units, load and ready conditions

| Prior state and simultaneous events | Priority, update order and returned value | State and memory that retain their values | Related requirement IDs and figures or tables |
| --- | --- | --- | --- |
| To fill in | Undecided | Undecided | Not registered |

| Metric | Start, end and unit | Minimum, maximum and tolerance | Load, stall, stop and fairness assumptions | Behavior on missed deadline and requirement ID |
| --- | --- | --- | --- | --- |
| To fill in | Undecided | Undecided | Undecided | Not registered |

## S07 Clocks, resets and power

- Clock sources, synchronization relationships, frequency ranges, generated clocks, switching, stopping and restarting
- CDC/RDC crossing inventory, transfer mechanisms, input hold conditions, minimum spacing and reconvergence conditions
- Power states, isolation and retention, external requests while stopped, wake-up and recovery

| Reset or power transition | Assertion, release and conditions | Initial and retained values | Discarded work, notifications and outstanding operations | Earliest acceptance and recovery conditions | Requirement ID |
| --- | --- | --- | --- | --- | --- |
| To fill in | Undecided | Undecided | Undecided | Undecided | Not registered |

## S08 Errors, protection and test modes

| Invalid operation, error or fault | Detection conditions and priority | Response, notification and log | Updates already committed and updates suppressed | Recovery, retry and reinitialization | Requirement ID |
| --- | --- | --- | --- | --- | --- |
| To fill in | Undecided | Undecided | Undecided | Undecided | Not registered |

- Privileges, lifecycle and debug states, and side effects of rejected operations
- DFT entry, functional shutdown and isolation, state destroyed by test, exit and return to functional operation

## S09 Arithmetic, numeric limits and capacity

- Widths, signedness, precision and binary point positions of inputs, outputs and intermediate calculations
- Rounding, truncation, saturation or wraparound, special values, overflow and underflow
- Minimum, maximum and just-outside values for capacity, length and address ranges, and overflow handling
- Known input/output examples, whether normative or informative, and an independent way to compute them

## S10 Observation points and verification mapping

| Requirement ID | Observation at a pin, CSR or transaction | Valid observation interval and checking method | Boundary, conflict and recovery cases | Verification plan, owner and open issues |
| --- | --- | --- | --- | --- |
| REQ-001 | Undecided | Undecided | To fill in | Not registered |

Use these fields to check that verification items can be derived. Record execution results separately and link the details to the [verification item worksheet](spec-to-test-items.md). When observing an internal signal, record why that signal represents the requirement for this design revision.

## S11 Implementation, physical and quality constraints

| Condition or constraint ID | Target technology, configuration and operating conditions | Values, units, tolerance and rationale | Checking method, stage and owner | Related requirements and result location |
| --- | --- | --- | --- | --- |
| CON-001 | Undecided | Undecided | Unassigned | Not registered |

- ASIC or FPGA, synthesis tool, language subset and restrictions on cells, memories and IP
- Frequency, PVT, power, area, DFT and reliability requirements within this specification's scope
- Analyses or physical measurements assigned outside RTL verification, with their documents and owners

## S12 Changes, open decisions and reviews

| Issue ID | Unresolved condition and affected requirements | Specification owner, person responsible for the answer and deadline | Resolution, rationale and applicable revision | Status |
| --- | --- | --- | --- | --- |
| ISSUE-001 | To fill in | Unassigned | Awaiting answer | Undecided |

| Revision and change ID | Old and new requirement IDs and reason | Impact on configurations, compatibility, RTL, models, verification and software | Recheck scope and owner | Review and approval status |
| --- | --- | --- | --- | --- |
| To fill in | To fill in | Pending assessment | Unassigned | Unapproved |

- Reviewers for design, verification, software, integration, physical implementation and other affected areas
- Features for which a verifier drafted checks without reading the RTL, and specification details added as a result
- Remaining decisions, work that may proceed to the next stage and the decision record

Put the requirements needed to make a decision in the normative text. Design intent can explain those requirements but cannot fill a missing one. Keep draft values and behavior out of pass criteria until they are resolved and approved.
