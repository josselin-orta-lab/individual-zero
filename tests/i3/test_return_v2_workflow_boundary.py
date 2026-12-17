"""The one reviewed read-only workflow is not a family of launch permissions."""
import ast
from pathlib import Path
import unittest

from scripts.check_engine_repository import unexpected_workflows

ROOT = Path(__file__).resolve().parents[2]
NAME = 'i3-return-v2-launcher-preflight.yml'


class ReturnWorkflowBoundaryTests(unittest.TestCase):
    def test_only_exact_readonly_filename_is_registered(self):
        forbidden = ('i3-return-v2-consume.yml', 'i3-return-v2-launcher-preflight-retry.yml',
                     'i3-return-v2-science.yml')
        paths = [ROOT / '.github/workflows' / p for p in (NAME, *forbidden)]
        self.assertEqual(unexpected_workflows(paths, active_ci='i1-current-ci.yml'),
                         sorted(forbidden))

    def test_live_job_has_no_contents_write_or_execution_command(self):
        source = (ROOT / '.github/workflows' / NAME).read_text()
        self.assertIn('  contents: read\n  actions: read\n', source)
        self.assertIn('cancel-in-progress: false', source)
        self.assertIn('persist-credentials: false', source)
        for forbidden in ('contents: write', 'actions: write', 'pull_request_target:',
                          '--consume', '--execute', 'launch_once(', 'consume_once(',
                          'gh release', 'git push'):
            self.assertNotIn(forbidden, source)
        tree = ast.parse((ROOT / 'tools/i3_return_v2_launch.py').read_text())
        main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
        calls = {n.func.id for n in ast.walk(main)
                 if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
        self.assertNotIn('GitHubWriter', calls)
        self.assertTrue({'launch_once', 'consume_once', 'run_bound_units'}.isdisjoint(calls))

    def test_dispatch_report_is_main_first_attempt_only_and_unprivileged(self):
        source = (ROOT / '.github/workflows' / NAME).read_text()
        report_jobs = source.split('\n  readonly-preflight:\n')
        self.assertEqual(len(report_jobs), 2)
        report = report_jobs[1]
        conditions = [line.strip() for line in report.splitlines()
                      if line.startswith('    if:')]
        self.assertEqual(conditions, [
            "if: github.event_name == 'workflow_dispatch' && "
            "github.ref == 'refs/heads/main' && github.run_attempt == 1",
        ])
        self.assertIn('ref: ${{ github.sha }}', report)
        self.assertNotIn('github.event.pull_request', report)
        self.assertNotIn('secrets.', source)
        self.assertNotIn('F1L_PROTECTION_AUDIT_TOKEN', source)
        self.assertEqual(report.count('GITHUB_TOKEN: ${{ github.token }}'), 1)

    def test_ref_snapshot_keeps_claimed_and_unclassified_branch_names(self):
        from unittest.mock import patch
        from tools import i3_return_v2_launch as launch
        refs = [
            {'ref': 'refs/heads/custody/dev-claimed', 'object': {'sha': '1'*40}},
            {'ref': 'refs/heads/unfamiliar-name', 'object': {'sha': '2'*40}},
        ]
        class ReadOnlyFixture:
            observations = []
            def get(self, path, **kwargs):
                if path == '':
                    return {'id': 1, 'full_name': launch.REPO}
                if path == '/git/matching-refs/heads/':
                    return refs
                raise launch.RemoteError(path, 404)
        with patch.object(launch.frozen, 'verify', return_value={}):
            report = launch.audit_live(ReadOnlyFixture(), {})
        self.assertEqual(report['checks']['operational_ref_snapshot']['value'],
                         {r['ref']: r['object']['sha'] for r in refs})
        self.assertIsNone(report['binding'])


class ReturnPreflightInputTests(unittest.TestCase):
    def test_incomplete_or_conflicting_delta_stops_before_transport(self):
        from contextlib import redirect_stderr
        import io
        import tempfile
        from unittest.mock import patch
        from tools import i3_return_v2_launch as launch

        good = 'a' * 64
        invalid = (
            ['--delta-sha256', good],
            ['--delta-artifact', '5'],
            ['--delta-artifact', '0', '--delta-sha256', good],
            ['--delta-artifact', '-5', '--delta-sha256', good],
            ['--delta-artifact', '5', '--delta-sha256', ''],
            ['--delta-artifact', '5', '--delta-sha256', 'A' * 64],
            ['--delta', 'missing', '--delta-artifact', '5', '--delta-sha256', good],
        )
        with tempfile.TemporaryDirectory() as temp:
            for index, flags in enumerate(invalid):
                with self.subTest(flags=flags):
                    destination = Path(temp) / str(index)
                    with patch.object(launch, 'GitHubRead') as transport, \
                         patch.object(launch, 'audit_live') as audit, \
                         redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
                        launch.main(['--output', str(destination), *flags])
                    self.assertEqual(exc.exception.code, 2)
                    transport.assert_not_called()
                    audit.assert_not_called()
                    self.assertFalse(destination.exists())

    def test_workflow_bash_rejects_unpaired_input_without_invoking_python(self):
        import os
        import subprocess
        import tempfile
        from textwrap import dedent

        source = (ROOT / '.github/workflows' / NAME).read_text()
        job = source.split('\n  readonly-preflight:\n', 1)[1]
        bash = dedent(job.split('        run: |\n', 1)[1].split('\n      - ', 1)[0])
        with tempfile.TemporaryDirectory() as temp:
            for artifact, digest, expected in (('', '', 0), ('91', 'a' * 64, 0),
                                                ('91', '', 2), ('', 'a' * 64, 2)):
                with self.subTest(artifact=artifact, digest_present=bool(digest)):
                    env = {'PATH': os.defpath, 'RUNNER_TEMP': temp, 'CI_RUN': '',
                           'DELTA_ARTIFACT': artifact, 'DELTA_SHA256': digest}
                    proc = subprocess.run(
                        ['/bin/bash', '--noprofile', '--norc', '-c',
                         'python() { printf "%s\\n" "$@"; }\n' + bash],
                        env=env, text=True, capture_output=True, timeout=5,
                    )
                    self.assertEqual(proc.returncode, expected, proc.stderr)
                    if expected:
                        self.assertEqual(proc.stdout, '')
                    else:
                        args = proc.stdout.splitlines()
                        self.assertEqual(args[:3], ['-m', 'tools.i3_return_v2_launch', '--output'])
                        self.assertEqual(args[4:], ['--delta-artifact', artifact,
                                                     '--delta-sha256', digest] if artifact else [])
