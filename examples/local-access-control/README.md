# APB access protection and configuration locks

[日本語](README.ja.md)

Using a new educational APB register, verify in pairs the success of permitted operations and the error and side-effect-free nature of rejected operations. The example uses the APB4 protection signal PPROT. Transfers cover the full 32-bit word and omit PSTRB.

## Access judgment and state update

Only operations that pass the PPROT permission judgment and setting lock update the protected register.

```mermaid
flowchart TD
  accTitle: Access judgment and state update
  accDescr: Only operations that pass the PPROT permission judgment and setting lock update the protected register.
  A["APB request: address, PPROT, read/write"] --> B{"Is access permitted?"}
  B -- "No" --> E["Error response and side-effect-free write"]
  B -- "Yes" --> C{"Is it a configuration write and locked?"}
  C -- "Yes" --> E
  C -- "No" --> D["Normal response and target operation execution"]
```

Public data is accessible with all attributes. The operation conditions for the protected target and the lock itself follow the addresses and policies below.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Rejection by attribute | Reads are zero, writes are side-effect-free | Response and all states |
| Configuration write after lock | Rejection even with permitted attributes | Locks and configuration values |
| After reset | Unlockable and reconfigurable | Read and write after resumption |

## Addresses and protection policy

`0x00` is public data, `0x10` is protected configuration, and `0x14` is a 1-bit configuration lock. All values become 0 upon reset. Undefined addresses are errors.

Following [PPROT of the Arm APB specification](https://documentation-service.arm.com/static/60d5b617677cf7536a55c273), PPROT[0] indicates privilege, PPROT[1] non-secure access, and PPROT[2] instruction access. Only privileged, secure data accesses may configure or lock the registers. Public data can be read and written with all attributes. Attribute values are assumed to be passed from a trusted upper layer; this is not an example implementing an authentication mechanism for the requestor.

Writing 1 to the lock rejects configuration writes until the next reset. Writing 0 does not release the lock, and permitted reads of the configuration can continue. Rejected reads return 0, and rejected writes maintain all states. Cross-check error determination, read masks, and state updates.

The public example used as a reference for configuration locking is [OpenTitan REGWEN](https://opentitan.org/book/util/reggen/). The example defines its own addresses, PPROT combinations, and error-response policy for teaching. It does not reproduce OpenTitan RTL.

## Tests and how to run them

It includes 8 PPROT variations, permitted and denied read/write operations, undefined addresses (including `0x30`, `0x80`, and `0x94` where only the lower 5 bits match existing registers), attempts to lock and unlock settings, and reset and reconfiguration after locking. Both APB configurations, with zero and two wait states respectively, require all 14 coverage goals. States are compared not only before and after transfers but also in each cycle, detecting premature updates during SETUP or wait states.

Credit `reset/reconfigure` only for a configuration write after a reset that followed setting the lock to 1. A power-on reset does not count. The four types of mutations are bypassing permission checks, ignoring locks, updating state on denied writes, and leaking information from prohibited reads. Coverage for normal execution and mutation detection is separated.

```sh
python3 examples/local-access-control/run.py --out artifacts/access-control
python3 examples/local-access-control/run.py --profile nightly
python3 -m unittest discover -s examples/local-access-control/tests -v
```

Use [Shared procedure](../local-common/README.md). Add directed scenarios to 40 random operations for smoke and 300 random operations for each of three seeds in nightly. The total JUnit count for the two configurations is 14/18. Physical side-channel resistance, resistance to fault attacks on a real device, and system-wide information noninterference are outside the scope of this verification.
