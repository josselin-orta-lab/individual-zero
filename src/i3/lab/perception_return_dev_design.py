"""Generate/check a DEV design; never starts World, Mind or a reservation."""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path

from i3.modules.genome import canonical as canonical_genome, midpoint
from i3.modules.world import WaterSource, WorldSpec
from i3.runtime.provenance import canonical, digest, world_snapshot

SCHEMA = "i3-return-geometry-dev-design/v1"
BASE = "41e1efbb018ba3d892492e32b57edfa4e6fcf77c"
BASE_TREE = "1e76b957c2ed9534d56bff6f528e32b6428bc36f"
HORIZON = 24
GEOMETRIES = (("corridor", 15, 1), ("rectangle", 5, 3))
BLOCKS = (3, 5)
BODY = (80.0, 65.0, 55.0, 95.0, 100.0)
REPEATS = ("primary", "technical-repeat")


def stock(tick: int, cell_index: int, block: int, phase: int) -> int:
    return ((tick // block + cell_index) % 2) ^ phase


def spec(geometry: tuple[str, int, int], block: int, phase: int) -> WorldSpec:
    shape, width, height = geometry
    positions = tuple((index % width, index // width) for index in range(15))
    return WorldSpec(
        name=f"return-geometry-dev-v1-{shape}-b{block}-p{phase}",
        width=width, height=height, spawn=(width // 2, height // 2),
        body=BODY,
        water={pos: WaterSource(gain=28.0, stock=stock(0, i, block, phase),
                                max_stock=1)
               for i, pos in enumerate(positions)},
        changes=tuple((tick, "water_stock", pos, stock(tick, i, block, phase))
                      for tick in range(1, HORIZON + 1)
                      for i, pos in enumerate(positions)),
    )


def manifest() -> dict:
    genome_json = canonical_genome(midpoint())
    conditions = []
    units = []
    for geom in GEOMETRIES:
        for block in BLOCKS:
            root = f"{geom[0]}/b{block}"
            for phase in (0, 1):
                condition = f"{root}/p{phase}"
                world = world_snapshot(spec(geom, block, phase))
                conditions.append({"id": condition, "root": root,
                                   "world": world, "world_sha256": digest(world)})
                for repeat in REPEATS:
                    key = f"{SCHEMA}/{repeat}/{condition}"
                    identity = sha256(f"origin:{key}".encode("ascii")).hexdigest()
                    seed = int.from_bytes(sha256(f"life:{key}".encode("ascii")).digest()[:16], "big")
                    units.append({"condition": condition, "repeat": repeat,
                                  "allocation_origin": identity,
                                  "life_seed_hex": f"{seed:032x}"})
    if len({u["allocation_origin"] for u in units}) != len(units) or len(
        {u["life_seed_hex"] for u in units}) != len(units):
        raise ValueError("colliding candidate allocations")
    return {
        "schema": SCHEMA, "status": "DESIGN_ONLY_NO_BIRTH",
        "base_commit": BASE, "base_tree": BASE_TREE,
        "horizon": HORIZON, "units": units, "conditions": conditions,
        "genome_json": genome_json,
        "genome_sha256": sha256(genome_json.encode("ascii")).hexdigest(),
        "max_lives": len(units), "max_motor_ticks": len(units) * HORIZON,
        "coverage_rule": "both native return directions in the same root in both execution blocks; do not pool blocks",
        "before_birth": ["source-lock runner and exact record bytes",
                         "verify distinct allocations against historical and current reservations",
                         "prove observation neutral, bind assigned units and detached digests",
                         "atomic one-shot reservation, preservation and cold reader"],
        "limits": ["engineering opportunity only; no effect estimates",
                   "no policy or architecture changes; no oracle or forced motion",
                   "no return, terminal, unfunded and unknown are not dry",
                   "a failed coverage criterion stops this design without tuning or retry"],
    }


def manifest_bytes() -> bytes:
    return (canonical(manifest()) + "\n").encode("utf-8")


def verify(payload: bytes) -> str:
    if payload != manifest_bytes():
        raise ValueError("bytes differ from frozen design")
    return sha256(payload).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("generate", "verify"))
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    if args.command == "generate":
        with args.path.open("xb") as target:
            target.write(manifest_bytes())
    print(verify(args.path.read_bytes()))


if __name__ == "__main__":
    main()
