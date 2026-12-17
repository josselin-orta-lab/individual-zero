"""Launcher state/control tests. No experimental reservation, World or life."""
import base64
from copy import deepcopy
from datetime import datetime, timezone, timedelta
from hashlib import sha1, sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import i3_return_v2_launch as L


def manifest():
    return L.frozen.read_manifest(L.frozen.MANIFEST.read_bytes())


def rule():
    return {'id': 42, 'source_type': 'Repository', 'source': L.REPO,
            'target': 'branch', 'enforcement': 'active', 'bypass_actors': [],
            'conditions': {'ref_name': {'include': [L.REF], 'exclude': []}},
            'rules': [{'type': x} for x in ('update', 'deletion', 'non_fast_forward')]}


def ctx():
    return dict(manifest_publication_commit=L.PUBLICATION, manifest_sha256=L.frozen.MANIFEST_SHA256,
                source_commit=manifest()['source']['engine_and_native_transport_commit'],
                launcher_commit='a'*40, launcher_path=L.LAUNCHER,
                launcher_sha256=sha256(Path(L.__file__).read_bytes()).hexdigest(),
                run_id=321, run_attempt=1, python_version='3.12.12', runner_image='ubuntu24/fixture',
                repository=L.REPO, event='workflow_dispatch', ref='refs/heads/main',
                workflow_ref=L.REPO+'/'+L.WORKFLOW+'@refs/heads/main')


class Api:
    def __init__(self):
        self.observations = []
        self.data = {'': {'id': 1, 'full_name': L.REPO},
                     '/rulesets?per_page=100&page=1': [{'id': 42, 'target': 'branch', 'enforcement': 'active'}],
                     '/rulesets/42': rule(), '/immutable-releases': {'enabled': True},
                     '/git/matching-refs/heads/': [],
                     '/actions/runs/321': {'id': 321, 'head_sha': 'a'*40, 'run_attempt': 1,
                       'event': 'workflow_dispatch', 'path': L.WORKFLOW, 'repository': {'full_name': L.REPO}}}
    def get(self, path, **kwargs):
        self.observations.append({'path': path, **kwargs})
        if path not in self.data:
            raise L.RemoteError(path, 404)
        value = self.data[path]
        if isinstance(value, Exception):
            raise value
        return deepcopy(value)


def delta():
    return L.canonical({'schema': 'i3-return-v2-exclusion-delta/v1',
        'manifest_sha256': L.frozen.MANIFEST_SHA256, 'reviewed_through_commit': 'a'*40,
        'reviewed_consumption_refs': {}, 'unresolved_operational_claims': [],
        'reviewer': 'isolated-software-fixture', 'source_records': ['fixture source'],
        'additional_birth_indices': [], 'additional_life_seeds': []})


def preflight(api=None, context=None, receipt=None):
    with patch.object(L.frozen, 'verify', return_value={'status': 'FROZEN_CONTRACT_STATIC_PASS'}), \
         patch.object(L, 'check_ci', return_value={'run_id': 123}), \
         patch.object(L, 'prereg_readback', return_value={'release_id': 44, 'assets': []}):
        return L.audit_live(api or Api(), context or ctx(), ci_run=123,
                            delta=delta() if receipt is None else receipt)


class Writer:
    def __init__(self, fail=None):
        self.calls, self.raw, self.blob, self.fail = [], None, None, fail
    def post(self, path, value):
        self.calls.append(path)
        if path == '/git/blobs':
            self.raw = value['content'].encode()
            self.blob = sha1(b'blob '+str(len(self.raw)).encode()+b'\0'+self.raw).hexdigest()
            return {'sha': self.blob}
        if path == '/git/trees':
            return {'sha': 'b'*40}
        if path == '/git/commits':
            return {'sha': 'c'*40}
        if self.fail == 'ambiguous':
            raise L.RemoteError(path, 'AMBIGUOUS_NO_RETRY')
        return {'ref': L.REF, 'object': {'sha': 'd'*40 if self.fail == 'wrong' else 'c'*40}}
    def get(self, path):
        if path.startswith('/git/commits/'):
            return {'tree': {'sha': 'b'*40}}
        if path.startswith('/git/ref/'):
            return {'object': {'sha': 'c'*40}}
        return {'sha': self.blob, 'content': base64.b64encode(self.raw).decode()}


class LaunchTests(unittest.TestCase):
    def test_exact_ruleset_and_missing_bypass_are_different(self):
        self.assertEqual(L.check_ruleset(rule(), manifest()), 42)
        for update in ({'bypass_actors': None}, {'bypass_actors': [{'actor_id': 1}]},
                       {'enforcement': 'evaluate'}, {'source_type': 'Organization'},
                       {'conditions': {'ref_name': {'include': ['refs/heads/i3-*'], 'exclude': []}}},
                       {'rules': rule()['rules'] + [{'type': 'creation'}]},
                       {'rules': [{'type': 'update'}]}):
            with self.subTest(update=update), self.assertRaises(ValueError):
                L.check_ruleset(rule() | update, manifest())

    def test_readonly_client_has_no_post_and_no_credential_is_not_absence(self):
        api = L.GitHubRead(None, None)
        self.assertFalse(hasattr(api, 'post'))
        with self.assertRaises(L.RemoteError):
            L.absent(api, '/git/ref/heads/example')
        self.assertEqual(api.observations[-1]['status'], 'NO_CREDENTIAL')

    def test_writer_cannot_change_protection_or_foreign_ref(self):
        api = L.GitHubWriter('test-never-used', 'admin-never-used')
        with patch.object(api.opener, 'open', side_effect=AssertionError('network')):
            for path, data in [('/rulesets', {}), ('/git/refs', {'ref': 'refs/heads/main'})]:
                with self.assertRaises(ValueError):
                    api.post(path, data)

    def test_404_is_absence_but_403_500_are_not(self):
        api = Api()
        self.assertEqual(L.absent(api, '/absent')['status'], 'ABSENT_404')
        for code in (403, 429, 500):
            api.data['/absent'] = L.RemoteError('/absent', code)
            with self.assertRaises(L.RemoteError):
                L.absent(api, '/absent')

    def test_independent_blockers_produce_pending_not_fake_binding(self):
        api = Api()
        api.data['/rulesets?per_page=100&page=1'] = []
        api.data['/immutable-releases'] = {'enabled': False}
        report = preflight(api)
        self.assertIsNone(report['binding'])
        self.assertIn('ruleset', report['blockers'])
        self.assertIn('immutable_releases', report['blockers'])
        self.assertEqual(report['worlds_started'], 0)

    def test_complete_binding_has_all_frozen_fields(self):
        report = preflight()
        self.assertEqual(report['status'], 'PREFLIGHT_COMPLETE_NOT_CONSUMED')
        self.assertTrue(set(manifest()['run_binding']['required_fields']) <= set(report['binding']))
        self.assertEqual(report['binding']['manifest_publication_commit'], L.PUBLICATION)

    def test_run_attempt_pr_and_python_are_not_execution_admission(self):
        for edit in ({'event': 'pull_request'}, {'run_attempt': 2}, {'python_version': '3.13.5'},
                     {'repository': 'someone/else'}, {'ref': 'refs/heads/another'}):
            report = preflight(context=ctx() | edit)
            self.assertIn('execution_context', report['blockers'])
            self.assertIsNone(report['binding'])

    def test_delta_collision_or_unresolved_claim_stops(self):
        for edit in ({'unresolved_operational_claims': ['unread store']},
                     {'reviewed_through_commit': 'b'*40},
                     {'additional_life_seeds': [manifest()['allocation']['units'][0][2]]},
                     {'source_records': []}):
            report = preflight(receipt=L.canonical(json.loads(delta()) | edit))
            self.assertIn('exclusion_delta', report['blockers'])

    def test_changed_ref_snapshot_invalidates_delta(self):
        api = Api()
        api.data['/git/matching-refs/heads/'] = [{'ref': 'refs/heads/new-consumed-once', 'object': {'sha': 'b'*40}}]
        self.assertIn('exclusion_delta', preflight(api)['blockers'])

    def test_pagination_refuses_duplicate_rows_and_incomplete_total(self):
        api = Api()
        api.data['/x?per_page=100&page=1'] = [{'id': n} for n in range(100)]
        api.data['/x?per_page=100&page=2'] = [{'id': 0}]
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            L.all_pages(api, '/x')
        api.data['/x?per_page=100&page=1'] = {'jobs': [{'id': 1}], 'total_count': 2}
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            L.all_pages(api, '/x', 'jobs')

    def test_ci_requires_both_versions_and_exact_tree(self):
        api = Api()
        api.data['/actions/runs/123'] = {'status': 'completed', 'conclusion': 'success',
            'run_attempt': 1, 'path': L.WORKFLOW, 'head_sha': 'e'*40,
            'repository': {'full_name': L.REPO}, 'head_repository': {'full_name': L.REPO}}
        for h in ('a', 'e'):
            api.data['/git/commits/'+h*40] = {'tree': {'sha': 'f'*40}}
        api.data['/actions/runs/123/jobs?per_page=100&page=1'] = {'total_count': 2, 'jobs': [
            {'id': i+1, 'name': n, 'status': 'completed', 'conclusion': 'success'}
            for i, n in enumerate(sorted(L.TEST_JOBS))]}
        self.assertEqual(L.check_ci(api, 123, ctx())['tree'], 'f'*40)
        api.data['/git/commits/'+'e'*40]['tree']['sha'] = '0'*40
        with self.assertRaisesRegex(ValueError, 'tree'):
            L.check_ci(api, 123, ctx())

    def allocation(self):
        from i3.lab.perception_return_dev_allocation import allocation_bytes
        return allocation_bytes()  # Read-only metadata; never reserve candidates.

    def test_remote_claim_is_once_and_readback_precedes_any_native(self):
        writer = Writer()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)/'control-only'
            result = L.consume_once(writer, preflight(), self.allocation(), root)
            self.assertEqual(writer.calls.count('/git/refs'), 1)
            self.assertTrue((root/'REMOTE_RECEIPT.json').exists())
            self.assertEqual(result.receipt['claim']['run_id'], 321)
            self.assertFalse(list(root.rglob('*.sqlite3')))
            with self.assertRaises(FileExistsError):
                L.consume_once(writer, preflight(), self.allocation(), root)
            self.assertEqual(writer.calls.count('/git/refs'), 1)

    def test_ambiguous_ref_never_admits_even_when_get_would_find_it(self):
        for mode in ('ambiguous', 'wrong'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as d:
                writer = Writer(mode)
                root = Path(d)/'unitless'
                with self.assertRaises((ValueError, L.RemoteError)):
                    L.consume_once(writer, preflight(), self.allocation(), root)
                self.assertEqual(writer.calls.count('/git/refs'), 1)
                self.assertTrue((root/'REMOTE_PENDING.json').exists())
                self.assertTrue((root/'STOP_NO_RETRY.json').exists())
                self.assertFalse((root/'REMOTE_RECEIPT.json').exists())

    def test_stale_or_changed_binding_has_no_remote_writes(self):
        for kind in ('stale', 'hash', 'run'):
            report = preflight()
            if kind == 'stale':
                report['checked_utc'] = (datetime.now(timezone.utc)-timedelta(minutes=3)).isoformat()
            elif kind == 'hash':
                report['binding']['launcher_sha256'] = '0'*64
            else:
                report['binding']['run_id'] += 1
            writer = Writer()
            with tempfile.TemporaryDirectory() as d, self.assertRaises(ValueError):
                L.consume_once(writer, report, self.allocation(), Path(d)/'uncreated')
            self.assertEqual(writer.calls, [])

    def test_prereg_draft_is_rejected_before_asset_download(self):
        api = Api()
        tag = manifest()['custody']['prereg_release_tag']
        api.data['/releases/tags/'+tag] = {'draft': True, 'immutable': True, 'tag_name': tag}
        with self.assertRaisesRegex(ValueError, 'published immutable'):
            L.prereg_readback(api, manifest())
        self.assertEqual(len(api.observations), 1)

    def test_empty_infrastructure_report_still_runs_all_independent_checks(self):
        with patch.object(L.frozen, 'verify', return_value={'status': 'PASS'}):
            report = L.audit_live(Api(), ctx())
        self.assertIn('preregistration', report['blockers'])
        self.assertIn('launcher_ci', report['blockers'])
        self.assertIn('exclusion_delta', report['blockers'])
        self.assertIsNone(report['binding'])
        self.assertEqual(report['checks']['consumption_ref_absent']['status'], 'PASS')

    def test_prereg_checks_downloaded_bytes_not_only_metadata(self):
        api, m = Api(), manifest()
        values = {'OPERATIONAL_MANIFEST_V1.json': L.frozen.MANIFEST.read_bytes(),
                  'OPERATIONAL_MANIFEST_V1.sha256': (L.frozen.MANIFEST_SHA256+'  OPERATIONAL_MANIFEST_V1.json\n').encode(),
                  'OPERATIONAL_EVIDENCE.zip': b'ISOLATED-NON-EXPERIMENTAL-BUNDLE',
                  'BATCH_COMMITMENT_V1.json': b'ISOLATED-COMMITMENT'}
        m['custody']['input_bundle_sha256'] = sha256(values['OPERATIONAL_EVIDENCE.zip']).hexdigest()
        m['local_reservation']['commitment_sha256'] = sha256(values['BATCH_COMMITMENT_V1.json']).hexdigest()
        tag = m['custody']['prereg_release_tag']
        api.data['/releases/tags/'+tag] = {'id': 42, 'draft': False, 'immutable': True, 'tag_name': tag}
        api.data['/git/ref/tags/'+tag] = {'object': {'type': 'commit', 'sha': L.PUBLICATION, 'url': 'fixture'}}
        assets = [{'id': i+1, 'name': n, 'size': len(v)} for i, (n, v) in enumerate(values.items())]
        api.data['/releases/42/assets?per_page=100&page=1'] = assets
        for a in assets:
            api.data['/releases/assets/'+str(a['id'])] = values[a['name']]
        with patch.object(L.frozen, 'verify', return_value={'status': 'STATIC_FIXTURE'}):
            good = L.prereg_readback(api, m)
        self.assertEqual(len(good['assets']), 4)
        api.data['/releases/assets/1'] = b'changed bytes'
        with self.assertRaisesRegex(ValueError, 'downloaded'):
            L.prereg_readback(api, m)
        self.assertTrue(any(x.get('binary') is True for x in api.observations))

    def test_prereg_wrong_target_or_extra_asset_blocks(self):
        api, m = Api(), manifest()
        tag = m['custody']['prereg_release_tag']
        api.data['/releases/tags/'+tag] = {'id': 42, 'draft': False, 'immutable': True, 'tag_name': tag}
        api.data['/git/ref/tags/'+tag] = {'object': {'type': 'commit', 'sha': '0'*40}}
        with self.assertRaisesRegex(ValueError, 'publication'):
            L.prereg_readback(api, m)
        api.data['/git/ref/tags/'+tag] = {'object': {'type': 'commit', 'sha': L.PUBLICATION, 'url': 'fixture'}}
        api.data['/releases/42/assets?per_page=100&page=1'] = [{'id': 1, 'name': 'extra', 'size': 0}]
        with self.assertRaisesRegex(ValueError, 'membership'):
            L.prereg_readback(api, m)

    def run_isolated_dispatch(self, failure=None):
        # The real roster metadata is read, but every native/database writer is
        # replaced. No candidate identity is reserved, instantiated or stepped.
        from contextlib import ExitStack
        from i3.lab.perception_return_batch_readback import _assigned
        payload, m = self.allocation(), manifest()
        events, unit_count = [], []
        def produce(*args, **kw):
            unit_count.append(kw['unit_id'])
            events.append(('native', kw['unit_id']))
            if failure == 'producer':
                raise OSError('isolated storage error')
            return {'receipt_sha256': '1'*64, 'receipt': {'native_head': '2'*64,
                    'status': 'NATIVE_INTERRUPTED' if failure == 'native' else 'NATIVE_TERMINAL'}}
        def anchor(path, a):
            events.append(('anchor', a['unit']))
            return {'artifact_id': 9, 'run_id': a['run_id'], 'unit': a['unit'],
                    'downloaded_anchor_sha256': '0'*64 if failure == 'anchor' else sha256(path.read_bytes()).hexdigest()}
        with tempfile.TemporaryDirectory() as d, ExitStack() as stack:
            root = Path(d)/'control-only'
            lease = L.consume_once(Writer(), preflight(), payload, root)
            reserve = stack.enter_context(patch('i3.lab.engineering_batch_reservation.reserve_batch',
                                                side_effect=lambda *a, **k: events.append(('batch', None))))
            stack.enter_context(patch('tools.i3_dev_native_archive.produce_committed_unit', side_effect=produce))
            stack.enter_context(patch('i3.runtime.native_engineering_session.NativeEngineeringSession.begin',
                                      side_effect=AssertionError('no native life in this test')))
            if failure:
                with self.assertRaises((ValueError, OSError)):
                    L.run_bound_units(m, payload, root, lease, publish_anchor=anchor)
            else:
                L.run_bound_units(m, payload, root, lease, publish_anchor=anchor)
            reserve.assert_called_once()
            self.assertFalse(list(root.rglob('*.sqlite3')))
            dispositions = json.loads((root/'DISPOSITIONS.json').read_bytes())
            self.assertEqual(len(dispositions), 16)
            with self.assertRaisesRegex(ValueError, 'same-process'):
                L.run_bound_units(m, payload, root, lease, publish_anchor=anchor)
        return events, unit_count, dispositions

    def test_fixed_blocks_and_acknowledgment_before_every_next_unit(self):
        events, units, rows = self.run_isolated_dispatch()
        m = manifest()
        expected = [r[0] for block in m['allocation']['blocks'] for r in m['allocation']['units']
                    if r[0].startswith(block+'/')]
        self.assertEqual(units, expected)
        self.assertEqual(events, [('batch', None)] + [e for u in expected for e in [('native', u), ('anchor', u)]])
        self.assertTrue(all(r['custody'] == 'ANCHOR_ACKNOWLEDGED' for r in rows))

    def test_anchor_native_and_storage_failures_stop_all_remaining_units(self):
        for failure in ('anchor', 'native', 'producer'):
            with self.subTest(failure=failure):
                _, units, rows = self.run_isolated_dispatch(failure)
                self.assertEqual(len(units), 1)
                self.assertEqual(sum(r['status'] == 'NOT_STARTED' for r in rows), 15)

    def test_restored_remote_receipt_is_not_a_new_launch_lease(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError, 'same-process'):
                L.run_bound_units(manifest(), self.allocation(), Path(d), {'receipt': 'forged'}, publish_anchor=None)

    def test_orchestrator_does_not_consume_when_live_preflight_is_blocked(self):
        writer = Writer()
        with patch.object(L, 'context', return_value=ctx()), \
             patch.object(L, 'audit_live', return_value={'blockers': ['ruleset']}), \
             patch.object(L, 'consume_once', side_effect=AssertionError('no consumption')):
            with self.assertRaisesRegex(ValueError, 'blocked'):
                L.launch_once(writer, 'never-created', ci_run=123, delta=delta(),
                              publish_anchor=lambda *a: None, preserve_raw=lambda *a: None)
        self.assertEqual(writer.calls, [])

    def test_failed_orchestrator_preserves_partial_raw_without_retry(self):
        from types import SimpleNamespace
        lease = SimpleNamespace(receipt={'fixture': True})
        with patch.object(L, 'context', return_value=ctx()), \
             patch.object(L, 'audit_live', return_value={'blockers': []}), \
             patch.object(L, 'consume_once', return_value=lease), \
             patch.object(L, 'run_bound_units', side_effect=ValueError('native fault')) as run, \
             patch('builtins.print'):
            from unittest.mock import Mock
            preserve = Mock()
            with self.assertRaisesRegex(ValueError, 'native fault'):
                L.launch_once(Writer(), 'never-created', ci_run=123, delta=delta(),
                              publish_anchor=lambda *a: None, preserve_raw=preserve)
            run.assert_called_once()
            preserve.assert_called_once()

    def test_remote_delta_is_downloaded_and_hashed(self):
        import io, zipfile
        raw = delta()
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, 'w') as z:
            z.writestr('EXCLUSION_DELTA.json', raw)
        zipped = stream.getvalue()
        api = Api()
        api.data['/actions/artifacts/99'] = {'id': 99, 'expired': False, 'digest': 'sha256:'+sha256(zipped).hexdigest()}
        api.data['/actions/artifacts/99/zip'] = zipped
        self.assertEqual(L.remote_delta(api, 99, sha256(raw).hexdigest()), raw)
        with self.assertRaisesRegex(ValueError, 'receipt hash'):
            L.remote_delta(api, 99, '0'*64)
