# Style 3 Manual: 复古博物版画风 (`atlas`)

**Best For**: 7–12 岁天文星空、历史地理、古诗词意境图鉴、动植物博物志、神话百科与精密结构剖析。

## 1. Visual Identity & Palette
- **Dark Cloth Hardcovers & Engraved Plates**: Deep Prussian Navy `#142136` / `#121D30` (`page-atlas-cover`, `page-atlas-plate`, `page-atlas-back`) paired with embossed metallic antique gold `url(#gold-foil)` / `#D4A94A` / `#EED596`.
- **Editorial Parchment Pages**: Archival ivory `#F5EFE2` (`page-atlas`), deep slate ink `#1D2430`, muted brass captions `#8E6928`.
- **Double-Ruled Museum Frame**: Wrap every page inside `.at-frame` (creates a double gold hairline border automatically via `::before`).
- **Contrast Rule on Dark Plates**: Set footer `.page-folio` on `.page-atlas-plate` explicitly to `style="color:#E2CFA0; opacity:0.95;"` for crisp readability against `#142136`.
- **Cover Corner Clearance**: Position `.cover-turn-cue` cleanly at `right:28px; bottom:26px;` inside the frame and keep cover footer text on the left side so nothing overlaps.

## 2. Mathematical Precision Engraving Recipes
Because there are no generated images, this style shines through **algorithmic geometric perfection**:
- **Astrolabe / Compass Degree Ticks**: Loop `deg` from `0` to `355` in steps of `5°` (major tick every `30°`, mid tick every `15°`), plotting polar coordinates `(cx + cos(rad)*r, cy + sin(rad)*r)`.
- **Celestial / Cartographic Grid**: Concentric dashed `<circle>` declination/latitude rings + hairline radial meridians at `opacity: 0.22`.
- **Exact Lunar Phase / Botanical / Scale Plates**: Compute SVG elliptical arcs (`A rx ry 0 ...`), magnitude dot scales, or geometric specimen wheels mathematically so the art reads like an authentic museum collector's plate.

## 3. Signature Silent Paper Mechanics

### A. Toggleable Overlay Plates (Constellations / Sightlines / Cross-Sections)
- Place revealable vector layers inside `<g class="at-constellation-lines">` and `<g class="at-polaris-guide">` inside a `[data-star-plate]` container.
- Add brass toggle buttons below the plate:
  ```html
  <div class="at-plate-toolbar">
    <button type="button" class="at-brass-btn" data-interactive data-star-lines aria-pressed="true">星官连线：开</button>
    <button type="button" class="at-brass-btn" data-interactive data-polaris-line aria-pressed="false">5 倍寻北线：关</button>
  </div>
  ```
- In `mountScript`, toggle `.at-show-lines` / `.at-show-polaris` on `[data-star-plate]` and update `aria-pressed` + button copy. (For non-astronomy books such as anatomy, architecture, or history maps, reuse these exact classes for e.g. `显示结构标注` / `显示路线轨迹`!)

### B. Interactive Brass Specimen / Phase Dial
- Render a circular brass observation window SVG containing a `<g data-moon-viewport>` target.
- Below it, render a 4-column grid (`.at-moon-grid`) of clickable `.at-moon-chip` stamp buttons (`data-interactive`) plus a `.at-moon-card` archival field note box.
- Clicking any stamp updates `<g data-moon-viewport>` SVG artwork and `.at-moon-card` text in place—ideal for moon phases, dinosaur eras, solar system planets, dynasty maps, or botanical life cycles!

## 4. Reference Example
- Full 6-page astronomical atlas example: [examples/atlas-star-map.json](../examples/atlas-star-map.json)
