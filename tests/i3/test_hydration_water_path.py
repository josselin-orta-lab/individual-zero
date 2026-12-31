"""Pure water replay fixtures; never executes a World or life."""
import copy
import hashlib,json,unittest
from pathlib import Path
from tools.i3_hydration_load_dev.water_path import audit,urgency

def fixture(truth=True):
    w={'width':3,'height':2,'spawn':[1,0],'body':[80.,65.,45.,95.,100.],
       'water':[[[1,0],{'gain':25.,'stock':1,'max_stock':1,'restock_every':0}],[[0,1],{'gain':18.,'stock':0,'max_stock':1,'restock_every':0}]],
       'changes':[[1,'water_stock',[1,0],0],[1,'water_stock',[0,1],1],[2,'water_stock',[1,0],1],[2,'water_stock',[0,1],0]],
       'laws':{'water_decay':.4}}
    trace=[];pre=45.;threshold=60.;power=2.
    for t,(pos,act,param,delta,wet) in enumerate([([1,0],'boire',None,25.,True),([2,0],'se_deplacer','E',0.,False)],1):
        after=max(0.,min(100.,pre-.4+delta))
        b=[80.,65.,pre,95.,100.];a=[80.,65.,after,95.,100.]
        d={'body':b,'target':'BRANCH_MIX_WITH_OPTIONAL_DISPOSITION','optional':{'personal_urgency':urgency(pre,threshold,power),'status':'DECLINED_WHILE_AFFORDABLE','raw_paid_estimate':None}}
        trace.append({'t':t,'action':act,'param':param,'pos':pos,'body':a,'dead':[],
                      'funding_phases':{'decision':{'body_before':b,'body_after_debit':b},'learning':{'body_before':a,'body_after_debit':a}},
                      'info':{'dev_personal_transition':d}})
        pre=after
    out={'manifest':{'world':w,'genome':{'genes':{'theta.water':threshold,'p.water':power}},'horizon':2},
         'steps_lived':2,'trace':trace,'final_body':[80.,65.,round(pre,6),95.,100.]}
    if truth:out['private_origin_truth_witness']={'status':'COMPLETE_OBSERVER_WITNESS','rows':[{'primitive':{'t':i+1,'world_tick_before':i,'origin_world':[1,0],'origin_wet':wet,'status':'OBSERVED_PREDECISION_WORLD_BIT','reason':None}} for i,wet in enumerate((True,False))]}
    return out

class WaterPath(unittest.TestCase):
    def test_exact_schedule_and_physiology(self):
        r=audit(fixture(),require_truth=True)
        self.assertEqual(r['status'],'WATER_CHANNEL_AND_ORIGIN_BIT_REPLAY_MATCHED')
        self.assertEqual(r['counts']['positive_urgency_offers'],1)
        self.assertEqual(r['counts']['zero_urgency_offers'],1)
        self.assertEqual([x['origin_wet_before'] for x in r['rows']],[True,False])
        self.assertEqual(audit(fixture(False),require_truth=False)['status'],'WATER_CHANNEL_REPLAY_MATCHED_NO_TRUTH_SIDECAR')
    def test_reject_tampered_truth_water_schedule_position_urgency(self):
        for kind in ('truth','body','schedule','position','urgency','missing_truth','restock'):
            d=fixture()
            if kind=='truth':d['private_origin_truth_witness']['rows'][1]['primitive']['origin_wet']=True
            if kind=='body':d['trace'][1]['body'][2]+=1
            if kind=='schedule':d['manifest']['world']['changes'].pop()
            if kind=='position':d['trace'][1]['pos']=[0,0]
            if kind=='urgency':d['trace'][0]['info']['dev_personal_transition']['optional']['personal_urgency']=0.
            if kind=='missing_truth':d.pop('private_origin_truth_witness')
            if kind=='restock':d['manifest']['world']['water'][0][1]['restock_every']=1
            with self.subTest(kind=kind),self.assertRaises(ValueError):audit(d,require_truth=True)
    def test_boundary_and_zero_water(self):
        self.assertEqual(urgency(60.,60.,2.),0.)
        self.assertEqual(urgency(0.,60.,2.),1.)
        self.assertGreater(urgency(59.,60.,2.),0.)
        with self.assertRaises(ValueError):urgency(101.,60.,2.)

    def test_exact_prior_readback_metadata(self):
        from tools.i3_hydration_load_dev.review_previous import REPORT_SHA
        repo=Path(__file__).resolve().parents[2]
        raw=(repo/'docs/research/studies/i3-native-hydration-load-appraisal-dev-20261231/PRIOR_WATER_PATH_REVIEW.json').read_bytes()
        v=json.loads(raw)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),REPORT_SHA)
        self.assertEqual(len(v['rows']),64)
        self.assertEqual(sum(r['counts']['settled_ticks'] for r in v['rows']),3072)
        truth=[r for r in v['rows'] if r['status']=='WATER_CHANNEL_AND_ORIGIN_BIT_REPLAY_MATCHED']
        self.assertEqual(len(truth),32)
        self.assertEqual(sum(r['counts']['settled_ticks'] for r in truth),1536)
        self.assertEqual(v['scientific_verdict'],'NOT_ISSUED')


if __name__=='__main__':unittest.main()
