"""DEV allocation design draft, not a plan publication or launch authority."""
from hashlib import sha256
from i3.modules.genome import midpoint,mutate,digest as genome_digest
from i3.modules.world import WorldSpec,WaterSource,FoodPatch
from i3.runtime.provenance import world_snapshot,digest

DOMAIN='i3-native-personal-transition-visible-masked-dev-20261231/v1'
BLOCKS=('primary','technical-repeat');ROOTS=('compact3x2','compact4x2');ARMS=('visible','masked');HORIZON=48
def coordinate(label,domain):return (1<<255)|int.from_bytes(sha256(f'{DOMAIN}/{domain}/{label}'.encode()).digest(),'big')
def schedule(seed,rep):
    if type(seed) is not int or type(rep) is not int or rep not in range(4):raise ValueError('schedule stratum')
    seq=[int(rep%2==0)]
    for start in range(1,HORIZON+1,12):
        ranked=sorted(range(start,start+12),key=lambda t:(sha256(f'{DOMAIN}/stock/{seed}/{t}'.encode()).digest(),t));wet=set(ranked[:6]);seq.extend(int(t in wet) for t in range(start,start+12))
    return seq
def design():
    rows=[];coordinates=set()
    for bi,block in enumerate(BLOCKS):
        for ri,root in enumerate(ROOTS):
            width=3+ri;spawn=(1,0)
            for rep in range(4):
                pair=f'{block}/{root}/r{rep}'
                ws,gs,ls=(coordinate(pair,k) for k in ('world-seed','genome-seed','life-seed'))
                if len({ws,gs,ls})!=3 or coordinates&{ws,gs,ls}:raise ValueError('coordinate overlap')
                coordinates.update((ws,gs,ls));seq=schedule(ws,rep)
                # A small predeclared genome perturbation, same exact genome
                # inside each pair, genuinely consumes the fresh genome seed.
                genome=mutate(midpoint(),gs,scale=.01)
                world=world_snapshot(WorldSpec(DOMAIN+'/'+pair,width,2,spawn,(80.,65.,45.,95.,100.),water={spawn:WaterSource(25.,seq[0],1,0),(0,1):WaterSource(18.)},food={(width-1,1):FoodPatch('nutrient-a',4,4,0)},token_effects={'nutrient-a':(16.,0.)},changes=tuple((t,'water_stock',spawn,seq[t]) for t in range(1,HORIZON+1))))
                order=ARMS if (bi+ri+rep)%2==0 else ARMS[::-1]
                for arm in order:
                    label=pair+'/'+arm;index=coordinate(label,'arm-index')
                    if index in coordinates:raise ValueError('coordinate overlap')
                    coordinates.add(index);rows.append({'unit':label,'pair':pair,'arm':arm,'block':block,'root':root,'replicate':rep,'index':index,'world_seed':ws,'genome_seed':gs,'life_seed':ls,'genome':genome,'genome_sha256':genome_digest(genome),'world':world,'world_sha256':digest(world),'policy':f'dev_personal_transition_{arm}_v1'})
    assert len(rows)==32 and len(coordinates)==80
    return {'schema':DOMAIN,'status':'DESIGN_ONLY_NO_SOURCE_CI_OR_RESERVATION','horizon':HORIZON,'paired_seed_count':16,'maximum_lives':32,'maximum_motor_ticks':32*HORIZON,'distinct_numeric_coordinates':80,'units':rows,'qualification':'INTERNAL_DEV_NO_SCIENTIFIC_VERDICT','gate':'All pairs complete and no unexplained precontrast divergence; at least one first paid content contrast in the same root in both blocks. Insufficient coverage retained, no retry.','source_binding':'REQUIRED_AFTER_EXACT_RUNTIME_SOURCE_MERGE_AND_CI'}
