"""Design-only concealed origin regime switch and fresh coordinate namespace."""
from hashlib import sha256
DOMAIN='i3-native-personal-marginal-early-regime-switch-dev-20261231/v1'
BLOCKS=('primary','technical-repeat')
ROOTS=('compact3x2','compact4x2')
ALTERNATIVES=('persistent-alternative','intermittent-alternative')
PATTERNS=('steady-low','steady-high','low-to-high-early','high-to-low-early')
ARMS=('marginal-truth','marginal-control')
ORIGIN_WET_COUNTS={'steady-low':(3,3,3,3),'steady-high':(9,9,9,9),'low-to-high-early':(3,9,9,9),'high-to-low-early':(9,3,3,3)}
HORIZON=48;REPLICATES=2;WATER_DECAY=.8;SWITCH_CAPTURE_TICK=14

def coordinate(label,role):
    return (1<<255)|int.from_bytes(sha256(f'{DOMAIN}/{role}/{label}'.encode()).digest(),'big')
def stock(seed,source,rep,pattern):
    if type(seed) is not int or seed<0 or source not in ('origin','alternative') or type(rep) is not int or not 0<=rep<REPLICATES or pattern not in PATTERNS:raise ValueError('fixed stock context')
    seq=[int((rep+(source=='alternative'))%2==0)]
    counts=ORIGIN_WET_COUNTS[pattern] if source=='origin' else (6,6,6,6)
    for i,start in enumerate(range(1,HORIZON+1,12)):
        ranked=sorted(range(12),key=lambda j:(sha256(f'{DOMAIN}/rank/{source}/{seed}/{start+j}'.encode()).digest(),j))
        wet=set(ranked[:counts[i]]);seq.extend(int(j in wet) for j in range(12))
    return seq

def target_phase(t,arrival):
    if type(t) is not int or type(arrival) is not int or not 1<=t<arrival<=HORIZON:raise ValueError('planned target occurrence')
    phase='pre-switch-window' if arrival<SWITCH_CAPTURE_TICK else 'early-post-window' if arrival<=25 else 'mid-post-window' if arrival<=37 else 'late-post-window'
    return phase,t<SWITCH_CAPTURE_TICK<=arrival

def external_target_rate(pattern,arrival):
    if pattern not in PATTERNS or type(arrival) is not int or not 1<=arrival<=HORIZON:raise ValueError('external target context')
    # Changes at physical tick 13, the first second-regime bit, precede capture 14.
    # The initial capture has an independently balanced bit, not an assigned
    # low or high prevalence; it cannot be a future target of t>=1.
    if arrival==1:raise ValueError('initial capture is not planned future')
    return ORIGIN_WET_COUNTS[pattern][0 if arrival<SWITCH_CAPTURE_TICK else 1]/12
