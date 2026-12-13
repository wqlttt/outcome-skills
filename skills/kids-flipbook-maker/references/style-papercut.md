# Style 1 Manual: 剪纸分层科普风 (`papercut`)

**Best For**: 6–10 岁儿童自然科普、人体探秘、地下/海洋/太空剖面、生态与生活探索绘本。

## 1. Visual Identity & Palette
- **Paper Surface**: Warm museum uncoated cream `#FAF6EE` (`className: "page-papercut"`).
- **Signature Earth & Nature Accents**:
  - Teal Accent: `#2F8F83` (headers, pills, badges, outfits)
  - Terracotta Soil / Warm Coral: `#C96A42` / `#B4532E`
  - Deep Slate Bedrock: `#2E3B4E` / `#222E40`
  - Ochre Gold Highlight: `#E5A93B` (helmets, stars, keyword underlines `.pc-highlight`)
  - Primary Ink: `#231F1A` (high ≥10:1 contrast on `#FAF6EE`)
- **Paper-Cut Depth Rule**: Never draw flat solid layers without depth. Overlap curved organic `<path>` bands from back to front and attach `filter="url(#cut-shadow-sm)"`, `url(#cut-shadow-md)`, or `url(#cut-shadow-lg)` to create unmistakable physical diorama layering.

## 2. 100% Character Consistency Recipe
Before writing pages, design 1–2 recurring protagonists (e.g., an explorer child + small animal companion) as **reusable SVG group templates** (identical palette, face radius, eyes, hat/prop geometry) varying only `transform="translate(x, y) scale(s)"` and arm/mouth pose (`standing`, `climbing`, `pointing`, `amazed`).
- If writing pages via a small Python/JS generator script that emits `book.json`, encapsulate each character in a pure function `render_protagonist(x, y, scale, pose)` so the character stays pixel-consistent on Cover and every spread.

## 3. Typography & Bridge-Book Pinyin (`<ruby>`)
- Enable `"supportsPinyin": true` for ages 6–8 (or 6–10 mixed science books).
- **Mandatory Per-Character Ruby Rule**: Wrap **each** character separately for clean alignment:
  ```html
  <!-- Correct -->
  <ruby>盾<rt>dùn</rt></ruby><ruby>构<rt>gòu</rt></ruby><ruby>机<rt>jī</rt></ruby>
  <!-- Avoid -->
  <ruby>盾构机<rt>dùngòujī</rt></ruby>
  ```
- Use `.pc-depth-pill` for chapter/zone badges, `.pc-heading` for playful headings, `.pc-body` for 30–90 char story blocks, and `.pc-fact-strip` for 3-column bite-sized numeric trivia.

## 4. Signature Silent Paper Mechanics

### A. Lift-the-Flap Paper Window (Built-in, Zero Custom JS Needed!)
```html
<div class="pc-flaps-row">
  <button type="button" class="paper-flap-btn" data-interactive data-flap aria-expanded="false">
    <div class="flap-card">
      <div class="flap-under pc-flap-under">
        <strong>揭开后的秘密标题</strong>
        隐藏在纸窗背后的趣味科普解释（30~50字）。
        <span class="flap-close-hint">点按可合上纸窗 ↩</span>
      </div>
      <div class="flap-cover pc-flap-cover is-teal">
        <span class="pc-flap-title"><span>掀开纸窗标题</span><span>↗</span></span>
        <span class="pc-flap-cue">点击翻开看看里面藏着什么</span>
      </div>
    </div>
  </button>
</div>
```
- Omit `is-teal` on `.pc-flap-cover` for the warm terracotta cover variant.

### B. Searchlight / X-Ray Reveal Mechanic
- Place dark-scene hidden details inside `<g class="pc-fossil-reveal">` (starts at `opacity: 0.14`) and light cone inside `<polygon class="pc-beam-cone" fill="url(#headlamp-beam)">` (starts at `opacity: 0`).
- Wrap the scene in `<div class="pc-scene-box" data-cave-stage>` and toggle `.pc-cave-lit` via a `.pc-lamp-btn` button (`data-interactive`) inside `mountScript`.

## 5. Layout Classes Reference
- Cover: `.page-papercut-cover`, `.pc-cover-wrap`, `.pc-cover-svg`, `.pc-cover-header`, `.pc-cover-title`, `.pc-cover-footer`, `.cover-turn-cue.pc-turn-cue`
- Interior: `.page-papercut`, `.page-canvas`, `.pc-scene-box` (`flex: 1 1 auto; min-height: 0;`), `.pc-scene-svg`, `.pc-fact-strip`, `.page-folio`
- Back cover: `.page-papercut-back`, `.colophon-box`
- Reference example: [examples/papercut-underground.json](../examples/papercut-underground.json)
