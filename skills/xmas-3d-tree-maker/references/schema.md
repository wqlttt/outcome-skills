# `tree.json` Schema & Personalization Contract

Every interactive 3D Three.js Christmas Tree compiled by `scripts/build_tree.py` starts from a single UTF-8 JSON specification (`tree.json`).

---

## Top-Level Structure

```json
{
  "title": "致小鹿 · 2026 星光 3D 圣诞树",
  "style": "starlight",
  "shape": "tree",
  "mascot": "chubby-star",
  "spriteStyle": "cutout",
  "spriteCount": 42,
  "spriteScale": 1.0,
  "year": "2026",
  "recipient": "小鹿",
  "sender": "阿林",
  "monogram": "L&A",
  "caption": "这一树星光与偏爱，全都只为你亮起",
  "subtitle": "拖拽 360° 旋转 · 滚轮缩放 · 拖入任意图片即可一键换装",
  "bloomEnabled": true,
  "autoRotate": true,
  "giftMode": false,
  "heroSprites": [
    {
      "src": "./mascot.png",
      "caption": "今年最可爱的主角"
    }
  ],
  "memoryPhotos": [
    {
      "src": "./photos/winter-trip.jpg",
      "caption": "2026 初雪那天"
    }
  ],
  "letter": {
    "title": "亲爱的小鹿：",
    "date": "2026 年 12 月 24 日 · 平安夜",
    "paragraphs": [
      "把这一年最闪亮的小瞬间，都缠进这棵会旋转的星光圣诞树里送给你。",
      "点击底部的形态按钮，可以让整棵树化作爱心、银河星云或旋转星环；你也可以随时把喜欢的表情包或合照拖进来，换成只属于你的圣诞树。"
    ],
    "closing": "愿新的一年，岁岁有星光，事事皆欢喜。",
    "signOff": "永远偏爱你的"
  }
}
```

---

## Field Reference

| Field | Required | Type | Default | Description |
| :--- | :---: | :--- | :--- | :--- |
| `title` | Yes | `string` | — | Browser `<title>` and accessibility label. |
| `style` | Yes | `"starlight" \| "aurora" \| "sakura" \| "emerald" \| "nebula" \| "crimson"` | `"starlight"` | 3D lighting, spiral particle palette, pedestal rings, crystal tint, and HUD accent theme. |
| `shape` | No | `"tree" \| "heart" \| "nebula" \| "carousel" \| "spiral"` | `"tree"` | Initial 3D morph formation for all 4,400+ particles, hero sprites, photo tiles, baubles, and crystals. |
| `mascot` | No | `"chubby-star" \| "ginger-cat" \| "snow-bear" \| "star-bunny"` | `"chubby-star"` | Built-in zero-external-asset procedural character used when `heroSprites` is empty. |
| `spriteStyle` | No | `"cutout" \| "remove-bg" \| "badge" \| "polaroid"` | `"cutout"` | Live GPU-canvas framing & cutout treatment for `heroSprites`: raw transparent cutout, smart flood-fill white-background removal, glowing crystal badge, or luminous Polaroid card. |
| `spriteCount` | No | `integer` (`18`–`56`) | `42` | Number of hero character / photo sprites spiraling around the 3D tree. |
| `spriteScale` | No | `number` (`0.65`–`1.45`) | `1.0` | Global visual scale multiplier for spiraling hero sprites. |
| `bgTolerance` | No | `integer` (`20`–`110`) | `52` | Client-side edge flood-fill color tolerance for `remove-bg` white/solid background removal. |
| `stickerGlow` | No | `boolean` | `true` | Draws a crisp luminous theme-colored outer contour halo hugging transparent cutout sprites so they pop cleanly against the midnight cosmos. |
| `topperPhoto` | No | `string` (path or data URI) | `""` | Optional C-position portrait/couple photo inlaid as a circular crystal medallion inside the 3-ring apex crown star (and floating at the exact center of the 3D Heart / Saturn Carousel morphs!). |
| `customAccent` | No | `string` (`#RRGGBB` or `""`) | `""` | Optional custom hex accent color overriding the theme's primary luminous glow. |
| `year` | No | `string` | `"2026"` | Year stamp printed in the secret letter and exported keepsake PNG card. |
| `recipient` | Yes | `string` | — | Recipient name (`data-slot="recipient"`). |
| `sender` | Yes | `string` | — | Sender name (`data-slot="sender"`). |
| `monogram` | No | `string` (1–4 chars) | First char of `recipient` | Emblem monogram shown inside the letter seal and exported PNG card. |
| `caption` | No | `string` | `"Merry Christmas · 愿这棵星光树只为你闪烁"` | Primary top-left floating luminous copywriting banner (`data-slot="caption"`). |
| `captions` | No | `string[]` (1–8 lines) | `[caption]` | Optional multi-quote list that smoothly cross-fades every 5.2 seconds in the top floating banner (editable line-by-line in Studio). |
| `subtitle` | No | `string` | Interaction hint | Subtle guide caption beneath the top copywriting or HUD. |
| `bloomEnabled` | No | `boolean` | `true` | Enables calibrated Three.js `UnrealBloomPass` post-processing glow (gracefully falls back to standard WebGL rendering if unsupported). |
| `autoRotate` | No | `boolean` | `true` | Whether `OrbitControls` gently orbits the 3D scene automatically. |
| `giftMode` | No | `boolean` | `false` | When `true`, hides the top-bar `换图工坊` studio button for clean recipient gifting (reopenable via `?edit=1`). |
| `heroSprites` | No | `Array<string \| SpriteItem>` | `[]` | One or more local image paths or `data:image/...` URIs replacing the spiraling mascots on the tree. Single image repeats across all `spriteCount` slots (viral meme/mascot tree style); multiple images cycle harmoniously across the spiral. PNG alpha transparency AND **animated GIF multi-frame playback** are automatically preserved! |
| `memoryPhotos` | No | `Array<string \| SpriteItem>` | `[]` | Optional up to 16 memory photos displayed in the glowing miniature frames interspersed throughout the tree spiral. Clicking any tile opens a luminous memory lightbox. |
| `letter` | Yes | `LetterObject` | — | Heartfelt holiday note displayed in the native `<dialog>` envelope modal. |

### `SpriteItem` Object

```json
{
  "src": "./mascot.png",
  "caption": "傲娇抱臂小黄崽"
}
```
A plain string path or `data:image/...` URI is also accepted and automatically normalized to `{ "src": "...", "caption": "" }`.

### `LetterObject` Fields

| Field | Required | Type | Description |
| :--- | :---: | :--- | :--- |
| `title` | No | `string` | Salutation line (defaults to `"亲爱的{recipient}："`). |
| `date` | No | `string` | Date / winter night stamp (`data-slot="letterDate"`). |
| `paragraphs` | Yes | `string[]` | 1–6 warm, plain-text paragraphs rendered safely via `textContent`. |
| `closing` | No | `string` | Blessing closing line (`data-slot="letterClosing"`). |
| `signOff` | No | `string` | Short signature prefix before `sender`. |

---

## Built-in Color Themes (`style`)

| Style ID | Name | Sky & Mood | Particle Ribbons & Crystals |
| :--- | :--- | :--- | :--- |
| `starlight` *(default)* | **星辉流金** (Starlight Champagne) | Deep midnight indigo cosmos | Champagne gold & silver-white spiral ribbons, ice-cyan faceted diamonds, pearl baubles |
| `aurora` | **极光冰蓝** (Polar Aurora) | Arctic twilight obsidian | Glacial cyan, mint-emerald & sky-blue aurora ribbons, frost diamonds, silver pearls |
| `sakura` | **粉雪玫瑰** (Rose Quartz Snow) | Velvet plum midnight | Rose-gold, blush pink & warm ivory ribbons, rose-quartz crystals, champagne pearls |
| `emerald` | **翡翠森夜** (Emerald Pines) | Deep pine night | Luminous emerald, warm fairy-gold & ruby highlights, gold-trimmed ornaments |
| `nebula` | **星云幻紫** (Cosmic Nebula) | Deep violet cosmos | Electric lavender, magenta & cyan stardust spirals, amethyst crystals |
| `crimson` | **炽金圣诞** (Festive Crimson) | Midnight hearth burgundy | Warm candlelight gold, festive crimson & ivory ribbons, ruby & gold baubles |

---

## Built-in 3D Morph Formations (`shape`)

| Shape ID | Name | Visual Geometry |
| :--- | :--- | :--- |
| `tree` *(default)* | **星光圣诞树** | Classic conical spiral tree with luminous central trunk, 3 intertwined stardust ribbons, glowing pedestal rings, and orbital apex star. |
| `heart` | **3D 立体爱心** | Parametric 3D volumetric glowing heart composed of swirling particles with character/photo sprites orbiting the heart silhouette. |
| `nebula` | **宇宙星云散开** | Wide floating 3D cosmic nebula scatter (like the iconic "open palm" gesture explosion!) — ideal for inspecting individual photos in 3D space. |
| `carousel` | **星环旋转木马** | Multi-tiered floating orbital ring / Saturn halo revolving around the central radiant star, presenting every photo face-on. |
| `spiral` | **银河双螺旋** | Dramatic ascending twin-helix stardust vortex tower wrapping around the luminous central pillar. |

---

## Built-in Original Procedural Mascots (`mascot`)

| Mascot ID | Name | Look & Feel |
| :--- | :--- | :--- |
| `chubby-star` *(default)* | **抱臂小黄崽** | Plump golden-amber pear-shaped buddy with rosy cheeks, confident crossed arms, warm 3D shading & starry belly sparkles — instant viral meme-tree charm out of the box. |
| `ginger-cat` | **围巾小橘猫** | Cozy plump winter ginger cat wearing a crimson scarf & mini Santa hat. |
| `snow-bear` | **礼盒小雪熊** | Fluffy polar bear cub hugging a golden-ribbon gift box. |
| `star-bunny` | **星光垂耳兔** | Soft cream-gold bunny with glowing star-tipped ears and warm blush. |

---

## Live Personalization, Image Studio & Self-Cloning Export

### 1. URL Query Parameters
```text
demo.html?to=小鹿&from=阿林&monogram=L&theme=aurora&shape=heart&caption=圣诞快乐&spriteStyle=remove-bg&edit=1
```
Supported keys: `to`/`recipient`, `from`/`sender`, `monogram`, `theme`/`style`, `shape`, `mascot`, `spriteStyle`, `caption`, `edit=1`.

### 2. Cross-Window `postMessage` API
```js
iframe.contentWindow.postMessage({
  type: 'xmas-personalize',
  recipient: '小鹿',
  sender: '阿林',
  monogram: 'L&A',
  theme: 'aurora',
  shape: 'tree',
  caption: '愿这一树星光，都为你亮起'
}, '*');
```

### 3. In-Page Drag-and-Drop & Studio Self-Cloning Export
- **Zero-friction replacement**: Drop any PNG/JPG/WebP file directly onto the 3D canvas to replace the spiraling tree sprites immediately!
- **Studio (`<dialog id="studio-dialog" closedby="any">`)**: Upload single or multiple hero sprites, switch cutout framing (`cutout` / `remove-bg` / `badge` / `polaroid`), adjust sprite count & scale, add memory photos with captions, customize copywriting & letter, and export a 100% standalone offline `.html` file via `PRISTINE_HTML` config anchor replacement (`/*__TREE_CONFIG_START__*/.../*__TREE_CONFIG_END__*/`).
