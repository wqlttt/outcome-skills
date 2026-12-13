# Xmas Snowglobe Maker (`xmas-snowglobe-maker`)

> **博物馆级、零生图、100% 离线单文件交互式圣诞水晶球 Agent Skill**
>
> Museum-grade, zero-image-generation, 100% offline interactive HTML Christmas snow globe Skill — real fluid-physics shake-to-snow, 3D parallax miniature worlds + **custom Brass Photo Frame Globe**, **3D-flippable velvet drawer keepsake photo**, pure Web Audio *Silent Night* music box, **offline PNG postcard export with photo**, and **in-page photo upload studio + one-click self-cloning HTML export**.

---

## 核心亮点 Highlights

- **博物馆级玻璃光学与立体底座**：零外部图片、零 CDN，纯 CSS/SVG/Canvas 构建晶莹玻璃弯月高光、内壁菲涅尔折射、底部液态焦散与车床木纹黄铜底座。
- **双槽位专属合照定制（球内 + 丝绒暗格）**：
  - **槽位 1 — 复古黄铜相框雪景球 (`photo-frame`)**：在玻璃球内立起一座拱形古黄铜纪念相框，两侧环绕串灯雪松、礼盒与红围巾雪人，支持「保人脸偏上 / 居中 / 偏下」人像构图焦点与壁炉暖背光，240+ 雪花与流沙金箔真实飘过合照之前！
  - **槽位 2 — 丝绒暗格回形针夹寄合照**：在底座暗格棉纸信笺中以黄铜回形针斜夹一张复古相纸，**轻点照片可 3D 翻转 180°** 揭示相纸背面的私密寄语！
  - **内置冬日胶片滤镜**：一键切换 `warm-film`（暖冬胶片）、`polaroid`（复古拍立得）与 `original`（原色通透）。
- **页面内「📷 上传照片」工坊 + 无损自克隆导出 HTML**：
  - 打开成品 HTML 即可在浏览器本地选择照片，前端 `<canvas>` 自动按 `≤960px` JPEG 质量 `0.82` 压缩并清除全部 EXIF，绝不上传任何服务器；
  - 一键导出 **`🎁 纯净送礼 HTML`**（自动隐藏上传入口，加 `?edit=1` 可随时重新编辑）或 **`🛠️ 可继续编辑 HTML`**，零依赖、双击离线即开。
- **真实物理「摇一摇起雪」引擎（60fps 高分屏 `<canvas>`）**：支持拖拽摇晃水晶球、点击按钮、按 `Space` 键或晃动手机（`DeviceMotionEvent`）；240+ 雪花、六角雪晶与流沙金箔在球形液体边界内形成真实漩涡、柔撞球壁、缓降并轻落于木屋屋檐、黄铜拱顶与弧形雪坡。
- **多层 3D 视差微缩冬夜世界**：内置 4 套精致手绘 SVG 微缩场景（`cabin` 雪山暖灯木屋、`street` 冬夜欧式街角、`study` 暖灯书桌与猫、`photo-frame` 复古黄铜相框雪景球）。
- **底座实体交互机关**：
  - **拉丝黄铜铭牌 → 丝绒暗格信笺**：标准原生 `<dialog>`，火漆印章 + 3D 可翻转合照 + 棉纸长信。
  - **壁炉灯火机械拨杆**：清脆机械轻响，切换暖窗灯火、树枝串灯、相框背光与袅袅炊烟。
  - **黄铜发条八音盒**：纯 Web Audio 合成清澈温柔的瑞士八音盒版《平安夜》（*Silent Night*）。
  - **离线导出高清明信片 PNG**：纯 Canvas 2D 无污染实时渲染当前雪景、球内合照、灯火与专属题词，生成 `1200×1560` 圣诞纪念明信片。

---

## 内置主题与微缩场景 Built-in Themes & Scenes

| 主题 ID (`style`) | 视觉风格 | 材质与氛围 | 适用对象 |
| :--- | :--- | :--- | :--- |
| `brass` | **古典黄铜玻璃球** | 深红木底座 + 古黄铜 + 午夜墨蓝星空 + 壁炉琥珀暖光 | 恋人、挚友、家人、偏爱复古典雅质感 |
| `felt` | **北欧温暖毛毡童话球** | 浅桦木底座 + 玫瑰香槟金 + 暮蓝夜空 + 暖桃烛光 + 缝线毛毡抽屉 | 闺蜜、孩子、手账/冬日童话爱好者 |
| `aurora` | **极光午夜星辉球** | 乌木石板底座 + 银香槟金属 + 极地深空 + 流动翡翠紫罗兰极光 | 异地思念、星空旅行爱好者、浪漫仪式感 |

内景预设（`scene`）：
- `cabin`（雪山暖灯木屋 · 含门阶橘猫与红围巾雪人）
- `street`（冬夜欧式街角）
- `study`（暖灯书桌与猫）
- `photo-frame`（复古黄铜相框雪景球 · 传入 `--photo` 时自动启用）

预置离线成品示例：[examples/dist/demo.html](./examples/dist/demo.html)（《致小鹿 · 2026 雪夜》，双击即可离线打开，支持直接点顶部 `📷 上传照片` 定制并导出）。

---

## 安装为 Agent Skill

```sh
# 方式 1：安装到 Antigravity 全局技能目录
cp -r xmas-snowglobe-maker ~/.gemini/config/skills/xmas-snowglobe-maker

# 方式 2：安装到当前项目技能目录
cp -r xmas-snowglobe-maker .agents/skills/xmas-snowglobe-maker

# 方式 3：安装到 Claude Code 技能目录
cp -r xmas-snowglobe-maker ~/.claude/skills/xmas-snowglobe-maker
```

---

## 本地 CLI 用法（Python 3.9+ 标准库零依赖）

```sh
# 查看内置主题、微缩场景与照片色调目录
python3 scripts/build_globe.py list-styles

# 校验水晶球 JSON 规范（含本地照片路径校验）
python3 scripts/build_globe.py validate --input examples/demo.json

# 编译为 100% 离线可双击打开的单个 HTML 成品
python3 scripts/build_globe.py build \
  --input examples/demo.json \
  --output examples/dist/demo.html

# 一键嵌入朋友合照 + 暗格合照 + 纯净送礼模式（自动压缩 ≤960px 并去除 EXIF）
python3 scripts/build_globe.py build \
  --input examples/demo.json \
  --output ./photo-snowglobe-gift.html \
  --style brass \
  --photo ./my-photo.jpg \
  --letter-photo ./secret-memory.jpg \
  --photo-filter warm-film \
  --to "小满" \
  --from "阿舟" \
  --monogram "M" \
  --gift-mode
```

---

## 目录结构 Repository Layout

```text
xmas-snowglobe-maker/
├── SKILL.md                  # Agent Skill 指令、自动选型路由与规范守则
├── README.md                 # 中英双语说明与 CLI 快速上手
├── references/
│   └── schema.md             # 完整 JSON Schema、照片字段与实时个性化协议
├── resources/
│   └── template.html         # 100% 离线单文件 HTML/CSS/SVG/Canvas/WebAudio + 照片工坊引擎
├── scripts/
│   └── build_globe.py        # 零第三方依赖校验、本地照片离线压缩嵌入与编译 CLI
└── examples/
    ├── demo.json             # 《致小鹿 · 2026 雪夜》完整示例配置
    └── dist/
        └── demo.html         # 预编译离线单文件成品
```

---

## License

MIT License. Zero third-party runtime dependencies.
