"""The pinned kirimasim-ams installation record: what it covers, and what makes it fail."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kirimasim_ams as K
import run_regression as R


class KirimasimAmsTests(unittest.TestCase):
    def installation(self, root):
        """A fake installation with every file the record covers, and three licensed sources."""
        home = root / 'install'
        for name in ('bin/kirimasim', 'lib/kirimasim_ams.vpi', 'include/kirimaspice/transient.h',
                     'lib/libkirimaspice_c' + K.SUFFIX):
            path = home / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(name)
        sources = {}
        for name in K.PROJECTS:
            sources[name] = root / 'src' / name
            sources[name].mkdir(parents=True)
            (sources[name] / 'LICENSE').write_text('fixture licence of ' + name)
        return home, sources

    def test_pinned_commits_are_full_and_the_version_names_all_three(self):
        config = K.spec()
        self.assertLessEqual(set(K.PROJECTS), set(config))
        for name in K.PROJECTS:
            self.assertRegex(config[name]['commit'], r'^[0-9a-f]{40}$')
            self.assertTrue(config[name]['repository'].startswith('https://github.com/'))
            self.assertIn(f'{name} {config[name]["commit"][:12]}', K.version_text())
        self.assertIn(config['kirimasim']['commit'][:12], config['kirimasim']['version'])
        with tempfile.TemporaryDirectory() as tmp:
            short = Path(tmp) / 'kirimasim_ams.json'
            short.write_text(json.dumps(dict(config, kirimasim=dict(config['kirimasim'],
                                                                    commit='e8812898'))))
            with patch.object(K, 'CONFIG', short), self.assertRaises(ValueError):
                K.spec()

    def test_record_covers_every_file_and_the_config_command_reports_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, sources = self.installation(Path(tmp))
            record = K.record_install(home, sources)
            self.assertEqual(K.verify(record), record)
            self.assertEqual(set(record['sha256']), {
                'bin/kirimasim', 'bin/lsi-kirimasim-ams-config', 'lib/kirimasim_ams.vpi',
                'include/kirimaspice/transient.h', 'lib/libkirimaspice_c' + K.SUFFIX,
                *(f'share/lsi-kirimasim-ams/LICENSE-{n}' for n in K.PROJECTS), str(K.MARKER)})
            self.assertEqual(record['sha256']['bin/kirimasim'],
                             hashlib.sha256(b'bin/kirimasim').hexdigest())
            command = str(home / 'bin/lsi-kirimasim-ams-config')
            self.assertEqual(subprocess.check_output([command, '--prefix'], text=True).strip(),
                             str(home.resolve()))
            self.assertEqual(subprocess.check_output([command, '--version'], text=True).strip(),
                             K.version_text())
            self.assertNotEqual(subprocess.run([command], capture_output=True).returncode, 0)

    def test_changed_missing_added_or_relabelled_files_fail_the_record(self):
        for change in ('host', 'bridge', 'library', 'licence', 'missing', 'extra', 'marker'):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as tmp:
                home, sources = self.installation(Path(tmp))
                record = K.record_install(home, sources)
                if change == 'host':
                    (home / 'bin/kirimasim').write_text('another host')
                elif change == 'bridge':
                    (home / 'lib/kirimasim_ams.vpi').write_text('another bridge')
                elif change == 'library':
                    (home / ('lib/libkirimaspice_c' + K.SUFFIX)).write_text('another solver')
                elif change == 'licence':
                    (home / 'share/lsi-kirimasim-ams/LICENSE-kirimasim').write_text('other')
                elif change == 'missing':
                    (home / 'lib/kirimasim_ams.vpi').unlink()
                elif change == 'extra':
                    (home / ('lib/libkirimaspice_c.1' + K.SUFFIX)).write_text('added')
                else:
                    marker = json.loads((home / K.MARKER).read_text())
                    marker['spec']['kirimasim']['commit'] = '0' * 40
                    (home / K.MARKER).write_text(json.dumps(marker))
                with self.assertRaises((ValueError, OSError)):
                    K.verify(record)

    def test_an_installation_without_its_library_or_outside_its_home_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, sources = self.installation(Path(tmp))
            (home / ('lib/libkirimaspice_c' + K.SUFFIX)).unlink()
            with self.assertRaisesRegex(ValueError, 'incomplete or external'):
                K.record_install(home, sources)
        with tempfile.TemporaryDirectory() as tmp:
            home, sources = self.installation(Path(tmp))
            outside = Path(tmp) / 'elsewhere'
            shutil.move(home / 'bin/kirimasim', outside)
            (home / 'bin/kirimasim').symlink_to(outside)
            with self.assertRaisesRegex(ValueError, 'incomplete or external'):
                K.record_install(home, sources)

    def result(self, root):
        out = root / 'result'
        out.mkdir()
        (root / 'source.txt').write_text('fixture')
        (out / 'manifest.json').write_text(json.dumps(dict(source_sha256={
            'source.txt': hashlib.sha256(b'fixture').hexdigest()})))
        (out / 'summary.json').write_text(json.dumps(dict(success=True, planned=1, results=[
            dict(id='probe', status='pass')])))
        (out / 'junit.xml').write_text('<testsuite tests="1"><testcase name="probe"/></testsuite>')
        return out

    def test_a_campaign_needs_the_installation_record_and_checks_it_again(self):
        entry = dict(tools=['lsi-kirimasim-ams-config'])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = self.result(root)
            with self.assertRaisesRegex(ValueError, 'missing kirimasim-ams'):
                R.inspect_output(out, entry, {}, root)
            home, sources = self.installation(root)
            record = K.record_install(home, sources)
            (out / 'kirimasim-ams-source.json').write_text(json.dumps(record))
            self.assertEqual(R.inspect_output(out, entry, {}, root)['source_hashes'], 1)
            (home / 'bin/kirimasim').write_text('replaced after the run')
            with self.assertRaises(ValueError):
                R.inspect_output(out, entry, {}, root)

    def test_the_example_uses_the_pinned_installation(self):
        entries = {e['id']: e for e in json.loads((K.HERE / 'regressions.json').read_text())['examples']}
        self.assertIn('lsi-kirimasim-ams-config', entries['local-ams-sar-adc']['tools'])
        jobs = [dict(example='local-ams-sar-adc', command=[])]
        inputs = R.plan_inputs(type('Args', (), dict(registry=K.HERE / 'regressions.json'))(), jobs)
        self.assertIn(K.CONFIG, inputs)
        self.assertIn(K.HERE / 'kirimasim_ams.py', inputs)


if __name__ == '__main__':
    unittest.main()
