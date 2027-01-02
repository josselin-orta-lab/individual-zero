# Return V2 — frozen historical numeric union readback

This read-only reconstruction of the **numeric comparison**, not the missing
operational evidence package, integrates the bounded source checks
[#1726](https://github.com/josselin-orta-lab/individual-zero/pull/1726),
[#1727](https://github.com/josselin-orta-lab/individual-zero/pull/1727) and
[#1728](https://github.com/josselin-orta-lab/individual-zero/pull/1728).

The additional three exact E2 metadata ZIPs (167,724,181 bytes) match the
archived and current provider digests. CRC and all nine physical G0/G1/G2
manifest SHA-256 sidecars were verified without extracting the TARs to disk.
Manifest schema, generation, declared count and status matched. Recursive
explicit-key scanning independently agreed with the identity fields for all
193,536 declared life seeds. No gzip life payload was re-read here.

| Source | Distinct declared seed values |
|---|---:|
| 15 Stage6/7/A/B/C plans | 6,912 |
| Nine E2 generation manifests | 193,536 |
| Historical plans/manifests union | 200,448 |
| Archived tracked JSON explicit life_seed | 132 |
| Seven F1 grids | 224 |
| Five F1 markers (already included in grids) | 176 |
| All four sources, distinct union | 200,804 |

The plan/E2, historical/tracked and historical/grid and tracked/grid sets are
disjoint; markers are a subset of grids. The sorted integer union digest
`b9082ec78d3f8761237386c32e6ba88b182fb5cb94c38d353397e39e161e84b0`
matches the frozen operational manifest exactly, and none of the 16 frozen
candidate life seeds occurs in it. The 200,448 historical subset hash also
matches the [original audit](https://github.com/josselin-orta-lab/individual-zero/issues/1547#issuecomment-7554406488).

The following offline reader reproduces the two published receipts from raw
sources with pinned rosters. It prints only counts, hashes, overlap and source
receipts, never the seed inventory or a package:

`python -m tools.i3_return_v2_historical_numeric_union /path/to/18-zip-dir /path/to/evidence.git /path/to/12-f1-sources /path/to/OPERATIONAL_MANIFEST_V1.json`

Matching the old set digest does not restore `OPERATIONAL_EVIDENCE.zip`,
authenticate its original report/assets, prove the exact former tracked scan
rules, establish the post-freeze exclusion delta, or resolve historical
fixture writes, unknown stores, independent custody or execution authority.
No new claim, ref, release, storage receipt, native run or scientific verdict
is issued. Do not mix the separate later DEV coordinate ledger into the
frozen historical union. This is a bounded numeric comparison only.
