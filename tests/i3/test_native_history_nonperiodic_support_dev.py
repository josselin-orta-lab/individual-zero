"""Synthetic first-return support rules, not a native life or fitted predictor."""
import copy,unittest
from tools.i3_history_nonperiodic_support_dev import coverage as C, plan as P, roster as R

def fixture(terminal='censored'):
    # First visibility t1, nonvisible paid t3, returns by movement t4, capture t5.
    pre=[[0,0],[1,0],[2,0],[1,0],[0,0],[0,0]];post=[[1,0],[2,0],[1,0],[0,0],[0,0],[0,0]];rows=[];trace=[];res=[]
    for i,(a,b) in enumerate(zip(pre,post),1):
        visible=sum(abs(v) for v in a)<=1;bit=i<5;state={'map_known':True,'target_visible':visible,'personal_position':a,'map_water':bit,'hist_water_belief':.74,'hist_count':i};last=2 if i>=3 else (1 if i==2 else None);age=None if last is None else i-last
        rows.append({'tick':i,'before_refresh':{'personal_position':a},'refresh':state,'after_decision':state,'last_paid_observation_before':last,'previous_observation_age_ticks':age,'presence_reads':[{'caller':'options','value':.74}] if i==3 else [],'score':None,'target_admitted':False})
        trace.append({'t':i,'pos':b,'action':'se_deplacer' if a!=b else 'attendre'});res.append({'step':i,'personal_position':a,'capture_here_water':bit if a==[0,0] else False})
    return {'origin_world':[0,0]},rows,{'trace':trace,'observer_resource_acquisition':{'steps':res},'terminal':terminal}
class Support(unittest.TestCase):
 def test_first_candidate_then_first_motor_and_immediate_paid_label(self):
    u,r,n=fixture();v=C.coverage(u,r,n);self.assertEqual(v['status'],'PAID_DIRECT_DRY');self.assertEqual(v['candidate']['tick'],3);self.assertEqual(v['return_motor_tick'],4);self.assertEqual(v['capture_tick'],5);self.assertIs(v['label'],False);self.assertEqual(v['candidate']['reference_presence_value'],.74);self.assertTrue(v['candidate']['actual_presence_read']);self.assertTrue(v['candidate']['p_differs_last_bit']);self.assertFalse(v['candidate']['age_axes_differ']);self.assertAlmostEqual(v['descriptive_errors']['reference_brier'],.74**2);self.assertAlmostEqual(v['descriptive_errors']['bit_minus_reference_brier'],1-.74**2)
 def test_unpaid_first_return_capture_not_replaced(self):
    u,r,n=fixture();r[4]['refresh']=None;r[5]['after_decision']['map_water']=True;n['observer_resource_acquisition']['steps'][5]['capture_here_water']=True;v=C.coverage(u,r,n);self.assertEqual(v['status'],'FIRST_RETURN_CAPTURE_UNFUNDED');self.assertIsNone(v['label']);self.assertEqual(v['capture_tick'],5)
 def test_no_return_death_and_last_step_are_distinct(self):
    u,r,n=fixture('dead');n['trace']=n['trace'][:3];n['observer_resource_acquisition']['steps']=n['observer_resource_acquisition']['steps'][:3];self.assertEqual(C.coverage(u,r[:3],n)['status'],'NO_MOTOR_RETURN_DEAD');u,r,n=fixture();n['trace']=n['trace'][:4];n['observer_resource_acquisition']['steps']=n['observer_resource_acquisition']['steps'][:4];self.assertEqual(C.coverage(u,r[:4],n)['status'],'RETURN_AT_TERMINAL_WITHOUT_CAPTURE_CENSORED');u,r,n=fixture();r[2]['refresh']=None;self.assertEqual(C.coverage(u,r,n)['status'],'NO_ELIGIBLE_OPPORTUNITY_CENSORED')
 def test_paid_epoch_gap_not_nominal_tick_age(self):
    u,r,n=fixture();r[1]['refresh']=None;r[2]['last_paid_observation_before']=1;r[2]['previous_observation_age_ticks']=2;v=C.coverage(u,r,n);self.assertEqual(v['candidate']['age_ticks'],2);self.assertEqual(v['candidate']['age_paid_perception_epochs'],1);self.assertTrue(v['candidate']['age_axes_differ'])
 def test_impossible_second_paid_epoch_at_first_mixed_candidate_rejected(self):
    u,r,n=fixture();r[2]['after_decision']['hist_water_belief']=0.;r[2]['presence_reads']=[];r[3]['before_refresh']['personal_position']=[2,0];r[3]['after_decision']={'map_known':True,'target_visible':False,'personal_position':[2,0],'map_water':True,'hist_water_belief':.74,'hist_count':2};r[3]['refresh']=r[3]['after_decision'];r[3]['last_paid_observation_before']=2;r[3]['previous_observation_age_ticks']=2;n['observer_resource_acquisition']['steps'][3]['personal_position']=[2,0];self.assertRaises(ValueError,C.coverage,u,r,n)
 def test_geometry_source_and_label_mismatch_rejected(self):
    for how in ('time','read','label'):
     u,r,n=fixture()
     if how=='time':r[2]['tick']=4
     elif how=='read':r[2]['presence_reads'][0]['value']=.8
     else:n['observer_resource_acquisition']['steps'][4]['capture_here_water']=True
     self.assertRaises(ValueError,C.coverage,u,r,n)
 def test_selector_does_not_skip_first_mixed_candidate_even_when_value_equals_bit(self):
    u,r,n=fixture();r[2]['after_decision']['hist_water_belief']=.001;r[2]['after_decision']['map_water']=False;r[2]['presence_reads']=[];v=C.coverage(u,r,n);self.assertEqual(v['candidate']['tick'],3);self.assertEqual(v['candidate']['historical_belief'],.001);self.assertFalse(v['candidate']['p_differs_last_bit'])
 def test_support_roots_separate_predictor_variation_and_parity(self):
    pairs=[]
    for block in ('primary','technical-repeat'):
     for root in ('compact3x2','compact4x2'):
      for rep in range(4):pairs.append({'pair':f'{block}/{root}/r{rep}','return_support':{'candidate':{'age_ticks':1+rep%2,'reference_presence_value':float(rep%2),'p_differs_last_bit':False,'age_axes_differ':False,'actual_presence_read':True},'status':'PAID_DIRECT_WET' if rep%2 else 'PAID_DIRECT_DRY','label':bool(rep%2),'descriptive_errors':{}}})
    q=C.group_coverage(pairs,True);self.assertEqual(q['covered_roots'],[]);self.assertEqual(q['presence_vs_bit_support_roots'],[]);
    for row in pairs:row['return_support']['candidate']['p_differs_last_bit']=row['return_support']['label']
    self.assertEqual(C.group_coverage(pairs,True)['covered_roots'],[])
    for row in pairs:row['return_support']['candidate']['p_differs_last_bit']=True
    q=C.group_coverage(pairs,True);self.assertEqual(q['covered_roots'],['compact3x2','compact4x2']);self.assertEqual(q['presence_vs_bit_support_roots'],['compact3x2','compact4x2']);self.assertEqual(q['age_variation_support_roots'],['compact3x2','compact4x2']);self.assertEqual(q['tick_epoch_separation_roots'],[]);self.assertEqual(C.group_coverage(pairs,False)['covered_roots'],[])
 def test_exact_balanced_complementary_schedule(self):
    from tools.i3_history_nonperiodic_support_dev.schedule import sequence,BLOCKS,ROOTS,FAMILIES
    allseq=set()
    for block in BLOCKS:
     for root in ROOTS:
      for family in FAMILIES:
       a=sequence(block,root,family,'initial-wet');b=sequence(block,root,family,'initial-dry');self.assertEqual([x+y for x,y in zip(a,b)],[1]*33);self.assertEqual(sum(a[1:17]),8);self.assertEqual(sum(a[17:]),8);self.assertFalse(any(all(a[i]==a[i-k] for i in range(k,len(a))) for k in range(1,17)));self.assertNotIn(tuple(a),allseq);allseq.add(tuple(a))
    self.assertEqual(len(allseq),8)
 def test_roster_fresh_and_compact_phase(self):
    p=P.design();self.assertEqual(len(R.check_plan_pairs(p)),48);self.assertEqual(len(p['prior_completed_studies']),11);self.assertEqual(p['units'][0]['world']['body'][2],45.);self.assertEqual(p['units'][0]['world']['width'],3);self.assertEqual(p['units'][8]['world']['width'],4);self.assertEqual(p['units'][4]['family'],'b')
if __name__=='__main__':unittest.main()
