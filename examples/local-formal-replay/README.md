# Replaying a formal counterexample in simulation using only input signals

[日本語](README.ja.md)

Convert the Yosys Witness obtained by running a new BMC for the 2 configurations and 4 types of mutations of [Existing FIFO equivalence example](../local-equivalence/README.md). In the simulation, drive only the top-level reset, valid, ready, and data; do not force internal memory or pointers.

## Revert the counterexample to an input for regression testing

Extract only the top-level inputs from the new BMC counterexample, requiring the same violation with mutation and pass with normal RTL.

```mermaid
flowchart TD
  accTitle: Revert the counterexample to an input for regression testing
  accDescr: Extract only the top-level inputs from the new BMC counterexample, requiring the same violation with mutation and pass with normal RTL.
  B["Run BMC for FIFO mutations"] --> W["Yosys Witness"] --> V["Check clock, width, known values, and initial reset"]
  V --> I["Convert to a sequence of top-level inputs"]
  I --> M["Mutated RTL: reproduces the same assertion violation"]
  I --> N["Normal RTL: also matches the independent queue"]
  M --> E["Save the input, version, log, and waveform as a fixed regression"]
  N --> E
```

Reproduces a limited counterexample whose initial state, synchronous reset, and comparison point correspond to the original miter.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Conversion | Does not force internal states | reset, valid, ready, data |
| Mutated RTL | Planned ap_control/ap_data violation | Reject other violations and timeouts |
| Normal RTL | Normal termination with the same input | Reference RTL and an independent Python queue |

## Conditions for reproduction

1. Verify with the existing strict runner that each BMC has the planned `ap_control`/`ap_data` violations and counterexamples.
2. Inspect the single posedge clock of `.yw`, the bit layout of each step, the input width and known values, and the initial reset. Do not confuse the internal state of `init_only` with the input of the next step.
3. Provide input to the same FIFO RTL with depth 2/4 and width 4, and require failure in comparisons with the same names.
4. Re-execute the same input on the normal RTL, and require passing by comparing with expected values in an independent Python queue.

Do not compare the uninitialized state before the first reset; thereafter, compare at the same observation points as the original synchronous miter, including values before the reset edge update. This conversion cannot automatically reproduce every counterexample that relies on an arbitrary initial state or on abstracted data.

## Run the example

Use [Fixed-version formal environment](../local-formal-common/README.md) and Icarus. Run the dedicated Python interpreter by its path to use the environment without activating it.

```sh
python3 examples/local-formal-replay/run.py \
  --formal-python artifacts/toolchains/formal-venv/bin/python --out artifacts/formal-replay
python3 -m unittest discover -s examples/local-formal-replay/tests -v
```

The upper limit for each child BMC is `--formal-timeout`, and the converted build and execution use `--timeout`. The formal fixed plan is the same even with `--profile nightly`. JUnit has 24 entries: 8 new BMCs, 8 mutation reproductions, and 8 normal RTL verifications. This does not mean 8 new proofs.

Save the child manifest, model property list, counterexamples, `reproducer.json`, `vectors.txt`, build simulation logs, and VCDs. `reproducer.json` excludes internal state and retains fixed regression inputs corresponding to the version and configuration. Timeouts or failures of different checkers do not constitute reproduction success.

This is a custom conversion with limited scope, informed by [SBY counterexample](https://yosyshq.readthedocs.io/projects/sby/en/stable/quickstart.html) and [YosysHQ trace replay](https://yosyshq.readthedocs.io/projects/ap130/en/latest/). Distinguish from examples that run Yosys-generated testbenches as-is.
