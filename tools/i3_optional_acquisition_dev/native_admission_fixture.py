"""Non-runtime fixture for prospective DEV policy admission.

Only a trusted external review may supply the expected context digest. This
tests local structural binding and create-only entry, not GitHub authorization,
M11, a security sandbox, or an executable native allocation. No World is built.
"""
from dataclasses import dataclass,asdict
import os,re,threading,stat,json
from pathlib import Path
from tools.i3_optional_acquisition_dev.bound_gate import canon,digest
from tools.i3_optional_acquisition_dev.durable_gate import secure_dir,put,get

HEX64=re.compile(r'[a-f0-9]{64}\Z')
HEX40=re.compile(r'[a-f0-9]{40}\Z')
MODES={'dev_personal_transition_visible_v1','dev_personal_transition_masked_v1'}
PROTOCOL='I3_DEV_PERSONAL_TRANSITION_INTERNAL_ONLY'
def require(ok,msg):
    if not ok:raise PermissionError(msg)

@dataclass(frozen=True,slots=True)
class Review:
    allocation_sha256:str
    exclusion_sha256:str
    binding_sha256:str
    marker_commit:str
    source_commit:str
    source_sha256:str
    arm_index:int
    world_seed:int
    genome_seed:int
    life_seed:int
    world_sha256:str
    genome_sha256:str
    horizon:int
    policy:str
    protocol:str=PROTOCOL
    def __post_init__(self):
        for k in ('allocation_sha256','exclusion_sha256','binding_sha256','source_sha256','world_sha256','genome_sha256'):
            v=getattr(self,k);require(type(v) is str and HEX64.fullmatch(v),'invalid review digest '+k)
        for k in ('marker_commit','source_commit'):
            v=getattr(self,k);require(type(v) is str and HEX40.fullmatch(v),'invalid source or marker commit')
        require(all(type(v) is int and v>=0 for v in (self.arm_index,self.world_seed,self.genome_seed,self.life_seed)),'invalid allocation coordinates')
        require(type(self.horizon) is int and 1<=self.horizon<=64,'invalid DEV horizon')
        require(type(self.policy) is str and self.policy in MODES and self.protocol==PROTOCOL,'only explicit internal DEV modes')
    def key(self):
        # The reviewed occurrence is not re-keyable by mode, seed, source,
        # context, or a fresh ticket. Paired arms have distinct indices.
        return digest([self.allocation_sha256,self.arm_index])
    def runtime_identity(self):
        return {k:getattr(self,k) for k in ('source_commit','source_sha256','world_sha256','genome_sha256','life_seed','horizon','policy','protocol')}

def project_native_manifest(manifest,policy):
    """Project actual pre-World manifest; source files/world are rehashed.

    This is still structural local verification, not trusted GitHub evidence.
    The input must be produced from actual arguments by the boundary itself.
    No World or Mind is constructed here.
    """
    from i3.modules.genome import digest as genome_digest
    require(type(manifest) is dict and manifest.get('schema')=='i3-life-manifest/v2' and manifest.get('execution_model')=='i3-funded-v2','invalid native manifest')
    source=manifest.get('source')
    require(type(source) is dict and source.get('working_tree_dirty') is False and type(source.get('git_head')) is str and HEX40.fullmatch(source['git_head']),'source is not clean exact Git checkout')
    files=source.get('files')
    require(type(files) is dict and bool(files) and all(type(k) is str and type(v) is str and HEX64.fullmatch(v) for k,v in files.items()) and digest(files)==source.get('sha256'),'source file inventory differs')
    require(type(manifest.get('world')) is dict and digest(manifest['world'])==manifest.get('world_sha256'),'world snapshot differs')
    require(type(manifest.get('life_seed')) is int and type(manifest.get('horizon')) is int and 1<=manifest['horizon']<=64,'invalid native coordinates')
    require(type(policy) is str and policy in MODES and manifest.get('protocol')==PROTOCOL,'not internal DEV policy')
    return {'source_commit':source['git_head'],'source_sha256':source['sha256'],'world_sha256':manifest['world_sha256'],'genome_sha256':genome_digest(manifest['genome']),'life_seed':manifest['life_seed'],'horizon':manifest['horizon'],'policy':policy,'protocol':manifest['protocol']}

class LocalEntry:
    """Trusted in-process entry; durable coordinate consumed before callback.

    Caller must provide actual input identity measured independently at the
    runtime boundary. This fixture has no callback to native runtime. A marker
    is not evidence that native World construction or a life completed.
    """
    def __init__(self,root,review,expected_digest):
        require(type(review) is Review and type(expected_digest) is str and HEX64.fullmatch(expected_digest),'review identity required')
        require(digest(asdict(review))==expected_digest,'external review context mismatch')
        self._root=Path(root);self._review=review;self._expected=expected_digest
        self._pid=os.getpid();self._used=False;self._lock=threading.Lock()
    def enter(self,identity):
        with self._lock:
            require(os.getpid()==self._pid and not self._used,'foreign or repeated ticket')
            require(type(identity) is dict,'actual runtime identity required');identity=json.loads(canon(identity))
            require(canon(identity)==canon(self._review.runtime_identity()),'actual runtime identity differs')
            self._used=True
            rootfd=secure_dir(self._root);fd=None
            try:
                # The directory name itself burns the reviewed occurrence.
                # Any crash after mkdir (even before CLAIM.json) is a stop.
                os.mkdir(self._review.key(),mode=0o700,dir_fd=rootfd);os.fsync(rootfd)
                fd=os.open(self._review.key(),os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=rootfd)
                claim={'schema':'i3-dev-native-entry-fixture/v1','key':self._review.key(),'review':asdict(self._review),'review_sha256':self._expected,'status':'CLAIMED_NO_RETRY'}
                put(fd,'CLAIM.json',claim)
                entry={'claim_sha256':digest(claim),'actual_identity':identity,'status':'ENTRY_BOUNDARY_FIXTURE_ONLY','native_world':'NOT_CONSTRUCTED','native_life':'NOT_RUN'}
                put(fd,'ENTERED.json',entry)
                require(canon(get(fd,'CLAIM.json'))==canon(claim) and canon(get(fd,'ENTERED.json'))==canon(entry),'durable readback differs')
                return {'claim':claim,'entry':entry,'entry_sha256':digest(entry),'may_retry':False}
            finally:
                if fd is not None:os.close(fd)
                os.close(rootfd)

def inspect(root,review,expected_digest):
    """Cold read-only classification: never grants a replacement ticket."""
    require(type(review) is Review and digest(asdict(review))==expected_digest,'review mismatch')
    rootfd=secure_dir(Path(root));fd=None
    try:
        try:fd=os.open(review.key(),os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=rootfd)
        except FileNotFoundError:return {'status':'NO_LOCAL_ENTRY','may_retry':False}
        st=os.fstat(fd);require(st.st_uid==os.getuid() and stat.S_ISDIR(st.st_mode) and not st.st_mode&0o077,'unsafe entry directory')
        names=set(os.listdir(fd));require(names<= {'CLAIM.json','ENTERED.json'},'unknown local entry files')
        if not names:return {'status':'EMPTY_CONSUMED_DIRECTORY_STOP','may_retry':False}
        require('CLAIM.json' in names,'entry lacks claim')
        claim=get(fd,'CLAIM.json');expected={'schema':'i3-dev-native-entry-fixture/v1','key':review.key(),'review':asdict(review),'review_sha256':expected_digest,'status':'CLAIMED_NO_RETRY'}
        require(canon(claim)==canon(expected),'recorded claim differs from review')
        if 'ENTERED.json' not in names:return {'status':'PARTIAL_CLAIM_STOP','may_retry':False}
        entry=get(fd,'ENTERED.json');require(canon(entry)==canon({'claim_sha256':digest(claim),'actual_identity':review.runtime_identity(),'status':'ENTRY_BOUNDARY_FIXTURE_ONLY','native_world':'NOT_CONSTRUCTED','native_life':'NOT_RUN'}),'entry identity differs')
        return {'status':'ENTRY_BOUNDARY_FIXTURE_VERIFIED','entry_sha256':digest(entry),'may_retry':False,'native_life':'NOT_RUN'}
    finally:
        if fd is not None:os.close(fd)
        os.close(rootfd)
