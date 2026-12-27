# Physics-driven interactive mode

Use a native button, input, range, checkbox or dialog when possible. CSS transitions are fine for simple opacity/color changes; for direct manipulation and interruptible movement choose physical response. Preserve target and velocity when a user interrupts the animation.

## Spring selection

For unit mass, stiffness k controls force toward target and damping c slows movement; zeta = c/(2 sqrt(k)). Lower zeta produces overshoot. Near one gives rapid non-bouncy response. These are independently chosen, editable starting presets in the bundled core:

| Preset | k | zeta | Best for |
|---|---:|---:|---|
| track | 960 | 1.0 | pointer tracking; position should not overshoot |
| release | 280 | .68 | single restrained overshoot on release |
| panel | 240 | .92 | sheets, resizing and shared surfaces |
| front | 600 | .92 | leading edge of a moving highlight |
| tail | 170 | .75 | trailing edge, subtle stretch |
| snap | 500 | .60 | short tactile confirmation |
| fade | 400 | 1.0 | small state changes |

Use elapsed seconds, not frame count, for true time response. The supplied analytic solver computes exact piecewise-constant target motion for under-, critical- and over-damping. Cap pathological elapsed intervals or settle on backgrounding. Retarget without resetting velocity. Snap to final position only once both position and velocity are below a scale-aware threshold. Use clamp for opacity, clip for any controlled overshoot, and avoid applying raw overshoot to widths or tiny hit targets.

## Handling

- Pointer: use pointer events, pointer capture for drag, cancellation path, no unexpected click after a drag. Make large features touch safe. Read actual target geometry.
- Keyboard: native element semantics, focus visibly, Enter/Space for buttons, arrows for range/segmented control, Escape to dismiss, focus return for dialogs. A hold action needs an accessible confirmation alternative and must cancel when released.
- Motion preference: detect `prefers-reduced-motion`, including changes. Replace large travel and looping with immediate or low-distance updates. Do not disable functional status.
- State: truth comes from actual application state. Loading cannot announce success until the operation succeeds. Copy uses a successful clipboard result. Never fake completion.
- Shared highlight: read bounding boxes after layout and animate an overlay; avoid changing hit areas. Keep stable keys in state swaps; two layers crossfade instead of an abrupt text change.
- Data: reserve label widths and positions. If using an odometer, update the accessible string once, not on every frame. For charts, use the actual old/new values and coherent axes; don't represent progress as random decorative bars.

## Performance

Use transform/opacity for motion, avoid reading and writing layout in the same loop, cancel idle animation frames, and clean up timers and listeners on unmount. Test rapid click/drag/re-target and at least one low-tier device or CPU-throttled browser when practical.
