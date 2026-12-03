# LiteDRAM memory controller and ECC verification environment

[日本語](README.ja.md)

An example of reading the DRAM controller by dividing it into layers: refresh, bank control, AXI and other frontends, ECC, and PHY. You can learn Python/Migen simulation and judgment using unittest. See also [Comparison of public DV environments](../../docs/method/open-source-dv-environments.md).

## Reference revisions

| Target | Fixed commit |
| --- | --- |
| LiteDRAM | [enjoy-digital/litedram / `c048f40e4aa305527b50dee0d96f88d7d20a5cc6`](https://github.com/enjoy-digital/litedram/tree/c048f40e4aa305527b50dee0d96f88d7d20a5cc6) |
| LiteX of the small exercise | [enjoy-digital/litex / `4cfda8a561d2878331ba14b37c09d4f7601c77de`](https://github.com/enjoy-digital/litex/tree/4cfda8a561d2878331ba14b37c09d4f7601c77de) |
| Migen of the small exercise | [m-labs/migen / `e19524c963a8342952840983047557707fbe0b6a`](https://github.com/m-labs/migen/tree/e19524c963a8342952840983047557707fbe0b6a) |

This is a fixed version obtained on 2026-11-03. Confirmed by combining three source versions in the limited exercises below.

## Suggested reading order

| Source | Things to learn |
| --- | --- |
| [test/test_refresh.py](https://github.com/enjoy-digital/litedram/blob/c048f40e4aa305527b50dee0d96f88d7d20a5cc6/test/test_refresh.py) | Compare the relationship between the cycle timer, command sequence, number of deferrals, and ZQCS in units of cycles. |
| [test/test_ecc.py](https://github.com/enjoy-digital/litedram/blob/c048f40e4aa305527b50dee0d96f88d7d20a5cc6/test/test_ecc.py) | Normal encoding/decoding, 1-bit correction, 2-bit error detection, error counter, and partial write |
| [test/test_axi.py](https://github.com/enjoy-digital/litedram/blob/c048f40e4aa305527b50dee0d96f88d7d20a5cc6/test/test_axi.py), [test/common.py](https://github.com/enjoy-digital/litedram/blob/c048f40e4aa305527b50dee0d96f88d7d20a5cc6/test/common.py) | Burst ID last, channel wait, memory model, data comparison, and time limit |
| [.github/workflows/ci.yml](https://github.com/enjoy-digital/litedram/blob/c048f40e4aa305527b50dee0d96f88d7d20a5cc6/.github/workflows/ci.yml) | Run the lightweight Python tests and the full toolchain tests as separate scheduled jobs. |

A path for simulating circuits described in Python using Migen. Separate external simulation of the RTL generated to Verilog from evaluation of signal quality, initialization, and training of actual DRAMs and boards, and from the results.

<a id="外部hdlシミュレーターを使わない小演習"></a>

## Small exercises that do not use an external HDL simulator

From the repository root, use a new output destination. Git, Python 3, venv, and network access are required. The verification environment is Python 3.13.15 and macOS arm64. Fix the three source versions, and save the resolution results of additional Python packages to pip's report and freeze. This environment does not use a lockfile that pins every transitive dependency.

```sh
set -eu
litedram_work="$PWD/artifacts/upstream-litedram"
mkdir -p "$litedram_work"
git clone --no-checkout https://github.com/enjoy-digital/litedram.git "$litedram_work/litedram"
git -C "$litedram_work/litedram" checkout --detach c048f40e4aa305527b50dee0d96f88d7d20a5cc6
git clone --no-checkout https://github.com/enjoy-digital/litex.git "$litedram_work/litex"
git -C "$litedram_work/litex" checkout --detach 4cfda8a561d2878331ba14b37c09d4f7601c77de
git clone --no-checkout https://github.com/m-labs/migen.git "$litedram_work/migen"
git -C "$litedram_work/migen" checkout --detach e19524c963a8342952840983047557707fbe0b6a
python3 -m venv "$litedram_work/python"
"$litedram_work/python/bin/python" -m pip install --report "$litedram_work/install.json" \
  "$litedram_work/migen" "$litedram_work/litex" "$litedram_work/litedram"
"$litedram_work/python/bin/python" -m pip freeze > "$litedram_work/packages.txt"
cd "$litedram_work/litedram"
```

Next, run three refresh tests and ECC normal operation, 1-bit correction, and 2-bit error detection. Use the standard Python configuration, and propagate child process failures and 120-second timeouts as failures.

```sh
../python/bin/python - <<'PY'
import subprocess
import sys

if sys.flags.optimize:
    raise RuntimeError("Use Python without -O, -OO, or PYTHONOPTIMIZE")
subprocess.run([
    sys.executable, "-m", "unittest", "-v",
    "test.test_refresh",
    "test.test_ecc.TestECC.test_ecc_32_7",
    "test.test_ecc.TestECC.test_ecc_sec_errors",
    "test.test_ecc.TestECC.test_ecc_ded_errors",
], check=True, timeout=120)
PY
```

The verification version ended with `Ran 6 tests` and `OK`. Within one refresh test, examine periods 1 to 31, and within another test, examine deferrals 1, 2, 4, and 8; do not add these to the count of additional independent tests. For the three selected ECC tests, set the following observations as pass conditions according to the error conditions.

| Conditions applied to ECC | Passing observation |
| --- | --- |
| No errors | The data sequence after encoding and decoding matches the original sequence |
| Inject a 1-bit error | The data sequence matches the original sequence, `sec_errors=4`, `ded_errors=0` |
| Inject a 2-bit error | The data sequence differs from the original sequence, `sec_errors=0`, `ded_errors=4` |

The counter value of 4 corresponds to the transfer and error injection of this fixed test. This does not mean four independent tests. For two-bit errors, verify separately that they are detected and that they are not corrected.

## License and verification scope

The main distribution condition is [BSD 2-Clause](https://github.com/enjoy-digital/litedram/blob/c048f40e4aa305527b50dee0d96f88d7d20a5cc6/LICENSE). LiteX, Migen, each file, and additional dependencies are also retained. Upstream code is not replicated under Git management.

The new execution this time is the Migen simulation of the above six tests. AXI tests, all tests, cross-checking of generated Verilog, PHY, real DRAM, and FPGA operation, and coverage closure for all configurations are unverified. Do not add this manual exercise and reference example to the nightly registration count. See also [Run record](../../PROVENANCE.md#noncpu-dv-20261103).
