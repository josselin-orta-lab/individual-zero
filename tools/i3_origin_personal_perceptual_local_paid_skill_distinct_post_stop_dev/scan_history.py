"""Read-only draft/future coordinate review of forensic and current Git history."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from tools import i3_internal_thirty_four_dev_ledger as S
from tools.i3_origin_personal_perceptual_local_paid_skill_dev.prior import PRIOR
from .scan_payload import candidate, patterns
from tools.i3_exact_coordinate_match import CoordinateMatcher
from .stops import STOPS,refs as stopped_refs

BUNDLE_SHA='bdc24bead0fc32fbc7d1e982ffa3ac130b16a135c6014c3a0e02036f0f4e399a'
NEW_CLAIM='refs/heads/i3-dev-personal-perceptual-local-paid-skill-distinct-post-stop-20270101-consumed-once'
NEW_ORIGINALS='refs/heads/i3-dev-personal-perceptual-local-paid-skill-distinct-post-stop-20270101-originals'


def refs_from(raw):
    refs={}
    for line in raw.decode('ascii').splitlines():
        sha,ref=line.split('\t')
        L.need(re.fullmatch('[a-f0-9]{40}',sha) and ref.startswith(('refs/heads/','refs/tags/')) and ref not in refs,
               'invalid or duplicate current ref')
        refs[ref]=sha
    L.need(bool(refs) and 'refs/heads/main' in refs,'missing current refs or main')
    return refs


def prior_refs(repo,registry):
    rr=L.read(Path(registry));L.need(L.h(rr)==S.REGISTRY_SHA,'unknown thirty-four registry')
    report=L.read(Path(repo)/S.HERE/'COHORT_LEDGER.json');L.need(L.h(report)=='b7d7be247e558c79669c164510fed237ba1175d19dc5b59ed290a18f61f10109','thirty-four report digest differs');old=L.strict(report)
    rows=[v for k in S.CATEGORIES+('personal_perceptual_gap_two_retained_paid_studies',) for v in old[k]]
    refs={s['claim_ref']:s['consumed_commit'] for s in rows};refs.update({s['originals_ref']:s['original_commit'] for s in rows})
    L.need(len(rows)==34 and len(refs)==68 and refs=={k:v for p in PRIOR for k,v in ((p['claim_ref'],p['consumed_commit']),(p['originals_ref'],p['original_commit']))},'thirty-four claim/original roster incomplete')
    return refs|stopped_refs()


def validate_refs(refs,expected):
    L.need(NEW_CLAIM not in refs and NEW_ORIGINALS not in refs and all(s['forbidden_originals_ref'] not in refs for s in STOPS),'candidate reference already present')
    L.need(all(refs.get(k)==v for k,v in expected.items()),'prior original or claim differs')
    unknown={k for k in refs if k.startswith('refs/heads/i3-dev-') and k.endswith(('-consumed-once','-originals','-stopped')) and k not in expected}
    L.need(not unknown,'unreviewed internal operation: '+','.join(sorted(unknown)))


def scan(repo,registry,candidate_raw,mirror,refs_raw,bundle):
    nums=candidate(candidate_raw)
    refs=refs_from(refs_raw);expected=prior_refs(repo,registry);validate_refs(refs,expected)
    bundle=Path(bundle);mirror=Path(mirror)
    L.need(bundle.is_file() and bundle.resolve()==bundle and L.h(L.read(bundle,128*1024*1024))==BUNDLE_SHA,'forensic bundle differs')
    L.need(mirror.is_dir() and mirror.resolve()==mirror,'unsafe mirror')
    def git(*args,input=None):return subprocess.check_output(['git','--git-dir='+str(mirror),*args],input=input)
    before=git('for-each-ref','--format=%(refname) %(objectname)')
    for ref,sha in refs.items():
        local='refs/review/'+ref.removeprefix('refs/')
        L.need(git('rev-parse',local).decode().strip()==sha,'reviewed mirror ref differs '+ref)
    # Verify all exact bundle heads are included in the traversed graph,
    # rather than trusting only the bundle checksum.
    heads=git('bundle','list-heads',str(bundle)).splitlines()
    L.need(bool(heads),'forensic bundle has no heads')
    objects=git('rev-list','--objects','--all').splitlines()
    ids=sorted({line.split(b' ',1)[0] for line in objects})
    idset=set(ids)
    L.need(all(line.split()[0] in idset for line in heads),'forensic bundle head missing from retained graph')
    info=git('cat-file','--batch-check=%(objectname) %(objecttype) %(objectsize)',input=b'\n'.join(ids)+b'\n').splitlines()
    L.need(len(info)==len(ids) and all(line.split()[0]==oid and len(line.split())==3 for line,oid in zip(info,ids)),
           'reachable inventory incomplete')
    blobs=[(x.split()[0],int(x.split()[2])) for x in info if x.split()[1]==b'blob']
    p={term for n in nums for term in patterns(n)}
    matcher=CoordinateMatcher(nums)
    matches=[];total=0
    with subprocess.Popen(['git','--git-dir='+str(mirror),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as stream:
        for oid,size in blobs:
            stream.stdin.write(oid+b'\n');stream.stdin.flush()
            L.need(stream.stdout.readline().split()==[oid,b'blob',str(size).encode()],'blob identity')
            raw=stream.stdout.read(size);L.need(len(raw)==size and stream.stdout.read(1)==b'\n','blob bytes missing')
            total+=size
            if matcher.match_patterns(raw):matches.append(oid.decode())
        stream.stdin.close();L.need(stream.wait()==0,'git batch failed')
    L.need(git('for-each-ref','--format=%(refname) %(objectname)')==before,'mirror refs changed during scan')
    return {'schema':'i3-internal-dev-thirty-four-plus-four-stopped-history-review/v1','status':'MATCH_STOP' if matches else 'NO_MATCH_REVIEWED_HISTORY_ONLY',
            'scope':'FORENSIC_PLUS_VERIFIED_CURRENT_REFS_REACHABLE_GIT_ONLY_NOT_GLOBAL_OR_UNTRACKED_PAYLOAD',
            'global_freshness':'NOT_ESTABLISHED','historical_bundle_sha256':BUNDLE_SHA,'forensic_bundle_heads':len(heads),
            'reviewed_live_ref_snapshot_sha256':L.h(L.canon(refs)[:-1]),'reviewed_live_refs':len(refs),'retained_refs_sha256':hashlib.sha256(before).hexdigest(),
            'reachable_objects':len(ids),'blob_count':len(blobs),'blob_bytes':total,'candidate_numbers':len(nums),
            'candidate_sha256':L.h(candidate_raw),'coordinate_set_sha256':L.h(L.canon(nums)),
            'patterns':len(p),'matching_blob_ids':matches,'reviewed_prior_internal_refs':len(expected),'reviewed_stopped_reservations':4}

if __name__=='__main__':
    repo,registry,candidates,mirror,refs,bundle=sys.argv[1:]
    print(L.canon(scan(repo,registry,L.read(Path(candidates)),mirror,L.read(Path(refs)),bundle)).decode(),end='')
