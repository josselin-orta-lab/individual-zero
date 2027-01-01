# DEV transport-readiness fixture, before any future reservation

The fourth recorded zero-life stop (cohort #36) followed successful checks of
both exact CI runs and available API quota. Its runner entered the once-only
transport, fetched 76 references, and the execution service subsequently
reported a network-policy block when polled. The native root was never
created; there is no numeric exit receipt and no exact rejected operation
identified by the surviving log. The allocation remains consumed, with
no retry.

The proposed additional software guard is a **pure, synthetic ordered
contract**, not a new network client or a new admission authority. It requires
separately authorized read-only callbacks, in this order:

1. Exact source CI and publication CI receipts.
2. Exact live reference snapshot, with claim and originals absent.
3. Read-only Git review of the unreferenced prospective marker, current
   publication and plan; no reservation or native root.
4. Exact prior-corpus and consumed-stop review, with no numerical collision
   or unresolved claim.
5. The same live reference snapshot, then a witnessed remaining quota of
   at least 20.

A denial, timeout, mismatch or interrupted callback cannot advance the
sequence. There is no fallback, credential substitution, automatic repeat,
claim creation or native invocation. Receipt equality is type-sensitive
and snapshots previous receipts rather than retaining mutable aliases.

The fixture's successful result is explicitly **not authorization to
reserve** and does not establish future network availability. It does not
replace the post-reservation native transport checks. It is not integrated
with any historical runner and does not alter any earlier cohort source
pins. A future study would need a new preregistration and an operator path
whose necessary reads and execution permissions are actually established
before any reservation. A denied operation remains denied; do not use
another provider or execution path to evade that decision.

Tests cover successful mock reviews and failure at each boundary, mismatched
receipts, missing callbacks, malformed and all-zero identities, integer
booleans, receipt mutation, unresolved claims and native-root creation.
They protect the engineering contract only; no native life, scientific
admission, policy change, or validated production availability follows.
