"""Fresh restored, exact-bound prospective local skill shadow readout only.

No native run. Reverify each selected truth original against the exact
sealed native receipt and complete cohort cold pair before chronological
detached replay. External label rows join only after shadow probabilities
are fixed. Requires an independently verified fresh complete cold report,
not an assertion that the provenance or scientific authority is independent.
"""
import gzip,json,sys
from pathlib import Path
from tools import i3_internal_dev_ledger as L
from .contract import SOURCE_LOCK,DOMAIN,UNIT_COUNT,PAIR_COUNT,expected_for,review_for,exact,need,h,digest
from .verify import check_root,record,read
from .native_cold import verify_original,BASE
from .paired_shadow import replay,attach_external
from .reduce_shadow import reduce

def load(path,pin):
    raw=L.read(path);need(h(raw)==pin,'fixed input digest');return L.strict(raw)

def native_heads(out):
    n=out['manifest_id'];heads=[]
    for r in out['trace']:
        rec={k:r[k] for k in BASE}
        n=digest({'previous':n,'record':rec,'work':r['cognitive_work'],'accounting':r['cognitive_accounting'],'funding_phases':r['funding_phases']})
        heads.append(n)
    terminal=digest({'previous':n,'terminal':out['terminal'],'accounting':out['cognitive_accounting']})
    need(terminal==out['evidence_head'],'native terminal identity')
    return heads

def audit(root,ps,cs,is_):
    root=Path(root);need(root.is_absolute() and root.resolve()==root and root.is_dir(),'exact read-only restored root')
    plan,cold,inventory=load(root/'PLAN.json',ps),load(root/'COLD_REPORT.json',cs),load(root/'CUSTODY_INVENTORY.json',is_)
    need(plan['schema']==DOMAIN and plan['source_lock']==SOURCE_LOCK and cold['schema']=='i3-origin-perceptual-local-paid-skill-distinct-post-stop-cohort-cold/v1' and cold['complete_pairs']==PAIR_COUNT and cold['assigned']==cold['sealed']==UNIT_COUNT and cold['scientific_verdict']=='NOT_ISSUED' and cold['external_independence']=='NOT_ESTABLISHED' and not cold['partial_originals'],'complete prospective cohort only')
    need(inventory['schema']=='i3-origin-perceptual-local-paid-skill-distinct-post-stop-originals-inventory/v1' and inventory['scientific_verdict']=='NOT_ISSUED','inventory scope')
    p,pr,br,dr,commit=check_root(root,cold['external_binding']);need(exact(p,plan) and h(pr)==ps,'exact plan/root')
    files={f['path']:f for f in inventory['files']};rec={v['unit']:v for v in cold['receipts']};pairs={v['pair']:v for v in cold['pairs']}
    need(len(pairs)==PAIR_COUNT and len(rec)==UNIT_COUNT and len(files)==len(inventory['files']),'unique cold roster')
    selected=[];names=set()
    for i,u in enumerate(plan['units']):
        if u['arm']!='perceptual-feedback-truth':continue
        rel=f'unit-{i:02}/ORIGINAL.json.gz';f=files[rel];q=rec[u['unit']];name=u['pair'];pair=pairs[name];base=root/f'unit-{i:02}'
        need(name not in names and pair['status']=='DEV_MATCHED_PERCEPTUAL_FEEDBACK_OBSERVER_PARITY_WITNESSED' and 'custody' not in pair,'complete sealed pair')
        names.add(name)
        gz=L.read(root/rel);need(len(gz)==f['bytes']==q['gzip_bytes'] and h(gz)==f['sha256']==q['gzip_sha256'] and L.blob(gz)==f['git_blob_sha1'],'gzip custody identity')
        with gzip.open(root/rel,'rb') as z:raw=z.read(plan['max_original_bytes_per_unit']+1)
        need(len(raw)<=plan['max_original_bytes_per_unit'] and len(raw)==q['raw_bytes'] and h(raw)==q['raw_sha256'] and L.read(root/rel)==gz,'raw original identity')
        review=review_for(plan,u,commit,pr,br,dr);key=digest([review['allocation_sha256'],review['arm_index']])
        claim,_=record(base/key/'CLAIM.json');entry,_=record(base/key/'ENTERED.json')
        expected=expected_for(plan,u,review,claim,entry,h(raw));r=verify_original(raw,expected)
        r.update(gzip_sha256=h(gz),raw_bytes=len(raw),gzip_bytes=len(gz))
        seal,_=record(base/'RECEIPT.json');need(exact(r,seal) and exact(r|{'unit':u['unit'],'block':u['block'],'root':u['root'],'alternative':u['alternative'],'stock_pattern':u['stock_pattern']},q),'native receipt exact')
        need(exact(r['personal_feedback_diagnostic'],pair['personal_feedback_diagnostic']) and exact(r['external_diagnostic'],pair['external_diagnostic']),'truth arm pair identity')
        x=L.strict(raw);side=x['private_perceptual_feedback_settlement']
        private=replay(side,side['context'],x['trace'],native_heads(x),x['evidence_head'],x['terminal'],x['steps_lived'])
        shadow=attach_external(private,pair['external_diagnostic']['rows'],plan['horizon'])
        # Verify exact selected target settlement against the already
        # qualified personal native occurrence, separately from external.
        personal={z['issue_tick']:z for z in pair['personal_feedback_diagnostic']['rows']}
        need(len(personal)==len(pair['personal_feedback_diagnostic']['rows']),'unique personal label issue')
        for z in shadow:
            v=personal[z['issue']]
            need(v['target_capture']==z['target'] and v['source_paid_capture']==z['source'] and v['registration_status']=='PERCEPTUAL_DEBT_STORED_MASKED','personal registered occurrence')
            need((v['disposition']=='SETTLED_PERSONAL_PAID_CAPTURE')==(z['personal_bit'] is not None) and (z['personal_bit'] is None or v['paid_bit'] is z['personal_bit']),'personal paid label identity')
        selected.append({'pair':name,'block':u['block'],'profile':u['stock_pattern'],'registered':private['registered'],'duplicates':private['duplicates'],'selected':shadow})
    need(len(names)==PAIR_COUNT,'complete shadow pair roster')
    reduced=reduce(selected)
    return {'schema':'i3-dev-local-paid-skill-distinct-post-stop-shadow-readout/v1','scope':'ACTUAL_RESTORED_NATIVE_RECEIPTS_DETACHED_PRE_TICK_SKILL_NO_EXTRA_COST_OR_POLICY_GAIN','scientific_verdict':'NOT_ISSUED','external_independence':'NOT_ESTABLISHED','activation':'NOT_AUTHORIZED','plan_sha256':ps,'cold_sha256':cs,'inventory_sha256':is_,'comparison':reduced,'pairs':selected}
if __name__=='__main__':
    root,ps,cs,is_,out=sys.argv[1:];v=audit(root,ps,cs,is_);raw=L.canon(v)
    with Path(out).open('xb') as f:f.write(raw)
    print(h(raw),v['comparison']['status'])
