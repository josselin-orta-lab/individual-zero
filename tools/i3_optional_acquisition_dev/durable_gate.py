"""Create-only local durable fixture journal; not M11 or global authority.

No World, Mind, native life, or real allocation is instantiated. A trusted
local filesystem is assumed; the journal protects against accidental retry,
not privileged deletion or forged external timestamps.
"""
import os,stat,re,json
from pathlib import Path
from dataclasses import asdict
from tools.i3_optional_acquisition_dev.bound_gate import Occurrence,canon,digest,SourceContextDrift
from tools.i3_optional_acquisition_dev.optional_gate import OptionalReadGate,Offer,Prior,APPRAISAL,ACQUISITION,work_add,state,need
from tools.i3_optional_acquisition_dev.verify_gate import verify as verify_gate
from tools.i3_optional_acquisition_dev.verify_bound import verify as verify_bound
EVENT=re.compile(r'EVENT-([0-9]{4})\.json\Z')


def secure_dir(p):
    p=Path(p);need(p.is_absolute() and p.resolve()==p and p.is_dir(),'trusted absolute private directory required');st=p.lstat();need(stat.S_ISDIR(st.st_mode) and st.st_uid==os.getuid() and st.st_mode&0o077==0,'private directory ownership/mode differs');fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);a=os.fstat(fd);need((a.st_dev,a.st_ino)==(st.st_dev,st.st_ino),'directory replaced');return fd

def put(fd,name,obj):
    raw=canon(obj)+b'\n';f=os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=fd)
    with os.fdopen(f,'wb') as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
    os.fsync(fd)

def get(fd,name):
    f=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=fd)
    with os.fdopen(f,'rb') as stream:
        a=os.fstat(stream.fileno());need(stat.S_ISREG(a.st_mode) and a.st_uid==os.getuid() and a.st_nlink==1 and a.st_mode&0o077==0 and 0<a.st_size<=1024*1024,'unsafe journal file');raw=stream.read(a.st_size+1);b=os.fstat(stream.fileno());need(len(raw)==a.st_size and (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns),'changed journal file')
    obj=json.loads(raw);need(raw==canon(obj)+b'\n','noncanonical journal file');return obj

def key(occ):return digest(list(occ.key()))

class Journal:
    def __init__(self,root,occ,context):
        need(type(occ) is Occurrence and context['occurrence']==asdict(occ),'invalid fixture occurrence/context');self._root=Path(root);self._key=key(occ);self._pid=os.getpid();self._head=digest(context);self._events=[];self._closed=False;self._fd=None
        rootfd=secure_dir(self._root)
        try:
            # mkdir is the create-only linearization. An empty directory still
            # consumes this fixture coordinate even if crash precedes receipt.
            os.mkdir(self._key,mode=0o700,dir_fd=rootfd);os.fsync(rootfd)
            self._fd=os.open(self._key,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=rootfd)
            put(self._fd,'CLAIM.json',{'schema':'i3-local-fixture-claim/v1','key':self._key,'context':context,'context_sha256':self._head,'status':'CLAIMED_BEFORE_EXPOSURE_NO_RETRY'})
        except BaseException:
            if self._fd is not None:os.close(self._fd);self._fd=None
            raise
        finally:os.close(rootfd)
    def append(self,event):
        need(not self._closed and os.getpid()==self._pid and event['sequence']==len(self._events)+1 and (not self._events or self._events[-1]['event']!='TERMINAL'),'journal sequence/state differs')
        item={'previous':self._head,'event_sha256':digest(event),'sequence':event['sequence']};head=digest(item);record=item|{'head':head,'event':event};put(self._fd,f'EVENT-{event["sequence"]:04}.json',record);self._head=head;self._events.append(event)
    def source_entered(self):
        need(len(self._events)>0 and self._events[-1]['event']=='SOURCE_READ_ENTERED','source journal entry absent');last=get(self._fd,f'EVENT-{len(self._events):04}.json');need(last['head']==self._head and last['event']==self._events[-1],'source entry readback differs')
    def finish(self,envelope):
        need(not self._closed and os.getpid()==self._pid and self._events and self._events[-1]['event']=='TERMINAL' and envelope['gate_audit']['events']==self._events,'journal terminal differs');put(self._fd,'COMPLETE.json',envelope);self._closed=True
    def close(self):
        if self._fd is not None:os.close(self._fd);self._fd=None

class DurableGate:
    def __init__(self,root,occ,budget,offer,prior,mode):
        self.root=Path(root);self.occ=occ;self.b=budget;self.offer=offer;self.prior=prior;self.mode=mode;self.context={'occurrence':asdict(occ),'starting_ledger':state(budget),'starting_laws':budget.laws.as_dict(),'offer':asdict(offer),'prior':asdict(prior),'mode':mode,'scope':'DETACHED_SYNTHETIC_OCCURRENCE_NO_NATIVE_ALLOCATION'};self._initial=budget.work; self._entered=False
    def run(self,source):
        need(not self._entered and callable(source),'one shot');self._entered=True
        j=Journal(self.root,self.occ,self.context)
        try:
            b=self.b;law=self.context['starting_laws'];need(state(b)==self.context['starting_ledger'] and b.laws.as_dict()==law,'context changed before gate; consumed partial')
            gate=OptionalReadGate(b,self.offer,self.prior,self.mode,event_sink=j.append);expected=work_add(self._initial,work_add(APPRAISAL,ACQUISITION))
            def read():
                j.source_entered()
                if b.work!=expected or b.laws.as_dict()!=law:raise SourceContextDrift('before source')
                raw=source()
                if b.laws.as_dict()!=law:raise SourceContextDrift('after source')
                return raw
            consumer=gate.run(read);a=gate.audit();laws=b.laws.as_dict();status='BOUND_FIXTURE_VERIFIED'
            try:need(laws==law,'law drift');verify_gate(a)
            except (ValueError,TypeError,KeyError):status='STOP_CONTEXT_OR_AUDIT_DRIFT';consumer={'status':status,'consumer_value':None}
            context_hash=digest(self.context);head=context_hash;chain=[]
            for e in a['events']:
                item={'previous':head,'event_sha256':digest(e),'sequence':e['sequence']};head=digest(item);chain.append(item|{'head':head})
            envelope={'schema':'i3-optional-read-occurrence-bounded/v2','context':self.context,'context_sha256':context_hash,'status':status,'gate_audit':a,'event_chain':chain,'consumer':consumer,'ending_laws':laws,'ending_ledger':state(b)};envelope['seal_sha256']=digest(envelope);verify_bound(envelope,asdict(self.occ),context_hash);j.finish(envelope);return consumer.copy()
        finally:j.close()

def inspect(root,occ,expected_context_sha256=None):
    path=Path(root)/key(occ)
    if not path.exists():return {'status':'NO_LOCAL_CLAIM','may_retry':False,'authority':'READ_ONLY_NO_ADMISSION'}
    fd=secure_dir(path)
    try:
        names=set(os.listdir(fd));need(all(n in ('CLAIM.json','COMPLETE.json') or EVENT.fullmatch(n) for n in names),'unexpected journal file')
        if 'CLAIM.json' not in names:
            need(not names,'journal has events without claim');return {'status':'CLAIM_DIRECTORY_ONLY_STOP_NO_RETRY','source_entered_marker':False,'may_retry':False}
        claim=get(fd,'CLAIM.json');need(set(claim)=={'schema','key','context','context_sha256','status'} and claim['schema']=='i3-local-fixture-claim/v1','claim schema differs');ctx=claim['context'];need(claim['key']==key(occ) and ctx['occurrence']==asdict(occ) and claim['status']=='CLAIMED_BEFORE_EXPOSURE_NO_RETRY' and digest(ctx)==claim['context_sha256'],'claim binding differs')
        if expected_context_sha256 is not None:need(claim['context_sha256']==expected_context_sha256,'expected context differs')
        events=[];chain=[];head=claim['context_sha256'];files=sorted(n for n in names if EVENT.fullmatch(n))
        for i,name in enumerate(files,1):
            need(name==f'EVENT-{i:04}.json','event gap');r=get(fd,name);e=r['event'];item={'previous':head,'event_sha256':digest(e),'sequence':i};head=digest(item);need(e['sequence']==i and r==item|{'head':head,'event':e},'event chain differs');events.append(e);chain.append(item|{'head':head})
        entered=any(e['event']=='SOURCE_READ_ENTERED' for e in events)
        if 'COMPLETE.json' not in names:return {'status':'CLAIMED_PARTIAL_STOP_NO_RETRY','source_entered_marker':entered,'source_completion':'UNKNOWN_OR_UNSEALED','event_count':len(events),'may_retry':False}
        e=get(fd,'COMPLETE.json');need(e['context']==ctx and e['gate_audit']['events']==events and e['event_chain']==chain,'complete receipt differs from durable events');v=verify_bound(e,asdict(occ),expected_context_sha256 if expected_context_sha256 is not None else claim['context_sha256']);qualified=expected_context_sha256 is not None;return {'status':('COMPLETE_FIXTURE_VERIFIED' if qualified else 'COMPLETE_FIXTURE_SELF_BOUND_ONLY') if v['accepted'] else 'COMPLETE_FIXTURE_REJECTED','context_externally_supplied':qualified,'source_entered_marker':entered,'source_entry_scope':'GATE_ENTRY_MARKER_NOT_PROOF_OF_SUPPLIER_COMPLETION','event_count':len(events),'may_retry':False,'verification':v}
    finally:os.close(fd)
