# System architecture

```mermaid
flowchart TD
  U[Utility supervisor] --> UI[Inspection planner UI]
  UI --> J[Java 21 Spring Boot API]
  J --> P[Python ML service]
  P --> S[Synthetic fixtures]
  P --> R[Ranked evidence and review queue]
  R --> J
  D[Private organizer files] --> B[Offline Mac validator]
  B --> M[Schema audit and temporal history ranking]
  M --> H[Local standalone HTML report]
  H --> E[Local inspection and aggregate economics exports]
  S --> G[Synthetic snapshot build]
  G --> V[Vercel static UI and read-only API]
  V --> W[Public demonstration]
```

The full Java/Python integration is exercised in CI. The public Vercel release serves a generated synthetic snapshot, not a continuously running Python training service. The offline validator processes private files locally and embeds its report in a standalone interface. No private data is required for public hosting.

## Decision safeguards
Separate verified asset joins from unlinked maintenance records. Enforce observation cutoff and preserve missingness. Unscored assets remain in the evidence-review queue. Relative priorities are not failure probabilities. Crew schedules assume equal visit durations. Financial scenarios use editable hypothetical avoided-event rates. Utility engineers retain dispatch authority.
