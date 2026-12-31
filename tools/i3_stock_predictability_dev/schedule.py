"""Design only: pre-exposure stock predictability challenge, no motor or runtime."""
from hashlib import sha256
DOMAIN='i3-native-personal-stock-predictability-dev-20261231/v1'
BLOCKS=('primary','technical-repeat')
ROOTS=('compact3x2','compact4x2')
ECOLOGIES=('persistent-alternative','intermittent-alternative')
ARMS=('scattered-stock','clustered-stock')
HORIZON=48
REPLICATES=4
WATER_DECAY=0.8
def coordinate(label,role):
    return (1<<255)|int.from_bytes(sha256(f'{DOMAIN}/{role}/{label}'.encode()).digest(),'big')
def key(seed,source,t):
    return sha256(f'{DOMAIN}/rank/{source}/{seed}/{t}'.encode()).digest()
def stock(seed,source,rep,arm):
    if type(seed) is not int or seed<0 or type(rep) is not int or not 0<=rep<REPLICATES or source not in ('origin','alternative') or arm not in ARMS:
        raise ValueError('invalid fixed stock schedule context')
    # Matched initial bit, matched marginal counts in every 12-command
    # block. The independent ranks are shared between the two treatments.
    seq=[int((rep+(source=='alternative'))%2==0)]
    for start in range(1,HORIZON+1,12):
        ranked=sorted(range(12),key=lambda j:(key(seed,source,start+j),j))
        if arm=='scattered-stock' or source=='alternative':
            wet=set(ranked[:6])
        else:
            phase=ranked[0]
            wet={(phase+j)%12 for j in range(6)}
        seq.extend(int(j in wet) for j in range(12))
    return seq
def agreement(seq):
    return sum(a==b for a,b in zip(seq,seq[1:]))
