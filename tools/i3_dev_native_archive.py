"""Original native DEV evidence transport, not campaign admission or a dispatcher.

The producer consumes an already committed local member before native birth.
The cold reader needs an externally retained receipt hash and frozen assignment.
Neither path proves global freshness, independent M11, or scientific benefit.
"""

import argparse
from dataclasses import asdict
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import zlib

from i3.lab.engineering_batch_reservation import consume_batch_attempt, inspect_batch
from i3.lab.perception_coverage_ledger import read_site_coverage
from i3.lab.perception_frame_envelope import evidence_digest
from i3.lab.perception_native_adapter import NativePerceptionPrefix
from i3.runtime import engineering_step_ledger as ledger
from i3.runtime import engineering_rollback_witness as witness
from i3.runtime.birth_reservation import Reservation, make_reservation
from i3.runtime.engineering_perception import RetainedPerception

SCHEMA = "i3-dev-native-original/v1"
TRACE = "native.jsonl.gz"
RECEIPT = "RECEIPT.json"
_HEX = re.compile(r"[0-9a-f]{64}\Z")
_ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9./:_-]{0,127}\Z")
_MAX_RAW = 8 * 1024 * 1024


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def _json(raw):
    def pairs(items):
        data = {}
        for k, v in items:
            if k in data:
                raise ValueError("duplicate original JSON key")
            data[k] = v
        return data
    def constant(_):
        raise ValueError("nonfinite original JSON")
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def _hash(raw):
    return sha256(raw).hexdigest()


def _new(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def _record(stream, value):
    # Each record is a complete gzip member, including after an interruption.
    stream.write(gzip.compress(canonical(value) + b"\n", mtime=0))
    stream.flush()
    os.fsync(stream.fileno())


def _stores(root):
    files = {}
    for sub in ("native", "witness"):
        directory = root / sub
        if directory.is_symlink() or not directory.is_dir():
            raise PermissionError("regular original store directory required")
        for p in sorted(directory.iterdir()):
            if p.is_symlink() or not p.is_file():
                raise PermissionError("unexpected original store entry")
            files[p.relative_to(root).as_posix()] = _hash(p.read_bytes())
    return files


def _assignment(claim, unit_id, allocation_sha256, batch_sha256, horizon):
    if type(claim) is not Reservation:
        raise ValueError("exact native reservation required")
    fields = ("birth_index", "life_seed", "source_sha256", "world_sha256", "genome_sha256")
    if claim != make_reservation(**{k: getattr(claim, k) for k in fields}):
        raise ValueError("native reservation content mismatch")
    if type(unit_id) is not str or not _ID.fullmatch(unit_id):
        raise ValueError("invalid assigned unit")
    if any(type(x) is not str or not _HEX.fullmatch(x)
           for x in (allocation_sha256, batch_sha256)):
        raise ValueError("exact allocation and batch SHA-256 required")
    if type(horizon) is not int or not 1 <= horizon <= 100:
        raise ValueError("native engineering horizon must be 1..100")
    return {"unit_id": unit_id, "allocation_sha256": allocation_sha256,
            "batch_sha256": batch_sha256, "horizon": horizon,
            "claim": {**claim.payload(), "identity_sha256": claim.identity_sha256}}


def _membership(batch_directory, assignment):
    data = inspect_batch(batch_directory, assignment["batch_sha256"])
    if (data["allocation_sha256"] != assignment["allocation_sha256"]
            or assignment["claim"] not in data["claims"]):
        raise PermissionError("assignment is not in the committed allocation")


def _encoded_observation(observation):
    if set(observation) == {"error"}:
        return dict(observation)
    return {"retained": asdict(observation["retained"]),
            "decision_accounting": observation["decision_accounting"]}


def _decoded_observation(data):
    if type(data) is not dict:
        raise ValueError("invalid detached observation")
    if set(data) == {"error"} and type(data["error"]) is str:
        return data
    if set(data) != {"retained", "decision_accounting"}:
        raise ValueError("unexpected detached observation fields")
    retained = data["retained"]
    if type(retained) is not dict or set(retained) != {"origin", "cells"}:
        raise ValueError("invalid retained perception")
    cells = retained["cells"]
    return {"retained": RetainedPerception(
                tuple(retained["origin"]),
                None if cells is None else tuple((tuple(c), b) for c, b in cells)),
            "decision_accounting": data["decision_accounting"]}


def produce_committed_unit(directory, batch_directory, *, claim, spec, genome,
                           unit_id, allocation_sha256, batch_sha256, horizon):
    """Produce one locally committed engineering unit, no authority to allocate.

    Call only after campaign-specific pre-exposure admission. There is no resume
    or retry. A native fault preserves partial evidence and the burned attempt.
    The return hash must be retained separately before trusting the cold report.
    """
    from i3.runtime.native_engineering_session import NativeEngineeringSession, make_engineering_claim

    assignment = _assignment(claim, unit_id, allocation_sha256, batch_sha256, horizon)
    _membership(batch_directory, assignment)
    if claim != make_engineering_claim(birth_index=claim.birth_index, life_seed=claim.life_seed,
                                       genome=genome, spec=spec):
        raise PermissionError("claim differs from current source, world or genome")
    root = Path(directory)
    if root.is_symlink() or root.exists():
        raise PermissionError("original output is create-only")
    root.mkdir()  # No parents are manufactured and no old evidence is removed.
    consume_batch_attempt(batch_directory, expected_batch_sha256=batch_sha256, claim=claim)
    for sub in ("native", "witness"):
        (root / sub).mkdir()
    prefix = NativePerceptionPrefix()
    events, observation_failed, native_error = [], False, None
    with (root / TRACE).open("xb") as stream:
        _record(stream, {"schema": SCHEMA, "kind": "HEADER", "assignment": assignment})
        try:
            session = NativeEngineeringSession.begin(
                root / "native", claim, spec=spec, genome=genome, horizon=horizon,
                witness_directory=root / "witness")
            for _ in range(horizon):
                event, observation = session.step_with_perception()
                _record(stream, {"kind": "STEP", "event": event,
                                 "observation": _encoded_observation(observation)})
                events.append(event)
                if not observation_failed:
                    try:
                        prefix.append(event, observation)
                    except (ValueError, TypeError, OverflowError):
                        observation_failed = True
                if event["terminal"] != "OPEN":
                    break
        except Exception as exc:
            native_error = type(exc).__name__
        _record(stream, {"kind": "END", "native_error": native_error})

    head, terminal, digest = None, None, None
    if native_error is None:
        view = ledger.inspect(root / "native", claim)
        witness.verify(root / "witness", root / "native", claim, view)
        if view["sequence"] != len(events) or view["terminal"] not in ("DEAD", "CENSORED"):
            raise PermissionError("returned steps do not cover the terminal original")
        head, terminal = view["head_sha256"], view["terminal"]
        digest = evidence_digest(
            unit_id=unit_id, manifest_id=allocation_sha256, native_head=head,
            expected_steps=tuple(e["head"] for e in view["events"]),
            rows=prefix.rows, partial=prefix.partial)
    receipt = {"schema": SCHEMA, "assignment": assignment, "trace_sha256": _hash((root / TRACE).read_bytes()),
               "store_sha256": _stores(root), "returned_steps": len(events),
               "native_error": native_error, "native_head": head, "terminal": terminal,
               "perception_digest": digest, "perception_partial": prefix.partial,
               "status": "NATIVE_INTERRUPTED" if native_error else "NATIVE_TERMINAL",
               "provenance": "LOCAL_ENGINEERING_NOT_INDEPENDENTLY_ATTESTED"}
    raw = canonical(receipt) + b"\n"
    _new(root / RECEIPT, raw)
    return {"receipt_sha256": _hash(raw), "receipt": receipt}


def _read_archived_unit(directory, batch_directory, *, claim, unit_id, allocation_sha256,
                       batch_sha256, horizon, expected_receipt_sha256):
    """Cold original-byte readback; never births, steps or reconstructs a life."""
    from i3.lab.engineering_batch_reservation import inspect_batch_attempts

    assignment = _assignment(claim, unit_id, allocation_sha256, batch_sha256, horizon)
    _membership(batch_directory, assignment)
    if claim.birth_index not in inspect_batch_attempts(batch_directory, batch_sha256):
        raise PermissionError("original without a consumed batch attempt")
    root = Path(directory)
    if root.is_symlink() or not root.is_dir():
        raise PermissionError("regular original directory required")
    if any((root / f).is_symlink() for f in (TRACE, RECEIPT)):
        raise PermissionError("symlink is not original evidence")
    raw = (root / RECEIPT).read_bytes()
    if _hash(raw) != expected_receipt_sha256:
        raise PermissionError("receipt differs from separately retained digest")
    receipt = _json(raw)
    if (type(receipt) is not dict or receipt.get("schema") != SCHEMA
            or receipt.get("assignment") != assignment
            or raw != canonical(receipt) + b"\n"):
        raise PermissionError("receipt assignment or encoding differs")
    if (receipt["trace_sha256"] != _hash((root / TRACE).read_bytes())
            or receipt["store_sha256"] != _stores(root)):
        raise PermissionError("original bytes differ from retained receipt")
    with gzip.open(root / TRACE, "rb") as stream:
        decoded = stream.read(_MAX_RAW + 1)
    if len(decoded) > _MAX_RAW:
        raise ValueError("original exceeds engineering archive bound")
    records = [_json(line) for line in decoded.splitlines()]
    if (len(records) < 2 or len(records) > horizon + 2
            or records[0] != {"schema": SCHEMA, "kind": "HEADER", "assignment": assignment}
            or records[-1] != {"kind": "END", "native_error": receipt["native_error"]}
            or len(records) - 2 != receipt["returned_steps"]):
        raise PermissionError("original record coverage differs")
    if receipt["status"] == "NATIVE_INTERRUPTED":
        if (type(receipt["native_error"]) is not str or receipt["native_head"] is not None
                or receipt["terminal"] is not None or receipt["perception_digest"] is not None):
            raise PermissionError("interrupted original cannot carry a terminal verdict")
        return {"status": "INCOMPLETE_NATIVE_EVIDENCE", "assigned": assignment,
                "returned_steps": receipt["returned_steps"], "coverage": None}, None
    if receipt["status"] != "NATIVE_TERMINAL" or receipt["native_error"] is not None:
        raise PermissionError("invalid native archive disposition")
    from i3.lab.engineering_attempt_readback import read_local_attempt
    read_local_attempt(batch_directory, root / "native", expected_batch_sha256=batch_sha256,
                       claim=claim, planned_horizon=horizon,
                       expected_terminal_head=receipt["native_head"])
    view = ledger.inspect(root / "native", claim)
    witness.verify(root / "witness", root / "native", claim, view)
    if (view["horizon"] != horizon or view["head_sha256"] != receipt["native_head"]
            or view["terminal"] != receipt["terminal"] or view["sequence"] != len(records) - 2):
        raise PermissionError("retained terminal head or coverage differs")
    prefix, observation_failed = NativePerceptionPrefix(), False
    for record, original in zip(records[1:-1], view["events"], strict=True):
        if set(record) != {"kind", "event", "observation"} or record["kind"] != "STEP":
            raise PermissionError("unexpected original step")
        event = record["event"]
        if (event["head_sha256"] != original["head"] or event["receipt"] != original["receipt"]
                or event["sequence"] != original["seq"]):
            raise PermissionError("gzip step differs from sealed native ledger")
        if not observation_failed:
            try:
                prefix.append(event, _decoded_observation(record["observation"]))
            except (ValueError, TypeError, OverflowError, KeyError):
                observation_failed = True
    if prefix.partial != receipt["perception_partial"]:
        raise PermissionError("perception completeness differs")
    coverage = read_site_coverage(
        root / "native", claim, planned_horizon=horizon, unit_id=unit_id,
        manifest_id=allocation_sha256, rows=prefix.rows, partial=prefix.partial,
        expected_digest=receipt["perception_digest"], expected_native_head=receipt["native_head"])
    result = asdict(coverage.return_result)
    result["status"] = coverage.return_result.status.name
    from i3.lab.perception_return_batch_coverage import DetachedCoverage
    proof = DetachedCoverage(prefix.rows, prefix.partial, receipt["perception_digest"])
    return {"status": "VERIFIED_LOCAL_ORIGINAL", "assigned": assignment,
            "native_head": receipt["native_head"],
            "native_terminal": coverage.native_terminal, "native_ticks": coverage.native_ticks,
            "perception_partial": prefix.partial, "coverage": result,
            "paid_totals": {kind: {channel: sum(e["receipt"][kind][channel] for e in view["events"])
                                   for channel in ("energy", "vigilance")}
                            for kind in ("decision_paid", "learning_paid")}}, proof


def read_archived_unit(*args, **kwargs):
    """Verify one original against externally retained assignment and receipt."""
    return _read_archived_unit(*args, **kwargs)[0]


def read_archived_return_batch(
    batch_directory, *, allocation, expected_allocation_sha256, expected_batch_sha256,
    unit_directories, expected_receipt_sha256,
):
    """Cold all-assigned V2 readback, retaining both blocks and missing originals.

    This is not a producer or a campaign-authority decision. The allocation and
    receipt digests must have been retained outside the archive being checked.
    """
    from i3.lab.perception_return_batch_readback import _assigned
    from i3.lab.perception_return_batch_coverage import read_return_batch_coverage
    from i3.lab.perception_return_coverage_gate import assess_return_coverage
    from i3.lab.perception_return_dev_design import HORIZON

    roster = _assigned(allocation, expected_allocation_sha256)
    labels = {row[0] for row in roster}
    if set(unit_directories) - labels or set(expected_receipt_sha256) - labels:
        raise ValueError("original key outside the fixed V2 roster")
    detached, heads, originals = {}, {}, []
    for unit, _, _, claim in roster:
        if unit not in unit_directories or unit not in expected_receipt_sha256:
            originals.append({"unit": unit, "status": "ORIGINAL_MISSING"})
            continue
        try:
            result, proof = _read_archived_unit(
                unit_directories[unit], batch_directory, claim=claim, unit_id=unit,
                allocation_sha256=expected_allocation_sha256, batch_sha256=expected_batch_sha256,
                horizon=HORIZON, expected_receipt_sha256=expected_receipt_sha256[unit])
        except (OSError, ValueError, TypeError, KeyError, EOFError, OverflowError, zlib.error):
            originals.append({"unit": unit, "status": "ORIGINAL_INVALID"})
            continue
        originals.append({"unit": unit, "status": result["status"]})
        if proof is not None:
            detached[unit], heads[unit] = proof, result["native_head"]
    coverage = read_return_batch_coverage(
        batch_directory, allocation=allocation, expected_allocation_sha256=expected_allocation_sha256,
        expected_batch_sha256=expected_batch_sha256,
        unit_directories={unit: Path(path) / "native" for unit, path in unit_directories.items()},
        expected_terminal_heads=heads, detached=detached)
    return {"originals": originals, "gate": asdict(assess_return_coverage(coverage)),
            "provenance": "LOCAL_ENGINEERING_NOT_INDEPENDENTLY_ATTESTED"}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Cold read only: no birth/execute command")
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--batch", type=Path, required=True)
    parser.add_argument("--assignment", type=Path, required=True)
    parser.add_argument("--receipt-sha256", required=True)
    args = parser.parse_args(argv)
    a = _json(args.assignment.read_bytes())
    fields = ("birth_index", "life_seed", "source_sha256", "world_sha256", "genome_sha256")
    claim = make_reservation(**{k: a["claim"][k] for k in fields})
    expected = _assignment(claim, a["unit_id"], a["allocation_sha256"], a["batch_sha256"], a["horizon"])
    if a != expected:
        raise ValueError("invalid frozen assignment")
    result = read_archived_unit(args.directory, args.batch, claim=claim, unit_id=a["unit_id"],
                               allocation_sha256=a["allocation_sha256"], batch_sha256=a["batch_sha256"],
                               horizon=a["horizon"], expected_receipt_sha256=args.receipt_sha256)
    print(canonical(result).decode("utf-8"))


if __name__ == "__main__":
    main()
