# Private validation

Use a team-controlled computer. Keep files, reports, mappings and temporary data outside Git, cloud sync and AI tools. Only synthetic data belongs in CI. No organizer schema or breakdown accuracy has been verified by the automated tests.

## Mac folder workflow

1. Keep the whole project folder together. Open Validate on Mac.command with Python 3.12 installed. The launcher is unsigned. The first setup uses the internet for Python packages before any private file is selected.
2. Choose the local folder containing reference and test subfolders. Use the local data dictionary to select the register, peak readings and candidate files. Confirm that IDs refer to the same assets. Select the actual units. Leave training and validation notifications separate.
3. Choose the observation date column. Only for a documented undated May 2026 snapshot, the monthly option uses May 31 as the period end and suppresses reading-age estimates. Multiple readings on one asset-date require preprocessing.
4. Review the generated report in the new Review folder beside your selected folder. Keep the HTML, JSON and printouts private. The report works offline and makes no HTTP requests. The report uses the same Python ranking as the CLI. The printable shortlist is for human review.
5. Stop if counts, mappings or units disagree with the brief. Investigate missing readings and unmatched IDs. An absent outcome file leaves evaluation unavailable.

## Inputs

Run the offline CLI from ml-service after installing requirements.txt. Use a private directory for all file arguments. Paths below are illustrative.

    python -m app.rank_local --master ~/private/assets.xlsx --loading ~/private/readings.csv --candidates ~/private/assets.xlsx --mapping ~/private/map.json --output ~/private/run.json

Supply a local Parquet file, values-only XLSX or UTF-8 CSV with a single header row. Parquet inputs use the same explicit column mappings without a sheet setting. Supply flat scalar columns and use text for identifiers. Only selected columns are read. Keep training and validation partitions separate. Maintenance notifications alone do not establish verified candidate outcomes. Preserve identifiers as text including leading zeros. Use ISO calendar dates or Excel dates at midnight. Empty peaks remain unknown. Zero is measured. Default units are kVA. Supply the documented source unit for each file. Never substitute kW. For relative loading, explicitly select percent (100 means full rating) or ratio (1 means full rating). Confirm units and dates against the source documentation before interpreting results.

Example private mapping with fictional headers

    {
      "master": {"sheet":"Inventory","columns":{"asset_id":"Code","rated_kva":"Size"},"unit":"MVA"},
      "loading": {"columns":{"asset_id":"Code","observed_on":"Day","peak_kva":"Peak"},"unit":"VA"},
      "candidates": {"sheet":"Selection","columns":{"asset_id":"Code"}}
    }

Unmapped fields use their canonical names. Select sheets explicitly in multi-sheet workbooks. Formulas and error cells require a values-only export. Conversion uses a private temporary directory beside the report, removed on normal completion or handled failure.

## Acceptance checks

1. Confirm the configured 1,151 assets, 329 distinct candidates and May 31, 2026 cutoff against the permitted brief. Investigate unmatched observations and missing coverage. A passing count alone cannot confirm identity or units.
2. Optional --notes accepts notification_id, observed_on, event_type and work_note. Only fleet counts are used. No inferred asset links.
3. Freeze scoring choices before evaluation. Optional --outcomes requires asset_id, window_start, window_end, breakdown and link_verified. Provide one row per candidate for the same future period. Set link_verified to 1 only after independent authorized verification. Breakdown must be 0 or 1. Missing follow-up cannot be treated as 0.
4. Compare hits, precision, recall and NDCG at 20 inspections. Positive differences favor the hybrid. A single window cannot demonstrate generalization. If outcomes are withheld, keep evaluation unavailable. Varying the anomaly weight tests ranking stability only.

The demo API serves generated examples. Its model_ready flag stays false for utility deployment. ChatGPT assisted with source code, tests and documentation. No organizer data was supplied for this work.

## Inspection coverage and missing evidence

The evaluation reports results at 5, 10, 20 and 50 slots plus any custom evaluation budget. The default primary comparison stays at 20. Choose the primary budget before looking at outcomes.

All methods exclude candidates with unknown loading from inspection selections. Their verified failures remain in the recall denominator and the ideal NDCG ranking. Precision uses the actual number selected and is undefined when no candidates are scored. Review unfilled slots and unscored positives alongside the metrics. The data collection queue remains separate from the inspection list. These are retrospective comparisons, with no claim of avoided failures.

## Traceability and sensitivity

The private report records SHA-256 fingerprints of normalized input files and the scikit-learn version. Keep fingerprints private with the report. The review flag identifies unmatched observations, blank readings, candidate coverage gaps and candidates whose last usable reading is older than 30 days. This threshold is an engineering review choice. Historical peaks remain in the ranking.

Eight seeded scenarios independently vary each observed peak by up to five percent and recompute peer features and anomaly scores. The report shows how frequently each original top-20 candidate stays selected and the maximum number replaced. These are stress assumptions. They do not establish instrument accuracy, failure probability or field performance. With no scored candidates the report omits any stability estimate.
