"""Static and negative fixture tests, no native life."""
import copy,json,sys,unittest
from pathlib import Path
from unittest.mock import patch
from tools.i3_origin_marginal_fresh_switch_agreement_dev.parallel_cold import registry_chain,tasks,cold_task,qualify
from tools import i3_internal_dev_ledger as L
Q=Path(__file__).resolve().parents[2]
D=Q
class Test(unittest.TestCase):
 def setUp(self):
  self.regs,self.reports=registry_chain(Q);self.roots={s['study']:'/never-read/'+s['study'] for s in __import__('tools.i3_origin_marginal_fresh_switch_agreement_dev.prior',fromlist=['PRIOR']).PRIOR}
 def test_chain_and_exact_tasks(self):
  a=tasks(Q,self.roots,self.regs);self.assertEqual(len(a),27);self.assertEqual(len(self.regs),17);self.assertEqual(len({t[4]['study'] for t in a}),27);self.assertEqual(a[-1][3],'early_lag_agreement_audit')
  n=[t for t in a if t[4]['study']=='history-nonperiodic-support'];self.assertEqual(len(n),1);self.assertTrue(n[0][5])
 def test_tampered_registry_refused(self):
  target=Q/'docs/research/studies/i3-internal-twenty-seven-cohort-ledger-20261231/REGISTRY.json';r=L.read
  def bad(p,*args,**kw):
   if Path(p)==target:return b'{}\n'
   return r(p,*args,**kw)
  with patch.object(L,'read',side_effect=bad):
   with self.assertRaises((ValueError,PermissionError)):registry_chain(Q)
 def test_missing_root_refused(self):
  roots=dict(self.roots);roots.pop(next(iter(roots)))
  with self.assertRaises((KeyError,ValueError)):tasks(Q,roots,self.regs)
 def test_native_import_rejected_before_root_reads(self):
  with patch.dict(sys.modules,{'i3.runtime.life':object()}):
   with self.assertRaises(ValueError):cold_task((str(Q),'/never-read','seven','audit_study',{},None))
 def test_duplicate_roots_fail_before_any_cold_worker(self):
  roots=dict(self.roots);ks=list(roots);roots[ks[0]]=roots[ks[1]]
  with self.assertRaises(ValueError):qualify(Q,roots,str(D/'previous-restored/stopped'),str(D/'arrival_stop_restored'),3)
 def test_tampered_source_pin_refused_before_original(self):
  spec=copy.deepcopy(self.regs['twenty-seven'][0]['additional_study']);spec['source_pins'][next(iter(spec['source_pins']))]='0'*64
  with self.assertRaises((ValueError,PermissionError)):cold_task((str(Q),'/never-read','twenty-seven','early_lag_agreement_audit',spec,None))
if __name__=='__main__':unittest.main()
