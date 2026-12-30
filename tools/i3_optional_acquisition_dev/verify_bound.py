"""Independent stdlib fixture context/chain/allowance verifier."""
import hashlib,json,re
from tools.i3_optional_acquisition_dev.verify_gate import verify as verify_gate,need
HEX=re.compile(r'[a-f0-9]{64}\Z');LABEL=re.compile(r'[A-Za-z0-9_.\-/]{1,128}\Z')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def digest(x):return hashlib.sha256(canon(x)).hexdigest()

def verify(r,expected_occurrence,expected_context_sha256):
    need(r['schema']=='i3-optional-read-occurrence-bounded/v2','receipt schema');need(HEX.fullmatch(expected_context_sha256),'expected context digest');need(r['seal_sha256']==digest({k:v for k,v in r.items() if k!='seal_sha256'}),'receipt seal differs')
    c=r['context'];need(r['context_sha256']==digest(c)==expected_context_sha256 and c['scope']=='DETACHED_SYNTHETIC_OCCURRENCE_NO_NATIVE_ALLOCATION','expected context differs');o=c['occurrence'];need(o==expected_occurrence and set(o)=={'allocation_sha256','manifest_sha256','arm_id','decision_tick','channel','previous_observation_tick'},'expected occurrence differs')
    need(HEX.fullmatch(o['allocation_sha256']) and HEX.fullmatch(o['manifest_sha256']) and LABEL.fullmatch(o['arm_id']) and o['channel']=='PERSONAL_RETURN_INFORMATION_CANDIDATE' and type(o['decision_tick']) is int and type(o['previous_observation_tick']) is int and 1<=o['previous_observation_tick']<o['decision_tick'],'occurrence structure')
    a=r['gate_audit'];status=r['status'];end=r['ending_ledger'];laws=r['ending_laws'];consumer=r['consumer']
    if status=='STOP_PRE_ENTRY_CONTEXT_DRIFT':
        need(a is None and r['event_chain']==[] and (end!=c['starting_ledger'] or laws!=c['starting_laws']) and consumer=={'status':status,'consumer_value':None},'pre-entry drift disposition');return {'status':status,'accepted':False,'source_entered':False}
    need(type(a) is dict and len(r['event_chain'])==len(a['events']),'missing event chain');head=r['context_sha256']
    for i,(e,item) in enumerate(zip(a['events'],r['event_chain']),1):
        want={'previous':head,'event_sha256':digest(e),'sequence':i};head=digest(want);need(item==want|{'head':head},'event chain differs')
    if status=='STOP_CONTEXT_OR_AUDIT_DRIFT':
        need(consumer=={'status':status,'consumer_value':None},'drift leaked consumer value')
        # A rejected receipt never becomes accepted solely because it hashes.
        failed=laws!=c['starting_laws']
        try:verify_gate(a)
        except (ValueError,KeyError,TypeError):failed=True
        need(failed,'unsubstantiated stop status');return {'status':status,'accepted':False,'source_entered':any(e['event']=='SOURCE_READ_ENTERED' for e in a['events'])}
    need(status=='BOUND_FIXTURE_VERIFIED' and laws==c['starting_laws']==a['body_laws'] and a['events'][0]['ledger']==c['starting_ledger'] and a['pre_result_offer']==c['offer'] and a['known_prior']==c['prior'] and a['mode']==c['mode'] and a['events'][-1]['ledger']==end,'context/ledger linkage differs')
    reduced=verify_gate(a);need(consumer=={'status':a['status'],'consumer_value':a['consumer_value']},'consumer interface differs');return {'status':status,'accepted':True,'source_entered':reduced['source_entered'],'allowance_not_world_debit':True,'native_execution':'NOT_RUN'}
