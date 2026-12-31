"""Fixed pre-exposure design and pair context; no native execution."""
import copy,json,hashlib,unittest
from unittest.mock import patch
from tools.i3_hydration_load_dev.design import design
from tools.i3_hydration_load_dev.schedule import DECAY
from tools.i3_hydration_load_dev.pair_cold import check_contexts,unchanged_world
from tools.i3_history_nonperiodic_support_dev.phase_contract import canon,digest

class Design(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.design=design()
    def test_exact_design_and_pair_roster(self):
        p=self.design;rows=p['units']
        self.assertEqual(hashlib.sha256(canon(p)+b'\n').hexdigest(),'2c436919a675a4707f6d10f314b23f2fcbc0c7fa7b54a994134ba1021f4f85e6')
        self.assertEqual(len(rows),64)
        self.assertEqual(len({u[k] for u in rows for k in ('index','world_seed','genome_seed','life_seed')}),160)
        self.assertEqual(len({(u['block'],u['root'],u['ecology']) for u in rows}),8)
        for i in range(0,64,2):
            a,b=sorted(rows[i:i+2],key=lambda u:DECAY[u['arm']])
            self.assertEqual(a['pair'],b['pair']);self.assertEqual(a['genome'],b['genome'])
            self.assertEqual(unchanged_world(a['world']),unchanged_world(b['world']))
            self.assertEqual(a['world']['laws']['water_decay'],.4)
            self.assertEqual(b['world']['laws']['water_decay'],.8)
            self.assertEqual(a['policy'],b['policy'])
    def test_context_strict_treatment_and_inputs(self):
        a,b=sorted(self.design['units'][:2],key=lambda u:DECAY[u['arm']])
        def context(u):
            return {'review':{'policy':u['policy'],'arm_index':u['index'],'world_sha256':u['world_sha256'],
                              'genome_sha256':u['genome_sha256'],'world_seed':u['world_seed'],'genome_seed':u['genome_seed'],'life_seed':u['life_seed']},
                    'genome':u['genome'],'world':u['world'],'python':{'implementation':'CPython','version':'3.12.16'},'engine_files':278}
        c,d=context(a),context(b);check_contexts(c,d)
        for change in ('water_decay','initial_body','schedule','genome','shared_seed','policy','arm_index'):
            x=copy.deepcopy(d)
            if change=='water_decay':x['world']['laws']['water_decay']=.4
            if change=='initial_body':x['world']['body'][2]=40.
            if change=='schedule':x['world']['changes'][0][-1]^=1
            if change=='genome':x['genome']['genes']['theta.water']+=.1
            if change=='shared_seed':x['review']['world_seed']+=1
            if change=='policy':x['review']['policy']='dev_personal_transition_masked_v1'
            if change=='arm_index':x['review']['arm_index']=c['review']['arm_index']
            with self.subTest(change=change),self.assertRaises(ValueError):check_contexts(c,x)

    def test_pair_projection_keeps_unshared_terminal_ticks(self):
        from tools.i3_hydration_load_dev import pair_cold as P
        a,b=sorted(self.design['units'][:2],key=lambda u:DECAY[u['arm']])
        def context(u):
            return {'review':{'policy':u['policy'],'arm_index':u['index'],'world_sha256':u['world_sha256'],
                              'genome_sha256':u['genome_sha256'],'world_seed':u['world_seed'],'genome_seed':u['genome_seed'],'life_seed':u['life_seed']},
                    'genome':u['genome'],'world':u['world'],'python':{'implementation':'CPython','version':'3.12.16'},'engine_files':278}
        def arm(decay,steps,term):
            rows=[{'t':i+1,'pre_water':45.-i*decay,'post_water':45.-(i+1)*decay,'pre_pos':[1,0],'post_pos':[1,0],
                   'origin_wet_before':False,'urgency':.1+i*.01,'optional_status':None} for i in range(steps)]
            c=dict.fromkeys(P.KEYS,0);c['settled_ticks']=steps;c['positive_urgency_ticks']=steps
            return {'steps':steps,'terminal':term,'native_head':str(decay),'origin_truth':{'counts':{'supported_labeled':0}},
                    'water_path':{'rows':rows,'counts':c,'target_dispositions':{'TARGET_NOT_OFFERED':steps},'water_decay':decay}}
        x,y=arm(.4,2,'censored'),arm(.8,1,'dead')
        rx=json.dumps({'trace':[{'action':'attendre','param':None}]*2}).encode()
        ry=json.dumps({'trace':[{'action':'dormir','param':None}]}).encode()
        with patch.object(P,'verify_original',side_effect=[x,y]):
            r=P.verify_pair(rx,context(a),ry,context(b))
        self.assertEqual(r['common_observed_ticks'],1)
        self.assertEqual(r['unshared_ticks'],{'normal_load':1,'double_load':0})
        self.assertEqual(r['first_shared_tick_difference'],{'post_water':1,'command':1})
        self.assertEqual(r['normal_load']['fraction_paid_offers'],None)
        self.assertEqual(r['double_load']['terminal'],'dead')
        self.assertEqual(r['scientific_verdict'],'NOT_ISSUED')


if __name__=='__main__':unittest.main()
