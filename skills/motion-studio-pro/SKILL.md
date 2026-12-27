---
name: motion-studio-pro
description: Самостоятельная анимация, ролики, переходы, анимированные меню, кнопки, графики, микровзаимодействия, пружины, видеодемо интерфейсов, анимированная инфографика, интерактивная 2D/3D-графика, GIF и выбор анимационного движка. Design and implement polished, physics-driven UI motion, interactive components, animated charts, product-demo films, and deterministic HTML animation exports. Use for microinteractions, spring motion, morphing controls, cursor choreography, and high-fidelity interface walkthroughs; not for ordinary static layouts or live video editing.
---

# Motion Studio Pro

Сначала открой [общее ядро и карту задач](../../workflows/core.md) один раз. Если это вспомогательный модуль, возьми только порученную часть и верни результат в основной маршрут. При оценке остановись на замечаниях, если правки не запрошены.

Create motion that communicates state, hierarchy, cause and effect. Use the existing product design system; do not make a generic dashboard or swap the user's brand for a template. Based on publicly documented concepts from Yash (@heyyashd)'s D3 Motion, with independently implemented portable helpers and original examples.

## Hungry BOT slop

Для нового макета сначала примени [правила композиции и сетки](../design-layout/studio.md). Для интерфейса выбери прием из каталога, реализуй его на реальном компоненте и проверь повторное действие до завершения перехода. Для графика проверь точные значения на финальном кадре.

Для ролика вне интерфейса используй [режиссуру и монтаж](../design-layout/studio.md). Не добавляй курсор и интерфейс без сюжетной причины.

## Engine decision

Для новой анимации или интерактивного canvas/3D сначала выбери реализацию по [карте 14 движков](references/motion-engines.md): существующий совместимый стек, простой нативный переход или один профильный движок. По необходимости запусти локальный `scripts/route-motion.cjs` с JSON признаками задачи (см. справочник); он не устанавливает зависимости. Для простой правки, аудита, сценария или экспорта уже готового результата не запускай этот подбор. Remotion/HyperFrames/Motion Canvas не должны одновременно владеть таймлайном. Motion, Anime.js, Lottie, Konva, Manim и остальные активируются только при соответствующей задаче, с проверкой версии, лицензии, среды и фактического результата.

## Route the task

- **Real UI:** read [interactive motion](references/interactive-motion.md) and [visual craft](references/visual-craft.md). Choose semantic controls and spring responses appropriate to manipulation and feedback; support pointer, keyboard, touch, and reduced motion.
- **Product demo / filmed UI / HTML-to-video:** read [deterministic production](references/deterministic-production.md) and [visual craft](references/visual-craft.md). Start with a concrete user journey, not floating cards. Use a pure time function with a render hook; avoid accumulating frame deltas.
- **Choosing an interaction:** consult [pattern catalog](references/pattern-catalog.md). For component-level interaction references and motion states, open [DesignBookmark Motion index](references/designbookmark-motion.md) only when useful and pick 1–2 patterns for the actual task. Use its license-safe guidance and original implementation; do not copy the library into a plugin. For analytics, animate actual data with a stable axis and units.
- **D3 renderer compatibility or upstream examples:** read [sources](references/sources.md). The paid desktop app is optional; do not buy it or install unrelated tools.

## Workflow

1. Determine destination, device dimensions, brand, primary action, actual state transitions, and intended duration. If an existing design exists, retain layout and typography. Use provided screenshots as visual truth; ask only for missing facts that materially affect the result.
2. Define a small motion grammar: fast direct response, moderate confirmation, slower spatial transitions. Allow one dominant motion at a time. Prefer transform and opacity; only animate geometry where continuity makes it meaningful.
3. Build the final interface first. Add motion to meaningful state changes using the appropriate reference. Use the chosen existing engine or portable `assets/motion-core.js` for springs, interpolation, timeline segments and easing; inline the portable helper for a standalone HTML file. Use native motion APIs when sufficient. Do not duplicate timeline ownership; check the actual runtime and official API.
4. For film and export, implement `renderAt(t, canvas)` as an idempotent mapping from seconds to the complete frame. Attach `window.d3Motion` when requested or useful. Keep a preview loop separate from export. For Remotion or Motion Canvas use their own deterministic frame/timeline workflow instead of forcing D3 compatibility unless requested. Preserve content, numeric accuracy and brand.
5. Verify rendered screens, not just code: start/end, midpoint, fast interactions, reduced motion, keyboard, layout, clipping, no NaN, no console errors, final target dimensions. For export, compare the same timestamp after arbitrary seeks. Use `scripts/test-motion.cjs` to validate the helper; `scripts/build-demo.py` provides a fully standalone original demonstration when starting from scratch. Test actual output fps and duration rather than claiming them from settings.

## Finish

Return the requested artifact, and distinguish what you tested (source, browser, rendered frames, encoded video). A skill is guidance and code, not a guarantee of design quality. Never claim a skill ran unless it was actually loaded, and do not call a view a render unless it was inspected.
