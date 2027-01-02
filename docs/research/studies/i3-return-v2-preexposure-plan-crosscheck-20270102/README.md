# Return V2 — 15 historical preexposure plans

[The historical audit](https://github.com/josselin-orta-lab/individual-zero/issues/1547#issuecomment-7554406488)
identifies 18 specific Actions artifacts. Every one was located exactly once in
the preserved December 9 artifact inventory
(`artifacts.json` SHA-256 `694d14ff2d63b6c7d67595a609b5807162f15a0edb720c5179ebd94082af7b24`).
On January 2 the current Actions metadata for their seven original runs matched
all 18 records (artifact ID, name, size, digest, timestamps, expiry, run and
head). This is metadata agreement, not access to every payload.

15 small plan ZIPs (1,680,222 bytes) were then read from the exact artifact IDs.
Every raw ZIP matched both catalogues; CRC and the embedded plan's
`allocation_sha256` were independently verified. Two explicit extraction
methods agreed:

| Source | Plans | Distinct declared life seeds |
|---|---:|---:|
| Stage6 | 3 | 864 |
| Stage7 | 3 | 864 |
| Stage8-A | 3 | 1,728 |
| Stage8-B | 3 | 1,728 |
| Stage8-C | 3 | 1,728 |
| Total | 15 | 6,912 |

Of 8,064 explicit occurrences, 1,152 are already-present G2 holdout entries
within the relevant B/C panel lists. No inter-plan duplicates were found.
Zero of the 16 frozen Return V2 life seeds intersects these 6,912 values.
These are declared seeds, not 6,912 observed lives. Do not treat 18 metadata
records as 18 payloads: the three larger E2 metadata ZIPs have **not** been
re-read in this check. Do not sum 6,912 and the old E2 count without a
source-level union.

Offline reproduction with the 15 exact ZIPs, source roster and frozen manifest:

`python -m tools.i3_return_v2_preexposure_plan_crosscheck /path/to/zip-dir /path/to/SOURCE_ROSTER.json /path/to/OPERATIONAL_MANIFEST_V1.json`

The reader reproduces the payload comparison against the source metadata
pinned here. It does not retrieve the archive, re-query GitHub, regenerate
claims, execute the engine, mark consumption, restore the frozen package,
or authorize any candidate. No global exclusion or scientific verdict.
