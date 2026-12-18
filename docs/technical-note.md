# VidyutSentinel AI | Problem 4

VidyutVanguard · Ch. Pavansai

## Decision and evidence

A maintenance supervisor selects an inspection capacity and reviews which units to inspect first. A missing reading enters a separate data queue. The planner splits a priority-ordered list into workdays, balancing visits across crews. It assumes equally sized visits and minimizes the day count for that assumption. An engineer must check travel, crew qualifications and local conditions before assignment.

For the automatic private history workflow, see [private validation](private-validation.md). It aggregates repeated events per transformer-day and uses history, recency and work-note indicators. It keeps separate loading IDs at fleet level unless the same maintenance key exists. The loading-only method below describes the public demo and generic workflow.

The private workflow runs on a team-controlled computer. Use the actual data dictionary to confirm keys, units, dates and cohort sizes. The snapshot ends on 31 May 2026. Never infer masked identity or link unrelated identifiers. In the generic workflow, training-period maintenance event counts and negation-aware work-note mentions are optional fleet evidence. They guide manual review and do not change individual scores. The ranked model uses loading and rating, so its ability to identify low-load faults is limited.

## Ranking and evaluation

For peak-to-rating ratio x, the loading component is 100x/(1+x). With three or more observations in the same rating group, combine 80% of this component with 20% of the same transform applied to the positive excess over the group median. A 128-tree Isolation Forest with seed 42 fits only observed ratios. Its anomaly percentile can add up to 15% of remaining headroom, gated from 80% to 120% loading. Scores indicate priority. They are not calibrated failure probabilities.

Freeze inputs, mapping, scoring, cutoff and inspection capacity before evaluation. Compare loading-only, engineering and hybrid rankings at 20 inspections, with 5, 10 and 50 as secondary budgets. For authorized full-cohort linked future outcomes, the CLI reports precision, recall, NDCG and paired differences. Unknown readings cannot count as hits. The denominator for recall retains all verified failures. Eight seeded load perturbations and four anomaly weights check sensitivity. Neither is a substitute for observed outcomes. Official performance is unverified.

## Pilot economics

Illustrative inputs in INR, pending utility estimates. A 120,000 integration budget and 30,000 training budget give 150,000 upfront. With 20 visits per round, 12 rounds, 600 per visit and 48,000 annual support, recurring cost is 192,000 per year. At 80,000 avoided loss per event and one event prevented per 100 visits, expected annual avoided loss equals recurring cost. The initial spend is unrecovered. Undiscounted three-year break-even requires 1.27 avoided events per 100 visits, rounded up. The simulator shows NPV, simple payback, annual IRR where defined and total three-year ROI. Review repeated visits for double counting.

## Delivery

The hosted synthetic demo uses a reproducible precomputed snapshot and Vercel functions. The full service runs Java 21 Spring Boot with a loopback Python service. The Mac package runs Python locally and embeds a standalone browser report. Do not upload private reports, rankings, logs or data to the public service, repository or AI tools. For a utility pilot, first run in shadow mode, review missed failures, monitor missingness and drift, then secure approval for a limited operational rollout.

ChatGPT assisted with code, interface design, tests and documentation using generated fixtures. No challenge files were opened by the assistant. Keep private access links within the team.
