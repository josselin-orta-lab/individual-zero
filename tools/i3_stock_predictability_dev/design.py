"""Pre-exposure design only; no source CI, allocation, or native execution."""
from i3.modules.genome import midpoint,mutate,digest as genome_digest
from i3.modules.world import WorldSpec,WaterSource,FoodPatch
from i3.modules.body import BodyLaws
from i3.runtime.provenance import world_snapshot,digest
from .schedule import DOMAIN,BLOCKS,ROOTS,ECOLOGIES,ARMS,HORIZON,REPLICATES,WATER_DECAY,coordinate,stock,agreement
POLICY='dev_personal_transition_truth_masked_v1'
GATE={'complete_pairs':32,'paired_inputs':'ONLY_ORIGIN_STOCK_TIMELINE_DIFFERS_MATCHED_6_OF_12_AND_BLOCK_END_BITS',
      'stock_manipulation':'REPORT_ACTUAL_ASSIGNED_LAG1_AGREEMENT_PER_PAIR_NO_RESAMPLING',
      'water_replay':'EXACT_ALL_SETTLED_TICKS_STOCK_HYDRATION_POSITION_AND_URGENCY',
      'truth_coverage':'COMPLETE_ORIGIN_BIT_WITNESS_EVERY_ARM',
      'estimator_comparison':'FIXED_BASELINE_RAW_EMPIRICAL_AND_WEIGHT2_SHRINK_ON_SAME_PAID_SUPPORTED_LABELS',
      'denominator':'REPORT_EVERY_UNIT_AND_CELL_INCLUDING_ZERO_COVERAGE',
      'timing':'CURRENT_ORIGIN_BIT_NOT_FUTURE_ARRIVAL_OR_CAUSAL_DECISION_GAIN',
      'performance':'NOT_TESTED','causal_mediation':'NOT_IDENTIFIED','retry':False}
def design():
    rows=[];coords=set();contrasts=[]
    for bi,block in enumerate(BLOCKS):
        for ri,root in enumerate(ROOTS):
            width=3+ri;spawn=(1,0);backup=(0,1)
            for ei,ecology in enumerate(ECOLOGIES):
                for rep in range(REPLICATES):
                    pair=f'{block}/{root}/{ecology}/r{rep}'
                    ws,gs,ls=(coordinate(pair,role) for role in ('world-seed','genome-seed','life-seed'))
                    c={ws,gs,ls}
                    if len(c)!=3 or coords&c:raise ValueError('coordinate conflict')
                    coords|=c;genome=mutate(midpoint(),gs,scale=.01)
                    origins={a:stock(ws,'origin',rep,a) for a in ARMS}
                    alternative=[1]*(HORIZON+1) if ei==0 else stock(ws,'alternative',rep,ARMS[0])
                    contrasts.append({'pair':pair,'assigned_predecision_lag1_agreement':{a:agreement(v[:HORIZON]) for a,v in origins.items()},'same_scheduled_wet_count':sum(origins[ARMS[0]])==sum(origins[ARMS[1]]),'same_predecision_block_wet_counts':all(sum(origins[ARMS[0]][i:i+12])==sum(origins[ARMS[1]][i:i+12]) for i in range(0,HORIZON,12))})
                    order=ARMS if (bi+ri+ei+rep)%2==0 else ARMS[::-1]
                    for arm in order:
                        origin=origins[arm]
                        changes=tuple((t,'water_stock',pos,seq[t]) for t in range(1,HORIZON+1)
                                      for pos,seq in ((spawn,origin),(backup,alternative)))
                        world=world_snapshot(WorldSpec(DOMAIN+'/'+pair,width,2,spawn,(80.,65.,45.,95.,100.),
                                             water={spawn:WaterSource(25.,origin[0],1,0),backup:WaterSource(18.,alternative[0],1,0)},
                                             food={(width-1,1):FoodPatch('nutrient-a',4,4,0)},token_effects={'nutrient-a':(16.,0.)},changes=changes,laws=BodyLaws(water_decay=WATER_DECAY)))
                        label=pair+'/'+arm;index=coordinate(label,'arm-index')
                        if index in coords:raise ValueError('index conflict')
                        coords.add(index)
                        rows.append({'unit':label,'pair':pair,'arm':arm,'block':block,'root':root,'ecology':ecology,'replicate':rep,
                                     'index':index,'world_seed':ws,'genome_seed':gs,'life_seed':ls,'genome':genome,
                                     'genome_sha256':genome_digest(genome),'world':world,'world_sha256':digest(world),'policy':POLICY})
    assert len(rows)==64 and len(coords)==160
    return {'schema':DOMAIN,'status':'DESIGN_ONLY_NO_SOURCE_CI_OR_RESERVATION','horizon':HORIZON,
            'maximum_lives':64,'maximum_motor_ticks':3072,'paired_seed_count':32,'distinct_numeric_coordinates':160,
            'qualification':'INTERNAL_DEV_NO_SCIENTIFIC_VERDICT','units':rows,'assigned_stock_contrasts':contrasts,'gate':GATE,'scientific_verdict':'NOT_ISSUED'}
