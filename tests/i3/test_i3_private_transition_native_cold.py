"""Synthetic native-format falsifiers; no registered native life is run.

The synthetic prefix/marker/source intentionally cannot be remote evidence.
The one direct World step in the previous software fixture is reused strictly
as a receipt-shape source; no native output is written or published.
"""
from unittest import TestCase
from copy import deepcopy
from collections import Counter
import json
from i3.modules.genome import midpoint
from i3.modules.world import WorldSpec
from i3.runtime.provenance import world_snapshot
from tools.i3_optional_acquisition_dev.settlement_chain_fixture import settlement_fixture
from tools.i3_private_transition_dev.native_cold import verify_original,PROTOCOL
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,h,digest,BASE,WORK,CHANNELS,FIELDS,cost

def synthetic_native_format(mode,horizon=6):
    old=settlement_fixture(mode)
    world=world_snapshot(WorldSpec('SYNTHETIC_FORMAT_ONLY',5,3,(2,1),tuple(old['manifest']['world']['body'])))
    genome=midpoint();files={'synthetic_not_engine.py':'a'*64};source={'files':files,'sha256':digest(files),'git_head':'b'*40,'working_tree_dirty':False}
    policy='dev_personal_transition_'+mode+'_v1'
    review={'allocation_sha256':'1'*64,'exclusion_sha256':'2'*64,'binding_sha256':'3'*64,'marker_commit':'4'*40,'source_commit':source['git_head'],'source_sha256':source['sha256'],'arm_index':0 if mode=='visible' else 1,'world_seed':100,'genome_seed':200,'life_seed':300,'world_sha256':digest(world),'genome_sha256':digest(genome),'horizon':horizon,'policy':policy,'protocol':PROTOCOL}
    m={'schema':'i3-life-manifest/v2','execution_model':'i3-funded-v2','protocol':PROTOCOL,'source':source,'python':{'implementation':'SYNTHETIC','version':'0'},'world':world,'world_sha256':digest(world),'genome':genome,'life_seed':300,'horizon':horizon}
    claim={'schema':'i3-internal-dev-native-claim/v1','key':digest([review['allocation_sha256'],review['arm_index']]),'review':review,'review_sha256':digest(review),'status':'CLAIMED_BEFORE_WORLD_NO_RETRY'}
    ident={k:review[k] for k in ('source_commit','source_sha256','world_sha256','genome_sha256','life_seed','horizon','policy','protocol')}
    entry={'claim_sha256':digest(claim),'actual_identity':ident,'pre_policy_manifest_sha256':digest(m),'status':'ENTRY_BEFORE_WORLD_NO_RETRY'}
    adm={'claim':claim,'entry':entry,'entry_sha256':digest(entry),'may_retry':False}
    ep={'name':policy,'mode':mode,'scope':'INTERNAL_DEV_NO_SCIENTIFIC_ADMISSION','admission':adm};m['experimental_policy']=ep
    trace=[];competition=[];private_rows=[]
    for tick,x in enumerate(old['steps'][:horizon],1):
        info=deepcopy(x['info']);info['dev_personal_transition']['scope']='INTERNAL_DEV_PERSONAL_TRANSITION_DECISION'
        r=deepcopy(x['record']);r.update(cognitive_work=deepcopy(x['work']),cognitive_accounting=deepcopy(x['accounting']),funding_phases=deepcopy(x['funding_phases']),info=info)
        # One positive learning *format* case, arithmetically paid on terminal
        # row, with no actual learning invoked or claimed.
        if tick==6:
            lp=r['funding_phases']['learning'];lw={'cycles':2,'simulated_steps':16,'memory_items':4,'replays':0};lp['work']=lw
            prices=cost(world['laws'],lw);lp['accounting']={c:{'requested':v,'paid':v,'unpaid':0.} for c,v in prices.items()}
            end=lp['body_before'][:];end[0]-=prices['energy'];end[4]-=prices['vigilance'];lp['body_after_debit']=end;r['body']=end
            d=r['funding_phases']['decision'];r['cognitive_work']={k:d['work'][k]+lw[k] for k in WORK};r['cognitive_accounting']={c:{k:d['accounting'][c][k]+lp['accounting'][c][k] for k in FIELDS} for c in CHANNELS}
        trace.append(r);d=info['observer']
        competition.append({'step_observation':'POST_DECISION_PRE_PHYSICS','body_before_decision':list(d['pre_body']),'inventory_before_decision':[],'funding':info['funding'],'decision_outcome':d['decision_outcome'],'offered_options':d['offered_options'],'scored_options':d['scored_options'],'offered_families':d['offered_families'],'scored_families':d['scored_families'],'paid_option_scores':d['score_witness'],'competition':d.get('competition_witness'),'chosen_option':info['option'],'physical_action':r['action'],'physical_param':r['param'],'paid_decision_work':r['funding_phases']['decision']['work']})
        private_rows.append({'private_state':x['private_state'],'pre_native_state_sha256':digest(['synthetic-state',tick-1]),'post_native_state_sha256':digest(['synthetic-state',tick]),'capture_sha256':digest(['synthetic-capture',tick])})
    out={'manifest':m,'manifest_id':digest(m),'experimental_policy':ep,'trace':trace,'steps_lived':horizon,'world':world['name'],'life_seed':300,'horizon':horizon,'genome':digest(genome),'effect_readout':'full','score_addend_mode':'normal','observer_full_competition':{'schema':'i3-p5e-full-paid-competition/v1','status':'DEVELOPMENT_ONLY_EXTERNAL_WITNESS','steps':competition},'private_transition_settlement':{'schema':'i3-internal-dev-private-settlement/v1','scope':'INTERNAL_DEV_NO_SCIENTIFIC_VERDICT','context':{'manifest_id':digest(m),'admission_receipt_sha256':digest(adm)},'rows':private_rows}}
    reseal(out)
    expected={'review':review,'world':world,'genome':genome,'python':m['python'],'engine_files':1,'native_raw_sha256':h(canon(out)+b'\n'),'local_claim':claim,'local_entry':entry}
    return out,expected

def reseal(out):
    """Test adversary can recompute hashes, not external allocation provenance."""
    t=out['trace'];n=len(t);m=out['manifest'];native=out['manifest_id'];side=out['private_transition_settlement'];ctxsha=digest(side['context']);priv=ctxsha
    ph=h(json.dumps([out['genome'],out['world'],out['life_seed'],out['horizon']],separators=(',',':')).encode())
    totals={c:{k:0. for k in FIELDS} for c in CHANNELS};actions=Counter();updates=replays=0;counts=Counter();fo=Counter();fs=Counter()
    for r,p in zip(t,side['rows']):
        record={k:r[k] for k in BASE};native=digest({'previous':native,'record':record,'work':r['cognitive_work'],'accounting':r['cognitive_accounting'],'funding_phases':r['funding_phases']});ph=h((ph+json.dumps(record,separators=(',',':'),sort_keys=True)).encode())
        p.update(previous=priv,context_sha256=ctxsha,t=r['t'],native_step_head=native,info_sha256=digest(r['info']),private_state_sha256=digest(p['private_state']))
        priv=digest({k:v for k,v in p.items() if k not in ('head','private_state')});p['head']=priv
        for c in CHANNELS:
            for k in FIELDS:totals[c][k]+=r['cognitive_accounting'][c][k]
        lw=r['funding_phases']['learning']['work'];updates+=int(any(lw.values()));replays+=lw['replays'];actions[r['action'] if r['action'] is not None else 'physical_inactivity']+=1
        d=r['info']['observer'];counts[d['decision_outcome']]+=1
        for k in ('offered_options','scored_options','rejected_controls'):counts[k]+=d[k]
        fo.update(d['offered_families']);fs.update(d['scored_families'])
    dead=t[-1]['dead'];terminal='dead' if dead else 'censored';a={'schema':'i3-cognitive-funding/v2','totals':totals,'shortfall_steps':0,'pending_replays':0,'pending_energy':0.,'pending_vigilance':0.,'learning_updates':updates,'replays_executed':replays,'inactive_steps':actions['physical_inactivity'],'status':'SETTLED_FOR_DECLARED_WORK'}
    out.update(steps_lived=n,terminal=terminal,death_causes=dead,final_body=[round(v,6) for v in t[-1]['body']],actions=dict(sorted(actions.items())),drinks=actions['boire'],meals=actions['manger'],first_drink_step=next((r['t'] for r in t if r['action']=='boire'),None),cognitive_accounting=a,trace_head=ph)
    out['observer_decision_diagnostics']={k:counts[k] for k in ('no_processing_budget','no_funded_score','control_rejected','action_admitted','offered_options','scored_options','rejected_controls')}
    for k,data in [('offered_families',fo),('scored_families',fs)]:out['observer_decision_diagnostics'][k]={x:data[x] for x in ('resource','movement','exploration','rest')}
    native=digest({'previous':native,'terminal':terminal,'accounting':a});out['evidence_head']=native
    side['head']=digest({'previous':priv,'context_sha256':ctxsha,'native_terminal_head':native,'steps_lived':n,'terminal':terminal})

class NativeColdFormat(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a,cls.e=synthetic_native_format('visible')
        cls.b,cls.f=synthetic_native_format('masked')
    def check(self,out=None,expected=None,repin=False):
        out=self.a if out is None else out;expected=deepcopy(self.e if expected is None else expected);raw=canon(out)+b'\n'
        if repin:expected['native_raw_sha256']=h(raw)
        return verify_original(raw,expected)
    def test_native_shape_two_modes_and_positive_learning_format(self):
        for x,e in ((self.a,self.e),(self.b,self.f)):
            v=self.check(x,e);self.assertEqual(v['status'],'BOUND_INTERNAL_DEV_ORIGINAL_VERIFIED');self.assertEqual(v['receipt_semantics']['actual_paid_reads'],1);self.assertEqual(v['receipt_semantics']['direct_world_settlements'],6);self.assertEqual(x['cognitive_accounting']['learning_updates'],1)
            self.assertEqual(len(v['contrast_events']),1)
    def test_external_raw_claim_and_review_are_not_self_pinned(self):
        for key in ('local_claim','local_entry','review'):
            e=deepcopy(self.e);e[key]={}
            with self.subTest(key=key),self.assertRaises((ValueError,KeyError)):self.check(expected=e)
        with self.assertRaises(ValueError):self.check(self.b,self.e)
    def test_raw_tamper_and_resealed_semantic_change_fail(self):
        r=deepcopy(self.a);r['trace'][-1]['info']['dev_personal_transition']['optional']['used_p']=.6
        with self.assertRaises(ValueError):self.check(r)
        reseal(r)
        with self.assertRaises(ValueError):self.check(r,repin=True)
    def test_resealed_phase_and_state_continuity_falsifiers(self):
        for mode in ('learning','decision','state','snapshot','terminal'):
            r=deepcopy(self.a)
            if mode=='learning':r['trace'][-1]['funding_phases']['learning']['accounting']['energy']['paid']+=.1
            elif mode=='decision':r['trace'][-1]['funding_phases']['decision']['body_after_debit'][4]+=.01
            elif mode=='state':r['private_transition_settlement']['rows'][2]['pre_native_state_sha256']='a'*64
            elif mode=='snapshot':r['private_transition_settlement']['rows'][2]['private_state']['epoch']+=1
            else:r['trace'].pop();r['private_transition_settlement']['rows'].pop();r['observer_full_competition']['steps'].pop()
            reseal(r)
            with self.subTest(mode=mode),self.assertRaises(ValueError):self.check(r,repin=True)
    def test_fixture_scope_not_interchangeable(self):
        from tools.i3_optional_acquisition_dev.verify_native_transition_consumer import verify_registered,verify
        old=settlement_fixture('visible')
        rows=[{'action':x['record']['action'],'param':x['record']['param'],'work':x['work'],'info':x['info'],'world_accounting':x['observed_world_accounting']} for x in old['steps']]
        verify(rows)
        with self.assertRaises(ValueError):verify_registered(rows)
        r=deepcopy(self.a);r['trace'][-1]['info']['dev_personal_transition']['scope']='UNREGISTERED_DEV_DECISION_FIXTURE_ONLY';reseal(r)
        with self.assertRaises(ValueError):self.check(r,repin=True)
    def test_matched_pair_first_actual_consumed_mix_and_no_downstream_demand(self):
        from tools.i3_private_transition_dev.pair_cold import verify_pair
        p=verify_pair(canon(self.a)+b'\n',self.e,canon(self.b)+b'\n',self.f)
        self.assertEqual(p['status'],'DEV_FIRST_PAID_CONTENT_CONTRAST_WITNESSED')
        self.assertEqual(p['identical_precontrast_steps'],5)
        self.assertTrue(p['first_contrast']['matched_query_work'])
        self.assertEqual(p['first_contrast']['downstream_parity'],'NOT_REQUIRED_AFTER_FIRST_APPLICATION')
    def test_paired_early_state_and_candidate_prestate_or_other_score_falsifiers(self):
        from tools.i3_private_transition_dev.pair_cold import verify_pair
        for mode in ('prefix','candidate','other_score'):
            r=deepcopy(self.b)
            if mode=='prefix':
                v='a'*64;r['private_transition_settlement']['rows'][1]['post_native_state_sha256']=v;r['private_transition_settlement']['rows'][2]['pre_native_state_sha256']=v
            elif mode=='candidate':
                v='a'*64;r['private_transition_settlement']['rows'][4]['post_native_state_sha256']=v;r['private_transition_settlement']['rows'][5]['pre_native_state_sha256']=v
            else:
                x=next(x for x in r['trace'][-1]['info']['observer']['score_witness'] if x['option']!='goto-boire:0,0');x['base_return']+=.000001;x['total_score']+=.000001
                r['observer_full_competition']['steps'][-1]['paid_option_scores']=r['trace'][-1]['info']['observer']['score_witness']
            reseal(r);raw=canon(r)+b'\n';e=deepcopy(self.f);e['native_raw_sha256']=h(raw)
            with self.subTest(mode=mode),self.assertRaises(ValueError):verify_pair(canon(self.a)+b'\n',self.e,raw,e)
    def test_no_contrast_full_pair_retains_insufficient_coverage(self):
        from tools.i3_private_transition_dev.pair_cold import verify_pair
        a,e=synthetic_native_format('visible',5);b,f=synthetic_native_format('masked',5)
        p=verify_pair(canon(a)+b'\n',e,canon(b)+b'\n',f)
        self.assertEqual(p['status'],'DEV_NO_PAID_CONTENT_CONTRAST_COVERAGE')
        self.assertEqual(p['identical_precontrast_steps'],5)
        self.assertIsNone(p['first_contrast'])
