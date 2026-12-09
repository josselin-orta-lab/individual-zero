"""Read-only verification of the frozen return DEV contract; never admission.

No network, reservation, archive production, native step or replay entrypoint.
The optional evidence ZIP is content-addressed, not an external attestation.
"""
import argparse
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path, PurePosixPath
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'docs/research/studies/i3-return-geometry-dev-v2/OPERATIONAL_MANIFEST_V1.json'
MANIFEST_SHA256 = '5d0ba3605ed6c3e801cbcf3dadfcac181793eaf465fa46ed2b5f93cc02b02085'


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False).encode('utf-8')


def _json(raw):
    def pairs(items):
        data = {}
        for k, v in items:
            if k in data:
                raise ValueError('duplicate evidence key')
            data[k] = v
        return data
    def nonfinite(_):
        raise ValueError('nonfinite evidence')
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=nonfinite)


def read_manifest(raw):
    if type(raw) is not bytes or sha256(raw).hexdigest() != MANIFEST_SHA256:
        raise ValueError('frozen operational manifest bytes differ')
    m = _json(raw)
    if raw != canonical(m) + b'\n':
        raise ValueError('noncanonical operational manifest')
    return m


def check_seed_inventory(raw, *, digest, count, candidate_seeds):
    if sha256(raw).hexdigest() != digest:
        raise ValueError('exclusion inventory bytes differ')
    values = _json(raw)
    if (type(values) is not list or len(values) != count
            or any(type(v) is not int or not 0 <= v < 2**128 for v in values)
            or values != sorted(set(values)) or raw != canonical(values)):
        raise ValueError('invalid sorted exclusion inventory')
    if set(values).intersection(candidate_seeds):
        raise ValueError('candidate seed conflicts with reviewed exclusions')
    return len(values)


def check_bundle(path, m, allocation):
    raw = Path(path).read_bytes()
    custody = m['custody']
    if (len(raw) != custody['input_bundle_bytes']
            or sha256(raw).hexdigest() != custody['input_bundle_sha256']):
        raise ValueError('frozen input bundle bytes differ')
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        names = archive.namelist()
        if (len(names) != len(set(names)) or sum(i.file_size for i in archive.infolist()) > 20000000
                or any(PurePosixPath(n).is_absolute() or '..' in PurePosixPath(n).parts
                       or '\\' in n for n in names)):
            raise ValueError('unsafe input bundle')
        pins = _json(archive.read('SHA256.json'))
        if set(names) != set(pins) | {'SHA256.json'}:
            raise ValueError('input bundle membership differs')
        data = {}
        for name, pin in pins.items():
            value = archive.read(name)
            if len(value) != pin['bytes'] or sha256(value).hexdigest() != pin['sha256']:
                raise ValueError('input bundle member differs: ' + name)
            data[name] = value
    if data['ALLOCATION_V2.json'] != allocation:
        raise ValueError('bundle allocation differs from exact V2')
    exclusions = m['reviewed_exclusions']
    if sha256(data['EXCLUSIONS_REVIEW_V1.json']).hexdigest() != exclusions['review_sha256']:
        raise ValueError('reviewed exclusion scope differs')
    seed_gzip = data[exclusions['excluded_seed_asset']]
    if sha256(seed_gzip).hexdigest() != exclusions['excluded_seed_gzip_sha256']:
        raise ValueError('compressed exclusion inventory differs')
    with gzip.GzipFile(fileobj=io.BytesIO(seed_gzip)) as stream:
        decoded = stream.read(16000001)
    if len(decoded) > 16000000:
        raise ValueError('exclusion inventory too large')
    count = check_seed_inventory(decoded, digest=exclusions['combined_sorted_seed_sha256'],
                                 count=exclusions['combined_distinct_life_seeds'],
                                 candidate_seeds=[r[2] for r in m['allocation']['units']])
    source_map = data['SOURCE_PIN_MAP.json']
    if sha256(source_map).hexdigest() != m['source']['source_pin_map_sha256']:
        raise ValueError('source pin map differs')
    return count


def verify(evidence_bundle=None):
    m = read_manifest(MANIFEST.read_bytes())
    sidecar = MANIFEST.with_suffix('.sha256').read_text(encoding='ascii')
    if sidecar != MANIFEST_SHA256 + '  OPERATIONAL_MANIFEST_V1.json\n':
        raise ValueError('manifest sidecar differs')
    # Pure constructors only: no World, Mind, reservation or native step.
    from i3.lab.perception_return_dev_allocation import allocation_bytes
    from i3.lab.engineering_batch_reservation import batch_bytes
    from i3.runtime.birth_reservation import make_reservation
    from i3.runtime.provenance import source_snapshot

    allocation = allocation_bytes()
    if sha256(allocation).hexdigest() != m['allocation']['sha256']:
        raise ValueError('source-bound V2 allocation changed')
    rows = _json(allocation)['units']
    if [[r['unit'], r['claim']['birth_index'], r['claim']['life_seed']] for r in rows] != m['allocation']['units']:
        raise ValueError('assigned roster changed')
    source = source_snapshot()
    if (source['sha256'] != m['source']['engine_sha256']
            or len(source['files']) != m['source']['engine_files']):
        raise ValueError('frozen engine source differs')
    transport = m['source']['native_transport']
    if sha256((ROOT / transport['path']).read_bytes()).hexdigest() != transport['sha256']:
        raise ValueError('frozen original transport differs')
    keys = ('birth_index', 'life_seed', 'source_sha256', 'world_sha256', 'genome_sha256')
    claims = tuple(make_reservation(**{k: row['claim'][k] for k in keys}) for row in rows)
    payload = batch_bytes(claims, allocation_sha256=m['allocation']['sha256'],
                          inventory_sha256=m['reviewed_exclusions']['review_sha256'])
    if sha256(payload).hexdigest() != m['local_reservation']['commitment_sha256']:
        raise ValueError('local commitment bytes differ')
    checked = check_bundle(evidence_bundle, m, allocation) if evidence_bundle else None
    return {'status': 'FROZEN_CONTRACT_STATIC_PASS', 'manifest_sha256': MANIFEST_SHA256,
            'allocation_sha256': m['allocation']['sha256'], 'assigned_units': len(rows),
            'reviewed_seeds_rechecked': checked,
            'input_evidence': 'BYTES_RECHECKED' if evidence_bundle else 'NOT_CHECKED',
            'remote_reservation_and_destinations': 'NOT_CHECKED',
            'launch_authority': 'NONE', 'global_freshness': 'NOT_ESTABLISHED',
            'new_reservations': 0, 'new_worlds': 0}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence-bundle', type=Path)
    args = parser.parse_args(argv)
    print(canonical(verify(args.evidence_bundle)).decode('utf-8'))


if __name__ == '__main__':
    main()
