"""Fresh numbers for design preview only, not a reservation or historical scan."""
import hashlib
from .schedule_structures import design,PROFILES
DOMAIN='i3-native-personal-perceptual-local-paid-skill-distinct-post-stop-dev-20270101/v1'
ARMS=('perceptual-feedback-truth','perceptual-feedback-control')
def coordinate(label,role):
    return (1<<255)|int.from_bytes(hashlib.sha256(f'{DOMAIN}/{role}/{label}'.encode()).digest(),'big')
def candidate():
    used=set()
    for c in design()['cells']:
        for profile in PROFILES:
            pair=f"{c['block']}/{c['root']}/{c['alternative']}/{profile}/r{c['replicate']}"
            v={coordinate(pair+'/'+arm,'arm-index') for arm in ARMS}|{coordinate(pair,role) for role in ('world-seed','genome-seed','life-seed')}
            if len(v)!=5 or used&v:raise ValueError('coordinate conflict')
            used.update(v)
    if len(used)!=1600:raise ValueError('unexpected coordinate count')
    return used
