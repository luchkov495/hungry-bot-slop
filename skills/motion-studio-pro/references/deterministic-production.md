# Deterministic motion production

## Scene plan

Define a human-readable sequence: initial state, pointer intent, interaction, response, final proof. Use actual data and controls, or label sample data and prototype behavior. Product demos work best with a short establishing moment, anticipated pointer path, visible cause/effect and a final readable hold. Build 16:9, 9:16 or square specifically, not just a stretched desktop viewport.

## Pure frame model

For export, compute every animatable position, size, color, clip, label, and cursor from absolute seconds t and fixed scene parameters. Browser preview may use requestAnimationFrame to choose t; the frame renderer must not depend on the preview history, Date.now, random per frame, animation event completion, asynchronous fetch or CSS transitions. For randomness, use an explicit seeded function independent of call order. Load fonts/assets before capture.

Use fixed keyframes with interpolation and clamped local progress; use `MotionStudio.timeline`, `ease` and `damped` helpers. Drive crossfades continuously; reserve layout for both states. Avoid spring overshoot for opacity and color. On a loop, ensure the last image matches the first or intentionally cut at a motivated transition. On a non-loop export, hold completed state for reading.

## Renderer protocol

D3 Motion documents a window-level object with duration (seconds), fps, width, height, and renderAt(t, canvas). Return true only if painting all pixels directly into the supplied Canvas; otherwise update DOM and return false. Render the complete state every call. The core can register this contract without a D3 installation. Preview should stop when a capture process calls renderAt externally, and when `window.__D3_EXPORTING__` is true.

60/120 fps is a target for compatible engines: actual export depends on renderer support. The official desktop site advertises 4K/60 fps and some skill guidance targets 120 fps; verify available fps and resulting file via ffprobe. Do not represent unsupported output as 120 fps. Use MP4 H.264 for normal delivery; if transparency is required, choose a format preserving alpha (PNG sequence or compatible WebM) rather than assuming H.264 supports it. No audio is added by this skill.

## HTML export

Standalone file: inline resources or embed permitted local resources as data URLs. Relative JS modules can be blocked by file://, so prefer an inline regular script or a local HTTP server for module-based projects. Make the stage fixed size for video but responsive or scale it in preview. Do not rely on external network requests during frame rendering. Do not embed third-party media without rights.

### Validate

1. Run in Chromium or the actual target runtime. Wait fonts and assets. Ensure exact stage and no console errors.
2. Call renderAt at zero, first reveal, midpoints, finish; inspect screenshots. Repeat frame A after rendering B, and compare image bytes or pixels.
3. Verify no clipping, jump cuts, incorrect labels, nonfinite values, leaked offscreen states or accidental scrollbars.
4. For a frame-sequence render use timestamps i/fps, i = 0..ceil(duration*fps)-1. Encode in sequence and inspect the video duration, fps, dimensions and at least representative frames. Do not use real-time recording for frame-accurate export if capture can fall behind.
5. For actual production UI, test its real interaction separately; deterministic cursor choreography is not proof that the live UI works.
