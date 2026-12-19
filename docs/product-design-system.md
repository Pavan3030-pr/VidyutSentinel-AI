# Precision Energy Intelligence — design system v1
Proposed visual direction for review in wireframes. No production CSS changes yet.

## Identity
Wordmark: VidyutSentinel, sentence case, no AI suffix in navigation. Symbol concept: two converging conductors forming a V; avoid generic lightning illustrations. Use existing logo until a replacement is visually approved.
Voice: concise, operational, evidence-led. Say inspection priority, not failure probability. No fabricated customer logos or testimonials.

## Tokens
| Token | Value | Use |
|---|---|---|
| canvas | #F5F2EB | warm page background |
| surface | #FCFAF5 | reading and table surface |
| ink | #252522 | primary text |
| muted | #625D55 | secondary text |
| border | #D8D0C3 | separators |
| accent | #875126 | primary links and actions |
| copper | #B47742 | decorative accent only |
| critical | #A63D36 | critical evidence |
| warning | #80591D | review required |
| focus | #875126 | visible 2px focus outline |
Use ink on ivory, white on accent. Verify WCAG AA contrast for every actual pairing; do not use copper for small text.
Typography: system sans stack for application; Georgia serif reserved for editorial marketing headlines. No external font dependency. Body 15–16px, table 13–14px, workspace heading 28–32px, marketing heading clamp(36px,5vw,72px). Tabular numerals for measurements.
Spacing: 4,8,12,16,24,32,48,64,96px. Radius 4px controls, 8px panels, no pill-shaped default buttons. Borders before shadows.
Grid: marketing max 1200px, 12 columns, 24px gutters; app navigation 216px, fluid workspace, contextual detail 320–400px when space permits. At narrow widths use stacked detail and compact navigation; tables scroll locally.

## Components
Primary button: solid accent, white label, one per task region. Secondary: outlined or text. All interactive targets at least 44px where practical; compact table rows retain accessible controls.
Table: aligned numerical columns, explicit units, sticky header, meaningful sort/filter, selection and pagination, no decorative badges. Asset identity is a link/action.
Evidence chart: labeled scale and units, accessible data equivalent, distinguish missing from zero. Risk categories use text and color, not color alone.
Navigation: persistent active state, contextual breadcrumbs, no modal for major modules. Short confirmation dialogs return focus.
Status: loading announces progress; empty explains cause and next action; error includes retry; success confirms actual saved/exported state. Session-only edits explicitly labeled.
Forms: visible labels, inline validation, preserved inputs, no false submission confirmation.
Responsive: 320,390,768,1024,1440,1920px acceptance widths. No horizontal page overflow.
Motion: 120–180ms transitions only where useful; respect reduced motion.

## Visual review
Compare three concepts before choosing. Evaluate hierarchy, density, typography, contrast, task discoverability, mobile behavior and truthful data. Approve actual rendered screens before production promotion. This document is a design contract, not evidence that components have been built or visually validated.
