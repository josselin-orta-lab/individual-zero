"""Read-only exhaustive reachable Git blob scan of a reviewed local mirror.

The historical forensic snapshot and later verified public refs are retained
in one independent local copy. Draft output never satisfies a live plan.
Scans exact numeric decimal, hex lower/upper and raw big/little-endian forms.
"""
import hashlib,json,re,subprocess,sys
from pathlib import Path
from .contract import canon,h,digest,need,coordinate_set,n256,check_plan
BUNDLE='bdc24bead0fc32fbc7d1e982ffa3ac130b16a135c6014c3a0e02036f0f4e399a'
def scan(plan_raw,repo,refs_raw,bundle):
    need(h(Path(bundle).read_bytes())==BUNDLE,'forensic bundle differs')
    p=json.loads(plan_raw);need(plan_raw==canon(p)+b'\n','plan bytes');draft=p.get('status')=='DESIGN_ONLY_NO_SOURCE_CI_OR_RESERVATION'
    if not draft:check_plan(p)
    nums=coordinate_set(p['units']);need(len(nums)==80 and all(n256(n) for n in nums),'candidate coordinates')
    repo=Path(repo);need(repo.is_dir() and repo.resolve()==repo,'local independent mirror')
    def git(*args,input=None):return subprocess.check_output(['git','--git-dir='+str(repo),*args],input=input)
    refs={}
    for line in refs_raw.decode('ascii').splitlines():
        sha,ref=line.split('\t');need(re.fullmatch('[a-f0-9]{40}',sha) and ref.startswith(('refs/heads/','refs/tags/')) and ref not in refs,'reference shape');refs[ref]=sha
    need(bool(refs),'missing current refs')
    for ref,sha in refs.items():
        local='refs/review/'+ref.removeprefix('refs/')
        need(git('rev-parse',local).decode().strip()==sha,'reviewed ref differs '+ref)
    patterns=set()
    for n in nums:patterns.update((str(n).encode(),format(n,'x').encode(),format(n,'X').encode(),n.to_bytes(32,'big'),n.to_bytes(32,'little')))
    pat=re.compile(b'|'.join(re.escape(x) for x in sorted(patterns)))
    objects=git('rev-list','--objects','--all').splitlines();ids=sorted({line.split(b' ',1)[0] for line in objects})
    info=git('cat-file','--batch-check=%(objectname) %(objecttype) %(objectsize)',input=b'\n'.join(ids)+b'\n').splitlines();need(len(info)==len(ids),'object inventory incomplete')
    blobs=[(x.split()[0],int(x.split()[2])) for x in info if x.split()[1]==b'blob'];print('scan',len(ids),len(blobs),sum(s for _,s in blobs),file=sys.stderr)
    matches=[];total=0
    with subprocess.Popen(['git','--git-dir='+str(repo),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as stream:
        for oid,size in blobs:
            stream.stdin.write(oid+b'\n');stream.stdin.flush();head=stream.stdout.readline().split();need(head==[oid,b'blob',str(size).encode()],'blob identity')
            raw=stream.stdout.read(size);need(len(raw)==size and stream.stdout.read(1)==b'\n','blob bytes');total+=size
            if pat.search(raw):matches.append(oid.decode())
        stream.stdin.close();need(stream.wait()==0,'git batch failed')
    return {'status':('DRAFT_NO_MATCH_REVIEWED_HISTORY' if draft else 'NO_MATCH_REVIEWED_HISTORY') if not matches else 'MATCH_STOP','historical_bundle_sha256':BUNDLE,'reviewed_live_ref_snapshot_sha256':h(canon(refs)),'reviewed_live_refs':len(refs),'reachable_objects':len(ids),'blob_count':len(blobs),'blob_bytes':total,'candidate_numbers':80,'candidate_numbers_sha256':digest(sorted(nums)),'candidate_plan_sha256':h(plan_raw),'patterns':len(patterns),'matching_blob_ids':matches,'global_freshness':'NOT_ESTABLISHED','scope':'FORENSIC_PLUS_VERIFIED_CURRENT_REFS_REACHABLE_GIT_ONLY_NOT_UNTRACKED_OR_EXTERNAL_PAYLOAD'}
if __name__=='__main__':print(canon(scan(Path(sys.argv[1]).read_bytes(),sys.argv[2],Path(sys.argv[3]).read_bytes(),sys.argv[4])).decode())
