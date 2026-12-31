"""Separate structural one-use admission for the perceptual feedback masked internal DEV policies.

Trusted transport must independently verify prospective allocation, source/CI,
exclusions and actual create-only remote marker before minting. This is not
a security sandbox or an attestation of remote authority. No scientific
cohort, no M11, no alternative execution for missing/invalid tickets.
"""
from dataclasses import dataclass,asdict
import json,os,re,stat,threading
from pathlib import Path
from i3.modules.genome import digest as genome_digest
from i3.runtime.provenance import digest,canonical

MASKED_POLICY='dev_personal_perceptual_feedback_masked_v1'
TRUTH_MASKED_POLICY='dev_personal_perceptual_feedback_truth_masked_v1'
POLICIES={MASKED_POLICY:'masked',TRUTH_MASKED_POLICY:'masked'}
PROTOCOL='I3_DEV_PERSONAL_PERCEPTUAL_FEEDBACK_INTERNAL_ONLY'
PULSE_LAW='LOCAL_SETTLED_BODY_PULSE_ZERO_EXTRA_METABOLIC_BILL_DEV_V1'
DEADLINE_LAW='NOMINAL_EARLIEST_NEIGHBOR_ACCESS_IF_FUNDED_SHORTEST_ROUTE_FOLLOWED_NOT_ACTUAL_ARRIVAL'
H64=re.compile('[0-9a-f]{64}\\Z')
H40=re.compile('[0-9a-f]{40}\\Z')
_MINT=object()

def _require(ok,msg):
    if not ok:raise PermissionError(msg)
def _hex(v,p=H64):return type(v) is str and p.fullmatch(v) is not None
def _raw(v):return (canonical(v)+'\n').encode()
def _put(fd,name,obj):
    data=_raw(obj)
    f=os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=fd)
    with os.fdopen(f,'wb') as stream:stream.write(data);stream.flush();os.fsync(stream.fileno())
    os.fsync(fd)
def _get(fd,name):
    f=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=fd)
    with os.fdopen(f,'rb') as stream:
        s=os.fstat(stream.fileno());_require(stat.S_ISREG(s.st_mode) and s.st_uid==os.getuid() and s.st_nlink==1 and not s.st_mode&0o077 and 0<s.st_size<=1024*1024,'unsafe claim file');raw=stream.read(s.st_size+1)
        end=os.fstat(stream.fileno());_require(len(raw)==s.st_size and (s.st_dev,s.st_ino,s.st_size,s.st_ctime_ns,s.st_mtime_ns)==(end.st_dev,end.st_ino,end.st_size,end.st_ctime_ns,end.st_mtime_ns),'claim changed during read')
    value=json.loads(raw);_require(raw==_raw(value),'claim noncanonical');return value
def _rootfd(root):
    p=Path(root);_require(p.is_absolute() and p.resolve()==p and p.is_dir(),'private absolute local journal required')
    st=p.lstat();_require(stat.S_ISDIR(st.st_mode) and st.st_uid==os.getuid() and not st.st_mode&0o077,'journal permissions')
    fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    a=os.fstat(fd)
    if (a.st_dev,a.st_ino)!=(st.st_dev,st.st_ino):os.close(fd);raise PermissionError('journal replaced')
    return fd

@dataclass(frozen=True)
class Review:
    allocation_sha256:str;exclusion_sha256:str;binding_sha256:str;marker_commit:str;source_commit:str;source_sha256:str
    arm_index:int;world_seed:int;genome_seed:int;life_seed:int;world_sha256:str;genome_sha256:str;horizon:int;policy:str;protocol:str=PROTOCOL
    def __post_init__(self):
        _require(all(_hex(getattr(self,k)) for k in ('allocation_sha256','exclusion_sha256','binding_sha256','source_sha256','world_sha256','genome_sha256')),'review digest')
        _require(all(_hex(getattr(self,k),H40) for k in ('marker_commit','source_commit')),'review commit')
        _require(all(type(getattr(self,k)) is int and getattr(self,k)>=0 for k in ('arm_index','world_seed','genome_seed','life_seed')),'review coordinates')
        _require(type(self.horizon) is int and 1<=self.horizon<=64 and self.policy in POLICIES and self.protocol==PROTOCOL,'internal DEV policy only')
    def key(self):return digest([self.allocation_sha256,self.arm_index])
    def identity(self):return {k:getattr(self,k) for k in ('source_commit','source_sha256','world_sha256','genome_sha256','life_seed','horizon','policy','protocol')}

def _manifest_identity(manifest,policy):
    _require(manifest['schema']=='i3-life-manifest/v2' and manifest['execution_model']=='i3-funded-v2' and manifest['protocol']==PROTOCOL and policy in POLICIES,'wrong manifest or protocol')
    source=manifest['source'];files=source['files']
    _require(source['working_tree_dirty'] is False and _hex(source['git_head'],H40) and type(files) is dict and bool(files) and all(type(k) is str and _hex(v) for k,v in files.items()) and digest(files)==source['sha256'],'source inventory/checkout differs')
    _require(digest(manifest['world'])==manifest['world_sha256'],'world snapshot differs')
    _require(type(manifest['life_seed']) is int and type(manifest['horizon']) is int and 1<=manifest['horizon']<=64,'life coordinate differs')
    return {'source_commit':source['git_head'],'source_sha256':source['sha256'],'world_sha256':manifest['world_sha256'],'genome_sha256':genome_digest(manifest['genome']),'life_seed':manifest['life_seed'],'horizon':manifest['horizon'],'policy':policy,'protocol':manifest['protocol']}

class Ticket:
    def __init__(self,root,review,review_sha256,mint):
        _require(mint is _MINT and type(review) is Review and _hex(review_sha256) and digest(asdict(review))==review_sha256,'trusted transport review required')
        self._root=Path(root);self._review=review;self._sha=review_sha256;self._mint=mint;self._pid=os.getpid();self._used=False;self._lock=threading.Lock()
    def enter(self,manifest,policy):
        with self._lock:
            _require(self._mint is _MINT and self._pid==os.getpid() and not self._used,'foreign or repeated ticket')
            identity=_manifest_identity(manifest,policy)
            _require(canonical(identity)==canonical(self._review.identity()),'actual native input differs from reviewed allocation')
            self._used=True
            rootfd=_rootfd(self._root);fd=None
            try:
                # A crash at any point after mkdir consumes this arm; no retry.
                os.mkdir(self._review.key(),0o700,dir_fd=rootfd);os.fsync(rootfd)
                fd=os.open(self._review.key(),os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=rootfd)
                claim={'schema':'i3-internal-dev-perceptual-feedback-native-claim/v1','key':self._review.key(),'review':asdict(self._review),'review_sha256':self._sha,'status':'CLAIMED_BEFORE_WORLD_NO_RETRY'}
                _put(fd,'CLAIM.json',claim)
                entry={'claim_sha256':digest(claim),'actual_identity':identity,'pre_policy_manifest_sha256':digest(manifest),'status':'ENTRY_BEFORE_WORLD_NO_RETRY'}
                _put(fd,'ENTERED.json',entry)
                _require(canonical(_get(fd,'CLAIM.json'))==canonical(claim) and canonical(_get(fd,'ENTERED.json'))==canonical(entry),'local entry readback differs')
                return {'claim':claim,'entry':entry,'entry_sha256':digest(entry),'may_retry':False}
            finally:
                if fd is not None:os.close(fd)
                os.close(rootfd)

def mint_after_transport_review(*,root,review,expected_review_sha256):
    """Call only after independently verified prospective remote claim.
    No feedback transport is qualified yet; no public scientific launcher.
    """
    return Ticket(root,review,expected_review_sha256,_MINT)

def enter(ticket,manifest,policy):
    _require(type(ticket) is Ticket and getattr(ticket,'_mint',None) is _MINT,'private DEV policy needs trusted ticket')
    return ticket.enter(manifest,policy)
