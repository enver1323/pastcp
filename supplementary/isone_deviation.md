# Sixth run: one deviation from the protocol

Recorded at 2026-12-15T08:15:08Z.

The first launch scored the eight zones with the hashed rule file (16 seconds), and then the hashed account script,
`revision_state_account.py`, stopped with an error before printing or saving any result: one rule had no zone with enough
certified days in one state, and the function that takes an interval's percentiles was handed an empty list.

What we changed, and nothing else (the full difference is in `isone_deviation.diff`; the hashed original is kept as
`revision_state_account.hashed.py`):

1. `ci` returns an empty interval when no series is eligible, instead of failing.
2. The sufficiency block records "nothing to compare" when a state has no certified day, instead of failing.
3. Two formatting helpers print "--" for a missing number.

No estimand, threshold, check or constant changed, and no result of this run had been seen. The protocol already says what
an uncomputable quantity means: its check counts as not met. On electricity and traffic, where no quantity is empty, the
changed script reproduces the earlier output exactly (verified after the change).

New hash of the account script: 2abf9ec75ab93ba087b7087d82e6078b0d21b075cb6a5a47fa9947f7839dc046
