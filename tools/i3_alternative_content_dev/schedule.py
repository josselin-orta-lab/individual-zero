"""Fixed prospective coordinates and schedules; stdlib only."""
from hashlib import sha256
DOMAIN='i3-native-personal-transition-alternative-availability-dev-20261231/v1'
BLOCKS=('primary','technical-repeat')
ROOTS=('compact3x2','compact4x2')
ECOLOGIES=('persistent-alternative','intermittent-alternative')
ARMS=('visible','masked')
HORIZON=48
REPLICATES=4


def coordinate(label,role):
    return (1<<255)|int.from_bytes(sha256(f'{DOMAIN}/{role}/{label}'.encode()).digest(),'big')


def balanced_stock(seed,source,rep):
    if type(seed) is not int or rep not in range(REPLICATES) or source not in ('origin','alternative'):
        raise ValueError('invalid fixed stock schedule context')
    # Counterbalance initial stock separately; domain-separated ranking is
    # prospective, not a claim of statistical independence.
    seq=[int((rep+(source=='alternative'))%2==0)]
    for start in range(1,HORIZON+1,12):
        ranked=sorted(range(start,start+12),key=lambda t:(sha256(f'{DOMAIN}/stock/{source}/{seed}/{t}'.encode()).digest(),t))
        wet=set(ranked[:6])
        seq.extend(int(t in wet) for t in range(start,start+12))
    return seq
