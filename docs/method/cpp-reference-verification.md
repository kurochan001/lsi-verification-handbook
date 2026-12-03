# Verifying RTL against a C++ reference model

[日本語](cpp-reference-verification.ja.md)

This section covers a configuration that computes expected values in C++ and cross-checks them against the RTL inputs and outputs. In [Streaming FIR execution example](../../examples/local-cpp-reference/README.md), an independent C++ reference model, RTL on Verilator, and checks for timing, hold, and completion counts are run together.

## Separate the operation model from the timing check

The reference model input consists of transactions accepted by the DUT. Update history when `valid && ready` is observed. Presenting an input without acceptance leaves history unchanged. Even if results can be computed immediately, the RTL output is not necessarily valid immediately, so scheduled presentation times are managed in a separate queue.

```mermaid
flowchart TD
  accTitle: From acceptance to output cross-checking
  accDescr: Update the arithmetic model upon accepting the input, save the result and the expected cycle, and separately verify the output's presentation, retention, and acceptance.
  A["Observe input valid and ready"] --> M["Update the C++ arithmetic model"]
  M --> Q["Save the expected data and the expected presentation cycle"]
  Q --> V["Verify premature or late presentation"]
  V --> H["Verify retention while waiting for output"]
  H --> R["Compare and remove from the queue upon output acceptance"]
  Q --> X["Record aborted operations on reset"]
```

| Role | Implementation in the FIR example | Points to verify |
| --- | --- | --- |
| Operation reference | Multiply and accumulate using 64-bit integers, then use the quotient and remainder to round. | Sign, bit width, intermediate values, rounding, saturation, and history |
| Scoreboard | Queue of expected values and scheduled cycles | Order, missing items, duplicates, early/late outputs |
| Protocol checking | ready/valid: holding outputs while waiting | Changes during non-acceptance, incorrect ready notification |
| Completion determination | Counting of acceptance, output acceptance, and interruption | Remainder after drain, results cleared by reset, extra outputs |

Record results discarded by reset as aborted. They do not count as compared. Be able to explain the reason for the mismatch between the number of accepted inputs and the number of accepted outputs by correlating it with the reset specification.

## Make it difficult to share the same error

Translating RTL registers and branches directly into C++ may carry the same errors in the expected values. The FIR example uses shifts and sign extension in the RTL, and a separate C++ reference based on 64-bit multiply-accumulate operations and division. The C++ model is further independently checked using Python rational arithmetic.

Fault injection into the model is also performed to detect mismatches between the correct RTL and the erroneous reference model. This is not a proof that all model errors can be detected. Model basis, independent tests, comparison with RTL, and defect detection are recorded separately. Also refer to the judgment scope of [Mutation testing](mutation-verification.md).

## Make numerical values and interfaces contractual

Determine the width, signedness, scale, rounding, and saturation for each of the input, coefficient, product, accumulated value, and output. Do not rely on expectations dependent on C++ signed overflow or right shift of negative numbers; verify that the model's computation range fits within the type.

Fit each value passed from C++ into the declared RTL port width. On readback, interpret its sign bit at that width. Pass logically signed samples to the model, distinguishing them from the simulator's storage type.

## Evidence and extensions

Save the configuration, seed, input sequence, compile command, and hashes of the model and RTL. Cross-check not only comparisons but also the count of completions including waits, resets, and final drain. To allow multiple outstanding transactions, add the ID and response-ordering rules and specify which expected results reset cancels.

This example serves as an introduction to connecting independent C++ models. [C driver](../../examples/local-c-driver/README.md), [SystemC SoCLib model](../../examples/local-vci-soclib/README.md), and [SPICE co-simulation](spice-cosimulation.md) are related examples that combine execution software, models of different granularities, and analog circuits.
