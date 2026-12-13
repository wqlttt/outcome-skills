---
name: xmas-3d-tree-maker
description: >-
  Create 100% offline, zero-CDN, single-file interactive Three.js WebGL 3D
  Christmas Trees with replaceable spiraling character/meme/photo sprites
  (supporting transparent PNG preservation, one-click client-side flood-fill
  white-background removal, glowing crystal badges, Polaroid frames, and zero-friction
  canvas drag-and-drop image replacement), 6,800+ GPU-morphable 4-point diamond
  cross-flare stardust particles with UnrealBloomPass, 3 orbiting fairy comets
  with glittering trails, 420 rising magic-dust motes, 160 cascading fairy-light
  bulbs, interactive 280-spark fireworks bursts, cosmic shooting stars, 96 PBR
  faceted crystals/baubles/star charms, jeweled holographic concentric pedestal
  rings, 8-point crystal crown topper, 5 real-time 3D formation morphs (tree,
  3D heart, cosmic nebula scatter, orbital Saturn carousel, twin-helix spiral),
  6 color themes plus custom hex hue wheel, interspersed glowing memory photo
  frames with click-to-inspect spotlight, procedural Web Audio holiday celesta
  music box, offline PNG card snapshot export, and in-page Image Studio with
  pristine self-cloning HTML export.
  Use when the user asks to create a Three.js 3D Christmas tree, viral Douyin/TikTok
  style particle Christmas tree (奶龙/奶娃圣诞树、表情包圣诞树、照片圣诞树),
  interactive 3D WebGL holiday gift page with replaceable images, or a self-contained
  3D festive HTML keepsake.
---

# Xmas 3D Tree Maker（离线 Three.js 3D 星光换图圣诞树生成器）

## Overview

Turn any **custom character cutout / meme PNG / pet picture / friend & couple photos**, a custom top copywriting line (`caption`), recipient/sender dedications, and a holiday letter into a **single, self-contained, 100% offline-openable `.html` Three.js WebGL 3D Christmas Tree**—with **zero external CDNs** (official MIT-licensed Three.js v0.187.0 + `OrbitControls` + `UnrealBloomPass` is vendored inline), **zero image-generation models**, **6,800+ GPU-morphable 4-point diamond cross-flare stardust particles**, **3 orbiting fairy comets with glittering trails**, **420 rising pedestal magic-dust motes**, **160 cascading spiral fairy-light bulbs**, **interactive 280-spark fireworks bursts**, **cosmic shooting stars**, **96 PBR faceted crystals/mirror baubles/3D star charms**, a **jeweled holographic concentric pedestal**, a **multi-faceted 8-point crystal crown star**, and **instant replaceable 3D spiraling image sprites**.

Out of the box, the tree comes with **4 original zero-copyright built-in procedural mascots** (`chubby-star` 抱臂小黄崽 as default, plus `ginger-cat`, `snow-bear`, `star-bunny`). Both at build time (`--sprite` / `--sprites-dir` / `--photos-dir`) and directly in the browser (**drag-and-drop any image straight onto the 3D canvas** or click **`替换图片`**), users can replace all spiraling tree sprites in under a second—preserving PNG alpha transparency or removing solid white backgrounds automatically via client-side flood-fill cutout—and export a pristine standalone gift `.html`.

---

## Auto-Selection Router（AI 主题、形态与贴图风格选型表）

Honor explicit user choices first. When the user supplies local images (`--sprite` or `--sprites-dir`):
- **Transparent PNG mascot / sticker / meme cutout** → set `spriteStyle: "cutout"` (preserves PNG alpha cleanly!).
- **Opaque white-background meme / sticker JPG** → set `spriteStyle: "remove-bg"` (client-side edge flood-fill removes the white/solid backdrop automatically!).
- **Couple / friend / travel portrait photos** → set `spriteStyle: "polaroid"` or `"badge"`, and optionally supply extra snapshots via `--photos-dir` into `memoryPhotos`.

### 3D Color Themes (`style`)

| Style ID | 视觉配色 | Best Match | Atmosphere |
| :--- | :--- | :--- | :--- |
| `starlight` *(default)* | **星辉流金** | 抖音爆款 Three.js 圣诞树同款氛围；百搭搞笑表情包、萌宠、浪漫合照 | 午夜深空蓝 + 香槟金/银白螺旋光带 + 冰青菱形晶钻 + 暖光树干 |
| `aurora` | **极光冰蓝** | 极简高级感、星空/旅行合照、冰川极光、科技赛博风 | 极夜深蓝 + 冰青薄荷极光光带 + 霜蓝晶钻 |
| `sakura` | **粉雪玫瑰** | 送恋人、闺蜜、可爱萌宠、浪漫粉金氛围 | 暮紫丝绒夜空 + 玫瑰粉金光带 + 粉晶与珍珠彩球 |
| `emerald` | **翡翠森夜** | 经典森系圣诞树、复古暖灯氛围 | 森林深夜 + 翡翠松绿与暖金流光 + 红金圣诞彩球 |
| `nebula` | **星云幻紫** | 二次元角色、梦幻宇宙、创意整活 | 幻紫星系深空 + 电光薰衣草与星青双色光带 |
| `crimson` | **炽金圣诞** | 送家人长辈、圣诞派对、热烈节日氛围 | 炉火酒红夜空 + 暖金与绯红星光丝带 |

### 3D Morph Formations (`shape`)

| Shape ID | 形态 | Description |
| :--- | :--- | :--- |
| `tree` *(default)* | **🎄 星光圣诞树** | 经典圆锥螺旋星光树、中央微光树干、双条流光丝带、底部全息同心光环底座、树顶四芒星光环 |
| `heart` | **💗 3D 立体爱心** | 4,400 颗粒子与挂件实时汇聚成 360° 立体星光爱心 |
| `nebula` | **🌌 宇宙星云散开** | 类似爆款手势“张开手掌”的星云炸裂散开效果（也可按 `Space` 空格键随时在树与星云间切换） |
| `carousel` | **🪐 旋转木马星环** | 三层悬浮土星光环绕着中心主星旋转，适合清晰展示每一张上传照片 |
| `spiral` | **✨ 银河双螺旋** | 梦幻 DNA 双螺旋上升星瀑塔 |

### Built-in Original Mascots (`mascot`) & Framing Modes (`spriteStyle`)

- **Mascots** (when `heroSprites` is empty): `chubby-star`（抱臂小黄崽 · 默认）、`ginger-cat`（围巾小橘猫）、`snow-bear`（礼盒小雪熊）、`star-bunny`（星光垂耳兔）。
- **Sprite Styles**: `cutout`（原图透底贴纸）、`remove-bg`（✨ 智能一键去白底）、`badge`（💎 柔光水晶圆徽）、`polaroid`（📷 星光拍立得）。

---

## Workflow（5 步闭环创作流程）

### 1. Intake & Routing
- Collect or infer: **收礼人 (`recipient`)**、**赠礼人 (`sender`)**、**顶部飘浮文案 (`caption` — 玩梗/表白/祝福)**、**圣诞信笺 (`letter`)**、可选 **替换主角贴图 (`--sprite` / `--sprites-dir`)** 与 **散落回忆小相片 (`--photos-dir`)**。
- Choose `style`, `shape`, `mascot` (if no custom sprites provided), and `spriteStyle`.
- Read [references/schema.md](./references/schema.md) to confirm all fields and ranges.

### 2. Draft Copywriting & Letter
- Keep `caption` punchy and memorable (`≤ 28` chars looks best in the top-left translucent HUD banner, e.g., `"这一树星光与偏爱，全都只为你亮起"` or playful meme copy).
- Write 2–4 warm, concrete paragraphs in `letter.paragraphs` (plain text only; escaped safely at compile time).

### 3. Author the Specification JSON (`tree.json`)
- Author a UTF-8 JSON file matching [references/schema.md](./references/schema.md) (see [examples/demo.json](./examples/demo.json)).

### 4. Validate & Compile the 100% Offline Single-File HTML
Run the zero-dependency Python 3.9+ CLI (`scripts/build_tree.py`):

```sh
# 1. Inspect available themes, shapes, built-in mascots & cutout styles
python3 scripts/build_tree.py list-styles

# 2. Validate JSON schema & local image paths
python3 scripts/build_tree.py validate --input ./work/tree.json

# 3. Compile 100% offline single-file Three.js HTML
python3 scripts/build_tree.py build \
  --input ./work/tree.json \
  --output ./xmas-3d-tree.html
```

Build-time image replacement & gift-mode CLI overrides (transparent PNGs keep alpha transparency automatically; opaque photos are resized, EXIF-transposed, and EXIF-stripped):

```sh
# Single mascot / meme cutout repeating across the whole 3D tree
python3 scripts/build_tree.py build \
  --input examples/demo.json \
  --output ./my-meme-tree.html \
  --style starlight \
  --sprite ./my-mascot.png \
  --sprite-style cutout \
  --caption "没有吧，是你太可爱了" \
  --to "小鹿" --from "阿林" --gift-mode

# White-background meme JPG + automatic client-side background removal
python3 scripts/build_tree.py build \
  --input examples/demo.json \
  --output ./cutout-tree.html \
  --sprite ./meme-white-bg.jpg \
  --sprite-style remove-bg \
  --to "阿泽" --from "老陈"

# Multi-photo Polaroid memory tree + C-position topper photo + scattered mini frames + cycling captions
python3 scripts/build_tree.py build \
  --input examples/demo.json \
  --output ./memory-tree.html \
  --style sakura \
  --sprites-dir ./hero-photos \
  --photos-dir ./extra-memories \
  --topper-photo ./our-best-photo.jpg \
  --sprite-style polaroid \
  --caption "这一树星光与偏爱，只为你亮起" \
  --caption "愿新的一年，岁岁常欢愉" \
  --to "小满" --from "阿舟" --gift-mode
```

### 5. Verification & Delivery
- Confirm `build_tree.py validate` exits `0` with zero errors.
- Confirm the compiled `.html` has zero unresolved `{{...}}` tokens and zero external `<script src>` / `<link href>` URLs.
- Deliver the `.html` path clearly and guide the user on the signature interactions:
  - **直接把任意 PNG/JPG/动态 GIF 拖进 3D 画面**（或点右上角 **`替换图片`**）即可一键替换整棵树的螺旋图案，支持单图刷屏、多图轮播、**动态 GIF 全帧实时播放**（内置纯离线双引擎解码，Chrome/Safari/Firefox 全兼容）、**去白底容差微调 + 贴纸流光金边**，以及上传 **👑 树顶 C 位头像/爱心中心主图（同样支持动图）**；
  - **开场星河聚树动画 + 前后景 3D 纵深光影 + 指针魔法星尘拖尾 + 手机摇一摇放烟花/切形态**；
  - **一键清屏（眼睛斜杠图标 / 快捷键 `H`）、纯净拍照与一键录屏（快捷键 `R`）**：可一键隐藏全部文字和按钮专注欣赏；点击 **相机图标** 导出的高清 PNG 和点击 **录制圆点图标** 录出的高清视频（支持自动混录八音盒旋律，优先导出 `.mp4`，不支持时自动回落 `.webm`）均 **只保留 3D 圣诞树本身（零文字、零按钮、零水印）**；
  - **顶部电影摄像机按钮（🎬）一键进入「电影巡游模式」**，隐藏全部 UI 并自动巡游演绎「圣诞树 → 烟花 → 立体爱心 → 星环 → 星云」，方便直接录屏发抖音/小红书；
  - **左侧色球切换 6 套光影主题或自定义色盘**，顶部支持 **多句轮播文案、星雪旋风、辉光开关、纯合成八音盒** 以及工坊内 **一键导出纯净送礼单文件 HTML**。

---

## Common Mistakes & Guardrails

1. **Zero external CDN links**: Always compile via `scripts/build_tree.py` so `resources/vendor/three-bundle.min.js` is inlined cleanly—never link to `unpkg`/`jsdelivr`/Google Fonts.
2. **Preserve `PRISTINE_HTML` capture order**: Keep `const PRISTINE_HTML = '<!DOCTYPE html>\n' + document.documentElement.outerHTML;` as the very first statement before any DOM/canvas mutation so browser-exported HTML gifts stay 100% pristine and offline across infinite re-export generations.
3. **Preserve PNG alpha transparency**: Never blindly flatten transparent PNG mascots onto a solid JPEG background when embedding `heroSprites` (`preserve_alpha=True` in `build_tree.py` and transparency check in browser `compressUploadFile`).
4. **Native `<dialog>` standards**: Keep `closedby="any"` + pointer-rect fallback, `overscroll-behavior: contain` on `dialog:modal` and `dialog::backdrop`, `overflow: hidden` on `dialog::backdrop`, and no redundant `role="dialog"` or `aria-modal`.
5. **Motion & audio accessibility**: Preserve the visible pause/resume control (`#btn-pause`, label toggle without `aria-pressed`), honor `prefers-reduced-motion: reduce`, and never autoplay Web Audio before an explicit user click.
6. **XSS-safe personalization**: Always update `data-slot` elements via `textContent` (never `innerHTML`) and escape `</script>` in both `{{TREE_CONFIG_JSON}}` and `{{THREE_VENDOR_JS}}`.
