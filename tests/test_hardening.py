"""Public CLI regressions; Python is a test-only dependency."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import shlex
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(os.environ.get('CASEFILE_SCRIPT', Path(__file__).resolve().parents[1] / 'casefile.kujo'))
KUJO = shutil.which(os.environ.get('KUJO_BIN', 'kujo'))
QUIET = '''[environment]
include_os = false
include_runtime_versions = false
include_package_manager = false
include_ci_context = false
[git]
include_status = false
include_diff_stat = false
include_recent_commits = 0
include_untracked = false
'''

class Hardening(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='casefile-hardening-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.ws = self.root / 'workspace'
        self.ws.mkdir()
        self.env = os.environ.copy()
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        # Make tool discovery deterministic and observable, without user toolchains.
        for tool in ('node', 'npm', 'pnpm', 'yarn', 'python3', 'pytest', 'php', 'composer', 'go'):
            p = self.bin / tool
            p.write_text('#!/bin/sh\nprintf "probe\\n" >> "$PROBE_LOG"\nprintf "fixture 1.0\\n"\n')
            p.chmod(0o755)
        self.env['PATH'] = str(self.bin) + os.pathsep + self.env['PATH']
        self.env['PROBE_LOG'] = str(self.root / 'probes')
        self.config()

    def config(self, extra=''):
        (self.ws / 'casefile.toml').write_text(extra + QUIET)

    def run_cli(self, *args):
        return subprocess.run([KUJO, 'run', str(SCRIPT), '--', *args],
                              cwd=self.ws, env=self.env, text=True, capture_output=True, timeout=30)

    def capture(self, *args):
        result = self.run_cli('capture', '--name', 'fixture', '--format', 'json', *args)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_windows_utility_paths(self):
        source = SCRIPT.read_text()
        helper = source[source.index('func utility_path('):source.index('\nfunc ensure_directory')]
        paths = [r'C:\temp\failure.log', r'\\?\C:\temp\failure.log', r'/tmp/literal\name']
        probe = self.root / 'utility_probe.kujo'
        calls = ','.join('utility_path(' + json.dumps(path) + ')' for path in paths)
        probe.write_text(helper + '\nprint(to_json([' + calls + ']))\n')
        result = subprocess.run([KUJO, 'run', str(probe)], text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout), ['C:/temp/failure.log', 'C:/temp/failure.log', paths[2]])

    def test_directory_failure_exposes_utility_diagnostic(self):
        helper = self.bin / 'mkdir'
        real_mkdir = shlex.quote(shutil.which('mkdir'))
        helper.write_text('#!/bin/sh\nif [ "$1" = "-m" ]; then echo "fixture directory failure" >&2; exit 1; fi\nexec ' + real_mkdir + ' "$@"\n')
        helper.chmod(0o755)
        result = self.run_cli('capture', '--manual', '--name', 'directory-error')
        self.assertEqual(result.returncode, 4)
        self.assertIn('fixture directory failure', result.stdout + result.stderr)

    def test_show_rejects_traversal(self):
        (self.ws / 'case.md').write_text('OUTSIDE SENTINEL')
        r = self.run_cli('show', '..')
        self.assertEqual(r.returncode, 2)
        self.assertNotIn('OUTSIDE SENTINEL', r.stdout)

    def test_output_symlink_rejected(self):
        outside = self.root / 'outside'
        outside.mkdir()
        (self.ws / '.casefile').symlink_to(outside, target_is_directory=True)
        self.assertEqual(self.run_cli('capture', '--manual').returncode, 4)
        self.assertEqual(list(outside.iterdir()), [])

    def test_nested_and_dangling_symlinks_rejected(self):
        (self.ws / 'alias').symlink_to(self.root / 'absent', target_is_directory=True)
        self.config('output_dir = "alias/nested"\n')
        self.assertEqual(self.run_cli('validate').returncode, 2)

    def test_output_cannot_be_repository_root(self):
        self.config('output_dir = "."\n')
        self.assertEqual(self.run_cli('validate').returncode, 2)

    def test_clean_preserves_unrelated_directories(self):
        unrelated = self.ws / '.casefile' / 'precious'
        unrelated.mkdir(parents=True)
        sentinel = unrelated / 'keep.txt'
        sentinel.write_text('keep')
        self.assertEqual(self.run_cli('clean', '--keep', '0').returncode, 0)
        self.assertTrue(sentinel.exists())

    def test_show_rejects_symlink_artifact(self):
        case = self.ws / '.casefile' / '2026-01-01-000000-fixture'
        case.mkdir(parents=True)
        outside = self.root / 'outside.md'
        outside.write_text('OUTSIDE SENTINEL')
        (case / 'case.md').symlink_to(outside)
        r = self.run_cli('show', case.name)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn('OUTSIDE SENTINEL', r.stdout)

    def test_environment_collection_flags(self):
        data = self.capture('--manual')
        self.assertIsNone(data['environment']['node'])
        self.assertIsNone(data['environment']['ci'])
        self.assertFalse((self.root / 'probes').exists())

    def test_log_bound_and_truncation(self):
        log = self.ws / 'input.log'
        log.write_text('x' * 4096)
        data = self.capture('--from-log', str(log), '--max-log-bytes', '64')
        self.assertTrue(data['logs']['truncated'])
        self.assertEqual((Path(data['case']['path']) / 'combined.log').stat().st_size, 64)

    def test_invalid_log_preflight_preserves_completed_forced_case(self):
        self.fixed_date()
        existing = self.capture('--manual')
        manifest = Path(existing['case']['path']) / 'case.json'
        original = manifest.read_bytes()
        result = self.run_cli('capture', '--name', 'fixture', '--from-log', str(self.ws), '--force')
        self.assertEqual(result.returncode, 4)
        self.assertIn('regular file', result.stdout)
        self.assertEqual(manifest.read_bytes(), original)

    def test_empty_budget_import_skips_external_reader(self):
        log = self.ws / 'input.log'
        log.write_text('the caller asked to discard this')
        helper = self.bin / 'head'
        helper.write_text('#!/bin/sh\nexit 99\n')
        helper.chmod(0o755)
        data = self.capture('--from-log', str(log), '--max-log-bytes', '0')
        self.assertTrue(data['logs']['truncated'])
        self.assertEqual((Path(data['case']['path']) / 'combined.log').read_text(), '')

    def test_invalid_date_output_uses_runtime_timestamp(self):
        helper = self.bin / 'date'
        helper.write_text('#!/bin/sh\nprintf "invalid fixture date\\n"\n')
        helper.chmod(0o755)
        data = self.capture('--manual')
        self.assertRegex(data['case']['id'], r'^[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{6}-fixture$')
        self.assertFalse(data['case']['id'].startswith('1970-'))
        self.assertEqual(self.run_cli('show', 'latest', '--format', 'json').returncode, 0)

    def test_zero_log_limit_still_executes_command(self):
        data = self.capture('--max-log-bytes', '0', '--', 'sh', '-c', 'printf hello; exit 7')
        self.assertEqual(data['command']['exit_code'], 7)
        self.assertEqual((Path(data['case']['path']) / 'stdout.log').read_text(), '')
        self.assertTrue(data['logs']['truncated'])

    def test_invalid_config_and_regex_rejected(self):
        for extra in ('redact = "false"\n', 'max_log_bytes = -1\n', '[redaction]\npatterns = ["["]\n'):
            self.config(extra)
            self.assertEqual(self.run_cli('validate').returncode, 2, extra)
            self.assertEqual(self.run_cli('capture', '--manual').returncode, 2, extra)

    def test_private_key_body_redacted(self):
        data = self.capture('--manual', '--notes', '-----BEGIN PRIVATE KEY-----\nSYNTHETICKEYBODY\n-----END PRIVATE KEY-----')
        contents = (Path(data['case']['path']) / 'case.md').read_text()
        self.assertNotIn('SYNTHETICKEYBODY', contents)

    def test_git_metadata_redacted(self):
        subprocess.run(['git', 'init', '-q', str(self.ws)], check=True)
        (self.ws / 'token=SYNTHETICSECRET').write_text('fixture')
        (self.ws / 'casefile.toml').write_text(QUIET.replace('include_status = false', 'include_status = true').replace('include_untracked = false', 'include_untracked = true'))
        data = self.capture('--manual')
        for artifact in Path(data['case']['path']).iterdir():
            self.assertNotIn('SYNTHETICSECRET', artifact.read_text(), artifact.name)

    def test_doctor_invalid_path_has_controlled_exit(self):
        self.config('output_dir = "../outside"\n')
        r = self.run_cli('doctor')
        self.assertEqual(r.returncode, 2)
        self.assertNotIn('KeyError', r.stdout + r.stderr)

    def test_invalid_retention_rejected_even_empty(self):
        self.assertEqual(self.run_cli('clean', '--older-than', 'oops').returncode, 2)

    def test_capture_and_clean_real_case(self):
        data = self.capture('--manual')
        path = Path(data['case']['path'])
        self.assertEqual(self.run_cli('clean', '--keep', '0', '--dry-run').returncode, 0)
        self.assertTrue(path.exists())
        self.assertEqual(self.run_cli('clean', '--keep', '0').returncode, 0)
        self.assertFalse(path.exists())

    def fixed_date(self):
        p = self.bin / 'date'
        p.write_text('#!/bin/sh\nprintf "2026-01-01-000000\\n"\n')
        p.chmod(0o755)

    def test_collision_is_exclusive(self):
        self.fixed_date()
        barrier = self.root / 'capture-barrier'
        barrier.mkdir()
        mkdir = self.bin / 'mkdir'
        real_mkdir = shutil.which('mkdir')
        helper = self.root / 'capture_barrier.py'
        helper.write_text(f"""import os
from pathlib import Path
import sys
import time

if sys.argv[1] == '-m':
    barrier = Path({str(barrier)!r})
    (barrier / str(os.getpid())).touch()
    deadline = time.monotonic() + 10
    while len(list(barrier.iterdir())) < 2:
        if time.monotonic() >= deadline:
            raise SystemExit('capture contention barrier timed out')
        time.sleep(0.01)
os.execv({real_mkdir!r}, [{real_mkdir!r}, *sys.argv[1:]])
""")
        mkdir.write_text(f'#!/bin/sh\nexec {shlex.quote(sys.executable)} {shlex.quote(str(helper))} "$@"\n')
        mkdir.chmod(0o755)
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: self.run_cli('capture', '--name', 'fixture', '--manual'), range(2)))
        self.assertEqual(sorted(r.returncode for r in results), [0, 4], [(r.stdout, r.stderr) for r in results])
        self.assertEqual([p.name for p in (self.ws / '.casefile').iterdir()], ['2026-01-01-000000-fixture'])

    def test_force_replaces_symlink_without_writing_target(self):
        self.fixed_date()
        data = self.capture('--manual')
        artifact = Path(data['case']['path']) / 'command.txt'
        artifact.unlink()
        outside = self.root / 'sentinel'
        outside.write_text('keep')
        artifact.symlink_to(outside)
        self.capture('--manual', '--force')
        self.assertEqual(outside.read_text(), 'keep')
        self.assertFalse(artifact.is_symlink())

    def test_git_artifact_write_failure_is_reported(self):
        self.fixed_date()
        data = self.capture('--manual')
        artifact = Path(data['case']['path']) / 'git-status.txt'
        artifact.unlink()
        artifact.mkdir()
        r = self.run_cli('capture', '--name', 'fixture', '--manual', '--force')
        self.assertEqual(r.returncode, 4)
        self.assertFalse((artifact.parent / 'case.json').exists())

    def test_case_name_redaction(self):
        r = self.run_cli('capture', '--name', 'password=SYNTHETICNAME', '--manual', '--format', 'json')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn('SYNTHETICNAME', r.stdout)

    def test_rendered_evidence_keeps_controls_inert_and_quotes_fences(self):
        note = 'Progress\x07\n' + chr(96) * 3 + '\nliteral example'
        displayed = 'argument with ' + chr(96) * 3 + ' and \x1b control'
        data = self.capture('--notes', note, '--', 'printf', '%s', displayed)
        bundle = Path(data['case']['path'])
        self.assertEqual(data['command']['argv'][-1], displayed)
        self.assertIn('\x1b', (bundle / 'stdout.log').read_text())
        self.assertIn('literal example', (bundle / 'case.md').read_text())
        fence = chr(96) * 4
        for name in ('case.md', 'handoff.md', 'reproduction.md'):
            rendered = (bundle / name).read_text()
            self.assertIn(fence, rendered)
            self.assertNotIn('\x1b', rendered)
            self.assertNotIn('\x07', rendered)
        (bundle / 'case.md').write_text('legacy display\x07\n')
        result = self.run_cli('show', data['case']['id'])
        self.assertEqual(result.returncode, 0)
        self.assertIn('legacy display\n', result.stdout)
        self.assertNotIn('\x07', result.stdout)

    def test_unreadable_artifact_has_controlled_exit(self):
        data = self.capture('--manual')
        (Path(data['case']['path']) / 'case.md').write_bytes(b'\xff')
        self.assertEqual(self.run_cli('show', data['case']['id']).returncode, 4)

    def test_no_redact_remains_explicit_opt_out(self):
        data = self.capture('--manual', '--no-redact', '--notes', 'token=SYNTHETICRAW')
        self.assertFalse(data['security']['redaction_enabled'])
        self.assertIn('SYNTHETICRAW', (Path(data['case']['path']) / 'case.md').read_text())

if __name__ == '__main__':
    unittest.main()
