# `globe.json` Schema & Personalization Contract

Every interactive snow globe compiled by `scripts/build_globe.py` starts from a single UTF-8 JSON specification (`globe.json`).

---

## Top-Level Structure

```json
{
  "title": "致小鹿 · 2026 雪夜水晶球",
  "style": "brass",
  "scene": "photo-frame",
  "year": "2026",
  "recipient": "小鹿",
  "sender": "阿林",
  "monogram": "L",
  "plaqueText": "致小鹿 · 2026 雪夜",
  "subtitle": "摇一摇，让这个冬天的第一场雪落在相框与松枝上",
  "postcardGreeting": "Merry Christmas & Warm Winter",
  "postcardQuote": "愿壁炉常暖，雪夜有光，来年山海相逢。",
  "initialLightsOn": true,
  "snowDensity": 240,
  "globePhoto": "./photos/us-winter.jpg",
  "globePhotoPosition": "50% 22%",
  "letterPhoto": "./photos/cocoa-night.jpg",
  "letterPhotoCaption": "2026 冬日合照",
  "letterPhotoBackNote": "那天窗外飘着细雪，你说这是今年最暖的一晚。",
  "photoFilter": "warm-film",
  "giftMode": false,
  "letter": {
    "title": "亲爱的小鹿：",
    "date": "2026 年 12 月 24 日 · 雪夜",
    "paragraphs": [
      "把这一年最安静的一场雪，收进这只黄铜玻璃球里送给你。",
      "如果你觉得夜色有点凉，就拨开底座上的暖灯开关；如果想听见冬天的声音，就拧动发条，让《平安夜》慢慢响起来。"
    ],
    "closing": "愿你岁岁常欢愉，灯火常明。",
    "signOff": "永远惦记你的"
  }
}
```

---

## Field Reference

| Field | Required | Type | Default | Description |
| :--- | :---: | :--- | :--- | :--- |
| `title` | Yes | `string` | — | Browser `<title>` and accessibility label. |
| `style` | Yes | `"brass" \| "felt" \| "aurora"` | `"brass"` | Visual theme controlling pedestal wood, metal hardware, sky palette, glass tint, aurora, and velvet drawer lining. |
| `scene` | No | `"cabin" \| "street" \| "study" \| "photo-frame"` | `"cabin"` (or `"photo-frame"` when `globePhoto`/`--photo` is supplied without explicit `scene`) | Miniature SVG diorama inside the glass dome. |
| `year` | No | `string` | `"2026"` | Holiday year displayed on plaque fallback, instant photo stamp, and exported PNG postcard. |
| `recipient` | Yes | `string` | — | Recipient name (`data-slot="recipient"`). Displayed in drawer letter, plaque fallback, and postcard dedication. |
| `sender` | Yes | `string` | — | Sender name (`data-slot="sender"`). Displayed in drawer sign-off and postcard signature. |
| `monogram` | No | `string` (1–3 chars) | First char of `recipient` | Embossed inside the wax seal (`data-slot="monogram"`), brass collar jewel, and postcard seal. |
| `plaqueText` | No | `string` | `"致{recipient} · {year} 雪夜"` | Engraved text on the front brushed-brass nameplate (`data-slot="plaqueText"`). Recommended ≤ 20 characters. |
| `subtitle` | No | `string` | Short poetic caption | Delicate whisper line below the header / interaction hint. |
| `postcardGreeting` | No | `string` | `"Merry Christmas"` | English or bilingual festive headline printed on the exported PNG postcard. |
| `postcardQuote` | No | `string` | First line of `letter.closing` | One-line blessing printed beneath the snow globe on the exported PNG postcard. |
| `initialLightsOn` | No | `boolean` | `true` | Initial state of the warm fireplace/window/frame-backlight switch (`壁炉灯火`). |
| `snowDensity` | No | `integer` (`120`–`360`) | `240` | Total physical snow + glitter particle count inside the spherical canvas physics engine. |
| `globePhoto` | No | `string` (local path or `data:image/...`) | `""` | Photo embedded inside the arched antique-brass keepsake frame in `photo-frame` scene (and rendered in offline PNG postcards). Compressed at build time to `≤960px` JPEG q82 with EXIF stripped. |
| `globePhotoPosition` | No | `string` (CSS position) | `"50% 22%"` | Crop anchor inside the brass arch frame to preserve faces (presets in Studio: `"50% 22%"` 保人脸偏上 / `"50% 50%"` 居中 / `"50% 78%"` 偏下). |
| `letterPhoto` | No | `string` (local path or `data:image/...`) | `""` | Independent optional photo fastened with a brass paperclip inside the velvet secret drawer letter. Clicking flips it 180° in 3D. |
| `letterPhotoCaption` | No | `string` | `"{year} 冬日合照"` | Short caption printed on the bottom margin of the velvet drawer instant photo (`data-slot="letterPhotoCaption"`). |
| `letterPhotoBackNote` | No | `string` | `""` | Secret hidden message revealed on the ruled photographic back when clicking to flip the drawer photo (`data-slot="letterPhotoBackNote"`). |
| `photoFilter` | No | `"warm-film" \| "polaroid" \| "original"` | `"warm-film"` | Color grading treatment applied to both `globePhoto` (live SVG + exported PNG) and `letterPhoto`. |
| `giftMode` | No | `boolean` | `false` | When `true`, hides the top-bar `📷 上传照片` studio button for a clean recipient gifting experience (still reopenable via `?edit=1`). |
| `letter` | Yes | `LetterObject` | — | Secret keepsake letter revealed inside the velvet drawer (`<dialog>`). |

### `LetterObject` Fields

| Field | Required | Type | Description |
| :--- | :---: | :--- | :--- |
| `title` | No | `string` | Optional salutation override. Defaults to `"亲爱的{recipient}："` (dynamically stays synced with `recipient` when live-personalized). |
| `date` | No | `string` | Date / location stamp in footer of the folded cotton letter (`data-slot="letterDate"`). |
| `paragraphs` | Yes | `string[]` | 1–6 warm, concise paragraphs (`data-slot="letterBody"`). Plain text only (rendered safely via `textContent`). |
| `closing` | No | `string` | Final blessing line above the signature (`data-slot="letterClosing"`). |
| `signOff` | No | `string` | Short prefix before `sender` (e.g., `"来自"` / `"永远惦记你的"`). |

---

## Built-in Visual Themes (`style`)

| Style ID | Name | Base & Hardware | Sky & Atmosphere | Velvet Drawer Lining |
| :--- | :--- | :--- | :--- | :--- |
| `brass` | **古典黄铜玻璃球** (Antique Brass) | Deep mahogany wood + brushed antique brass (`#d4a84f`) | Midnight ink sky (`#0c1728`) + warm amber window glow (`#ffcf70`) | Deep burgundy velvet + crimson wax seal |
| `felt` | **北欧温暖毛毡童话球** (Nordic Birch & Felt) | Pale Scandinavian birch + rose-champagne brass + crimson trim | Soft twilight blueberry (`#2b3a55`) + warm peach candle glow | Pine-sage stitched felt + warm berry wax seal |
| `aurora` | **极光午夜星辉球** (Polar Aurora) | Ebonized slate base + brushed silver-champagne (`#cfd8e3`) | Polar night (`#07111f`) + sweeping emerald-violet aurora ribbons | Midnight indigo velvet + silver-foil seal |

---

## Built-in Miniature Diorama Scenes (`scene`)

| Scene ID | Name | Miniature Details Inside the Dome |
| :--- | :--- | :--- |
| `cabin` | **雪山暖灯木屋** (Alpine Cabin) | Timber log cabin, stone chimney with curling smoke, frosted pitched roof & icicles, glowing paned windows, wreath door & porch lantern, curled ginger cat on porch steps, snow-laden pines with twinkling fairy lights, wooden fence, crimson-scarf snowman. |
| `street` | **冬夜欧式街角** (Old-Town Corner) | Half-timbered winter bakery & bookshop corner, ornate Victorian streetlamp with glowing cone, cobblestone snow lane, red vintage postbox, glowing bay shop windows, wrought-iron balcony garlands, windowsill cat. |
| `study` | **暖灯书桌与猫** (Attic Study & Cat) | Frost-rimmed arched attic window showing snowy pines & moon, oak study desk with green-shaded brass banker's lamp, stacked books, inkwell & steaming cocoa mug, tabletop mini Christmas fir, curled sleeping cat by the warm light. |
| `photo-frame` | **复古黄铜相框雪景球** (Brass Photo Frame Globe) | Sculpted antique-brass arched keepsake frame with holly-berry finial, warm backlight halo (toggled via fireplace light switch), face-preserving photo aperture (`globePhoto`) or embossed empty placeholder, draped plinth fairy lights, flanking snow-laden pines, tiny wrapped gift parcel, crimson-scarf snowman, and 240+ physical snowflakes swirling across the portrait. |

---

## Build-Time Photo CLI & Compression Pipeline

`scripts/build_globe.py build` accepts:
- `--photo <path>`: sets `globePhoto` and auto-switches `scene` to `photo-frame` unless `--scene` is explicitly supplied.
- `--letter-photo <path>`: sets `letterPhoto` (brass-paperclipped inside the velvet drawer).
- `--photo-filter warm-film|polaroid|original`: sets color grading filter.
- `--gift-mode`: sets `giftMode: true` (hides top-bar upload studio button).

Compression (`embed_photo`, max `960px` long edge, JPEG quality `82`, zero third-party deps):
1. macOS `sips` (applies EXIF orientation into pixels, resizes without upscaling, encodes JPEG, then pure-Python JPEG segment filter strips all EXIF/XMP/IPTC/comment metadata).
2. `PIL.Image` fallback (applies `ImageOps.exif_transpose`, resizes with `thumbnail`, exports EXIF-free JPEG).
3. Raw base64 fallback (strips JPEG EXIF if JPEG).

---

## Live Personalization, Photo Studio & Self-Cloning Export

### 1. URL Query Parameters (Applied on Page Load)
```text
demo.html?to=小鹿&from=阿林&monogram=L&theme=aurora&scene=photo-frame&photoFilter=warm-film&edit=1
```
Supported query keys:
- `to` / `recipient`: updates `recipient`, drawer salutation, brass plaque (unless `plaque` is also explicitly supplied), and postcard dedication.
- `from` / `sender`: updates `sender` in the drawer signature and postcard.
- `monogram`: updates the wax-seal & collar monogram (`1–3` chars).
- `plaque` / `plaqueText`: overrides the engraved brass nameplate text directly.
- `theme` / `style`: switches live theme (`brass` | `felt` | `aurora`).
- `scene`: switches miniature diorama (`cabin` | `street` | `study` | `photo-frame`).
- `photoFilter` / `filter`: switches photo color grading (`warm-film` | `polaroid` | `original`).
- `edit=1`: overrides `giftMode: true` to reveal the `📷 上传照片` Photo Studio button.

### 2. Cross-Window `postMessage` API
```js
iframe.contentWindow.postMessage(
  {
    type: 'xmas-personalize',
    recipient: '小鹿',
    sender: '阿林',
    monogram: 'L',
    plaqueText: '致小鹿 · 2026 雪夜',
    theme: 'aurora',
    scene: 'photo-frame',
    photoFilter: 'warm-film'
  },
  '*'
);
```

### 3. In-Page Photo Upload Studio & Pristine Self-Cloning HTML Export
- On page load, before any runtime DOM mutations, the script captures `PRISTINE_HTML`.
- Users click `📷 上传照片` to open `<dialog id="photo-studio-dialog" closedby="any">`, upload photos into Slot 1 (`globePhoto`) and/or Slot 2 (`letterPhoto`), edit names/plaque/captions/back note, switch scene/filter/crop focus, and download:
  - **`🎁 导出纯净送礼 HTML`** (`giftMode: true`)
  - **`🛠️ 导出可继续编辑 HTML`** (`giftMode: false`)
- Export swaps ONLY the delimited `INITIAL_CONFIG` JSON block, `<html data-...>` attributes, and `<title>` inside `PRISTINE_HTML`, guaranteeing clean, lossless, multi-generation standalone HTML clones.
