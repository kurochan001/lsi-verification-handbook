# Generating and checking RTL, C headers, and RAL from SystemRDL

[日本語](README.ja.md)

Elaborate `registers.rdl` with an actual SystemRDL compiler, and generate APB RTL, C header, and UVM RAL with a custom small exporter. Save the generated artifacts to the execution destination, and cross-check them with a separately hand-written `contract.json`.

## Cross-checking of common artifacts and independent contract

Generate multiple views from SystemRDL, and detect common specification errors by cross-checking them with a separately hand-written contract.

```mermaid
flowchart TD
  accTitle: Cross-checking of common artifacts and independent contract
  accDescr: Generate multiple views from SystemRDL, and detect common specification errors by cross-checking them with a separately hand-written contract.
  S["registers.rdl"] --> E["Actual SystemRDL compiler and limited exporter"]
  E --> R["APB RTL"]
  E --> C["C header"]
  E --> U["UVM RAL"]
  E --> M["Metadata"]
  I["Independent contract.json"] --> V["Compare address, width, reset, and attributes"]
  M --> V
  R --> T["RTL execution, C compilation, and RAL attribute cross-checking"]
  C --> T
  U --> T
```

Matching between generated views alone does not constitute passing. Attributes and hierarchies not supported by the generator are rejected.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Metadata | Cross-check all items against the independent contract | Detect errors in the common source |
| Generated RTL | Drive APB and compare functionality | RO, W1C, reset, wait |
| C, RAL | Cross-check C constants with RAL attributes of the UVM reference implementation | Does not include front-door access from RAL to generated RTL |

## Inspection of the original and generated artifacts

The original teaching material defines an 8-bit CONFIG register at 0x00 (RW, reset 0x12), a 32-bit ID register at 0x04 (RO, 0x52444c31), and a 4-bit PENDING register at 0x08 (W1C, reset 0). PENDING explicitly indicates `stickybit; precedence=hw;`, holds each bit of the event input, and takes precedence over W1C clearing on the same edge. SystemRDL defaults `precedence` to `sw`. This generator therefore rejects source specifications that omit it ([SystemRDL 2.0 sections 9.9.1 and 9.10](https://www.accellera.org/images/downloads/standards/systemrdl/SystemRDL_2.0_Jan2018.pdf)).

- Compare the compiler's address, width, reset, access attributes, hardware update method, conflict priority, and volatile attributes against another contract file.
- Execute the generated RTL with Icarus, perform reads and writes using hand-written addresses and expected-value models, and verify partial fields, RO rejection, W1C conflicts, and wait 0/2.
- Incorporate the generated C header into a C11 program and cross-check 9 addresses, masks, and reset constants.
- Compile the generated RAL with the UVM library and cross-check the actual object's addresses, field widths, access attributes, reset, and volatile attributes. PENDING is volatile because it is hardware-updateable, while CONFIG and ID are non-volatile. Here, the generated RTL is not driven via the RAL frontdoor; this is performed separately from RTL functional verification.

Intentionally corrupt the original reset, regenerate all views, and verify that independent contracts reject the generated artifacts even if they share the same error. The correctness of the contract file itself must be verified through specification review.

## Corresponding scope

The exporter supports a limited format of 3 registers (`cfg`, `idreg`, `pending`), 32-bit scalars, 1 field each, LSB 0, RW/RO/W1C, and explicit integer reset. Unsupported attributes such as arrays, hierarchies, multi-field, RC, and singlepulse are rejected. On the hardware side, cfg and idreg must be read-only. For pending, the only supported behavior is event retention with `stickybit` and hardware priority. Additional attributes are rejected. It is not a generic SystemRDL exporter.

<a id="準備と実行"></a>

## Setup and execution

```sh
python3 -m venv /tmp/lsi-rdl-venv
/tmp/lsi-rdl-venv/bin/python -m pip install -r examples/local-register-spec/tools-requirements.txt
/tmp/lsi-rdl-venv/bin/python examples/local-register-spec/run.py \
  --uvm-home /tmp/lsi-uvm-library/1800.2-2020.3.2 --out artifacts/register-spec
/tmp/lsi-rdl-venv/bin/python -m unittest discover -s examples/local-register-spec/tests -v
```

Python 3.10 or later, systemrdl-compiler 1.30.1, Icarus, C compiler, Verilator 5.052, and [External UVM library](../local-uvm/README.md) are used. Python dependencies are pinned in requirements. `--profile nightly` increases the random RTL workload from 24 operations with one seed to 150 operations per seed for three seeds. Fixed 10 operations are included in each execution.

It also detects three RTL mutations: reset error, field mask error, and W1C priority order, C header address corruption, and constructed RAL reset corruption and missing volatile attribute. These C/RAL-side diagnostics and original error diagnostics are not added to the RTL mutation detection rate. It requires planned labels and non-zero exit.

It saves generated files and hashes, hashes of the used library src, compiler version, input, build and execution logs, RTL waveforms, and JUnit. C and RAL checks are constant and model checks, distinguished from tests of actual RTL that save waveforms. JUnit reports 17 smoke cases and 21 nightly cases. There are six self-tests.

References [SystemRDL standard](https://www.accellera.org/downloads/standards/systemrdl), [Compiler API](https://systemrdl-compiler.readthedocs.io/en/stable/api/compiler.html), and [Property default values](https://systemrdl-compiler.readthedocs.io/en/stable/properties.html). Source code of external libraries is not reproduced in the repository.

## Connect the generated RTL and RAL to a real bus

The [Example of coupling via front-door access](../local-generated-ral/README.md) reuses this source specification, generator, and independent contract. It performs real APB accesses, checks them with an independent scoreboard, and checks the register mirror with UVM_CHECK. This is a separate plan and JUnit from the structure and attribute verification of this example. Use PENDING as volatile, and cross-check the count and types of known UVM warnings at that time.
