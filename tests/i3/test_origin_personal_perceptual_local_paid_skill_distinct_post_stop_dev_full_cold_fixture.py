"""One fabricated complete receipt fixture through the cold reader.
No ticket mint, run_life, World.step, real cohort coordinates, or archive.
The declared source/claim below is fictional. Physical event is manually
assembled from the pure body law and one software decision fixture.
"""
import copy,json,unittest
from dataclasses import asdict
from collections import Counter
from unittest.mock import patch
from i3.modules.genome import midpoint,digest as genome_digest
from i3.modules.body import BodyLaws,CognitiveBudget,CognitiveWork,transition
from i3.modules.world import WorldSpec,World,WaterSource
from i3.modules.personal_perceptual_feedback_dev_mind import PersonalPerceptualFeedbackDevMind
from i3.runtime.personal_perceptual_feedback_admission import PROTOCOL,PULSE_LAW,DEADLINE_LAW,MASKED_POLICY,TRUTH_MASKED_POLICY
from i3.runtime.personal_perceptual_feedback_native_observer import PerceptualFeedbackSettlementChain
from i3.runtime.personal_transition_truth_observer import DetachedTruthObserver
from i3.runtime.competition_observer import capture_competition
from i3.runtime.provenance import digest,world_snapshot
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,h,BASE
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.native_cold import verify_original,FUNDING,FAMILIES
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.pair_cold import verify_pair

LAWS=BodyLaws();MOVE={'N':(0,-1),'E':(1,0),'S':(0,1),'W':(-1,0)}
def fixture(*,truth,paid):
    body=(100.,70.,30.,95.,100.) if paid else (0.,70.,30.,95.,0.)
    origin=(1,0);backup=(0,1);spec=WorldSpec('SYNTHETIC_OFFLINE_RECEIPT_FIXTURE',3,2,origin,body,water={origin:WaterSource(25.,1,1,0),backup:WaterSource(18.,1,1,0)},changes=((1,'water_stock',origin,0),(1,'water_stock',backup,1)),laws=LAWS)
    genome=midpoint();g=genome_digest(genome);world_snap=world_snapshot(spec);policy=TRUTH_MASKED_POLICY if truth else MASKED_POLICY;source_files={'src/fictional-fixture.py':'a'*64};source={'files':source_files,'sha256':digest(source_files),'git_head':'b'*40,'working_tree_dirty':False};py={'implementation':'CPython','version':'FIXTURE_NOT_RUNTIME'}
    review={'allocation_sha256':'c'*64,'exclusion_sha256':'d'*64,'binding_sha256':'e'*64,'marker_commit':'f'*40,'source_commit':source['git_head'],'source_sha256':source['sha256'],'arm_index':2 if truth else 1,'world_seed':3,'genome_seed':4,'life_seed':123,'world_sha256':digest(world_snap),'genome_sha256':g,'horizon':1,'policy':policy,'protocol':PROTOCOL}
    manifest={'schema':'i3-life-manifest/v2','execution_model':'i3-funded-v2','protocol':PROTOCOL,'source':source,'python':py,'world':world_snap,'world_sha256':review['world_sha256'],'genome':genome,'life_seed':123,'horizon':1}
    claim={'schema':'i3-internal-dev-perceptual-feedback-native-claim/v1','key':digest([review['allocation_sha256'],review['arm_index']]),'review':review,'review_sha256':digest(review),'status':'CLAIMED_BEFORE_WORLD_NO_RETRY'};identity={k:review[k] for k in ('source_commit','source_sha256','world_sha256','genome_sha256','life_seed','horizon','policy','protocol')};entry={'claim_sha256':digest(claim),'actual_identity':identity,'pre_policy_manifest_sha256':digest(manifest),'status':'ENTRY_BEFORE_WORLD_NO_RETRY'};admission={'claim':claim,'entry':entry,'entry_sha256':digest(entry),'may_retry':False};policy_record={'name':policy,'mode':'masked','scope':'INTERNAL_DEV_NO_SCIENTIFIC_ADMISSION','admission':admission,'pulse_law':PULSE_LAW,'deadline_law':DEADLINE_LAW}
    if truth:policy_record['truth_observer']='ORIGIN_PREDECISION_WORLD_BIT_EXTERNAL_ONLY_V1'
    manifest['experimental_policy']=policy_record;mid=digest(manifest);m=PersonalPerceptualFeedbackDevMind(genome,123,observer_decision_diagnostics=True,observer_full_competition=True);w=World(spec);c=PerceptualFeedbackSettlementChain(mid,admission,origin);capture=w.capture();c.before_decision(m,w,capture)
    tw=DetachedTruthObserver({'manifest_id':mid,'admission_receipt_sha256':digest(admission),'world_sha256':review['world_sha256'],'origin_world':list(origin)}) if truth else None
    if tw:tw.before(w,1,c.pre)
    budget=CognitiveBudget(capture['body'],LAWS);action,param,work,info=m.decide(capture,budget);c.after_decision(m,info);comp=capture_competition(info=info,action=action,param=param,work=work,allowed=budget,capture=capture)
    # Fabricate one physically consistent event using the pure body law only.
    # This is not a native execution and no World.step or learning is called.
    water_gain=25. if action=='boire' else 0.;account={};after,dead=transition(body,action,LAWS,work,water_gain=water_gain,accounting=account)
    if action=='se_deplacer':dx,dy=MOVE[param];w.pos=(w.pos[0]+dx,w.pos[1]+dy)
    w.t=1;w.body=after;w.dead=dead;w.water[origin].stock=0;w.water[backup].stock=1;m.after_temporal_body_settlement();c.after_body(m,w,{'body':after,'dead':dead})
    zero={k:{'requested':0.,'paid':0.,'unpaid':0.} for k in ('energy','vigilance')};phases={'decision':{'work':asdict(work),'accounting':account,'body_before':list(body),'body_after_debit':list(budget.remaining)},'learning':{'work':asdict(CognitiveWork()),'accounting':zero,'body_before':list(after),'body_after_debit':list(after)}}
    record={'t':1,'action':action,'param':param,'option':info['option'],'body':list(after),'pos':list(w.pos),'dead':list(dead)};native=digest({'previous':mid,'record':record,'work':asdict(work),'accounting':account,'funding_phases':phases});c.after_settlement(m,w,info,1,native)
    if tw:tw.after(c.rows[-1],1)
    terminal='dead' if dead else 'censored';physical=h(json.dumps([g,spec.name,123,1],separators=(',',':')).encode());physical=h((physical+json.dumps(record,separators=(',',':'),sort_keys=True)).encode());acts={action if action is not None else 'physical_inactivity':1};acct={'schema':'i3-cognitive-funding/v2','totals':account,'shortfall_steps':0,'pending_replays':0,'pending_energy':0.,'pending_vigilance':0.,'learning_updates':0,'replays_executed':0,'inactive_steps':int(action is None),'status':'SETTLED_FOR_DECLARED_WORK'};terminal_head=digest({'previous':native,'terminal':terminal,'accounting':acct});diag=info['observer'];diags={v:int(diag['decision_outcome']==v) for v in FUNDING.values()}|{k:diag[k] for k in ('offered_options','scored_options','rejected_controls','offered_families','scored_families')}
    out={'manifest':manifest,'experimental_policy':policy_record,'manifest_id':mid,'world':spec.name,'genome':g,'life_seed':123,'horizon':1,'steps_lived':1,'terminal':terminal,'death_causes':list(dead),'actions':acts,'drinks':int(action=='boire'),'meals':int(action=='manger'),'first_drink_step':1 if action=='boire' else None,'final_body':[round(v,6) for v in after],'cognitive_accounting':acct,'evidence_head':terminal_head,'trace_head':physical,'observer_full_competition':{'schema':'i3-p5e-full-paid-competition/v1','status':'DEVELOPMENT_ONLY_EXTERNAL_WITNESS','steps':[comp]},'observer_decision_diagnostics':diags,'observer_internal_position':list(m.pos),'outcome_model_sha256':'1'*64,'spatial_beliefs_sha256':'2'*64,'learning_intervention':'normal','retained_outcome_learning_updates':0,'shadow_discarded_outcome_updates':0,'effect_readout':'full','score_addend_mode':'normal','trace':[record|{'cognitive_work':asdict(work),'cognitive_accounting':account,'funding_phases':phases,'info':info}],'private_perceptual_feedback_settlement':c.finish(terminal_head,terminal,1)}
    if tw:out['private_perceptual_feedback_truth_witness']=tw.finish(terminal_head,terminal,1)
    raw=canon(out)+b'\n';external={'review':review,'world':world_snap,'genome':genome,'python':py,'engine_files':1,'native_raw_sha256':h(raw),'local_claim':claim,'local_entry':entry};return raw,external
class FullColdFixture(unittest.TestCase):
    def test_cold_reader_fresh_process_no_native_import(self):
        import os,subprocess,sys
        from pathlib import Path
        root=Path(__file__).resolve().parents[2]
        script='import sys; import tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.native_cold; assert not {"i3.runtime.life","i3.modules.world"}&set(sys.modules)'
        env={**os.environ,'PYTHONPATH':str(root/'src')+os.pathsep+str(root)}
        r=subprocess.run([sys.executable,'-c',script],cwd=root,env=env,capture_output=True,text=True,timeout=60)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
    def test_paid_and_unfunded_full_synthetic_cold_parity(self):
        for paid in (False,True):
            with self.subTest(paid=paid),patch('i3.runtime.life.run_life',side_effect=AssertionError('no life fixture')),patch.object(World,'step',side_effect=AssertionError('no world step')):
                x,ex=fixture(truth=True,paid=paid);y,ey=fixture(truth=False,paid=paid);p=verify_pair(x,ex,y,ey);self.assertEqual(p['status'],'DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED');self.assertEqual(p['steps'],1);self.assertEqual(p['receipt_semantics']['stored'],int(paid));self.assertEqual(p['external_diagnostic']['counts']['no_optional_offer'],1);self.assertEqual(p['personal_feedback_diagnostic']['registered_debts'],0);self.assertEqual(p['personal_feedback_diagnostic']['conditional_personal_mse'],None)
    def test_verified_original_to_shadow_bridge(self):
        from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.shadow_readout import native_heads
        from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev.paired_shadow import replay,attach_external
        for paid in (False,True):
            with self.subTest(paid=paid),patch('i3.runtime.life.run_life',side_effect=AssertionError('no life fixture')),patch.object(World,'step',side_effect=AssertionError('no world step')):
                raw,expected=fixture(truth=True,paid=paid);verified=verify_original(raw,expected);x=json.loads(raw);side=x['private_perceptual_feedback_settlement']
                d=replay(side,side['context'],x['trace'],native_heads(x),x['evidence_head'],x['terminal'],x['steps_lived'])
                self.assertEqual(d['registered'],verified['receipt_semantics']['feedback_registered'])
                self.assertEqual(attach_external(d,verified['external_diagnostic']['rows'],1),[])
                x['evidence_head']='0'*64
                with self.assertRaises(ValueError):native_heads(x)
    def test_full_fixture_rejects_relabelled_claim_wrong_body_or_missing_digest(self):
        x,e=fixture(truth=True,paid=False)
        for kind in ('claim','body','postmortem','pulse'):
            y=json.loads(x);v=copy.deepcopy(e)
            if kind=='claim':v['local_claim']['schema']='i3-internal-dev-native-claim/v1'
            elif kind=='body':y['trace'][0]['funding_phases']['learning']['body_before'][2]=0.
            elif kind=='postmortem':y['outcome_model_sha256']='bad'
            else:y['private_perceptual_feedback_settlement']['rows'][0]['after_settlement']['pulse']=2
            raw=canon(y)+b'\n';v['native_raw_sha256']=h(raw)
            with self.subTest(kind=kind),self.assertRaises((ValueError,KeyError)):verify_original(raw,v)
if __name__=='__main__':unittest.main()
