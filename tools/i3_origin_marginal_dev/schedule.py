"""Fresh design-only namespaces; no allocation or engine imports."""
from hashlib import sha256
DOMAIN='i3-native-personal-marginal-masked-dev-20261231/v1'
BLOCKS=('primary','technical-repeat')
ROOTS=('compact3x2','compact4x2')
ALTERNATIVES=('persistent-alternative','intermittent-alternative')
PATTERNS=('scattered-stock','clustered-stock')
ARMS=('marginal-truth','marginal-control')
HORIZON=48
REPLICATES=2
WATER_DECAY=.8
def coordinate(label,role):
    return (1<<255)|int.from_bytes(sha256(f'{DOMAIN}/{role}/{label}'.encode()).digest(),'big')
def stock(seed,source,rep,pattern):
    if type(seed) is not int or seed<0 or source not in ('origin','alternative') or type(rep) is not int or not 0<=rep<REPLICATES or pattern not in PATTERNS:raise ValueError('fixed stock context')
    seq=[int((rep+(source=='alternative'))%2==0)]
    for start in range(1,HORIZON+1,12):
        ranked=sorted(range(12),key=lambda j:(sha256(f'{DOMAIN}/rank/{source}/{seed}/{start+j}'.encode()).digest(),j))
        scattered=set(ranked[:6])
        if pattern=='scattered-stock' or source=='alternative':wet=scattered
        else:
            phase=next(q for q in ranked if ((11-q)%12<6)==(11 in scattered))
            wet={(phase+j)%12 for j in range(6)}
        seq.extend(int(j in wet) for j in range(12))
    return seq
