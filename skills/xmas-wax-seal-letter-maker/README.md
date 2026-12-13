# Xmas Wax-Seal Letter Maker (`xmas-wax-seal-letter-maker`)

> **零生图、100% 离线单文件、三幕式交互圣诞火漆棉纸信笺与极地特快车票 Agent Skill**
>
> Zero-image-generation, 100% offline single-file interactive HTML Christmas letter Skill — featuring a 3D cracking wax-seal envelope, tri-folded cotton paper unfolding, a draggable flickering beeswax candle that reveals invisible lemon-juice ink, a personalized *Polar Express* ticket with an interactive brass star hole-punch, procedural WebAudio foley, live personalization, and print-to-PDF keepsake layout.

---

## 核心亮点 Highlights

- **第一幕 · 冬夜木桌与 3D 火漆封蜡信封**：柔和飘雪窗景、松枝冬青、复古邮票（`25¢ · NORTH POLE EXPRESS`）与波浪邮戳，中央一枚带专属浮雕首字母的立体火漆印章。轻按即可伴随清脆**蜡裂声与棉纸摩挲声**震裂火漆、3D 掀开内衬信封盖并缓缓抽出三折信笺。
- **第二幕 · 三折棉纸展信 + 夹寄复古照片翻面寄语 + 拖动蜡烛烘烤隐形墨水（招牌交互）**：棉纸沿真实折痕平展；信笺中可夹寄一张带**黄铜回形针、古董金相角与花边卡纸**的复古照片（`letterPhoto`），点击即可 **3D 翻面**阅读带邮戳的背面手写悄悄话（`letterPhotoBackNote`），还可选开启 **🔥 烛火温热显影（`candleDevelopPhoto`）**，让照片初始呈泛黄未显影态，拖动蜂蜡烛靠近（或点击 `烘烤显影照片`）温热显影！同时可将蜡烛拖至空白密语带上方烘烤出暖焦糖柠檬汁密语（`0/3 → 3/3`）。
- **第三幕 · 复古极地特快纪念车票 + 金边椭圆乘客肖像 + 真实星形检票打孔**：随信附赠带雕花边框（Guilloché）、票号与专属路线/承诺的复古车票，支持在持票人旁嵌入一枚 **58×72px 金边椭圆复古登车肖像（`ticketPhoto`）**。点击检票目标或使用 `使用检票钳打孔`，黄铜检票钳咬合发声（`KA-CHUNK!`），在票根切出**真正透出木桌底纹的星形镂空孔**并飘落纸屑，三孔打满后落下 `已检票 · 准予登车` 印章。
- **浏览器内照片定制台 & 一键纯净送礼克隆导出**：无需代码，打开 HTML 后点击顶部 **「📷 上传照片」**，即可本地压缩上传两张合影/头像（纯 Canvas 压缩并自动清除 EXIF，零上传服务器）、调整保人脸焦点与照片色调（暖冬胶片 / 复古拍立得 / 原色通透）、编辑背面寄语与烛火显影开关，并一键点击 **「🎁 导出纯净送礼 HTML」** 生成**未拆封火漆信封、内嵌照片、自动隐藏上传按钮**的纯净离线赠礼文件（加 `?edit=1` 可随时重新唤出定制台）。
- **100% 离线零 CDN & 实时个性化**：零外部网络请求、内置 WebAudio 程序化拟音、尊重 `prefers-reduced-motion` 并内置 `暂停飘雪` / `静音` / `打印信笺与车票` 控件（打印时照片始终自动全清显影）；支持 URL 参数与 `postMessage` 实时替换收信人、寄信人、火漆字母、照片色调与主题。

---

## 内置三大主题 Built-in Themes

| 主题 ID | 视觉主题 | 色彩与材质氛围 | 适用场景（AI 自动命中） |
| :--- | :--- | :--- | :--- |
| `burgundy` | **酒红火漆棉纸古典信** | 深红木桌 `#1d1210` · 暖奶油棉纸 `#faf3e6` · 酒红火漆 `#8f1d24` · 古董金 `#cfa14a` | 恋人、挚友、家人、深情壁炉平安夜长信（默认） |
| `pine` | **松林烫金极地冬夜信** | 深松林石板桌 `#0f1d1b` · 霜白羊皮纸 `#f5f2ea` · 祖母绿火漆 `#1d5a46` · 香槟金 `#dfc174` | 极地特快派对邀约、北欧冬夜、朋友与孩子的奇幻来信 |
| `ivory` | **暖白炉火手写私语信** | 浅暖亚麻桌 `#e9dfd1` · 晨光暖白纸 `#fffdf8` · 陶土玫瑰火漆 `#b24c3e` · 古铜墨 `#5c3d2e` | 师长、前辈、客户致谢、温柔克制的岁末手写信 |

预置离线成品示例：[examples/dist/demo.html](./examples/dist/demo.html)（收信人：**小鹿** · 寄信人：**阿林** · 火漆：**L**）。

---

## 安装为 Agent Skill

```sh
# 方式 1：安装到 Antigravity 全局技能目录
cp -R xmas-wax-seal-letter-maker ~/.gemini/config/skills/xmas-wax-seal-letter-maker

# 方式 2：安装到当前项目本地技能目录
cp -R xmas-wax-seal-letter-maker .agents/skills/xmas-wax-seal-letter-maker

# 方式 3：用于 Claude Code
cp -R xmas-wax-seal-letter-maker ~/.claude/skills/xmas-wax-seal-letter-maker
```

安装后可直接对 AI 说：
- *“帮我写一封给小鹿的 2026 圣诞火漆信，署名阿林，火漆用 L，藏三句烤蜡烛才看得见的悄悄话，再附一张去 2027 万事胜意站的极地特快车票。”*
- *“用松林烫金主题（pine）做一封圣诞派对邀请火漆信，发给团队伙伴。”*

---

## 本地 CLI 用法（零第三方依赖）

打包工具 `scripts/build_letter.py` 仅使用 Python 3.9+ 标准库：

```sh
# 查看支持的三大主题与选型说明
python3 scripts/build_letter.py list-styles

# 校验信笺 JSON 规范
python3 scripts/build_letter.py validate --input examples/demo.json

# 编译为 100% 离线可双击打开的单文件 HTML
python3 scripts/build_letter.py build \
  --input examples/demo.json \
  --output examples/dist/demo.html

# 快速覆盖主题与收寄信人，一键定制专属版本
python3 scripts/build_letter.py build \
  --input examples/demo.json \
  --output examples/dist/pine-gift.html \
  --style pine \
  --to "星河" \
  --from "林深" \
  --monogram "X"

# 嵌入信笺夹寄合影 + 极地特快椭圆头像 + 开启烛火温热显影 + 导出纯净送礼版
python3 scripts/build_letter.py build \
  --input examples/demo.json \
  --output examples/dist/photo-gift.html \
  --letter-photo ./photos/winter-us.jpg \
  --ticket-photo ./photos/portrait.jpg \
  --candle-develop-photo \
  --photo-filter warm-film \
  --gift-mode
```

> 离线压缩说明：CLI 构建时内置零依赖 `embed_photo()` 管线（macOS `sips` → `PIL.Image` → 原生 base64 回退），自动将信笺照片压缩至长边 ≤ `960px`、车票头像 ≤ `480px`（JPEG 质量 `82`）并剥离全部 EXIF/GPS 隐私元数据；浏览器内「📷 上传照片」同样通过纯本地 `<canvas>` 完成压缩、清除 EXIF 与零污染克隆导出。

### 分享与实时个性化（URL 参数 / `postMessage`）

打开生成的 `.html` 时，可直接附加查询参数定制：
```text
demo.html?to=星河&from=林深&monogram=X&theme=pine&photoFilter=warm-film
# 若在纯净送礼版（giftMode=true）中想再次修改照片，可附加：
photo-gift.html?edit=1
```

在画廊或父页面 `<iframe>` 中，可发送 `postMessage` 实时无刷新切换：
```js
iframe.contentWindow.postMessage({
  type: 'xmas-personalize',
  recipient: '星河',
  sender: '林深',
  monogram: 'X',
  theme: 'pine'
}, '*');
```

---

## 目录结构 Repository Layout

```text
xmas-wax-seal-letter-maker/
├── SKILL.md                  # Agent Skill 主指令、自动选型表与 5 步创作流程
├── README.md                 # 中英文双语说明、CLI 与实时定制指南
├── references/
│   └── schema.md             # 完整 letter.json 数据规范与 data-slot 契约
├── resources/
│   └── template.html         # 100% 离线零 CDN 交互式三幕信笺引擎模板
├── scripts/
│   └── build_letter.py       # Python 3.9+ 零依赖校验与单文件打包 CLI
└── examples/
    ├── demo.json             # 「给小鹿的 2026 圣诞火漆信」完整示例配置
    └── dist/
        └── demo.html         # 预编译离线成品（双击即可打开）
```
