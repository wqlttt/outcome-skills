# `book.json` Schema & Runtime Contract

Every book built by `scripts/build_book.py` starts from a single UTF-8 JSON file (`book.json`).

## Top-Level Fields

```json
{
  "title": "《地下 100 米的秘密》",
  "style": "papercut",
  "ageRange": "6–10 岁",
  "ageBadge": "6–10 岁 · 剪纸科普风",
  "engine": "curl",
  "allowEngineSwitch": true,
  "supportsPinyin": true,
  "needsRough": false,
  "hint": "拖拽书角或按 ← → 翻页 · 试试点开页内纸面机关",
  "customCss": "",
  "customSvgDefs": "",
  "mountScript": "",
  "pages": [
    {
      "density": "hard",
      "className": "is-cover page-papercut-cover",
      "noGrain": true,
      "label": "封面：地下 100 米的秘密",
      "html": "<div class=\"pc-cover-wrap\">...</div>"
    }
  ]
}
```

### Field Reference

| Field | Required | Type | Notes |
| :--- | :---: | :--- | :--- |
| `title` | Yes | `string` | Displayed in `<title>` and reader header. |
| `style` | Yes | `"papercut" \| "sketch" \| "atlas"` | Selects theme CSS and default asset bundle. |
| `pages` | Yes | `Page[]` | **Even count ≥ 4**: `[FrontCover, L1, R1, ..., BackCover]`. |
| `ageRange` | No | `string` | e.g. `"6–10 岁"`, `"8–12 岁"`. |
| `ageBadge` | No | `string` | Compact badge next to book title in header. |
| `engine` | No | `"curl" \| "hard3d"` | Defaults to `"curl"` (StPageFlip). |
| `allowEngineSwitch` | No | `boolean` | Default `true`. Set `false` (or `--lock-engine`) for single-engine UI. |
| `supportsPinyin` | No | `boolean` | Shows the header `注音` toggle button when `true`. |
| `needsRough` | No | `boolean` | Auto-`true` for `"sketch"`. Forces bundling `rough.js` for any other style if needed. |
| `hint` | No | `string` | Footer interaction tip shown to young readers. |
| `customCss` | No | `string` | Extra book-specific CSS appended inside `<style>`. |
| `customSvgDefs` | No | `string` | Extra `<linearGradient>` / `<pattern>` / `<clipPath>` injected inside global `<defs>`. |
| `mountScript` | No | `string` | JS snippet executed with `rootEl` in scope every time the book mounts or switches flip engine. |

## Page Object Structure

```json
{
  "density": "soft",
  "className": "page-papercut",
  "noGrain": false,
  "label": "第 2 页：标题",
  "html": "<div class=\"page-canvas\">...</div>"
}
```

- Logical single-page design canvas is **`470px × 610px`** (the standalone shell automatically scales each page proportionally via `--book-scale` to fill desktop/iPad viewports crisply without reflowing layouts).
- **Back Cover signature**: Keep back covers clean and publication-ready (warm takeaway or story recap) with a single subtle credit line `<div class="book-made-by">Made by kids-flipbook-maker Skills</div>` instead of technical developer notes.
- `density`: `"hard"` for `pages[0]` (front cover) and `pages[N-1]` (back cover); `"soft"` for all interior pages.
- `className`:
  - Front cover MUST include `is-cover` + style cover class (`page-papercut-cover` / `page-sketch-cover` / `page-atlas-cover`).
  - Back cover MUST include `is-back-cover` + style back class (`page-papercut-back` / `page-sketch-back` / `page-atlas-back`).
  - Interior pages use `page-papercut`, `page-sketch`, `page-atlas`, or `page-atlas-plate`.
- `noGrain`: set `true` on dark/saturated covers or deep-blue star plates; leave `false` on paper interior pages to apply subtle uncoated paper grain.

## Interactive Mechanics & `mountScript` Contract

1. **Built-in automatic mechanic**: Any `<button data-interactive data-flap aria-expanded="false">` using `.flap-card` / `.flap-under` / `.flap-cover` is automatically wired by the shell—no custom JS required!
2. **Custom mechanics**: Inside `mountScript`, `rootEl` points to the current mounted book DOM root.
   - Always query inside `rootEl` (`rootEl.querySelector(...)`, never `document.getElementById(...)`) so switching between `curl` and `hard3d` cleanly rebinds all interactions.
   - Always attach `data-interactive` on every interactive `<button>` inside a page and call `e.stopPropagation()` inside its `click` listener.
   - When `rough.js` is bundled (`style: "sketch"` or `needsRough: true`), call `const rc = window.FlipbookRough.create(svgEl, seed)` to draw deterministic sketchy shapes.

## Shared Global SVG Filters Available in Every Book

You can reference these IDs from any `<svg>` on any page without redefining them:
- `filter="url(#paper-grain)"` — fine paper fiber texture
- `filter="url(#cut-shadow-sm)"`, `filter="url(#cut-shadow-md)"`, `filter="url(#cut-shadow-lg)"` — physical paper-cut shadows
- `fill="url(#gold-foil)"` — metallic antique gold gradient
- `fill="url(#headlamp-beam)"` — warm yellow searchlight cone
- `fill="url(#cave-water)"` — turquoise water gradient
