# PicoRV32 and a hands-on exercise with Icarus

[日本語](README.ja.md)

This is an example of reading the native memory interface of a small CPU, a simple program, and actual acceptance, data comparison, and termination judgment. Following [External DV comparison](../../docs/method/open-source-dv-environments.md), use this as a starting point before exploring the larger Ibex, CV32-family, and CVA6 environments.

## Referenced version and reading order

- Repository: [YosysHQ/picorv32](https://github.com/YosysHQ/picorv32)
- Fixed commit: [`ef203c2b0a3fb793280f5114941416c425c5b461`](https://github.com/YosysHQ/picorv32/tree/ef203c2b0a3fb793280f5114941416c425c5b461)
- The GitHub state confirmed on 2026-11-03 is archived. Here, a fixed version is referenced for learning purposes.

| File | Key points for reading |
| --- | --- |
| [README.md](https://github.com/YosysHQ/picorv32/blob/ef203c2b0a3fb793280f5114941416c425c5b461/README.md) | Differences in paths for native, AXI4-Lite, and Wishbone, PCPI, configuration, and testing |
| [picorv32.v](https://github.com/YosysHQ/picorv32/blob/ef203c2b0a3fb793280f5114941416c425c5b461/picorv32.v) | Selected top-level ports and configuration, requests, responses, and traps |
| [testbench_ez.v](https://github.com/YosysHQ/picorv32/blob/ef203c2b0a3fb793280f5114941416c425c5b461/testbench_ez.v) | A six-instruction loop needs no external firmware. RAM responds to requests and the loop increments the value at address 1020. |
| [Makefile](https://github.com/YosysHQ/picorv32/blob/ef203c2b0a3fb793280f5114941416c425c5b461/Makefile) | `test_ez` and another test group that uses an external toolchain and firmware |

<a id="小演習表示を自動判定へつなぐ"></a>

## Small exercise: connect the display to automatic judgment

The upstream `test_ez` is a simple execution display example that ends after 1000 cycles An exit code of 0 alone is not enough to confirm whether the displayed data is as expected

This exercise adds a monitor and a timeout check to a copy of the testbench while keeping the upstream CPU intact. Count accepted data transfers and check their order and values. The expected trace contains eight stores with all byte enables asserted and values 0 through 7, together with seven corresponding loads. This data count excludes requests merely presented before acceptance and all instruction fetches.

| Run the example | Conditions given to the TB copy | Expected judgment |
| --- | --- | --- |
| Normal | Program that increments by one and normal memory response | The values and order of 8 stores and 7 loads match, and `PICOTOUR_PASS` |
| Increment error | Change the program increment to 2 | Detect `PICOTOUR_DATA` and fail |
| Response stop | Stop memory responses | Detect `PICOTOUR_TIMEOUT` and fail |

The Python script below also confirms that negative cases failed for the expected reasons. Do not treat build failures or unrelated abnormal terminations as successful control checks.

Prepare Python 3.10 or later, Git, make, and Icarus `iverilog`・`vvp` in PATH, and execute from the root of this repository in the same shell. Do not use additional Python packages or the RISC-V compiler. The procedures described were verified with Python 3.13.15, macOS arm64, and Icarus Verilog 14 series.

### 1. Fetch the pinned revision into a fresh directory

```sh
set -e
pico_tour_dir="${PICO_TOUR_DIR:-$PWD/artifacts/picorv32-tour}"
test ! -e "$pico_tour_dir"
mkdir -p "$pico_tour_dir"
git clone --depth 1 --sparse https://github.com/YosysHQ/picorv32.git "$pico_tour_dir/picorv32"
git -C "$pico_tour_dir/picorv32" fetch --depth 1 origin ef203c2b0a3fb793280f5114941416c425c5b461
git -C "$pico_tour_dir/picorv32" checkout --detach ef203c2b0a3fb793280f5114941416c425c5b461
```

### 2. Run the upstream simple testbench

```sh
make -C "$pico_tour_dir/picorv32" test_ez > "$pico_tour_dir/native-ez.log" 2>&1
```

Save the original execution display to the log. Distinguish between the completion of this command and the next independent data comparison.

### 3. Cross-check normal, different program, and response halt.

```sh
"${PICO_TOUR_PYTHON:-python3}" - "$pico_tour_dir" <<'PY'
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

base = Path(sys.argv[1]).resolve()
repo = base / 'picorv32'
out = base / 'checked'
out.mkdir()
pin = 'ef203c2b0a3fb793280f5114941416c425c5b461'
require(subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], text=True).strip() == pin,
        'upstream commit differs')
iverilog, vvp = shutil.which('iverilog'), shutil.which('vvp')
require(iverilog and vvp, 'Icarus tools not found')
original = (repo / 'testbench_ez.v').read_text()
require(original.count('$finish;') == 1, 'unexpected TB finish pattern')
checked = original.replace('$finish;', '$fatal(1, "PICOTOUR_TIMEOUT");')
monitor = '''`timescale 1ns/1ps
module tutorial_checks;
  integer stores = 0, loads = 0;
  always @(posedge testbench.clk) if (testbench.resetn) begin
    if (testbench.trap !== 1'b0) $fatal(1, "PICOTOUR_TRAP");
    if (testbench.mem_valid && testbench.mem_ready && !testbench.mem_instr) begin
      if (testbench.mem_addr !== 32'd1020) $fatal(1, "PICOTOUR_ADDRESS");
      if (testbench.mem_wstrb !== 4'b0000) begin
        if (testbench.mem_wstrb !== 4'hf || testbench.mem_wdata !== stores || stores != loads)
          $fatal(1, "PICOTOUR_DATA stores=%0d actual=%h", stores, testbench.mem_wdata);
        stores = stores + 1;
        if (stores == 8) begin
          if (loads != 7) $fatal(1, "PICOTOUR_COUNT");
          $display("PICOTOUR_PASS stores=8 loads=7");
          $finish;
        end
      end else begin
        if (stores != loads + 1 || testbench.mem_rdata !== (stores - 1))
          $fatal(1, "PICOTOUR_LOAD");
        loads = loads + 1;
      end
    end
  end
endmodule
'''
require(checked.count("32'h 00110113") == 1, 'unexpected increment instruction')
require(checked.count('mem_ready <= 1;') == 1, 'unexpected memory response pattern')
variants = [
    ('normal', checked, 0, 'PICOTOUR_PASS stores=8 loads=7'),
    ('wrong-program', checked.replace("32'h 00110113", "32'h 00210113"), 1, 'PICOTOUR_DATA'),
    ('no-response', checked.replace('mem_ready <= 1;', 'mem_ready <= 0;'), 1, 'PICOTOUR_TIMEOUT'),
]
results = []
for name, tb, expected_failure, label in variants:
    d = out / name
    d.mkdir()
    (d / 'testbench.v').write_text(tb)
    (d / 'monitor.sv').write_text(monitor)
    build = [iverilog, '-g2012', '-s', 'testbench', '-s', 'tutorial_checks',
             '-o', str(d / 'sim.vvp'), str(repo / 'picorv32.v'),
             str(d / 'testbench.v'), str(d / 'monitor.sv')]
    compiled = subprocess.run(build, cwd=d, text=True, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, timeout=30)
    (d / 'build.log').write_text(compiled.stdout)
    require(compiled.returncode == 0, f'{name}: build failed: {compiled.stdout}')
    command = [vvp, '-N', str(d / 'sim.vvp')]
    run = subprocess.run(command, cwd=d, text=True, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, timeout=30)
    (d / 'simulation.log').write_text(run.stdout)
    require(label in run.stdout, f'{name}: missing expected label {label}')
    require((run.returncode != 0) == bool(expected_failure),
            f'{name}: unexpected simulation returncode {run.returncode}')
    if expected_failure:
        require('PICOTOUR_PASS' not in run.stdout, f'{name}: false success in negative control')
    else:
        require(run.stdout.count(label) == 1 and 'FATAL' not in run.stdout,
                f'{name}: invalid normal completion')
    results.append(dict(case=name, expected_label=label, returncode=run.returncode,
                        build_command=build, command=command))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
source_hashes = {p: sha(repo / p) for p in ['picorv32.v', 'testbench_ez.v', 'Makefile', 'COPYING']}
for tool in [iverilog, vvp]:
    version = subprocess.run([tool, '-V'], text=True, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, timeout=10)
    (out / (Path(tool).name + '-version.log')).write_text(version.stdout)
require((repo / 'testbench_ez.v').read_text() == original, 'upstream TB changed')
require(not subprocess.check_output(['git', '-C', str(repo), 'status', '--porcelain'], text=True),
        'upstream worktree changed')
summary = dict(success=True, upstream_commit=pin, python=sys.version,
               source_sha256=source_hashes, stores=8, loads=7, checked_cases=results,
               scope='Native-bus increment program only; no full ISA, ISS, UVM or formal proof')
(base / 'pico-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(dict(success=True, checked_cases=3, stores=8, loads=7)))
PY
```

The normal case ends with `PICOTOUR_PASS stores=8 loads=7` only when values, order, and count are satisfied. Treat traps and data mismatches as failures. The following two are negative examples to verify the judgment process.

- **wrong-program**: Use a program that changes addition from +1 to +2, and require `PICOTOUR_DATA`, non-zero exit, and no success display. Do not count this for detecting CPU RTL mutations or unknown defects.
- **no-response**: Stops memory responses and requires `PICOTOUR_TIMEOUT`, non-zero exit, and no success display. A stalled response from the environment does not by itself establish a functional defect in the CPU.

Build failures or Python-side timeouts do not convert to success for the intended negative cases. Saves build and execution logs, commands, tool versions, SHA-256 of upstream files, fixed commits, and the three judgments for each case. Does not overwrite existing output destinations and also verifies the cleanliness of the original Git checkout.

Python-side pass/fail is checked with explicit conditional branching. Python `assert` statements are invalidated by `-O` or `PYTHONOPTIMIZE`, so they are not used for operational judgments that reject build failures or missing results.

## Scope of verification and examples for proceeding to the next step

This is a manual exercise using a small incremental program on the native bus. Full ISA, IRQ, PCPI, AXI4-Lite/Wishbone, ISS comparison, formal verification, and coverage closure are not performed this time. Distinguish from the results of full UVM DV verification.

Keep the [COPYING](https://github.com/YosysHQ/picorv32/blob/ef203c2b0a3fb793280f5114941416c425c5b461/COPYING) in the CPU core and the public domain notice at the beginning of the simple testbench as is. Upstream source and generated binaries stay outside this repository. The exercise is separate from the integrated nightly run’s 228 registry entries and 194 root jobs.

Proceed to [Small RISC-V ISS comparison](../local-riscv-iss/README.md), [CV32 series](../reference-core-v-verif/README.md), and [Automating manual verification assertions](../../docs/method/assertion-based-regression.md), adding broader requirements, configurations, and pass/fail conditions.
