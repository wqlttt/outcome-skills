# Xmas Pop-Up Card Maker (`xmas-popup-card-maker`)

> **零生图、100% 离线可双击打开的 3D 圣诞立体纸艺贺卡 & 手摇机械八音盒 Agent Skill**
>
> Zero-image-generation, 100% offline, museum-grade interactive 3D Christmas pop-up card Skill — featuring a wax-sealed envelope ceremony, true CSS 3D kirigami folding kinematics, 6 interactive memory-ornament dialogs, and a pure Web Audio hand-cranked mechanical music box compiled into a single standalone `.html` file.

---

## 核心特性 Highlights

- **三段式沉浸礼赠仪式**：
  1. **火漆信封拆封**：冬日书桌飘雪（支持一键暂停）+ 复古北极邮戳与航空邮票 + 定制首字母 3D 火漆印章；点击敲开火漆（合成清脆碎裂声），信封翻盖滑出精装立体卡。
  2. **真 CSS 3D 立体折纸贺卡**：支持 `0°`（烫金合拢封面）到 `180°`（完全摊平）自由拖拽开合滑块，默认平滑展开至 `155°` 黄金观赏角；远山星月、多层剪纸圣诞树、暖窗雪屋与前景礼盒随折痕角度真实折叠与立起，随鼠标产生精致立体视差。
  3. **6 颗记忆彩灯（支持真实合影玻璃彩球）+ 树顶金星终章**：装入照片的彩灯在 3D 圣诞树上化作带金边与球面高光的定制玻璃相片彩球，未装照片则保持古典线雕彩灯；点击奏响清脆钟琴音并弹出和纸胶带复古相框 `<dialog>` 回忆卡；集齐 `6/6` 自动点亮树顶金星并洒下金色星芒。
  4. **纯 Web Audio 手摇机械八音盒**：支持画圆拖拽黄铜摇柄、按住手摇或一键**自动上发条 20s**；黄铜齿轮、带针滚筒与 14 齿钢片音梳实时联动振动，合成空灵金属音片音色（内置《铃儿响叮当》/《祝你圣诞快乐》切换），松手后凭物理角动量自然减速停摆。
- **离线照片工坊 & 一键自克隆送礼导出**：
  - 点击右上角「📷 上传照片」打开原生 `<dialog>` 照片工坊，支持**一次多选自动填入 6 颗彩灯**、实时切换**暖冬胶片 / 复古拍立得 / 原色通透**滤镜、人像构图焦点（保人脸偏上 / 居中 / 偏下）与收发署名。
  - 所有照片在本地浏览器经 `<canvas>` 自动压缩至 ≤960px JPEG（~40–80 KB）并彻底剥离 EXIF 隐私信息，无需联网。
  - 一键导出 **🎁 纯净送礼 HTML**（`giftMode: true`，隐藏上传按钮，收件人打开即是完整未拆封火漆信封，附加 `?edit=1` 可随时重新解锁编辑）或 **🛠️ 可继续编辑 HTML**。
- **零外部依赖、100% 离线单文件交付**：不调用任何生图 API、不引入外部 CDN/字体，通过 Python 3 标准库脚本编译为单个 `.html` 文件（构建期支持 `--photos-dir` 自动压缩嵌入本地照片文件夹），双击即可在电脑或平板浏览器打开，并内置带相框照片排版的 `@media print` 纪念页打印视图。
- **实时个性化（CLI / URL / `postMessage` 三通）**：支持构建参数覆盖、URL 参数直改（`?to=小鹿&from=阿林&monogram=L%26A&theme=nordic&photoFilter=polaroid`）以及面向展示画廊的 `xmas-personalize` / `xmas-open-photo-studio` `postMessage` 联动。

---

## 内置三大主题 Built-in Themes

| 主题 ID | 视觉风格 | 配色质感 | AI 自动选型场景 | 默认氛围 |
| :--- | :--- | :--- | :--- | :--- |
| `victorian` | **维多利亚深绿烫金剪纸** | 深松绿 `#0d261f` · 绯红 `#8c1d28` · 古典金箔 `#e8c574` · 棉纸奶白 | 伴侣/挚友、高级复古仪式感礼赠（默认） | 壁炉暖夜 (`hearth`) |
| `nordic` | **北欧雪白木刻版画** | 峡湾夜蓝 `#18293a` · 雪白纸 `#f6f4ef` · 浆果红 `#c94132` · 云杉绿 `#2e5c4c` | 清冷极简审美、设计师朋友、极光雪夜、雅致祝福 | 极光雪夜 (`aurora`) |
| `gingerbread` | **温暖姜饼可可手绘** | 烘焙可可 `#2b1a12` · 香草糖霜 `#f9eedc` · 姜饼焦糖 `#c46d3b` · 蜂蜜金 `#d99b38` | 家人/闺蜜/孩子、温暖童趣、烘焙暖棕手账感 | 壁炉暖夜 (`hearth`) |

预置离线成品示例：[examples/dist/demo.html](./examples/dist/demo.html)（献给小鹿 · `victorian` 维多利亚深绿烫金版）

---

## 安装为 Agent Skill

本目录即为完整标准 Agent Skill，支持 Antigravity、Claude Code、Codex 等主流 Agent：

```sh
# 方式 1：安装到 Antigravity 全局技能目录
cp -R xmas-popup-card-maker ~/.gemini/config/skills/xmas-popup-card-maker

# 方式 2：安装到当前项目本地技能目录
cp -R xmas-popup-card-maker .agents/skills/xmas-popup-card-maker

# 方式 3：安装到 Claude Code 技能目录
cp -R xmas-popup-card-maker ~/.claude/skills/xmas-popup-card-maker
```

安装后可直接对 AI 说：
- *“帮我给女朋友小鹿做一张 3D 圣诞立体贺卡，寄件人阿林，火漆印 L&A，加 6 个我们今年的回忆彩蛋和手摇八音盒，输出一个可以直接发她的离线 HTML。”*
- *“用北欧雪白木刻风给团队设计师做一张极光雪夜圣诞立体卡。”*

---

## 本地 CLI 用法（零第三方依赖）

构建脚本 `scripts/build_card.py` 仅使用 Python 3.9+ 标准库：

```sh
# 1. 查看内置主题与选型说明
python3 scripts/build_card.py list-styles

# 2. 校验贺卡内容配置 JSON
python3 scripts/build_card.py validate --input examples/demo.json

# 3. 编译 100% 离线单文件 HTML
python3 scripts/build_card.py build \
  --input examples/demo.json \
  --output examples/dist/demo.html

# 4. 命令行快速定制收件人、署名、火漆字母、批量内嵌本地照片文件夹并开启纯净送礼模式
python3 scripts/build_card.py build \
  --input examples/demo.json \
  --output examples/dist/nordic-demo.html \
  --style nordic \
  --to "小鹿" \
  --from "阿林" \
  --monogram "L&A" \
  --photos-dir ./photos \
  --photo-filter warm-film \
  --gift-mode
```

---

## 目录结构 Repository Layout

```text
xmas-popup-card-maker/
├── SKILL.md                   # Agent Skill 主指令、自动选型表与创作流程
├── README.md                  # 项目说明、主题总览与 CLI 指南
├── references/
│   └── schema.md              # card.json 完整字段规范与实时个性化协议
├── resources/
│   └── template.html          # 100% 离线单文件 HTML/CSS 3D/SVG/WebAudio 引擎模板
├── scripts/
│   └── build_card.py          # Python 标准库校验与编译 CLI
└── examples/
    ├── demo.json              # 献给「小鹿」的完整定制示例数据
    └── dist/
        └── demo.html          # 预编译离线单文件成品
```
