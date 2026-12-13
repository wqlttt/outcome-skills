---
name: kids-flipbook-maker
description: >-
  Create zero-image-generation, silent, interactive HTML flipbooks for children
  aged 6-12 with realistic page-turning physics (StPageFlip curled paper and CSS
  3D hardcover flip). Automatically selects the best visual style (papercut
  science SVG, Rough.js hand-drawn sketch journal, or vintage engraving atlas)
  based on topic and age—or honors explicit user preference—and compiles a
  single, 100% offline-ready, double-click deliverable .html file with print/PDF
  support. Use when the user asks to create a children's picture book, storybook,
  interactive flipbook, illustrated science/mystery/history book without image
  generation models or voiceover.
---

# Kids Flipbook Maker（6–12 岁零生图交互翻页绘本生成器）

## Overview

Turn any topic or story brief for children aged **6–12** into a **single, self-contained, offline-openable `.html` flipbook**—with **zero image-generation models**, **zero voiceover**, **100% character consistency**, realistic page-turning physics, and tactile silent paper mechanics (lift-the-flap windows, searchlights, clue pins, layer toggles, interactive dials).

The delivered `.html` works via double-click (`file://`) on desktop or iPad with no server required, and includes built-in `@media print` styling for browser **Print / Save as PDF**.

## Auto-Selection Router（AI 自动选型决策表）

When the user specifies a style or flip engine explicitly, honor their choice. Otherwise, automatically select the best-fit style from the topic, target age, and reading goal:

| Style ID | Visual Style | Auto-Select When Topic / Brief Matches | Best Age | Default Features | Reference Manual |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `papercut` | **剪纸科普风** (Layered SVG + Reusable Character Components) | 自然科普、人体/生物、地下/海洋/太空剖面、生活探索、奇幻冒险故事 | **6–10 岁** | 6–8 岁默认开启 `<ruby>` 逐字注音；翻翻页折纸窗 / 探照灯机关 | [style-papercut.md](./references/style-papercut.md) |
| `sketch` | **手绘手账风** (Rough.js Pencil/Marker Doodles + Ruled Notebook) | 校园幽默、侦探解谜、密室推理、成长日记、创意小实验 | **8–12 岁** | 内联 `Rough.js`；手绘地图红图钉线索收集 / 推理指认盖章 | [style-sketch.md](./references/style-sketch.md) |
| `atlas` | **复古博物风** (Mathematical Copperplate Engraving + Gold Foil) | 天文星空、历史地理、古诗词、动植物百科图鉴、神话传说、机械结构 | **7–12 岁** | 精密几何线描 + 普鲁士蓝金箔版画；图层透视开关 / 观测转盘 | [style-atlas.md](./references/style-atlas.md) |

- **Flip Engine Selection**:
  - Default: `curl` (`StPageFlip` realistic soft-page curl with corner drag + hard covers).
  - Switch to `hard3d` (CSS 3D hardcover / pop-up tilt) when the user asks for hard board-book turning, pop-up elevation, or ultra-minimal zero-canvas pages.
  - By default, the deliverable includes a compact `拟真卷页 / 立体硬翻` switcher in the header so readers can enjoy either feel; pass `--lock-engine` to hide it if the user prefers a locked reading UI.

## Workflow（5 步闭环创作流程）

### 1. Intake & Smart Style Routing
- Identify **topic**, **target age** (6–8 bridge book vs. 9–12 independent reading), and **page count** (default **8–12 even pages**: front cover + 3–5 double-page spreads + back cover; minimum 4 even pages).
- Choose `style` (`papercut` | `sketch` | `atlas`) and `engine` (`curl` | `hard3d`) using the Auto-Selection Router above.
- **Progressive Disclosure**: Read **only** [book-schema.md](./references/book-schema.md) plus the **one** matching style guide (`references/style-<id>.md`) before writing pages.

### 2. Story Bible & Spread Storyboard（先确认分镜，再精绘）
- Present a concise **10-line Storyboard Proposal** to the user (unless the user explicitly asked for one-shot auto-generation):
  - Selected style & reason + target age & pinyin setting.
  - Protagonist design (or visual anchor) that stays consistent across every page.
  - Spread-by-spread breakdown (left/right rhythm, page-turn reveal suspense, and 1–2 silent interactive paper mechanics).
- Once approved, proceed directly to production.

### 3. Craft the Book Content Spec (`book.json`)
- Author a structured `book.json` following [book-schema.md](./references/book-schema.md) and the selected style manual.
- **Keep illustrations genuinely rich, never sparse**:
  - For `papercut`, write reusable JS/Python generator functions (or consistent SVG groups) for recurring characters so proportions, colors, and outfits match 100% across spreads.
  - For `sketch`, populate `<svg data-rough="...">` canvases via `window.FlipbookRough.create(svgEl, seed)` inside `mountScript` using deterministic seeds.
  - For `atlas`, compute clean geometric rings, degree ticks, star coordinates, or curves mathematically rather than rough hand-approximations.
- **Text density by age**:
  - Ages 6–8: ~30–80 Chinese characters/page, spacious line-height, per-character `<ruby>` on harder words.
  - Ages 9–12: ~80–180 Chinese characters/page, dialogue callouts, margin facts, interactive clues/quizzes.

### 4. Validate & Build the Single-File Deliverable HTML
Run the bundled zero-dependency Python CLI (`scripts/build_book.py`):

```sh
# 1. Inspect available styles (optional)
uv run scripts/build_book.py list-styles

# 2. Validate structure, SVG balance, ruby syntax & interactive guards
uv run scripts/build_book.py validate --input ./work/book.json

# 3. Compile 100% offline standalone deliverable .html
uv run scripts/build_book.py build \
  --input ./work/book.json \
  --output ./my-picture-book.html
```

Optional flags for `build`:
- `--engine curl|hard3d` — override default flip physics.
- `--lock-engine` — hide the `拟真卷页 / 立体硬翻` switcher for an ultra-minimal header.
- `--mount-script ./mount.js` — supply the interactive JS hook from a separate file instead of embedding it inside `book.json`.

The builder automatically:
- Inlines `core.css` + **only** the selected style theme CSS.
- Inlines `page-flip.browser.js` only when `curl` or engine switching is enabled.
- Inlines `rough.js` only when `style == "sketch"` or `"needsRough": true`.
- Escapes `</script>` sequences safely and outputs a single self-contained `.html` file ready to double-click offline or share directly.

### 5. Visual Verification & Delivery
- Verify zero validation errors from `build_book.py validate`.
- If a browser preview tool is available, open the generated `.html` file and spot-check:
  - Cover badge vs. bottom text spacing (no corner overlap).
  - Interior spreads fit cleanly within `470×610` page bounds without clipping.
  - Clicking interactive flaps/pins/switches triggers their mechanic **without** flipping the book page.
- Deliver the final `.html` file path clearly and remind the user they can double-click it offline or use the built-in **打印 / PDF** button.

## Common Mistakes & Hard-Won Guardrails

1. **Missing `data-interactive` on buttons inside pages**: Without `data-interactive`, clicking a flap, map pin, or quiz option inside `StPageFlip` can accidentally trigger a page flip. Always add `data-interactive` to every interactive button inside a page, and call `e.stopPropagation()` in its click handler.
2. **Multi-character `<ruby>` grouping**: Writing `<ruby>盾构机<rt>dùngòujī</rt></ruby>` aligns unevenly across CJK browsers. Always annotate **one character per `<ruby>`**: `<ruby>盾<rt>dùn</rt></ruby><ruby>构<rt>gòu</rt></ruby><ruby>机<rt>jī</rt></ruby>`.
3. **Odd page counts**: Hardcover double-page books MUST have an **even** number of pages (Front Cover + pairs of Left/Right interior pages + Back Cover).
4. **Corner badge overlap on covers**: `.cover-turn-cue` sits in the bottom-right corner (`right: 18px; bottom: 18px`). Keep cover footer badges/labels on the bottom-left or leave ≥130px clearance on the bottom-right.
5. **Inline `onclick` handlers**: Never put inline `onclick="..."` in page HTML; bind all listeners inside `mountScript` using `rootEl.querySelectorAll(...)` and `addEventListener('click', ...)` so re-mounting between `curl` and `hard3d` engines works cleanly every time.
6. **Unbounded fixed heights overflowing `470×610` pages**: Always place primary artwork SVGs inside a flex child with `flex: 1 1 auto; min-height: 0;` and a proper `viewBox`, so pages scale crisply to fill large screens and never clip text or footers.
7. **Keep Back Covers product-grade, never technical boilerplate**: Treat every output as a real published children's book. On the Back Cover, show a warm story takeaway or recap badge and end with a single minimal credit line (`<div class="book-made-by">Made by kids-flipbook-maker Skills</div>`)—never clutter the back cover with developer/compilation technical notes.
