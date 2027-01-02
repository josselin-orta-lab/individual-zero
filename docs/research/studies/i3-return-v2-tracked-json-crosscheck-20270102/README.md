# Return V2 — archived tracked JSON source subset

The December 9 forensic repository bundle preserves both
`e01364def8608f2e503d613b41b5e4d685eeb0f6` and
`fd36dafbea288913eb7383e086c051809ed1200d`. The two trees have the same
136 JSON path/blob entries under the explicitly named roots
`src/i3/docs/` (115) and `docs/research/` (21). The 136 raw blobs were
hash-checked; an independent read using the older commit/path verified all 136
counts and SHA-256 values.

- 29 files contain explicit integer `life_seed` keys, with 1,350 occurrences
  and 132 distinct values. The remaining 107 files have no such key.
- None of those 132 values occurs among the 16 frozen Return V2 life seeds.
  No generic `seed`, birth index, world seed or slot is substituted.
- The counts agree with the historical scope sizes described in
  [issue #1547](https://github.com/josselin-orta-lab/individual-zero/issues/1547#issuecomment-7568965856).
  This is an independently defined archived subset, not proof that the original
  post-snapshot exclusion review used byte-identical inputs or scan rules.
  No assertion about full historical coverage, global freshness, or admission.

The source roster specifies raw hashes, byte lengths and per-path occurrences.
To reproduce against the already preserved, isolated bare Git bundle
(no network or checkout), run:

`python -m tools.i3_return_v2_tracked_json_crosscheck /path/to/evidence.git /path/to/OPERATIONAL_MANIFEST_V1.json`

The reader verifies the exact two tree listings, all object hashes, and the
frozen manifest. It never writes a reservation, creates a ref or invokes the
engine. Do not combine source counts as disjoint without proving the union.
The frozen exclusion archive remains missing and no candidate is admitted.
