# I3 return geometry DEV V2: frozen operational contract

User-directed freeze, 9 December 2026. Baseline `95f1ecd2d6d7790dcfab2e18f187f1abe814c7e3`; follows [#1581](https://github.com/josselin-orta-lab/individual-zero/pull/1581) and the [forensic disposition](https://github.com/josselin-orta-lab/individual-zero/issues/1547#issuecomment-7567680828). This freezes a contract, not a reservation or an execution. The operative bytes are [OPERATIONAL_MANIFEST_V1.json](OPERATIONAL_MANIFEST_V1.json), with [SHA-256](OPERATIONAL_MANIFEST_V1.sha256) `5d0ba3605ed6c3e801cbcf3dadfcac181793eaf465fa46ed2b5f93cc02b02085`.

## Fixed identities and question

The 16 existing V2 identities, seeds, worlds, genome, horizon and criterion remain unchanged. Exact canonical allocation SHA-256: `d329bbd24167e8065b5cf0de03226ee907e6969efa86d3f4842a2959af8b0d03`. Engine fingerprint: `6c9c8e3b368eed2002adb85893955378fdbe866f081117c9f85681dee2064e69`, 274 Python files. Native producer/cold reader is the existing source-pinned `tools/i3_dev_native_archive.py`; no I3 Python source is modified here.

There are two fixed blocks of eight distinct assigned units, `primary` and `technical-repeat`, with 24 motor ticks per life at most (384 total). The first block runs before the second; roster order within each block is retained. The criterion requires both paid return directions in the same ecological root in each block, with complete dispositions for all 16 assignments. Missing, unfunded, partial, terminal-without-return and no-opportunity are not dry observations. Blocks cannot be pooled. This is coverage engineering, not a test of predictive improvement, voluntary cognitive purchase or adaptive value. The observer remains detached and the reference individual chooses every motor.

## Reviewed exclusions and their limits

The provided `OPERATIONAL_EVIDENCE.zip` is 1,777,092 bytes, SHA-256 `4cf2d390b6de0709907e2404c588097e9f4404a0c1a2f7df12fe2a08aff983ee`. It contains the unchanged allocation, original V1 design, full source pin map, original recovered Git/JSON markers, source-by-source exclusion review and actual sorted exclusion set, not just counts.

The 18 original Actions ZIPs were rehashed and their plan/manifests re-read. Their 200,448 distinct seeds reproduce the previous exact inventory. The five consumed F1K-O Git markers were independently matched to their original Git blobs and SHA-256. Seven F1I-O grids contribute 224 declared seeds, including F1O DEV; 136 tracked I3/research JSON files were scanned for explicit `life_seed` and integer `life_seeds` fields, yielding 132 distinct values. The union is **200,804 distinct seeds**, not the sum of overlapping inventories, with zero matches to the unchanged 16 candidates. Sorted union SHA-256: `b9082ec78d3f8761237386c32e6ba88b182fb5cb94c38d353397e39e161e84b0`. Review SHA-256: `0b18d54fdfb2fc0181ad3c187098b1e2d3f56a45cc10a2809a0c6fa5293fe546`.

This is scoped exclusion evidence, not proof of global freshness. It neither revalidates all historical lives nor converts a world/generation/slot index into a native birth index. Untracked external calls, inaccessible hosts, deleted/unreachable objects and unread artifact payloads remain outside coverage. The prelaunch run must record a review of newly recorded operational claims since this corpus. Any conflict or unresolved indication of an operational claim stops the lot without reselection.

## Tests are not campaign admission

Historical exact-candidate reservations in temporary test databases are real and remain documented. The previous fixture used `TemporaryDirectory`; one test consumed three attempts and wrote two native receipts without running those candidate lives. The later preserved seed-7719/index-771900 transport fixtures are also explicitly software evidence.

This contract defines the prospective operational admission authority as the repository-owned, create-only consumption reference for this named lot, followed by its bound local batch registry. It does not redefine the numeric identities or assert that temporary writes never occurred. Candidate identities must not be used in new test-write fixtures. A fresh local database proves neither historical absence nor campaign permission. A newly discovered operational receipt cannot be silently reclassified as a fixture.

## Sole remote reservation, then local commitment

The fixed reference is `refs/heads/i3-dev-return-v2-consumed-once`; the marker path is `docs/research/studies/i3-return-geometry-dev-v2/CONSUMED_BEFORE_EXPOSURE.json`. Creation consumes **all 16** units before any local batch or World. There is one first-attempt producer and one `POST /git/refs`. The marker binds the frozen manifest, allocation, reviewed exclusions, batch commitment, tested launcher, run identity, source and live protection/custody readbacks. Verify ref, commit, blob and exact marker bytes before native handoff.

An active exact-ref ruleset must prohibit updates, deletion and non-fast-forward changes, with no bypass actors or exclusions; it must not prohibit initial creation. Administrative proof is GET-only. Existing F1 consumed refs and protections are not changed. Missing administrative visibility is a failed preflight, not an empty bypass list.

An ambiguous create response, collision, existing consumed reference, wrong source or custody failure causes a stop. A later GET does not authorize an ambiguous caller to resume. Never PATCH/DELETE/reset the marker, retry the same lot, replace a failed individual or regenerate seeds. Native death is a valid terminal outcome, not a transport retry. Native/storage failure stops remaining units; their assigned denominator remains present.

The local 16-claim `reserve_batch` commitment is predetermined without writing SQLite: SHA-256 `f83f49260fc07a4b4637616948ce3beb5c7cb2f0dc5a22ed31b3563d0814a9e7`. Each committed member's attempt is consumed before native construction. All stores are created only after the remote authority has been established.

## Fixed evidence destinations

All destinations are in `josselin-orta-lab/individual-zero` and are **planned, not created by this freeze**.

| Release tag | Required contents |
| --- | --- |
| `i3-dev-return-v2-prereg-once` | Frozen manifest/checksum, exact input evidence ZIP, local batch commitment; publish and download/hash-check before reservation |
| `i3-dev-return-v2-raw-once` | Every original or partial gzip, native and batch SQLite with stopped WAL/SHM sidecars, witness stores, run binding, remote receipt, separate anchors and raw byte manifest |
| `i3-dev-return-v2-cold-once` | Replay-free cold result for all 16 assignments, logs, input hashes and restoration report |

Preregistration targets the manifest publication commit; raw/cold releases target the sole reservation commit. Upload to drafts, publish once under verified immutable-release policy, then verify the actual immutable state and all downloaded bytes. Never replace originals or remove adverse results. Separate per-unit anchors must be acknowledged by remote storage before the next unit. If this fails, stop and preserve the available partial evidence. Actions artifacts retained for 90 days are an `if: always()` fallback, not the sole durable destination. This is internal custody, not independent M11.

## Read-only verification and next implementation boundary

```sh
PYTHONPATH=src python -m tools.i3_return_v2_operational_manifest
PYTHONPATH=src python -m tools.i3_return_v2_operational_manifest --evidence-bundle /path/to/OPERATIONAL_EVIDENCE.zip
PYTHONPATH=src python -m unittest discover -s tests/i3 -p 'test_return_v2_operational_manifest.py' -v
```

Without the ZIP, the verifier reports input evidence `NOT_CHECKED`. With the exact ZIP, it checks all members, source/allocation bindings, 200,804 exclusions and candidate noncollision. In both cases live destinations are `NOT_CHECKED` and launch authority is `NONE`. It makes no network call, reservation or native step.

The live matching-refs query was empty at freeze preparation. No dedicated protection or immutable-release policy is claimed verified; the connected public fetch rejected the immutable-releases endpoint. No release or consumed ref was created. A separate **tested launcher and frozen run-binding record** must supply actual commit/run IDs, Python/runner versions, final exclusion review and live ruleset/release readbacks without changing this contract. The source engine/transport remain pinned to the baseline commit even if the launcher is implemented in a later commit. This freeze contains no dispatcher and no automated scientific trigger. No repeated discretionary owner approval is requested; the remaining gates are technical and evidentiary.

Eight focused local tests and full input-byte verification passed on Python 3.13.5. Local work uses the exported #1579 source plus exact #1581 transport bytes; it is not misrepresented as a complete local checkout of the remote baseline. Exact-head Python 3.11/3.12 CI must be checked before merging the code guard. Stage2 remains `NOT_ISSUED/HOLD_NO_VERDICT`, I1 active, I3 development reference. Any future amendment must be separately versioned before exposure, never silently edit this frozen file or reinterpret a consumed result.
