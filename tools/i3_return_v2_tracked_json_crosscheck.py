"""Read-only comparison of exact archived tracked JSON source subsets.

The explicit scope is src/i3/docs and docs/research at two archived commits.
This does not reconstruct the original exclusion package or claim admission.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

BASELINES = ("e01364def8608f2e503d613b41b5e4d685eeb0f6",
             "fd36dafbea288913eb7383e086c051809ed1200d")
TREE_PIN = "238eca8fedfa337a96604fedc26aea736925703332c228352725f8b1936382e4"
MANIFEST_PIN = "5d0ba3605ed6c3e801cbcf3dadfcac181793eaf465fa46ed2b5f93cc02b02085"
FORENSIC_ZIP = "0e5dca92b03d20440f4f4e1e18d9258ba34e1c8b856a10a47f75d556d17bba52"
SEED_PIN = "daeaa2a7ca9968ef89fd5e6158db2b61a9a36149e63d446bca360984d667de83"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def unique_object(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("duplicate key")
        d[k] = v
    return d


def strict(raw):
    return json.loads(raw, object_pairs_hook=unique_object,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def explicit_life_seeds(v):
    if type(v) is dict:
        for k, x in v.items():
            if k == "life_seed":
                if type(x) is not int or x <= 0:
                    raise ValueError("invalid explicit life_seed")
                yield x
            else:
                yield from explicit_life_seeds(x)
    elif type(v) is list:
        for x in v:
            yield from explicit_life_seeds(x)


def tree_json(run, commit):
    raw = run("ls-tree", "-r", commit, "--", "src/i3/docs", "docs/research")
    lines = [line for line in raw.splitlines() if line.endswith(b".json")]
    if digest(b"\n".join(lines)+b"\n") != TREE_PIN:
        raise ValueError("archived JSON tree differs")
    rows = []
    for line in lines:
        meta, name = line.decode("utf-8").split("\t")
        mode, kind, blob = meta.split(" ")
        if mode != "100644" or kind != "blob":
            raise ValueError("unexpected tree entry")
        rows.append((name, blob))
    if len(rows) != 136 or len({p for p, _ in rows}) != 136:
        raise ValueError("unexpected path count")
    return rows


def review(run, manifest_raw):
    if digest(manifest_raw) != MANIFEST_PIN:
        raise ValueError("manifest differs")
    manifest = strict(manifest_raw)
    first, second = [tree_json(run, commit) for commit in BASELINES]
    if first != second:
        raise ValueError("archived trees disagree")
    inventory = []
    seeds = set()
    for path, blob in first:
        raw = run("cat-file", "blob", blob)
        actual = hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
        if actual != blob:
            raise ValueError("raw blob mismatch")
        values = list(explicit_life_seeds(strict(raw)))
        seeds.update(values)
        inventory.append({"path": path, "blob": blob, "bytes": len(raw), "sha256": digest(raw),
                          "life_seed_occurrences": len(values)})
    candidates = [u[2] for u in manifest["allocation"]["units"]]
    hits = sorted(set(candidates) & seeds)
    ex = manifest["reviewed_exclusions"]
    if (len(seeds) != ex["tracked_explicit_life_seeds"] or
            len(first) != ex["tracked_json_files"] or digest(canonical(sorted(seeds))) != SEED_PIN):
        raise ValueError("unexpected subset or candidates")
    if (len(candidates) != 16 or any(type(x) is not int or x <= 0 for x in candidates)
            or len(set(candidates)) != 16):
        raise ValueError("candidate count")
    report = {"scope": "ARCHIVED_TRACKED_JSON_SUBSET_ONLY",
              "archived_commits": list(BASELINES), "archived_tree_listing_sha256": TREE_PIN,
              "forensic_zip_sha256": FORENSIC_ZIP, "manifest_sha256": MANIFEST_PIN,
              "source_prefixes": ["src/i3/docs/", "docs/research/"],
              "tracked_json_files": len(inventory),
              "i3_docs_json_files": sum(r["path"].startswith("src/i3/docs/") for r in inventory),
              "research_json_files": sum(r["path"].startswith("docs/research/") for r in inventory),
              "files_with_explicit_life_seed": sum(r["life_seed_occurrences"]>0 for r in inventory),
              "explicit_life_seed_occurrences": sum(r["life_seed_occurrences"] for r in inventory),
              "distinct_life_seeds": len(seeds), "sorted_life_seed_sha256": SEED_PIN,
              "candidate_life_seeds": len(candidates), "numeric_intersection": hits,
              "source_roster_sha256": digest(canonical(inventory)),
              "original_scope_exactly_recovered": False, "global_freshness_established": False,
              "full_exclusion_set_rechecked": False, "package_restored": False,
              "scientific_verdict": "NOT_ISSUED", "activation": "NOT_AUTHORIZED"}
    return inventory, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bare_repo", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    def run(*cmd):
        return subprocess.check_output(["git", "--no-replace-objects",
                                        "--git-dir="+str(args.bare_repo.resolve()), *cmd])
    inventory, report = review(run, args.manifest.read_bytes())
    print(canonical({"inventory": inventory, "report": report}).decode())


if __name__ == "__main__":
    main()
