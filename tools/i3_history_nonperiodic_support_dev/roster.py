"""Exact matched internal engineering pair namespace; not ordinary unique seed roster."""
from collections import Counter

def need(ok,msg):
    if not ok:raise ValueError(msg)
ARMS=('control','profiled')
from .schedule import BLOCKS,ROOTS,FAMILIES,PHASES,sequence,HORIZON,DOMAIN
PAIR_COUNT=16
UNIT_COUNT=32
COORD_COUNT=48

def numeric(x):return type(x) is int and x>0 and x.bit_length()==256

def assigned(units):return [{k:r[k] for k in ('unit','index','seed','pair','arm')} for r in units]

def check_roster(rows):
    need(type(rows) is list and len(rows)==UNIT_COUNT,'paired allocation size differs');indexes=set();seeds=set();units=set();pairs=set();expected=[]
    for block in BLOCKS:
        for root in ROOTS:
            for rep in range(4):
                pair=f'{block}/{root}/r{rep}'
                # Counterbalance arm order in each block/root; both consumed once.
                order=ARMS if (rep+BLOCKS.index(block)+ROOTS.index(root))%2==0 else ARMS[::-1]
                expected.extend((pair,arm) for arm in order)
    for i in range(0,len(rows),2):
        a,b=rows[i:i+2];need(all(type(r) is dict and set(r)=={'unit','index','seed','pair','arm'} and type(r['unit']) is str and numeric(r['index']) and numeric(r['seed']) for r in (a,b)),'paired row shape')
        need([(a['pair'],a['arm']),(b['pair'],b['arm'])]==expected[i:i+2] and a['pair']==b['pair'] and a['pair'] not in pairs and {a['arm'],b['arm']}==set(ARMS),'paired order/arms differ')
        need(a['seed']==b['seed'] and a['seed'] not in seeds and a['index']!=b['index'],'paired seed relation differs')
        pairs.add(a['pair']);seeds.add(a['seed'])
        for r in (a,b):
            need(r['unit']==r['pair']+'/'+r['arm'] and r['unit'] not in units and r['index'] not in indexes,'duplicate paired unit/index');units.add(r['unit']);indexes.add(r['index'])
    need(len(pairs)==PAIR_COUNT and len(seeds)==PAIR_COUNT and len(indexes)==UNIT_COUNT and not indexes&seeds,'paired coordinate overlap');return indexes|seeds

def check_plan_pairs(plan):
    need(type(plan['horizon']) is int and 1<=plan['horizon']<=HORIZON,'invalid schedule horizon');units=plan['units'];coords=check_roster(assigned(units));need(len(coords)==COORD_COUNT,'paired distinct coordinates')
    for i in range(0,len(units),2):
        a,b=units[i:i+2]
        for k in ('pair','block','root','replicate','condition','phase','family','seed','origin_world','origin_personal','world','world_sha256'):
            need(a[k]==b[k],'pair input differs: '+k)
        for r in (a,b):
            need(type(r['observer_enabled']) is bool and r['observer_enabled']==(r['arm']=='profiled'),'pair observer role differs')
            need(r['pair']==f"{r['block']}/{r['root']}/r{r['replicate']}" and r['block'] in BLOCKS and r['root'] in ROOTS and type(r['replicate']) is int and 0<=r['replicate']<4,'pair stratum identity differs')
            need(r['phase']==PHASES[r['replicate']%2] and r['family']==FAMILIES[r['replicate']//2] and r['condition']=='/'.join((r['block'],r['root'],r['family'],r['phase'])),'balanced schedule phase assignment differs')
            seq=sequence(r['block'],r['root'],r['family'],r['phase']);origin=r['origin_world'];w=r['world'];
            if plan['schema']==DOMAIN:need(plan['horizon']==HORIZON and w['width']==(3 if r['root']=='compact3x2' else 4) and w['height']==2 and origin==w['spawn']==[1,0] and r['origin_personal']==[0,0],'prospective geometry differs')
            need(w['changes']==[[t,'water_stock',origin,seq[t]] for t in range(1,plan['horizon']+1)] and [v['stock'] for p,v in w['water'] if p==origin]==[seq[0]],'fixed exogenous schedule differs')
    return coords
