# Architecture

Local ingestion -> validated features -> deterministic ranking -> maintenance planning -> API -> operator UI.

Separate verified asset joins from unlinked maintenance records. Enforce observation cutoff and preserve missingness. No external AI service receives confidential records. Backend and frontend implementation follow after ranking validation.
