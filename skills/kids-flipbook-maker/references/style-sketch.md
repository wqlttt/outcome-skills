# Style 2 Manual: 手绘涂鸦手账风 (`sketch`)

**Best For**: 8–12 岁校园幽默故事、侦探解谜、密室推理、成长手账、趣味科学实验日记。

## 1. Visual Identity & Palette
- **Cover Surface**: Kraft composition notebook cover `#C9A97E` with dark cloth spine tape (`className: "is-cover page-sketch-cover"`), taped cream title label (`.sk-cover-label`, `.sk-tape`), and red rubber stamp (`.sk-red-stamp`).
- **Interior Paper**: Warm ruled loose-leaf notebook `#FCF9F0` with red margin rule and 24px blue lines (`className: "page-sketch"`), accented by decorative punch holes `.sk-binder-holes.is-left` (on left pages) / `.sk-binder-holes.is-right` (on right pages).
- **Pen & Highlighter Palette**:
  - Graphite Pencil Ink: `#2B2D34`
  - Red Correction Pen / Stamp: `#D94136` / `#C7352B` (`.sk-red-note`)
  - Yellow Highlighter Swipe: `.sk-marker`
  - Teal Gel-Pen: `#0F766E`
  - Titled Sticky Notes: `.sk-sticky.is-yellow` / `.is-pink` / `.is-mint`

## 2. Rough.js Hand-Drawn Illustration Recipe
Setting `"style": "sketch"` automatically bundles `rough.js` offline and exposes `window.FlipbookRough.create(svgEl, baseSeed)`.
1. Put empty sized `<svg class="sk-rough-svg" data-rough="scene-name" viewBox="0 0 400 320" role="img" aria-label="..."></svg>` inside page HTML.
2. In `mountScript`, render sketches deterministically using fixed seeds (so switching engines or resizing redraws identical strokes):
```js
const svg = rootEl.querySelector('[data-rough="map"]');
if (svg) {
  const rc = window.FlipbookRough.create(svg, 303);
  rc.rect(8, 8, 384, 304, { stroke: '#2B2D34', strokeWidth: 1.8, roughness: 1.5 });
  rc.rect(36, 36, 108, 82, { fill: '#F9E1C2', fillStyle: 'hachure', hachureGap: 7 });
  rc.path('M 142 74 Q 204 128 214 190', { stroke: '#0F766E', strokeLineDash: [6, 5] });
  rc.text(54, 136, '老钟楼', { 'font-size': '13', 'font-weight': '800', fill: '#2B2D34' });
}
```
- **Supported `rc` methods**: `rect`, `circle`, `ellipse`, `line`, `polygon`, `path`, `curve`, `text`.
- **Protagonist Doodle Reuse**: Write a small `drawHero(rc, cx, cy, scale)` helper at the top of `mountScript` and call it on Cover, Diary Portrait, and Finale strip so the protagonist doodle stays consistent across spreads.
- **Anti-Overlap Rule for Map Pins**: Place interactive `.sk-pin-btn` pins at corners/edges of Rough.js boxes (e.g., top-right corner of a building) and position the SVG building `<text>` label below the pin so pins never cover text!

## 3. Signature Silent Paper Mechanics

### A. Interactive Map Clue Pins (`0 / N` Collector)
- Wrap `<svg data-rough="map">` inside `<div class="sk-map-wrap">`.
- Overlay `<button type="button" class="sk-pin-btn anim-pulse-pin" data-interactive data-pin="1" style="left: 24%; top: 24%;">1</button>`.
- In `mountScript`, track clicked pins in a `Set()`, add `.is-found` (turns red pin to teal), update `[data-clue-counter]`, and populate `.sk-clue-box` with forensic notes.

### B. Detective Verdict / Choice Stamp Card
- Present 3 `.sk-suspect-btn` buttons (`data-interactive data-verdict="..."`).
- On click in `mountScript`: correct answer adds `.is-correct` and stamps `<span class="sk-solved-seal">案件告破 · 推理满分</span>`; wrong choices add `.is-wrong` and show a playful in-character hint encouraging kids to re-examine clues!

## 4. Padding & Spine Clearance
- Left interior pages: `style="padding: 20px 22px 18px 44px;"` + `.sk-binder-holes.is-left` (leaves room for punched holes on outer left edge).
- Right interior pages: `style="padding: 20px 44px 18px 22px;"` + `.sk-binder-holes.is-right`.
- Reference example: [examples/sketch-missing-bell.json](../examples/sketch-missing-bell.json)
