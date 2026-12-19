# VidyutSentinel AI

**Transformer inspection planning for distribution utilities**  
VidyutVanguard · Odisha Energy Innovation Hackathon 2027 · Problem 4

[Live demo](https://vidyutsentinel.vercel.app/) · [Open the planner](https://vidyutsentinel.vercel.app/planner.html) · [Results and six screenshots](docs/demo-results.md) · [Technical note](docs/technical-note.md) · [Test runs](https://github.com/Pavan3030-pr/VidyutSentinel-AI/actions)

A supervisor has two crews and 20 inspection slots. Which units should they visit, what evidence supports each choice, and which units still need readings? VidyutSentinel ranks the available evidence and prepares a reviewable schedule.

![VidyutSentinel inspection planner with a ranked queue and a score explanation](docs/screenshots/planner.png)

## What we checked

| Synthetic demo | Result |
| --- | --- |
| Candidate order | All 329 positions matched an independent recalculation |
| Evidence coverage | 300 scored and 29 held for data review |
| Top 20 | 18 also selected without the anomaly adjustment |
| Field plan | Two days with two crews making five visits each per day |
| Illustrative cost | ₹12,000 per round at ₹600 per visit |

These checks establish software behavior on generated data. No utility failure accuracy or savings are claimed. [See assumptions, seven inspection budgets and reproduction steps](docs/demo-results.md).

| Compare the shortlist | Review assignments |
| --- | --- |
| [![Comparison](docs/screenshots/comparison.png)](docs/screenshots/comparison.png) | [![Crew preview](docs/screenshots/crews.png)](docs/screenshots/crews.png) |

## Product capabilities

- Operations command center with evidence readiness and inspection capacity.
- Transformer-level explanations and recommended evidence collection actions.
- Crew scheduling, ranking comparison and reviewable inspection exports.
- Pilot economics with conservative, base and optimistic scenarios and aggregate executive CSV export.
- Private offline schema diagnostics, temporal benchmark comparisons, sensitivity analysis and model promotion safeguards.

[Model intelligence](docs/model-intelligence.md) · [90-day utility pilot](docs/utility-pilot.md) · [Production recovery](docs/production-recovery.md)

## Competition evidence

[Latest production screenshots (ZIP)](https://github.com/Pavan3030-pr/VidyutSentinel-AI/actions/runs/50457141814/artifacts/17297401856) · [Final evaluation](docs/final-evaluation.md) · [Jury walkthrough](docs/jury-walkthrough.md)

[Technically verified narrated walkthrough (MP4 ZIP, GitHub sign-in required)](https://github.com/Pavan3030-pr/VidyutSentinel-AI/actions/runs/50462081219/artifacts/17299093378). Artifact expires January 18, 2027; narration quality review and permanent publication remain pending.

## Release verification

The public synthetic release passed the [production audit](https://github.com/Pavan3030-pr/VidyutSentinel-AI/actions/runs/50455889427), [browser and integration suite](https://github.com/Pavan3030-pr/VidyutSentinel-AI/actions/runs/50462081317), and [source security checks](https://github.com/Pavan3030-pr/VidyutSentinel-AI/actions/runs/50462081277). A bounded concurrent test of 24 requests with four workers measured 347 ms p95 in an earlier release; this is not a capacity guarantee.

## First visit

Start on the product homepage. Choose daily crew capacity to open the planner with a one-day shortlist, or open Data review to see unscored units. Review plan verifies the shortlist before CSV or PDF export. The offline Mac report opens the planner directly. Keep its exports private and import transformer IDs as text in spreadsheets.

## Choose a workspace

- **Synthetic demo** — start the services below and visit http://127.0.0.1:8080/. The server verifies the shortlist before printing. Demo assets and loads are generated.
- **Private Mac workflow** — use Python 3.12 and open **Validate on Mac.command** from the extracted project. Setup installs dependencies in an isolated environment before selecting files. [Private validation guide](docs/private-validation.md)
- **Verification** — GitHub Actions runs the Python suite, Java tests, cross-service checks and a Chromium workflow covering desktop and mobile layouts, budget changes, unavailable rankings and print mode.

## Development

Python 3.12 ML service and Java 21 Spring Boot inspection API. Spring serves the HTML, CSS and JavaScript directly. The local validator embeds the same interface into a standalone offline report.

From `ml-service`, install the dependencies with `python -m pip install -r requirements.txt` and run `python -m unittest discover -s tests -v`. CI runs the synthetic tests with pinned ML dependencies.

## How ranking works

The synthetic and generic scoring pipeline compares peak load with rated capacity and same-rating peers. A bounded Isolation Forest adjustment prioritizes unusual elevated loads. Assets without readings are routed to data review. Work-note analysis is aggregate only. Generic reports include a sensitivity check across eight load scenarios.

For compatible private history files, the Mac launcher detects shared maintenance IDs automatically. It scores distinct event days, recency and work-note evidence. Loading with a separate identity stays at fleet level. Open **History & checks** to compare the top 20 with recency and weighted-history baselines on earlier training periods. Repeat notifications are a proxy for maintenance activity. They do not establish failure accuracy.

See [ranking contract](docs/ranking.md), [ingestion contract](docs/ingestion.md) and [product quality](docs/product-quality.md). Real utility files must be mapped and unit-checked locally; the canonical schemas are not confirmed organizer schemas. The local CLI produces an internal JSON result, not an official-format submission. Scores are relative priorities, never calibrated failure probabilities.

## Data policy

Only synthetic fixtures and generic source code belong in this repository. Keep organizer data, derived artifacts, identifiers and credentials outside Git, external AI and public deployment. Do not infer labels from unverified joins. No real-data accuracy is claimed.

## Status

[Offline Parquet, CSV and Excel validation](docs/private-validation.md) supports private mappings, aggregate note review and paired baseline evaluation. The private organizer-file workflow has been executed locally. Missing dates and unlinked identities limit evidence coverage; independent breakdown prediction accuracy and field impact remain unverified.

## Inspection workflow

Run the synthetic service from ml-service with `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000`. In backend, use Java 21 and Maven to run `mvn verify` and `java -jar target/inspection-api-1.0.0.jar`. The API binds to loopback on port 8080. Run `python smoke.py` from backend to test both services together.

| GET endpoint | Purpose |
| --- | --- |
| /api/v1/transformers | Full synthetic candidate ranking |
| /api/v1/transformers/DEMO-0001 | Loading, score components, reason codes and review action |
| /api/v1/quality | Evidence coverage and separate missing-data queue |
| /api/v1/inspection-plan?budget=20 | Shortlist, ties at the boundary, above-rating count and unused slots |

The demonstration accepts budgets from 1 to 329. Unscored transformers never consume inspection slots. Invalid budgets return 400, missing IDs return 404 and an unavailable or invalid model response returns 503. Keep organizer files in the offline workflow. No real inputs are accepted by this demo.

## Architecture

See the [system architecture and trust boundaries](docs/architecture.md).

## Hosting and private validation

The public site uses a generated ML snapshot and server-side Vercel functions. Reproduce the source bundle with `python hosting/build.py /tmp/vidyut-release` in a fresh destination after installing the ML requirements. Only synthetic assets belong in this bundle. The Dockerfile packages the full Spring Boot and Python services separately.

The Mac launcher can also summarize compatible training notifications. Review mapped fields against the data dictionary and keep held-out notifications separate. Printed schedules assume identical visit durations. All cost and benefit inputs are editable examples.

## Inspect the decision

Use **Compare rankings** to see which units enter or leave the shortlist when the anomaly adjustment is applied. Choose a transformer in the comparison to inspect its evidence. **Review plan** previews each crew's visits by day before export. The private history workflow can also evaluate a saved ranking against a separately authorized complete outcome file. See [private validation](docs/private-validation.md) for safeguards and limitations.
