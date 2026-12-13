# Outcome Skills (`outcome-skills`)

> **6 套零生图、零外链、100% 离线单文件 HTML 交互成品 Agent Skills 合集**
>
> A curated collection of **6 zero-image-generation, zero-CDN, 100% offline single-file HTML creative Agent Skills** — delivering tactile interactive Christmas gifts (including an offline Three.js WebGL 3D starlight tree with live animated GIF sprites) and silent illustrated interactive flipbooks for kids. Every skill compiles into a single double-click `.html` deliverable with zero external runtime dependencies.

---

## 核心特性 Highlights

- **零生图 + 零外链离线交付**：全部成品基于手绘分层 SVG、CSS 3D 折纸物理、HTML5 Canvas 粒子/流体模拟、`Rough.js` / `StPageFlip` 与离线内置 `Three.js` WebGL + 纯 Web Audio 合成声音，不依赖任何在线 CDN 或图像生成模型，编译为**单个 `.html` 文件**双击即开，直接发微信/邮件分享。
- **开箱即用标准 `skills/` 结构**：完全兼容 `npx skills add`、**Antigravity**、**Claude Code**、**Codex**、**Cursor** 等主流 Agent，一次安装全部可用，也可按需单选。
- **零第三方依赖 CLI**：所有技能自带纯 Python 3.9+ 标准库构建脚本（`list-styles` / `validate` / `build`），支持批量传图、动图内嵌、署名定制与一键输出纯净送礼版。
- **网页端所见即所得定制 & 自克隆导出**：圣诞礼物系列均内置网页照片/动图工坊，支持客户端自动压缩与 EXIF 隐私剥离、一键导出全新未拆封的**纯净单文件 HTML 礼物**。

---

## 收录技能一览 Skills Catalog

### 🎄 圣诞交互礼物系列（5 套）

| Skill 目录 | 成品形态 | 核心玩法与亮点 | 内置画风 | 预编译独立 Demo |
| :--- | :--- | :--- | :--- | :--- |
| **[`xmas-3d-tree-maker`](./skills/xmas-3d-tree-maker/)** | ✨ Three.js 3D 星光换图圣诞树 | 离线 Three.js WebGL + `UnrealBloomPass` + 6,800+ 四角星芒粒子 + 3 颗流光彗星 + 96 枚 PBR 水晶挂饰 → **拖拽任意图片/透明 PNG/动态 GIF 实时播放**（一键去白底 + 荧光金边）→ **树/爱心/星云/星环/双螺旋 5 形态变形** → **一键清屏 / 纯树拍照 / 60fps 纯 3D 视频录制（含八音盒音轨）** → 一键自克隆 HTML 导出 | `starlight` / `aurora` / `sakura` / `emerald` / `nebula` / `crimson` + 自定义色盘 | [05-xmas-3d-tree.html](./demos/05-xmas-3d-tree.html) |
| **[`xmas-popup-card-maker`](./skills/xmas-popup-card-maker/)** | 🎄 圣诞立体弹窗贺卡 + 手摇八音盒 | 敲破 3D 火漆拆封 → `0°–180°` CSS 3D 立体圣诞树 → **6 颗圆形玻璃相片彩球** & 和纸胶带回忆弹窗 → **纯 WebAudio 手摇黄铜八音盒** | `victorian` / `nordic` / `gingerbread` | [01-xmas-popup-card.html](./demos/01-xmas-popup-card.html) |
| **[`xmas-advent-calendar-maker`](./skills/xmas-advent-calendar-maker/)** | 🎁 圣诞倒数盲盒日历（7/12/24 窗） | 欧式老洋房 3D 门窗 + 畅拆/日期锁双模式 → **牛皮纸撕条 / 金粉刮刮乐 / 木百叶窗** → **2.4 秒拍立得暗房显影** + 批量填图 + **可盖章核销兑换券** | `manor` / `mahogany` / `nordic-wood` | [02-xmas-advent-calendar.html](./demos/02-xmas-advent-calendar.html) |
| **[`xmas-snowglobe-maker`](./skills/xmas-snowglobe-maker/)** | 🔮 掌心圣诞雪景水晶球 | 拖拽/空格/手机摇晃 240+ 雪花液体漩涡 → **球内复古黄铜相框模式（`photo-frame`）** + 丝绒暗格 **3D 可翻转合照** + 壁炉灯火拨杆 + 《平安夜》八音盒 + **含合照明信片 PNG 导出** | `brass` / `felt` / `aurora` | [03-xmas-snowglobe.html](./demos/03-xmas-snowglobe.html) |
| **[`xmas-wax-seal-letter-maker`](./skills/xmas-wax-seal-letter-maker/)** | 🕯️ 火漆密信 & 极地特快车票 | 敲碎 3D 火漆拆封 → 三折棉纸展信 → **拖动蜂蜡烛烘烤隐形墨水** & **可选蜡烛温热显影旧照片**（3D 翻面附言）→ 极地特快**椭圆乘客头像 + 星形镂空检票打孔** | `burgundy` / `pine` / `ivory` | [04-xmas-wax-seal-letter.html](./demos/04-xmas-wax-seal-letter.html) |

> **五合一实时对比展厅**：本地克隆后直接打开 [`christmas-demo-gallery.html`](./christmas-demo-gallery.html)（或运行 `python3 -m http.server` 预览），可在顶部实时切换「送给 / 落款 / 印记 / 画风」同步预览 5 套圣诞互动作品。

### 📚 儿童零生图互动翻页绘本（1 套）

| Skill 目录 | 成品形态 | 核心玩法与亮点 | 内置画风 | 预编译独立 Demo |
| :--- | :--- | :--- | :--- | :--- |
| **[`kids-flipbook-maker`](./skills/kids-flipbook-maker/)** | 📖 6–12 岁儿童零生图互动翻页绘本 | 自动按题材与适龄匹配画风，100% 保证跨页角色一致 → **StPageFlip 拟真卷页 / CSS 3D 精装硬翻** → 翻翻页折纸窗、头灯探照、线索图钉、月相盘、生僻字 `<ruby>` 注音开关 & 一键打印导出 PDF | `papercut`（剪纸科普）/ `sketch`（手绘手账）/ `atlas`（复古博物） | [地下100米](./demos/06-flipbook-underground-100m.html) · [消失的铃声](./demos/07-flipbook-missing-bell-journal.html) · [星海图鉴](./demos/08-flipbook-star-atlas.html) |

---

## 快速安装 Install

### 方式 1：使用 `skills` CLI 一键安装（推荐）

```sh
# 一次性安装全部 6 套 Skills
npx skills add wqlttt/outcome-skills

# 或者只安装指定的某个 Skill
npx skills add wqlttt/outcome-skills --skill xmas-3d-tree-maker
npx skills add wqlttt/outcome-skills --skill kids-flipbook-maker
```

### 方式 2：手动克隆安装到 Antigravity / Claude Code / 项目本地

```sh
git clone https://github.com/wqlttt/outcome-skills.git

# 安装到 Antigravity 全局技能目录
mkdir -p ~/.gemini/config/skills
cp -R outcome-skills/skills/* ~/.gemini/config/skills/

# 或安装到 Claude Code 全局技能目录
mkdir -p ~/.claude/skills
cp -R outcome-skills/skills/* ~/.claude/skills/

# 或安装到当前项目本地技能目录
mkdir -p .agents/skills
cp -R outcome-skills/skills/* .agents/skills/
```

安装完成后直接对 AI 说话即可自动触发对应 Skill，例如：
- *“用 `xmas-3d-tree-maker` 帮我做一棵 Three.js 3D 星光圣诞树，挂满我这张 `./mascot.gif` 动图，支持一键清屏、拍照和录屏。”*
- *“用 `xmas-popup-card-maker` 给女朋友小鹿做一张 3D 圣诞立体贺卡，把 `./photos` 里的 6 张合照做成树上的照片彩球。”*
- *“用 `xmas-advent-calendar-maker` 做一份 12 窗圣诞倒数盲盒，塞进 4 张专属兑换券和我们的年度合照。”*
- *“用 `xmas-snowglobe-maker` 做一个极光主题的掌心照片水晶球，把这张合影放进玻璃球里。”*
- *“用 `xmas-wax-seal-letter-maker` 写一封平安夜火漆密信，藏 3 句要用蜡烛烤出来的悄悄话，再附一张极地特快车票。”*
- *“用 `kids-flipbook-maker` 给 8 岁孩子做一本讲《人体免疫大战》的零生图交互翻页绘本，输出可双击打开的单个 HTML。”*

---

## 本地 CLI 快速构建（零第三方依赖）

所有打包脚本均仅使用 Python 3.9+ 标准库：

```sh
# 1. Three.js 3D 星光换图圣诞树（支持 PNG / JPG / 动态 GIF 原样播放）
python3 skills/xmas-3d-tree-maker/scripts/build_tree.py build \
  --input skills/xmas-3d-tree-maker/examples/demo.json \
  --output ./3d-tree-gift.html \
  --style starlight --sprite ./mascot.gif --sprite-style cutout \
  --caption "没有吧，是你太可爱了" \
  --to "小鹿" --from "阿林" --gift-mode

# 2. 立体弹窗贺卡（批量嵌入合照 + 纯净送礼版）
python3 skills/xmas-popup-card-maker/scripts/build_card.py build \
  --input skills/xmas-popup-card-maker/examples/demo.json \
  --output ./popup-gift.html \
  --to "小鹿" --from "阿林" --monogram "L&A" \
  --photos-dir ./photos --gift-mode

# 3. 倒数盲盒日历（批量照片 + 红木主题）
python3 skills/xmas-advent-calendar-maker/scripts/build_calendar.py build \
  --input skills/xmas-advent-calendar-maker/examples/demo.json \
  --output ./advent-gift.html \
  --to "小鹿" --from "阿林" --style mahogany \
  --photos-dir ./photos --gift-mode

# 4. 掌心雪景水晶球（单张合影自动启用黄铜相框球场景）
python3 skills/xmas-snowglobe-maker/scripts/build_globe.py build \
  --input skills/xmas-snowglobe-maker/examples/demo.json \
  --output ./snowglobe-gift.html \
  --to "小鹿" --from "阿林" --style aurora \
  --photo ./friend.jpg --gift-mode

# 5. 火漆密信 & 极地特快车票
python3 skills/xmas-wax-seal-letter-maker/scripts/build_letter.py build \
  --input skills/xmas-wax-seal-letter-maker/examples/demo.json \
  --output ./letter-gift.html \
  --to "小鹿" --from "阿林" --monogram "L" \
  --letter-photo ./memory.jpg --ticket-photo ./avatar.jpg --gift-mode

# 6. 儿童零生图互动翻页绘本
python3 skills/kids-flipbook-maker/scripts/build_book.py build \
  --input skills/kids-flipbook-maker/examples/papercut-underground.json \
  --output ./underground-100m.html
```

---

## 仓库目录结构 Repository Layout

```text
outcome-skills/
├── README.md
├── LICENSE
├── .gitignore
├── christmas-demo-gallery.html                  # 圣诞 5 合 1 实时署名与画风预览展厅
├── demos/                                       # 8 份预编译、可双击离线试玩的单文件 HTML
│   ├── 01-xmas-popup-card.html
│   ├── 02-xmas-advent-calendar.html
│   ├── 03-xmas-snowglobe.html
│   ├── 04-xmas-wax-seal-letter.html
│   ├── 05-xmas-3d-tree.html
│   ├── 06-flipbook-underground-100m.html
│   ├── 07-flipbook-missing-bell-journal.html
│   └── 08-flipbook-star-atlas.html
└── skills/                                      # 标准 Agent Skills 目录
    ├── xmas-3d-tree-maker/                      # Three.js 3D 星光换图圣诞树（支持动态 GIF & 录屏）
    ├── xmas-popup-card-maker/                   # 圣诞立体弹窗贺卡 + 手摇八音盒
    ├── xmas-advent-calendar-maker/              # 圣诞倒数盲盒日历
    ├── xmas-snowglobe-maker/                    # 掌心圣诞雪景水晶球
    ├── xmas-wax-seal-letter-maker/              # 火漆密信 & 极地特快车票
    └── kids-flipbook-maker/                     # 儿童零生图互动翻页绘本
```

---

## License

MIT License — 详见 [`LICENSE`](./LICENSE)。各技能内置离线第三方库（`Three.js`、`StPageFlip`、`Rough.js`）均遵循其各自的开源许可证（见对应 `resources/vendor/LICENSES.txt`）。
