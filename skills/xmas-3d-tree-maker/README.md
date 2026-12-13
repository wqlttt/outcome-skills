# Xmas 3D Tree Maker (`xmas-3d-tree-maker`)

> **100% 离线、零 CDN、可一键替换图片的 Three.js 3D 星光圣诞树 Agent Skill**
>
> A 100% offline, zero-CDN, single-file Three.js WebGL 3D Christmas Tree Agent Skill — featuring replaceable spiraling character/meme/photo sprites (with PNG transparency preservation & client-side one-click white-background removal), 4,400+ GPU-morphable glowing particles with `UnrealBloomPass`, 5 smooth 3D formations (Tree, 3D Heart, Nebula Scatter, Saturn Carousel, Twin-Helix Spiral), 6 lighting themes + custom color wheel, Web Audio holiday celesta music box, offline PNG card snapshot, and in-page Image Studio with pristine self-cloning HTML export.

---

## 核心亮点 Highlights

- **真 Three.js WebGL 3D 质感 + 100% 离线免外链**：内置 MIT 开源协议精简打包的 Three.js v0.187.0（含 `OrbitControls` 与 `UnrealBloomPass` 辉光后处理），零外部 CDN、零生图模型，编译后单个 `.html`（约 774 KB）双击即可在桌面与手机浏览器流畅交互。
- **超丝滑「图片一键替换」双通道（支持表情包刷屏 + 合照回忆树）**：
  - **拖放即换**：把电脑里任意 PNG/JPG/WebP 拖进 3D 画面，0.2 秒即可替换整棵树螺旋环绕的 42 个 3D 挂件！
  - **4 档无损抠图/画框风格**：`透底`（自动保留 PNG 透明通道）、`✨ 去白底`（客户端泛洪算法一键去除纯色/白底，普通 JPG 表情包秒变悬浮 3D 贴纸）、`💎 圆徽`（人像构图水晶徽章）、`📷 拍立得`（星光宽边相纸）。
  - **内置 4 款原创萌偶**：未传图时自带「抱臂小黄崽」「围巾小橘猫」「礼盒小雪熊」「星光垂耳兔」，开箱即享爆款反差萌体验。
  - **散落回忆小相框**：支持额外挂入最多 16 张好友/恋人合照，点击 3D 树上任意挂件或相框即可弹出高清回忆卡片。
- **5 种 3D 粒子实时变形形态（含空格键星云炸裂）**：4,400 颗星尘粒子、螺旋挂件、棱面晶钻与珍珠彩球可在 **圣诞树 / 3D 立体爱心 / 宇宙星云散开 / 旋转木马星环 / 银河双螺旋** 之间丝滑过渡。
- **左侧 6 色光影色球 + 自定义主色调色盘**：一键切换 `星辉流金`、`极光冰蓝`、`粉雪玫瑰`、`翡翠森夜`、`星云幻紫`、`炽金圣诞`，或用顶部彩虹色盘调出任意主色。
- **工坊自克隆导出 + 离线高清 PNG 贺卡**：在浏览器内换完图与文案后，一键下载 **`🎁 纯净送礼 HTML`**（自动隐藏编辑按钮，加 `?edit=1` 可重新打开）或 **`🛠️ 可继续编辑 HTML`**，也可一键保存高清 PNG 圣诞纪念图。

---

## 预置离线示例

直接双击打开：[examples/dist/demo.html](./examples/dist/demo.html)

---

## 安装为 Agent Skill

```sh
# 方式 1：安装到当前项目技能目录
cp -R xmas-3d-tree-maker .agents/skills/xmas-3d-tree-maker

# 方式 2：安装到 Antigravity 全局技能目录
cp -R xmas-3d-tree-maker ~/.gemini/config/skills/xmas-3d-tree-maker

# 方式 3：安装到 Claude Code 全局技能目录
cp -R xmas-3d-tree-maker ~/.claude/skills/xmas-3d-tree-maker
```

---

## 本地 CLI 用法（Python 3.9+ 标准库零依赖）

```sh
# 查看所有主题、3D 形态、内置主角与抠图风格
python3 scripts/build_tree.py list-styles

# 校验 JSON 规范与本地图片路径
python3 scripts/build_tree.py validate --input examples/demo.json

# 编译默认离线单文件成品
python3 scripts/build_tree.py build \
  --input examples/demo.json \
  --output examples/dist/demo.html

# 单张透明 PNG 表情包/角色抠图全树刷屏 + 自定义文案 + 纯净送礼版
python3 scripts/build_tree.py build \
  --input examples/demo.json \
  --output ./custom-3d-tree.html \
  --style starlight \
  --sprite ./my-character.png \
  --sprite-style cutout \
  --caption "没有吧，是你太可爱了" \
  --to "小鹿" --from "阿林" --gift-mode

# 多张好友合照 + 拍立得风格 + 粉雪玫瑰主题
python3 scripts/build_tree.py build \
  --input examples/demo.json \
  --output ./photo-3d-tree.html \
  --style sakura \
  --sprites-dir ./hero-photos \
  --photos-dir ./extra-memories \
  --sprite-style polaroid \
  --to "小满" --from "阿舟" --gift-mode
```

---

## 目录结构

```text
xmas-3d-tree-maker/
├── SKILL.md                          # Agent Skill 指令、自动选型表与工程守则
├── README.md                         # 说明与 CLI 快速上手
├── references/
│   └── schema.md                     # JSON Schema、换图规则与实时个性化合约
├── resources/
│   ├── template.html                 # Three.js 3D 圣诞树 + 换图工坊 + 自克隆导出模板
│   └── vendor/
│       ├── three-bundle.min.js       # 精简打包的离线 Three.js v0.187.0 (MIT)
│       └── LICENSES.txt              # Three.js 开源许可证归档
├── scripts/
│   └── build_tree.py                 # Python 3.9+ 零依赖校验、透明图保底压缩与编译 CLI
└── examples/
    ├── demo.json                     # 默认示例规范
    └── dist/
        └── demo.html                 # 预编译 100% 离线单文件成品
```

---

## License

MIT License. Bundled Three.js runtime is MIT-licensed (see [resources/vendor/LICENSES.txt](./resources/vendor/LICENSES.txt)).
