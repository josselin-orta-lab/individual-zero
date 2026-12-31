"""Fixed thirteen DEV cold corpus, distinct controls and actual paid-content arms.

Read-only: no engine import, no reservation, no pooled effect, no native run.
The two new studies extend, rather than change, previous frozen reducers.
"""
import collections
import importlib
import os
import sys
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_eleven_dev_ledger as E

REGISTRY_SHA = '63aa1c848416a957bf4ec69d1e2ff1464eab9b8b24da21dd3d7d29ffcc6bdddf'
ELEVEN = 'docs/research/studies/i3-internal-eleven-cohort-ledger-20261230'
NONPERIODIC = 'history-nonperiodic-support'
PRIVATE = 'personal-transition-visible-masked'
NEW_STUDIES = (NONPERIODIC, PRIVATE)


def source_pins(repo, pins):
    for rel, sha in pins.items():
        path = repo / rel
        L.need(L.h(L.read(path)) == sha, 'cold dependency source differs: ' + rel)
    for rel in pins:
        path = repo / rel
        name = rel.removesuffix('.py').replace('/', '.').removesuffix('.__init__')
        module = importlib.import_module(name)
        L.need(Path(module.__file__).resolve() == path, 'foreign cold dependency: ' + rel)


def private_inventory(root, spec, plan):
    root = Path(root)
    L.need(root.is_absolute() and root.resolve() == root and root.is_dir(), 'unsafe private evidence root')
    raw = L.read(root / 'CUSTODY_INVENTORY.json')
    L.need(L.h(raw) == spec['inventory_sha256'], 'private inventory digest differs')
    inv = L.strict(raw)
    L.need(inv['schema'] == 'i3-private-transition-originals-inventory/v1'
           and inv['classification'] == 'INTERNAL_DEV_ORIGINALS_NO_EXTERNAL_ATTESTATION'
           and inv['scientific_verdict'] == 'NOT_ISSUED', 'private inventory scope differs')
    expected = set(L.ROOT_MEMBERS)
    dirs = set()
    for i, unit in enumerate(plan['units']):
        base = f'unit-{i:02}'
        # The nested occurrence directory is derived from the exact externally
        # pinned allocation and arm, not an arbitrary path in the inventory.
        key = L.h(L.canon([spec['plan_sha256'], unit['index']])[:-1])
        dirs |= {base, base + '/' + key}
        expected |= {base + '/' + n for n in L.UNIT_MEMBERS}
        expected |= {base + '/' + key + '/' + n for n in ('CLAIM.json', 'ENTERED.json')}
        if i % 2:
            expected.add(base + '/PAIR.json')
    names = [row['path'] for row in inv['files']]
    L.need(len(names) == len(set(names)) and set(names) == expected, 'private inventory roster differs')
    actual_files, actual_dirs = set(), set()
    for p in root.rglob('*'):
        L.need(not p.is_symlink() and p.resolve() == p, 'unsafe private original path')
        rel = p.relative_to(root).as_posix()
        if p.is_file(): actual_files.add(rel)
        elif p.is_dir(): actual_dirs.add(rel)
        else: raise PermissionError('nonregular private original')
    L.need(actual_files == expected | {'CUSTODY_INVENTORY.json'} and actual_dirs == dirs,
           'private original files or directories differ')
    total = 0
    for row in inv['files']:
        L.need(set(row) == {'path','bytes','sha256','git_blob_sha1'} and type(row['bytes']) is int
               and row['bytes'] > 0, 'private inventory member shape')
        b = L.read(root / row['path'])
        L.need(len(b) == row['bytes'] and L.h(b) == row['sha256']
               and L.blob(b) == row['git_blob_sha1'], 'private original bytes differ')
        total += len(b)
    L.need(total == inv['total_bytes'] and total + len(raw) == spec['total_bytes']
           and len(actual_files) == spec['files'], 'private custody totals differ')
    return {'files': len(actual_files), 'bytes': total + len(raw), 'inventory_sha256': L.h(raw)}


def private_audit(repo, root, spec, seen):
    source_pins(repo, spec['source_pins'])
    from tools.i3_private_transition_dev import contract as C, verify as V
    root = Path(root)
    L.need(root.is_absolute() and root.resolve() == root and root.is_dir(), 'unsafe private evidence root')
    pb, cb = L.read(root / 'PLAN.json'), L.read(root / 'COLD_REPORT.json')
    L.need(L.h(pb) == spec['plan_sha256'] and L.h(cb) == spec['cold_sha256'], 'private plan or cold digest differs')
    plan, cold = L.strict(pb), L.strict(cb)
    coords = C.check_plan(plan)
    L.need(plan['schema'] == spec['schema'] and len(coords) == spec['numeric_coordinates']
           and not seen & coords and plan['custody']['claim_ref'] == spec['claim_ref']
           and plan['custody']['originals_ref'] == spec['originals_ref'], 'private coordinates or reference differ')
    binding = spec['external_binding']
    L.need(binding['marker_commit'] == spec['consumed_commit'] and binding['plan_sha256'] == spec['plan_sha256'],
           'private independently pinned context differs')
    L.need(cold['external_binding'] == binding and cold['assigned'] == cold['sealed'] == spec['assigned']
           and cold['complete_pairs'] == spec['paired_seeds'] and cold['motor_ticks'] == spec['motor_ticks']
           and cold['status'] == 'DEV_PAID_CONTENT_CONTRAST_COVERAGE_PASS'
           and cold['contrasting_pairs'] == 13 and cold['roots_with_both_blocks'] == ['compact3x2','compact4x2']
           and cold['partial_originals'] == [] and cold['scientific_verdict'] == 'NOT_ISSUED'
           and cold['external_independence'] == 'NOT_ESTABLISHED', 'private cohort disposition differs')
    custody = private_inventory(root, spec, plan)
    L.need(L.canon(V.verify(root, binding)) == cb and private_inventory(root, spec, plan) == custody,
           'private cold readback differs')
    source_pins(repo, spec['source_pins'])
    terminals = collections.Counter(row['terminal'] for row in cold['receipts'])
    L.need(set(terminals) <= {'dead','censored'} and sum(terminals.values()) == spec['assigned'],
           'private terminal roster differs')
    seen.update(coords)
    return {'study': spec['study'], 'schema': spec['schema'], 'assigned': spec['assigned'],
            'sealed': cold['sealed'], 'motor_ticks': cold['motor_ticks'], 'terminal': dict(terminals),
            'dev_status': cold['status'], 'paired_seeds': cold['complete_pairs'],
            'numeric_coordinates': len(coords), 'contrasting_pairs': cold['contrasting_pairs'],
            'roots_with_both_blocks': cold['roots_with_both_blocks'],
            'plan_sha256': spec['plan_sha256'], 'cold_sha256': spec['cold_sha256'],
            'original_commit': spec['original_commit'], 'consumed_commit': spec['consumed_commit'],
            'originals_ref': spec['originals_ref'], 'claim_ref': spec['claim_ref'], 'custody': custody,
            'reduction': 'BYTE_IDENTICAL_ENGINE_FREE_COLD_READBACK_ONLY'}


def audit(repo, registry, old_roots, additional_roots):
    repo = Path(repo)
    L.need(repo.is_absolute() and repo.resolve() == repo, 'invalid repo path')
    reg_raw = L.read(Path(registry))
    L.need(L.h(reg_raw) == REGISTRY_SHA, 'unknown thirteen-study registry')
    reg = L.strict(reg_raw)
    L.need(Path(E.__file__).resolve() == repo / 'tools/i3_internal_eleven_dev_ledger.py'
           and L.h(L.read(repo / 'tools/i3_internal_eleven_dev_ledger.py')) == reg['eleven_verifier_sha256'],
           'frozen eleven-study reducer differs')
    old_reg = repo / ELEVEN / 'REGISTRY.json'
    old_report = repo / ELEVEN / 'COHORT_LEDGER.json'
    L.need(L.h(L.read(old_reg)) == reg['eleven_registry_sha256']
           and L.h(L.read(old_report)) == reg['eleven_report_sha256'], 'frozen eleven-study snapshot differs')
    rm = L.read(Path(old_roots))
    old_map, extra_map = L.strict(rm), L.strict(L.read(Path(additional_roots)))
    L.need(set(extra_map) == set(NEW_STUDIES) and len(old_map) == 11 and
           len(set(old_map.values()) | set(extra_map.values())) == 13, 'distinct root mapping required')
    L.need(not {'i3.runtime.life','i3.modules.world'} & set(sys.modules), 'native runtime loaded')
    old = E.audit(repo, old_reg, old_roots)
    L.need(L.canon(old) == L.read(old_report) and L.read(Path(old_roots)) == rm,
           'eleven-study cold readback differs')
    seen = set()
    # Read exact plan bytes from the verified old studies to establish cross-study
    # disjointness. Pair duplication is intentional within each matched study.
    for row in old['ordinary_studies'] + old['paired_studies']:
        pb = L.read(Path(old_map[row['study']]) / 'PLAN.json')
        L.need(L.h(pb) == row['plan_sha256'], 'old plan changed during audit')
        plan = L.strict(pb)
        coords = {u[k] for u in plan['units'] for k in ('index','seed')}
        L.need(len(coords) == row['numeric_coordinates'] and not seen & coords, 'old study coordinate conflict')
        seen |= coords
    L.need(len(seen) == 416, 'eleven-study namespace differs')
    s12, s13 = reg['additional_studies']
    L.need((s12['study'],s13['study']) == NEW_STUDIES, 'new study roster differs')
    source_pins(repo, reg['supplemental_source_pins'])
    p12 = E.audit_pair(repo, extra_map[NONPERIODIC], s12, seen)
    source_pins(repo, reg['supplemental_source_pins'])
    L.need(p12['secondary_coverage']['return_support_coverage'] == 'DEV_NONPERIODIC_MIXED_RETURN_CONTRAST_COVERAGE_PASS',
           'nonperiodic coverage differs')
    p13 = private_audit(repo, extra_map[PRIVATE], s13, seen)
    L.need(not {'i3.runtime.life','i3.modules.world'} & set(sys.modules), 'native runtime imported')
    ordinary, controls, content = old['ordinary_studies'], old['paired_studies'] + [p12], [p13]
    rows = ordinary + controls + content
    totals = {'studies':len(rows),'assigned':sum(x['assigned'] for x in rows),
              'motor_ticks':sum(x['motor_ticks'] for x in rows),
              'paired_seed_count':sum(x['paired_seeds'] for x in controls + content),
              'numeric_study_coordinates':len(seen),'original_files':sum(x['custody']['files'] for x in rows),
              'original_bytes':sum(x['custody']['bytes'] for x in rows)}
    L.need(totals == reg['expected_totals'], 'thirteen-study totals differ')
    return {'schema':'i3-internal-thirteen-cohort-ledger/v1','registry_sha256':L.h(reg_raw),
            'eleven_report_sha256':reg['eleven_report_sha256'],
            'status':'THIRTEEN_DISTINCT_INTERNAL_DEV_COLD_REPORTS_BYTE_IDENTICAL',
            'totals':totals,'ordinary_studies':ordinary,'matched_observer_controls':controls,
            'paid_content_studies':content,'combined_gate':'NONE','scientific_verdict':'NOT_ISSUED',
            'external_independence':'NOT_ESTABLISHED',
            'scope':'Technical evidence counts only; matched controls and paid-content intervention remain distinct. No pooled effect, independent sample claim or scientific admission.'}


if __name__ == '__main__':
    repo, registry, old_roots, new_roots, output = sys.argv[1:]
    out = Path(output)
    L.need(out.is_absolute() and out.parent.resolve() == out.parent and not out.exists(), 'fresh output required')
    report = L.canon(audit(repo,registry,old_roots,new_roots))
    with out.open('xb') as f:
        f.write(report); f.flush(); os.fsync(f.fileno())
    print(L.h(report),len(report))
