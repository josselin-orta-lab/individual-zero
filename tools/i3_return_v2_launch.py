"""Frozen DEV launcher controls and GET-only live audit. CLI never consumes.

The callable launch path requires a fresh complete binding and explicit custody
adapters. The workflow in this change runs only the read-only CLI and tests.
"""
from __future__ import annotations

import argparse
import base64
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha1, sha256
import io
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import tempfile
from threading import Lock
from weakref import WeakSet, WeakKeyDictionary
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, build_opener, HTTPRedirectHandler
import zipfile

from tools import i3_return_v2_operational_manifest as frozen

REPO = 'josselin-orta-lab/individual-zero'
PUBLICATION = 'ff640c4388c890962d60713dd96519f50d8ed657'
LAUNCHER = 'tools/i3_return_v2_launch.py'
WORKFLOW = '.github/workflows/i3-return-v2-launcher-preflight.yml'
TEST_JOBS = {'launcher-tests (3.11)', 'launcher-tests (3.12)'}
REF = 'refs/heads/i3-dev-return-v2-consumed-once'
HEX = re.compile(r'[0-9a-f]{40}\Z')
canonical = frozen.canonical


def digest(value):
    return sha256(canonical(value)).hexdigest()


def demand(ok, message):
    if not ok:
        raise ValueError(message)


def write_once(path, value):
    with Path(path).open('xb') as f:
        f.write(canonical(value) + b'\n')
        f.flush()
        os.fsync(f.fileno())


class RemoteError(RuntimeError):
    def __init__(self, path, status):
        self.status = status
        super().__init__(f'{path}: HTTP_{status}')


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class GitHubRead:
    """GET only, no automatic retries; never forward a bearer to an asset host."""
    def __init__(self, token, audit_token):
        self.token, self.audit_token = token, audit_token
        self.observations = []
        self.opener = build_opener(_NoRedirect())

    def get(self, path, *, admin=False, binary=False):
        demand((path == '' or path.startswith('/')) and '..' not in path and '#' not in path,
               'repository-local API path required')
        token = self.audit_token if admin else self.token
        if not token:
            self.observations.append({'path': path, 'admin': admin, 'status': 'NO_CREDENTIAL'})
            raise RemoteError(path, 'NO_CREDENTIAL')
        url = 'https://api.github.com/repos/' + REPO + path
        # Actions ZIP endpoint negotiates the redirect as JSON (the real
        # smoke diagnostic observed HTTP 415 with octet-stream). Release
        # asset binary endpoints retain octet-stream.
        actions_zip = binary and re.fullmatch(r'/actions/artifacts/[1-9][0-9]*/zip', path)
        headers = {'Authorization': 'Bearer ' + token,
                   'Accept': 'application/octet-stream' if binary and not actions_zip else 'application/vnd.github+json',
                   'X-GitHub-Api-Version': '2026-03-10', 'User-Agent': 'i3-return-v2-readonly'}
        status = 200
        try:
            try:
                response = self.opener.open(Request(url, headers=headers), timeout=40)
            except HTTPError as exc:
                if not binary or exc.code not in (301, 302, 307):
                    raise
                try:
                    target = exc.headers.get('Location', '')
                    parsed = urlparse(target)
                    demand(parsed.scheme == 'https' and parsed.hostname is not None
                           and parsed.port in (None, 443) and not parsed.username and not parsed.password and not parsed.fragment
                           and (parsed.hostname.endswith('.githubusercontent.com')
                                or parsed.hostname.endswith('.blob.core.windows.net')),
                           'unexpected asset redirect')
                finally:
                    exc.close()
                # Explicitly no Authorization header on the storage request.
                response = self.opener.open(Request(target), timeout=40)
            with response:
                raw = response.read(20000001)
                demand(len(raw) <= 20000000, 'API/asset read exceeds fixed bound')
            data = raw if binary else frozen._json(raw)
            self.observations.append({'path': path, 'admin': admin, 'status': status,
                                      'sha256': sha256(raw).hexdigest(), 'bytes': len(raw),
                                      **({} if binary else {'body': data})})
            return data
        except HTTPError as exc:
            self.observations.append({'path': path, 'admin': admin, 'status': exc.code})
            raise RemoteError(path, exc.code) from None
        except (URLError, TimeoutError, OSError):
            self.observations.append({'path': path, 'admin': admin, 'status': 'UNREACHABLE'})
            raise RemoteError(path, 'UNREACHABLE') from None


class GitHubWriter(GitHubRead):
    """Explicit Git-data writer, distinct from GET-only administrative authority."""
    def post(self, path, payload):
        demand(path in ('/git/blobs', '/git/trees', '/git/commits', '/git/refs'),
               'only create-only Git data operations allowed')
        demand(bool(self.token), 'write credential missing')
        if path == '/git/refs':
            demand(payload.get('ref') == REF, 'foreign consumption reference')
        req = Request('https://api.github.com/repos/' + REPO + path, method='POST',
                      data=canonical(payload), headers={
                          'Authorization': 'Bearer ' + self.token,
                          'Accept': 'application/vnd.github+json',
                          'X-GitHub-Api-Version': '2026-03-10',
                          'Content-Type': 'application/json'})
        try:
            with self.opener.open(req, timeout=40) as response:
                demand(response.status == 201, 'ambiguous Git create status; no retry')
                raw = response.read(2000001)
                demand(len(raw) <= 2000000, 'oversized create response; no retry')
                return frozen._json(raw)
        except HTTPError as exc:
            raise RemoteError(path, exc.code) from None
        except (URLError, TimeoutError, OSError):
            raise RemoteError(path, 'AMBIGUOUS_NO_RETRY') from None


def all_pages(api, path, key=None, *, admin=False):
    rows, seen = [], set()
    for page in range(1, 1001):
        data = api.get(path + ('&' if '?' in path else '?') + f'per_page=100&page={page}', admin=admin)
        part = data[key] if key else data
        demand(type(part) is list, 'collection is not a list')
        for row in part:
            identity = row.get('id', row.get('ref'))
            demand(identity is not None and identity not in seen, 'duplicate/pagination drift')
            seen.add(identity)
        rows.extend(part)
        if len(part) < 100:
            if key and 'total_count' in data:
                demand(len(rows) == data['total_count'], 'incomplete collection')
            return rows
    raise ValueError('pagination limit; incomplete evidence')


def check_ruleset(data, m):
    wanted = m['remote_reservation']['required_protection']
    kinds = {r['type'] for r in data.get('rules', [])}
    demand(data.get('source_type') == 'Repository' and data.get('source') == REPO
           and data.get('target') == wanted['target'] and data.get('enforcement') == 'active'
           and data.get('bypass_actors') == []
           and data.get('conditions', {}).get('ref_name') == {'include': [REF], 'exclude': []}
           and set(wanted['rules']) <= kinds and 'creation' not in kinds,
           'exact active no-bypass protection not established')
    demand(type(data.get('id')) is int and data['id'] > 0, 'invalid ruleset identity')
    return data['id']


def absent(api, path):
    try:
        api.get(path)
    except RemoteError as exc:
        if exc.status == 404:
            return {'path': path, 'status': 'ABSENT_404'}
        raise
    raise ValueError('already exists: ' + path)


def prereg_readback(api, m):
    custody = m['custody']
    release = api.get('/releases/tags/' + custody['prereg_release_tag'])
    demand(release.get('draft') is False and release.get('immutable') is True
           and release.get('tag_name') == custody['prereg_release_tag'],
           'preregistration is not published immutable')
    ref = api.get('/git/ref/tags/' + custody['prereg_release_tag'])['object']
    if ref.get('type') == 'tag':
        ref = api.get('/git/tags/' + ref['sha'])['object']
    demand(ref == {'type': 'commit', 'sha': PUBLICATION, 'url': ref.get('url')},
           'preregistration tag does not resolve to publication commit')
    assets = all_pages(api, f"/releases/{release['id']}/assets")
    demand(len(assets) == len(custody['prereg_assets'])
           and {a['name'] for a in assets} == set(custody['prereg_assets']),
           'preregistration asset membership differs')
    expected = {'OPERATIONAL_MANIFEST_V1.json': frozen.MANIFEST_SHA256,
                'OPERATIONAL_MANIFEST_V1.sha256': sha256((frozen.MANIFEST_SHA256 + '  OPERATIONAL_MANIFEST_V1.json\n').encode()).hexdigest(),
                'OPERATIONAL_EVIDENCE.zip': custody['input_bundle_sha256'],
                'BATCH_COMMITMENT_V1.json': m['local_reservation']['commitment_sha256']}
    result, bundle = [], None
    for a in sorted(assets, key=lambda a: a['name']):
        raw = api.get(f"/releases/assets/{a['id']}", binary=True)
        demand(type(raw) is bytes and sha256(raw).hexdigest() == expected[a['name']]
               and len(raw) == a['size'], 'downloaded preregistration bytes differ')
        result.append({'id': a['id'], 'name': a['name'], 'sha256': sha256(raw).hexdigest(), 'bytes': len(raw)})
        if a['name'] == 'OPERATIONAL_EVIDENCE.zip':
            bundle = raw
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / 'input.zip'
        p.write_bytes(bundle)
        verification = frozen.verify(p)
    return {'release_id': release['id'], 'resolved_commit': PUBLICATION,
            'assets': result, 'verification': verification}


def context():
    e = os.environ
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=frozen.ROOT, text=True).strip()
    return {'manifest_publication_commit': PUBLICATION, 'manifest_sha256': frozen.MANIFEST_SHA256,
            'source_commit': frozen.read_manifest(frozen.MANIFEST.read_bytes())['source']['engine_and_native_transport_commit'],
            'launcher_commit': head, 'launcher_path': LAUNCHER,
            'launcher_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
            'run_id': int(e.get('GITHUB_RUN_ID', '0')), 'run_attempt': int(e.get('GITHUB_RUN_ATTEMPT', '0')),
            'python_version': platform.python_version(),
            'runner_image': e.get('ImageOS', '') + '/' + e.get('ImageVersion', ''),
            'repository': e.get('GITHUB_REPOSITORY'), 'event': e.get('GITHUB_EVENT_NAME'),
            'workflow_ref': e.get('GITHUB_WORKFLOW_REF'), 'ref': e.get('GITHUB_REF')}


def check_ci(api, run_id, ctx):
    demand(type(run_id) is int and run_id > 0 and run_id != ctx['run_id'], 'separate completed launcher CI required')
    run = api.get(f'/actions/runs/{run_id}')
    demand(run.get('status') == 'completed' and run.get('conclusion') == 'success'
           and run.get('run_attempt') == 1 and run.get('path') == WORKFLOW
           and run.get('repository', {}).get('full_name') == REPO
           and run.get('head_repository', {}).get('full_name') == REPO, 'foreign/incomplete CI')
    tested = api.get('/git/commits/' + run['head_sha'])['tree']['sha']
    current = api.get('/git/commits/' + ctx['launcher_commit'])['tree']['sha']
    demand(tested == current, 'launcher CI tree differs')
    jobs = all_pages(api, f'/actions/runs/{run_id}/jobs', 'jobs')
    selected = [j for j in jobs if j['name'] in TEST_JOBS]
    demand(len(selected) == 2 and {j['name'] for j in selected} == TEST_JOBS
           and all(j['status'] == 'completed' and j['conclusion'] == 'success' for j in selected),
           'both exact-source launcher test versions required')
    return {'run_id': run_id, 'head_sha': run['head_sha'], 'tree': tested,
            'jobs': [{'id': j['id'], 'name': j['name']} for j in selected]}


# These ordinary native run_life DEV coordinates are not signed-64-bit
# NativeEngineeringSession birth slots. Preserve both namespaces explicitly;
# do not put study indices into the historical SQLite birth-index inventory.
RUN_LIFE_DEV_MARKERS = {
    'refs/heads/i3-dev-phase-settlement-20261230-consumed-once': (
        'docs/research/studies/i3-native-phase-settlement-dev-20261230/CONSUMED_ONCE.json',
        'i3-phase-settlement-consumed/v1', 8,
        '5e01cf46b0ce9b07b3489a3d1afd64a9a73b6bea20504938122ba30cb4443c29'),
    'refs/heads/i3-dev-funding-boundary-20261230-consumed-once': (
        'docs/research/studies/i3-native-funding-boundary-dev-20261230/CONSUMED_ONCE.json',
        'i3-funding-boundary-consumed/v1', 16,
        'c46f0f390542338680f5ab37e936fdfc267f809d2e1e1a45834312c39c7e7420'),
    'refs/heads/i3-dev-decision-boundary-20261230-consumed-once': (
        'docs/research/studies/i3-native-decision-boundary-dev-20261230/CONSUMED_ONCE.json',
        'i3-decision-boundary-consumed/v1', 16,
        '713d28ce02ab70b09f3062e9c1131def2d878418eee847e290889544816ef7fb'),
    'refs/heads/i3-dev-funded-prefix-20261230-consumed-once': (
        'docs/research/studies/i3-native-funded-prefix-dev-20261230/CONSUMED_ONCE.json',
        'i3-funded-prefix-consumed/v1', 32,
        'b0fbbe354c6de2f62b4471aff1fba45d3f539d33bb7d67b584a27043aaad3540'),
    'refs/heads/i3-dev-learning-transition-20261230-consumed-once': (
        'docs/research/studies/i3-native-learning-transition-dev-20261230/CONSUMED_ONCE.json',
        'i3-learning-transition-consumed/v1', 24,
        '9fac5c2102f3c1d850062b087bed3b8e3c4f61518c15adc0ee473b7fb1bbbcb0'),
    'refs/heads/i3-dev-birth-site-return-20261230-consumed-once': (
        'docs/research/studies/i3-native-birth-site-return-dev-20261230/CONSUMED_ONCE.json',
        'i3-birth-site-return-consumed/v1', 32,
        '5de058123bb1f47aed23b72999755e9acbe88f6444d6420739b790f5588f64db'),
    'refs/heads/i3-dev-history-score-20261230-consumed-once': (
        'docs/research/studies/i3-native-history-score-dev-20261230/CONSUMED_ONCE.json',
        'i3-history-score-consumed/v1', 32,
        'a2b12a9dd0d2bf21cd6de69abcaac567518c6d860f1832ff118068b8ee6a31fe'),
}


# Distinct deliberately matched DEV namespace; unlike ordinary run_life markers,
# a seed may occur exactly twice ONLY inside a preassigned explicit pair. The
# exact plan is independently read from the consumed commit and pinned by SHA.
PAIRED_RUN_LIFE_DEV_MARKERS = {
    'refs/heads/i3-dev-history-profile-pair-20261230-consumed-once': (
        'docs/research/studies/i3-native-history-profile-pair-dev-20261230/CONSUMED_ONCE.json',
        'i3-history-profile-pair-consumed/v1', 16,
        '312da7eb36a39e9e6720345ec4810ac85f7c7fdd0f8426ea1a7ed0350d4ab209'),
    'refs/heads/i3-dev-history-periodic-pair-20261230-consumed-once': (
        'docs/research/studies/i3-native-history-periodic-pair-dev-20261230/CONSUMED_ONCE.json',
        'i3-history-periodic-pair-consumed/v1', 16,
        '405624c63a04f94cb6ecd04a32fbc8927ca5e34fa5b2c64a212c47926fb30668'),
    'refs/heads/i3-dev-history-return-support-20261230-consumed-once': (
        'docs/research/studies/i3-native-history-return-support-dev-20261230/CONSUMED_ONCE.json',
        'i3-history-return-support-consumed/v1', 16,
        'ec5d50ebf182315eb42d1216d645d4fe02756cd004bf8f5fc5406dbff0959eff'),
    'refs/heads/i3-dev-history-mixed-support-20261230-consumed-once': (
        'docs/research/studies/i3-native-history-mixed-support-dev-20261230/CONSUMED_ONCE.json',
        'i3-history-mixed-support-consumed/v1', 16,
        '72da5713329aabc9858ac168763d4c578ee8d885e7eda079d7960e3cb6b6f80b'),
    'refs/heads/i3-dev-history-nonperiodic-support-20261230-consumed-once': (
        'docs/research/studies/i3-native-history-nonperiodic-support-dev-20261230/CONSUMED_ONCE.json',
        'i3-history-nonperiodic-support-consumed/v1', 32,
        '7226e42181bff8f3df6b68c19ebb7d16deede44362705f02e413665ba00e9db6'),
}
PAIRED_SCOPE='INTERNAL_NATIVE_RUN_LIFE_MATCHED_PAIR_COORDINATES_NOT_SQLITE_BIRTH_INDICES'

def check_run_life_delta(d, refs, m, api):
    records = d.get('additional_internal_run_life_claims', [])
    demand(type(records) is list, 'invalid run_life claim records')
    catalog=set(RUN_LIFE_DEV_MARKERS)|set(PAIRED_RUN_LIFE_DEV_MARKERS)
    demand(not set(RUN_LIFE_DEV_MARKERS).intersection(PAIRED_RUN_LIFE_DEV_MARKERS),'overlapping marker catalogs')
    expected = set(refs).intersection(catalog)
    unknown = {ref for ref in refs if ref.startswith('refs/heads/i3-dev-')
               and ref.endswith('-consumed-once') and ref not in catalog and ref != REF}
    demand(not unknown, 'unclassified internal DEV consumption marker')
    seen = set()
    occupied = set()
    for rec in records:
        demand(type(rec) is dict and set(rec)=={'marker_ref','marker_commit','manifest_sha256','scope','assigned'},
               'invalid run_life claim shape')
        ref = rec['marker_ref']
        demand(type(ref) is str and ref in expected and ref not in seen and api is not None,
               'foreign/duplicate/unread run_life claim')
        seen.add(ref)
        paired=ref in PAIRED_RUN_LIFE_DEV_MARKERS
        path, schema, count, plan_sha = (PAIRED_RUN_LIFE_DEV_MARKERS if paired else RUN_LIFE_DEV_MARKERS)[ref]
        commit = rec['marker_commit']
        demand(type(commit) is str and HEX.fullmatch(commit) and refs[ref] == commit
               and rec['manifest_sha256'] == plan_sha
               and rec['scope'] == (PAIRED_SCOPE if paired else 'INTERNAL_NATIVE_RUN_LIFE_STUDY_COORDINATES_NOT_SQLITE_BIRTH_INDICES'),
               'run_life claim binding differs')
        result = api.get('/contents/' + path + '?ref=' + commit)
        demand(result.get('encoding') == 'base64' and result.get('path') == path,
               'run_life marker path/encoding differs')
        raw = base64.b64decode(result['content'])
        demand(result.get('sha') == sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),
               'run_life marker blob differs')
        marker = frozen._json(raw)
        demand(raw == canonical(marker)+b'\n'
               and marker.get('schema') == schema and marker.get('ref') == ref
               and marker.get('manifest_sha256') == plan_sha
               and marker.get('source_commit') == '839c72ebbd00feb923dafb48949b3c6720f9d167'
               and marker.get('status') == 'CONSUMED_BEFORE_EXPOSURE_NO_RETRY'
               and marker.get('assigned') == rec['assigned'], 'run_life marker coordinates differ')
        assigned=rec['assigned']
        demand(type(assigned) is list and len(assigned)==count, 'run_life roster differs')
        if paired:
            if ref=='refs/heads/i3-dev-history-profile-pair-20261230-consumed-once':
                from tools.i3_history_profile_pair_dev.roster import assigned as project,check_plan_pairs,check_roster
                plan_schema='i3-native-history-profile-pair-dev-20261230/v1'
            elif ref=='refs/heads/i3-dev-history-periodic-pair-20261230-consumed-once':
                from tools.i3_history_periodic_pair_dev.roster import assigned as project,check_plan_pairs,check_roster
                plan_schema='i3-native-history-periodic-pair-dev-20261230/v1'
            elif ref=='refs/heads/i3-dev-history-return-support-20261230-consumed-once':
                from tools.i3_history_return_support_dev.roster import assigned as project,check_plan_pairs,check_roster
                plan_schema='i3-native-history-return-support-dev-20261230/v1'
            elif ref=='refs/heads/i3-dev-history-mixed-support-20261230-consumed-once':
                from tools.i3_history_mixed_support_dev.roster import assigned as project,check_plan_pairs,check_roster
                plan_schema='i3-native-history-mixed-support-dev-20261230/v1'
            elif ref=='refs/heads/i3-dev-history-nonperiodic-support-20261230-consumed-once':
                from tools.i3_history_nonperiodic_support_dev.roster import assigned as project,check_plan_pairs,check_roster
                plan_schema='i3-native-history-nonperiodic-support-dev-20261230/v1'
            else:raise ValueError('unclassified paired namespace')
            plan_path=path.removesuffix('CONSUMED_ONCE.json')+'PLAN.json';plan_reply=api.get('/contents/'+plan_path+'?ref='+commit)
            demand(plan_reply.get('encoding')=='base64' and plan_reply.get('path')==plan_path,'paired plan path differs')
            plan_raw=base64.b64decode(plan_reply['content']);demand(plan_reply.get('sha')==sha1(b'blob '+str(len(plan_raw)).encode()+b'\0'+plan_raw).hexdigest() and sha256(plan_raw).hexdigest()==plan_sha,'paired plan byte identity differs')
            plan=frozen._json(plan_raw);demand(plan_raw==canonical(plan)+b'\n' and plan.get('schema')==plan_schema and plan.get('engine_source_commit')==marker['source_commit'] and project(plan['units'])==assigned,'paired plan/marker roster differs')
            coords=check_plan_pairs(plan);demand(coords==check_roster(assigned) and not occupied.intersection(coords),'paired coordinate overlap');occupied.update(coords)
            continue
        units=set()
        for row in assigned:
            demand(type(row) is dict and set(row)=={'unit','index','seed'} and type(row['unit']) is str
                   and bool(row['unit']) and row['unit'] not in units, 'run_life roster row differs')
            units.add(row['unit'])
            for k in ('index','seed'):
                value=row[k]
                demand(type(value) is int and value.bit_length()==256 and value>0
                       and value not in occupied, 'run_life coordinate width or duplication')
                occupied.add(value)
    demand(seen==expected,'known operational run_life consumed marker omitted')
    demand(not occupied.intersection(r[k] for r in m['allocation']['units'] for k in (1,2)),
           'run_life coordinate overlaps frozen Return V2')
    return {'verified_marker_refs':sorted(seen),'distinct_study_coordinates':len(occupied),
            'scope':'REVIEWED_256_BIT_RUN_LIFE_NOT_SQLITE_BIRTH_INDEX_OR_GLOBAL_HISTORY'}

def check_delta(raw, ctx, refs, m, api=None):
    demand(raw is not None, 'reviewed final exclusion-delta receipt missing')
    d = frozen._json(raw)
    demand(d.get('schema') == 'i3-return-v2-exclusion-delta/v1'
           and d.get('manifest_sha256') == frozen.MANIFEST_SHA256
           and d.get('reviewed_through_commit') == ctx['launcher_commit']
           and d.get('reviewed_consumption_refs') == refs
           and d.get('unresolved_operational_claims') == []
           and type(d.get('reviewer')) is str and bool(d['reviewer'].strip())
           and type(d.get('source_records')) is list and bool(d['source_records']),
           'incomplete/unresolved/source-mismatched exclusion delta')
    for field, column in [('additional_birth_indices', 1), ('additional_life_seeds', 2)]:
        values = d.get(field)
        demand(type(values) is list and all(type(v) is int and 0 <= v < 2**128 for v in values)
               and values == sorted(set(values)), 'invalid delta inventory')
        demand(not set(values).intersection(r[column] for r in m['allocation']['units']), 'delta candidate collision')
    studies=check_run_life_delta(d,refs,m,api)
    return {'sha256': sha256(raw).hexdigest(), 'scope': 'REVIEWED_OPERATIONAL_DELTA_NOT_GLOBAL_HISTORY','run_life_claims':studies}


def audit_live(api, ctx, *, ci_run=None, delta=None):
    """Accumulate independent blockers. Never manufacture a ready binding."""
    m = frozen.read_manifest(frozen.MANIFEST.read_bytes())
    report = {'schema': 'i3-return-v2-live-preflight/v1', 'checked_utc': datetime.now(timezone.utc).isoformat(),
              'context': ctx, 'checks': {}, 'blockers': [], 'phase': 'PREFLIGHT_ONLY',
              'experimental_reservations': 0, 'worlds_started': 0}
    def check(name, fn):
        try:
            value = fn()
            report['checks'][name] = {'status': 'PASS', 'value': value}
            return value
        except (RemoteError, ValueError, KeyError, TypeError, OSError) as exc:
            report['checks'][name] = {'status': 'BLOCKED', 'reason': str(exc)}
            report['blockers'].append(name)
            return None
    check('frozen_source', frozen.verify)
    def repo_access():
        r = api.get('')
        demand(r['full_name'] == REPO, 'repository identity differs')
        return {'repository_id': r['id'], 'full_name': r['full_name']}
    accessible = check('repository', repo_access)
    def rules():
        matches = []
        for summary in all_pages(api, '/rulesets'):
            if summary.get('target') != 'branch' or summary.get('enforcement') != 'active':
                continue
            data = api.get('/rulesets/' + str(summary['id']), admin=True)
            if data.get('conditions', {}).get('ref_name', {}).get('include') == [REF]:
                check_ruleset(data, m)
                matches.append(data)
        demand(len(matches) == 1, 'one exact active no-bypass ruleset required')
        return matches[0]
    protection = check('ruleset', rules)
    def immutable():
        p = api.get('/immutable-releases', admin=True)
        demand(p.get('enabled') is True, 'immutable releases not enabled/proven')
        return p
    policy = check('immutable_releases', immutable)
    if accessible is not None:
        check('consumption_ref_absent', lambda: absent(api, '/git/ref/' + REF.removeprefix('refs/')))
        for phase in ('raw', 'cold'):
            tag = m['custody'][phase + '_release_tag']
            check(phase + '_release_absent', lambda tag=tag: absent(api, '/releases/tags/' + tag))
            check(phase + '_tag_absent', lambda tag=tag: absent(api, '/git/ref/tags/' + tag))
    else:
        report['blockers'].append('absence_not_admissible_without_repository_access')
    prereg = check('preregistration', lambda: prereg_readback(api, m))
    ci = check('launcher_ci', lambda: check_ci(api, ci_run, ctx))
    def consumption_refs():
        # GET matching-refs is not paginated; never silently truncate it locally.
        rows = api.get('/git/matching-refs/heads/')
        demand(type(rows) is list and len({r['ref'] for r in rows}) == len(rows), 'invalid refs snapshot')
        # Bind every branch, not just names guessed to be consumption markers.
        # The reviewer classifies claims; an unfamiliar name cannot disappear.
        return {r['ref']: r['object']['sha'] for r in sorted(rows, key=lambda r: r['ref'])}
    refs = check('operational_ref_snapshot', consumption_refs)
    delta_checked = check('exclusion_delta', lambda: check_delta(delta, ctx, refs, m, api)) if refs is not None else None
    def execution_context():
        demand(ctx['repository'] == REPO and ctx['event'] == 'workflow_dispatch'
               and ctx['ref'] == 'refs/heads/main' and ctx['run_attempt'] == 1
               and ctx['run_id'] > 0 and HEX.fullmatch(ctx['launcher_commit'])
               and ctx['python_version'].startswith('3.12.') and ctx['runner_image'].strip('/')
               and ctx['workflow_ref'] == REPO + '/' + WORKFLOW + '@refs/heads/main',
               'manual main first-attempt Python 3.12 context required')
        run = api.get(f"/actions/runs/{ctx['run_id']}")
        demand(run.get('id') == ctx['run_id'] and run.get('head_sha') == ctx['launcher_commit'] and run.get('run_attempt') == 1
               and run.get('event') == 'workflow_dispatch' and run.get('path') == WORKFLOW
               and run.get('repository', {}).get('full_name') == REPO, 'run identity differs')
        return {'id': run['id'], 'head_sha': run['head_sha']}
    check('execution_context', execution_context)
    report['status'] = 'BLOCKED' if report['blockers'] else 'PREFLIGHT_COMPLETE_NOT_CONSUMED'
    report['binding'] = None
    if not report['blockers']:
        report['binding'] = {k: ctx[k] for k in m['run_binding']['required_fields'] if k in ctx}
        report['binding'].update(schema=m['run_binding']['schema'], launcher_ci_run=ci['run_id'],
            exclusion_delta_receipt_sha256=delta_checked['sha256'], ruleset_id=protection['id'],
            ruleset_readback_sha256=digest(protection), immutable_releases_readback_sha256=digest(policy),
            prereg_release_id=prereg['release_id'], prereg_assets_readback_sha256=digest(prereg['assets']))
        demand(set(m['run_binding']['required_fields']) <= set(report['binding']), 'incomplete binding')
    report['observations'] = getattr(api, 'observations', [])
    return report


@dataclass(eq=False)
class ConsumedLaunch:
    receipt: dict
    root: Path
    pid: int
    used: bool = False


# Identity registry for the trusted launcher process, not a security sandbox
# or durable remote authority. Copies/local receipt reconstruction are not
# issued leases; a failed invocation cannot rearm a consumed object.
_issued_leases = WeakSet()
_raw_permits = WeakKeyDictionary()
_lease_lock = Lock()


def consume_once(writer, report, allocation, directory):
    """Single remote linearization. Caller must obtain report afresh in this run.

    `writer` is a narrow repository Git-data adapter, NEVER the audit token.
    No SQLite, World, retry, PATCH or DELETE occurs in this function.
    """
    m = frozen.read_manifest(frozen.MANIFEST.read_bytes())
    b = report.get('binding')
    demand(report.get('status') == 'PREFLIGHT_COMPLETE_NOT_CONSUMED' and report.get('blockers') == []
           and type(b) is dict and b['run_attempt'] == 1, 'incomplete preflight cannot consume')
    age = (datetime.now(timezone.utc) - datetime.fromisoformat(report['checked_utc'])).total_seconds()
    demand(0 <= age < 120, 'stale preflight; refresh before consumption')
    demand(sha256(allocation).hexdigest() == m['allocation']['sha256'], 'allocation differs')
    demand(set(m['run_binding']['required_fields']) <= set(b)
           and b.get('schema') == m['run_binding']['schema']
           and b['manifest_sha256'] == frozen.MANIFEST_SHA256
           and b['manifest_publication_commit'] == PUBLICATION
           and b['source_commit'] == m['source']['engine_and_native_transport_commit']
           and b['launcher_path'] == LAUNCHER
           and b['launcher_sha256'] == sha256(Path(__file__).read_bytes()).hexdigest()
           and b['run_id'] == report['context']['run_id']
           and b['ruleset_readback_sha256'] == digest(report['checks']['ruleset']['value'])
           and b['immutable_releases_readback_sha256'] == digest(report['checks']['immutable_releases']['value'])
           and b['prereg_assets_readback_sha256'] == digest(report['checks']['preregistration']['value']['assets'])
           and all(c['status'] == 'PASS' for c in report['checks'].values()), 'runtime binding differs')
    root = Path(directory)
    root.mkdir(exist_ok=False)
    write_once(root / 'RUN_BINDING.json', b)
    write_once(root / 'PREFLIGHT.json', report)
    claim = {'schema': 'i3-return-v2-remote-claim/v1', 'manifest_sha256': frozen.MANIFEST_SHA256,
             'allocation_sha256': m['allocation']['sha256'],
             'exclusions_review_sha256': m['reviewed_exclusions']['review_sha256'],
             'batch_sha256': m['local_reservation']['commitment_sha256'],
             'runtime_binding_sha256': sha256(canonical(b) + b'\n').hexdigest(),
             'source_pin_map_sha256': m['source']['source_pin_map_sha256'],
             'all_unit_claims': frozen._json(allocation)['units'],
             'prereg_release_readback': report['checks']['preregistration']['value'],
             'protection_readback': report['checks']['ruleset']['value'],
             'claimed_utc': datetime.now(timezone.utc).isoformat(),
             **{k: b[k] for k in ('source_commit', 'launcher_commit', 'launcher_path', 'launcher_sha256', 'run_id', 'run_attempt')}}
    raw = canonical(claim) + b'\n'
    blob = writer.post('/git/blobs', {'content': raw.decode(), 'encoding': 'utf-8'})['sha']
    demand(blob == sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest(), 'marker blob differs')
    base_tree = writer.get('/git/commits/' + b['launcher_commit'])['tree']['sha']
    tree = writer.post('/git/trees', {'base_tree': base_tree, 'tree': [
        {'path': m['remote_reservation']['marker_path'], 'mode': '100644', 'type': 'blob', 'sha': blob}]})['sha']
    commit = writer.post('/git/commits', {'message': 'dev(i3): consume return V2 lot once before any birth',
                          'tree': tree, 'parents': [b['launcher_commit']]})['sha']
    demand(HEX.fullmatch(commit), 'invalid reservation commit')
    pending = {'commit': commit, 'marker_blob': blob, 'marker_sha256': sha256(raw).hexdigest(),
               'claim': claim, 'ref': REF}
    write_once(root / 'REMOTE_PENDING.json', pending)
    try:
        response = writer.post('/git/refs', {'ref': REF, 'sha': commit})
        demand(response.get('ref') == REF and response.get('object', {}).get('sha') == commit,
               'ambiguous ref create; no birth or retry')
        readback = writer.get('/git/ref/' + REF.removeprefix('refs/'))
        marker = writer.get('/contents/' + m['remote_reservation']['marker_path'] + '?ref=' + commit)
        demand(readback.get('object', {}).get('sha') == commit
               and marker.get('sha') == blob and base64.b64decode(marker['content']) == raw, 'reservation readback differs')
    except Exception:
        write_once(root / 'STOP_NO_RETRY.json', {'state': 'AMBIGUOUS_OR_FAILED_REMOTE_CLAIM_NO_BIRTH'})
        raise
    write_once(root / 'REMOTE_RECEIPT.json', pending)
    lease = ConsumedLaunch(pending, root.resolve(), os.getpid())
    with _lease_lock:
        _issued_leases.add(lease)
        _raw_permits[lease] = sha256(canonical(pending) + b"\n").hexdigest()
    return lease


def run_bound_units(m, allocation, root, remote_receipt, *, publish_anchor):
    """Existing native producer, strict block order and acknowledged per-unit custody.

    Only call in the same process after successful consume_once. The supplied
    publisher must upload an Actions artifact and read it back; it is not an
    in-memory substitute for the production custody adapter.
    """
    from i3.lab.perception_return_batch_readback import _assigned
    from i3.lab import engineering_batch_reservation as batch
    from i3.lab import perception_return_dev_design as design
    from i3.modules.genome import midpoint
    from tools.i3_dev_native_archive import produce_committed_unit
    root = Path(root)
    demand(m == frozen.read_manifest(frozen.MANIFEST.read_bytes()), 'frozen manifest differs')
    with _lease_lock:
        demand(type(remote_receipt) is ConsumedLaunch and not remote_receipt.used
               and remote_receipt.pid == os.getpid() and remote_receipt.root == root.resolve()
               and remote_receipt in _issued_leases,
               'fresh same-process consumption lease required; never restore/retry')
        _issued_leases.remove(remote_receipt)
        remote_receipt.used = True
    remote_receipt = remote_receipt.receipt
    demand(frozen._json((root / 'REMOTE_RECEIPT.json').read_bytes()) == remote_receipt,
           'retained remote receipt differs')
    demand(remote_receipt['claim']['allocation_sha256'] == m['allocation']['sha256'], 'remote allocation differs')
    roster = _assigned(allocation, m['allocation']['sha256'])
    work, anchors = root / 'batch', root / 'anchors'
    work.mkdir(exist_ok=False)
    anchors.mkdir(exist_ok=False)
    batch_sha = m['local_reservation']['commitment_sha256']
    batch.reserve_batch(work, tuple(r[3] for r in roster), allocation_sha256=m['allocation']['sha256'],
                        inventory_sha256=m['reviewed_exclusions']['review_sha256'], expected_batch_sha256=batch_sha)
    rows = {r[0]: {'unit': r[0], 'status': 'NOT_STARTED'} for r in roster}
    try:
        for repeat in m['allocation']['blocks']:
            for unit, condition, block, claim in roster:
                if block != repeat:
                    continue
                shape, interval, phase = condition.split('/')
                geometry = next(g for g in design.GEOMETRIES if g[0] == shape)
                target = root / 'units' / unit
                target.parent.mkdir(parents=True, exist_ok=True)
                rows[unit]['status'] = 'ATTEMPT_ENTERED'
                result = produce_committed_unit(target, work, claim=claim,
                    spec=design.spec(geometry, int(interval[1:]), int(phase[1:])), genome=midpoint(),
                    unit_id=unit, allocation_sha256=m['allocation']['sha256'], batch_sha256=batch_sha, horizon=design.HORIZON)
                anchor = {'unit': unit, 'run_id': remote_receipt['claim']['run_id'],
                          'receipt_sha256': result['receipt_sha256'], 'native_head': result['receipt']['native_head']}
                path = anchors / (unit + '.json')
                path.parent.mkdir(parents=True, exist_ok=True)
                expected_bytes = canonical(anchor) + b'\n'
                expected_sha = sha256(expected_bytes).hexdigest()
                write_once(path, anchor)
                demand(path.read_bytes() == expected_bytes, 'local anchor differs before publication')
                rows[unit].update(status=result['receipt']['status'], anchor=anchor, custody='ANCHOR_PENDING')
                publication_anchor = dict(anchor)
                ack = publish_anchor(path, publication_anchor)
                demand(publication_anchor == anchor and path.read_bytes() == expected_bytes,
                       'publisher changed sealed anchor; stop before next unit')
                demand(type(ack) is dict and type(ack.get('artifact_id')) is int and ack['artifact_id'] > 0
                       and ack.get('run_id') == anchor['run_id'] and ack.get('unit') == unit
                       and ack.get('downloaded_anchor_sha256') == expected_sha,
                       'remote anchor not acknowledged; stop before next unit')
                rows[unit].update(custody='ANCHOR_ACKNOWLEDGED', acknowledgment=ack)
                demand(result['receipt']['status'] == 'NATIVE_TERMINAL', 'native/storage interruption; no retry')
    finally:
        write_once(root / 'DISPOSITIONS.json', list(rows.values()))
    return list(rows.values())


def _claim_raw_permission(lease, directory, m, allocation):
    """Issue one publication receipt only from the actual successful in-process claim.

    This registry is not a security sandbox or an off-host authority. Read-only
    classification of a marker found after an uncertain POST never issues it.
    """
    with _lease_lock:
        demand(type(lease) is ConsumedLaunch and lease in _raw_permits,
               'no issued raw-publication permit')
        pinned = _raw_permits.pop(lease)
        _issued_leases.discard(lease)  # preserving the batch closes unused native authority
    root = Path(directory)
    demand(root.resolve() == lease.root and lease.pid == os.getpid(),
           'raw-publication context differs')
    demand(not (root / 'STOP_NO_RETRY.json').exists(), 'ambiguous claim cannot publish raw')
    raw = canonical(lease.receipt) + b'\n'
    demand(sha256(raw).hexdigest() == pinned
           and (root / 'REMOTE_RECEIPT.json').read_bytes() == raw
           and (root / 'REMOTE_PENDING.json').read_bytes() == raw,
           'raw-publication receipt bytes differ')
    receipt = frozen._json(raw)
    claim = receipt['claim']
    marker = canonical(claim) + b'\n'
    demand(sha256(allocation).hexdigest() == m['allocation']['sha256']
           and claim['all_unit_claims'] == frozen._json(allocation)['units']
           and len(claim['all_unit_claims']) == m['allocation']['maximum_lives']
           and claim['manifest_sha256'] == frozen.MANIFEST_SHA256
           and claim['allocation_sha256'] == m['allocation']['sha256']
           and claim['batch_sha256'] == m['local_reservation']['commitment_sha256']
           and receipt['ref'] == REF and HEX.fullmatch(receipt['commit'])
           and receipt['marker_sha256'] == sha256(marker).hexdigest()
           and receipt['marker_blob'] == sha1(b'blob ' + str(len(marker)).encode() + b'\0' + marker).hexdigest()
           and claim['runtime_binding_sha256'] == sha256((root / 'RUN_BINDING.json').read_bytes()).hexdigest(),
           'raw-publication marker, roster or native binding differs')
    return receipt


def _preserve_after_launch(lease, directory, m, allocation, preserve_raw):
    try:
        receipt = _claim_raw_permission(lease, directory, m, allocation)
    except Exception:
        preserve_raw(Path(directory), None, m['custody'])
        raise
    preserve_raw(Path(directory), receipt, m['custody'])


def launch_once(writer, directory, *, ci_run, delta, publish_anchor, preserve_raw):
    """Explicit in-process orchestration; never called by the read-only workflow.

    Production adapters must be source-reviewed and preserve original/partial
    raw bytes remotely. A failure still invokes preservation and never restarts.
    """
    demand(callable(publish_anchor) and callable(preserve_raw), 'real custody adapters required')
    report = audit_live(writer, context(), ci_run=ci_run, delta=delta)
    demand(not report['blockers'], 'live preflight blocked: ' + ','.join(report['blockers']))
    from i3.lab.perception_return_dev_allocation import allocation_bytes
    m = frozen.read_manifest(frozen.MANIFEST.read_bytes())
    allocation = allocation_bytes()
    try:
        lease = consume_once(writer, report, allocation, directory)
    except Exception:
        # Pending/ambiguous claims go to the fallback, never authorize raw/cold publication.
        preserve_raw(Path(directory), None, m['custody'])
        raise
    try:
        result = run_bound_units(m, allocation, directory, lease, publish_anchor=publish_anchor)
    except BaseException as failure:
        try:
            _preserve_after_launch(lease, directory, m, allocation, preserve_raw)
        except Exception as custody_error:
            failure.add_note('Raw custody failed: ' + type(custody_error).__name__ + '; no retry')
        raise
    else:
        _preserve_after_launch(lease, directory, m, allocation, preserve_raw)
        return result


def remote_delta(api, artifact_id, expected_sha):
    demand(type(artifact_id) is int and artifact_id > 0
           and isinstance(expected_sha, str) and re.fullmatch(r'[0-9a-f]{64}', expected_sha),
           'exact exclusion-delta artifact and content hash required')
    metadata = api.get(f'/actions/artifacts/{artifact_id}')
    demand(metadata.get('id') == artifact_id and metadata.get('expired') is False,
           'delta artifact unavailable')
    raw = api.get(f'/actions/artifacts/{artifact_id}/zip', binary=True)
    demand(metadata.get('digest') == 'sha256:' + sha256(raw).hexdigest(), 'delta ZIP digest differs')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        demand(z.namelist() == ['EXCLUSION_DELTA.json'] and z.infolist()[0].file_size <= 2000000,
               'delta artifact must contain exactly one bounded receipt')
        data = z.read('EXCLUSION_DELTA.json')
    demand(sha256(data).hexdigest() == expected_sha, 'delta receipt hash differs')
    return data


def main(argv=None):
    p = argparse.ArgumentParser(description='GET-only live preflight; no consume/execute CLI')
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--ci-run', type=int)
    p.add_argument('--delta', type=Path)
    p.add_argument('--delta-artifact', type=int)
    p.add_argument('--delta-sha256')
    args = p.parse_args(argv)
    if (args.delta_artifact is None) != (args.delta_sha256 is None):
        p.error('--delta-artifact and --delta-sha256 must be supplied together')
    if args.delta is not None and args.delta_artifact is not None:
        p.error('choose one delta source')
    if args.delta_artifact is not None and (
        args.delta_artifact <= 0 or not re.fullmatch(r'[0-9a-f]{64}', args.delta_sha256)
    ):
        p.error('exact positive delta artifact ID and lowercase SHA-256 required')
    api = GitHubRead(os.environ.get('GITHUB_TOKEN'), os.environ.get('F1L_PROTECTION_AUDIT_TOKEN'))
    delta = args.delta.read_bytes() if args.delta else None
    delta_error = None
    if args.delta_artifact is not None:
        try:
            delta = remote_delta(api, args.delta_artifact, args.delta_sha256)
        except (ValueError, KeyError, TypeError, RemoteError, zipfile.BadZipFile) as exc:
            delta_error = str(exc)
    report = audit_live(api, context(), ci_run=args.ci_run, delta=delta)
    if delta_error:
        report['delta_retrieval_failure'] = delta_error
    args.output.mkdir(exist_ok=False)
    write_once(args.output / 'LIVE_PREFLIGHT.json', report)
    name = 'RUN_BINDING.json' if report['binding'] else 'RUN_BINDING_PENDING.json'
    write_once(args.output / name, report['binding'] or {
        'schema': 'i3-return-v2-pending-binding/v1', 'admissible': False,
        'available_context': report['context'], 'missing_or_failed': report['blockers']})
    print(canonical({'status': report['status'], 'blockers': report['blockers'],
                     'experimental_reservations': 0, 'worlds_started': 0}).decode())


if __name__ == '__main__':
    main()
