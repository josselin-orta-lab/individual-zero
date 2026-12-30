import hashlib,json,pathlib,re,subprocess,sys
# CLI requires the exact retained historical mirror and bundle; never fetch or inspect new seeds.
repo=pathlib.Path(sys.argv[1]);bundle=pathlib.Path(sys.argv[2]);plan=pathlib.Path(sys.argv[3]);
assert hashlib.sha256(bundle.read_bytes()).hexdigest()=='bdc24bead0fc32fbc7d1e982ffa3ac130b16a135c6014c3a0e02036f0f4e399a'
m=json.loads(plan.read_bytes());nums={r[k] for r in m['units'] for k in ('index','seed')};assert len(nums)==64
patterns=set()
for n in nums:patterns.update((str(n).encode(),format(n,'x').encode(),format(n,'X').encode(),n.to_bytes(32,'big'),n.to_bytes(32,'little')))
pat=re.compile(b'|'.join(re.escape(x) for x in sorted(patterns)))
def git(*args,input=None):return subprocess.check_output(['git','--git-dir='+str(repo),*args],input=input)
objects=git('rev-list','--objects','--all').splitlines();ids=sorted({line.split(b' ',1)[0] for line in objects});info=git('cat-file','--batch-check=%(objectname) %(objecttype) %(objectsize)',input=b'\n'.join(ids)+b'\n').splitlines();blobs=[(x.split()[0],int(x.split()[2])) for x in info if x.split()[1]==b'blob'];print('scan',len(ids),len(blobs),sum(s for _,s in blobs),file=sys.stderr)
with subprocess.Popen(['git','--git-dir='+str(repo),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
 matches=[];n=0
 for oid,size in blobs:
  p.stdin.write(oid+b'\n');p.stdin.flush();head=p.stdout.readline().split();assert head==[oid,b'blob',str(size).encode()];data=p.stdout.read(size);assert len(data)==size and p.stdout.read(1)==b'\n';n+=size
  if pat.search(data):matches.append(oid.decode())
 p.stdin.close();assert p.wait()==0
result={'historical_bundle_sha256':hashlib.sha256(bundle.read_bytes()).hexdigest(),'reachable_objects':len(ids),'blob_count':len(blobs),'blob_bytes':n,'candidate_numbers':len(nums),'candidate_numbers_sha256':hashlib.sha256(json.dumps(sorted(nums),separators=(',',':'),ensure_ascii=False).encode()).hexdigest(),'plan_sha256':hashlib.sha256(plan.read_bytes()).hexdigest(),'patterns':len(patterns),'matching_blob_ids':matches,'scope':'reachable Git blobs at forensic snapshot only; not raw historical artifact payloads or untracked external storage'}
print(json.dumps(result,sort_keys=True,separators=(',',':')))
assert not matches
