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
