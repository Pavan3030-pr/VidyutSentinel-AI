# VidyutSentinel AI

Decision support for distribution transformer maintenance.

## Development

Python 3.12 ML service and Java 21 Spring Boot inspection API. The React UI is planned.

From `ml-service`, install the dependencies with `python -m pip install -r requirements.txt` and run `python -m unittest discover -s tests -v`. CI runs the synthetic tests with pinned ML dependencies.

## Implemented core

- M1–M4: secure canonical ingestion, data audit and deterministic features.
- M5: normalized-loading and engineering baselines.
- M6: aggregate local maintenance-note analysis (no asset-level crosswalk).
- M7: snapshot-relative Isolation Forest anomaly model.
- M8: hybrid ranking, explicit unknown-data review and exact candidate coverage checks; local CLI.

See [ranking contract](docs/ranking.md), [ingestion contract](docs/ingestion.md) and [product quality](docs/product-quality.md). Real utility files must be mapped and unit-checked locally; the canonical schemas are not confirmed organizer schemas. The local CLI produces an internal JSON result, not an official-format submission. Scores are relative priorities, never calibrated failure probabilities.

## Data policy

Only synthetic fixtures and generic source code belong in this repository. Keep organizer data, derived artifacts, identifiers and credentials outside Git, external AI and public deployment. Do not infer labels from unverified joins. No real-data accuracy is claimed.

## Status

[Offline Parquet, CSV and Excel validation](docs/private-validation.md) supports private mappings, aggregate note review and paired baseline evaluation. Official compatibility, predictive accuracy and field impact are unverified.

## Inspection workflow

Run the synthetic service from ml-service with `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000`. In backend, use Java 21 and Maven to run `mvn verify` and `java -jar target/inspection-api-1.0.0.jar`. The API binds to loopback on port 8080. Run `python smoke.py` from backend to test both services together.

| GET endpoint | Purpose |
| --- | --- |
| /api/v1/transformers | Full synthetic candidate ranking |
| /api/v1/transformers/DEMO-0001 | Loading, score components, reason codes and review action |
| /api/v1/quality | Evidence coverage and separate missing-data queue |
| /api/v1/inspection-plan?budget=20 | Shortlist, ties at the boundary, above-rating count and unused slots |

The demonstration accepts budgets from 1 to 329. Unscored transformers never consume inspection slots. Invalid budgets return 400, missing IDs return 404 and an unavailable or invalid model response returns 503. Keep organizer files in the offline workflow. No real inputs are accepted by this demo.
