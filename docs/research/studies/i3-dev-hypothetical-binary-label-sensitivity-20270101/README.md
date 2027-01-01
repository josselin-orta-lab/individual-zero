# Synthetic detached sensitivity for unavailable binary labels

This helper is an engineering diagnostic; no historical or prospective cohort
is scored. It does not change any preregistered reducer, gate, policy, budget,
label definition, or reservation. It cannot authorize activation.

A forecast and reference evaluated on identical selected occurrences can have
different coverage. Reporting only the personally settled paid targets may not
tell us anything about an unavailable target. Therefore retain four explicit
states: observed Boolean, unavailable with an explicitly posed hypothetical
binary completion, unavailable without completion assumed, and target not
defined (for example after native terminal). The last two remain unscored,
but distinguish absent observation from undefined target; neither becomes dry.

For reference probability p and candidate q, the candidate-minus-reference
squared-error difference at potential Boolean y is (q-y)^2-(p-y)^2. An observed
label yields one exact rational difference. A hypothetical unavailable label
yields the interval between the two possible differences. Average lower and
upper endpoints per selected-pair denominator and then across pairs, so a pair
with more selected rows cannot dominate. The endpoints are attainable **within
this unconstrained numerical completion exercise**, not necessarily compatible
with actual ecology/behavior, nor a statistical confidence interval. Report
the existing observed-only contrast alongside its different denominator;
pairs with no selected query or no defined/hypothetically completable target
never contribute neutral scores. An exact label family is required on every row; mixed external and personal
labels are refused. The latter is not a counterfactual paid observation, only a numerical
sensitivity if such a completion is explicitly requested and meaningful.

Twelve synthetic controls, including enumerating all completions for a two-missing
case, pass independently under Python 3.11 and 3.12. This is intentionally a
fixture only, pending source review, never a new candidate or gate.
