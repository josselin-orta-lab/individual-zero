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


def frozen_allocation_fixture():
    # Read-only metadata export from publication ff640c4388c890962d60713dd96519f50d8ed657,
    # whose exact 274 engine Python files SHA is
    # 6c9c8e3b368eed2002adb85893955378fdbe866f081117c9f85681dee2064e69.
    # This is not the missing operational ZIP, a reservation or native output.
    raw = (Path(__file__).parent / 'fixtures' / 'return_v2_frozen_allocation.json').read_bytes()
    if sha256(raw).hexdigest() != manifest()['allocation']['sha256']:
        raise AssertionError('frozen allocation fixture differs from immutable manifest')
    return raw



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
    def setUp(self):
        # The launcher is exercised with fictitious transports and native
        # callbacks. Keep the historical allocation exact as current source
        # evolves; production still derives and checks the actual allocation.
        from i3.lab import perception_return_dev_allocation as allocation_module
        self.live_allocation_bytes = allocation_module.allocation_bytes
        substitution = patch.object(allocation_module, 'allocation_bytes', side_effect=frozen_allocation_fixture)
        substitution.start()
        self.addCleanup(substitution.stop)

    def test_actual_current_source_allocation_cannot_rebind_frozen_manifest(self):
        frozen_payload = frozen_allocation_fixture()
        actual = self.live_allocation_bytes()
        from i3.runtime.provenance import source_snapshot
        same_source = source_snapshot()['sha256'] == json.loads(frozen_payload)['source_sha256']
        self.assertEqual(actual == frozen_payload, same_source)
        wrong = actual if not same_source else frozen_payload + b' '
        with tempfile.TemporaryDirectory() as d:
            writer = Writer()
            with self.assertRaisesRegex(ValueError, 'allocation differs'):
                L.consume_once(writer, preflight(), wrong, Path(d) / 'uncreated')
            self.assertEqual(writer.calls, [])
            self.assertFalse((Path(d) / 'uncreated').exists())

    def test_receipt_write_failure_after_remote_readback_never_dispatches(self):
        from unittest.mock import Mock, call

        writer = Writer()
        report = preflight()
        real_write = L.write_once

        def write_except_receipt(path, payload):
            if path.name == "REMOTE_RECEIPT.json":
                raise OSError("fixture: local receipt storage unavailable")
            return real_write(path, payload)

        preserve = Mock()
        anchor = Mock()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "control-only"
            with patch.object(L, "context", return_value=ctx()), \
                 patch.object(L, "audit_live", return_value=report), \
                 patch.object(L, "write_once", side_effect=write_except_receipt), \
                 patch.object(writer, "get", wraps=writer.get) as readback, \
                 patch.object(L, "run_bound_units") as run:
                with self.assertRaisesRegex(OSError, "local receipt storage unavailable"):
                    L.launch_once(writer, root, ci_run=123, delta=delta(),
                                  publish_anchor=anchor, preserve_raw=preserve)

                self.assertEqual(writer.calls.count("/git/refs"), 1)
                pending = json.loads((root / "REMOTE_PENDING.json").read_bytes())
                manifest_data = manifest()
                self.assertIn(call("/git/ref/" + L.REF.removeprefix("refs/")),
                              readback.call_args_list)
                self.assertIn(call("/contents/" + manifest_data["remote_reservation"]["marker_path"]
                                   + "?ref=" + pending["commit"]), readback.call_args_list)
                self.assertFalse((root / "REMOTE_RECEIPT.json").exists())
                self.assertFalse(list(root.rglob("*.sqlite3")))
                run.assert_not_called()
                anchor.assert_not_called()
                preserve.assert_called_once_with(root, None, manifest_data["custody"])

    def test_raw_permit_is_identity_bound_and_single_use(self):
        from dataclasses import replace
        from i3.lab.perception_return_dev_allocation import allocation_bytes
        m, payload = manifest(), allocation_bytes()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / 'fixture'
            writer = Writer()
            lease = L.consume_once(writer, preflight(), payload, root)
            with self.assertRaisesRegex(ValueError, 'no issued'):
                L._claim_raw_permission(replace(lease), root, m, payload)
            raw = L._claim_raw_permission(lease, root, m, payload)
            self.assertEqual(raw['claim']['all_unit_claims'], json.loads(payload)['units'])
            self.assertEqual(len(raw['claim']['all_unit_claims']), 16)
            with self.assertRaisesRegex(ValueError, 'no issued'):
                L._claim_raw_permission(lease, root, m, payload)
            with patch('i3.lab.engineering_batch_reservation.reserve_batch') as reserve:
                with self.assertRaisesRegex(ValueError, 'same-process'):
                    L.run_bound_units(m, payload, root, lease, publish_anchor=None)
                reserve.assert_not_called()
            self.assertFalse(list(root.rglob('*.sqlite3')))
            self.assertEqual(writer.calls.count('/git/refs'), 1)

    def test_mutated_receipt_and_matching_disk_cannot_rebind_raw(self):
        from i3.lab.perception_return_dev_allocation import allocation_bytes
        m, payload = manifest(), allocation_bytes()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / 'fixture'
            lease = L.consume_once(Writer(), preflight(), payload, root)
            lease.receipt['claim']['run_id'] += 1
            fake = L.canonical(lease.receipt) + b'\n'
            (root/'REMOTE_RECEIPT.json').write_bytes(fake)
            (root/'REMOTE_PENDING.json').write_bytes(fake)
            with self.assertRaisesRegex(ValueError, 'receipt bytes differ'):
                L._claim_raw_permission(lease, root, m, payload)
            with self.assertRaisesRegex(ValueError, 'no issued'):
                L._claim_raw_permission(lease, root, m, payload)

    def test_wrong_binding_after_claim_stops_raw_publishing(self):
        from i3.lab.perception_return_dev_allocation import allocation_bytes
        m, payload = manifest(), allocation_bytes()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / 'fixture'
            lease = L.consume_once(Writer(), preflight(), payload, root)
            (root/'RUN_BINDING.json').write_bytes(b'changed binding')
            with self.assertRaisesRegex(ValueError, 'marker, roster or native binding differs'):
                L._claim_raw_permission(lease, root, m, payload)

    def test_ambiguous_marker_readback_cannot_recreate_raw_permit(self):
        from i3.lab.perception_return_dev_allocation import allocation_bytes
        m, payload = manifest(), allocation_bytes()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / 'fixture'
            writer = Writer('ambiguous')
            with self.assertRaises(L.RemoteError):
                L.consume_once(writer, preflight(), payload, root)
            # Even a locally reconstructed, matching pending marker cannot issue a permit.
            pending = json.loads((root/'REMOTE_PENDING.json').read_bytes())
            forged = L.ConsumedLaunch(pending, root.resolve(), L.os.getpid())
            with self.assertRaisesRegex(ValueError, 'no issued'):
                L._claim_raw_permission(forged, root, m, payload)
            self.assertEqual(writer.calls.count('/git/refs'), 1)

    def test_actual_launcher_confirmed_claim_fault_preserves_one_real_bound_roster(self):
        from unittest.mock import Mock
        from i3.lab.perception_return_dev_allocation import allocation_bytes
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / 'fixture'
            writer = Writer()
            preserve = Mock()
            with patch.object(L, 'context', return_value=ctx()), \
                 patch.object(L, 'audit_live', return_value=preflight()), \
                 patch.object(L, 'run_bound_units', side_effect=ValueError('fixture native fault')) as run:
                with self.assertRaisesRegex(ValueError, 'fixture native fault'):
                    L.launch_once(writer, root, ci_run=123, delta=delta(),
                                  publish_anchor=Mock(), preserve_raw=preserve)
                run.assert_called_once()
                preserve.assert_called_once()
                self.assertEqual(preserve.call_args.args[1]['claim']['all_unit_claims'], json.loads(allocation_bytes())['units'])
                self.assertEqual(preserve.call_args.args[0],root)
                self.assertEqual(writer.calls.count('/git/refs'),1)
                self.assertFalse(list(root.rglob('*.sqlite3')))

    def test_actual_launcher_ambiguous_claim_only_fallback(self):
        from unittest.mock import Mock
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / 'fixture'
            writer = Writer('ambiguous')
            preserve = Mock()
            with patch.object(L, 'context', return_value=ctx()), \
                 patch.object(L, 'audit_live', return_value=preflight()), \
                 patch.object(L, 'run_bound_units') as run:
                with self.assertRaises(L.RemoteError):
                    L.launch_once(writer, root, ci_run=123, delta=delta(),
                                  publish_anchor=Mock(), preserve_raw=preserve)
                run.assert_not_called()
                preserve.assert_called_once_with(root,None,manifest()['custody'])
                self.assertFalse(list(root.rglob('*.sqlite3')))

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
            if failure == 'anchor_rewrite':
                replacement = dict(a, native_head='3'*64)
                path.write_bytes(L.canonical(replacement) + b'\n')
            if failure == 'anchor_mutation':
                a['native_head'] = '3'*64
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

    def test_publisher_changes_cannot_authenticate_a_different_anchor(self):
        for failure in ('anchor_rewrite', 'anchor_mutation'):
            with self.subTest(failure=failure):
                _, units, rows = self.run_isolated_dispatch(failure)
                self.assertEqual(len(units), 1)
                self.assertEqual(sum(r['status'] == 'NOT_STARTED' for r in rows), 15)
                attempted = next(r for r in rows if r['status'] != 'NOT_STARTED')
                self.assertEqual(attempted['anchor']['native_head'], '2'*64)
                self.assertEqual(attempted['custody'], 'ANCHOR_PENDING')

    def test_restored_remote_receipt_is_not_a_new_launch_lease(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError, 'same-process'):
                L.run_bound_units(manifest(), self.allocation(), Path(d), {'receipt': 'forged'}, publish_anchor=None)

    def test_copied_lease_and_reset_used_flag_cannot_enter_batch(self):
        # Trusted-process API misuse control, never a native or remote test.
        from dataclasses import replace
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)/'control-only'
            payload, m = self.allocation(), manifest()
            writer = Writer()
            lease = L.consume_once(writer, preflight(), payload, root)
            duplicate = replace(lease)
            self.assertIsNot(duplicate, lease)
            with patch('i3.lab.engineering_batch_reservation.reserve_batch',
                       side_effect=ValueError('isolated boundary reached')) as reserve, \
                 patch('tools.i3_dev_native_archive.produce_committed_unit',
                       side_effect=AssertionError('no native producer')), \
                 patch('i3.runtime.native_engineering_session.NativeEngineeringSession.begin',
                       side_effect=AssertionError('no native life')):
                with self.assertRaisesRegex(ValueError, 'same-process'):
                    L.run_bound_units(m, payload, root, duplicate, publish_anchor=None)
                reserve.assert_not_called()
                with self.assertRaisesRegex(ValueError, 'isolated boundary reached'):
                    L.run_bound_units(m, payload, root, lease, publish_anchor=None)
                reserve.assert_called_once()
                lease.used = False
                with self.assertRaisesRegex(ValueError, 'same-process'):
                    L.run_bound_units(m, payload, root, lease, publish_anchor=None)
                reserve.assert_called_once()
            self.assertEqual(writer.calls.count('/git/refs'), 1)
            self.assertFalse(list(root.rglob('*.sqlite3')))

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

class ArtifactMediaAndRunLifeDelta(unittest.TestCase):
    def test_artifact_redirect_media_type_and_no_bearer(self):
        from io import BytesIO
        from email.message import Message
        from urllib.error import HTTPError
        class Response(BytesIO):
            pass
        for path,accept in (("/actions/artifacts/123/zip","application/vnd.github+json"),
                            ("/releases/assets/123","application/octet-stream")):
            api=L.GitHubRead("fictional",None);calls=[]
            def opener(request,timeout):
                calls.append(request)
                if len(calls)==1:
                    self.assertEqual(request.get_header("Authorization"),"Bearer fictional")
                    self.assertEqual(request.get_header("Accept"),accept)
                    hdr=Message();hdr["Location"]="https://example.blob.core.windows.net/fake?signature=fictional"
                    raise HTTPError(request.full_url,302,"redirect",hdr,BytesIO())
                self.assertIsNone(request.get_header("Authorization"))
                return Response(b"fixture")
            with patch.object(api.opener,"open",side_effect=opener):
                self.assertEqual(api.get(path,binary=True),b"fixture")
            self.assertEqual(len(calls),2)
    def test_exact_paired_run_life_catalog_does_not_weaken_unique_namespace(self):
        from tools.i3_history_profile_pair_dev.roster import assigned as paired_assigned
        ref,(path,schema,n,plan_sha)=next(iter(L.PAIRED_RUN_LIFE_DEV_MARKERS.items()));commit='8'*40;api=Api();refs={ref:commit};plan_path=path.removesuffix('CONSUMED_ONCE.json')+'PLAN.json';root=Path(__file__).resolve().parents[2];plan_raw=(root/plan_path).read_bytes();self.assertEqual(sha256(plan_raw).hexdigest(),plan_sha)
        plan=json.loads(plan_raw);assigned=paired_assigned(plan['units']);self.assertEqual(len(assigned),16)
        marker={'schema':schema,'ref':ref,'manifest_sha256':plan_sha,'source_commit':'839c72ebbd00feb923dafb48949b3c6720f9d167','status':'CONSUMED_BEFORE_EXPOSURE_NO_RETRY','assigned':assigned}
        def remote(p,c,raw):api.data['/contents/'+p+'?ref='+c]={'path':p,'encoding':'base64','sha':sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),'content':base64.b64encode(raw).decode()}
        remote(path,commit,L.canonical(marker)+b'\n');remote(plan_path,commit,plan_raw)
        rec={'marker_ref':ref,'marker_commit':commit,'manifest_sha256':plan_sha,'scope':L.PAIRED_SCOPE,'assigned':assigned};d={'additional_internal_run_life_claims':[rec]}
        self.assertEqual(L.check_run_life_delta(d,refs,manifest(),api)['distinct_study_coordinates'],24)
        self.assertEqual(L.check_run_life_delta({}, {},manifest(),api)['distinct_study_coordinates'],0)
        with self.assertRaises(ValueError):L.check_run_life_delta({},refs,manifest(),api)
        bad=deepcopy(rec);bad['scope']='INTERNAL_NATIVE_RUN_LIFE_STUDY_COORDINATES_NOT_SQLITE_BIRTH_INDICES'
        with self.assertRaises(ValueError):L.check_run_life_delta({'additional_internal_run_life_claims':[bad]},refs,manifest(),api)
        for mutate in (lambda a:a[1].update(seed=(1<<255)+42),lambda a:a[2].update(seed=a[0]['seed']),lambda a:a[1].update(arm=a[0]['arm']),lambda a:a[1].update(index=a[0]['index'])):
            bad=deepcopy(rec);mutate(bad['assigned']);bad_marker=marker|{'assigned':bad['assigned']};remote(path,commit,L.canonical(bad_marker)+b'\n')
            with self.assertRaises(ValueError):L.check_run_life_delta({'additional_internal_run_life_claims':[bad]},refs,manifest(),api)
        remote(path,commit,L.canonical(marker)+b'\n');bad_plan=deepcopy(plan);bad_plan['units'][1]['world']['width']=99;remote(plan_path,commit,L.canonical(bad_plan)+b'\n')
        with self.assertRaises(ValueError):L.check_run_life_delta(d,refs,manifest(),api)
        remote(plan_path,commit,plan_raw)
        oref,(opath,oschema,on,osha)=next(iter(L.RUN_LIFE_DEV_MARKERS.items()));ocommit='7'*40;oa=[{'unit':f'ordinary-{i}','index':(1<<255)+i,'seed':(1<<255)+100+i} for i in range(on)];oa[0]['seed']=assigned[0]['seed'];om={'schema':oschema,'ref':oref,'manifest_sha256':osha,'source_commit':'839c72ebbd00feb923dafb48949b3c6720f9d167','status':'CONSUMED_BEFORE_EXPOSURE_NO_RETRY','assigned':oa};remote(opath,ocommit,L.canonical(om)+b'\n');orec={'marker_ref':oref,'marker_commit':ocommit,'manifest_sha256':osha,'scope':'INTERNAL_NATIVE_RUN_LIFE_STUDY_COORDINATES_NOT_SQLITE_BIRTH_INDICES','assigned':oa}
        for records in ([orec,rec],[rec,orec]):
            with self.assertRaises(ValueError):L.check_run_life_delta({'additional_internal_run_life_claims':records},refs|{oref:ocommit},manifest(),api)
    def test_two_exact_paired_namespaces_and_periodic_plan_binding(self):
        root=Path(__file__).resolve().parents[2];api=Api();refs={};records=[]
        prior_catalog={ref:v for ref,v in L.PAIRED_RUN_LIFE_DEV_MARKERS.items() if 'return-support' not in ref and 'mixed-support' not in ref and 'nonperiodic-support' not in ref}
        self.assertEqual(len(prior_catalog),2)
        for i,(ref,(path,schema,n,plan_sha)) in enumerate(prior_catalog.items()):
            commit=str(i+7)*40;refs[ref]=commit;plan_path=path.removesuffix('CONSUMED_ONCE.json')+'PLAN.json';plan_raw=(root/plan_path).read_bytes();self.assertEqual(sha256(plan_raw).hexdigest(),plan_sha)
            plan=json.loads(plan_raw);assigned=[{k:u[k] for k in ('unit','index','seed','pair','arm')} for u in plan['units']];self.assertEqual(len(assigned),n)
            marker={'schema':schema,'ref':ref,'manifest_sha256':plan_sha,'source_commit':'839c72ebbd00feb923dafb48949b3c6720f9d167','status':'CONSUMED_BEFORE_EXPOSURE_NO_RETRY','assigned':assigned}
            for name,raw in ((path,L.canonical(marker)+b'\n'),(plan_path,plan_raw)):
                api.data['/contents/'+name+'?ref='+commit]={'path':name,'encoding':'base64','sha':sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),'content':base64.b64encode(raw).decode()}
            records.append({'marker_ref':ref,'marker_commit':commit,'manifest_sha256':plan_sha,'scope':L.PAIRED_SCOPE,'assigned':assigned})
        for order in (records,records[::-1]):self.assertEqual(L.check_run_life_delta({'additional_internal_run_life_claims':order},refs,manifest(),api)['distinct_study_coordinates'],48)
        self.assertRaises(ValueError,L.check_run_life_delta,{'additional_internal_run_life_claims':records[:1]},refs,manifest(),api)
        ref=records[1]['marker_ref'];path=L.PAIRED_RUN_LIFE_DEV_MARKERS[ref][0].removesuffix('CONSUMED_ONCE.json')+'PLAN.json';key='/contents/'+path+'?ref='+refs[ref];raw=base64.b64decode(api.data[key]['content']);plan=json.loads(raw);plan['units'][0]['period']=99;bad=L.canonical(plan)+b'\n';api.data[key]={'path':path,'encoding':'base64','sha':sha1(b'blob '+str(len(bad)).encode()+b'\0'+bad).hexdigest(),'content':base64.b64encode(bad).decode()}
        self.assertRaises(ValueError,L.check_run_life_delta,{'additional_internal_run_life_claims':records},refs,manifest(),api)

    def test_five_distinct_paired_namespaces_exact_plans(self):
        root=Path(__file__).resolve().parents[2];api=Api();refs={};records=[]
        self.assertEqual(len(L.PAIRED_RUN_LIFE_DEV_MARKERS),5)
        for i,(ref,(path,schema,n,plan_sha)) in enumerate(L.PAIRED_RUN_LIFE_DEV_MARKERS.items()):
            commit=hex(i+6)[2:]*40;refs[ref]=commit;plan_path=path.removesuffix('CONSUMED_ONCE.json')+'PLAN.json';plan_raw=(root/plan_path).read_bytes();self.assertEqual(sha256(plan_raw).hexdigest(),plan_sha)
            plan=json.loads(plan_raw);assigned=[{k:u[k] for k in ('unit','index','seed','pair','arm')} for u in plan['units']];self.assertEqual(len(assigned),n)
            marker={'schema':schema,'ref':ref,'manifest_sha256':plan_sha,'source_commit':'839c72ebbd00feb923dafb48949b3c6720f9d167','status':'CONSUMED_BEFORE_EXPOSURE_NO_RETRY','assigned':assigned}
            for name,raw in ((path,L.canonical(marker)+b'\n'),(plan_path,plan_raw)):
                api.data['/contents/'+name+'?ref='+commit]={'path':name,'encoding':'base64','sha':sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),'content':base64.b64encode(raw).decode()}
            records.append({'marker_ref':ref,'marker_commit':commit,'manifest_sha256':plan_sha,'scope':L.PAIRED_SCOPE,'assigned':assigned})
        for order in (records,records[::-1]):self.assertEqual(L.check_run_life_delta({'additional_internal_run_life_claims':order},refs,manifest(),api)['distinct_study_coordinates'],144)
        self.assertRaises(ValueError,L.check_run_life_delta,{'additional_internal_run_life_claims':records[:2]},refs,manifest(),api)
        ref=records[4]['marker_ref'];path=L.PAIRED_RUN_LIFE_DEV_MARKERS[ref][0].removesuffix('CONSUMED_ONCE.json')+'PLAN.json';key='/contents/'+path+'?ref='+refs[ref];raw=base64.b64decode(api.data[key]['content']);plan=json.loads(raw);plan['units'][0]['world']['width']=99;bad=L.canonical(plan)+b'\n';api.data[key]={'path':path,'encoding':'base64','sha':sha1(b'blob '+str(len(bad)).encode()+b'\0'+bad).hexdigest(),'content':base64.b64encode(bad).decode()};self.assertRaises(ValueError,L.check_run_life_delta,{'additional_internal_run_life_claims':records},refs,manifest(),api)

    def test_additional_run_life_marker_is_not_a_sqlite_birth_index(self):
        refs={};api=Api();records=[]
        for i,(ref,(path,schema,n,plan_sha)) in enumerate(L.RUN_LIFE_DEV_MARKERS.items()):
            commit=str(i+1)*40;refs[ref]=commit
            assigned=[{"unit":f"synthetic-{j}","index":(1<<255)+i*1000+j,"seed":(1<<255)+i*1000+j+100} for j in range(n)]
            marker={"schema":schema,"ref":ref,"manifest_sha256":plan_sha,"source_commit":"839c72ebbd00feb923dafb48949b3c6720f9d167","status":"CONSUMED_BEFORE_EXPOSURE_NO_RETRY","assigned":assigned}
            raw=L.canonical(marker)+b"\n"
            api.data["/contents/"+path+"?ref="+commit]={"path":path,"encoding":"base64","sha":sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),"content":base64.b64encode(raw).decode()}
            records.append({"marker_ref":ref,"marker_commit":commit,"manifest_sha256":plan_sha,"scope":"INTERNAL_NATIVE_RUN_LIFE_STUDY_COORDINATES_NOT_SQLITE_BIRTH_INDICES","assigned":assigned})
        d=json.loads(delta())|{"reviewed_consumption_refs":refs,"additional_internal_run_life_claims":records}
        result=L.check_delta(L.canonical(d),ctx(),refs,manifest(),api)
        self.assertEqual(result["run_life_claims"]["distinct_study_coordinates"],320)
        # A prospective catalog entry is not itself a consumption claim.
        previous_refs = {r: c for r, c in refs.items() if "history-score" not in r}
        previous_records = [r for r in records if r["marker_ref"] in previous_refs]
        previous = d | {"reviewed_consumption_refs": previous_refs, "additional_internal_run_life_claims": previous_records}
        self.assertEqual(L.check_delta(L.canonical(previous),ctx(),previous_refs,manifest(),api)["run_life_claims"]["distinct_study_coordinates"],256)
        for modify in (lambda x:x.pop("additional_internal_run_life_claims"),
                       lambda x:x["additional_internal_run_life_claims"].pop(),
                       lambda x:x["additional_internal_run_life_claims"][0]["assigned"][0].update(seed=1),
                       lambda x:x["additional_internal_run_life_claims"][0].update(marker_commit="f"*40),
                       lambda x:x.update(additional_birth_indices=[1<<255])):
            copy=deepcopy(d);modify(copy)
            with self.assertRaises((ValueError,KeyError)):L.check_delta(L.canonical(copy),ctx(),refs,manifest(),api)
        with self.assertRaises(ValueError):L.check_delta(L.canonical(d),ctx(),refs,manifest())
        unknown=dict(refs)|{"refs/heads/i3-dev-unclassified-study-consumed-once":"9"*40}
        with self.assertRaisesRegex(ValueError,"unclassified internal DEV"):
            L.check_delta(L.canonical(d|{"reviewed_consumption_refs":unknown}),ctx(),unknown,manifest(),api)
