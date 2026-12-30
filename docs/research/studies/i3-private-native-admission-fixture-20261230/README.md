# Internal DEV private-transition entry boundary (fixture only)

The future opt-in visible and masked policies need more than the historical
replay gate's world binding. This detached fixture requires an independently
supplied reviewed context digest covering the allocation, exclusion and
binding hashes, original consumed-marker commit, engine source commit and
file digest, arm index, all three numeric seeds, world/genome digests, horizon,
exact policy and internal-only protocol. The actual pre-World manifest
projection rehashes the on-disk source inventory and world snapshot, requires
a clean source checkout and canonical genome digest, and compares actual
life seed, horizon, policy and protocol. It does not derive/review GitHub
claims or establish external authority. The caller cannot treat a
self-generated expected digest as that authority.

One trusted local journal root per prospective allocation: the create-only
directory key is allocation hash + arm index, independent of policy mode or
seed substitutions. Paired arms require distinct reviewed indices. The
first directory creation burns that occurrence; even an empty directory or
partial claim after a failure stops without retry. Both claim and entry are
exclusive files, fsynced and reread. A fresh object or concurrent thread does
not reopen the coordinate. Cold inspection never issues new authority.
Privileges that can delete the root or replace the process remain outside
this structural contract. The local marker records entry-boundary fixture
completion, not construction of World, policy registration, motor work,
scientific admission, or M11.

Tests: 11 on Python 3.11 and 3.12, including actual pre-World manifest
generation from a synthetic WorldSpec/genome with World construction
forbidden, every reviewed context field substitution, every actual runtime
field substitution, clean source/file/world rehash falsifiers, policy/seed
type/horizon rejection, repeat/concurrency, and empty/partial/tampered
journal states, and numeric-type substitution in the cold entry. No run_life was executed.

Next: bind reviewed context independently in the prospective transport,
register only exact new policy modes in a separate runtime source change,
verify before World construction and ensure the post-decision private
receipt is settlement-bound before it enters the independent cold reader.
