# SHA-256 padding, block chaining, and round computation

[日本語](README.ja.md)

An example implementation of SHA-256 as a small circuit that accepts messages of 0 to 119 bytes. Refer to the algorithm in [Sections 4.1, 5.1, 6.1, and 6.2 of RFC 6234](https://www.rfc-editor.org/rfc/rfc6234.html#section-4.1), and obtain the expected 256-bit digest using `hashlib.sha256` from the Python standard library. The reference implementation code from the RFC is not included.

## Circuit and interface

```mermaid
flowchart LR
  accTitle: From SHA-256 input to digest
  accDescr: Accepts the length, collects the declared number of bytes, and pads. Compresses 1 or 2 blocks and holds the digest until it is accepted.
  C["Accept length"] --> L["Collect bytes"] --> P["Padding"]
  C -- "Empty message" --> P
  P --> B["Compress 512-bit block"]
  B -- "Chain to second block" --> B
  B --> D["Hold digest"]
```

On `cmd_valid && cmd_ready`, capture the 7-bit `length`. Then accept exactly that number of bytes on `byte_valid && byte_ready`. Input bytes from the beginning of the message The length is fixed upon acceptance of the request, and command inputs during processing are not referenced. There is no termination signal in the input; it ends with the declared length.

For a length of 0, it does not wait for byte input; for lengths 120 to 127, it does not accept input and returns `error=1, digest=0`. For a valid request, it is `error=0`. The result is held until `digest_valid && digest_ready`, and while holding the result, it does not accept the next request. Reset is synchronous and active-low, canceling processing during input, computation, and result holding.

0 to 55 bytes constitute one block, and 56 to 119 bytes constitute two blocks. It appends `0x80`, zeros, and the 64-bit bit length, with the length and word order being big-endian. The second block uses the compression result of the first block as its initial value.

`round1` is one round per cycle, and `round2` is two rounds. Both process 64 rounds per block. Control is divided into input collection, padding, block start, and iterative operations, and the message schedule is unrolled in combinational logic. This is not a configuration aimed at optimizing area or operating frequency. The corresponding `ROUNDS` are 1 and 2.

## Running the example and interpreting results

Use Python 3.10 or later and Icarus Verilog, and run from the repository root.

```sh
python3 examples/local-sha256/run.py
python3 examples/local-sha256/run.py --profile nightly
python3 -m unittest discover -s examples/local-sha256/tests -v
```

Fixed scenarios include an empty message, `abc`, 55/56, 63/64/65, 119 bytes, length overflow, intermittent input supply, input changes during operation, result retention, and mid-operation reset, reaching 15 targets in each configuration. In random cases, length, content, input interval, and result wait time are varied. Execute the RTL and compare the time when the accept signal and result become valid with the control model, and compare the digest with `hashlib`.

| Mutation | Fault | Detection label |
| --- | --- | --- |
| 1 | Shift the addition result of the first round by one. | `SHA_DIGEST` |
| 2 | Reverse the byte order of the bit-length storage location. | `SHA_DIGEST` |
| 3 | Return to the initial hash value in the second block. | `SHA_DIGEST` |
| 4 | Change the digest before the result is accepted. | `SHA_DIGEST` |

The seven self-tests include known digests for the empty message and `abc`, before and after block boundaries, recovery from length overflow, and reset during input and computation. Also verify that the `--demo-bug 1..4` fails for the normal case. JUnit has 14 smoke tests and 18 nightly tests. Refer to [Shared procedure](../local-common/README.md) for evidence and pass criteria.

On 2026-10-31, smoke/nightly for both configurations, 7 self-tests, Verilator lint for all configurations and mutations 0–4, and read and `proc; opt; check -assert` for both configurations were confirmed.

## Verification scope

Limit byte-aligned messages to a maximum of two blocks. The example excludes arbitrary-length streaming, bit-granular input, HMAC, key management, secure-boot integration, and cryptographic module certification. This is a functional verification of the datapath and does not demonstrate side-channel resistance such as power or electromagnetic radiation. This differs from [Formal example of constant-time comparison](../local-constant-time/README.md) in the properties being verified.

## Native functional coverage

In [Measurement examples using Verilator](../local-functional-coverage/README.md), actual coverpoints, crosses, and the DB can be confirmed. Requires all hits across 17 bins per configuration and a count match with independent event aggregation. This is a measurement plan separate from the existing `COVER` targets.

```sh
python3 examples/local-functional-coverage/run.py --example sha256
```
