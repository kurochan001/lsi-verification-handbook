#!/usr/bin/env python3
"""Build or check the pinned kirimasim, kirimasim-ams bridge and kirimaspice C API together."""
import argparse
from datetime import datetime, timezone
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys

import kirimasim_ams as K
import quality_common as Q


def default_prefixes():
    """SuiteSparse from Homebrew on macOS; the system paths elsewhere."""
    brew = shutil.which('brew')
    if sys.platform == 'darwin' and brew:
        return [subprocess.run([brew, '--prefix'], capture_output=True, text=True,
                               check=True).stdout.strip()]
    return []


def run(a):
    config = K.spec()
    fetch = [f'{step}-{name}' for name in K.PROJECTS
             for step in ('clone', 'fetch', 'checkout', 'revision')]
    phases = [*fetch, 'spice-configure', 'spice-build', 'spice-install', 'kirimasim-configure',
              'kirimasim-build', 'bridge-configure', 'bridge-build']
    checks = ['installation', 'probe', 'source-freshness']
    if not a.check:
        checks = [*phases, *checks]
    report = Q.Report('kirimasim-ams-setup', a.out, [Path(__file__), Path(K.__file__), K.CONFIG],
                      checks, dict(spec=config, tool_bin=[str(p) for p in a.tool_bin],
                                   cmake_prefix=a.cmake_prefix, check=str(a.check)))
    os.environ['PATH'] = os.pathsep.join([*(str(p.resolve()) for p in a.tool_bin),
                                          os.environ.get('PATH', '')])
    good = True
    executions = []
    home = a.check.resolve() if a.check else report.out / 'install'
    sources = {name: report.out / 'src' / name for name in K.PROJECTS}
    if not a.check:
        build = report.out / 'build'
        logs = report.out / 'logs'
        build.mkdir()
        logs.mkdir()

        def execute(phase, command, cwd=report.out, expected=None):
            nonlocal good
            if good:
                r = Q.P.execute(command, logs / (phase + '.log'), a.timeout, cwd)
            else:
                r = dict(command=command, error='prerequisite failed', returncode=None)
            ok = not r['error'] and r['returncode'] == 0
            if ok and expected is not None:
                ok = (logs / (phase + '.log')).read_text().strip() == expected
            executions.append(dict(phase=phase, **r))
            good = report.check(phase, ok, r) and good

        for name in K.PROJECTS:
            source, commit = sources[name], config[name]['commit']
            execute('clone-' + name, ['git', 'clone', '--depth=1', '--no-checkout',
                                      config[name]['repository'], str(source)])
            execute('fetch-' + name, ['git', '-C', str(source), 'fetch', '--depth=1', 'origin',
                                      commit])
            execute('checkout-' + name, ['git', '-C', str(source), 'checkout', '--detach', commit])
            execute('revision-' + name, ['git', '-C', str(source), 'rev-parse', 'HEAD'],
                    expected=commit)
        prefixes = ';'.join(a.cmake_prefix)
        jobs = str(a.jobs)
        spice_build = build / 'kirimaspice'
        execute('spice-configure', ['cmake', '-S', str(sources['kirimaspice']), '-B',
                                    str(spice_build), '-G', 'Ninja', '-DCMAKE_BUILD_TYPE=Release',
                                    '-DBUILD_TESTS=OFF', '-DCMAKE_INSTALL_RPATH_USE_LINK_PATH=ON',
                                    *(['-DCMAKE_PREFIX_PATH=' + prefixes] if prefixes else [])])
        execute('spice-build', ['cmake', '--build', str(spice_build), '--target', 'kirimaspice_c',
                                '--parallel', jobs])
        execute('spice-install', ['cmake', '--install', str(spice_build), '--component',
                                  'transient-api', '--prefix', str(home)])
        execute('kirimasim-configure', ['cmake', '--preset', 'release'], sources['kirimasim'])
        execute('kirimasim-build', ['cmake', '--build', '--preset', 'release', '--target',
                                    'kirimasim', '--parallel', jobs], sources['kirimasim'])
        bridge_build = build / 'kirimasim-ams'
        execute('bridge-configure', ['cmake', '-S', str(sources['kirimasim-ams']), '-B',
                                     str(bridge_build), '-DCMAKE_BUILD_TYPE=Release',
                                     '-DBUILD_TESTING=OFF', '-DCMAKE_PREFIX_PATH=' + str(home),
                                     '-DVPI_INCLUDE_DIR=' +
                                     str(sources['kirimasim'] / 'src/kernel/include')])
        execute('bridge-build', ['cmake', '--build', str(bridge_build), '--parallel', jobs])
        if good:
            (home / 'bin').mkdir(parents=True, exist_ok=True)
            shutil.copy2(sources['kirimasim'] / 'build/release/src/driver/kirimasim',
                         home / 'bin/kirimasim')
            shutil.copy2(bridge_build / 'kirimasim_ams.vpi', home / 'lib/kirimasim_ams.vpi')
    record = {}
    try:
        if not good:
            raise ValueError('kirimasim-ams build failed')
        record = K.snapshot(home) if a.check else K.record_install(home, sources)
        report.check('installation', True, record)
    except (OSError, ValueError, KeyError, TypeError) as err:
        good = False
        report.check('installation', False, str(err))
    Q.write(report.out / 'kirimasim-ams-source.json', record)
    Q.write(report.out / 'builds.json', executions)
    result = {}
    try:
        if not good:
            raise ValueError('installation unavailable')
        result = K.probe(home, a.timeout)
        report.check('probe', True, result)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as err:
        report.check('probe', False, str(err))
    Q.write(report.out / 'probe.json', result)
    changed = report.fresh()
    if record:
        try:
            K.verify(record)
        except (OSError, ValueError, KeyError, TypeError) as err:
            changed.append(str(err))
    report.check('source-freshness', not changed, changed)
    print('kirimasim-ams bin:', home / 'bin')
    return report.finish()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check', type=Path, help='check an existing install directory instead of building')
    p.add_argument('--jobs', type=int, default=2)
    p.add_argument('--timeout', type=float, default=3600)
    p.add_argument('--tool-bin', type=Path, action='append', default=[])
    p.add_argument('--cmake-prefix', action='append',
                   help='where CMake finds SuiteSparse (repeatable; Homebrew on macOS by default)')
    p.add_argument('--out', type=Path, default=Q.ROOT / 'artifacts/toolchains' / datetime.now(
        timezone.utc).strftime('kirimasim-ams-%Y%m%dT%H%M%S%fZ'))
    a = p.parse_args()
    if a.out.exists() or not 1 <= a.jobs <= 16 or not math.isfinite(a.timeout) or a.timeout <= 0:
        p.error('fresh output, jobs 1..16 and positive finite timeout required')
    if a.cmake_prefix is None:
        a.cmake_prefix = default_prefixes()
    try:
        return run(a)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as err:
        print('KIRIMASIM_AMS_SETUP_ERROR', err, file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
