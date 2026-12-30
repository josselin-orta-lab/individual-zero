"""Synthetic periodic observation coverage and plan checks; no native life."""
import copy,json,unittest
from tools.i3_history_periodic_pair_dev import plan as P,roster as R,coverage as C,history_contract as H
from i3.modules.world import World,WorldSpec,WaterSource
from i3.modules.body import CognitiveWork

class Plan(unittest.TestCase):
 def test_roster_phase_and_geometry(self):
  p=P.design();self.assertEqual(len(R.check_plan_pairs(p)),24);self.assertEqual(len(p['units']),16);self.assertEqual(len(p['prior_completed_studies']),8)
  for i in range(0,16,2):
   a,b=p['units'][i:i+2];self.assertEqual(a['world'],b['world']);self.assertEqual(a['phase'],('initial-wet' if a['replicate']==0 else 'initial-dry'));self.assertEqual(a['world']['changes'],[[t,'water_stock',a['origin_world'],int(H.stock(t,a['period'],a['phase']))] for t in range(1,33)])
  for field,value in [('phase','initial-dry'),('period',99),('seed',1<<255)]:
   q=copy.deepcopy(p);q['units'][0][field]=value;self.assertRaises(ValueError,R.check_plan_pairs,q)
 def test_world_stock_reset_at_next_capture_even_after_drink(self):
  # Completely fictitious tiny non-candidate world; no engine life or assigned seed.
  for period in (4,6):
   for phase in ('initial-wet','initial-dry'):
    origin=(0,0); spec=WorldSpec('SYNTHETIC_PERIODIC_CONTRACT',2,1,origin,(100.,100.,40.,100.,100.),{origin:WaterSource(1.,int(H.stock(0,period,phase)),1,0)},changes=tuple((t,'water_stock',origin,int(H.stock(t,period,phase))) for t in range(1,17)));w=World(spec)
    for t in range(1,17):
     current=w.capture()['here'][0];self.assertEqual(current,H.stock(t-1,period,phase));w.step('boire' if current else 'attendre',None,CognitiveWork());self.assertEqual(w.capture()['here'][0],H.stock(t,period,phase))

def row(t,pre,post,paid=True,water=False,score=False,adm=False):return {'tick':t,'pre':pre,'post':post,'paid':paid,'water':water,'target_score':score,'target_admitted':adm,'score_count':int(paid),'decision_work':{'simulated_steps':int(paid)}}
class Coverage(unittest.TestCase):
 def test_periodic_context_not_first_return_prefix(self):
  rs=[row(1,[0,0],[1,0],water=False),row(2,[1,0],[2,0]),row(3,[2,0],[1,0],score=True),row(4,[1,0],[0,0]),row(5,[0,0],[1,0],water=True),row(6,[1,0],[2,0]),row(7,[2,0],[2,0],score=True),row(8,[2,0],[2,0]),row(9,[2,0],[2,0],score=True)]
  q=H.classify(rs,'censored','initial-dry',4);self.assertEqual(q['counts']['dry_nonvisible_target_scores'],2);self.assertEqual(q['counts']['paid_direct_dry'],1);self.assertEqual(q['counts']['paid_direct_wet'],1);self.assertEqual(q['paid_direct_bit_flips'],1)
  r=copy.deepcopy(rs);r[0]['water']=True;self.assertRaises(ValueError,H.classify,r,'censored','initial-dry',4)
 def test_group_both_classes_same_root_in_both_blocks(self):
  pairs=[]
  for block in ('primary','technical-repeat'):
   for root in ('rect9x3','rect6x4'):
    for rep in range(2):pairs.append({'pair':f'{block}/{root}/r{rep}','periodic_counts':{'last_wet_fractional_unequal':int(rep==0),'last_dry_fractional_unequal':int(rep==1)}})
  self.assertEqual(C.group_coverage(pairs,True)['covered_roots'],['rect9x3','rect6x4']);self.assertEqual(C.group_coverage(pairs,False)['covered_roots'],[])
  pairs[0]['periodic_counts']['last_wet_fractional_unequal']=0;pairs[6]['periodic_counts']['last_wet_fractional_unequal']=0;self.assertEqual(C.group_coverage(pairs,True)['covered_roots'],[])
 def test_geometry_dry_score_and_last_bit_are_separate(self):
  unit={'phase':'initial-dry','period':2};rows=[];trace=[]
  for t,(pos,bit,score,p) in enumerate([([2,0],True,True,.6),([2,0],False,True,.4),([2,0],True,True,.6),([0,0],True,True,.4),([2,0],False,False,.4)],1):
   rows.append({'tick':t,'before_refresh':{'personal_position':pos},'refresh':{},'after_decision':{'target_visible':sum(abs(v) for v in pos)<2,'map_water':bit},'decision_work':{'simulated_steps':2},'score':{} if score else None,'offer':{'probability':p},'branches':[{'complete':True,'return_value':1.},{'complete':True,'return_value':0.}],'previous_observation_age_ticks':1,'target_admitted':False});trace.append({'t':t,'info':{'observer':{'scored_options':1}}})
  q=C.coverage(unit,rows,{'trace':trace});self.assertEqual(q['counts']['last_wet_fractional_unequal'],1);self.assertEqual(q['counts']['last_dry_fractional_unequal'],1);self.assertEqual(q['counts']['dry_nonvisible_target_scores'],2);self.assertEqual(q['counts']['dry_nonvisible_funded_score_opportunities'],3)
  bad=copy.deepcopy(rows);bad[0]['after_decision']['target_visible']=True;self.assertRaises(ValueError,C.coverage,unit,bad,{'trace':trace})
if __name__=='__main__':unittest.main()
