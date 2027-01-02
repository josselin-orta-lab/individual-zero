"""Structural-only feasibility preview against complete known 48-capture plans.

No motor, native coordinate, allocation, reservation, policy input or outcome
is generated. Finite matched template search uses a fixed structural rank
domain only; it is not a native seed namespace or an admission step.
"""
import hashlib
import itertools
import json
from pathlib import Path
import sys
from tools import i3_structural_history_readback as H
from tools.i3_origin_personal_perceptual_local_paid_skill_distinct_post_stop_dev import schedule_structures as P

DOMAIN="i3-local-paid-skill-structural-capacity-preview-20270102-v1"
CONTEXTS=tuple(itertools.product(P.BLOCKS,P.ROOTS,P.ALTERNATIVES,range(8)))
CANDIDATE_SHA="3fa08635cdd255734ee460590c91efef39d92a3f6bdc5419685e47530cc850bc"
PROFILE_COUNTS={12:dict(zip("LNH",(3,6,9))),18:dict(zip("LNH",(5,9,13)))}


def rank(label,value):
    return hashlib.sha256((DOMAIN+"/"+label+"/"+str(value)).encode()).digest()


def variants(label,nonce):
    triples=[]
    for j,n in enumerate(P.LENGTHS):
        pool=P.templates(n)
        triple=pool[int.from_bytes(rank(f"{label}/attempt{nonce}/segment{j}",n),"big")%len(pool)]
        triples.append(dict(zip("LNH",triple)))
    return {k:tuple(x for j,ch in enumerate(code) for x in triples[j][ch]) for k,code in P.PROFILES.items()}


def alternative_schedule(label,alternative):
    out=[]
    for j,n in enumerate(P.LENGTHS):
        if alternative==P.ALTERNATIVES[0]:
            out.extend([1]*n)
        else:
            wet=set(sorted(range(n),key=lambda i:(rank(f"{label}/alternative/{j}",i),i))[:n//2])
            out.extend(int(i in wet) for i in range(n))
    return out


def verify(preview,known=None):
    H.need(preview["scope"]=="STRUCTURAL_CAPACITY_PREVIEW_NO_ALLOCATION_NO_COORDINATES_NO_NATIVE"
           and preview["domain"]==DOMAIN and preview["known_origin_set_sha256"]==H.ORIGIN_SHA
           and preview["known_origin_sequences"]==1991 and preview["candidate_origin_sequences"]==320
           and preview["candidate_origin_set_sha256"]==CANDIDATE_SHA
           and preview["semantic_contexts"]==64 and preview["hypothetical_pairs_per_cell"]==32
           and preview["hypothetical_paired_contexts"]==320 and preview["hypothetical_two_arm_units"]==640
           and preview["horizon"]==48 and preview["segment_lengths"]==list(P.LENGTHS)
           and preview["profiles"]==P.PROFILES and preview["status"]=="PREVIEW_ONLY_NO_RESERVATION"
           and preview["scientific_verdict"]=="NOT_ISSUED" and preview["activation"]=="NOT_AUTHORIZED",
           "exact preview scope")
    if known is not None:
        H.need(type(known) is set and len(known)==1991 and H.set_sha(known)==H.ORIGIN_SHA,
               "full direct historical set required")
    rows=preview["cells"]
    H.need(type(rows) is list and len(rows)==len(CONTEXTS),"complete uniform semantic contexts")
    seen=set();nonces=[]
    for row,(b,r,a,rep) in zip(rows,CONTEXTS,strict=True):
        label=f"{b}/{r}/{a}/r{rep}"
        H.need(set(row)=={"semantic_context","block","root","alternative","replicate","selection_nonce",
                           "origin_profiles","alternative_capture_bits"} and
               (row["semantic_context"],row["block"],row["root"],row["alternative"],row["replicate"])==
               (label,b,r,a,rep) and type(row["selection_nonce"]) is int and 0<=row["selection_nonce"]<1024,
               "exact context")
        nonces.append(row["selection_nonce"])
        profiles=row["origin_profiles"]
        H.need(set(profiles)==set(P.PROFILES) and all(type(q) is list and len(q)==48 and
               all(type(v) is int and v in (0,1) for v in q) for q in profiles.values()),"binary full profile")
        # Must be the fixed structural template selection (not outcome sorting).
        H.need({k:tuple(q) for k,q in profiles.items()}==variants(label,row["selection_nonce"]),
               "fixed rank template identity")
        group={tuple(q) for q in profiles.values()}
        H.need(len(group)==5 and not group&seen,"disjoint preview origin schedules")
        if known is not None:
            H.need(not group&known,"historical origin overlap")
            for nonce in range(row["selection_nonce"]):
                H.need(set(variants(label,nonce).values())&(known|seen),"first disjoint structural choice")
        seen.update(group)
        alt=row["alternative_capture_bits"]
        H.need(type(alt) is list and len(alt)==48 and all(type(v) is int and v in (0,1) for v in alt)
               and alt==alternative_schedule(label,a),"same fixed alternative within semantic context")
        offset=0
        for j,n in enumerate(P.LENGTHS):
            segments={k:tuple(q[offset:offset+n]) for k,q in profiles.items()}
            H.need(all(sum(q)==PROFILE_COUNTS[n][P.PROFILES[k][j]] for k,q in segments.items()),
                   "fixed prevalence profile")
            H.need(len({(q[:3],q[-3:],*(P.agreement(q,l) for l in (1,2,3))) for q in segments.values()})==1
                   and P.agreement(next(iter(segments.values())),2)==P.LAG2[n],"matched lag and boundaries")
            H.need(sum(alt[offset:offset+n])==(n if a==P.ALTERNATIVES[0] else n//2),
                   "exact alternative marginal")
            offset+=n
        H.need(len({tuple(P.agreement(q,l) for l in (1,2,3)) for q in group})==1,
               "whole-profile lag parity")
        for boundary in (12,30):
            for lag in (1,2,3):
                H.need(len({tuple(q[i]==q[i+lag] for i in range(boundary-lag,boundary)) for q in group})==1,
                       "cross-boundary parity")
    H.need(len(seen)==320 and H.set_sha(seen)==CANDIDATE_SHA
           and max(nonces)==preview["largest_selection_nonce"]==1
           and sum(nonces)==preview["rejected_structural_attempts"]==3,"fixed preview set")
    return seen


def preview(directory):
    known,_=H.history(directory)
    used=set(known)
    rows=[]
    for b,r,a,rep in CONTEXTS:
        label=f"{b}/{r}/{a}/r{rep}"
        for nonce in range(1024):
            profiles=variants(label,nonce)
            values=set(profiles.values())
            H.need(len(values)==5,"distinct five candidate origin profiles")
            if not values&used:
                break
        else:
            raise ValueError("no disjoint structural context in bounded search")
        used.update(values)
        rows.append({"semantic_context":label,"block":b,"root":r,"alternative":a,"replicate":rep,
                     "selection_nonce":nonce,"origin_profiles":{k:list(v) for k,v in profiles.items()},
                     "alternative_capture_bits":alternative_schedule(label,a)})
    result={"scope":"STRUCTURAL_CAPACITY_PREVIEW_NO_ALLOCATION_NO_COORDINATES_NO_NATIVE",
            "domain":DOMAIN,"known_origin_set_sha256":H.ORIGIN_SHA,"known_origin_sequences":len(known),
            "candidate_origin_sequences":len(used-known),"candidate_origin_set_sha256":H.set_sha(used-known),
            "semantic_contexts":64,"hypothetical_pairs_per_cell":32,"hypothetical_paired_contexts":320,
            "hypothetical_two_arm_units":640,"horizon":48,"segment_lengths":list(P.LENGTHS),"profiles":P.PROFILES,
            "largest_selection_nonce":max(row["selection_nonce"] for row in rows),
            "rejected_structural_attempts":sum(row["selection_nonce"] for row in rows),
            "status":"PREVIEW_ONLY_NO_RESERVATION","scientific_verdict":"NOT_ISSUED",
            "activation":"NOT_AUTHORIZED","cells":rows}
    verify(result,known)
    return result


if __name__=="__main__":
    print(json.dumps(preview(Path(sys.argv[1])),sort_keys=True,separators=(",",":")))
