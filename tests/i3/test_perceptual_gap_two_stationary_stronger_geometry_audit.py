import unittest
from tools.i3_perceptual_gap_two_stationary_stronger_geometry_audit import *
def f(status,option=None,post=(1,0)):
    return {'option':option,'info':{'dev_personal_perceptual_feedback':{'storage':{'status':status}}}}
def fixture():
    trace=[f('NO_VISIBLE_OBSERVATION','goto-boire:0,0'),f('STAMP_STORED'),f('NO_VISIBLE_OBSERVATION')]
    water=[{'pre_pos':[2,0],'post_pos':[1,0]},{'pre_pos':[1,0],'post_pos':[2,0]},{'pre_pos':[2,0],'post_pos':[2,0]}]
    z={'issue_tick':1,'target_capture':2,'arrival_target':3,'source_paid_capture':0,'gap':2,'defined_forecast':True,'target_storage_status':'STAMP_STORED','disposition':'SETTLED_PERSONAL_PAID_CAPTURE','registration_status':'PERCEPTUAL_DEBT_STORED_MASKED'}
    # Source receipt must be an actual positive prior capture; shift all by one.
    trace=[f('STAMP_STORED')]+trace;water=[{'pre_pos':[1,0],'post_pos':[2,0]}]+water
    z.update(issue_tick=2,target_capture=3,arrival_target=4,source_paid_capture=1)
    return z,trace,water
class T(unittest.TestCase):
    def test_paid_nominal_only(self):
        z,tr,w=fixture();v=compare(z,tr,w,[0,0],'p');s=summarize([v]);self.assertEqual((s['nominal_paid'],s['arrival_paid_availability'],s['nominal_only_paid']),(1,0,1));self.assertTrue(v['first_action_closer'])
    def test_terminal_arrival(self):
        z,tr,w=fixture();v=compare(z,tr[:-1],w[:-1],[0,0],'p');self.assertEqual(v['arrival_observation_only']['storage'],'BEYOND_NATIVE_TERMINAL')
    def test_mismatch_refused(self):
        z,tr,w=fixture();w[2]['pre_pos']=[2,0]
        with self.assertRaises(ValueError):compare(z,tr,w,[0,0],'p')
    def test_not_shortest_refused(self):
        z,tr,w=fixture();w[1]['pre_pos']=[3,0]
        with self.assertRaises(ValueError):compare(z,tr,w,[0,0],'p')
if __name__=='__main__':unittest.main()
