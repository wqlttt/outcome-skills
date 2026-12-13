---
name: xmas-popup-card-maker
description: >-
  Create zero-image-generation, 100% offline, museum-grade interactive 3D
  Christmas pop-up cards with a wax-sealed envelope opening, real CSS 3D
  kirigami folding angle control, 6 interactive glowing memory ornaments
  (supporting embedded personal photos & an in-page offline photo upload studio
  with one-click self-cloning HTML export), and a hand-cranked Web Audio
  mechanical music box. Automatically selects the best theme (victorian
  gold-foil papercut, nordic woodcut snow, or warm gingerbread cocoa) from
  recipient, relationship, and tone—or honors explicit user preference—and
  compiles a single double-click deliverable .html file with live
  personalization and print keepsake support. Use when the user asks to create
  a Christmas card, holiday e-card, 3D pop-up greeting card, photo Christmas
  card, interactive music-box card, or personalized winter keepsake HTML
  without image generation.
---

# Xmas Pop-Up Card Maker（零生图 3D 圣诞立体贺卡与手摇八音盒生成器）

## Overview

Turn any recipient, relationship story, or holiday wish into a **single, self-contained, 100% offline `.html` keepsake**—combining:
1. **Stage 1 · 拆封仪式（Sealed Luxury Envelope）**：带有冬日邮戳、收件人手写体题字与 3D 烫金火漆印章的质感信封，点击敲开火漆（合成清脆碎裂音效）后翻开封口、抽出精装立体卡。
2. **Stage 2 · 真 CSS 3D 立体纸艺贺卡（Interactive Pop-Up Card）**：支持 `0°`（合拢烫金封面）至 `180°`（完全摊平）自由拖拽或一键展开至 `155°` 黄金立体视角；内部多层剪纸圣诞树、雪夜木屋、星月远山与礼盒随开合角真实折叠与立起；树上 6 颗可点亮的记忆彩灯支持挂载专属玻璃相片彩球，点击弹出原生 `<dialog>` 和纸胶带复古老照片回忆卡，集齐全部 6 颗点亮树顶金星。
3. **Stage 3 · 纯 Web Audio 机械手摇八音盒（Hand-Cranked Music Box）**：支持围绕圆心拖拽手摇曲柄、按住手摇或一键“自动上发条 20s”，黄铜齿轮、带针滚筒与金属音梳实时联动振动，合成清澈空灵的金属音片旋律（内置《铃儿响叮当》/《祝你圣诞快乐》双曲切换），停摇时凭物理角动量自然减速。
4. **In-Page Photo Studio & One-Click Self-Cloning Export（离线照片工坊与纯净送礼打包）**：支持构建期 `--photos-dir` 批量压缩内嵌真实合影，也支持打开单文件 HTML 后点击右上角「📷 上传照片」离线批量导入照片（Canvas 自动缩至 ≤960px、JPEG 0.82 压缩并剥离全部 EXIF 隐私信息）、选择「暖冬胶片 / 复古拍立得 / 原色通透」滤镜与人像焦点裁剪，一键导出 **🎁 纯净送礼版 HTML**（隐藏编辑按钮，打开即见完整未拆封火漆信封）或 **🛠️ 可继续编辑版 HTML**。

Zero external CDNs, zero web fonts, zero image generation models, zero third-party Python dependencies. Double-click `file://` ready on desktop or iPad, with built-in `@media print` commemorative print sheet.

## Auto-Selection Router（AI 自动主题选型表）

When the user specifies a theme explicitly, honor their choice. Otherwise, auto-select the best visual theme from the recipient, relationship, and aesthetic vibe:

| Theme ID | Visual Style | Palette Signature | Auto-Select When Brief Matches | Default Atmosphere |
| :--- | :--- | :--- | :--- | :--- |
| `victorian` | **维多利亚深绿烫金剪纸** | `#0d261f` 松绿 · `#8c1d28` 绯红 · `#e8c574` 古典金箔 · 棉纸奶白 | 恋人/伴侣、重要挚友、典雅高级礼赠、古典仪式感、复古奢华圣诞（默认首选） | `hearth`（壁炉暖夜） |
| `nordic` | **北欧雪白木刻版画** | `#18293a` 峡湾夜蓝 · `#f6f4ef` 雪白版画纸 · `#c94132` 浆果红 · `#2e5c4c` 云杉绿 | 极简清冷美学、设计师/文艺朋友、极光雪景、清新治愈、同事或客户雅致祝福 | `aurora`（极光雪夜） |
| `gingerbread` | **温暖姜饼可可手绘** | `#2b1a12` 烘焙可可 · `#f9eedc` 香草糖霜 · `#c46d3b` 姜饼焦糖 · `#d99b38` 蜂蜜金 | 家人/孩子/闺蜜、童趣温馨、烘焙甜点氛围、热闹可爱、暖棕复古手账感 | `hearth`（壁炉暖夜） |

## Personalization Architecture

Every generated card supports **both** static compile-time personalization and instant runtime customization:
- **Core Personalization Fields**:
  - `recipient` (`data-slot="recipient"`): 收件人称呼（信封题字、合拢封面、内页信笺称呼、八音盒黄铜铭牌同步更新）。
  - `sender` (`data-slot="sender"`): 寄件人署名（信封回邮角标、信笺落款同步更新）。
  - `monogram` (`data-slot="monogram"`): 1–4 字符火漆印章徽记（如 `L&A`、`XMAS`、`2026`）。
  - `ornaments[]`: 6 颗定制记忆彩灯，每颗承载专属日期、标题、回忆/祝福，并可选配个人/合影照片（`photo`）、构图焦点（`photoPosition`，默认 `"50% 22%"` 保护人脸）及照片小注（`photoCaption`）。
  - `photoFilter` & `giftMode`: 顶层可选照片滤镜（`warm-film` | `polaroid` | `original`）与纯净送礼开关（`giftMode: true` 时隐藏「📷 上传照片」与回忆卡内「更换此张照片」按钮，除非 URL 附带 `?edit=1`）。
- **Live Override Channels**:
  - CLI overrides at build time: `--style`, `--to`, `--from`, `--monogram`, `--atmosphere`, `--photos-dir`, `--photo-filter`, `--gift-mode`.
  - URL query params on open: `?to=...&from=...&monogram=...&theme=victorian|nordic|gingerbread&photoFilter=warm-film|polaroid|original&edit=1`.
  - Cross-window live preview: `window.postMessage({ type: 'xmas-personalize', recipient, sender, monogram, theme, photoFilter, giftMode }, '*')` and `window.postMessage({ type: 'xmas-open-photo-studio' }, '*')`.

## Workflow（5 步闭环创作流程）

### 1. Intake & Theme Routing
- Gather (or propose warm defaults for): **recipient** (`收件人`), **sender** (`寄件人`), **monogram** (`火漆字母`, 1–4 chars), **relationship / tone**, and **6 personal memories or blessings** for the tree ornaments.
- Select `theme` (`victorian` | `nordic` | `gingerbread`) and `atmosphere` (`hearth` | `aurora`) using the Auto-Selection Router.
- Read [references/schema.md](./references/schema.md) to verify every required JSON field before authoring.

### 2. Warm Copywriting & Memory Curation
- Write the **inside letter** (`letter.paragraphs`): 2 concise, genuine paragraphs (~80–140 Chinese characters total) tailored to the real relationship—never stiff corporate clichés unless requested.
- Craft **6 distinct ornament memories** (`ornaments`): give each a memorable timestamp/tag (`date`), crisp title (`title`, 4–14 chars), and specific sensory detail (`message`, 25–90 chars) with balanced colors (`crimson`, `gold`, `emerald`, `sapphire`, `amber`, `berry`) and filigree icons (`snowflake`, `star`, `mug`, `spark`, `gift`, `music`).

### 3. Author `card.json`
- Save the structured spec (e.g. `./work/card.json`) following [references/schema.md](./references/schema.md).
- Keep all text slots plain text (no raw HTML tags inside `recipient`, `sender`, `monogram`, `letter`, or `ornaments`).

### 4. Validate & Build the Single-File Deliverable HTML
Run the zero-dependency Python 3.9+ CLI (`scripts/build_card.py`):

```sh
# 1. Inspect built-in themes and auto-selection rules
python3 scripts/build_card.py list-styles

# 2. Validate personalization fields, monogram length, and ornament integrity
python3 scripts/build_card.py validate --input ./work/card.json

# 3. Compile 100% offline standalone deliverable .html
python3 scripts/build_card.py build \
  --input ./work/card.json \
  --output ./xmas-card.html
```

Optional build overrides (great for batch-generating cards or auto-embedding a local folder of friend photos):

```sh
python3 scripts/build_card.py build \
  --input examples/demo.json \
  --output ./card-for-ming.html \
  --style nordic \
  --to "小明" \
  --from "阿林" \
  --monogram "M&A" \
  --photos-dir ./my-winter-photos \
  --photo-filter polaroid \
  --gift-mode
```

### 5. Verification & Delivery
- Confirm `validate` returns `"valid": true` with `0` errors (including checking all local `photo` paths exist and `photoFilter` is valid) and `build` exits with status `0`.
- If a browser preview is available, spot-check:
  - Wax seal click breaks smoothly and unveils the 3D card opening to `155°`.
  - Fold slider smoothly folds all layers flat at `0°` with zero bleed-through and stands them upright at `155°`.
  - Ornaments with photos render as custom glass photo baubles on the tree and open a Washi-taped vintage cream photo frame in the native `<dialog>`; ornaments without photos keep crisp filigree SVG icons.
  - Clicking「📷 上传照片」opens the offline Photo Studio, compresses photos cleanly via Canvas without EXIF, and exports a pristine sealed-envelope gift HTML (`giftMode: true`) with zero upload buttons.
  - Clicking all 6 glowing ornaments triggers the golden tree-top star finale on `6/6`, and cranking or winding the music box plays clear metallic chimes.
- Deliver the compiled `.html` file path clearly and let the user know they can double-click it offline, upload/swap photos directly in the page and export a sealed gift HTML, or pass `?to=...&from=...&monogram=...&theme=...` (and `?edit=1` to unlock editing on a `giftMode` card).

## Hard-Won Guardrails

1. **Zero external resources**: Never inject CDN scripts, remote Google Fonts, or external image URLs into `template.html` or `card.json`. Every local photo is compressed and embedded as an offline `data:image/jpeg;base64,...` URI (macOS `sips` + pure-Python EXIF strip, `PIL` fallback, or raw base64 fallback).
2. **Safe text injection only**: Always update dynamic slots (`recipient`, `sender`, `monogram`, `title`, `subtitle`, `photoCaption`) via `textContent` in JS and `html.escape()` in Python—never `innerHTML` on user-provided strings.
3. **Keep `monogram` concise (1–4 chars)**: Long strings overflow the circular embossed wax seal; `validate` warns if `monogram` exceeds 4 characters.
4. **Native `<dialog>` standards**: Both the memory card and the Photo Upload Studio use native `<dialog closedby="any">` opened via `showModal()` (with pointer-position outside-click fallback for Safari, `overscroll-behavior: contain` on `dialog:modal` and `dialog::backdrop`, `overflow: hidden` on `dialog::backdrop`, and no unconditional `display` on `dialog` or redundant `role="dialog"` / `aria-modal`).
5. **Pristine self-cloning snapshot**: `PRISTINE_HTML` is captured on the very first line of the runtime script before any DOM mutation, and all mutable card config lives in `<script id="card-data" type="application/json">` so exported HTML always opens freshly sealed with zero runtime residue.
6. **Motion & sound respect**: Never auto-play audio before a user gesture (AudioContext unlocks cleanly on wax-seal click or crank interaction); honor `@media (prefers-reduced-motion: reduce)` and always keep the visible snow pause toggle accessible.
7. **Product-grade presentation**: Never clutter the card desk or print view with debug logs or developer boilerplate—only the quiet signature `Made with xmas-popup-card-maker` belongs in the footer.
