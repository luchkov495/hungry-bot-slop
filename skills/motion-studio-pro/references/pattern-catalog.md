# Interaction recipes and film motifs

Select a pattern only when it supports the task. The catalog draws on general front-end motion concepts and the publicly described D3 Motion examples. Implement with the product's components and the bundled math; this is not a copy of proprietary demo assets.

| Pattern | Intent and implementation |
| --- | --- |
| Magnetic CTA | Small pointer-proximity translation with a separate, smaller label offset; return smoothly when pointer leaves. Keep actual target stable. |
| Hold action | Fill a progress indicator during a sustained input, cancel on release, confirm only after valid completion; include a keyboard-accessible alternative. |
| Copy acknowledgment | Use clipboard result, replace icon smoothly with confirmation, restore idle after a brief hold. |
| Shortcut response | Brief depth change after clicking or pressing the real shortcut, not a fictitious command. |
| Favorite feedback | Small compression/rebound and optional restrained particles; use actual favorite state. |
| Submit / deploy | Maintain width or interpolate shared bounds while label/spinner/result crossfade. Show error and retry honestly. |
| Expandable activity pill | Resize a persistent rounded surface as content changes, layering old/new content and retaining focus. |
| Sliding navigation highlight | Track both edges independently to convey stretch, then settle at active item. Respect keyboard navigation. |
| Cluster menu | Reveal actions around trigger with stagger, or use simple vertical popover when legibility matters. Avoid expensive blur unless justified. |
| Shared tooltip | Retain a single floating surface and smoothly move it between anchors; accessible description cannot depend on motion. |
| Pager | Active indicator expands within bounded hit area; use real current page and ensure enough contrast. |
| Elastic range | Thumb follows input promptly; optionally show subtle velocity-linked deformation of a decorative layer, not the hit target. |
| Pull-to-toggle | Flexible visual cord responds to gesture and settles after release; provide a standard switch alternative. |
| Increment/decrement | Reserve digit width, animate number changes within clipping, keep full screen-reader value. |
| Playful mask interaction | Reveal a state with a purposeful clipping mask and small decorative particles; never use on core required interactions if it obscures state. |
| Command palette | Real dialog with focus trap/return, validated shortcut, keyboard list navigation and a restrained moving highlight. |
| Autocomplete / mentions | Anchor to field or caret; debounce lookup and keep list navigable even without animation. |
| Verification code | Prefer a single real input with appropriate autofill and visual slots; obvious error and no forced animation delays. |
| Password strength | Track measurable rules and explain actual requirements; avoid misleading security claims. |
| Length limit | Clearly expose current/max length, avoid color-only states and surprise truncation. |
| Tags/invitations | Enter adds valid tag; removal collapses space while preserving focus; actions are not sent without authorization. |
| Drop target | Indicate compatible files and real upload progress; avoid fake success. |
| Pricing toggle | Move highlight and update price, term, billing cadence together; never misrepresent annual total. |
| Checklist | Animate check feedback, preserve readable labels and semantic checked state. |
| Focus mode | Lower visual prominence of secondary content; keep context accessible and avoid trapping users. |
| Storage and utilization | Use proportional stacked segments with accurate legend and breakdown; no changing denominator mid-animation. |
| Activity to result | Switch from real progress/loading to actual output; do not loop a shimmer indefinitely. |

## Analytics and product marketing

- Animated dashboard: preserve baseline, scales, series, legend and units. Highlight the meaningful series; reveal comparison only when it adds context. Show exact final values and disclose mock figures.
- Cursor-led demo: clear movement to target, pause before tap, visible press, UI reaction, then move; avoid a cursor wandering with no purpose. Use the actual target bounds each shot.
- Before/after: matched view and focal area, clear distinct labels, one comparison transition, short final hold.
- Bento showcase: only when showing genuinely different capabilities; align differently sized modules on a coherent grid, give each its own natural timing, avoid competing accents.
- AI task lifecycle: typed prompt -> real processing state -> meaningful output -> next action. For simulated content, label as illustrative.
- Reward interaction: confirmation can use subtle icon scale, progress ring and numeral movement. Do not confuse decoration with monetary or achievement claims.
