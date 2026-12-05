# OpenTitan verification environment

[日本語](README.ja.md)

Example of reading the verification plan, common environment, RAL, comparison, coverage, and execution settings with the UART IP as the entry point. See also [External environment comparison](../../docs/method/open-source-dv-environments.md). This is **Reference example for reading and manual exercises** and is not a runner that simulates OpenTitan IP/SoC in the integrated nightly build.

## Reference revisions

- Repository: [lowRISC/opentitan](https://github.com/lowRISC/opentitan)
- Fixed commit: [`0f8469f729ce8e84993c9987f90af3589172c79d`](https://github.com/lowRISC/opentitan/tree/0f8469f729ce8e84993c9987f90af3589172c79d)
- Upstream guidance: [DV preparation](https://opentitan.org/book/doc/getting_started/setup_dv.html), [Verification methodology](https://opentitan.org/book/doc/contributing/dv/methodology/index.html)

## Read the common foundation from UART

| Suggested reading order | Fixed version files | What it checks |
| --- | --- | --- |
| 1. Plan | [uart_testplan.hjson](https://github.com/lowRISC/opentitan/blob/0f8469f729ce8e84993c9987f90af3589172c79d/hw/ip/uart/data/uart_testplan.hjson) | Testpoints such as smoke, parity, FIFO, and interrupts, and corresponding tests |
| 2. Execution settings | [uart_sim_cfg.hjson](https://github.com/lowRISC/opentitan/blob/0f8469f729ce8e84993c9987f90af3589172c79d/hw/ip/uart/dv/uart_sim_cfg.hjson) | Import of `uart_smoke` and sequences, common settings, and CSR tests |
| 3. Environment | [uart_env.sv](https://github.com/lowRISC/opentitan/blob/0f8469f729ce8e84993c9987f90af3589172c79d/hw/ip/uart/dv/env/uart_env.sv) | Inheritance of `cip_base_env`, agent, connection when `en_scb`, and virtual sequencer |
| 4. Comparison and reachability | [uart_scoreboard.sv](https://github.com/lowRISC/opentitan/blob/0f8469f729ce8e84993c9987f90af3589172c79d/hw/ip/uart/dv/env/uart_scoreboard.sv), [uart_env_cov.sv](https://github.com/lowRISC/opentitan/blob/0f8469f729ce8e84993c9987f90af3589172c79d/hw/ip/uart/dv/env/uart_env_cov.sv) | Observation of bus/UART, expected values, and collection of functional coverage |
| 5. Common components | [cip_base_env.sv](https://github.com/lowRISC/opentitan/blob/0f8469f729ce8e84993c9987f90af3589172c79d/hw/dv/sv/cip_lib/cip_base_env.sv) | Separate the RAL and common mechanisms from IP-specific processing |

For example, the planned `smoke`, the execution name `uart_smoke`, and `uart_smoke_vseq` are distinct identifiers. Link description, selection, implementation, and observation; do not assume mapping is complete merely because names are similar. Proceeding from [APB + UART tutorial](../local-apb-uart/README.md) makes it easier to trace register, data path, and interrupt responsibilities.

## Full DV and software execution paths

The executable forms in the upstream DV procedure are as follows. This is **Example of IP UVM not executed this time**. It requires the appropriate simulator and license, dependencies, generated files, and shared infrastructure to be in place.

```text
dvsim hw/ip/uart/dv/uart_sim_cfg.hjson -i uart_smoke --fixed-seed=1
```

The fixed version of [pyproject.toml](https://github.com/lowRISC/opentitan/blob/0f8469f729ce8e84993c9987f90af3589172c79d/pyproject.toml) specifies DVSim 1.52.0 as a dependency. Check the installation instructions for the version in use before relying on the older `util/dvsim/dvsim.py` layout. The path for executing software with Verilator is also selected separately from the IP UVM above.

<a id="商用ツールを使わない小演習"></a>

## A small exercise that does not use commercial tools

Use the actual upstream [Plan operation CLI](https://github.com/lowRISC/opentitan/blob/0f8469f729ce8e84993c9987f90af3589172c79d/util/testplantool/README.md). Perform CSV output and condition queries for the three testpoints, and automatically cross-check the output contents. **We did not run RTL, UVM, or the ISS. The testpoint count contributes neither to the number of passing tests nor to coverage.**

Verified with Python 3.13.15 on macOS arm64. The following are executed sequentially in the same shell from the root of this repository. `DV_TOUR_PYTHON` can specify the Python executable, and `DV_TOUR_DIR` can specify a new output destination. Because the final cross-check uses the standard library `tomllib`, Python 3.11 through 3.13 is required for this procedure.

### 1. Prepare a fixed version and a dedicated Python environment

```sh
set -e
dv_tour_dir="${DV_TOUR_DIR:-$PWD/artifacts/opentitan-testplan-tour}"
dv_tour_python="${DV_TOUR_PYTHON:-python3.13}"
test ! -e "$dv_tour_dir"
mkdir -p "$dv_tour_dir"
"$dv_tour_python" -c 'import sys; sys.exit(0 if (3, 11) <= sys.version_info[:2] < (3, 14) else "Python 3.11-3.13 required")'
git clone --depth 1 --filter=blob:none --sparse https://github.com/lowRISC/opentitan.git "$dv_tour_dir/opentitan"
git -C "$dv_tour_dir/opentitan" fetch --depth 1 origin 0f8469f729ce8e84993c9987f90af3589172c79d
git -C "$dv_tour_dir/opentitan" checkout --detach 0f8469f729ce8e84993c9987f90af3589172c79d
git -C "$dv_tour_dir/opentitan" sparse-checkout set util/testplantool
"$dv_tour_python" -m venv "$dv_tour_dir/python"
dv_tour_py="$dv_tour_dir/python/bin/python"
"$dv_tour_py" -m pip install --disable-pip-version-check --only-binary=:all: \
  --report "$dv_tour_dir/python-install.json" \
  click==8.4.2 hjson==3.1.0 mako==1.3.12 markupsafe==3.0.3
dv_tour_cli="$dv_tour_dir/opentitan/util/testplantool/testplantool.py"
"$dv_tour_py" "$dv_tour_cli" --help > "$dv_tour_dir/help.log"
```

Isolate and install only the dependencies for the small exercise. This is not a procedure for setting up the Python, RTL, and software execution environment for the entire OpenTitan project.

### 2. Try importing the plan, CSV, and condition queries

```sh
"$dv_tour_py" - "$dv_tour_dir" <<'PY'
import json
import sys
from pathlib import Path
b = Path(sys.argv[1]) / 'fixture'
b.mkdir()
(b / 'MODULE.bazel').write_text('')
def point(name, stage, states):
    return dict(name=name, desc='Tutorial metadata only; not an executed RTL test',
                stage=stage, si_stage='SV1' if stage == 'V1' else 'SV2',
                lc_states=states, tests=['tutorial_' + name],
                bazel=['//example:' + name + '_test'])
top = dict(name='tutorial_top', import_testplans=['child.hjson'], testpoints=[
    point('reset', 'V1', ['DEV', 'PROD']), point('irq', 'V2', ['DEV'])])
child = dict(name='tutorial_ip', import_testplans=[], testpoints=[
    point('bus_error', 'V1', ['DEV'])])
for name, data in [('top', top), ('child', child)]:
    (b / (name + '.hjson')).write_text(json.dumps(data, indent=2) + '\n')
PY
"$dv_tour_py" "$dv_tour_cli" export-csv "$dv_tour_dir/fixture/top.hjson" "$dv_tour_dir/plan.csv" > "$dv_tour_dir/export.log"
"$dv_tour_py" "$dv_tour_cli" query "$dv_tour_dir/fixture/top.hjson" \
  --stage '^V1$' --lc-state '^DEV$' --fields name,bazel > "$dv_tour_dir/selected.hjson"
"$dv_tour_py" "$dv_tour_cli" query "$dv_tour_dir/fixture/top.hjson" \
  --name '^irq$' --fields si_stage > "$dv_tour_dir/field-before.hjson"
```

`MODULE.bazel` is a marker to indicate the import criteria for this unique input to the tool. It does not run Bazel tests. The CSV yields three points, and the V1 and DEV query yields two points: `reset` and `bus_error`. `stage` and `si_stage` are different metadata.

### 3. Reproduce the field selection bug and fix it with a comparison copy

The confirmation version of `--fields si_stage` returns both `stage` and `si_stage` even with exit code 0. The CLI passes the string directly to the list API, causing `stage in "si_stage"` to be true. Here, the upstream checkout is not modified; instead, arguments are converted to a list in the copy.

```sh
"$dv_tour_py" - "$dv_tour_dir" <<'PY'
import shutil
import sys
from pathlib import Path
b = Path(sys.argv[1])
repo = b / 'opentitan'
fixed = b / 'testplantool-fixed'
shutil.copytree(repo / 'util/testplantool', fixed,
                ignore=shutil.ignore_patterns('__pycache__'))
for name in ('LICENSE', 'NOTICE'):
    shutil.copyfile(repo / name, fixed / name)
p = fixed / 'cli.py'
text = p.read_text()
needle = '    tp = Testplan.from_top(Path(input_file))\n    tp = tp.filter_testpoints('
replacement = ('    selected_fields = None if fields is None else [f.strip() for f in fields.split(",")]\n'
               + needle)
if text.count(needle) != 1 or text.count('    ).filter_fields(fields)') != 1:
    raise RuntimeError('upstream patch context differs')
text = text.replace(needle, replacement, 1)
text = text.replace('    ).filter_fields(fields)', '    ).filter_fields(selected_fields)')
p.write_text(text)
PY
"$dv_tour_py" "$dv_tour_dir/testplantool-fixed/testplantool.py" query \
  "$dv_tour_dir/fixture/top.hjson" --name '^irq$' --fields si_stage > "$dv_tour_dir/field-after.hjson"
"$dv_tour_py" - "$dv_tour_dir" <<'PY'
import csv
import hashlib
import json
import subprocess
import sys
import tomllib
from pathlib import Path
import hjson
def require(condition, message):
    if not condition:
        raise RuntimeError(message)
b = Path(sys.argv[1])
with (b / 'plan.csv').open() as f:
    rows = list(csv.DictReader(f))
require(len(rows) == 3 and {r['name'] for r in rows} == {'reset', 'irq', 'bus_error'},
        'CSV testpoints differ')
require({r['ip'] for r in rows} == {'tutorial_top', 'tutorial_ip'}, 'CSV import origins differ')
selected = hjson.loads((b / 'selected.hjson').read_text())
require(len(selected) == 2 and {r['name'] for r in selected} == {'reset', 'bus_error'},
        'query count or names differ')
require(all(set(r) == {'name', 'bazel'} for r in selected), 'query fields differ')
before = hjson.loads((b / 'field-before.hjson').read_text())
after = hjson.loads((b / 'field-after.hjson').read_text())
require(before == [dict(stage='V2', si_stage='SV2')], 'field bug was not reproduced')
require(after == [dict(si_stage='SV2')], 'field fix differs')
repo = b / 'opentitan'
commit = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], text=True).strip()
require(commit == '0f8469f729ce8e84993c9987f90af3589172c79d', 'upstream commit differs')
lock = tomllib.loads((repo / 'uv.lock').read_text())
packages = {p['name']: p for p in lock['package'] if 'version' in p}
install = json.loads((b / 'python-install.json').read_text())
expected = {'click': '8.4.2', 'hjson': '3.1.0', 'mako': '1.3.12', 'markupsafe': '3.0.3'}
require(len(install['install']) == len(expected) and
        {r['metadata']['name'].lower() for r in install['install']} == set(expected),
        'installed package inventory differs')
for row in install['install']:
    p = packages[row['metadata']['name'].lower()]
    require(p['version'] == row['metadata']['version'] == expected[p['name']],
            'installed package version differs')
    allowed = {w['hash'] for w in p.get('wheels', [])}
    if 'sdist' in p:
        allowed.add(p['sdist']['hash'])
    require('sha256:' + row['download_info']['archive_info']['hashes']['sha256'] in allowed,
            'download hash differs from upstream lock')
paths = ['opentitan/util/testplantool/cli.py', 'testplantool-fixed/cli.py']
hashes = {p: hashlib.sha256((b / p).read_bytes()).hexdigest() for p in paths}
require(hashes[paths[0]] == '10f93df5d698778e86f529ca34ddad34f7dc56c37852b744d2c716136fee51d6',
        'original CLI hash differs')
require(hashes[paths[1]] == 'c25904043ed05275c458a52ddb1e471b7c5e6c1350f86490fb9794bdd0c07079',
        'fixed CLI hash differs')
summary = dict(success=True, upstream_commit=commit, csv_rows=len(rows), selected_rows=len(selected),
               field_bug_reproduced=True, field_fix_verified=True, source_sha256=hashes,
               scope='Metadata CLI only; no RTL, UVM, ISS or chip simulation')
(b / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2))
PY
```

The final cross-check verifies not only the score but also the name, import source, selected fields, results before and after the fix, the fetched version, the CLI hash, the dependency package, and the download hash of the upstream `uv.lock`.

Duplicate query results, as well as empty, missing, or duplicate dependency records, are also rejected. The pass/fail determination does not depend on `assert` statements that are invalidated by Python optimizations.

The copy retains the upstream copyright notice and LICENSE and NOTICE files. The affected files in the upstream-derived example use Apache-2.0. This change does not add this repository's LLVM exception to them. This record describes a local fix. It was neither submitted nor incorporated upstream.

## Things confirmed and not executed

Obtained the fixed version, reviewed the UART plan and code, and confirmed the small exercise of the planning tool mentioned above. The extraction results of custom testpoints, actual test results, functional coverage, and the OpenTitan verification stage are handled separately.

Full UVM for IP/SoC, software execution with Verilator, coverage closure, and sign-off were not executed this time. The integrated nightly run excludes this exercise from its 229 registry entries and 195 root jobs.
