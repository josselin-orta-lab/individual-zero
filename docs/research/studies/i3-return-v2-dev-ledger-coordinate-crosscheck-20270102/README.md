# Return V2 numerical comparison with the frozen 34+5 DEV plan ledger

Read-only engineering cross-check; **not** a new exclusion-delta, admission,
or global numerical history review. The [operational manifest](../i3-return-geometry-dev-v2/OPERATIONAL_MANIFEST_V1.json)
remains byte-identical with 16 fixed identities. The [34+5 ledger](../i3-internal-thirty-four-cohort-five-stops-ledger-20270101/COHORT_LEDGER.json)
defines the narrow comparison population.

All 39 exact plan files (34 completed corpora, five consumed zero-life
stops) were fetched by recorded commit/path, their SHA-256 verified in
JavaScript and Python 3.12 using lossless integer handling, and their
10,384 distinct numeric coordinates reproduced the ledger's union digest.
The 32 frozen Return V2 birth-index/life-seed coordinates do not intersect
this set. This is unsurprising: the archived DEV coordinates are all
256-bit, whereas the old Return V2 coordinates range from 57 to 63 bits.
In particular, this **does not resolve** historical fixture collisions or
any other unknown part of the global history.

[PLAN_ROSTER.json](PLAN_ROSTER.json) names the 39 precise plan objects;
[READBACK.json](READBACK.json) records the result. For an offline reproduction,
save those exact plan bytes as 0.json ... 38.json in their listed order and
run from the repository root:

`python -m tools.i3_return_v2_archived_dev_coordinate_crosscheck /path/to/plan-files`

The reader checks the full union and source pins. It does not import the
native motor, fetch remote data, mutate the manifest or issue an exclusion
receipt. The old operational evidence bundle (including allocation V2)
is still required; no production custody, exact-current-source launcher CI,
current global ref snapshot, protection, exclusion-delta or execution
permission is supplied by this comparison. The frozen launcher proposal
[#1583](https://github.com/josselin-orta-lab/individual-zero/pull/1583)
is unchanged; no workflow dispatch, reservation, or launch follows.
