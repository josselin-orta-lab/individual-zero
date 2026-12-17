#!/usr/bin/env python3
"""Fail-closed, dependency-free guard of the registered engine boundaries."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def reference_selection_errors(registry: dict, contract: dict, surface: dict) -> list[str]:
    """Owner-selected *development* reference must not become an implicit birth.

    This R0 boundary is intentionally strict while I3 is still a proposal.
    A later tested promotion must revise the registry and this guard together.
    """
    errors: list[str] = []
    if registry.get("reference_generation") != "I3":
        errors.append("owner-selected development reference must be I3")
    if registry.get("active_generation") == "I3":
        errors.append("I3 reference cannot be activated by the reference pointer")
    if "I3" in registry.get("generations", {}):
        errors.append("I3 reference cannot be registered without production release")
    if (contract.get("generation") != "I3"
            or contract.get("status") != "proposal"
            or contract.get("activation") != "NOT_REGISTERED_NOT_EXECUTABLE"
            or contract.get("entrypoints") != {}):
        errors.append("I3 proposal contract or entrypoints were promoted without release")
    governance = surface.get("governance")
    if not isinstance(governance, dict) or any(
            governance.get(key) is not False for key in (
                "i3_registered", "fresh_lived_worlds_allowed",
                "next_scientific_cohort_authorized", "scientific_gate_authorized",
        )):
        errors.append("I3 reference cannot authorize scientific World admission")
    if (surface.get("reference") != "P1.3 funded-v2"
            or surface.get("current_stage") != "2.1 replay gate"
            or surface.get("canonical_status") != "REPLAY_GATE_CAPACITY_SHOWN"):
        errors.append("I3 current scientific reference or stage was reclassified")
    return errors


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def unexpected_workflows(paths, *, active_ci: str) -> list[str]:
    """Allow explicitly reviewed active-generation checks, not archived I0 jobs.

    I2 and I3 have explicitly named proposal test workflows, not activation.
    Do not allow arbitrary I3 study workflows by prefix.
    """
    allowed = {
        active_ci, "i0-archive-manual.yml", "engine-structural.yml",
        "i1-preset-worlds.yml", "i2-proposal-safety.yml",
        "agent-context-static.yml", "i3-proposal-checks.yml",
        # Return V2: exact GET-only preflight and isolated launcher tests.
        # No wildcard or candidate-consumption workflow is admitted here.
        "i3-return-v2-launcher-preflight.yml",
        # ADR-0022: one exact, owner-authorized prospective Stage6 laboratory
        # workflow, separately source-locked and no I3 active-engine promotion.
        "i3-stage6-one-shot-20261115.yml",
        # A separate ADR-0022 one-shot for NEW prospective inherited persistence:
        # permit only this reviewed filename, not a wildcard scientific runner.
        "i3-stage7-persistence-one-shot-20261116.yml",
        # ADR-0022: separate NEW Stage8-A mean-persistence full laboratory
        # experiment. Only one exactly named workflow, never a wildcard.
        "i3-stage8a-mean-persistence-once-20261116.yml",
        # Independent forensic read-only re-reduction of CLOSED Stage8-A ZIPs.
        # This exact name is allowed; no wildcard or new native cohort.
        "i3-stage8a-readonly-original-audit-20261117.yml",
        # ADR-0022 separate Stage8-B source-locked ecological interaction
        # on NEW heldout worlds: one exact path, never a workflow wildcard.
        "i3-stage8b-ecology-heldout-once-20261117.yml",
        # Posthoc read-only full original-life audit of CLOSED Stage8-B.
        # Exact filename only: no retry experiment or wildcard.
        "i3-stage8b-readonly-original-audit-20261117.yml",
        # ADR-0022: one exact new source-locked Stage8-C three-arm experiment.
        # Two new full engineering rehearsals before the third SCIENCE cohort.
        # Remove this exception and archive workflow after first consumption.
        "i3-stage8c-prospective-science-once-20261118.yml",
        # Standalone Stage8-C science ORIGINAL-GZIP audit. No native World or births.
        "i3-stage8c-readonly-original-audit-20261118.yml",
        # ADR-0022: Stage8-E2 double technical workflow consumed and archived.
        # Only the separate EXACT FIRST-ADD prospective gamma123 SCIENCE workflow
        # may run once, after 129024 source-exact cold-audited technical lives.
        "i3-stage8e2-prospective-science-once-20261120.yml",
        # Stage8-E3A: one exact read-only original-G2 telemetry inspection,
        # 36,864 already-lived gzip, no Worlds and no scientific retrial.
        "i3-stage8e3a-readonly-native-g2-originals-once-20261120.yml",
        # Stage8-E3B: first-only readonly funding reasons from closed original G2.
        "i3-stage8e3b-readonly-native-funding-gates-once-20261120.yml",
        # Stage8-E3C: one original read-only time-window audit, zero lives. 
        "i3-stage8e3c-readonly-first-energy-gate-once-20261120.yml",
        # Stage8-E3D: source exact E3C aggregate energy bookkeeping, no gzip reread/birth.
        "i3-stage8e3d-readonly-energy-ledger-once-20261120.yml",
        # F1B: first-only SYNTHETIC matched native one-tick funding receipts; no births.
        "i3-stage8f1b-matched-native-funding-once-20261120.yml",
        # First technical attempt failed at import before proofs. New distinct,
        # source-first-only proof has the explicit src Python module path.
        "i3-stage8f1b-matched-native-funding-proof-once-20261121.yml",
        # Cold independent re-read of preexisting 24 native F1B receipts ONLY.
        "i3-stage8f1b-cold-existing-native-receipts-once-20261121.yml",
        # F1C: repeatable PR-only SYNTHETIC 1-tick learning proof, cold stdlib
        # verification and retained-vs-discarded learning; no run_life/births.
        "i3-stage8f1c-paid-postaction-learning-proof.yml",
        # F1D: PR-only, original F1C anchored subsequent decision/physical
        # audit. Two synthetic ticks, no run_life or scientific generations.
        "i3-stage8f1d-next-decision-retention-proof.yml",
        # F1E PR-only readout intervention: authentic F1C paid memory, five
        # same-body, same-work synthetic second-choice receipts, no lives.
        "i3-stage8f1e-equal-cost-content-readout-proof.yml",
        # F1F exact preregistered 8 synthetic ecological Worlds, 3 genuine
        # next decisions each; original F1C paid learning, no full life.
        "i3-stage8f1f-eight-ecology-mean-readout-proof.yml",
        # F1G: separately preregistered TD versus episodic buffer content,
        # same eight native ecologies, equal paid decision, no cohorts.
        "i3-stage8f1g-separated-td-buffer-eight-ecologies-proof.yml",
        # F1H: source-locked F1F T12 native continuation with genuine
        # paid post-action learning; eight fixed WorldSpecs, no new lives.
        "i3-stage8f1h-prospective-body-value-native-proof.yml",
        # F1I: 16 newly learned paid Minds with genuinely consumable food
        # physiology, original 4 experience ticks, T5 readout to T30.
        "i3-stage8f1i-independent-real-resource-native-proof.yml",
        # F1J: genuinely pre-funded fixed-round deliberation, 16 fresh
        # paid personal histories. No scientific births or historic edits.
        "i3-stage8f1j-fixed-round-real-paid-parity-proof.yml",
        # F1K: software-development only; two disjoint DEV_ONLY roots.
        # Never authorizes any of the sixteen held-out K01..K16 sources.
        "i3-stage8f1k-dev-only-policy-cold.yml",
        # F1K: repeatable *development-only* T60 dry rehearsal using 16
        # DEV_R roots that never overlap heldout K01..K16.
        "i3-stage8f1k-t60-dev-rehearsal.yml",
        # F1K: scientific one-shot is manual only with immutable-intent remote
        # create-only ref BEFORE first K World.step; no push/PR trigger.
        "i3-stage8f1k-heldout-science-manual-once.yml",
        # F1L: preregistered next study, DEV_L roots ONLY. No heldout L
        # native admission and no ability to claim/run the L01..L32 reserve.
        "i3-stage8f1l-dev-only.yml",
        # F1L heldout: exact manual-only name, atomic ref and dual immutable Releases.
        "i3-stage8f1l-heldout-science-manual-once.yml",
    }
    return sorted(path.name for path in paths
                  if not path.name.startswith("i1-") and path.name not in allowed)



# Only Git-tracked historical sources count; generated bytecode is not part of custody.
ARCHIVE_I0_DIRS = ("archive/i0/tests", "archive/i0/workflows")


def archive_inventory_errors(root: Path, entries: list[dict], tracked_paths: list[str]) -> list[str]:
    """Require the manifest to name every tracked frozen test and workflow."""
    expected = set()
    errors = []
    for row in entries:
        name = row["archived"]
        candidate = Path(name)
        if (candidate.is_absolute() or ".." in candidate.parts or
                not any(name.startswith(directory + "/") for directory in ARCHIVE_I0_DIRS)):
            errors.append("unsafe I0 archive manifest destination: " + name)
            continue
        expected.add(name)
    actual = {name for name in tracked_paths
              if any(name == directory or name.startswith(directory + "/")
                     for directory in ARCHIVE_I0_DIRS)}
    errors.extend("unmanifested tracked I0 archive file: " + name
                  for name in sorted(actual - expected))
    errors.extend("manifested I0 archive file not tracked: " + name
                  for name in sorted(expected - actual))
    for directory in ("archive/i0", *ARCHIVE_I0_DIRS):
        if (root / directory).is_symlink():
            errors.append("frozen I0 archive directory is symlink: " + directory)
    for name in sorted(expected):
        if (root / name).is_symlink():
            errors.append("frozen I0 archive file is symlink: " + name)
    return errors


def check():
    errors = []
    registry = json.loads((ROOT / "config/engine-registry.json").read_text())
    manifest = json.loads((ROOT / registry["archive_manifest"]).read_text())
    if registry["schema"] != "individual-zero-engine-registry/v1":
        errors.append("unknown registry schema")
    if manifest["schema"] != "individual-zero-archived-sources/v1":
        errors.append("unknown archive schema")
    if registry["active_generation"] != "I1":
        errors.append("active generation must be I1")
    try:
        i3_contract = json.loads((ROOT / "src/i3/engine.json").read_text())
        i3_surface = json.loads((ROOT / "src/i3/ACTIVE_SURFACE.json").read_text())
    except (OSError, ValueError) as exc:
        errors.append("I3 reference contract unavailable: " + str(exc))
    else:
        errors.extend(reference_selection_errors(registry, i3_contract, i3_surface))
    generations = registry["generations"]
    for name, entry in generations.items():
        if not (ROOT / entry["source"]).is_dir():
            errors.append(name + ": source directory missing")
    frozen = generations["I0"]
    for path, expected in (
        (frozen["source"], frozen["source_tree_sha"]),
        (frozen["lab"], frozen["lab_tree_sha"]),
    ):
        observed = git("rev-parse", "HEAD:" + path)
        if observed != expected:
            errors.append(path + ": frozen reference tree changed: " + observed)
        dirty = subprocess.run(
            ["git", "diff", "--quiet", "HEAD", "--", path], cwd=ROOT
        )
        if dirty.returncode:
            errors.append(path + ": uncommitted reference modification")
    active = generations["I1"]
    if not (ROOT / active["lab"] / "__init__.py").is_file():
        errors.append("I1 must own an importable generation-scoped Lab")
    if (ROOT / "src/lab").exists():
        errors.append("unscoped shared src/lab is forbidden")
    if frozen["lab"] == active["lab"]:
        errors.append("engines cannot share one Lab")
    entries = manifest["entries"]
    if len(entries) != len({row["source"] for row in entries}):
        errors.append("duplicate archived source path")
    if len(entries) != len({row["archived"] for row in entries}):
        errors.append("duplicate archived destination path")
    counts = {
        "workflows": sum(x["source"].startswith(".github/workflows/") for x in entries),
        "tests": sum(x["source"].startswith("tests/") for x in entries),
    }
    if counts != manifest["counts"]:
        errors.append("archive counts changed")
    tracked = [name for name in git("ls-files", "-z", "--", *ARCHIVE_I0_DIRS).split("\0")
               if name]
    errors.extend(archive_inventory_errors(ROOT, entries, tracked))
    for item in entries:
        path = ROOT / item["archived"]
        if not path.is_file():
            errors.append("archive file missing: " + item["archived"])
            continue
        if path.stat().st_size != item["bytes"]:
            errors.append("size mismatch: " + item["archived"])
        raw = path.read_bytes()
        # Git blob identity proves content preserved byte-for-byte.
        import hashlib
        actual = hashlib.sha1(b"blob " + str(len(raw)).encode() + bytes([0]) + raw).hexdigest()
        if actual != item["blob_sha"]:
            errors.append("modified archived Git blob: " + item["archived"])
        if (ROOT / item["source"]).exists():
            errors.append("historical file unexpectedly active: " + item["source"])
    for key in ("lab", "overlays", "build", "tester", "ci", "frozen_reference_guard"):
        if not (ROOT / active[key]).exists():
            errors.append("I1 missing " + key + ": " + active[key])
    old = sorted((ROOT / ".github/workflows").glob("*.yml"))
    if Path(active["ci"]).name not in {p.name for p in old}:
        errors.append("missing active I1 workflow")
    unexpected = unexpected_workflows(old, active_ci=Path(active["ci"]).name)
    if unexpected:
        errors.append("unarchived historical workflows: " + ", ".join(unexpected))
    result = {"status": "FAIL" if errors else "PASS", "active_generation": registry["active_generation"],
              "reference_generation": registry.get("reference_generation"),
              "archived": counts, "errors": errors}
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = check()
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
