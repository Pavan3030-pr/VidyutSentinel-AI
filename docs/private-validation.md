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

## Automatic history workflow

The Terminal and Mac launchers first check for one training and one candidate Parquet file with a shared maintenance identifier. This path uses the shared identifier directly, never names, location text, capacities or row order. Only identifiers from the same documented namespace should be linked. Confirm the schema locally before relying on output.

The automatic workflow needs 329 unique candidate IDs and one common prediction window when provided. It reads no validation partition. Its cutoff is the earlier of May 31, 2026 and the day before forecast start. It counts each notification row in the audit. Only the highest-weight event on a given transformer-day contributes to ranking, avoiding duplicate inflation at the cost of collapsing distinct same-day events. No unique event ID is needed. Unrecognized event types are flagged and given a low activity weight. Check coded types locally.

Daily weights are 1.0 for breakdowns, 0.55 for corrective work, 0.05 for preventive work and 0.12 for unclassified records. Non-negated note mentions add up to 0.20. Weights halve over 90 days. For total burden B the normalized feature is B/(1+B). Where the same maintenance ID column also appears on readings, 35% of the base is normalized peak loading. Otherwise loading remains separate fleet context. Never equate unrelated keys even if the values overlap.

A 128-tree Isolation Forest uses event-day count, recency and decayed burden when at least 20 distinct candidates have activity with varying features. Anomaly adjustment uses at most 10% of remaining score headroom and is attenuated for low burden. Evidence-free cases remain in data review. This is an uncalibrated heuristic with a fitted anomaly component. It has not been validated against official outcomes. The local HTML and JSON files are private review artifacts, not a prescribed submission format.

## Historical checks

Open History & checks in the private planner. The three 30-day windows end at the cutoff, 30 days earlier and 60 days earlier. Each ranking is rebuilt from earlier training notifications alone, using only units already observed by that date. The comparison excludes load snapshots and future candidate lists. Each method selects 20 units with deterministic ID tie breaks. The report counts distinct selected units with any subsequent notification in that window. It shows the eligible fleet and the total with repeat records for context.

Windows with 20 or fewer eligible units or zero repeat records are omitted. Sparse reporting, preventive work and changing fleet coverage can distort comparisons. Read each window separately. Never report this diagnostic as breakdown accuracy or evidence of avoided outages.

### Identifier checks

The private planner keeps leading zeros on text IDs. Exact whole numeric IDs can match integer IDs. Fractional, missing and unsafe floating-point IDs are excluded from affected history and reading calculations. The banner reports issue counts by field, so one reading can contribute to more than one count. Invalid dates or loading values are excluded. Check source coverage before interpreting a ranking. Missing, ambiguous or duplicate candidate IDs stop the run. No replacement IDs are generated.

## Optional outcome evaluation after scoring

Keep the original Review folder private. The automatic history report now saves the candidate forecast window and a SHA-256 checksum of the ranking, cutoff and window. This detects accidental edits. It does not prove when the ranking was created or who supplied labels.

Only when authorized, place a separately verified file named `verified-outcomes.csv` beside that folder's `report.json`. Use the five headers `asset_id,window_start,window_end,breakdown,link_verified` and exactly one row per candidate, ISO dates matching the forecast, binary breakdown values and 1 for every verified identity link. Never treat the absence of a notification as a confirmed negative. Do not rename validation logs as outcomes.

From the project directory run `bash "Validate on Mac.command" --evaluate` and select the original ranking if prompted. This path reads the saved ranking and the supplied outcomes without retraining. It writes a separate Evaluation folder. Open Compare rankings for the fixed top-20 comparison against the base score without the anomaly adjustment. JSON also includes budgets 5, 10 and 50. Precision uses inspected units and recall retains every confirmed breakdown in the cohort. No positives means recall and NDCG are undefined.

Without a verified outcome file use the normal terminal launcher. The comparison then measures shortlist changes only. Crew schedule previews are filtered by crew, while both exports contain the full reviewed plan.
