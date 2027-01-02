# DEV #35: unique-tick reconciliation of feedback work and planned geometry

This readback uses the same fixed 160 truth-arm originals as the
[geometry reproduction](../i3-dev-retained-paid-geometry-source-readback-20270102/README.md).
The source extractor verifies the exact plan, inventory, cold report, geometry
input, gzip/decoded bytes, matched identities, trace lengths and receipt
increments against the historical source. It reads no new model score.
The projected tick fields are categorical status/counts only: storage,
process status, due count, register status, settled count, missing count.
The projection is **not another native original or independent attestation**.
Source cost terms are from source commit `fec802a3a0149212ea5b9caa49e6a22f6b3c3586`,
`personal_feedback_memory.py` (blob `717226603ab5007dae17cf06ea2fcf2d0b6947a8`)
and `personal_perceptual_feedback_memory.py` (blob
`f03b7e8663c1ec601586a6f66d721a19d9829059`).

A tick may be an issue, a nominal perceptual target, and/or a planned
arrival target of different forecasts. Partition all 7,680 observed ticks
into the eight disjoint role combinations, with each recorded component
counted once. This is a joint occurrence readback, not a division of a
cohort-level cost by forecast counts. The two planned coordinates beyond
the observed horizon remain unobserved, not zero-cost. There are 379
observed ticks with two or three roles. Feedback cost remains exactly
122.7532 E and 290.45 V; the previously published component margins agree
byte-for-byte in their exact arithmetic.

Of 94 ticks that are both issue and nominal target, 102 debts were
processed as missing (80 on issue+nominal, 22 on all three roles), with no
settlement or stored stamp. They account for 102 of the 179 recorded
missing-at-due debts. This is consistent with the currently recorded
geometry: registering a nominal future opportunity requires being outside
the current neighborhood. It is not proof that a different action would
have arrived, that the missing observations can be recovered, or that a
new policy can collect them at equal cost. The 408 planned-arrival-only
ticks contain 324 stored stamps, and all planned-arrival-role ticks contain
332 distinct stored capture ticks (338 paid forecast occurrences in the
original geometry report); no new debt was evaluated at those times merely
by being a planned target. The 5,922 ticks with none of the three roles
retain 5,635 paid feedback lookups (1.127 E, zero V), not a claim that those
lookups were avoidable.

The historical source readback ran under Python 3.12.16; an independent
JavaScript calculation from the derived projection verified 72 role
fields, and the static software tests reproduce the report with the
two original pins under both Python versions. The original source
artifact is unmodified. No native run, allocation, adaptive gain,
new cost estimate, or scientific verdict.

Reproduce without a native run using the already restored originals:
```
python tools/i3_frozen_tick_cost_geometry.py ABSOLUTE_RESTORE_ROOT WORK_DECOMPOSITION.json PROJECTION.json REPORT.json
```
The restore root must contain the exact PLAN, COLD_REPORT, CUSTODY_INVENTORY,
GEOMETRY inputs and 160 truth-arm gzip originals. Outputs must be fresh.
For static readback, the archived projection pin is
`fce28c1ea468cdeeccfae02ff4a0a12c045dc7f0ebc4b672ab747d6b69f14d3c`;
the report pin is `3743d0baa1af403452028172564672b7263425528e83c156a7905ace51bfa2a1`.
