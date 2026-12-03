# Integrating asynchronous request and response paths with APB

[日本語](README.ja.md)

This material connects a request source and an APB target with different clocks using two asynchronous FIFOs. Based on [Existing asynchronous FIFO](../local-async-fifo/README.md), `packet_fifo.sv` is created with separate word widths and reset inputs for each domain. The original FIFO implementation and ports are not modified.

## Pass requests and responses through two FIFOs

Requests and responses are carried by separate asynchronous FIFOs, and both directions and the APB state are discarded on either reset.

```mermaid
flowchart LR
  accTitle: Pass requests and responses through two FIFOs
  accDescr: Requests and responses are carried by separate asynchronous FIFOs, and both directions and the APB state are discarded on either reset.
  S["Request source domain"] --> Q["Request FIFO"] --> T["APB-side domain"]
  T --> P["APB registers"]
  P --> R["Response FIFO"] --> S
  Z["Reset on one side or both sides"] -. "Discard both directions" .-> Q
  Z -. "Discard both directions" .-> R
```

The number of reset-deassertion synchronization stages and the number of FIFO pointer synchronization stages are separate settings.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Normal transfer | Maintain reception order and tag | APB request and upper-level response |
| Response wait | Hold the value until accepted | VALID, tag, error, data |
| One-sided reset | Synchronously deassert reset on both sides after discarding all outstanding data | Loss and recovery of the old tag |

## Contract

The request uses a ready/valid format with write, 8-bit address, 32-bit data, and 16-bit tag. The response returns error, 32-bit data, and the same tag, preserving request order. This is not an implementation that transfers AXI channels directly between clock domains. The APB side uses [Existing registers](../local-apb/README.md) and provides 0x00 CONFIG, 0x04 ID, and 0x08 PENDING. Fix the event input to 0.

Each of the depth-four request and response FIFOs synchronizes its Gray-coded pointers across clock domains. The request read and response read each hold one in-flight state, so the FIFO does not double-fetch registered read data. While holding the response at the upper level, processing can continue up to the remaining FIFO capacity.

This is the **On either reset, discard both directions and the APB registers together** specification. It is not a function that allows one side to continue independently. Assert the common reset asynchronously. Each clock domain deasserts its reset through a two-stage synchronizer. Set the FIFO pointer synchronization stages to either two or three stages separately. Do not confuse deassertion synchronization with pointer synchronization.

## Checks

The testbench records requests independently in the order of acceptance at the requester interface. It checks the actual APB address, direction, and write data, verifies that ACCESS follows SETUP, and compares the number of wait states with the configuration. Generate the expected APB response using the reference register, and compare the tag, error, and data returned to the requester. Also verify retention during response waiting, loss or duplication, count, and APB register initialization after reset. Python also calculates the checksum and count of the response sequence, and performs a final cross-check.

Fixed scenarios cover normal transfers, APB errors, response stalls, and source-only, target-only, or simultaneous reset while an unaccepted response is held, followed by another transfer. Reset discards the earlier request tagged 0x8000. After reset, new tags start at 1. Discarded requests are included in the acceptance count and APB count, but not in the normal completion count.

The example has two configurations. The results are not from testing the Cartesian product of all parameters.

- `source-fast`: Clock half-period 3/7 ns, two-stage pointer synchronization, APB wait 2.
- `target-fast`: Half-period 7/3 ns, three-stage synchronization, APB wait 0.

An initial phase is applied to the target clock. The new example uses a fixed clock ratio, and jitter exploration is handled in the existing FIFO example. This covers verification of digital transfer and discard, but does not cover physical metastability models, static CDC/RDC, MTBF, or post-layout constraint checks.

[Requirements catalog](requirements.json) has 3 requirements and 7 targets. The four mutations invert a tag, mistranslate an APB address, fail to clear a pending response on target reset, or mask an error.

## Run the example

```sh
python3 examples/local-cdc-bridge/run.py
python3 examples/local-cdc-bridge/run.py --profile nightly
python3 -m unittest discover -s examples/local-cdc-bridge/tests -v
```

Use [Shared procedure](../local-common/README.md). One vector consists of one initialization, any discard test, and a transfer sequence of 5 to 16 requests. Smoke tests run 12 sequences with 1 seed, nightly tests run 100 with 3 seeds, and 4 fixed sequences are run separately. JUnit has a total of 14/18 items across 2 configurations. Clock stoppage, restarting just one side, and retransmitting transactions that must survive a reset would each require a different specification.
