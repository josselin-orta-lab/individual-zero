"""Versioned, read-only native allocation preflight for the return DEV design."""

from hashlib import sha256
import json

from i3.modules.genome import midpoint
from i3.runtime.native_engineering_session import make_engineering_claim
from i3.runtime.provenance import canonical, digest

from . import perception_return_dev_design as v1

SCHEMA = "i3-return-geometry-dev-allocation/v2"
DESIGN_SHA256 = "bae309a8e6856ab266a6f3683a13192b80da828be06dd66cdc3214f489093094"
_MAX_SIGNED = 2**63 - 1


def _candidate(domain: str, label: str) -> int:
    # V2 uses a fresh domain, not the low bits of any proposed V1 seed.
    raw = sha256(f"{SCHEMA}/{domain}/{label}".encode("ascii")).digest()
    return int.from_bytes(raw[:8], "big") >> 1


def allocation() -> dict:
    """Bind the unreserved candidates to actual native claim constructors.

    Run from the locked source checkout to export the candidate bytes. A
    candidate is not an allocation authorization, reservation, or new life.
    The provenance claim covers exact I3 Python bytes, not a Git signature.
    """
    design_sha = v1.verify(v1.manifest_bytes())
    if design_sha != DESIGN_SHA256:
        raise ValueError("the immutable v1 design differs")
    plan = v1.manifest()
    specs = {f"{g[0]}/b{block}/p{phase}": v1.spec(g, block, phase)
             for g in v1.GEOMETRIES for block in v1.BLOCKS for phase in (0, 1)}
    worlds = {row["id"]: row["world_sha256"] for row in plan["conditions"]}
    historical_v1 = {int(row["life_seed_hex"], 16) for row in plan["units"]}
    genome = midpoint()
    rows = []
    for old in plan["units"]:
        condition, repeat = old["condition"], old["repeat"]
        label = f"{repeat}/{condition}"
        index, seed = (_candidate(domain, label) for domain in ("native-index", "life-seed"))
        if seed in historical_v1:
            raise ValueError("v2 reused a v1 seed")
        claim = make_engineering_claim(birth_index=index, life_seed=seed,
                                       spec=specs[condition], genome=genome)
        if (claim.world_sha256 != worlds[condition]
                or claim.genome_sha256 != plan["genome_sha256"]):
            raise ValueError("v2 differs from v1 ecology or genome")
        rows.append({"unit": label, "condition": condition, "repeat": repeat,
                     "claim": claim.payload(), "identity_sha256": claim.identity_sha256})

    for field in ("birth_index", "life_seed"):
        if len({r["claim"][field] for r in rows}) != len(rows):
            raise ValueError(f"duplicate native {field}; no reselection")
    source_hashes = {r["claim"]["source_sha256"] for r in rows}
    identities = {r["identity_sha256"] for r in rows}
    if len(source_hashes) != 1 or len(identities) != len(rows):
        raise ValueError("source changed or native identity was repeated")
    return {"schema": SCHEMA, "status": "UNRESERVED_CANDIDATES_ONLY",
            "v1_design_sha256": design_sha, "source_sha256": source_hashes.pop(),
            "horizon": plan["horizon"], "coverage_rule": plan["coverage_rule"],
            "units": rows}


def allocation_bytes() -> bytes:
    return (canonical(allocation()) + "\n").encode("ascii")


def compare_known_allocations(payload: bytes, *, occupied_indices: frozenset[int],
                              occupied_life_seeds: frozenset[int]) -> dict:
    """Check only the supplied exclusions. An empty set proves no coverage.

    Custody, completeness and authentication of historical and live inventories
    are external prerequisites. No retry, reservation, or launch happens here.
    """
    if type(payload) is not bytes or payload != allocation_bytes():
        raise ValueError("exact v2 allocation bytes from this source required")
    for occupied, limit in ((occupied_indices, _MAX_SIGNED), (occupied_life_seeds, 2**128 - 1)):
        if type(occupied) is not frozenset or any(
                type(v) is not int or not 0 <= v <= limit for v in occupied):
            raise ValueError("immutable nonnegative allocation inventory required")

    rows = json.loads(payload)["units"]
    conflicts = tuple(
        (row["unit"], field)
        for row in rows
        for field, occupied in (("birth_index", occupied_indices), ("life_seed", occupied_life_seeds))
        if row["claim"][field] in occupied
    )
    return {"allocation_sha256": sha256(payload).hexdigest(),
            "checked_inventory_sha256": digest({
                "birth_indices": sorted(occupied_indices), "life_seeds": sorted(occupied_life_seeds)}),
            "conflicts": conflicts,
            "inventory_coverage": "NOT_ESTABLISHED"}
