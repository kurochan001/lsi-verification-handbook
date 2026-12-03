# Security verification

[日本語](security-verification.ja.md)

Begin hardware security verification by identifying the assets to protect and the assumed attacker. Then address access control, lifecycle state, constant-time behavior, information flow, fault-injection countermeasures, randomness, key zeroization, and leakage through debug or scan. Start with [APB access protection](../../examples/local-access-control/README.md) and [Security lifecycle](../../examples/local-secure-lifecycle/README.md).

Functional verification mainly confirms what is allowed to be done. Security verification confirms that what is not allowed cannot be done through any path. This document and repository examples cover the scope of RTL digital behavior. Side channels from power consumption and electromagnetic radiation, fault injection into physical devices, and security certification evaluation are out of scope.

## Differences from functional verification

| Aspect | Functional verification | Security verification |
| --- | --- | --- |
| Input | Usage permitted by the specification | Usage prohibited by the specification, order not assumed, inputs not described in the specification |
| Pass criteria | Expected results are obtained | Prohibited results do not occur. Not only rejection responses, but also no side effects |
| Path | Designed path | All paths, including alias addresses, debugging, scan, error information, and during reset |
| Coverage | Functional combinations | All of the "reachable paths" for each asset. Broken if even one remains |
| Fault | Accidental fault | Faults intentionally induced (voltage and clock glitches, laser) |

## 1. Create the asset and threat model first.

Derive verification items from the asset table and the attacker table. Without these two, it is undetermined what must be rejected to pass.

| Items to decide | Example |
| --- | --- |
| Assets | Keys, internal random number states, lifecycle states, boot code, debug permissions, user data |
| Properties per asset | Confidentiality (cannot be read), integrity (cannot be rewritten), availability (cannot be made unavailable) |
| Attacker capabilities | Software only (non-privileged and privileged), connection to debug ports, physical proximity to the board, and fault injection |
| Trusted scope | ROM, always-on security circuits, and manufacturing write equipment |
| Out of scope | Examples: physical intrusion and power analysis Write the rationale and the link to other evaluations |

```mermaid
flowchart TD
  accTitle: Derive verification items from the asset and threat model
  accDescr: From the asset list and attacker capabilities, enumerate the reachable paths for each asset For each path, determine the conditions for allowing and rejecting, and make the absence of side effects during rejection a verification item Record the reason and the link to another evaluation for excluded threats.
  A["List of assets<br/>Keys, state, code, permissions"] --> P["Enumerate reachable paths for each asset"]
  T["Attacker capabilities<br/>Software, debugging, faults"] --> P
  P --> R["Conditions for allowing and denying per path"]
  R --> C["Inspection items<br/>Denial, no side effects, notification"]
  T --> X["Excluded threats<br/>Reason and link"]
```

## 2. Define the verification boundary

| Target | What to check | Where to start in this repository |
| --- | --- | --- |
| Bus access control | Allowance and denial by privilege and secure attributes, and configuration locking | [APB access protection](../../examples/local-access-control/README.md) |
| Memory protection | Regions, priorities, locks, and whether one region covers the entire access | [PMP checks](../../examples/local-riscv-pmp/README.md), [Privilege mode and PMP integration](../../examples/local-riscv-priv/README.md) |
| Lifecycle and debug allowance | State transitions, authentication, attempt limits, and erasure upon tampering | [Security lifecycle](../../examples/local-secure-lifecycle/README.md) |
| Processing time | Cycle count and public signals do not vary based on secret values | [Constant-time comparison](../../examples/local-constant-time/README.md) |
| Cryptographic operations | Matching with the public vector, padding, and block chaining | [SHA-256](../../examples/local-sha256/README.md) |
| Virtual memory permissions | U/S, SUM, MXR, and page faults | [Sv32 page-table walk](../../examples/local-sv32/README.md), [TLB](../../examples/local-tlb/README.md) |
| Detection through redundancy | Comparison of two channels, safe state | [Lockstep monitoring](../../examples/local-lockstep-monitor/README.md) |

## 3. Break down the requirements

| Requirement area | Example requirement | How to verify |
| --- | --- | --- |
| Access control | An access with unauthorized attributes must not return the protected asset on a read. Writes do not change the state | Tests that reject by changing one attribute at a time, and reading the state after rejection |
| Bypass path | Alias addresses, accesses with different widths, partial byte enables, and transfers that do not arrive from other buses | Scanning the entire address map, proving connectivity |
| Lock | After locking, settings cannot be changed until the next reset. The lock itself cannot be unlocked | Write access to all registers after lock, combined with partial reset |
| Lifecycle states | Transitions occur only in the specified direction. Cannot revert to the previous state. Invalid sign is subject to the most restricted handling | All states × all transition requests. Fault injection that flips the state sign by 1 bit |
| Debug permission | Before authentication, stop, read, and write are not possible. Count the number of failures and block them | Boundaries for all debug operations and attempt counts before and after authentication |
| Fixed time | Even if secret values are changed, the number of cycles to completion and the sequence of public signals remain the same | Formal proof of two executions arranged in sequence |
| Information flow | No flow from the key to scan outputs, debug reads, error information, or unused outputs | Proof that observation points match for two executions differing only in the key |
| Countermeasures against faults | Even if a single bit of state or control flips, the system does not transition to an authorized state but enters an error state | Inversion of all states × all bits (formal verification or full injection) |
| Random numbers | Health tests detect anomalies Stop output during anomalies | Threshold boundaries, biased sources, and stuck-source models |
| Key erasure | All copies are erased within the deadline determined by the erasure request | Value inspection including intermediate registers, pipelines, and buffers |
| Reset and power | No unprotected time exists during reset or wake-up from low power | Reset deassertion order and the first access immediately after deassertion |

Checking for rejection is insufficient by only observing responses (errors, read values of 0). The following four are provided together.

1. Permitted operations succeed (control).
2. Operations with one condition changed are rejected.
3. After rejection, the asset and its associated state remain unchanged.
4. Notifications (interrupts, error records) are as specified, and the asset value is not included in the notification.

## 4. Priority coverage crosses

| Cross | Errors the test detects |
| --- | --- |
| Privilege × Secure attribute × Read/write × Register type | A judgment that examines only one bit of the attribute |
| Lock state × Write destination × Reset type | Unlocking the lock during a partial reset |
| Lifecycle state × Debug operation × Authentication state | Debugging that is open only in a subset of states |
| Test mode (scan) × key registers | Shift-out of keys from the scan chain |
| Erasure request × each processing stage | Keys remaining in intermediate states |
| Error occurrence × content of error information | Data or a portion of keys from rejected accesses appearing in error information |
| Fault location × state × next transition | Enter an authorized state with a single-bit flip |

## 5. Derive expected results independently

- **From the permission table**: Write permissions and denials for attributes, states, and addresses in a different form (table) from the RTL conditional expressions, and scan all combinations.
- **Observe side effects with a shadow model**: Use a reference model that ignores denied operations, and compare with reads of all registers after the denial.
- **Comparison of two executions**: Align two executions that differ only in secret values, and prove that public observations match every cycle. It is not necessary to create expected values numerically; you can verify the property of "not depending" itself. [Example of fixed-time comparison](../../examples/local-constant-time/README.md) takes this form.
- **Public vectors**: Cryptographic operations are cross-checked against known vectors in the standard and alternative implementations using standard libraries.
- **Exhaustive fault coverage**: When state encoding is small, verify all-state × all-bit inversions using formal methods or exhaustive injection.

In two-execution comparisons, determine information that may be disclosed first. Since comparison results (match/mismatch) are disclosed, signals depending on them are not "leaks". Explicitly state permitted dependencies as assumptions, and verify that proofs are not vacuous due to overly strong assumptions by checking reachability.

## 6. Assess fault detection

| Mutation | Check that detects the fault |
| --- | --- |
| Drop the attribute judgment by 1 bit | Test rejection with one attribute changed |
| Allow writes even during rejection (only the response is an error) | Compare reads after rejection |
| Unlock the lock with a partial reset | Cross test lock and reset |
| Make the lifecycle reversible | Reject reverse transitions |
| Terminate comparison at the matching digit | Proof of cycle count match for two executions |
| Retain intermediate registers upon key erasure | Inspect all registers after erasure |
| Retain key registers in the chain in test mode | Proof of scan output match for two executions |

Always include mutations that would pass functional tests alone (e.g., responses are errors but writes are accepted). Detection of these confirms that side-effect inspection is functioning.

## 7. Related runnable examples

| Item | Runnable example | Scope |
| --- | --- | --- |
| Bus access control and locking | [APB access protection](../../examples/local-access-control/README.md) | PPROT permission and configuration locking Assumption that attributes come from a trusted upper layer |
| Lifecycle, debug authentication, and key erasure | [Security lifecycle](../../examples/local-secure-lifecycle/README.md) | Authority determination and state transitions Keys allow readout for verification |
| Fixed time | [Constant-time comparison](../../examples/local-constant-time/README.md) | Public port values and cycle counts Disclosure of comparison results is permitted |
| Hash operation | [SHA-256](../../examples/local-sha256/README.md) | Maximum of 2 blocks. Cross-checking with `hashlib`. Side channels are out of scope. |
| Memory protection | [PMP checks](../../examples/local-riscv-pmp/README.md), [Privilege mode and PMP integration](../../examples/local-riscv-priv/README.md) | Unit testing of the 4-entry decision circuit, and M/U mode and access faults when integrated into the core. |
| Virtual memory permissions | [Sv32 page-table walk](../../examples/local-sv32/README.md), [TLB](../../examples/local-tlb/README.md) | U/S, SUM, MXR, A/D |
| Address aliasing | [Address map](../../examples/local-address-map/README.md), [Proof of connectivity](../../examples/local-connectivity/README.md) | Decoding and wiring. Unorganized from the perspective of bypassing protection |
| Comparison of two systems | [Lockstep monitoring](../../examples/local-lockstep-monitor/README.md), [TMR](../../examples/local-tmr/README.md) | Model of transient faults |
| Debug entry point | [JTAG TAP](../../examples/local-jtag-tap/README.md), [Debug module](../../examples/local-riscv-debug/README.md) | TAP operation, and stop, resume, and register access via JTAG. Authentication is not implemented, and there is no integration with the lifecycle |

In open-source projects, [OpenTitan reference example](../../examples/reference-opentitan-dv/README.md) and [Caliptra reference example](../../examples/reference-caliptra/README.md) serve as the entry points for the security IP verification environment.

### Items without examples

| Item | Description | State |
| --- | --- | --- |
| Fault-tolerant state machines | Redundant encoding FSM and counter. Proof that transitioning to an error state occurs with all states × all 1-bit inversions. | [Runnable example available](../../examples/local-fsm-hardening/README.md). Only temporary inversion of held bits. |
| Information flow | Proof of two executions showing no flow from the key to scan outputs, debug reads, or error information. | [Runnable example available](../../examples/local-secret-flow/README.md). Only digital values of the port. |
| Fault injection campaign | Fault list, extraction of injection times, classification of results, and detection rate with explicit denominator. | [Runnable example available](../../examples/local-fault-campaign/README.md). Only FF inversion and stuck-at faults. Not an ISO 26262 metric. |
| Random number health test. | Continuous equivalence, adaptive ratio tests, startup tests, and output suppression during errors. | [Runnable example available](../../examples/local-trng-health/README.md). A two-level noise source only |
| Block cipher. | AES-128. Public vector, independence from processing cycle count, and erasure upon interruption. | [Runnable example available](../../examples/local-aes/README.md). Encryption only. Side channels are out of scope. |
| Secure boot | Verification of image hashes via ROM, and rejection of tampering and rollback | [Runnable example available](../../examples/local-secure-boot/README.md). Compare with the hash stored in OTP instead of checking a signature |
| Memory writable only once | Lock after write, majority voting, power loss during write | [Runnable example available](../../examples/local-otp-fuse/README.md). Write pulses are all-or-nothing |

## 8. Additional checks for a production implementation

| Additional checks | Description |
| --- | --- |
| Review of threat analysis | Are the chosen assets, attacker assumptions, and scope exclusions appropriate? Mapping table to verification items |
| List of countermeasures and their verification correspondence | Correlate fault-injection tests and results for each countermeasure (redundant encoding, duplication, integrity checks) |
| Information flow analysis | Analysis of paths from assets to observation points across the entire SoC (using dedicated tools or formal methods) |
| Side-channel evaluation | Measurement of power consumption, electromagnetic radiation, and time Evaluation of countermeasures such as masking |
| Fault injection evaluation | Voltage and clock glitches, lasers, etc., on actual devices |
| Cryptographic compliance | Verification using standard test vectors and necessary certification |
| Manufacturing and operation | Key writing, lifecycle progression, and handling of debugging during return analysis |
| Boundary with software | Hardware guarantees assumed by ROM and firmware, and vice versa |

## 9. Primary sources

- [CWE hardware design view (CWE-1194)](https://cwe.mitre.org/data/definitions/1194.html): Classification of hardware weaknesses. Can be used to identify aspects such as access control, debugging and testing, power/clock/reset, and key management.
- [OpenTitan secure hardware design guidelines](https://opentitan.org/book/doc/security/implementation_guidelines/hardware/index.html) discusses design techniques for redundant encoding, constant-time operation, and fault countermeasures.
- [OpenTitan's countermeasure verification framework](https://opentitan.org/book/doc/contributing/dv/sec_cm_dv_framework/index.html): Verification examples of injecting faults into common components and confirming alerts.
- [NIST SP 800-90B](https://csrc.nist.gov/pubs/sp/800/90/b/final): Random number generator health tests.
- [FIPS 180-4](https://csrc.nist.gov/pubs/fips/180-4/upd1/final) and [FIPS 197](https://csrc.nist.gov/pubs/fips/197/final): Definitions and examples of SHA-2 and AES.
- [The RISC-V Instruction Set Manual, Volume II](https://docs.riscv.org/reference/isa/): PMP and privilege modes.
- [Verification plan gap inspection Section 9](verification-gap-review.md#9-permissions-security-and-safety-mechanisms) describes how these checks fit this repository's verification plan.
