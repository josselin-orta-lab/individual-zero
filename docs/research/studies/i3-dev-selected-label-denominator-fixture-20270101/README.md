# Synthetic selected-label denominator partition

This fixture consumes only supplied synthetic selected opportunity records,
not authenticated native receipts. It does not prove a real charge, native
settlement, observation, or engine behavior. It performs no probability
scoring, modifies no model or gate, and cannot authorize admission.

For each declared assigned pair, enforce distinct selected issue and target
ticks, a fixed horizon/terminal, and strict target-after-issue ordering. A
target beyond terminal (or outside horizon) cannot have any capture receipt.
On a target within the observed trajectory, external evidence is an
independent Boolean observation or unavailable. Personal evidence requires a
supplied stored paid bit **and** the matching selected settlement token and
Boolean. No offer, insufficient funding, affordable refusal, unverified funding, a
paid-but-not-stored observation, or paid stamp
without selected settlement yields no personal label, regardless of available
external truth. A real paid dry bit is still a valid Boolean. External and
personal observations may differ; neither replaces the other.

The output keeps every assigned pair, every selected occurrence, and separate
observed/unavailable/undefined counts including pairs with no selected query
and selected pairs with no observed label. It never designates an unavailable
label for hypothetical completion. Only a separate, explicit numerical
sensitivity exercise may add that assumption. This does not change any
already registered prospective readout. A standalone supplied-row adapter
requires the exact forecast occurrence roster and carries the two label
families separately to the synthetic sensitivity fixture. It never designates
an unavailable label for completion; tests demonstrate that even valid
external evidence cannot create a personal score.

Fifteen synthetic controls passed under Python 3.11 and 3.12. This is a draft
engineering fixture only, not a result of any cohort.
