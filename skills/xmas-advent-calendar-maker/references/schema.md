# Advent Calendar JSON Schema (`calendar.json`)

This specification defines the structured JSON input consumed by `scripts/build_calendar.py` to compile a single-file, 100% offline interactive Christmas Advent Calendar (`.html`).

---

## Top-Level Object

```json
{
  "id": "xiaolu-2026-xmas",
  "year": 2026,
  "title": "2026 圣诞倒数盲盒",
  "subtitle": "推开 12 扇暖灯小窗，收集一整年的冬日心意",
  "theme": "manor",
  "photoFilter": "polaroid",
  "giftMode": false,
  "recipient": "小鹿",
  "sender": "阿林",
  "monogram": "L",
  "unlockAllByDefault": true,
  "decemberStartDay": 13,
  "doors": [ ... ],
  "finale": { ... }
}
```

### Top-Level Fields

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `id` | `string` | Yes | Unique slug (e.g. `"xiaolu-2026-xmas"`). Used to namespace `localStorage` persistence for opened doors, redeemed coupons, and solved riddles. |
| `year` | `integer` | No | Display year (defaults to `2026`). |
| `title` | `string` | Yes | Main calendar title shown on the architectural nameplate and browser `<title>`. |
| `subtitle` | `string` | No | Warm subtitle under the nameplate (supports `{recipient}`, `{sender}`, `{monogram}` live personalization tokens). |
| `theme` | `string` | Yes | Visual theme ID: `"manor"` \| `"mahogany"` \| `"nordic-wood"`. Can be overridden at build time via `--style` or live via URL/postMessage. |
| `photoFilter` | `string` | No | Photo tone filter applied to embedded/uploaded Polaroid photos: `"polaroid"` (default, vintage instant film) \| `"warm-film"` (cozy warm film) \| `"original"` (clean natural color). Overridable via `--photo-filter`, in-page Photo Upload Studio, URL `?photoFilter=...`, or `postMessage`. |
| `giftMode` | `boolean` | No | Defaults to `false`. When `true` (or built with `--gift-mode` / exported via **「🎁 导出纯净送礼 HTML」**), hides the top-bar **「📷 上传照片」** studio button for a pure recipient gift experience (still accessible with `?edit=1`). |
| `recipient` | `string` | Yes | Recipient display name (e.g. `"小鹿"`). Bound to `data-slot="recipient"` across the entire UI. |
| `sender` | `string` | Yes | Sender display name (e.g. `"阿林"`). Bound to `data-slot="sender"` across the entire UI. |
| `monogram` | `string` | No | 1–2 character crest monogram (e.g. `"L"`). Defaults to the first character of `recipient`. Bound to `data-slot="monogram"`. |
| `unlockAllByDefault` | `boolean` | No | Defaults to `true` (`畅拆体验模式`) so recipients/reviewers can immediately unwrap all doors; users can switch to `按日期解锁模式` anytime in the header. |
| `decemberStartDay` | `integer` | No | Starting December date (`1`–`24`) for Date Unlock Mode. Defaults to `1` (Dec 1..N, so Dec 1–today stay open while future December dates lock). |
| `doors` | `array` | Yes | Ordered array of **exact length `7`, `12`, or `24`** door objects. |
| `finale` | `object` | Yes | Grand Finale gift letter unveiled once every door has been opened. |

---

## Live Personalization Tokens in Copy

Inside any text field (`subtitle`, `body`, `description`, `quote`, `postscript`, `explanation`, `finale.salutation`, `finale.body`, `finale.closing`), you may embed `{recipient}`, `{sender}`, and `{monogram}`. The runtime parses these into live `<span data-slot="...">` DOM nodes (using `textContent`, never raw `innerHTML`), so URL query params (`?to=...&from=...&monogram=...&theme=...`) and `postMessage({ type: 'xmas-personalize', ... })` update every single occurrence seamlessly.

---

## Door Object (`doors[]`)

```json
{
  "day": 1,
  "dateLabel": "12月13日",
  "motif": "holly",
  "mechanic": "tear",
  "type": "memory",
  "photo": "./photos/snow-walk.jpg",
  "photoPosition": "50% 22%",
  "photoCaption": "雪落在围巾上，手心却一直滚烫",
  "content": { ... }
}
```

### Shared Door Fields

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `day` | `integer` | Yes | Door number, sequential `1` through `N` (`7`, `12`, or `24`). |
| `dateLabel` | `string` | No | Optional date label (e.g. `"12月13日"`). Auto-computed from `decemberStartDay + day - 1` if omitted. |
| `motif` | `string` | No | Miniature decorative SVG motif on the door exterior. Supported values: `holly`, `sleigh`, `cocoa`, `mitten`, `star`, `deer`, `wreath`, `bell`, `candle`, `snowflake`, `tree`, `gift`. Auto-assigned cyclically if omitted. |
| `mechanic` | `string` | Yes | Physical unwrapping interaction inside the modal dialog: `"tear"` (kraft-paper perforated tear strip) \| `"scratch"` (HTML5 Canvas gold-foil scratch-off) \| `"shutter"` (3D twin wooden shutters). |
| `type` | `string` | Yes | Card archetype revealed beneath the mechanic: `"memory"` \| `"coupon"` \| `"riddle"` \| `"whisper"`. |
| `photo` | `string` | No | Optional local image file path (resolved relative to the JSON file's directory or CWD; automatically resized to ≤960px JPEG @ 82% with EXIF stripped at build time) or an existing offline `data:image/...` URI. External `http(s)://` URLs are rejected to keep builds 100% offline. On `memory` doors, renders full-frame inside `.polaroid-frame` with a 2.4-second darkroom developing animation on unwrap (falling back to the SVG `scene` when omitted). On `coupon`, `riddle`, and `whisper` doors, renders as a charming tucked-in mini-Polaroid frame inside the card. Doors with a photo also display a subtle golden camera badge on the calendar facade. |
| `photoPosition` | `string` | No | Optional CSS `object-position` framing hint for `photo`. Defaults to `"50% 22%"` (upper-center bias to preserve faces). Studio presets: `"50% 22%"` (`偏上保人脸`), `"50% 50%"` (`居中`), `"50% 78%"` (`偏下`). |
| `photoCaption` | `string` | No | Optional handwritten-style Polaroid caption displayed beneath the photo (on `memory` doors, takes precedence over `content.caption` when a photo is present; on `coupon`/`riddle`/`whisper` doors, prints on the mini-Polaroid bottom margin). Supports `{recipient}` / `{sender}` tokens. |
| `content` | `object` | Yes | Type-specific payload documented below. |

---

## Content Payloads by `type`

### 1. `memory` — 年度回忆拍立得卡 (Polaroid Memory Card)

```json
{
  "title": "鼓楼初雪与糖炒栗子",
  "date": "2026.01.18",
  "location": "北京 · 鼓楼东大街",
  "scene": "snow-walk",
  "caption": "雪落在围巾上，手心却一直滚烫",
  "body": "那天傍晚突然飘起大雪，{recipient}执意要把热乎乎的糖炒栗子塞进{sender}大衣口袋暖手……"
}
```

- `title` (`string`, required): Memory headline.
- `date` (`string`, required): Date stamp printed on the Polaroid frame.
- `location` (`string`, required): Place tag shown beside the date.
- `scene` (`string`, optional): Built-in bespoke SVG winter vignette key: `"snow-walk"` \| `"hotpot-night"` \| `"cocoa-cafe"` \| `"christmas-market"` \| `"midnight-train"` \| `"fireplace-cat"` \| `"starry-roof"`. Defaults to `"snow-walk"`.
- `caption` (`string`, optional): Short handwritten-style Polaroid margin caption.
- `body` (`string`, required): Personal narrative note (supports `{recipient}` / `{sender}`).
- `svg` (`string`, optional): Custom inline `<svg viewBox="0 0 320 190">...</svg>` artwork to override `scene`.

### 2. `coupon` — 可盖章核销的专属兑换券 (Redeemable Custom Voucher)

```json
{
  "title": "热红酒微醺夜兑换券",
  "subtitle": "肉桂橙皮慢炖 + 电影连映两部",
  "description": "凭此券随时召唤{sender}备好肉桂、丁香与甜橙，慢火熬一锅热红酒，再挑两部{recipient}最爱的冬日老电影。",
  "validity": "永久有效 · 随时核销",
  "code": "XMAS-2026-02",
  "stampText": "已核销 · 永久有效",
  "icon": "cocoa"
}
```

- `title` (`string`, required): Voucher headline.
- `subtitle` (`string`, optional): Short perk summary under the headline.
- `description` (`string`, required): Detailed redemption promise.
- `validity` (`string`, required): Validity/terms line.
- `code` (`string`, optional): Voucher serial code (auto-generated if omitted).
- `stampText` (`string`, optional): Text printed inside the crimson rubber stamp (defaults to `"已核销 · 永久有效"`).
- `icon` (`string`, optional): Motif icon key displayed on the voucher crest.

### 3. `riddle` — 冬日趣味小猜谜 (Interactive Winter Riddle)

```json
{
  "title": "壁炉边的冬日小谜题",
  "question": "它披着一层白雪糖霜，越是在寒冷的夜里越让人想捧在手心；没有火焰，却能把指尖和心情一起捂热。它是什么？",
  "options": [
    "一杯飘着棉花糖的热可可",
    "一盏挂在屋檐上的冰棱灯",
    "一只藏在袜子里的松果"
  ],
  "answerIndex": 0,
  "hint": "提示：闻起来有淡淡的巧克力香气哦～",
  "explanation": "答对啦！就像这杯热可可一样，愿{recipient}整个冬天都被甜甜的暖意包围。"
}
```

- `title` (`string`, required): Riddle card title.
- `question` (`string`, required): The riddle prompt.
- `options` (`string[]`, required): Exactly **3** answer choices.
- `answerIndex` (`integer`, required): Zero-based index (`0`, `1`, or `2`) of the correct choice.
- `hint` (`string`, optional): Gentle hint shown when an incorrect option is clicked.
- `explanation` (`string`, required): Celebratory message revealed upon choosing the correct answer.

### 4. `whisper` — 暖心圣诞密语 (Letterpress Holiday Whisper)

```json
{
  "title": "冬夜的秘密偏爱",
  "quote": "世界很大、冬天很长，但只要想到有你在同一座城市亮着灯，风雪就都成了温柔的背景音。",
  "postscript": "P.S. 今晚记得早点盖好被子，{recipient}，圣诞快乐。—— {sender}"
}
```

- `title` (`string`, required): Card header title.
- `quote` (`string`, required): Central poetic blessing or whisper.
- `postscript` (`string`, required): Warm closing postscript / signature line.

---

## Finale Object (`finale`)

Revealed when all `N` doors have been opened (igniting the attic Christmas star and launching golden snow fireworks):

```json
{
  "badge": "2026 圣诞全收集纪念",
  "title": "致 {recipient} 的平安夜终极回信",
  "salutation": "亲爱的 {recipient}：",
  "body": "当你推开最后一扇小窗、点亮屋顶的圣诞星时，这 12 份被小心收藏的冬日心意就全部交到你手里啦……",
  "closing": "圣诞快乐，岁岁常安。\n永远偏爱你的 {sender}",
  "ps": "所有未使用的兑换券都将永久保存在你的专属卡包里，随时等{recipient}盖章召唤。"
}
```

- `badge` (`string`, optional): Crest ribbon label above the finale title.
- `title` (`string`, required): Finale dialog heading.
- `salutation` (`string`, required): Opening greeting.
- `body` (`string`, required): Multi-sentence closing gift letter (newlines `\n` render as paragraphs).
- `closing` (`string`, required): Sign-off block.
- `ps` (`string`, optional): Postscript footer note.
