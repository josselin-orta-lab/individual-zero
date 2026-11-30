"""F1O scientific native producer. Only after a verified remote one-shot claim.
Shared DEV execution performs the same paid tick; no DEV route can instantiate O.
"""
from pathlib import Path
import gzip
import json

from i3.modules.body import BodyLaws
from i3.modules.genome import midpoint
from i3.modules.world import World, WorldSpec, WaterSource, FoodPatch
from tools.stage8f1j_fixed_round_paid_competition import F1JFixedRoundMind
from tools import stage8f1o_dev_native as N
from tools import stage8f1o_prereg_static_guard as F
from tools import stage8f1o_one_shot_reservation as R
from tools import stage8f1o_one_shot_evidence as E

PHASE = "F1O_HELDOUT_RELEASE"
_ADMISSION = object()


def _world(grid, origin, admission):
    R.require(admission is _ADMISSION and origin in grid["origins"]
              and origin["id"] in R.ROOT_IDS
              and origin["seed"]==R.SEEDS[R.ROOT_IDS.index(origin["id"])],
              "unregistered or unclaimed O birth")
    e = next(x for x in grid["ecologies"] if x["id"] == origin["ecology"])
    return World(WorldSpec(
        name="F1O_HELDOUT_" + origin["id"] + "_" + e["id"],
        width=3, height=3, spawn=(1, 1), body=tuple(origin["body"]),
        water={tuple(e["water_position"]): WaterSource(
            gain=e["water_gain"], stock=e["water_stock"],
            max_stock=e["water_max_stock"], restock_every=e["water_restock_every"])},
        food={tuple(e["food_position"]): FoodPatch(
            token=e["food_token"], quantity=e["food_quantity"],
            max_quantity=e["food_max_quantity"], restock_every=e["food_restock_every"])},
        token_effects={e["food_token"]: (e["food_gain"], e["integrity_delta"])},
        changes=(), laws=BodyLaws()))


def _life(grid,origin,order,admission):
    world=_world(grid,origin,admission)
    mind=F1JFixedRoundMind(midpoint(),origin["seed"])
    mind._f1o_errors=[]
    N.require(world.t==0 and not world.dead and not mind.effects.stats
              and not mind.buffer and mind.last is None
              and all(v==0. for row in mind.values for v in row),"nonempty genesis")
    return N.run_native_life(world,mind,origin,"SCIENCE",order,PHASE)


def produce(reservation,directory):
    receipt=json.loads(Path(reservation).read_bytes())
    claim=R.verify(receipt,native=True)
    grid,_=F.check_files()
    directory=Path(directory)
    directory.mkdir(parents=True,exist_ok=False)
    # O_EXCL persisted BEFORE first native creation. No restart/resume.
    R.write_once(Path(reservation).with_suffix(".NATIVE_START_LOCK"),
                 R.canonical(E.start_marker(receipt))+b"\n")
    writer=E.Writer(directory,claim)
    for origin in grid["origins"]:
        for order in N.ORDERS:
            # Fresh remote claim/protection check before EACH original trajectory.
            R.verify(receipt,native=True)
            result=_life(grid,origin,order,_ADMISSION)
            writer.part(origin,order,result)
            if result["failure"] is not None:
                writer.finish("INCOMPLETE_NATIVE_NO_RETRY")
                return
    writer.finish("COMPLETE_NATIVE_UNAUDITED")


def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--reservation",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    produce(a.reservation,a.output_dir)


if __name__=="__main__":
    main()
