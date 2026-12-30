"""Precommitted exogenous balanced stock sequence; no engine or adaptive selection."""
import hashlib
DOMAIN='i3-native-history-nonperiodic-support-dev-20261230/v1'
BLOCKS=('primary','technical-repeat');ROOTS=('compact3x2','compact4x2');FAMILIES=('a','b');PHASES=('initial-wet','initial-dry');HORIZON=32

def need(ok,msg):
    if not ok:raise ValueError(msg)

def sequence(block,root,family,phase):
    need(block in BLOCKS and root in ROOTS and family in FAMILIES and phase in PHASES,'foreign schedule stratum');base=[1]
    for first in (1,17):
        # Exactly eight ones per fixed 16-tick half, ranked by a fixed
        # domain-separated digest; not an iid process and no rerolls.
        ranks=sorted(range(first,first+16),key=lambda t:(hashlib.sha256(f'{DOMAIN}/stock/{block}/{root}/{family}/{t}'.encode()).digest(),t));wet=set(ranks[:8]);base.extend(int(t in wet) for t in range(first,first+16))
    if phase=='initial-dry':base=[1-x for x in base]
    return base

def stock(tick,block,root,family,phase):
    need(type(tick) is int and 0<=tick<=HORIZON,'stock tick out of range');return bool(sequence(block,root,family,phase)[tick])
