# Running six AI accelerator examples together

[日本語](README.ja.md)

Execute six examples of circuits constituting the inference accelerator from a single parent runner.

| Example | Circuit | Verification aspects primarily addressed |
| --- | --- | --- |
| [INT8 systolic array](../local-systolic-array/README.md) | Weight-fixed matrix-vector multiplication | Input shifting and alignment, global stop, weight update and data-in-flight contention, accumulation width |
| [Requantization](../local-requantize/README.md) | INT32 to INT8, per-channel scale, shift, and zero point | Two-stage rounding derived from the source, ties at all 32 shift amounts, and when configuration is sampled |
| [Activation function](../local-activation/README.md) | Piecewise linear approximation of sigmoid and tanh | Judgment by error upper bound, 4096 inputs, diagnosis of misses under loose upper bounds |
| [Convolution line buffer](../local-conv-window/README.md) | 3x3 window, zero padding, stride | edges, corners, frame-end flushing, continuous frames, equivalent mutations |
| [Top-K selection](../local-topk/README.md) | Top-K selection using a sorting network | Formal proofs for all inputs, mutation detection via counterexamples |
| [FP16 / MXFP8 / MXFP4](../local-mxfp4/README.md) | GEMM and quantization | Incorporation of design specifications and RTL, bit-level matching using a rational number model |

## Execution scope and aggregation

```mermaid
flowchart TD
  accTitle: Execution of six AI circuits and parent pass/fail determination
  accDescr: The parent runner executes four Icarus examples, formal Top-K, and Verilator MXFP4 as children, verifies completion and success from each summary.json, and produces six pass/fail results.
  P["local-ai-regression"] --> S["simulation: four Icarus examples"]
  P --> F["formal：Top-K(SBY)"]
  P --> M["mxfp4：Verilator＋Z3"]
  S --> J["Child JUnit, manifest, and log"]
  F --> J
  M --> J
  J --> G["Parent six pass/fail results"]
```

| Category | smoke JUnit | nightly JUnit |
| --- | --- | --- |
| Icarus four examples, eight configurations (systolic 14/18, requantization 14/18, activation 18/22, line buffer 14/18) | 60 | 76 |
| Top-K formal (two configurations × six tasks) | 12 | 12 |
| MXFP4 (pass/fail result of the custom runner) | 26 | 26 |
| Parent runner pass/fail result | 6 | 6 |

Children maintain their own evidence, and the parent only verifies their pass/fail status. Do not count the combined JUnit results of the parent and children.

## Verify the child's success in the parent.

The parent checks the child's exit code and `summary.json`. Because the shape of `summary.json` differs depending on the child runner, each is considered successful under the following conditions.

- **Icarus common runner**: `success` and `complete` must both be true, and the number of results must equal the expected count
- **Formal common runner**: All tasks must have results, proof and reachability must be `pass`, and mutations must be `detected`.
- **MXFP4 runner**: `complete` is true, and all checks must be `pass`.

Any format with a scheduled count of 0, missing or duplicate results, or empty or malformed IDs will fail.

## Setup and execution

```sh
python3 examples/local-ai-regression/run.py --stage simulation
python3 examples/local-ai-regression/run.py --formal-python /tmp/lsi-bus-formal-venv/bin/python
python3 examples/local-ai-regression/run.py --profile nightly --formal-python /tmp/lsi-bus-formal-venv/bin/python
python3 -m unittest discover -s examples/local-ai-regression/tests -v
```

- `--stage`: Select from `all` (default), `simulation`, `formal`, or `mxfp4`.
- `simulation` runs using only Python and Icarus Verilog.
- `formal` specifies the [Shared formal verification procedure](../local-formal-common/README.md) virtual environment with `--formal-python`. The parent adds `bin` of that virtual environment to PATH and executes Top-K.
- `mxfp4` requires Verilator, a C++ compiler, make, and Z3 on the PATH.
- `--profile` and `--seed` are passed to the four Icarus examples and MXFP4. Pass `--formal-timeout` (default 600 seconds) to Top-K.
- `--child-timeout` has a limit of one child and defaults to 3600 seconds.

Do not perform automatic tool installation, and do not overwrite existing output destinations. There are 5 self-tests.
