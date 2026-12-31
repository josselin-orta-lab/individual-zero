"""Concealed matched capture marginals and distinct lag-three dependence; no exposure."""
from hashlib import sha256
from .schedule_structures import BLOCKS,ROOTS,ALTERNATIVES,REGIMES as PATTERNS,HORIZON,REPLICATES,stock_capture_pair
DOMAIN='i3-native-personal-marginal-lag-three-dev-20261231/v1'
ARMS=('marginal-truth','marginal-control')
WATER_DECAY=.8
def coordinate(label,role):
    return (1<<255)|int.from_bytes(sha256(f'{DOMAIN}/{role}/{label}'.encode()).digest(),'big')
def stock(block,root,alternative,rep,pattern,source):
    if pattern not in PATTERNS or source not in ('origin','alternative'):raise ValueError('fixed stock context')
    c=stock_capture_pair(block,root,alternative,rep)
    return c['alternative_world_stock'] if source=='alternative' else c['origin_high_world_stock' if pattern=='lag3-high' else 'origin_low_world_stock']
def target_phase(t,arrival):
    if type(t) is not int or type(arrival) is not int or not 1<=t<arrival<=HORIZON:raise ValueError('planned target occurrence')
    phase=f'capture-block-{(arrival-1)//16+1}'
    return phase,(t-1)//16!=(arrival-1)//16
def external_target_rate(pattern,arrival):
    if pattern not in PATTERNS or type(arrival) is not int or not 1<=arrival<=HORIZON:raise ValueError('external target context')
    return .5
