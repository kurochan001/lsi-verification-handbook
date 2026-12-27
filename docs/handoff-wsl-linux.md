# Handoff guide for verification on Linux under WSL

[日本語](handoff-wsl-linux.ja.md)

Performed [Review of the entire repository](../PROVENANCE.md#repository-review-20261107) on 2026-11-07, and merged fixes up to `05e957f` into main. At that point, verification of all cases was run locally only on macOS arm64, and execution on Linux was left to GitHub Actions on Ubuntu 24.04. This document provides the procedure to redo the same verification on WSL Linux. Both humans and Claude Code can proceed in order from the top.

**This procedure was written on macOS and first executed on WSL2 Ubuntu 24.04 on 2026-11-07.** [Results and sections corrected from the procedure](../PROVENANCE.md#wsl-linux-check-20261107) have been recorded. Retry in a different environment; if there is a discrepancy, fix it and record the changes along with the results.

## What to check

| Item | Reasons unknown in CI |
| --- | --- |
| All tools can be built from a clean environment following the procedure. | CI often restores build results from cache. |
| Documentation checks, all self-tests, and the smoke and nightly runs for every example produce the same results as on macOS. | Check if the same results are obtained in CI and other Linux environments. |
| Smoke tests pass for the examples automatically selected for Icarus in kirimasim (80 examples and 107 configurations as of 2026-11-07). | CI runs the latest version. Here, use the same version as the macOS record and compare only the OS differences. |

[CI status](#ci-status) will be checked separately.

## 1. Prepare WSL

Use Ubuntu 24.04 (x86-64) for WSL2. It is the same version as CI. The pinned OSS CAD Suite provides only an x64 Linux build, so the full set of examples cannot run under this setup on Windows on Arm.

Execute the following in PowerShell.

```powershell
wsl --install -d Ubuntu-24.04
```

If a distro with the same name already exists, verify that it does not have development tools installed, and use it. Avoid using the distro used for development. A different compiler or Verilator version, or an environment variable such as `VERILATOR_ROOT`, can affect the result. This run does not establish that the build works in a clean environment.

To prevent Windows-side commands from mixing into the Linux PATH, append the following to `/etc/wsl.conf`. Leave existing `[boot]`, etc., as is. Run `wsl --terminate Ubuntu-24.04` in PowerShell, then reopen. `wsl --shutdown` also stops other distros.

```ini
[interop]
appendWindowsPath=false
```

Perform work in the Linux-side home directory. Under `/mnt/c`, the executable bit, symbolic links, and case sensitivity change, causing fixed-version matching to fail.

Verify with the following.

```sh
uname -m                      # x86_64
. /etc/os-release; echo "$VERSION_ID"   # 24.04
nproc; free -h; df -h ~       # Aim for at least 50 GB of free disk space.
```

The disk space estimate is based on WSL actual measurements. The usage at the end, including the OS, was 47 GB. The breakdown is: OSS CAD Suite 3.2 GB, native tools 2.9 GB, kirimasim build 8.9 GB, smoke output 12 GB, nightly output 15 GB, and kirimasim output 915 MB. Re-execution increases the usage by that amount.

Perform long executions within tmux, and do not put Windows to sleep during execution.

## 2. Install OS packages and Python and Node.js

The packages are those in the CI list, plus Git, curl, tmux, and `libbz2-dev` required by kirimasim.

```sh
sudo apt-get update
sudo apt-get install -y autoconf automake bison cmake flex g++ gcc gperf help2man \
  libeigen3-dev libfl-dev libtool llvm make ninja-build perl tcl-dev zlib1g-dev swig \
  git curl tmux libbz2-dev
```

All examples require Python 3.13 or later, and documentation checks require Node.js 22.22.2 or later in the 22 series, 24.15.0 or later in the 24 series, or 26 or later. The defaults for Ubuntu 24.04 are Python 3.12 and Node.js 18, so install them separately. Python uses the uv distribution used for macOS execution. Shared libraries loaded by cocotb are also included.

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
source "$HOME/.local/bin/env"
uv python install 3.13

curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash
source "$HOME/.nvm/nvm.sh"
nvm install 24

command -v git node npm       # None of them must start with /mnt/c
```

## 3. Obtain the repository

```sh
cd ~
git clone -c core.autocrlf=false https://github.com/kurochan001/lsi-verification-handbook.git
cd lsi-verification-handbook
git log -2 --oneline
```

This repository does not contain `.gitattributes`. If line endings change to CRLF, they will no longer match the fixed hash. Do not use the working tree obtained via Git on Windows.

Do not bring over macOS `artifacts/`. Outside Git management, both the tools and the evidence are for macOS.

## 4. Build the tools

The procedure is the same up to CI `Prepare and diagnose full environment`. See [Prepare the environment](../tools/ENVIRONMENT.md). `--out` specifies a new location each time. If it fails, retry with a different `--out`.

```sh
PY="$(uv python find 3.13)"
J=2     # For the first run, use the same two parallel jobs as CI.

"$PY" tools/build_native.py --profile full --jobs "$J" --out artifacts/toolchains/native
"$PY" tools/setup_oss_cad.py --out artifacts/toolchains/oss
"$PY" tools/setup_ngspice.py --jobs "$J" --out artifacts/toolchains/ngspice
"$PY" examples/local-riscv-official-tests/setup_riscv_tests.py --out artifacts/toolchains/riscv-tests
"$PY" tools/setup_environment.py --profile full \
  --tool-bin "$PWD/artifacts/toolchains/native/install/bin" \
  --oss-home "$PWD/artifacts/toolchains/oss/oss-cad-suite" \
  --ngspice-home "$PWD/artifacts/toolchains/ngspice/install" \
  --out artifacts/toolchains/full

artifacts/toolchains/full/python/bin/cocotb-config --libpython   # The libpython path must be output.
```

Building the native tools took about 10 minutes on WSL (32 logical CPUs, 2 parallel jobs). Building Verilator, OpenSTA, and SystemC from source may take longer on some machines. The upper limit for each stage is 1800 seconds by default. If insufficient, extend with `--timeout`.

Even if the environment diagnosis passes, it does not mean the circuit verification has passed.

Do not directly launch the Python bundled with OSS CAD Suite. If `.pyc` files increase, matching with the fixed version fails. This occurred once during review. When in doubt, you can verify with `"$PY" tools/setup_oss_cad.py --check artifacts/toolchains/oss/oss-cad-suite`.

## 5. Execute verification

The leading variable is used in all commands in this section and the next section. Redefine when opening a new shell.

```sh
J=2
T="$PWD/artifacts/toolchains"
R="$PWD/artifacts/wsl-check"     # Use a different name when re-executing.
PYF="$T/full/python/bin/python"
ARGS=(--job-timeout 10800 --command-timeout 60 --formal-timeout 1800
      --child-timeout 7200 --build-timeout 600
      --python "$PYF" --formal-python "$T/full/formal/bin/python"
      --rdl-python "$PYF" --cocotb-python "$PYF"
      --uvm-home "$T/full/uvm/1800.2-2020.3.2"
      --oss-home "$T/oss/oss-cad-suite"
      --tool-bin "$T/native/install/bin"
      --tool-bin "$T/full/formal/bin"
      --tool-bin "$T/ngspice/install/bin")

# Documentation checks
"$PYF" tools/check_docs.py --out "$R/docs"

# All self-tests. Limit PATH changes to this command only.
( export PATH="$T/native/install/bin:$T/full/formal/bin:$T/ngspice/install/bin:$PATH"
  export COCOTB_PYTHON="$PYF"
  "$PYF" tools/run_selftests.py --jobs "$J" --timeout 600 --out "$R/selftests" )

# All examples. Check only the tools first.
"$PYF" tools/run_regression.py --profile nightly --check-tools "${ARGS[@]}" --out "$R/preflight"
"$PYF" tools/run_regression.py --profile smoke --jobs "$J" "${ARGS[@]}" --out "$R/smoke"
"$PYF" tools/run_regression.py --profile nightly --jobs "$J" "${ARGS[@]}" --out "$R/nightly"

# Audit the saved results.
"$PYF" tools/regression_report.py --plan "$R/smoke/manifest.json" --campaign "$R/smoke" --out "$R/smoke-report"
"$PYF" tools/regression_report.py --plan "$R/nightly/manifest.json" --campaign "$R/nightly" --out "$R/nightly-report"
```

Build kirimasim from the same commit used on macOS. The initial `cmake` acquisition obtains a fixed version of slang, etc.

```sh
git clone https://github.com/kurochan001/kirimasim.git ~/kirimasim
git -C ~/kirimasim checkout 97d5b0001e7ca759ae8f928c6217690a119d1700
( cd ~/kirimasim && cmake --preset dev && cmake --build --preset dev )

"$PYF" tools/run_kirimasim_examples.py \
  --kirimasim ~/kirimasim/build/dev/src/driver/kirimasim \
  --profile smoke --seed 17 --jobs "$J" \
  --command-timeout 60 --job-timeout 900 --out "$R/kirimasim"
```

Execution time varies significantly by machine. On WSL (32 logical CPUs, 2 parallel), self-tests took about 2 minutes, smoke tests about 18 minutes, nightly tests about 21 minutes, kirimasim build about 3 minutes, and execution about 12 minutes. On CI with 2 parallel, self-tests took about 4 minutes and nightly tests about 49 minutes (2026-11-05, before this fix). On macOS, running all examples with six parallel jobs took about 6 minutes for smoke, 7 minutes for nightly, 1 minute for self-tests, and 3 minutes for kirimasim.

## 6. Read the results

```sh
"$PYF" - "$R" <<'PY'
import json, sys
from pathlib import Path
load = lambda name: json.loads((Path(sys.argv[1]) / name).read_text())
for name in ('docs', 'selftests', 'smoke', 'nightly'):
    s = load(name + '/summary.json')
    print(name, 'success', s['success'], 'complete', s['complete'],
          sum(r.get('success', r.get('status') == 'pass') for r in s['results']), '/', s['planned'])
t = load('selftests/tests.json')
print('selftests groups', t['groups'], 'tests', t['tests'])
k = load('kirimasim/summary.json')
print('kirimasim success', k['success'], k['passed'], '/', k['planned'], k['native'], k['returncodes'])
PY
```

The macOS results are as follows. The counts should not depend on the OS; if they differ, investigate the cause. The table shows values as of 2026-11-07 `05e957f`. Examples were added afterward, so the count increases in the current main. As of 2026-12-06, the plan is 1,245 document checks, 222 self-test groups and 2,562 items, 195 jobs for all examples, and 166 kirimasim configurations, plus 13 jobs in the kirimasim `uvm` suite. When comparing, use the [Provenance and revision history](../PROVENANCE.md) record of the same commit.

| Checks | macOS results |
| --- | --- |
| Documentation checks | All 461 checks passed (including this document) |
| Self-tests | 134 groups, 1,319 items, no skips (`summary.json` plans 136 checks) |
| All examples smoke | 108 / 108 |
| Nightly full regression | 108 / 108 |
| kirimasim | 107 / 107. 938 lowering runs, 2,371 simulation runs, exit code 0 for 2,499 of all launches (including lowering) and 810 for exit code 1, 0 abnormal terminations |

Verify that both `success` and `complete` are true. Exit code 0 alone is insufficient for a pass.

Even with a passing result, the next step changes. Not a problem.

- Paths for tools and libraries. ngspice becomes `libngspice.so`.
- Hash of the OSS CAD Suite. The value for Linux x64 is fixed to [`oss_cad.json`](../tools/oss_cad.json).
- Compiler warnings and execution time.

## 7. When it fails

Do not pass by reducing the number of plan items, checks, and time limits. Do not replace failures with re-execution results. Perform re-execution with a different `--out`, and if you pass multiple `--campaign` to [Run history report](../tools/REPORTING.md), you can make a determination while leaving the initial failure intact.

First, verify whether the CI for the same commit has passed. If CI also fails, the issue is likely with the repository; if CI passes, investigate differences in the WSL environment.

| Symptom | Possible causes |
| --- | --- |
| `unsupported OSS CAD platform: linux-arm64` | Arm-based Windows. No fixed version is available, so this range cannot be executed. |
| The `inventory` in OSS CAD Suite fails. | Working under `/mnt/c`. Launched the bundled Python directly. |
| Patch, generator output, and lint hash do not match | Line endings are CRLF |
| Path errors occur in `npm` or Node.js for `/mnt/c` | Windows-side commands are being used |
| libpython not found in `local-cocotb` | venv created from Python without shared libraries |
| Compiler crashes with `Killed` | Out of memory Lower `--jobs`, or increase `memory` in the Windows-side `.wslconfig` |
| A 60-second timeout occurs in some examples | The number of parallel jobs may be too high Lower `--jobs`, re-run with a different `--out`, and record both |
| Failure of `stale source`, `campaign source changed`, and `source-freshness` | The working tree was modified during execution |

If only kirimasim fails, run the same example with Icarus as well If Icarus passes and kirimasim has `events/` issues such as unimplemented features or abnormal termination, the difference lies on the kirimasim side Record Linux-specific results and verify the cause before fixing the testbench.

## 8. Record results

Add a new section to [`PROVENANCE.md`](../PROVENANCE.md). Do not rewrite past sections. Write the following.

- The date and the verified commit.
- The WSL version, Ubuntu version, number of CPUs and memory, and the versions of GCC, Python, and Node.js.
- The differences between the output of Section 6 and the macOS results.
- Failed attempts and their causes. Items fixed from this procedure.

The evidence for `artifacts/` is outside Git management, so it remains on that machine.

<a id="ciの状態"></a>

## CI status

The Quality and Affected (`42285207844`) for `05e957f` passed. Affected ran smoke for all 108 of 108 examples, using `6e87b32` as the baseline. For the `b18e36b` with documentation only, the baseline was `05e957f`, and there were 0 circuits.

For `0dd92f8`, Nightly (`42310539185`) passed all self-tests and all 108/108 nightly tests, and Kirimasim latest (`42308647137`) passed 107/107 with `b279f56275cd`.

For `d22ce24` Nightly, the formal verification tests failed 3 times because `yosys` on PATH could not be found (`42418277397`, `42529177368`, `42737039795`). In the corrected `db8e657`, the regularly executed Nightly (`42923645700`) passed. The regularly executed Kirimasim latest passed all four runs up to 2026-11-11 (latest is `42927683689`, kirimasim `7de185f776a1`). See [Record template](../PROVENANCE.md#nightly-formal-fix-20261110).

The Nightly runs on 2026-11-27 and 11-28 failed due to environment preparation. In the Kirimasim latest log for 11-28, the result of fetching the official UVM archive did not match the fixed SHA-256 ([Record template](../PROVENANCE.md#review-interrupt-lin-20261129)). Until a correct archive can be obtained from the source, pass the locally obtained archive using `setup_environment.py --uvm-archive`.

The current state will be verified with the following.

```sh
gh run list --workflow nightly.yml --limit 3
gh run list --workflow kirimasim.yml --limit 3
```

<a id="作業の約束"></a>

## Work commitments

Claude Code's memory is not carried over to another machine, so it is written here. Claude Code also places the same key commitments at the top of [CLAUDE.md](../CLAUDE.md), which it reads first during work.

- Reporting is conducted in Japanese.
- Push is performed only when instructed to "commit and push to main". Do not create branches or pull requests; push directly to main.
- It is acceptable to commit locally without pushing during the middle of a long task.
- push requires `gh auth login` and `gh auth setup-git`.
- If a bug suspected to be in kirimasim is found, issue a Bug Issue with [kirimasim template](https://github.com/kurochan001/kirimasim/blob/main/.github/ISSUE_TEMPLATE/bug_report.yml) without waiting for confirmation and report the number. First, verify there is no overlap with existing Issues, reproduce the minimal example with the latest `main`, and confirm it is not a testbench-side race condition. Following the template submission policy, do not include outputs from commercial simulators, the standard text, or private paths.
- For work involving kirimasim, check the UVM verification results at the top of the Kirimasim latest Summary, and if progressing, propose [Running the UVM examples](case-study-kirimasim/README.md#when-kirimasim-supports-uvm). There are no notifications such as emails. The adapter's `uvm` suite runs the UVM examples. On 2026-12-27, kirimasim 0.7.4 on macOS passed [10 of 13 jobs](case-study-kirimasim/results.md#uvm-examples) with the pinned UVM library. The other three need the names of covergroup bins (kirimasim #205). With a local build of a later commit, which writes these names, [all 13 passed](../PROVENANCE.md#kirimasim-uvm-bins-20261227). The daily run on Linux reports this suite at the end of its Summary, with the differences from the record.

[Unresolved review items](../PROVENANCE.md#repository-review-20261107) is excluded from the scope of this verification.
