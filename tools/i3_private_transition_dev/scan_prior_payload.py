"""Read-only scan of exactly restored twelve inventoried original corpora.

A draft scan is separately labelled and never satisfies final launch review.
No engine import, no new life, no external/global freshness claim.
"""
import gzip,hashlib,json,sys,stat
from pathlib import Path
from .contract import PRIOR,check_plan,coordinate_set,n256,canon,h,digest,need
INVENTORY={
'birth-site-return':'72394a07a980d2234c19cddef4b14536c19362791a71729f4ad428b70f94a28f',
'decision-boundary':'83d074a3abedb86b455802510b2d446703159fbf6eb68098f49fa919778dab94',
'funded-prefix':'76c03ca38559cde6f7ff4f34c2cf602e53b761f50414ecae84953d54454abe76',
'funding-boundary':'5e7a09a8350ca25a18e2f9977bba9869197fd6791dabf4cbd23b3d7b38fb94a8',
'history-mixed-support':'0839989b00bb75972614203112dbc4e830f7d2bacd07a03c32b7c3225939ad7b',
'history-nonperiodic-support':'1055e288acf4d593d736c5d428ee0ccf2bc723b36cbbe5e7bd1b1d810744fda3',
'history-periodic-pair':'63d0643e1b4563cac868c7bea66e994d7dedf8aba39562d2061a83bd064a92b1',
'history-profile-pair':'5e50f68d58e183c9b6b4a118e870c033ecdb926fe0fe6f12a934ce3aa5a0f294',
'history-return-support':'ccfe17deda23da3e2f03f54b272555eb0e0ca3342c87f020d7d838e0e8d6a088',
'history-score':'324f324babff98847fad6ed2be74ec6edad9567cea48ff12793dca84c4b6aedc',
'learning-transition':'bf24a481bcd59c86804c64fcb2ebeee5c5b32f75a0f9db9667737a0e2aeb9d20',
'phase-settlement':'6f32f297f8668fb5001f8f487fafeed57988c25e33d5b59849f6155af140cbe2'}
def safe_read(root,relative,limit):
    p=root/relative;need(not Path(relative).is_absolute() and p.resolve()==p and p.is_relative_to(root),'unsafe path');s=p.lstat()
    need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and 0<s.st_size<=limit,'unsafe restored file');raw=p.read_bytes();s2=p.lstat()
    need(len(raw)==s.st_size and (s.st_dev,s.st_ino,s.st_size,s.st_ctime_ns,s.st_mtime_ns)==(s2.st_dev,s2.st_ino,s2.st_size,s2.st_ctime_ns,s2.st_mtime_ns),'restored file changed');return raw
def scan(plan_raw,roots):
    p=json.loads(plan_raw);need(plan_raw==canon(p)+b'\n','candidate bytes')
    draft=p.get('status')=='DESIGN_ONLY_NO_SOURCE_CI_OR_RESERVATION'
    if not draft:check_plan(p)
    new=coordinate_set(p['units']);need(len(new)==80 and all(n256(v) for v in new),'candidate coordinates')
    needles={n:(str(n).encode(),format(n,'064x').encode(),format(n,'064X').encode(),n.to_bytes(32,'big'),n.to_bytes(32,'little')) for n in new}
    need(set(roots)==set(INVENTORY),'restored root mapping')
    prior=set();stored_files=stored_bytes=decoded=decoded_bytes=0;matches=[];receipts=[]
    def find(raw,study,rel):
        for n,terms in needles.items():
            if any(t in raw for t in terms):matches.append({'study':study,'path':rel,'coordinate':str(n)})
    for old in PRIOR:
        name=old['schema'].removeprefix('i3-native-').removesuffix('-dev-20261230/v1');root=Path(roots[name]);need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe restored root')
        inv_raw=safe_read(root,'CUSTODY_INVENTORY.json',1024*1024);need(h(inv_raw)==INVENTORY[name],'inventory SHA differs '+name);inv=json.loads(inv_raw)
        need(inv_raw==canon(inv)+b'\n' and inv['classification']=='INTERNAL_DEV_ORIGINALS_NO_EXTERNAL_ATTESTATION','inventory scope')
        files=inv['files'];need(len({f['path'] for f in files})==len(files),'inventory duplicates');local_bytes=0;local_decoded=0;local_decoded_bytes=0
        find(inv_raw,name,'CUSTODY_INVENTORY.json')
        for f in files:
            rel=f['path'];raw=safe_read(root,rel,16*1024*1024)
            gitsha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
            need(len(raw)==f['bytes'] and h(raw)==f['sha256'] and gitsha==f['git_blob_sha1'],'original byte mismatch '+name+'/'+rel);local_bytes+=len(raw);find(raw,name,rel)
            if rel.endswith('/ORIGINAL.json.gz'):
                original=gzip.decompress(raw);need(len(original)<=16*1024*1024,'decoded original bound');find(original,name,rel+':decoded');local_decoded+=1;local_decoded_bytes+=len(original)
        need(local_bytes==inv['total_bytes'] and local_decoded==old['units'],'inventory totals differ')
        prior_raw=safe_read(root,'PLAN.json',1024*1024);need(h(prior_raw)==old['plan_sha256'],'prior plan byte mismatch');q=json.loads(prior_raw);coords={r[k] for r in q['units'] for k in ('index','seed')};need(len(coords)==old['distinct_numeric_coordinates'] and not prior&coords,'old coordinate mismatch');prior|=coords
        stored_files+=len(files)+1;stored_bytes+=local_bytes+len(inv_raw);decoded+=local_decoded;decoded_bytes+=local_decoded_bytes
        receipts.append({'study':name,'original_commit':old['original_commit'],'inventory_sha256':h(inv_raw),'stored_files':len(files)+1,'stored_bytes':local_bytes+len(inv_raw),'decoded_originals':local_decoded,'decoded_original_bytes':local_decoded_bytes})
    need(len(prior)==464 and not prior&new and stored_files==960 and stored_bytes==16697206 and decoded==256 and decoded_bytes==97328563,'exact prior corpus totals/coordinates differ')
    return {'status':('DRAFT_NO_MATCH_IN_EXACT_RESTORED_PREVIOUS_TWELVE' if draft else 'NO_MATCH_IN_EXACT_RESTORED_PREVIOUS_TWELVE') if not matches else 'MATCH_STOP',
            'candidate_plan_sha256':h(plan_raw),'candidate_numbers':80,'candidate_numbers_sha256':digest(sorted(new)),'prior_numeric_coordinates':len(prior),'stored_files':stored_files,'stored_bytes':stored_bytes,'decoded_originals':decoded,'decoded_original_bytes':decoded_bytes,'matches':matches,'global_freshness':'NOT_ESTABLISHED','inventory_receipts':receipts}
if __name__=='__main__':print(canon(scan(Path(sys.argv[1]).read_bytes(),json.loads(Path(sys.argv[2]).read_bytes()))).decode())
