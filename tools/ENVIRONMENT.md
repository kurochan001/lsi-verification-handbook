# Setting up and diagnosing the verification environment

[日本語](ENVIRONMENT.ja.md)

[`setup_environment.py`](setup_environment.py) prepares a dedicated Python environment, pinned packages, official UVM, and OSS CAD Suite in a new directory, then checks the resulting environment. [`check_environment.py`](check_environment.py) runs diagnostics on an existing environment. Both scripts leave OS package management and shell settings intact.

## 1. Choose the scope

| Profile | Python | Components prepared and checked |
| --- | --- | --- |
| `docs` | 3.12 or later | Markdown, PyYAML, Git, Node.js (22.24.0 or later in the 22 series, 24.24.0 or later in the 24 series, or 26.15.0 or later), npm, and syntax parsing with pinned Mermaid |
| `smoke` | 3.12 or later | Standard-library venv, Icarus 14.x, Verilator 5.052, C++20 and C11, and make |
| `full` | 3.13 or later | All of the above, plus SystemRDL, cocotb, Z3, a dedicated formal venv, official UVM, pinned OSS CAD Suite, OpenSTA 3.1.0, LLVM, SystemC 2.3.4, and the ngspice 47 shared library |

Use `full` to prepare all examples. [`environment.json`](environment.json) pins Python package versions and native tool source revisions. [Documentation packages](docs-requirements.txt), [Simulation packages](simulation-requirements.txt), and [Formal verification packages](../examples/local-fifo-formal/tools-requirements.txt) specify the packages to install. The environment does not pin the OS, compilers, and every transitive dependency in a container.

Provide a separately installed kirimasim binary for [Running with kirimasim](../docs/case-study-kirimasim/README.md). The profiles above do not install, build, or diagnose kirimasim. See the run records for measured versions and supported features.

[Public CPU, IP, and VIP reference examples](../docs/method/open-source-dv-environments.md) guides readers through the upstream projects. The `full` profile does not install the simulators, ISSs, or all dependencies for their full DV environments. The HPDcache SystemC flow also requires SCV and other dependencies in addition to the SystemC installation supplied here. Follow the separate instructions for [OpenTitan testplan tool](../examples/reference-opentitan-dv/README.md#a-small-exercise-that-does-not-use-commercial-tools), [PicoRV32 Icarus exercise](../examples/reference-picorv32/README.md#small-exercise-connect-the-display-to-automatic-judgment), and [LiteDRAM Python/Migen exercise](../examples/reference-litedram/README.md#small-exercises-that-do-not-use-an-external-hdl-simulator). Corundum requires an older pinned cocotb and other dependencies, and the Caliptra UVM flow requires commercial VIP, among other tools. The common environment does not claim to run all these flows together.

<a id="2-os側の依存を用意する"></a>

## 2. Prepare operating system dependencies

For documentation alone, install Python, Git, Node.js, and npm, then continue to the next section. Running all examples also requires C and C++ compilers, make, LLVM, and native EDA tools. CI builds from source on Ubuntu 24.04 using the following development packages.

```sh
sudo apt-get update
sudo apt-get install -y autoconf automake bison cmake flex g++ gcc gperf \
  help2man libeigen3-dev libfl-dev libtool llvm make ninja-build perl tcl-dev zlib1g-dev swig
python3 tools/build_native.py --profile full --jobs 2 --out artifacts/toolchains/native
```

[`build_native.py`](build_native.py) checks out the registered Git commits for Icarus, Verilator, CUDD, OpenSTA, and SystemC, builds under `--out`, and installs to `install/`. Each step records its command, timeout, log, and actual commit. A version mismatch or failed build fails the run. `smoke` builds only Icarus and Verilator. Fetching the sources requires network access. The output directory contains the external tool sources and licenses. The repository does not vendor them.

CUDD ships generated files that refer to an old Automake version. Run `autoreconf -fi` to regenerate them for the current Autoconf, Automake, and Libtool.

On macOS, install the Xcode Command Line Tools, Git, Python, and Node.js, and check the versions of the Icarus, Verilator, and LLVM distributions you use. If Homebrew supplies a different version, retain the version check and build the registered commit or use a separate installation prefix. See [STA instructions](../examples/local-sta/README.md) for an example of building OpenSTA on macOS. The Linux `apt-get` command above does not apply to macOS.

## 3. Create a dedicated environment

From the repository root, specify an output directory that does not yet exist.

```sh
# Documentation only
python3 tools/setup_environment.py --profile docs --out artifacts/toolchains/docs
artifacts/toolchains/docs/python/bin/python tools/check_docs.py --out artifacts/docs-check

# Prepare the SPICE co-simulation shared library separately
python3 tools/setup_ngspice.py --out artifacts/toolchains/ngspice

# All examples with native tools already installed
python3.13 tools/setup_environment.py --profile full \
  --tool-bin artifacts/toolchains/native/install/bin \
  --ngspice-home artifacts/toolchains/ngspice/install --out artifacts/toolchains/full
```

Use `--python` to select the Python interpreter that creates the virtual environment. Repeat `--tool-bin` to add directories to the PATH of diagnostic subprocesses. You can also supply bin directories from other installations, such as an existing OpenSTA installation. On macOS, add the LLVM distribution's `bin` directory as well.

Use `--ngspice-home` to reuse an existing installation of the pinned version. If omitted, the script builds under `ngspice/install/` in the new output directory and adds it to the diagnostics PATH. When running all examples, also pass its `bin` directory through `--tool-bin`.

For `full`, the outputs are `python/` for simulation and documentation, `formal/` for formal verification, and `uvm/1800.2-2020.3.2/` for official UVM. For UVM, [Setup tool](../examples/local-uvm/setup_uvm.py) verifies the archive SHA-256. Diagnostics also verify all source files, LICENSE, and NOTICE against [`uvm-source-sha256.json`](uvm-source-sha256.json). Modified, missing, or additional source files fail the check. If the Accellera distribution is unavailable or returns different content, pass an archive obtained through a browser or another method using `--uvm-archive`. The SHA-256 check also applies to a supplied archive. On a mismatch, the checker reports the received hash, size in bytes, and header format (gzip or HTML) to help distinguish a changed release from a failed download.

Setup requires access to the pip, npm, official UVM, and OSS CAD Suite distribution sources. `npm ci --ignore-scripts` follows the lockfile and installs into `tools/docs/node_modules/` for documentation checks. Run setup and documentation checks at separate times in the same working tree.

## 4. Read the diagnostic results

```sh
artifacts/toolchains/full/python/bin/python tools/check_environment.py --profile full \
  --formal-python artifacts/toolchains/full/formal/bin/python \
  --uvm-home artifacts/toolchains/full/uvm/1800.2-2020.3.2 \
  --oss-home artifacts/toolchains/full/oss/oss-cad-suite \
  --tool-bin artifacts/toolchains/native/install/bin \
  --tool-bin artifacts/toolchains/ngspice/install/bin --out artifacts/environment-recheck
```

Diagnostics execute version checks, import Python packages and check their versions, compile C++20 and C11 syntax probes, and parse Mermaid diagrams. They check more than the presence of a command on PATH. The diagnostic code specifies the supported ranges, including Icarus 14.x and Verilator 5.052. CI additionally pins the source commits. Logs retain the complete Verilator build identifier, which varies by distribution.

`manifest.json` records planned checks and input hashes, `summary.json` records completion and pass/fail status, and `junit.xml` provides results for display. Use `tools.json` and the individual logs to inspect actual versions, executable locations, and instructions for missing dependencies. `--timeout` sets a finite limit for each child command. Timeouts, launch failures, and dependency setup failures cannot pass. After a partial failure, keep the original output and retry with a new `--out`. After setup, `next-command.txt` also records a command that uses a separate diagnostic output directory.

Passing the environment diagnostics alone does not establish that the design passed verification. After setup, run [Running all examples](REGRESSION.md) and [Self-tests](QUALITY.md#self-tests) and check the results against the planned scope. [CI operation](CI.md) uses the same entry points.

<a id="oss-cad-suiteの固定版"></a>

## Pinned OSS CAD Suite

[Automated mutation testing](../examples/local-auto-mutation/README.md) and [Unbounded progress proof](../examples/local-liveness/README.md) use native Yosys, SBY, MCY, and ABC. [`oss_cad.json`](oss_cad.json) pins the 2026-10-31 release of [Official YosysHQ distribution](https://github.com/YosysHQ/oss-cad-suite-build) for Linux x64 and macOS arm64. No alternative binaries are selected for other operating systems or architectures.

```sh
# Set it up independently. Download the official archive and verify its contents
python3 tools/setup_oss_cad.py --out artifacts/toolchains/oss

# Create a full environment using an existing pinned installation
python3.13 tools/setup_environment.py --profile full \
  --oss-home artifacts/toolchains/oss/oss-cad-suite \
  --tool-bin artifacts/toolchains/native/install/bin \
  --ngspice-home artifacts/toolchains/ngspice/install --out artifacts/toolchains/full

# Recheck only the contents of an existing installation
python3 tools/setup_oss_cad.py --check artifacts/toolchains/oss/oss-cad-suite
```

For `full`, omitting `--oss-home` installs the suite under `oss/oss-cad-suite/` in the new output directory. When you specify an installation, setup verifies its pinned contents in place. An archive supplied locally through `--archive` must also pass SHA-256 verification.

In addition to the archive SHA-256, setup checks a digest calculated from all extracted file hashes, symbolic link targets, and executable bits. Added, missing, or modified entries fail verification. Tool subprocesses set `PYTHONDONTWRITEBYTECODE=1` to prevent the bundled Python from writing bytecode caches inside the installation. The integrity check has no exclusion to hide such modifications.

Pass `--oss-home` to the examples and regression runner. Keep this bin directory out of the front of the normal PATH so it does not replace the Icarus and Verilator versions required by other examples. Tool binaries and their licenses stay in the output directory and are not redistributed in this repository. The macOS arm64 distribution has no suprove for `live`, so the example uses [Exact finite-state transformation and PDR](../examples/local-liveness/README.md#proof-method).

[FPGA regression](../examples/manual-fpga-icebreaker/README.md) uses Icarus, Yosys, nextpnr-ice40, and icepack from the same pinned distribution. [Dedicated runner](run_fpga.py) adds the OSS CAD Suite bin directory to PATH only within its process and verifies the distribution's contents before and after the run. The common regression continues to use its own tool versions.

<a id="systemcとsoclibの例"></a>

## SystemC and SoCLib example

[VCI example using SoCLib](../examples/local-vci-soclib/README.md) uses the official Accellera [SystemC 2.3.4](https://github.com/accellera-official/systemc/tree/5fc1469339775b54b1fcc2020ac744a58be5b50e) distribution. `build_native.py --profile full` builds the pinned commit as a C++17 static library using POSIX threads. It installs files at `install/include/`, `install/lib/libsystemc.a`, and `install/bin/lsi-systemc-config`. Pass `--tool-bin .../install/bin` to the diagnostics and full regression. The `smoke` setup omits this build.

The example compiles with `-std=gnu++17` for the GNU extensions in the SoCLib source. SystemC also builds in C++17 mode. `lsi-systemc-config --prefix` reports the installation prefix and `--version` reports the configured build version. Full diagnostics also link and run a SystemC program against the actual library and check its version.

The repository includes the required SoCLib CABA sources. This example does not use the older Python-based SoCLib tools or a CPU cross-compiler. The included components use the LGPL. The externally built SystemC uses Apache-2.0. The example records hashes for all SystemC headers, libraries, and configuration commands it uses and checks for changed, missing, or added entries.

<a id="ngspiceとspice協調例"></a>

## ngspice and the SPICE co-simulation example

[SPICE and RTL example](../examples/local-spice-cosim/README.md) builds ngspice 47 from [Official Git repository](https://git.code.sf.net/p/ngspice/ngspice) as a shared library. [ngspice.json](ngspice.json) pins the version and flags. [Patch notes](patches/README.md) documents the initialization compatibility fix. It uses separate build output and caches from Icarus, Verilator, and SystemC.

On Linux, use the Autoconf, Automake, Libtool, Bison, Flex, C compiler, and make installations listed above. On macOS, install the Command Line Tools and Homebrew tools. Put the Homebrew Bison before the older system Bison on PATH.

```sh
brew install autoconf automake libtool bison flex
export PATH="$(brew --prefix bison)/bin:$(brew --prefix flex)/bin:$PATH"

python3 tools/setup_ngspice.py --jobs 2 --timeout 1800 --out artifacts/toolchains/ngspice
python3 tools/setup_ngspice.py --check artifacts/toolchains/ngspice/install \
  --out artifacts/ngspice-recheck
```

The `brew` command above is for macOS. On Linux, install the OS dependencies and run `setup_ngspice.py`. Repeat `--tool-bin` to add specific Bison, Flex, or other tool installations to the build PATH. Fetching the sources requires network access.

Setup verifies the source commit, patch, and contents before and after applying it, then builds a shared library without GUI, readline, CIDER, or OpenMP. XSPICE is enabled in the build. The exercise circuit uses a resistor, a capacitor, and an independent voltage source. The run does not require a PDK or the user's `.spiceinit`.

Use `install/bin/lsi-ngspice-config --prefix` to check the installation prefix and `--version` to check the configured build version. Diagnostics initialize the actual API, check that user configuration is suppressed, run an RC transient analysis, and compare it with the analytical solution. `install/share/lsi-ngspice/build.json` records the version, patch, and file hashes. Missing or modified files and unexpected additional target libraries fail the check.

Use `setup_environment.py --profile full --ngspice-home .../install` to include an existing installation in the full environment. Add `--tool-bin .../install/bin` to both `check_environment.py` and `run_regression.py`. For the standalone example, you can also use `--ngspice-config .../install/bin/lsi-ngspice-config`.

The ngspice binaries and licenses stay in the external output directory. Git does not track the binaries. [ngspice-47-LICENSE](patches/ngspice-47-LICENSE) preserves the Modified BSD notice for the compatibility patch, which includes original source code.

<a id="kirimasim-amsと混載シミュレーションの例"></a>

## kirimasim-ams and the mixed-signal example

[The SAR ADC closed through a SPICE circuit](../examples/local-ams-sar-adc/README.md) needs three projects built together: [kirimaspice](https://github.com/kurochan001/kirimaspice)'s C API, the [kirimasim-ams](https://github.com/kurochan001/kirimasim-ams) VPI bridge and the [kirimasim](https://github.com/kurochan001/kirimasim) executable. [kirimasim_ams.json](kirimasim_ams.json) pins the three commits that the pinned job of kirimasim-ams CI built and tested together when the example was added on 2026-12-05. That job has since moved to newer commits, as the example's [verification scope](../examples/local-ams-sar-adc/README.md#verification-scope-and-limitations) notes. Icarus Verilog is the repository's pinned build.

kirimaspice needs a C++23 compiler, CMake, Ninja and SuiteSparse (KLU). kirimasim also needs zlib and bzip2.

```sh
# Linux (Ubuntu 24.04)
sudo apt-get install -y cmake g++ ninja-build libsuitesparse-dev zlib1g-dev libbz2-dev
# macOS
brew install cmake ninja suite-sparse

python3 tools/setup_kirimasim_ams.py --jobs 4 --out artifacts/toolchains/kirimasim-ams
python3 tools/setup_kirimasim_ams.py --check artifacts/toolchains/kirimasim-ams/install \
  --out artifacts/kirimasim-ams-recheck
```

On macOS, setup passes Homebrew's prefix to CMake so that it finds SuiteSparse. Use `--cmake-prefix` to name another location. Fetching the sources requires network access. A release build of kirimasim can take 20 minutes or more on two cores.

Setup checks each fetched commit, builds kirimaspice's C API, kirimasim and the bridge, and copies the executable, the bridge, the library, the header and the three licenses into `install/`. `install/bin/lsi-kirimasim-ams-config --prefix` prints the installation directory and `--version` prints the three commits. `install/share/lsi-kirimasim-ams/build.json` records the SHA-256 of every file. A missing, changed or added file fails the check. The diagnostic runs kirimasim with the bridge on an RC circuit and compares the result with the exponential response.

The installation keeps the absolute paths of its libraries. Build it again instead of moving it. Add `--tool-bin .../install/bin` to `run_regression.py`, or put that directory on `PATH` for the example alone.

<a id="risc-vの公開の試験プログラム"></a>

## Public RISC-V test programs

[Public test program example](../examples/local-riscv-official-tests/README.md) downloads the pinned riscv-tests and riscv-test-env commit archives and checks their SHA-256 digests against [Pinned versions and hashes](../examples/local-riscv-official-tests/riscv_tests.json). The downloaded content stays under `artifacts/` and is not republished in the repository.

```sh
python3 examples/local-riscv-official-tests/setup_riscv_tests.py --out artifacts/toolchains/riscv-tests
```

The integrated runner uses this default location. If the downloads are missing, the example reports the setup command and exits with failure. The build uses the already required `llvm-mc` and a C compiler for preprocessing (clang, falling back to `cc`). A small linker supplied by the example handles placement and relocation without using an external linker. The LLVM version is unpinned. The run records the actual version in its evidence.
