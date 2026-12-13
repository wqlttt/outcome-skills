---
name: xmas-snowglobe-maker
description: >-
  Create museum-grade, zero-image-generation, 100% offline interactive HTML
  Christmas snow globe gifts with real fluid-physics "shake to snow" (<canvas>
  swirl, settle & roofline accumulation), 3D multi-layer SVG parallax miniature
  worlds (alpine cabin, European winter street, attic study & cat, plus custom
  antique-brass photo frame globe), personal/friend photo uploads inside both
  the glass dome and the 3D-flippable velvet secret letter drawer (<dialog>),
  sculpted turned-wood & brushed-brass pedestal, mechanical fireplace light
  toggle, pure Web Audio "Silent Night" celesta music box, offline PNG holiday
  postcard export with embedded photos, and one-click self-cloning HTML gift
  export. Auto-selects the best visual theme (antique brass, Nordic felt, or
  polar aurora) and supports live URL/postMessage personalization. Use when the
  user asks to create a Christmas snow globe, photo snow globe, winter keepsake
  card, interactive holiday gift page, or personalized snowy music box HTML
  without external images or CDNs.
---

# Xmas Snowglobe Maker（博物馆级交互式圣诞水晶球生成器）

## Overview

Turn a holiday dedication, recipient/sender names, a heartfelt note, and optional **personal/friend photos** into a **single, self-contained, 100% offline-openable `.html` Christmas snow globe gift**—with **zero image-generation models**, **zero external CDNs**, real fluid-physics **shake-to-snow**, multi-layer **3D parallax SVG miniature scenes** (including the **Brass Photo Frame Globe** where 240+ snowflakes swirl across your photo), a **velvet secret letter drawer** with a **3D-flippable brass-paperclipped vintage photo**, a pure **Web Audio *Silent Night* music box**, offline **PNG postcard export (with photo rendering)**, and an in-page **Photo Upload Studio + one-click self-cloning HTML exporter**.

The delivered `.html` works via double-click (`file://`) on desktop or mobile, and supports live customization via URL parameters (`?to=...&from=...&monogram=...&theme=...&scene=...&photoFilter=...&edit=1`) and `postMessage` (`type: 'xmas-personalize'`).

---

## Auto-Selection Router（AI 主题与微缩场景自动选型表）

Honor explicit user choices first. If the user provides a photo (`--photo` or `globePhoto`), automatically route to the `photo-frame` scene unless another diorama scene was explicitly requested. Otherwise, match the recipient vibe and story tone to 1 of the **3 visual themes** and 1 of the **4 miniature diorama scenes**:

### Visual Themes (`style`)

| Style ID | 视觉主题 | Auto-Select When Recipient / Brief Matches | Pedestal & Hardware | Dome Atmosphere |
| :--- | :--- | :--- | :--- | :--- |
| `brass` | **古典黄铜玻璃球** (Antique Brass & Mahogany) | 恋人、挚友、家人、长辈；偏爱典雅复古、壁炉暖灯与博物馆收藏质感（默认首选） | 深红木车床底座 + 拉丝古黄铜 (`#d4a84f`) + 酒红丝绒抽屉 | 午夜墨蓝星空 (`#0c1728`) + 琥珀暖窗灯火 (`#ffcf70`) |
| `felt` | **北欧温暖毛毡童话球** (Nordic Birch & Cozy Felt) | 闺蜜、孩子、手账/烘焙爱好者；偏爱柔和治愈、童话暖意与北欧手作质感 | 浅桦木底座 + 玫瑰香槟金 + 绯红漆线 + 松针绿缝线毛毡抽屉 | 蓝莓暮色夜空 (`#2b3a55`) + 暖桃色烛光 |
| `aurora` | **极光午夜星辉球** (Polar Aurora & Silver) | 异地思念、星空/旅行爱好者、浪漫仪式感；偏爱清冽星辉与流动极光 | 乌木石板底座 + 拉丝银香槟金属 (`#cfd8e3`) + 深蓝丝绒抽屉 | 极地寒夜 (`#07111f`) + 球内流动翡翠紫罗兰极光幕布 |

### Miniature Diorama Scenes (`scene`)

| Scene ID | 微缩内景 | Best Match | Interior Details |
| :--- | :--- | :--- | :--- |
| `cabin` | **雪山暖灯木屋** *(default)* | 温馨思念、归家、冬日壁炉、养猫朋友 | 阿尔卑斯木屋、袅袅炊烟、霜雪屋檐冰柱、暖黄格子窗、圣诞花环木门、门阶橘猫、串灯雪松、木栅栏、红围巾雪人 |
| `street` | **冬夜欧式街角** | 城市漫步、欧洲旅行、烘焙/书店浪漫氛围 | 半木结构欧式面包店与书店街角、复古铁艺路灯与暖光锥、红邮筒、暖灯橱窗、窗台剪影小猫 |
| `study` | **暖灯书桌与猫** | 读书/写作/考研/深夜陪伴、案头治愈 | 结霜拱形阁楼夜窗、绿罩黄铜银行家台灯、精装书堆与冒热气的可可杯、案头迷你圣诞树、灯下蜷睡小猫 |
| `photo-frame` | **复古黄铜相框雪景球** *(auto-selected when `--photo` is provided)* | 朋友/恋人/家人合照定制、纪念日、毕业与旅行留念 | 球内拱形古黄铜纪念相框（含冬青浆果顶饰、暖灯背光与人像构图焦点控制）、两侧串灯雪松、红围巾雪人与礼盒，240+ 飘雪与金箔轻落合照之前 |

### Photo Color Grading Filters (`photoFilter`)

| Filter ID | 色调风格 | Visual Mood |
| :--- | :--- | :--- |
| `warm-film` *(default)* | **暖冬胶片** | 柔和琥珀暖感与微胶片对比，最贴合壁炉灯火氛围 |
| `polaroid` | **复古拍立得** | 轻柔复古褪色奶油质感，呼应抽屉里的纸质相片 |
| `original` | **原色通透** | 保留原始色彩与通透影调 |

---

## Personalization & Photo Studio Specification

Every snow globe exposes clean personalized slots (`data-slot="..."`, updated strictly via `textContent`):
- `recipient` / `sender` / `monogram` / `plaqueText` / `letter`
- **Slot 1 (`globePhoto`)**: Friend or couple photo displayed inside the arched antique-brass keepsake frame (`photo-frame` scene), with adjustable face-preserving crop focus (`globePhotoPosition`, default `"50% 22%"`), full 3D parallax, snow swirling in front, and full rendering in exported PNG postcards.
- **Slot 2 (`letterPhoto`)**: Vintage instant photo fastened with a brass paperclip inside the velvet secret drawer letter (`letterPhotoCaption` on the front, and a 3D `rotateY(180deg)` flip revealing `letterPhotoBackNote` written on the photographic print back!).
- **In-Page Photo Studio (`📷 上传照片`)**: Native modal `<dialog id="photo-studio-dialog" closedby="any">` allowing recipients or gift creators to upload local photos directly in the browser (client-side `<canvas>` resize to `≤960px`, JPEG quality `0.82`, EXIF stripped), switch scenes/filters/crop focus, edit plaque/names/captions live, and export a pristine self-contained `.html` file via:
  - **`🎁 导出纯净送礼 HTML`** (`giftMode: true` — hides the top-bar upload studio button; append `?edit=1` to re-open if needed)
  - **`🛠️ 导出可继续编辑 HTML`** (`giftMode: false` — preserves the upload studio button for iterative edits)

All generated `.html` files automatically support:
1. **URL Query Parameters**: `?to=...&from=...&monogram=...&theme=brass|felt|aurora&scene=cabin|street|study|photo-frame&photoFilter=warm-film|polaroid|original&plaque=...&edit=1`
2. **Cross-Window `postMessage`**:
   ```js
   iframe.contentWindow.postMessage({
     type: 'xmas-personalize',
     recipient: '小鹿',
     sender: '阿林',
     monogram: 'L',
     theme: 'aurora',
     scene: 'photo-frame',
     photoFilter: 'warm-film'
   }, '*');
   ```

---

## Workflow（5 步闭环创作流程）

### 1. Intake & Theme/Scene Routing
- Collect or infer: **收礼人 (`recipient`)**、**赠礼人 (`sender`)**、**关系与语气**、**心意短句 / 暗格书信内容**、可选 **火漆字母 (`monogram`)**、**年份 (`year`)**，以及用户是否提供了 **球内合照 (`globePhoto`)** 或 **暗格夹寄合照 (`letterPhoto`)**。
- Pick `style` (`brass` | `felt` | `aurora`), `scene` (`cabin` | `street` | `study` | `photo-frame`), and `photoFilter` (`warm-film` | `polaroid` | `original`).
- Read [references/schema.md](./references/schema.md) to confirm field names and validation constraints.

### 2. Draft the Keepsake Concept（先定心意，再落字）
- Keep the **brass plaque engraving** poetic and concise (`≤ 16–20` Chinese/English characters, e.g., `致小鹿 · 2026 雪夜`).
- Craft **2–4 sincere, concrete letter paragraphs**; if a drawer photo is attached, pair a short `letterPhotoCaption` and heartfelt hidden `letterPhotoBackNote`.
- Pair a crisp one-line `postcardQuote` for the exported keepsake PNG.

### 3. Author the Specification JSON (`globe.json`)
- Write a UTF-8 JSON spec following [references/schema.md](./references/schema.md) (see [examples/demo.json](./examples/demo.json) for a museum-grade baseline).
- Keep all letter paragraphs plain text (no raw HTML needed—the compiler escapes all fields safely).

### 4. Validate & Compile the Single-File Offline HTML
Run the zero-dependency Python 3.9+ CLI (`scripts/build_globe.py`):

```sh
# 1. Inspect available themes, miniature scenes & photo filters
python3 scripts/build_globe.py list-styles

# 2. Validate JSON schema, enum values, local photo paths & letter structure
python3 scripts/build_globe.py validate --input ./work/globe.json

# 3. Compile 100% offline single-file HTML gift
python3 scripts/build_globe.py build \
  --input ./work/globe.json \
  --output ./xmas-snowglobe.html
```

Build-time photo embedding & gift-mode CLI overrides (automatically resizes to `≤960px`, converts to JPEG q82, strips EXIF using zero third-party deps via macOS `sips` → `PIL.Image` fallback → raw base64 fallback):

```sh
python3 scripts/build_globe.py build \
  --input examples/demo.json \
  --output ./photo-gift.html \
  --style brass \
  --photo ./photos/us-winter.jpg \
  --letter-photo ./photos/cocoa-night.jpg \
  --photo-filter warm-film \
  --to "阿明" \
  --from "小雨" \
  --monogram "M" \
  --gift-mode
```

> Note: Passing `--photo` automatically switches `scene` to `photo-frame` unless `--scene` is explicitly specified.

### 5. Verification & Delivery
- Confirm `build_globe.py validate` exits with code `0` and zero errors.
- Confirm the compiled `.html` contains no unresolved `{{...}}` tokens and no external `<script src>` / `<link href>` CDN links.
- Deliver the `.html` file path clearly and guide the user on the interactive touches:
  - **拖拽玻璃球 / 按空格键 / 手机摇一摇** 起雪；
  - **轻点黄铜铭牌** 拉开隐藏丝绒暗格信笺（如有夹寄合照，**轻点照片可 3D 翻面查看背面私语**）；
  - **轻点顶部「📷 上传照片」** 可在浏览器本地更换球内/暗格合照并一键导出纯净送礼 HTML 或可继续编辑 HTML；
  - **拨动壁炉灯火**、**拧动发条听《平安夜》八音盒**、以及一键**保存高清明信片 PNG**（含球内合照）。

---

## Common Mistakes & Guardrails

1. **Zero external CDN links**: Never add Google Fonts, external JS/CSS libraries, or remote image URLs—every compiled snow globe MUST work 100% offline via double-click (`file://`).
2. **Preserve `PRISTINE_HTML` capture order**: Keep `const PRISTINE_HTML = '<!DOCTYPE html>\n' + document.documentElement.outerHTML;` as the very first statement before any DOM mutation so self-cloning HTML exports stay 100% clean across unlimited re-export generations.
3. **XSS-safe personalization**: Always keep `data-slot` updates bound to `textContent`, never `innerHTML`, and keep `</script>` escaped in `{{GLOBE_CONFIG_JSON}}` and exported configs.
4. **Native `<dialog>` standards**: Never add redundant `role="dialog"` or `aria-modal` to native `<dialog>` elements (`#letter-drawer`, `#photo-studio-dialog`); always preserve `closedby="any"` + pointer-position outside-click fallback, `overscroll-behavior: contain` on `dialog:modal` and `dialog::backdrop`, and scope `display` strictly to `dialog[open]`.
5. **Respect motion & audio sensitivity**: Keep visible `暂停飘雪` and `静音` controls intact, honor `@media (prefers-reduced-motion: reduce)`, and never autoplay Web Audio before an explicit user gesture.
6. **Taint-free offline PNG export**: Keep all embedded photos as local EXIF-free `data:image/jpeg;base64,...` URIs so offscreen Canvas 2D postcard rendering (`toDataURL('image/png')`) never taints under `file://`.
