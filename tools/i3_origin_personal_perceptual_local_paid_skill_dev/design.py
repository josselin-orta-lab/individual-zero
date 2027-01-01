"""Prospective matched lag-agreement origin schedules and fixed last paid stamp diagnostic, no launch."""
from i3.modules.genome import midpoint,mutate,digest as genome_digest
from i3.modules.world import WorldSpec,WaterSource,FoodPatch
from i3.modules.body import BodyLaws
from i3.runtime.provenance import world_snapshot,digest
from .schedule import DOMAIN,BLOCKS,ROOTS,ALTERNATIVES,PATTERNS,ARMS,HORIZON,REPLICATES,WATER_DECAY,coordinate,stock
POLICIES={'perceptual-feedback-truth':'dev_personal_perceptual_feedback_truth_masked_v1','perceptual-feedback-control':'dev_personal_perceptual_feedback_masked_v1'}
GATE={'complete_pairs':320,'matched_inputs':'EXACT_WORLD_GENOME_LIFE_SOURCE_ONLY_OBSERVER_POLICY_DIFFERS',
      'parity':'ALL_NATIVE_DECISION_FUNDING_BODY_PERCEPTUAL_FEEDBACK_STATE_GEOMETRY_AND_REPLAYED_WATER_MATCH',
      'arrival_scope':'PAID_LOCAL_PULSE_HISTORY_FUNDED_SHORTEST_ROUTE_NOMINAL_NEIGHBOR_ACCESS_LABEL_NOT_ACTUAL_ARRIVAL',
      'support_coverage':'REPORT_EVERY_STRATUM_AND_UNDEFINED_DENOMINATOR_SEPARATE_FROM_PARITY',
      'primary_descriptive':'EXTERNAL_ELIGIBLE_ACTUAL_AND_CONDITIONAL_PAID_PERSONAL_FEEDBACK_AFTER_CAPTURE12_SAME_BLOCK_GAP2_DESCRIPTIVE_AND_SEPARATE_LOCAL_PAID_SKILL_SHADOW_SEPARATE_SENSOR_DISAGREEMENT_AND_BLOCK_PROFILE_NO_POOLING_GATE','engineering_feedback_coverage':'MINIMUM_8_SETTLED_FORECASTS_4_PAIRS_PER_CELL_DESCRIPTIVE_NO_ADAPTIVE_GATE', 'performance':'NO_NATIVE_POLICY_GAIN_TEST_DETACHED_LOCAL_PAID_SKILL_SHADOW_ONLY','independent_full_state_replay':'NOT_ESTABLISHED','retry':False}
def design():
    rows=[];coords=set()
    for bi,block in enumerate(BLOCKS):
        for ri,root in enumerate(ROOTS):
            width=3+ri;spawn=(1,0);backup=(0,1)
            for ei,alternative in enumerate(ALTERNATIVES):
                for pi,pattern in enumerate(PATTERNS):
                    for rep in range(REPLICATES):
                        pair=f'{block}/{root}/{alternative}/{pattern}/r{rep}'
                        ws,gs,ls=(coordinate(pair,role) for role in ('world-seed','genome-seed','life-seed'))
                        c={ws,gs,ls}
                        if len(c)!=3 or coords&c:raise ValueError('coordinate conflict')
                        coords|=c;origin=stock(block,root,alternative,rep,pattern,'origin')
                        alt=stock(block,root,alternative,rep,pattern,'alternative')
                        changes=tuple((t,'water_stock',pos,seq[t]) for t in range(1,HORIZON+1)
                                      for pos,seq in ((spawn,origin),(backup,alt)))
                        genome=mutate(midpoint(),gs,scale=.01)
                        world=world_snapshot(WorldSpec(DOMAIN+'/'+pair,width,2,spawn,(80.,65.,45.,95.,100.),
                                             water={spawn:WaterSource(25.,origin[0],1,0),backup:WaterSource(18.,alt[0],1,0)},
                                             food={(width-1,1):FoodPatch('nutrient-a',4,4,0)},token_effects={'nutrient-a':(16.,0.)},changes=changes,laws=BodyLaws(water_decay=WATER_DECAY)))
                        order=ARMS if (bi+ri+ei+pi+rep)%2==0 else ARMS[::-1]
                        for arm in order:
                            label=pair+'/'+arm;index=coordinate(label,'arm-index')
                            if index in coords:raise ValueError('index conflict')
                            coords.add(index)
                            rows.append({'unit':label,'pair':pair,'arm':arm,'block':block,'root':root,'alternative':alternative,'stock_pattern':pattern,'replicate':rep,
                                         'index':index,'world_seed':ws,'genome_seed':gs,'life_seed':ls,'genome':genome,'genome_sha256':genome_digest(genome),
                                         'world':world,'world_sha256':digest(world),'policy':POLICIES[arm]})
    assert len(rows)==640 and len(coords)==1600
    return {'schema':DOMAIN,'status':'DESIGN_ONLY_NO_SOURCE_CI_OR_RESERVATION','horizon':HORIZON,
            'maximum_lives':640,'maximum_motor_ticks':30720,'paired_seed_count':320,'distinct_numeric_coordinates':1600,
            'qualification':'INTERNAL_DEV_NO_SCIENTIFIC_VERDICT','units':rows,'gate':GATE,'scientific_verdict':'NOT_ISSUED'}
