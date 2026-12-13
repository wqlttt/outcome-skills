---
name: xmas-advent-calendar-maker
description: >-
  Create museum-grade, 100% offline, single-file interactive HTML Christmas
  Advent Calendars (7, 12, or 24 doors) with an illustrated European winter
  manor / keepsake cabinet facade, 3 tactile unwrapping mechanics (perforated
  kraft-paper tear strip, HTML5 canvas gold-foil scratch-off, and 3D twin
  wooden shutters), 4 rich card types (Polaroid memories with real friend photos
  & 2.4s darkroom developing animation, stamp-redeemable custom coupons,
  interactive winter riddles, and letterpress whispers), build-time offline
  photo compression & embedding, an in-page Photo Upload Studio with pristine
  self-cloning HTML export, synthesized WebAudio sound effects, and live
  recipient/sender/monogram personalization. Use when the user asks to make a
  Christmas Advent Calendar, 圣诞倒数日历, 圣诞盲盒礼物, photo memory advent
  box, holiday countdown gift page, couple/family/friend year-end memory box, or
  customizable interactive Christmas gift HTML.
---

# Xmas Advent Calendar Maker（圣诞倒数盲盒生成器）

## Overview

Transform memories, personal friend photos, custom gift coupons, cozy riddles, and holiday blessings into a **single, self-contained, 100% offline-openable `.html` Christmas Advent Calendar**—with zero CDN calls, zero external assets, offline photo compression & EXIF stripping, synthesized WebAudio tactile sounds, and full live personalization.

Recipients double-click the delivered `.html` on desktop or mobile (or open a shared link with `?to=...&from=...&monogram=...&theme=...`) to explore an architectural advent house, swing open numbered doors in 3D, tear kraft seals, scratch off shimmering gold foil, push open louvered shutters, watch real Polaroid photos physically develop over 2.4 seconds in a darkroom reveal, stamp custom vouchers as redeemed, and ignite the attic Christmas star when all doors are collected.

Senders can either bake local photos in at build time (`--photos-dir` / per-door `photo`) or open the built `.html` in any browser, click **「📷 上传照片」** to batch-upload & crop friend photos offline, and export a pristine unopened **「🎁 导出纯净送礼 HTML」** file.

---

## Auto-Selection Router（3 套内置视觉主题自动选型表）

Honor any theme explicitly requested by the user. Otherwise, automatically select the best-fit visual theme based on recipient relationship, tone, and atmosphere:

| Theme ID | Visual Style | Auto-Select When Brief Matches | Palette & Craftsmanship |
| :--- | :--- | :--- | :--- |
| `manor` | **欧式暖灯雪夜老洋房** (Default) | 浪漫圣诞夜、情侣/挚友年度回忆、童话小镇氛围、温暖雪夜故事感 | 午夜蓝雪夜 `#101b2d`、暖砖奶油墙面、金色窗格微光 `#f5c76b`、松绿屋檐花环 |
| `mahogany` | **复古红木黄铜百宝格** | 轻奢典藏礼盒、送长辈/伴侣/重要挚友、珍藏信件与高仪式感兑换券 | 复古胡桃红木柜 `#26120e`、拉丝黄铜边框 `#d8ab54`、丝绒酒红内格 `#7a1c24`、象牙信笺 |
| `nordic-wood` | **北欧松木红白手作盒** | 清新手作感、闺蜜/家人/亲子互动、活泼冬日小谜题与趣味投喂券 | 浅白桦松木 `#efe4d2`、北欧浆果红 `#b8322c`、云杉松针绿 `#264e3e`、棉麻手账纸 |

---

## Personalization Specification（个性化与实时替换规范）

Every generated calendar supports **three layers of personalization**:

1. **JSON Spec & CLI Build Flags**: Set `recipient`, `sender`, `monogram`, `theme`, `photoFilter`, and `giftMode` in `calendar.json`, or override them at build time via `--to`, `--from`, `--monogram`, `--style`, `--photos-dir`, `--photo-filter`, and `--gift-mode`.
2. **URL Query Parameters (Zero-Rebuild Sharing)**: Open any built `.html` with `?to=米粒&from=小宇&monogram=M&theme=mahogany&photoFilter=warm-film` to personalize on load (strictly sanitized via `textContent`). Add `?edit=1` to temporarily re-reveal the **「📷 上传照片」** studio button even on a `giftMode: true` file.
3. **Live `postMessage` Embedding**: Parent pages/galleries can live-update an embedded calendar with:
   ```js
   iframe.contentWindow.postMessage({
     type: 'xmas-personalize',
     recipient: '米粒',
     sender: '小宇',
     monogram: 'M',
     theme: 'nordic-wood',
     photoFilter: 'polaroid'
   }, '*');
   ```
4. **In-Page Photo Upload Studio & Self-Cloning Export**: Clicking **「📷 上传照片」** opens a native `<dialog id="photo-studio-dialog" closedby="any">` where senders can edit names/monogram, pick a photo filter (`复古拍立得` / `暖冬胶片` / `原色通透`), batch-upload or per-door upload & frame photos (Canvas compressed to ≤960px JPEG @ 0.82, EXIF stripped), and export either **「🎁 导出纯净送礼 HTML」** (`giftMode: true`, 100% unopened pristine state) or **「🛠️ 导出可继续编辑 HTML」** (`giftMode: false`).

**Authoring Rule**: Use `{recipient}`, `{sender}`, and `{monogram}` inside card copy, coupon descriptions, and the finale letter wherever names appear, so every card updates live alongside the architectural nameplate and voucher bearer lines.

---

## Workflow（5 步闭环创作流程）

### 1. Intake & Theme Routing
- Gather **recipient (`to`)**, **sender (`from`)**, optional **monogram** (1–2 chars), **door count** (`7`, `12` [default], or `24`), and **tone/relationship** (couple, best friend, family, colleague/team).
- Select `theme` (`manor` | `mahogany` | `nordic-wood`) using the Auto-Selection Router above.
- Read [references/schema.md](./references/schema.md) to verify every required field before authoring.

### 2. Curate the Rhythm & Content Mix
Plan a balanced emotional arc across the doors so every click feels fresh:
- **Mix all 3 unwrapping mechanics** (`tear`, `scratch`, `shutter`) evenly so consecutive doors rarely repeat the same tactile motion.
- **Mix all 4 card types** (`memory`, `coupon`, `riddle`, `whisper`):
  - For **12 doors** (recommended sweet spot): e.g. 3–4 heartfelt `memory` Polaroids, 4 custom stampable `coupon` vouchers, 2–3 playful winter `riddle` cards, and 2–3 warm `whisper` letterpress notes.
  - For **7 doors** (1-week countdown): 2 memories, 2 coupons, 1 riddle, 2 whispers.
  - For **24 doors** (full Advent): balanced cadence leading up to an extra-meaningful Day 24 surprise + the Grand Finale Letter.
- Tailor memories and coupons to concrete, specific details from the user's brief (never generic boilerplate).

### 3. Author the Calendar JSON Spec (with Optional Photos)
- Write a complete `calendar.json` matching [references/schema.md](./references/schema.md).
- Choose varied `motif` icons (`holly`, `sleigh`, `cocoa`, `mitten`, `star`, `deer`, `wreath`, `bell`, `candle`, `snowflake`, `tree`, `gift`) and varied Polaroid `scene` illustrations (`snow-walk`, `hotpot-night`, `cocoa-cafe`, `christmas-market`, `midnight-train`, `fireplace-cat`, `starry-roof`) as graceful fallbacks when a door has no photo.
- **Photos**: Optionally set top-level `photoFilter` (`"polaroid"` [default] | `"warm-film"` | `"original"`) and per-door `photo` (local path or `data:image/...`), `photoPosition` (default `"50% 22%"` to preserve faces), and `photoCaption`. Photos appear full-frame with a **2.4-second Polaroid darkroom developing effect** on `memory` doors and as a charming tucked-in mini-Polaroid on `coupon`/`riddle`/`whisper` doors, plus a subtle golden camera dot on the facade.
- Keep `unlockAllByDefault: true` unless the user specifically asks to lock future December dates by default.

### 4. Validate & Build the Single-File HTML
Run the zero-dependency Python 3.9+ CLI (`scripts/build_calendar.py`):

```sh
# 1. Inspect available themes & photo filters
python3 scripts/build_calendar.py list-styles

# 2. Validate JSON schema, door count (7/12/24), local photo paths, photoFilter & SVG balance
python3 scripts/build_calendar.py validate --input ./work/calendar.json

# 3. Compile 100% offline single-file HTML deliverable (optionally embedding a folder of photos)
python3 scripts/build_calendar.py build \
  --input ./work/calendar.json \
  --output ./my-advent-calendar.html \
  --photos-dir ./photos \
  --photo-filter polaroid
```

Optional overrides for `build`:
- `--style manor|mahogany|nordic-wood` — override visual theme.
- `--to "小鹿"` — override recipient name.
- `--from "阿林"` — override sender name.
- `--monogram "L"` — override crest monogram.
- `--photos-dir ./photos` — auto-match sorted images onto `memory` doors first, then remaining doors without photos, compressing via macOS `sips` (≤960px JPEG @ 82%, EXIF stripped) with Pillow / raw base64 fallbacks.
- `--photo-filter polaroid|warm-film|original` — override Polaroid photo color filter.
- `--gift-mode` — set `giftMode: true` to hide the header **「📷 上传照片」** button for a pure recipient gift (still accessible via `?edit=1`).

### 5. Verify & Deliver
- Confirm `validate` exits `0` with zero errors and `build` outputs the standalone `.html`.
- Deliver the `.html` file path clearly and let the user know:
  - It works **100% offline** by double-clicking in any modern browser.
  - Senders can click **「📷 上传照片」** inside the browser to batch-upload friend photos, adjust face-safe framing (`偏上保人脸` / `居中` / `偏下`), pick a filter, and click **「🎁 导出纯净送礼 HTML」** to export a brand-new unopened gift file with all photos baked in.
  - Recipients can switch between **畅拆体验模式** and **按日期解锁模式**, watch real Polaroids develop over 2.4s upon unwrapping, redeem custom coupons with a crimson ink stamp, toggle snow/audio, or share personalized links using `?to=...&from=...&theme=...`.

---

## Guardrails & Best Practices

1. **Valid Door Counts Only**: `doors` MUST contain exactly **7**, **12**, or **24** entries numbered sequentially `1..N`.
2. **All 3 Riddle Options Required**: Every `riddle` card must provide exactly 3 `options` and a valid `answerIndex` (`0`, `1`, or `2`).
3. **Never Hardcode Unchangeable Names When Reusable**: Use `{recipient}` and `{sender}` tokens inside body prose so URL/postMessage personalization keeps the whole gift cohesive.
4. **Zero External Dependencies**: Never embed CDN links (`https://...`), webfont `<link>` tags, or external `http(s)://` image URLs; all photos must be local paths compressed into offline `data:image/...` URIs at build time or uploaded in-browser.
5. **Accessibility & Motion Safety**: Preserve keyboard-accessible reveal alternatives (`一键撕开封口`, `轻轻吹散金粉`, `推开双扇木窗`), visible snow-pause and mute controls, instant developed photo rendering under `prefers-reduced-motion: reduce`, and native `<dialog closedby="any">` semantics.
