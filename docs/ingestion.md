# Canonical ingestion contract

Local CSV adapter accepts master columns asset_id,rated_kva and loading columns asset_id,observed_on,peak_kva. Dates use ISO format and units are kVA. These are proposed internal fields, not verified organizer headers. One observation per asset/date is assumed; actual source grain must be checked before mapping. Unknown loading IDs are counted, not linked. Missing loads remain null. Maintenance notes are intentionally not joined. Tests use invented records only.
