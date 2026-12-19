# Jury walkthrough and pitch

## Three-minute demo narration
0:00–0:25 — Distribution utilities must allocate scarce inspection capacity. VidyutSentinel separates actionable evidence from missing data instead of treating unknown assets as healthy.
0:25–0:55 — Open the public synthetic homepage and operations command center. Show 329 candidates, 300 scored and 29 requiring evidence.
0:55–1:25 — Open a ranked transformer, explain its evidence and compare the shortlist against the engineering baseline. Scores are relative priorities, not failure probabilities.
1:25–1:55 — Allocate 20 visits across two crews at five visits per crew-day. Review the two-day schedule and export it.
1:55–2:20 — Open pilot economics. Change assumptions, show three scenarios and export the aggregate report. Avoided losses are hypothetical.
2:20–2:45 — Explain the private offline workflow, temporal comparisons and missing-data safeguards. Official files are not in public hosting.
2:45–3:00 — Propose a controlled 90-day pilot and invite independent outcome validation.

## Six-slide pitch content (draft; organizer format must be checked)
1. Problem: inspection scarcity, fragmented evidence, avoid unsupported dispatch.
2. Solution: evidence-aware prioritization, data review and crew planning.
3. Architecture: Java/Python integration, synthetic Vercel snapshot, private offline analysis.
4. Evidence: 329 synthetic candidates, 300 scored, 29 review; temporal proxy evaluation and independent validation gate.
5. Business: 20 visits, two crew-days per crew; editable cost-benefit scenarios and 90-day pilot.
6. Impact and next steps: measure verified defects per visit, costs and missed breakdowns; obtain verified crosswalks and outcome labels.

## Mock jury challenge
- Is this failure prediction? No calibrated failure probability is claimed; the system ranks inspection evidence.
- Why not use a simple frequency baseline? It is explicitly compared and may outperform the hybrid on limited historical windows. Independent validation governs promotion.
- Why are assets unscored? Missing or unlinked evidence is a review task, not proof of low risk.
- Is ROI verified? No; the economics module exposes assumptions and break-even requirements.
- Can it be deployed securely? The public synthetic release and local private workflow separate trust boundaries; CI covers security and functional checks. Utility integration still needs authorization and pilot validation.
- What is the strongest remaining risk? Data linkage and verified outcome availability, not merely UI polish.
