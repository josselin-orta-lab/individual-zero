# Exact coordinate matcher — engineering qualification only

This optional, standard-library matcher returns the same complete roster of literal coordinate representations as the existing naive membership matcher. It is not installed into any historical scanner or active launch gate by this change. A prospective transport must separately pin the source and verify the full evidence and governance chain.

Coordinates must be a sorted, unique list of positive 256-bit integers. All decimal (77/78 characters), lowercase and uppercase 64-character hexadecimal, and 32-byte big- and little-endian forms are checked exactly with overlapping windows. A binary representation must have a high bit at its first (BE) or last (LE) byte. Dense binary and large text runs fall back to exact byte membership, never truncation. No change to scan objects, traversal, exclusions, counts or receipts.

## Qualification

* Nine synthetic cases under CPython 3.11 and 3.12: known representations, overlapping windows, randomized buffers with inserted literals (250 fixtures), high-density fallback, long runs, palindromes, extreme integers and malformed input. Both passed.
* Positive control against earlier actual cohort artifacts: five known prior coordinates matched in the plan, four in a decoded native original.
* Independent re-evaluation of the exact cohort 22 pre-exposure scans, replacing only the in-memory matcher: canonical outputs byte-identical to the existing scanner. Payload: 4,200 files, 100,578,308 stored bytes, 832 gzip streams, 585,419,455 decoded bytes, report SHA-256 `6f246b5b5a58aa0dfd24f0f5dc3ff3cc0779e614208d0f886ba35b7016c7102b`. History: 61,996 objects, 16,766 blobs, 396,338,529 bytes, 1,600 patterns; report SHA-256 `f12eb7c01c59e8d854ce7296e37be43acd0fdb183952c0726d3cdf14447b8f12`.
* A representative 6,004,737-byte sample with three injected literals: observed matcher-only wall time 0.314 s versus 1.574 s for the naive implementation; exact roster agreement. Full alternate payload and history scans took 261.396 s and 76.429 s respectively; these are observations, not controlled throughput guarantees.

This qualification is neither scientific evidence nor an independent production attestation. No native engine execution occurs and historical scanners remain unmodified. Any future use requires an exact new source pin and preserves zero-overlap admission and all other pre-exposure checks.
