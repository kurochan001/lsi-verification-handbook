# Finding timing violations, missing constraints, and missing paths with OpenSTA

[日本語](README.ja.md)

Even if RTL functional simulation succeeds, it does not guarantee that data arrives within the clock period or that hold times are met. This example actually executes [OpenSTA](https://github.com/parallaxsw/OpenSTA) to perform static timing analysis (STA) from Liberty, gate netlist, and SDC constraints.

## Circuit to analyze and pass conditions

```mermaid
flowchart LR
  accTitle: Cross-check actual STA with independent slack calculations
  accDescr: Load custom Liberty, two-stage flip-flop netlist, and SDC into OpenSTA. Check for missing constraints and verify that all target paths exist. Compare the setup and hold slack for input-to-register, register-to-register, and register-to-output paths with independent hand-calculated values in the contract file.
  L["Custom Liberty"] --> S["OpenSTA"]
  N["Gate netlist"] --> S
  D["SDC: clock and I/O delays"] --> S
  S --> A["Check the constraints and the setup and hold results for all three paths"]
  C["Independent manual slack calculations"] --> A
```

The circuit is `din → u0 → 2 BUFs → u1 → dout`. `fast` and `slow` in the library are fictional delay conditions created for this textbook. These are not real process PVT data. The SDC specifies the clock period, minimum/maximum I/O delays, clock uncertainty for setup/hold, input transition time, and output load.

For the 3 paths (input → u0, u0 → u1, u1 → output), cross-check the 6 slacks (setup and hold). At the fast corner, for example, register-to-register setup slack is period 1.5 − clock uncertainty 0.05 − CLK-to-Q 0.1 − BUF 0.1 × 2 − setup 0.1 = **1.05ns**. Hold slack is 0.1 + 0.1 × 2 − hold 0.2 − uncertainty 0.01 = **0.09ns**. The manual calculations for all six values are separately documented in [`contract.json`](contract.json).

To pass, OpenSTA `check_setup` must have no constraint omissions, all specified paths must be found, slack must be non-negative, and results must match the manual calculations. A normal exit code alone does not constitute a pass. Tcl pass/fail labels are also re-evaluated on the Python side based on the observed slack, paths, and audit results.

<a id="オープンソース環境の準備"></a>

## Preparation of the open-source environment

Built OpenSTA 3.1.0 into this macOS working environment on 2026-10-31. The executable is `artifacts/toolchains/opensta-build/sta`. An example of the initial build is shown below. For an already built environment, there is no need to repeat this procedure.

```sh
brew install cmake ninja eigen swig flex bison tcl-tk@8
STA_TOOLS="$PWD/artifacts/toolchains"
mkdir -p "$STA_TOOLS"
git clone https://github.com/cuddorg/cudd.git "$STA_TOOLS/cudd-src"
git -C "$STA_TOOLS/cudd-src" checkout f54f533303640afd5dbe47a05ebeabb3066f2a25
(cd "$STA_TOOLS/cudd-src" && ./configure --enable-static --disable-shared --prefix="$STA_TOOLS/cudd" && make -j4 && make install)
git clone https://github.com/parallaxsw/OpenSTA.git "$STA_TOOLS/opensta-src"
git -C "$STA_TOOLS/opensta-src" checkout cc365d0914ddd11b61575c4a06cde3ecceeb0d01
PATH="$(brew --prefix bison)/bin:$(brew --prefix flex)/bin:$PATH" \
cmake -S "$STA_TOOLS/opensta-src" -B "$STA_TOOLS/opensta-build" -G Ninja \
  -DCUDD_DIR="$STA_TOOLS/cudd" -DUSE_TCL_READLINE=OFF \
  -DTCL_LIBRARY="$(brew --prefix tcl-tk@8)/lib/libtcl8.6.dylib" \
  -DTCL_HEADER="$(brew --prefix tcl-tk@8)/include/tcl-tk/tcl.h" \
  -DFLEX_INCLUDE_DIR="$(brew --prefix flex)/include"
cmake --build "$STA_TOOLS/opensta-build" --parallel 4
```

OpenSTA uses the open-source version under GPL v3 or later. External tool source and binaries are outside Git management and retain their original licenses. The Liberty, netlist, Tcl, and Python materials are newly created. The fixed tool commit and verified dependency versions are recorded in [`toolchain.json`](toolchain.json). Refer to [Official build procedure](https://github.com/parallaxsw/OpenSTA#build-from-source) for dependencies and CMake options on Linux and other platforms.

## Execution and intentional errors

Use Python 3.10 or later and run from the repository root.

```sh
python3 examples/local-sta/run.py
python3 examples/local-sta/run.py --sta /path/to/sta --configuration slow
python3 -m unittest discover -s examples/local-sta/tests -v
```

By default, the executable built in this repository is used; if unavailable, the `sta` in PATH is used. If `--sta` is specified, only that executable is used. For each condition, run the normal analysis and four fault cases. Save **11 items** in JUnit for the ten analyses and one evidence check. The run also saves the analysis logs, Liberty file, netlist, constraints, all six slack results or missing-path reports, the executable's path, version and SHA-256 hash, and the input source hashes.

| ID | Intentional errors | Detection label |
| --- | --- | --- |
| 1 | Clock period is shortened too much | `STA_SETUP` |
| 2 | Bypasses the BUF delay between registers | `STA_HOLD` |
| 3 | Do not set the minimum/maximum delay of inputs | `STA_CONSTRAINT` |
| 4 | Exclude mandatory register-to-register paths as false paths | `STA_PATH` |

In `--demo-bug 1..4`, intentionally introduce errors on the normal analysis side and confirm that the exit code becomes 1. Tool absence, crashes, and incomplete reports are not counted as successful error detection. This is an example to avoid treating paths that disappeared due to unconstrained paths or false paths as slack improvements.

On 2026-10-31, all analyses of 2 conditions succeeded with OpenSTA 3.1.0 and Python 3.14.7, and all 9 self-tests also succeeded. The tests run actual STA and check that four deliberate faults make the positive cases fail. They also exercise a missing tool, missing or duplicate reports, NaN or inconsistent results, a positive but incorrect slack value, unexpected loss of a path, and an incomplete reference contract. Commands and properties refer to [OpenSTA official reference](https://opensta.readthedocs.io/en/latest/Commands/).

## Verification scope

This is a small-scale analysis using artificial cell delays and ideal clocks, without wire parasitics. It does not include real PDK, SPEF, post-route STA, OCV/AOCV/POCV, generated clocks, exceptions between clock domains, recovery/removal, DRC/LVS, or sign-off. Exceptions between clock domains and analyses per mode and corner are handled in [STA example by mode and corner](../local-sta-modes/README.md). Timing exceptions are not required for normal cases; it fixes the existence of mandatory paths to detect misses caused by excessive exceptions.
