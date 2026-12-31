"""Draft masked observer/control cohorts: prediction label coverage, not effect."""
from i3.modules.genome import midpoint,mutate,digest as genome_digest
from i3.modules.world import WorldSpec,WaterSource,FoodPatch
from i3.runtime.provenance import world_snapshot,digest
from .schedule import DOMAIN,BLOCKS,ROOTS,ECOLOGIES,ARMS,HORIZON,REPLICATES,coordinate,balanced_stock

POLICIES={'truth':'dev_personal_transition_truth_masked_v1','control':'dev_personal_transition_masked_v1'}
GATE={'complete_pairs':32,'paired_native_parity':'EXACT_ALL_SETTLED_NATIVE_TRACE_AND_STATE_WITNESSES',
      'truth_coverage':'COMPLETE_CHAIN_EVERY_TRUTH_ARM_ZERO_SUPPORTED_MISSING_LABELS',
      'supported_labeled_opportunity':'AT_LEAST_ONE_IN_EACH_GEOMETRY_AVAILABILITY_CELL_IN_BOTH_BLOCKS',
      'prediction_errors':'DESCRIPTIVE_SAME_LABELED_ROWS_ONLY','performance':'NOT_TESTED','retry':False}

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
                    coords|=c;origin=balanced_stock(ws,'origin',rep)
                    alternative=[1]*(HORIZON+1) if ei==0 else balanced_stock(ws,'alternative',rep)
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
                                     'genome_sha256':genome_digest(genome),'world':world,'world_sha256':digest(world),'policy':POLICIES[arm]})
    assert len(rows)==64 and len(coords)==160
    return {'schema':DOMAIN,'status':'DESIGN_ONLY_NO_SOURCE_CI_OR_RESERVATION','horizon':HORIZON,
            'maximum_lives':64,'maximum_motor_ticks':3072,'paired_seed_count':32,'distinct_numeric_coordinates':160,
            'qualification':'INTERNAL_DEV_NO_SCIENTIFIC_VERDICT','units':rows,'gate':GATE,'scientific_verdict':'NOT_ISSUED'}
