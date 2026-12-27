# Visual craft for motion

Use the product's visual system. When none exists, establish a neutral background, one purposeful accent, type hierarchy, clear borders and modest elevation. Pick a typeface with readable numerals. Use slightly tight tracking only on large headlines; leave body text comfortable. Match an existing brand rather than automatically applying blue, glass or rounded cards.

## Shape and hierarchy

- Nested rounded surfaces should share the same geometric center: inside radius is approximately outer radius minus the inset, clamped at zero. Do not round everything; a square table, chart or editor may be the right answer.
- Keep text and icons internally aligned. Make the source and destination positions of transforming elements intelligible, including when their containers resize.
- Maintain text contrast and visible focus. Use an accessible touch target; do not make interactive affordances depend on hover.
- Make numbers stable with tabular figures and reserved width. Animate the glyphs inside a clipped region, not the surrounding layout. Preserve full accessible text.
- Use accent color for the meaningful signal, not decoration. Limit glows, shadows, gradients and gratuitous bounces. Use soft reveal and exit to preserve readability. Avoid flashes and high-frequency changes.
- Prefer literal UI and meaningful actions over decorative mosaics. Show the actual object, interaction, change, and outcome. In a promo, clarify before embellishing.

## Motion direction

Make the trajectory explain the relationship: a menu extends from its trigger; a selected item guides the highlight; a dragged item settles near release; a modal arrives from the same logical region as its dismissal. Fast local feedback should feel immediate. Longer transitions are appropriate only for large surfaces or narrative shots.

A practical timing starting point (not universal): press 80–120 ms, hover 120–180 ms, switches 180–280 ms, larger panels 240–420 ms. Keep stagger small and capped, so the last item is not delayed excessively. For retargeted springs, preserve velocity rather than snapping back to the beginning.

## Audit before delivery

Inspect real screenshots at primary desktop and mobile sizes, including empty/error/hover/focus states. Check type wrap, labels, numbers, color contrast, margins, line lengths, clipping, contrast and responsive changes. Check motion at normal speed and scrubbed frame by frame. Preserve meaningful reduction for users who request less motion: no large travel, shake, auto-pan or endless decorative loop.
