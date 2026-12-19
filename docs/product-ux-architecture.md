# VidyutSentinel — Product architecture
Status: proposed design baseline, not customer-validated. Preserve existing backend and offline operation. No production deployment during redesign.

## Product promise
Convert fragmented transformer evidence into defensible inspection decisions. Risk ranking is not calibrated failure probability. Public demo uses synthetic data; private data remains local.

## Sitemap
Public: Home / Product / Solutions / Methodology / Pilot enquiry (no claim of submitted enquiry without a working endpoint).
Workspace: Fleet / Asset detail / Inspection plans / Field operations / Data quality / Model evaluation / Economics / Reports.
Asset detail is a contextual route from fleet and plans, not a duplicate top-level queue. Reports are contextual exports plus a report index where supported.

## Screen contracts
| Screen | Primary action | Information hierarchy | Existing capability / gap |
|---|---|---|---|
| Home | Explore demo | Promise, live preview, evidence, limitations, pilot | Existing index and ranking API |
| Product / Solutions | Explore relevant workflow | Role, task, outcome, product proof | New public content |
| Methodology | Understand evidence | Sources, scoring, coverage, validation limits | Existing model and quality data |
| Pilot | Contact / copy pilot brief | Scope, prerequisites, evaluation criteria | No enquiry endpoint confirmed |
| Fleet | Investigate asset | Coverage, ranked queue, filters, evidence | Existing ranking and quality API |
| Asset | Recommend inspection | Identity, priority, contributions, dated events, gaps | Existing detail API; no verified crosswalk assumed |
| Plans | Review proposed plan | Slots, selected assets, exclusions, crew capacity | Existing inspection-plan API |
| Operations | Update inspection status | Assignments, shifts, follow-up | Existing session tracker; durable multi-user state not confirmed |
| Data quality | Request evidence | Gap counts, affected assets, resolution | Existing quality and session follow-up |
| Model | Compare methods | Eligible windows, benchmark metrics, sensitivity | Existing offline evaluation; no fabricated public metrics |
| Economics | Compare scenarios | Assumptions, cashflow, sensitivity, decision gate | Existing scenario calculator |
| Reports | Export decision record | Scope, cutoff, assumptions, selected plan | Existing exports; durable report archive not confirmed |

## Customer journeys
Engineer: Fleet → asset evidence → recommend review → plan; incomplete evidence routes to Data quality.
Manager: Fleet → capacity and budget → proposed plan → crew allocation → review/export; no automatic dispatch.
Technician: Operations → assigned asset → inspect → record status/follow-up; session-only until persistence implemented.
Executive: Fleet coverage → Economics → compare assumptions → export decision brief; illustrative savings only.
Analyst: Data quality → inspect gaps → Model evaluation → compare eligible folds → document limitations.

## Navigation
Public navigation separates product education from demo entry. Workspace uses a persistent compact navigation with clear active state, contextual breadcrumbs and one primary action per screen. Major modules are in-flow workspaces; dialogs are reserved for short decisions. Deep links and browser back behavior are required for new routes; offline file packaging must remain usable.

## Integration
Retain existing ranking, transformer detail, quality and inspection-plan API contracts; reuse scenario calculations and offline snapshot. Do not invent missing values or expose private identifiers publicly. New persistence, authentication, field assignments and enquiry delivery require explicit implementation and tests before claiming availability.

## Acceptance gates
Each screen has a clear purpose, real data or explicit empty state, primary action, keyboard navigation, visible focus, loading/error/recovery states and responsive layouts at 320–1920px. Tables scroll locally. No decorative metrics. Validate five journeys using actual browser tests, including offline mode. Review rendered screenshots separately from functional CI. Preserve ranking order, budget constraints and privacy. No production promotion until redesign acceptance.
