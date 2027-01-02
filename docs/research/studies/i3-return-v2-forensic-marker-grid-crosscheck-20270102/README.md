# Return V2 — frozen F1 marker/grid subset readback

This read-only check uses the preserved [December 9 forensic artifact](https://github.com/josselin-orta-lab/individual-zero/actions/runs/48417570533)
(archive SHA-256 `0e5dca92b03d20440f4f4e1e18d9258ba34e1c8b856a10a47f75d556d17bba52`).
The repository bundle was verified and unpacked as objects only into an
isolated local bare repository, without checkout, network, or creation of
refs. Its archived main baseline is `fd36dafbea288913eb7383e086c051809ed1200d`.
All twelve selected JSON source objects also matched the exact commits and
paths read from the repository connector.

- Seven F1I–F1O grids contain 224 distinct explicit integer seed values:
  208 origin seeds plus 16 F1O development allocations.
- Five F1K–F1O consumed-before-exposure markers contain 176 distinct seeds.
  Their grid blob identities, ordered seeds and root IDs match their
  corresponding archived grids exactly; all 176 are included in the 224.
  Consumption is preserved regardless of outcomes or failure; no retry.
- The 16 life seeds in the frozen Return V2 manifest have no intersection
  with this **224-value subset**. Do not sum 224 and 176 as disjoint.
  This comparison reproduces two reported source counts, not the full
  200,804-seed inventory or an admission/exclusion-delta receipt.

[Source roster](SOURCE_ROSTER.json) and [readback](READBACK.json) identify the
exact raw objects. To reproduce, supply those twelve raw JSON byte strings
as their listed filenames, and run offline:

`python -m tools.i3_return_v2_forensic_marker_grid_crosscheck /path/to/marker-grid`

This subset does not resolve historical fixture collisions, unknown
operational history, missing package, current ref/protection/custody or
execution authority. Neither the old marker nor the old manifest is
changed, no new coordinates or reservation are issued, and the historical
negative results remain untouched.
