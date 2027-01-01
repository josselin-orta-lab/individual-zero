"""Concealed matched capture marginals and distinct lag-agreement dependence; no exposure."""
from hashlib import sha256
from .schedule_structures import BLOCKS,ROOTS,ALTERNATIVES,REGIMES as PATTERNS,HORIZON,REPLICATES,stock_capture_profiles,phase
DOMAIN='i3-native-personal-perceptual-local-paid-skill-distinct-post-stop-dev-20270101/v1'
ARMS=('perceptual-feedback-truth','perceptual-feedback-control')
WATER_DECAY=.8
def coordinate(label,role):
    return (1<<255)|int.from_bytes(sha256(f'{DOMAIN}/{role}/{label}'.encode()).digest(),'big')
def stock(block,root,alternative,rep,pattern,source):
    if pattern not in PATTERNS or source not in ('origin','alternative'):raise ValueError('fixed stock context')
    c=stock_capture_profiles(block,root,alternative,rep)
    bits=c['alternative_capture_bits'] if source=='alternative' else c['origin_profiles'][pattern]
    return bits+[bits[-1]]
def target_phase(t,arrival):
    if type(t) is not int or type(arrival) is not int or not 1<=t<arrival<=HORIZON:raise ValueError('planned target occurrence')
    return f'capture-block-{phase(arrival)}',phase(t)!=phase(arrival)
def external_target_rate(pattern,arrival):
    if pattern not in PATTERNS or type(arrival) is not int or not 1<=arrival<=HORIZON:raise ValueError('external target context')
    return .5
