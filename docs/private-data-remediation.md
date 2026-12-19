# Private data remediation

Keep all source files, crosswalks and generated reports outside the repository.

## Identity integration
An optional verified-crosswalk.csv in the private statement_4 folder accepts:
```csv
dt_maint_id,dt_loading_key,link_verified
```
Populate only with utility-confirmed one-to-one relationships. Never derive these from similar names, row order or numeric suffixes. The importer rejects ambiguous and unverified entries. Without a crosswalk, loading remains separate from candidate maintenance evidence.

## Dates
Missing notification dates are quarantined from forecast features. Malfunction start/end timestamps are diagnostic only: an earlier event timestamp does not establish when the notification became available. Recover dates only from authoritative notification records with documented availability before the forecast cutoff. Do not edit the original source export; retain provenance in a separate corrected private export.

## Acceptance checks
Run the offline launcher against the private dataset. Verify 329 unique candidates, scored plus data-review counts equal 329, no post-cutoff observations in ranking, and inspect Data quality and individual evidence gaps. Verify linked loading counts against the approved crosswalk. Keep validation labels isolated. Record aggregate counts only. No failure probability or real-world accuracy is established by these checks.
