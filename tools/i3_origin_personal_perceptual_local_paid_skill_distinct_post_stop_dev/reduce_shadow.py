"""Fixed prospective local skill shadow reduction, no native activation."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from tools.i3_local_skill_dev_fixture.shadow_skill_comparison import FAVORABLE
from tools.i3_local_skill_dev_fixture.settled_skill import need
BLOCKS=('primary','technical-repeat')
PROFILES=('stable-low-prevalence','balanced-prevalence','stable-high-prevalence','switch-low-high-prevalence','switch-high-low-prevalence')
LABELS=('external_bit','personal_bit')
INSUFFICIENT='INSUFFICIENT_PERSONALLY_SETTLED_DISTINCT_TARGETS_REFUSE'
NEGATIVE='NO_RECENT_LOCAL_SKILL_VS_CONSTANT_REFUSE'
GATES=(INSUFFICIENT,NEGATIVE,FAVORABLE)
def phase(t):return 1 if t<=12 else 2 if t<=30 else 3
def primary(r):
    s,t=r['source'],r['target'];return 13<=s<t<=48 and phase(s)==phase(t)
def fmt(x):return None if x is None else str(x)
def mean(xs):
    a=list(xs);return sum(a,F(0))/len(a) if a else None
def check_row(r):
    keys={'token','issue','target','pre_tick_witness','native_probability','shadow_probability','shadow_status','source','arrival_target','gap','support','personal_status','personal_bit','external_bit'}
    need(type(r) is dict and set(r)==keys,'selected row shape')
    i,t,s=r['issue'],r['target'],r['source']
    need(all(type(v) is int for v in (i,t,s,r['arrival_target'],r['gap'],r['support'])) and 1<=s<i<t<=i+8 and r['arrival_target']==t+1 and r['gap']==t-s and 2<=r['support']<=8 and r['token']==f'{i}:{t}','selected occurrence')
    g=r['pre_tick_witness'];need(g in GATES,'fixed gate roster')
    p,q=F(r['native_probability']),F(r['shadow_probability'])
    need(type(r['native_probability']) is str and type(r['shadow_probability']) is str and str(p)==r['native_probability'] and str(q)==r['shadow_probability'] and 0<=p<=1 and q==(p if g==FAVORABLE else F(1,2)) and r['shadow_status']==('NATIVE_P' if g==FAVORABLE else 'ANALYST_CONSTANT_ON_REFUSAL'),'exact fixed scoring rule')
    need(r['personal_bit'] is None or type(r['personal_bit']) is bool,'personal label type')
    need(r['external_bit'] is None or type(r['external_bit']) is bool,'external label type')
    need((r['personal_status']=='PERSONAL_PAID_TARGET_SETTLED')==(r['personal_bit'] is not None),'settlement not label')
    need(r['personal_status']=='PERSONAL_PAID_TARGET_SETTLED' or r['personal_status']=='TERMINAL_PENDING_NO_PERSONAL_SCORE' or r['personal_status'].startswith('SELECTED_TARGET_DUE_NO_PERSONAL_SCORE:'),'personal disposition')
    return p,q
def label_reduce(entries,label):
    groups=defaultdict(list);eligible=defaultdict(list);gates=Counter();n=0
    for pair,r in entries:
        p,q=check_row(r);b=r[label]
        if b is None:continue
        n+=1;y=int(b);loss=((p-y)**2,(q-y)**2,F(1,4));groups[pair].append(loss);g=r['pre_tick_witness'];gates[g]+=1
        if g!=INSUFFICIENT:eligible[pair].append(loss)
    def scores(g):
        return {k:fmt(mean(mean(x[i] for x in v) for v in g.values())) for i,k in enumerate(('native','shadow','constant'))}
    en=sum(len(v) for v in eligible.values())
    return {'labels':n,'pairs':len(groups),'eligible_labels':en,'eligible_pairs':len(eligible),'gates':{g:gates[g] for g in GATES},'full_equal_pair_mse':scores(groups),'eligible_equal_pair_mse_diagnostic_only':scores(eligible),'coverage':n>=8 and len(groups)>=4 and en>=8 and len(eligible)>=4}
def reduce(pairs,expected_per_cell=32):
    need(type(expected_per_cell) is int and expected_per_cell>=1 and type(pairs) is list and len(pairs)==10*expected_per_cell,'expected pair roster')
    cells=defaultdict(list);counts=Counter();seen=set();all_selected=0;duplicates=0
    for p in pairs:
        need(type(p) is dict and set(p)=={'pair','block','profile','registered','duplicates','selected'} and type(p['pair']) is str and p['pair'] not in seen and p['block'] in BLOCKS and p['profile'] in PROFILES and type(p['selected']) is list,'pair shape')
        need(type(p['registered']) is int and type(p['duplicates']) is int and p['duplicates']>=0 and p['registered']==p['duplicates']+len(p['selected']),'registration conservation')
        seen.add(p['pair']);last=0;targets=set()
        c=(p['block'],p['profile']);counts[c]+=1;duplicates+=p['duplicates']
        for r in p['selected']:
            check_row(r);need(r['issue']>last and r['target'] not in targets,'earliest selected distinct target roster')
            last=r['issue'];targets.add(r['target']);all_selected+=1
            if primary(r):cells[c].append((p['pair'],r))
    out=[]
    for b in BLOCKS:
        for profile in PROFILES:
            need(counts[b,profile]==expected_per_cell,'exact cell allocation')
            rr=cells[b,profile];stable=profile in ('stable-low-prevalence','stable-high-prevalence')
            for label in LABELS:
                d=label_reduce(rr,label);pass_=False;improvement=False
                if d['coverage']:
                    v={k:F(x) for k,x in d['full_equal_pair_mse'].items()}
                    pass_=v['shadow']<=v['native'] and (v['shadow']<v['constant'] if stable else v['shadow']<=v['constant'])
                    improvement=v['shadow']<v['native'] and profile.startswith('switch')
                out.append({'block':b,'profile':profile,'label':label,'assigned_pairs':expected_per_cell,'primary_selected':len(rr),**d,'passes_fixed_comparison':pass_,'strict_switch_improvement':improvement})
    checks=[]
    for b in BLOCKS:
        for l in LABELS:
            z=[x for x in out if x['block']==b and x['label']==l]
            checks.append({'block':b,'label':l,'has_favorable_and_negative':sum(x['gates'][FAVORABLE] for x in z)>0 and sum(x['gates'][NEGATIVE] for x in z)>0,'has_strict_switch_improvement':any(x['strict_switch_improvement'] for x in z)})
    covered=sum(x['coverage'] for x in out);passed=sum(x['passes_fixed_comparison'] for x in out)
    eligible=covered==passed==20 and all(x['has_favorable_and_negative'] and x['has_strict_switch_improvement'] for x in checks)
    return {'scope':'PROSPECTIVE_LOCAL_SKILL_SHADOW_FILTER_FIXTURE_NO_NATIVE_POLICY_OR_SCIENTIFIC_VERDICT','scientific_verdict':'NOT_ISSUED','activation':'NOT_AUTHORIZED','status':'DETACHED_FILTER_PASS_CONSIDER_FUTURE_COSTED_PROTOCOL_NOT_ACTIVATION' if eligible else 'DETACHED_FILTER_NO_POSITIVE_ELIGIBILITY_NO_ACTIVATION','registered':all_selected+duplicates,'selected':all_selected,'duplicates_ignored':duplicates,'covered_comparisons':covered,'passed_comparisons':passed,'required_comparisons':20,'block_label_checks':checks,'cells':out}
