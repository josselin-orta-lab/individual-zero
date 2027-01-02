# Context-level availability of the four-settlement witness — frozen DEV #35

Re-read the [published support projection](../i3-dev-frozen-four-settlement-support-20270102/SUPPORT_READBACK.json)
without accessing probabilities or label values. The same later all-gap
window and earliest-target/strictly-prior-four convention apply. This
partitions the 160 assigned historical pairs into the 40 original block,
profile, root geometry, and alternative-source contexts (four pairs each).
The future structural preview has eight replicate slots in each such
context; its coverage is not established by this historical readback.

Of the 40 historical contexts, **10 have no personally supported label**;
eight have only externally supported labels, while two have neither.
All 40 remain present. Across them are 230 externally supported labels
on 82 pairs and 111 personally supported labels on 50 pairs, exactly the
previous aggregate. These are counts of support, not favorable scores.

| Historical alternative availability | Assigned pairs | External labels/pairs | Personal labels/pairs |
|---|---:|---:|---:|
| Persistent | 80 | 142/54 | 50/28 |
| Intermittent | 80 | 88/28 | 61/22 |

The intermittent margin has more supported personal labels but on fewer
pairs, illustrating why row density must not substitute for equal-pair
weighting. The compact3x2 / compact4x2 margins respectively have 55/24 and
56/26 personally supported labels/pairs, and 124/47 and 106/35 externally
supported labels/pairs. These are descriptive margins, not causal effects
or independent replications of a comparison.

The prospective comparison must not discard unsupported contexts, select
only favorable geometry or alternative-source combinations, change the
fixed cell gate, or infer future coverage by doubling these counts.
[CONTEXT_COVERAGE.json](CONTEXT_COVERAGE.json) preserves all 40 denominators
and both separate label families. Three static checks reproduce exact
source-derived counts, and independent JS verified 200 context fields.
No new score, threshold, native reservation, exposure or scientific verdict.
