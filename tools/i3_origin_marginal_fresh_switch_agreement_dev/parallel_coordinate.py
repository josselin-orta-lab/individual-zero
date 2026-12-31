"""Bounded deterministic process-pool byte matching, engineering candidate only.

Does not scan an unknown file tree, produce an admission receipt, mutate any
original, or replace the separate cold ledger and exact inventory checks.
The caller supplies the complete authenticated inventory roster and matches
its status, counts, stops and live history independently.
"""
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pathlib import Path,PurePosixPath
import hashlib,gzip,io,re,stat
from tools.i3_exact_coordinate_match import CoordinateMatcher
MAX_FILE=64*1024*1024
MAX_ORIGINAL=16*1024*1024
_MATCHER=None
def need(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def initialize(numbers):
    global _MATCHER
    _MATCHER=CoordinateMatcher(numbers)
def path_member(root,rel):
    need(type(rel) is str and rel and '\x00' not in rel,'member path')
    p=PurePosixPath(rel)
    need(not p.is_absolute() and p.as_posix()==rel and all(x not in ('','.','..') for x in rel.split('/')),'noncanonical member path')
    q=root.joinpath(*p.parts);need(q.is_relative_to(root) and q.resolve()==q,'unsafe member location')
    return q
def exact_bytes(root,row):
    need(type(row) is dict and set(row)=={'path','bytes','sha256','git_blob_sha1'} and type(row['bytes']) is int and 0<row['bytes']<=MAX_FILE and re.fullmatch('[0-9a-f]{64}',row['sha256']) and re.fullmatch('[0-9a-f]{40}',row['git_blob_sha1']),'member schema')
    q=path_member(root,row['path']);s=q.lstat()
    need(stat.S_ISREG(s.st_mode) and not q.is_symlink() and s.st_size==row['bytes'],'member file type/size')
    raw=q.read_bytes();s2=q.lstat()
    def ident(st):return (st.st_dev,st.st_ino,st.st_size,st.st_ctime_ns,st.st_mtime_ns)
    need(ident(s)==ident(s2) and len(raw)==row['bytes'] and sha(raw)==row['sha256'] and blob(raw)==row['git_blob_sha1'],'member bytes/identity changed')
    return raw
def record_with_matcher(args,matcher):
    root,member=args;root=Path(root);need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe original root')
    raw=exact_bytes(root,member);decoded=0;decoded_sha=None;decoded_matches={}
    if member['path'].endswith('/ORIGINAL.json.gz'):
        with gzip.GzipFile(fileobj=io.BytesIO(raw),mode='rb') as f:
            dr=f.read(MAX_ORIGINAL+1);need(len(dr)<=MAX_ORIGINAL and not f.read(1),'decoded bound')
        decoded=len(dr);decoded_sha=sha(dr);decoded_matches=matcher.matches(dr)
    return {'path':member['path'],'bytes':len(raw),'sha256':sha(raw),'decoded_bytes':decoded,'decoded_sha256':decoded_sha,'matches':matcher.matches(raw),'decoded_matches':decoded_matches}
def record(args):
    need(_MATCHER is not None,'worker matcher not initialized')
    return record_with_matcher(args,_MATCHER)
class ParallelCoordinateScanner:
    """One bounded pool for a fixed sorted unique coordinate candidate."""
    def __init__(self,numbers,workers=3):
        need(type(workers) is int and 1<=workers<=4,'worker bound')
        self.matcher=CoordinateMatcher(numbers)
        self.numbers=list(numbers)
        self.workers=workers
        self.pool=None
        self.entered=False
        self.closed=False
    def __enter__(self):
        need(not self.entered and not self.closed,'single scanner lifetime')
        self.entered=True
        if self.workers!=1:self.pool=ProcessPoolExecutor(max_workers=self.workers,mp_context=get_context('spawn'),initializer=initialize,initargs=(self.numbers,))
        return self
    def __exit__(self,typ,value,tb):
        if self.pool is not None:self.pool.shutdown(wait=True,cancel_futures=typ is not None)
        self.closed=True
    def matches(self,raw):
        need(self.entered and not self.closed,'scanner not active')
        return self.matcher.matches(raw)
    def members(self,root,rows):
        need(self.entered and not self.closed,'scanner not active')
        root=Path(root);need(root.is_absolute() and root.resolve()==root and root.is_dir(),'unsafe original root')
        need(type(rows) is list and rows and all(type(r) is dict and type(r.get('path')) is str for r in rows) and len({r['path'] for r in rows})==len(rows),'duplicate or malformed caller roster')
        # Validate all relative names before handing work to processes.
        for r in rows:path_member(root,r['path'])
        args=((str(root),r) for r in rows)
        result=(record_with_matcher(a,self.matcher) for a in args) if self.pool is None else self.pool.map(record,args,chunksize=8)
        out=[]
        for row,v in zip(rows,result,strict=True):
            need(v['path']==row['path'] and v['bytes']==row['bytes'] and v['sha256']==row['sha256'],'worker result identity')
            need((v['decoded_sha256'] is not None)==row['path'].endswith('/ORIGINAL.json.gz'),'decoded scope')
            out.append(v)
        return out
