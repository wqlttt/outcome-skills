# Kids Flipbook Maker (`kids-flipbook-maker`)

> **面向 6–12 岁儿童的零生图、无配音、高交互单文件 HTML 翻页绘本 Agent Skill**
>
> Zero-image-generation, silent, interactive HTML flipbook Skill for ages 6–12 — auto-selects art style, guarantees 100% character consistency, and builds a **single 100% offline-openable `.html` deliverable** with print-to-PDF support.

---

## 核心特性 Highlights

- **零生图模型（Zero Image-Gen）**：完全依靠可复用 SVG 角色组件、纸张投影滤镜、`Rough.js` 实时手绘排线与数学极坐标线描绘制画面，彻底解决 AI 生图“角色跨页变脸”和“文字乱码”难题。
- **AI 智能选型 + 手动指定**：内置选型路由表——用户只需给出主题与孩子年龄，AI 自动匹配最契合的 1 套视觉风格与纸面机关；也支持用户随时指定画风或翻页手感。
- **单文件离线交付（Zero Server）**：不依赖 Node/Vite 服务、无需联网！通过 `scripts/build_book.py` 一键将所选样式、翻页引擎与绘图库按需内联成**单个 `.html` 文件**（约 65–100 KB），双击即可在电脑或 iPad 浏览器打开，也可直接通过微信/邮件分享。
- **双模式翻页物理引擎**：
  - **拟真卷页（`StPageFlip`）**：真实纸张折角拖拽、书脊阴影、硬壳封面与软内页区分。
  - **立体硬翻（`CSS 3D`）**：精装硬纸板翻页手感 + 轻度立体浮起效果。
- **无声纸面互动机关**：翻翻页折纸窗（Lift-the-flap）、头灯探照化石、手绘地图线索图钉（`0/3`）、推理解谜盖章、星官连线/寻北线透视开关、8 相位月相观测盘、桥梁书生僻字 `<ruby>` 注音开关、一键**打印 / 导出 PDF**。

---

## 内置三大风格 Built-in Art Styles

| 风格 ID | 视觉风格 | 适用题材（AI 自动命中） | 适龄 | 预置示例（离线单文件 HTML） |
| :--- | :--- | :--- | :--- | :--- |
| `papercut` | **剪纸科普风**（分层 SVG + 角色组件复用） | 自然科普、人体生物、地下/海洋/太空剖面、奇幻冒险 | 6–10 岁 | [underground-100m.html](./examples/dist/underground-100m.html)（《地下 100 米的秘密》） |
| `sketch` | **手绘手账风**（`Rough.js` 铅笔排线 + 笔记手账） | 校园幽默、侦探解谜、密室推理、成长日记、小实验 | 8–12 岁 | [missing-bell-journal.html](./examples/dist/missing-bell-journal.html)（《六年级探险家笔记：消失的铃声》） |
| `atlas` | **复古博物风**（精密铜版线描 + 金箔星图） | 天文星空、历史地理、古诗词、动植物百科、神话图鉴 | 7–12 岁 | [star-atlas.html](./examples/dist/star-atlas.html)（《星海图鉴：夜空里的隐形地图》） |

---

## 安装为 Agent Skill

本目录即为标准 Agent Skill 结构（包含 `SKILL.md`、`references/`、`resources/`、`scripts/`），收录于统一仓库 [`wqlttt/outcome-skills`](https://github.com/wqlttt/outcome-skills)，支持 Antigravity、Claude Code、Codex 等主流 Agent：

```sh
# 方式 1（推荐）：通过 skills CLI 一键安装
npx skills add wqlttt/outcome-skills --skill kids-flipbook-maker

# 方式 2：克隆仓库后复制到 Antigravity / Claude Code / 项目本地技能目录
git clone https://github.com/wqlttt/outcome-skills.git
cp -R outcome-skills/skills/kids-flipbook-maker ~/.gemini/config/skills/
# 或 .agents/skills/  /  ~/.claude/skills/
```

安装完成后，只需直接对 AI 说：
- *“给 7 岁孩子做一本讲《人体免疫大战》的翻页绘本，不要生图，给我一个能直接打开的 HTML”* → AI 自动选定 **`papercut` 剪纸科普风** + 注音开关 + 翻翻页机关。
- *“给 10 岁小学生做一本校园解谜手账绘本《消失的实验报告》”* → AI 自动选定 **`sketch` 手绘手账风** + `Rough.js` 地图线索收集。
- *“做一本适合 9 岁孩子看的《唐诗里的四季地图》交互翻页书”* → AI 自动选定 **`atlas` 复古博物风** + 图层透视开关。

---

## 本地 CLI 用法（零第三方依赖）

打包脚本 `scripts/build_book.py` 仅使用 Python 3 标准库，支持 `uv run` 或 `python3` 直接运行：

```sh
# 查看支持的风格和自动路由说明
uv run scripts/build_book.py list-styles

# 校验绘本内容 JSON（检查偶数页、SVG 闭合、data-interactive 防误触、逐字 ruby）
uv run scripts/build_book.py validate --input examples/papercut-underground.json

# 编译为 100% 离线可双击打开的单个 HTML 成品
uv run scripts/build_book.py build \
  --input examples/papercut-underground.json \
  --output examples/dist/underground-100m.html

# 可选：指定立体硬翻模式，并隐藏翻页切换按钮以获得极简界面
uv run scripts/build_book.py build \
  --input examples/atlas-star-map.json \
  --output examples/dist/star-atlas.html \
  --engine hard3d \
  --lock-engine
```

---

## 目录结构 Repository Layout

```text
kids-flipbook-maker/
├── SKILL.md                         # Agent Skill 主指令与 AI 自动选型表
├── references/                      # 按需加载的风格手册与数据结构规范
│   ├── book-schema.md
│   ├── style-papercut.md
│   ├── style-sketch.md
│   └── style-atlas.md
├── resources/                       # 离线单文件交付资产
│   ├── shell-template.html          # 纯净单书阅读器 + @media print 导出 PDF
│   ├── styles/                      # 核心布局与 3 套独立主题 CSS
│   └── vendor/                      # 离线内联的 StPageFlip & Rough.js（MIT）
├── scripts/
│   └── build_book.py                # 零依赖校验与单文件打包 CLI
└── examples/
    ├── papercut-underground.json
    ├── sketch-missing-bell.json
    ├── atlas-star-map.json
    └── dist/                        # 3 本可直接双击打开的成品示例 HTML
```

---

## License

MIT License. Bundled offline runtime libraries (`StPageFlip` v2.0.7 and `Rough.js` v4.6.6) are MIT-licensed; see [resources/vendor/LICENSES.txt](./resources/vendor/LICENSES.txt).
