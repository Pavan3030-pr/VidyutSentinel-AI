# VidyutSentinel AI

Decision support for distribution transformer maintenance.

## Development

Python 3.12 ML service; planned Java/Spring Boot API and React UI.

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

[Offline CSV and Excel validation](docs/private-validation.md) supports private mappings, aggregate note review and paired baseline evaluation. Official compatibility, predictive accuracy and field impact are unverified.
