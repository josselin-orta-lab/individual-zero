"""Draft new ecology factor, no World/Mind/run_life construction or reservation."""
from i3.modules.genome import midpoint,mutate,digest as genome_digest
from i3.modules.world import WorldSpec,WaterSource,FoodPatch
from i3.runtime.provenance import world_snapshot,digest

from .schedule import DOMAIN,BLOCKS,ROOTS,ECOLOGIES,ARMS,HORIZON,REPLICATES,coordinate,balanced_stock

def design():
    rows=[];coords=set()
    for bi,block in enumerate(BLOCKS):
        for ri,root in enumerate(ROOTS):
            width=3+ri;spawn=(1,0);backup=(0,1)
            for ei,ecology in enumerate(ECOLOGIES):
                for rep in range(REPLICATES):
                    pair=f'{block}/{root}/{ecology}/r{rep}'
                    ws,gs,ls=(coordinate(pair,role) for role in ('world-seed','genome-seed','life-seed'))
                    c={ws,gs,ls}
                    if len(c)!=3 or coords&c:raise ValueError('coordinate conflict')
                    coords|=c
                    origin=balanced_stock(ws,'origin',rep)
                    alternative=([1]*(HORIZON+1) if ei==0 else balanced_stock(ws,'alternative',rep))
                    # Both backup conditions use identical finite one-unit
                    # stock, replenishment and gain; only scheduled stock differs.
                    changes=tuple((t,'water_stock',pos,seq[t]) for t in range(1,HORIZON+1)
                                  for pos,seq in ((spawn,origin),(backup,alternative)))
                    genome=mutate(midpoint(),gs,scale=.01)
                    world=world_snapshot(WorldSpec(DOMAIN+'/'+pair,width,2,spawn,(80.,65.,45.,95.,100.),
                                         water={spawn:WaterSource(25.,origin[0],1,0),backup:WaterSource(18.,alternative[0],1,0)},
                                         food={(width-1,1):FoodPatch('nutrient-a',4,4,0)},token_effects={'nutrient-a':(16.,0.)},changes=changes))
                    order=ARMS if (bi+ri+ei+rep)%2==0 else ARMS[::-1]
                    for arm in order:
                        label=pair+'/'+arm;index=coordinate(label,'arm-index')
                        if index in coords:raise ValueError('index conflict')
                        coords.add(index)
                        rows.append({'unit':label,'pair':pair,'arm':arm,'block':block,'root':root,'ecology':ecology,'replicate':rep,
                                     'index':index,'world_seed':ws,'genome_seed':gs,'life_seed':ls,'genome':genome,
                                     'genome_sha256':genome_digest(genome),'world':world,'world_sha256':digest(world),
                                     'policy':f'dev_personal_transition_{arm}_v1'})
    assert len(rows)==64 and len(coords)==160
    return {'schema':DOMAIN,'status':'DESIGN_ONLY_NO_SOURCE_CI_OR_RESERVATION','horizon':HORIZON,
            'maximum_lives':64,'maximum_motor_ticks':3072,'paired_seed_count':32,'distinct_numeric_coordinates':160,
            'qualification':'INTERNAL_DEV_NO_SCIENTIFIC_VERDICT','units':rows,
            'scientific_verdict':'NOT_ISSUED',
            'gate':'DRAFT: complete pairs, exact prefix through first paid content contrast; distinguish immediate selection divergence at matched pre-state from subsequent native trajectory divergence, absence and insufficient support. No performance effect gate, no retries.'}
