# M5 — baseline contract

Compare normalized peak loading (peak / rated kVA, descending) and a transparent engineering heuristic. The bounded transform is 100*x/(1+x). Where a same-rating peer benchmark exists, the engineering index uses 80% bounded loading and 20% bounded positive peer delta; otherwise use loading alone. These weights are provisional and must not be advertised as verified or tuned on hidden outcomes. An index is not a probability, safety limit, or automated maintenance decision. Unknown measurements retain null scores and a separate data-review status; deterministic tie-breaks use asset ID. Ranking unknowns last is a serialization convention, not a claim of low risk. Compare against these baselines with complete verified labels if available; otherwise report evaluation unavailable.

All tests use synthetic records. Real units and joins must be checked locally before applying to the challenge data.
