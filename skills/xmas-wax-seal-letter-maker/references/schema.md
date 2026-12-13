# `letter.json` Schema & Personalization Contract

Every interactive wax-seal letter compiled by `scripts/build_letter.py` starts from a single UTF-8 JSON file (`letter.json`). All text fields are plain strings; the builder escapes HTML safely and maps personalized fields onto `[data-slot="..."]` elements for instant live customization.

---

## Full JSON Example Structure

```json
{
  "title": "致小鹿的一封冬夜火漆信 · 2026",
  "theme": "burgundy",
  "recipient": "小鹿",
  "sender": "阿林",
  "monogram": "L",
  "letterPhoto": "./photos/winter-memory.jpg",
  "letterPhotoPosition": "50% 22%",
  "letterPhotoCaption": "2026 冬日合影",
  "letterPhotoBackNote": "那晚初雪很大，可我只记得你捧着热可可笑起来的样子。",
  "candleDevelopPhoto": false,
  "ticketPhoto": "./photos/passenger-portrait.jpg",
  "ticketPhotoPosition": "50% 20%",
  "photoFilter": "warm-film",
  "giftMode": false,
  "envelope": {
    "addressTop": "2026 · 岁末冬夜特快专递",
    "fromSuffix": "北境炉火邮局",
    "stampValue": "25¢",
    "stampTitle": "NORTH POLE EXPRESS",
    "postmarkDate": "DEC 25 2026",
    "postmarkCity": "WINTER POST",
    "sealHint": "轻按火漆印章 · 启封冬夜来信"
  },
  "letter": {
    "crest": "NORTH POLE CORRESPONDENCE · 2026",
    "dateline": "2026年12月24日 · 平安夜 · 窗外初雪",
    "salutationPrefix": "亲爱的",
    "salutationSuffix": "：",
    "openingQuote": "“凡是写给重要之人的信，都值得用火漆封存，再用烛火细读。”",
    "paragraphs": [
      "第一段正文...",
      "第二段正文...",
      "第三段正文...",
      "第四段正文..."
    ],
    "closing": "愿壁炉的微光，替我陪你走过一整年的雪季。",
    "signaturePrefix": "永远想给你带去暖意的",
    "postscript": "P.S. 信笺下方夹着一张极地特快纪念票，别忘了用黄铜检票钳亲手打孔。"
  },
  "secrets": [
    {
      "id": "secret-1",
      "label": "密语 · 壹",
      "promptHint": "此处似乎藏着隐形墨水… 拖动蜡烛靠近烘烤",
      "text": "其实每次听你讲起琐碎日常，我都觉得冬夜一下子暖了好几度。",
      "afterParagraph": 1
    },
    {
      "id": "secret-2",
      "label": "密语 · 贰",
      "promptHint": "纸纹间留有柠檬汁笔迹… 移近烛火慢慢显影",
      "text": "今年偷偷替你记下了三个心愿，明年我们一个一个去兑现。",
      "afterParagraph": 2
    },
    {
      "id": "secret-3",
      "label": "密语 · 叁",
      "promptHint": "最后一行空白处藏着悄悄话… 轻轻烘暖它吧",
      "text": "圣诞快乐，小鹿。往后的每一个冬天，我都想站在你触手可及的地方。",
      "afterParagraph": 3
    }
  ],
  "ticket": {
    "series": "THE POLAR EXPRESS · 极地特快纪念票",
    "serial": "NO. 2026-1225",
    "fromStation": "2026 岁末冬夜站",
    "toStation": "2027 万事胜意站",
    "date": "DEC 25, 2026",
    "car": "CAR 12",
    "seat": "SEAT 25",
    "classLabel": "FIRST CLASS · 暖炉观星座",
    "boardingNote": "凭此票随时兑换热可可一杯、冬夜漫步一场，以及 2027 年无数次并肩看雪的约定。",
    "stampedLabel": "已检票 · 准予登车",
    "blessingWord": "BELIEVE · 愿你常暖",
    "punchMarks": [
      { "symbol": "★", "word": "常暖" },
      { "symbol": "✦", "word": "顺遂" },
      { "symbol": "❄", "word": "可期" }
    ]
  }
}
```

---

## Field Reference

### 1. Top-Level Fields

| Field | Required | Type | Notes |
| :--- | :---: | :--- | :--- |
| `title` | Yes | `string` | Document `<title>` and keepsake header title. |
| `theme` | Yes | `"burgundy" \| "pine" \| "ivory"` | Selects desk surface, cotton paper tone, wax seal color, and gold foil palette. |
| `recipient` | Yes | `string` | Primary recipient name injected into all `[data-slot="recipient"]` elements. |
| `sender` | Yes | `string` | Primary sender name injected into all `[data-slot="sender"]` elements. |
| `monogram` | Yes | `string` | 1–2 characters embossed in the center of the 3D wax seal (`[data-slot="monogram"]`). |
| `envelope` | No | `object` | Envelope addressing metadata, postage stamp, postmark, and seal prompt. |
| `letter` | Yes | `object` | Stationery dateline, salutation, body paragraphs, closing, signature, and P.S. |
| `secrets` | Yes | `Secret[]` | 1–5 (recommended **3**) invisible-ink bands revealed by dragging the beeswax candle. |
| `ticket` | Yes | `object` | *Polar Express* commemorative ticket details and 3 hole-punch blessing targets. |
| `letterPhoto` | No | `string` | Local image file path (resolved relative to `letter.json` or CWD) or `data:image/...` URI for the brass-paperclipped vintage photo tucked inside the cotton letter. Compressed at build time to max `960px` JPEG (quality 82, EXIF stripped). Omit or set `""` for a classic text-only letter. |
| `letterPhotoPosition` | No | `string` | CSS `object-position` crop focus for `letterPhoto` (default `"50% 22%"` to preserve faces; presets `"50% 22%"`, `"50% 50%"`, `"50% 78%"`). |
| `letterPhotoCaption` | No | `string` | Short handwritten caption displayed beneath the tucked-in vintage letter photo (e.g., `"2026 冬日合影"`). |
| `letterPhotoBackNote` | No | `string` | Secret handwritten note revealed on the warm cream postmarked backside when clicking the photo card to flip it in 3D (`rotateY(180deg)`). |
| `candleDevelopPhoto` | No | `boolean` | Default `false`. When `true`, `letterPhoto` starts behind a faded sepia developing veil and warms into full clarity as the beeswax candle hovers over it (or via the accessible `烘烤显影照片` / `移动蜡烛烘烤下一处` buttons). Always prints fully developed in `@media print`. |
| `ticketPhoto` | No | `string` | Optional second local photo path or `data:image/...` URI rendered as a `58×72px` gold-rimmed oval vintage passenger portrait right beside `PASSENGER / 持票人` on the Polar Express ticket. Compressed to max `480px` JPEG (quality 82, EXIF stripped). |
| `ticketPhotoPosition` | No | `string` | CSS `object-position` crop focus for `ticketPhoto` (default `"50% 20%"` to preserve faces). |
| `photoFilter` | No | `"warm-film" \| "polaroid" \| "original"` | Visual film tone applied to embedded photos (default `"warm-film"`). |
| `giftMode` | No | `boolean` | Default `false`. When `true`, hides the top-bar `📷 上传照片` studio button so the recipient sees a pure gift keepsake (still unlockable with `?edit=1`). |

### 2. `envelope` Object

| Field | Default | Notes |
| :--- | :--- | :--- |
| `addressTop` | `"2026 · 岁末冬夜特快专递"` | Small engraved header line above recipient calligraphy. |
| `fromSuffix` | `"北境炉火邮局"` | Appended after `From <sender> · ` in the top-left return address. |
| `stampValue` | `"25¢"` | Denomination printed on the perforated Christmas postage stamp. |
| `stampTitle` | `"NORTH POLE EXPRESS"` | Caption printed inside the vintage postage stamp. |
| `postmarkDate` | `"DEC 25 2026"` | Center date inside the circular cancellation postmark. |
| `postmarkCity` | `"WINTER POST"` | Arc label inside the circular cancellation postmark. |
| `sealHint` | `"轻按火漆印章 · 启封冬夜来信"` | Subtle guidance prompt beneath the wax seal. |

### 3. `letter` Object

| Field | Required | Type | Notes |
| :--- | :---: | :--- | :--- |
| `crest` | No | `string` | Embossed stationery header watermark at the top of the cotton paper. |
| `dateline` | Yes | `string` | Date and winter setting shown beneath the crest. |
| `salutationPrefix` | No | `string` | Text immediately before `[data-slot="recipient"]` (default `"亲爱的"`). |
| `salutationSuffix` | No | `string` | Punctuation after `[data-slot="recipient"]` (default `"："`). |
| `openingQuote` | No | `string` | Optional italic epigraph displayed beneath the salutation. |
| `paragraphs` | Yes | `string[]` | At least 1 (recommended 3–5) literary serif paragraphs. |
| `closing` | Yes | `string` | Final warm blessing sentence before the signature block. |
| `signaturePrefix` | No | `string` | Warm descriptor before `[data-slot="sender"]` (e.g., `"永远想给你带去暖意的"`). |
| `postscript` | No | `string` | Optional `P.S.` note tucked at the foot of the letter. |

### 4. `secrets` Array (Invisible Lemon-Juice Ink)

Each item represents a subtle blank parchment strip that warms and materializes when hovered by the flickering candle flame:

| Field | Required | Type | Notes |
| :--- | :---: | :--- | :--- |
| `id` | No | `string` | Unique identifier (auto-generated if omitted). |
| `label` | No | `string` | Delicate tag shown beside the secret band (e.g., `"密语 · 壹"`). |
| `promptHint` | No | `string` | Faint watermark cue before baking (default `"此处似乎藏着隐形墨水… 拖动蜡烛靠近烘烤"`). |
| `text` | Yes | `string` | The hidden whisper revealed in toasted amber handwritten script (`#8b4a1b`). |
| `afterParagraph` | No | `integer` | 1-based paragraph index after which this band is inserted (`1..len(paragraphs)`). If omitted, bands are distributed evenly across paragraphs. |

### 5. `ticket` Object (*Polar Express* Commemorative Ticket)

| Field | Required | Type | Notes |
| :--- | :---: | :--- | :--- |
| `series` | No | `string` | Top banner title (`"THE POLAR EXPRESS · 极地特快纪念票"`). |
| `serial` | No | `string` | Monospace ticket serial number (`"NO. 2026-1225"`). |
| `fromStation` | Yes | `string` | Origin station (e.g., `"2026 岁末冬夜站"`). |
| `toStation` | Yes | `string` | Destination station (e.g., `"2027 万事胜意站"`). |
| `date` | Yes | `string` | Departure date (e.g., `"DEC 25, 2026"`). |
| `car` | No | `string` | Carriage identifier (`"CAR 12"`). |
| `seat` | No | `string` | Seat identifier (`"SEAT 25"`). |
| `classLabel` | No | `string` | Compartment class badge (`"FIRST CLASS · 暖炉观星座"`). |
| `boardingNote` | Yes | `string` | Custom invitation or promise printed on the ticket body. |
| `stampedLabel` | No | `string` | Red/gold approval stamp text after all 3 stars are punched (`"已检票 · 准予登车"`). |
| `blessingWord` | No | `string` | Secondary stamped holiday blessing (`"BELIEVE · 愿你常暖"`). |
| `punchMarks` | No | `PunchMark[]` | Exactly 3 punch target descriptors (`{ "symbol": "★", "word": "常暖" }`). Defaults to `★ 常暖`, `✦ 顺遂`, `❄ 可期`. |

---

## Live Personalization Contract (`data-slot`, Query Params & `postMessage`)

### Standardized `data-slot` Attributes

| `data-slot` | Locations Updated via `textContent` |
| :--- | :--- |
| `recipient` | Envelope calligraphy (`小鹿 亲启`), English `To` line, letter salutation, ticket `PASSENGER` |
| `sender` | Envelope return corner, letter handwritten signature, ticket `ISSUED BY` |
| `monogram` | Embossed initial inside the 3D SVG wax seal |
| `ticketRoute` | Ticket route line (`{fromStation} ⟶ {toStation}`) |
| `ticketDate` | Ticket schedule & seat strip (`{date} · {car} · {seat}`) |

### URL Parameters

| Parameter | Alias | Effect |
| :--- | :--- | :--- |
| `to` | `recipient` | Updates all `[data-slot="recipient"]` |
| `from` | `sender` | Updates all `[data-slot="sender"]` |
| `monogram` | `seal` | Updates `[data-slot="monogram"]` (trimmed to max 2 chars) |
| `theme` | `style` | Switches `<html data-theme="...">` (`burgundy` \| `pine` \| `ivory`) |
| `route` | `ticketRoute` | Updates `[data-slot="ticketRoute"]` |
| `date` | `ticketDate` | Updates `[data-slot="ticketDate"]` |
| `photoFilter` | — | Switches photo tone (`warm-film` \| `polaroid` \| `original`) |
| `edit` | — | When set to `1` (`?edit=1`), reveals the `📷 上传照片` studio button even if `giftMode: true` |

### `window.postMessage` Payload

```json
{
  "type": "xmas-personalize",
  "recipient": "小鹿",
  "sender": "阿林",
  "monogram": "L",
  "theme": "burgundy",
  "ticketRoute": "2026 岁末冬夜站 ⟶ 2027 万事胜意站",
  "ticketDate": "DEC 25, 2026 · CAR 12 · SEAT 25",
  "photoFilter": "warm-film",
  "letterPhoto": "data:image/jpeg;base64,...",
  "letterPhotoPosition": "50% 22%",
  "letterPhotoCaption": "2026 冬日合影",
  "letterPhotoBackNote": "翻过来才看得到的小纸条。",
  "candleDevelopPhoto": false,
  "ticketPhoto": "data:image/jpeg;base64,...",
  "ticketPhotoPosition": "50% 20%",
  "giftMode": false
}
```
All fields except `type` are optional; omitted fields retain their current values. Aliases `to`, `from`, and `style` are also accepted. Photo strings sent over `postMessage` are accepted only if empty (`""`) or valid `data:image/...;base64,...` data URIs.

---

## Pristine Self-Cloning HTML Export Contract

At startup, before any DOM mutation runs, the template captures `PRISTINE_HTML = '<!DOCTYPE html>\n' + document.documentElement.outerHTML`. All dynamic personalization and base64 photo payloads live inside a single `<script id="letter-data" type="application/json">` tag and are hydrated synchronously on load. Exporting from the in-page **📷 上传照片** studio replaces only that JSON block (plus `<title>`, `data-theme`, and `data-photo-filter`) inside `PRISTINE_HTML`, guaranteeing that exported **纯净送礼版 (`giftMode: true`)** and **可继续编辑版 (`giftMode: false`)** HTML files always open cleanly as an unbroken, sealed 3D wax envelope with unrevealed invisible ink and unpunched ticket stubs.
