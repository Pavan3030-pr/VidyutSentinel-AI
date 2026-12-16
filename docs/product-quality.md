# Product quality contract

Treat VidyutSentinel as an enterprise utility operations product, not a hackathon dashboard.

## Users and workflows
Operator: fleet triage; engineer: evidence investigation; manager: maintenance prioritization and assignment; executive: reliability and economics; administrator: access and audit. Implement only supported workflows; label simulated outcomes explicitly.

## Design gates
Before frontend implementation, establish information architecture, task flows, wireframes, design tokens and reusable components. Proposed visual direction: warm neutral canvas, graphite typography, restrained copper accent; semantic status colors with text labels. Validate contrast. Avoid generic card grids, gradients, glass effects, decorative animation and unsupported metrics. Prefer operational tables, filters, detail panels and actionable evidence.

## Acceptance criteria
- Every visible action works or is explicitly disabled with a reason.
- Loading, empty, error, missing-data and permission states are designed and tested.
- Risk scores are not presented as calibrated failure probabilities; unknown is distinct from normal.
- Keyboard navigation, visible focus, semantic labels and WCAG 2.2 AA contrast target.
- Verify desktop, tablet and mobile layouts; no unintended overflow.
- Backend-connected data, traceable evidence, consistent units and timestamps.
- Test critical workflows end to end, including authorization and recovery.
- Conduct task-based usability review before submission; record findings and fixes, do not claim external user validation without evidence.
- Public demo uses synthetic data only; no confidential data or derived records in GitHub or external AI services.

## Release gate
Do not mark UI complete based on screenshots alone. Require functional tests, accessibility review, responsive checks, performance measurement and documented limitations. Visual direction is provisional until design review.
