"""Pinned kirimasim-ams installation: provenance, and a real RC run through the bridge.

The installation holds kirimasim, the kirimasim-ams VPI bridge and kirimaspice's C API, each
built from the commit in kirimasim_ams.json. bin/lsi-kirimasim-ams-config prints where it is.
"""
import hashlib
import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
CONFIG = HERE / 'kirimasim_ams.json'
MARKER = Path('share/lsi-kirimasim-ams/build.json')
PROJECTS = ('kirimaspice', 'kirimasim', 'kirimasim-ams')
SUFFIX = '.dylib' if sys.platform == 'darwin' else '.so'


def spec():
    value = json.loads(CONFIG.read_text())
    if any(len(value[name]['commit']) != 40 for name in PROJECTS):
        raise ValueError('kirimasim-ams commits must be full')
    return value


def digest(path):
    sha = hashlib.sha256()
    with open(path, 'rb') as stream:
        while block := stream.read(1 << 20):
            sha.update(block)
    return sha.hexdigest()


def version_text():
    config = spec()
    return ' '.join(f'{name} {config[name]["commit"][:12]}' for name in PROJECTS)


def paths(home):
    home = Path(home).resolve()
    return dict(kirimasim=home / 'bin/kirimasim', plugin=home / 'lib/kirimasim_ams.vpi',
                config=home / 'bin/lsi-kirimasim-ams-config',
                header=home / 'include/kirimaspice/transient.h')


def files(home):
    home = Path(home).resolve()
    found = [*paths(home).values(), *sorted((home / 'lib').glob('libkirimaspice_c*')),
             *[home / 'share/lsi-kirimasim-ams' / f'LICENSE-{name}' for name in PROJECTS]]
    if (len(found) < 8 or any(not p.is_file() or not p.resolve().is_relative_to(home) for p in found)
            or not any(p.name.endswith(SUFFIX) for p in found)):
        raise ValueError('incomplete or external kirimasim-ams installation')
    return {str(p.relative_to(home)): digest(p) for p in found}


def record_install(home, sources):
    """Write the config command, copy the licences and record every file's SHA-256."""
    home = Path(home).resolve()
    config = spec()
    command = paths(home)['config']
    command.parent.mkdir(parents=True, exist_ok=True)
    command.write_text('#!/usr/bin/env python3\nfrom pathlib import Path\nimport sys\n'
                       'root = Path(__file__).resolve().parents[1]\n'
                       'if sys.argv[1:] == ["--prefix"]: print(root)\n'
                       f'elif sys.argv[1:] == ["--version"]: print({version_text()!r})\n'
                       'else: raise SystemExit("use --prefix or --version")\n')
    command.chmod(0o755)
    marker = home / MARKER
    marker.parent.mkdir(parents=True, exist_ok=True)
    for name in PROJECTS:
        shutil.copyfile(Path(sources[name]) / config[name]['license'],
                        marker.parent / f'LICENSE-{name}')
    marker.write_text(json.dumps(dict(spec=config, sha256=files(home)), indent=2) + '\n')
    return snapshot(home)


def snapshot(home):
    home = Path(home).resolve()
    marker = home / MARKER
    record = json.loads(marker.read_text())
    observed = files(home)
    if record.get('spec') != spec() or record.get('sha256') != observed:
        raise ValueError('kirimasim-ams installation differs from the pinned build record')
    return dict(root=str(home), commits={name: spec()[name]['commit'] for name in PROJECTS},
                kirimasim=str(paths(home)['kirimasim']), plugin=str(paths(home)['plugin']),
                sha256={**observed, str(MARKER): digest(marker)})


def verify(record):
    current = snapshot(record['root'])
    if current != record:
        raise ValueError('kirimasim-ams installation changed')
    return current


PROBE_SV = '''`timescale 1ps/1ps
module probe_tb;
    real drive = 0.0, cap = 0.0;
    real last_v = 0.0;
    integer last_t = 0;
    always @(cap) begin last_v = cap; last_t = $time; end
    initial begin
        #1000 drive = 1.0;
        #5000 $display("PROBE_LAST %0d %h", last_t, $realtobits(last_v));
        $finish;
    end
endmodule
'''
PROBE_CIR = '''RC probe: 1 kOhm, 1 pF, a 1 V step from the HDL at 1 ns
Vb src 0 DC 0
R1 src cap 1k
C1 cap 0 1p
.tran 10p 20n
.end
'''


def probe(home, timeout=60):
    """Run kirimasim with the bridge on an RC circuit and compare the last recorded voltage with
    the exponential response. The step comes from the HDL through +ams_drive."""
    record = snapshot(home)
    kirimasim, plugin = paths(home)['kirimasim'], paths(home)['plugin']
    version = subprocess.run([str(kirimasim), '--version'], capture_output=True, text=True,
                             timeout=timeout).stdout.strip()
    if spec()['kirimasim']['version'] not in version:
        raise ValueError('kirimasim version differs: ' + version)
    with tempfile.TemporaryDirectory(prefix='lsi-kirimasim-ams-probe-') as directory:
        base = Path(directory)
        (base / 'probe.sv').write_text(PROBE_SV)
        (base / 'probe.cir').write_text(PROBE_CIR)
        result = subprocess.run(
            [str(kirimasim), '--top=probe_tb', f'--vpi={plugin}', str(base / 'probe.sv'),
             f'+ams_netlist={base / "probe.cir"}', '+ams_scope=probe_tb',
             '+ams_drive=Vb:drive', '+ams_probe=cap:cap'],
            capture_output=True, text=True, timeout=timeout, cwd=base)
    log = result.stdout + result.stderr
    lines = [line.split() for line in log.splitlines() if line.startswith('PROBE_LAST ')]
    if result.returncode != 0 or 'kirimasim-ams: error' in log or len(lines) != 1:
        raise ValueError('bridge probe failed: ' + log[-2000:])
    time_ps = int(lines[0][1])
    value = struct.unpack('>d', bytes.fromhex(lines[0][2]))[0]
    expected = 1 - math.exp(-(time_ps - 1000) * 1e-12 / 1e-9)
    if not 5000 <= time_ps <= 6000 or not math.isfinite(value) or abs(value - expected) > 1e-4:
        raise ValueError(f'bridge RC result differs: {time_ps} ps {value} V, expected {expected} V')
    verify(record)
    return dict(success=True, version=version, time_ps=time_ps, voltage=value, expected=expected,
                error=abs(value - expected))
