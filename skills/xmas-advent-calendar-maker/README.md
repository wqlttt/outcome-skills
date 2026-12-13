# Xmas Advent Calendar Maker (`xmas-advent-calendar-maker`)

> **典藏级、100% 离线单文件交互式圣诞倒数盲盒 Agent Skill**
>
> Build breathtaking, zero-CDN, single-file HTML Christmas Advent Calendars (7 / 12 / 24 doors) with an architectural winter house facade, 3 tactile unwrapping mechanics, 4 bespoke surprise card archetypes, WebAudio sound effects, and live recipient/sender personalization.

---

## 核心亮点 Highlights

- **建筑感圣诞倒数盲盒立面（SVG + CSS）**：尖顶落雪屋檐、会冒轻烟的暖色烟囱、随收集进度逐一点亮的屋檐暖灯花环、可随全收集点亮的阁楼圣诞星，以及专属铭牌（`致 小鹿 · 2026 圣诞倒数盲盒`）。
- **3 种真实物理手感拆封机关（原生 `<dialog>` 顶层交互）**：
  - **沿虚线撕开牛皮纸封口（`tear`）**：拖拽拉条沿虚线撕开封签 + 合成纸张撕裂声 + 键盘一键撕开无障碍入口。
  - **刮刮乐金粉涂层（`scratch`）**：真实 HTML5 `<canvas>` `destination-out` 金属金粉涂层，鼠标/手指刮开超过 45% 自动散开金粉揭晓惊喜 + 一键吹散入口。
  - **推开欧式双扇木百叶窗（`shutter`）**：点击或拖开双扇 3D 木百叶窗，暖光涌出呈现卡片。
- **4 类走心盲盒内容卡 + 真实朋友照片拍立得暗房显影**：
  - **年度回忆拍立得（`memory`）**：支持放入真实朋友合照与纪念照，拆封瞬间触发 **2.4 秒拍立得暗房显影动效**（从过曝朦胧棕褐底片渐变为温暖成片；自动尊重 `prefers-reduced-motion`），内置 `复古拍立得` / `暖冬胶片` / `原色通透` 3 套滤镜与人脸保护裁切（默认 `50% 22%`）；未上传照片时自动优雅回退至内置精致冬日场景矢量插画。
  - **可盖章核销专属兑换券（`coupon`）**：印有持券人与签发人姓名，支持附加一张和纸胶带贴合的迷你拍立得合照，点击 **「立即盖章核销」** 触发红色油墨印章弹性砸章动效 + 拟真砸章音效，核销状态本地持久保存。
  - **冬日趣味小猜谜（`riddle`）**：三选一互动问答（同样支持附加迷你拍立得），答错暖心提示、答对星光庆祝。
  - **暖心圣诞密语（`whisper`）**：烫金压纹信笺卡片与专属落款，可附带迷你拍立得合照；立面门扉上凡藏有照片的小窗还会亮起精致金色相机徽点提示。
- **页面内离线照片工作台 & 纯净自克隆导出（零服务器）**：
  - 点击顶部 **「📷 上传照片」** 打开原生 `<dialog>` 暗房工作台：支持快速修改署名/落款/徽章/滤镜、**一键批量多选或拖拽朋友照片自动填入盲盒**（优先匹配 `memory` 窗口再依次填充其余窗口）、逐窗调整构图重心（`偏上保人脸` / `居中` / `偏下`）与手写短句，客户端 Canvas 自动压缩至 `≤960px` JPEG（约 40–80 KB/张，自动清除 EXIF 隐私信息）。
  - 一键点击 **「🎁 导出纯净送礼 HTML」**，基于未污染原始 DOM 模板克隆出全新未拆封、零核销记录、隐藏上传按钮的单文件送礼版 HTML（如需再次编辑可在链接后加 `?edit=1`）；也支持 **「🛠️ 导出可继续编辑 HTML」** 方便分次打磨。
- **双模式解锁 + 全收集盛典**：顶部支持一键切换 **「畅拆体验模式」**（默认开启，可立即体验全部门窗）与 **「按日期解锁模式」**；集齐所有门窗自动点亮屋顶圣诞星、绽放金色雪夜烟火，并开启终极圣诞回信。
- **零依赖实时个性化**：支持命令行 `--to` / `--from` / `--monogram` / `--style`、链接参数 `?to=...&from=...&monogram=...&theme=...`，以及 `postMessage({ type: 'xmas-personalize', ... })` 实时热更新。

---

## 3 套内置视觉主题 Built-in Themes

| Theme ID | 视觉风格 | 适用场景（AI 自动选型） | 色彩与材质 |
| :--- | :--- | :--- | :--- |
| `manor` | **欧式暖灯雪夜老洋房**（默认） | 情侣/挚友年度回忆、浪漫雪夜、温暖童话氛围 | 午夜蓝雪夜 `#101b2d` · 暖砖奶油立面 · 金色窗光 `#f5c76b` |
| `mahogany` | **复古红木黄铜百宝格** | 典藏级仪式感、送伴侣/长辈、珍贵信笺与高质感礼券 | 胡桃红木 `#26120e` · 拉丝黄铜 `#d8ab54` · 丝绒酒红 `#7a1c24` |
| `nordic-wood` | **北欧松木红白手作盒** | 闺蜜/家人/亲子互动、清新手作、趣味猜谜与投喂券 | 白桦松木 `#efe4d2` · 北欧浆果红 `#b8322c` · 云杉松绿 `#264e3e` |

---

## 安装为 Agent Skill

```sh
# 方式 1：安装到 Antigravity 全局技能目录
cp -R xmas-advent-calendar-maker ~/.gemini/config/skills/xmas-advent-calendar-maker

# 方式 2：安装到当前项目本地技能目录
cp -R xmas-advent-calendar-maker .agents/skills/xmas-advent-calendar-maker

# 方式 3：用于 Claude Code
cp -R xmas-advent-calendar-maker ~/.claude/skills/xmas-advent-calendar-maker
```

---

## 本地 CLI 用法（Python 3.9+ 零第三方依赖）

```sh
# 1. 查看内置 3 套视觉主题
python3 scripts/build_calendar.py list-styles

# 2. 校验日历内容 JSON 规范
python3 scripts/build_calendar.py validate --input examples/demo.json

# 3. 编译为 100% 离线单文件 HTML（支持覆盖主题、署名、批量照片目录压缩内嵌与纯净送礼模式）
python3 scripts/build_calendar.py build \
  --input examples/demo.json \
  --output examples/dist/demo.html \
  --style manor \
  --to "小鹿" \
  --from "阿林" \
  --monogram "L" \
  --photos-dir ./my-photos \
  --photo-filter polaroid \
  --gift-mode
```

CLI 照片参数说明：
- `--photos-dir <dir>`：自动扫描目录内图片并按文件名排序，优先匹配尚未配图的 `memory` 窗口，再顺次匹配其余窗口；自动调用 macOS `sips`（无 `sips` 时回退 Pillow / stdlib）缩放至最长边 ≤960px、JPEG 质量 82 压缩并剥离 EXIF 隐私元数据后内嵌为离线 Data URI。
- `--photo-filter polaroid|warm-film|original`：设置拍立得暗房氛围滤镜（默认 `polaroid`）。
- `--gift-mode`：设置 `giftMode: true`，隐藏顶部 **「📷 上传照片」** 按钮输出纯净送礼版（浏览器地址加 `?edit=1` 仍可重新呼出编辑）。

预置成品示例：[examples/dist/demo.html](./examples/dist/demo.html)（12 扇门完整互动版，双击即可在浏览器离线体验）。

---

## 目录结构 Repository Layout

```text
xmas-advent-calendar-maker/
├── SKILL.md                  # Agent Skill 主指令、自动选型路由与创作流程
├── README.md                 # 项目总览与 CLI 快速指南
├── references/
│   └── schema.md             # 完整 JSON 数据结构与个性化占位符规范
├── resources/
│   └── template.html         # 100% 离线单文件 HTML/CSS/SVG/Canvas/WebAudio 引擎模板
├── scripts/
│   └── build_calendar.py     # 零依赖校验与编译 CLI（list-styles / validate / build）
└── examples/
    ├── demo.json             # 12 窗完整示例配置（致小鹿 · 来自阿林）
    └── dist/
        └── demo.html         # 编译好的单文件成品示例
```
