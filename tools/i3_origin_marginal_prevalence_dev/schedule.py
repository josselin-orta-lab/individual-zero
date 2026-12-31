"""Fresh balanced assignment of concealed local water prevalences, design only."""
from hashlib import sha256
DOMAIN='i3-native-personal-marginal-prevalence-dev-20261231/v1'
BLOCKS=('primary','technical-repeat')
ROOTS=('compact3x2','compact4x2')
ALTERNATIVES=('persistent-alternative','intermittent-alternative')
PATTERNS=('low-prevalence','balanced-prevalence','high-prevalence')
ARMS=('marginal-truth','marginal-control')
WET_COUNT=dict(zip(PATTERNS,(3,6,9)))
HORIZON=48;REPLICATES=2;WATER_DECAY=.8

def coordinate(label,role):
    return (1<<255)|int.from_bytes(sha256(f'{DOMAIN}/{role}/{label}'.encode()).digest(),'big')

def stock(seed,source,rep,pattern):
    if type(seed) is not int or seed<0 or source not in ('origin','alternative') or type(rep) is not int or not 0<=rep<REPLICATES or pattern not in PATTERNS:raise ValueError('fixed stock context')
    # Balanced initial bit across nominal replicates, independent of regime.
    seq=[int((rep+(source=='alternative'))%2==0)]
    wet_count=WET_COUNT[pattern] if source=='origin' else 6
    for start in range(1,HORIZON+1,12):
        ranked=sorted(range(12),key=lambda j:(sha256(f'{DOMAIN}/rank/{source}/{seed}/{start+j}'.encode()).digest(),j))
        wet=set(ranked[:wet_count]);seq.extend(int(j in wet) for j in range(12))
    return seq
