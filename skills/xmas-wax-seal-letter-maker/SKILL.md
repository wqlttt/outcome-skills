---
name: xmas-wax-seal-letter-maker
description: >-
  Create zero-image-generation, 100% offline, interactive HTML Christmas &
  winter wax-seal letters with 3D wax-seal cracking, tri-folded cotton paper
  unfolding, a tucked-in vintage letter photo (with 3D flip-to-back secret note
  and optional candle-warmed developing), a draggable flickering beeswax candle
  that reveals invisible lemon-juice ink secrets, a Polar Express commemorative
  ticket with an ornate oval passenger portrait and interactive star hole-punch,
  in-page photo upload studio with pristine self-cloning HTML export, procedural
  WebAudio foley, live personalization, and print-to-PDF keepsake layout.
  Automatically selects the best visual theme (burgundy classic cotton, pine
  Nordic gold-foil, or ivory hearth linen) from the recipient relationship and
  mood—or honors explicit user preference. Use when the user asks to create a
  Christmas letter, holiday wax-seal card, Polar Express ticket invitation,
  photo Christmas keepsake letter, secret invisible-ink message, or tactile
  festive greeting HTML gift.
---

# Xmas Wax-Seal Letter Maker（圣诞火漆棉纸信笺与极地特快车票生成器）

## Overview

Turn any heartfelt holiday message, recipient details, and winter promises into a **single, self-contained, 100% offline-openable `.html` keepsake**—with **zero image-generation models**, **zero external CDN dependencies**, and a breathtaking **3-Act tactile ceremony**:

1. **Act 1 — Winter Writing Desk & 3D Wax-Sealed Envelope**: Atmospheric wooden desk with ambient snowfall, pine & holly sprigs, vintage postage stamp (`25¢ · NORTH POLE EXPRESS`), cancellation postmark, and a sculpted melted wax seal bearing a custom embossed monogram. Clicking cracks the wax with synthesized sound, flips the lined flap open in 3D, and slides out the tri-folded cotton letter.
2. **Act 2 — Unfolding Cotton Stationery, Tucked-In Vintage Photo & Candle-Revealed Invisible Ink**: The letter unfolds smoothly along physical paper creases. Optionally nestled inside is a **brass-paperclipped vintage cotton-mounted photo** (`letterPhoto`) with antique gold photo corners, scalloped border, caption, and **3D flip-to-back** revealing a postmarked cream backside with a handwritten secret note (`letterPhotoBackNote`)—plus optional **candle-warmed photo developing** (`candleDevelopPhoto`), where the photo starts as a faded sepia negative and warms into clarity under the flame. Resting on a brass saucer is a **live flickering beeswax candle**—drag it across the paper (or use the keyboard-accessible bake buttons) to toast the parchment and materialize hidden lemon-juice whispers in warm roasted-amber ink.
3. **Act 3 — Vintage *Polar Express* Commemorative Ticket with Oval Portrait & Interactive Star Hole-Punch**: Tucked below the letter is a personalized guilloché-bordered railway ticket (`PASSENGER`, optional gold-rimmed **vintage oval passenger portrait** `ticketPhoto`, `ISSUED BY`, custom `FROM ⟶ TO` route, `CAR / SEAT`, and boarding promise). Use the brass conductor hole-puncher to cut real transparent star-shaped holes straight through the stub and stamp `已检票 · 准予登车`.

The deliverable works via double-click (`file://`) on desktop, iPad, or mobile with no server required, includes an in-page **📷 上传照片** studio for local browser compression (EXIF-stripped) and **one-click pristine self-cloning HTML export** (`🎁 导出纯净送礼 HTML` / `🛠️ 导出可继续编辑 HTML`), supports **live personalization** (URL query parameters + `postMessage`), and includes dedicated `@media print` styling for saving or printing a clean physical keepsake (with photos always printed crisp and fully developed).

---

## Auto-Selection Router（AI 主题自动选型表）

When the user specifies a theme explicitly (`burgundy`, `pine`, `ivory`), honor their choice. Otherwise, automatically select the best-fit theme from the recipient relationship, emotional tone, and occasion:

| Theme ID | Visual Theme | Palette & Tactile Mood | Auto-Select When Brief Matches |
| :--- | :--- | :--- | :--- |
| `burgundy` | **酒红火漆棉纸古典信** (Burgundy Wax & Cotton) | 深红木书桌 `#1d1210` · 暖奶油棉纸 `#faf3e6` · 酒红火漆 `#8f1d24` · 古董金 `#cfa14a` | 恋人、挚友、家人、深情告别旧岁、古典浪漫仪式感、壁炉平安夜长信（默认推荐） |
| `pine` | **松林烫金极地冬夜信** (Nordic Pine & Gold Foil) | 深松林石板桌 `#0f1d1b` · 霜白羊皮纸 `#f5f2ea` · 祖母绿金火漆 `#1d5a46` · 香槟金 `#dfc174` | 极地特快主题、朋友/同事/团队邀约、送给孩子或冒险家、北欧星空森林与新年启程 |
| `ivory` | **暖白炉火手写私语信** (Ivory Hearth & Linen) | 浅暖亚麻木桌 `#e9dfd1` · 晨光暖白纸 `#fffdf8` · 陶土玫瑰火漆 `#b24c3e` · 古铜墨 `#5c3d2e` | 师长、前辈、客户致谢、温柔克制的年末回望、日系/北欧极简浅色手写信 |

---

## Personalization Specification（个性化与实时联动规范）

Every compiled HTML letter supports three layers of personalization:

1. **Build-Time JSON & CLI Overrides**:
   - Authored in `letter.json` (`recipient`, `sender`, `monogram`, `theme`, `envelope`, `letter`, `secrets`, `ticket`, plus optional photo fields `letterPhoto`, `letterPhotoPosition`, `letterPhotoCaption`, `letterPhotoBackNote`, `candleDevelopPhoto`, `ticketPhoto`, `ticketPhotoPosition`, `photoFilter`, `giftMode`).
   - Quick CLI override via `--style`, `--to`, `--from`, `--monogram`, `--letter-photo`, `--ticket-photo`, `--candle-develop-photo`, `--photo-filter`, `--gift-mode` without editing JSON.
2. **In-Page Photo Upload Studio & Pristine Self-Cloning Export**:
   - Click **📷 上传照片** in the top bar (automatically hidden when `giftMode: true`, re-accessible anytime via `?edit=1`) to edit recipient/sender/monogram/theme, pick photo tone (`warm-film` 暖冬胶片 / `polaroid` 复古拍立得 / `original` 原色通透), upload & crop-focus both `letterPhoto` (max `960px` JPEG 0.82, EXIF stripped) and `ticketPhoto` (max `480px` JPEG 0.82, EXIF stripped), author the caption & flip-back secret note, toggle `🔥 用蜡烛烘烤显影这张照片`, and export either **🎁 导出纯净送礼 HTML** (`giftMode: true`, sealed wax envelope with zero upload chrome) or **🛠️ 导出可继续编辑 HTML** (`giftMode: false`).
3. **URL Query Parameters** (applied automatically on load):
   - `?to=小鹿&from=阿林&monogram=L&theme=burgundy&photoFilter=warm-film` (also accepts `style`, `recipient`, `sender`, `route`, `date`, and `edit=1` to unlock the photo studio in gift mode).
4. **Live `postMessage` API** (for gallery embeds & live editors):
   - All personalized DOM nodes carry explicit `data-slot` attributes (`recipient`, `sender`, `monogram`, `ticketRoute`, `ticketDate`) and update strictly via `textContent` (never raw HTML injection).
   - Send:
     ```js
     iframe.contentWindow.postMessage({
       type: 'xmas-personalize',
       recipient: '小鹿',
       sender: '阿林',
       monogram: 'L',
       theme: 'pine', // 'burgundy' | 'pine' | 'ivory'
       ticketRoute: '2026 岁末冬夜站 ⟶ 2027 万事胜意站',
       ticketDate: 'DEC 25, 2026 · CAR 12 · SEAT 25'
     }, '*');
     ```

---

## Workflow（5 步闭环创作流程）

### 1. Intake & Theme Routing
- Gather **recipient** (`收信人`), **sender** (`寄信人`), **monogram** (`火漆首字母/单字，1–2 字符`), **relationship / shared memories**, **3 hidden whispers** (or clues to craft them), and the **Polar Express ticket route & promise**.
- Select `theme` (`burgundy` | `pine` | `ivory`) using the Auto-Selection Router above.
- Read [references/schema.md](./references/schema.md) to verify exact field names and limits.

### 2. Draft Letter Structure, 3 Candle Secrets & Ticket Promise
- Confirm or compose the emotional arc:
  - **Main Letter**: 3–5 warm, concrete paragraphs with sensory winter details (avoid generic corporate holiday boilerplate).
  - **3 Invisible-Ink Candle Secrets**: Short, intimate "between the lines" confessions, inside jokes, or wishes (20–55 Chinese characters or 12–30 English words each) tucked naturally after paragraphs 1, 2, and 3.
  - **Polar Express Ticket**: Personalized `FROM ⟶ TO` poetic station names (e.g. `2026 岁末冬夜站 ⟶ 2027 万事胜意站`), meaningful `CAR / SEAT` (e.g. `CAR 12 · SEAT 25`), a tangible `boardingNote` promise (hot cocoa, winter walk, future trip), and 3 short punch-mark blessings.

### 3. Author `letter.json`
- Write a UTF-8 JSON file conforming to [references/schema.md](./references/schema.md).
- Keep all copy plain text (the builder escapes HTML entities automatically and populates `data-slot` nodes safely).

### 4. Validate & Compile the Standalone HTML
Run the zero-dependency Python 3.9+ CLI (`scripts/build_letter.py`):

```sh
# 1. Inspect available themes
python3 scripts/build_letter.py list-styles

# 2. Validate letter spec before building
python3 scripts/build_letter.py validate --input examples/demo.json

# 3. Compile 100% offline standalone deliverable .html
python3 scripts/build_letter.py build \
  --input examples/demo.json \
  --output examples/dist/demo.html
```

Optional overrides for `build`:
- `--style burgundy|pine|ivory` — override visual theme.
- `--to "<name>"` — override recipient (updates envelope, salutation, and ticket passenger).
- `--from "<name>"` — override sender (updates return address, signature, and ticket issuer).
- `--monogram "<1-2 chars>"` — override embossed wax-seal initial.
- `--letter-photo <path>` — compress (max 960px JPEG, EXIF stripped) and embed a tucked-in vintage letter photo.
- `--ticket-photo <path>` — compress (max 480px JPEG, EXIF stripped) and embed an ornate gold-rimmed oval portrait on the Polar Express ticket.
- `--candle-develop-photo` — start the letter photo as a faded sepia negative that warms & develops under the beeswax candle.
- `--photo-filter warm-film|polaroid|original` — select photo film tone (default `warm-film`).
- `--gift-mode` — set `giftMode: true`, hiding the in-page `📷 上传照片` button for clean recipient gifting (unlockable via `?edit=1`).

### 5. Verify & Deliver
- Confirm `validate` exits `0` with `"valid": true` and zero errors.
- Confirm `build` succeeds and produces a standalone offline `.html` with zero external CDN URLs.
- Deliver the `.html` path clearly and highlight the tactile rituals: **点破火漆开封 → 拖动蜡烛烘烤隐形墨水（与可选老照片显影）→ 点击夹寄照片 3D 翻面读背面寄语 → 检票钳星形打孔**, plus the built-in **📷 上传照片与一键导出纯净送礼 HTML** studio, **打印信笺与车票** button, and `?to=&from=&monogram=&theme=` sharing params.

---

## Common Mistakes & Hard-Won Guardrails

1. **Overlong wax-seal monogram**: Keep `monogram` to **1 character** (ideal: `"L"`, `"鹿"`, `"A"`) or at most **2 characters** (`"XL"`). Longer text crowds the sculpted wax inner rim.
2. **Too many or empty invisible-ink secrets**: Always supply **3 secrets** (supported range 1–5) so the candle-baking ritual has satisfying pacing (`0/3 → 3/3`) without making the letter overly long.
3. **Mouse-only traps**: Never remove the keyboard-accessible `移动蜡烛烘烤下一处` and `使用检票钳打孔` buttons; every pointer gesture must have an equivalent click/keyboard trigger.
4. **Zero-CDN offline discipline**: Never add external Google Fonts, CDN scripts, or remote audio/image URLs into `resources/template.html`—the generated `.html` must open identically offline via `file://`.
5. **Safe live personalization**: Always update personalized slots via `textContent` on `[data-slot="..."]`, never `innerHTML`, so URL parameters and `postMessage` payloads remain XSS-safe.
6. **Keep keepsake styling pure**: End with a single understated embossed credit (`Made with xmas-wax-seal-letter-maker`) and keep `@media print` free of UI buttons or tooltips.
