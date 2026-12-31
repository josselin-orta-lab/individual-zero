"""Fabricated receipt chains, no engine or cohort execution."""
import copy,unittest
from tools.i3_origin_marginal_early_regime_switch_dev.renewal import renew
def work(c=0,m=0):return {'cycles':c,'simulated_steps':0,'memory_items':m,'replays':0}
def chain(events):
    memory={'pulse':0,'slots':[None]*8,'cursor':0,'latest':None};rows=[];trace=[]
    for t,event in enumerate(events,1):
        a=copy.deepcopy(memory);b=copy.deepcopy(a);q={'status':'NOT_OFFERED','work_before':work(),'work_after':work(),'baseline_p':None,'used_p':None,'raw_receipt':None}
        if type(event) is bool:
            s={'status':'STAMP_STORED','visible_bit':event,'work_before':work(),'work_after':work(1,5)};b['slots'][a['cursor']]=[t-1,event];b['latest']=t-1;b['cursor']=(a['cursor']+1)%8
        else:
            s={'status':'NO_VISIBLE_OBSERVATION','visible_bit':None,'work_before':work(),'work_after':work()}
            if event=='measure':
                stamps=[z for z in b['slots'] if z is not None];n=len(stamps);wet=sum(z[1] for z in stamps);gap=t-1-b['latest'];q={'status':'MEASURED','work_before':work(),'work_after':work(12,13),'baseline_p':.4,'used_p':.4,'raw_receipt':{'support':n,'wet':wet,'slots_inspected':8,'elapsed_gap':gap,'planned_moves':2,'arrival_gap':gap+2,'empirical_p':wet/n if n>=2 else None,'beta11_p':(wet+1)/(n+2) if n>=2 else None}}
        memory=b|{'pulse':t};rows.append({'t':t,'before':a,'after_decision':b,'after_settlement':memory,'storage':s,'query':q});trace.append({'t':t,'info':{'dev_personal_marginal':{'storage':copy.deepcopy(s),'query':copy.deepcopy(q)}}})
    return rows,trace
class Renewal(unittest.TestCase):
 def test_boundary_actual_stamp_and_no_forced_update(self):
  r,t=chain([False,True,None,None,'measure',False,True,'measure'])
  x,n=renew(r,t,6);self.assertEqual(n,4);self.assertEqual([z['new_retained'] for z in x],[0,2]);self.assertEqual(x[1]['new_capture_ticks'],[6,7])
 def test_elapsed_not_renewed(self):
  r,t=chain([False,True]+[None]*15+['measure']);x,n=renew(r,t,3);self.assertEqual(n,2);self.assertEqual(x[0]['new_retained'],0)
 def test_ring_overwrite(self):
  r,t=chain([False]*8+[True]*9+['measure']);x,n=renew(r,t,9);self.assertEqual(n,17);self.assertEqual(x[0]['new_retained'],8);self.assertEqual(x[0]['new_paid_ever'],9);self.assertEqual(x[0]['old_retained'],0)
 def test_unpaid_stamp_fails(self):
  r,t=chain([False,True,'measure']);r[0]['storage']['work_after']=work();t[0]['info']['dev_personal_marginal']['storage']['work_after']=work()
  with self.assertRaises(ValueError):renew(r,t,2)
 def test_forged_snapshot_or_measurement_fails(self):
  r,t=chain([False,True,'measure']);r[-1]['before']['slots'][0]=[0,True]
  with self.assertRaises(ValueError):renew(r,t,2)
  r,t=chain([False,True,'measure']);r[-1]['query']['raw_receipt']['wet']=0;t[-1]['info']['dev_personal_marginal']['query']['raw_receipt']['wet']=0
  with self.assertRaises(ValueError):renew(r,t,2)
if __name__=='__main__':unittest.main()
