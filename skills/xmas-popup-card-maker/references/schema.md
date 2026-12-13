# `card.json` Schema & Personalization Contract

Every interactive 3D Christmas pop-up card built by `scripts/build_card.py` compiles from a single UTF-8 JSON specification (`card.json`). All text fields are treated as plain text and escaped safely (`html.escape` at build time and `textContent` at runtime) to eliminate XSS risk.

## Top-Level Structure

```json
{
  "title": "冬夜来信 · 2026 圣诞立体贺卡",
  "subtitle": "NORTH POLE SPECIAL DELIVERY",
  "theme": "victorian",
  "atmosphere": "hearth",
  "melody": "jingle-bells",
  "recipient": "小鹿",
  "sender": "阿林",
  "monogram": "L&A",
  "year": "2026",
  "postmarkDate": "2026.12.25",
  "postmarkPlace": "NORTH POLE",
  "coverTagline": "愿这盏冬夜里的纸艺树灯，照亮你新一年的每一次出发",
  "musicBoxPlaque": "献给 小鹿 · 2026",
  "photoFilter": "warm-film",
  "giftMode": false,
  "letter": {
    "greeting": "亲爱的小鹿：",
    "paragraphs": [
      "窗外又到了飘雪的季节。把这一年里我们一起走过的六段微光，都悄悄挂在了这棵立体纸艺圣诞树上。",
      "轻轻摇动旁边的八音盒，再点亮树上的每一颗小彩灯——愿你在喧嚣的世界里，永远保有此刻的温暖、轻盈与热爱。"
    ],
    "closing": "圣诞快乐，岁岁常安",
    "date": "2026 年 12 月 25 日 · 冬夜"
  },
  "ornaments": [
    {
      "id": "mem-1",
      "date": "2026.02",
      "title": "第一次一起看雪",
      "message": "街灯把飘落的雪花染成暖金色，你伸手接住第一片雪时笑得像个孩子。",
      "color": "crimson",
      "icon": "snowflake",
      "photo": "./photos/01-first-snow.jpg",
      "photoPosition": "50% 22%",
      "photoCaption": "那晚街灯下的初雪"
    }
  ]
}
```

## Field Reference

| Field | Required | Type | Validation / Notes |
| :--- | :---: | :--- | :--- |
| `title` | Yes | `string` | Document `<title>` and subtle header title (`data-slot="title"`). |
| `theme` (alias `style`) | Yes | `"victorian" \| "nordic" \| "gingerbread"` | Selects visual palette, foil accents, envelope texture, and music box wood finish. |
| `recipient` | Yes | `string` | Recipient name (`data-slot="recipient"`). Appears on envelope, closed cover, letter salutation, and music box plaque. |
| `sender` | Yes | `string` | Sender name (`data-slot="sender"`). Appears on envelope return line and letter signature. |
| `monogram` | Yes | `string` | 1–4 characters embossed on the 3D wax seal and cover crest (`data-slot="monogram"`, e.g. `"L&A"`, `"小鹿"`, `"2026"`). |
| `subtitle` | No | `string` | Short decorative subtitle on cover & envelope (`data-slot="subtitle"`). Defaults to `"WINTER POP-UP KEEPSAKE"`. |
| `atmosphere` | No | `"hearth" \| "aurora"` | Initial lighting mood (`壁炉暖夜` vs `极光雪夜`). Defaults to `"hearth"`. |
| `melody` | No | `"jingle-bells" \| "we-wish"` | Default music box cylinder tune. Users can switch live between both tunes. |
| `year` | No | `string` | 4-digit year string (e.g. `"2026"`). Defaults to `"2026"`. |
| `postmarkDate` | No | `string` | Postmark stamp date on the envelope (e.g. `"2026.12.25"`). |
| `postmarkPlace` | No | `string` | Postmark origin text (e.g. `"NORTH POLE"`, `"LAPLAND"`, `"WINTER POST"`). |
| `coverTagline` | No | `string` | Short poetic line printed on the closed hardcover below the recipient crest. |
| `musicBoxPlaque` | No | `string` | Optional custom engraved brass plaque text. If omitted, dynamically renders `献给 {recipient} · {year}`. |
| `photoFilter` | No | `"warm-film" \| "polaroid" \| "original"` | Visual aesthetic filter applied to tree photo baubles, memory dialog Washi-tape frames, and print sheet. Defaults to `"warm-film"`. |
| `giftMode` | No | `boolean` | When `true`, hides the top-right「📷 上传照片」pill button and the memory dialog inline「更换此张照片」button for a pure recipient gift (can be temporarily unlocked via `?edit=1`). Defaults to `false`. |
| `letter` | Yes | `Letter` | Inside letter displayed on the front apron of the open 3D card. |
| `ornaments` | Yes | `Ornament[]` | **6 items recommended** (min 4, max 8). Placed across the multi-tier papercut tree; clicking opens a native `<dialog>` memory card. |

## `letter` Object

| Field | Required | Type | Notes |
| :--- | :---: | :--- | :--- |
| `greeting` | No | `string` | Optional custom salutation. If omitted, auto-renders `亲爱的 {recipient}：` using live `data-slot="recipient"`. |
| `paragraphs` | Yes | `string[]` | 1–3 concise, heartfelt paragraphs (keep total length ~60–160 Chinese chars so the front apron stays airy and readable without awkward crowding). |
| `closing` | No | `string` | Sign-off phrase above sender name (e.g. `"圣诞快乐，万事胜意"`). |
| `date` | No | `string` | Handwritten date stamp under sender signature. |

## `ornaments[]` Memory Bauble Objects

| Field | Required | Type | Notes |
| :--- | :---: | :--- | :--- |
| `id` | Yes | `string` | Unique identifier (e.g. `"mem-1"` … `"mem-6"`). |
| `date` | Yes | `string` | Short timestamp or chapter tag (e.g. `"2026.02"`, `"记忆 #1"`, `"冬日彩蛋"`). |
| `title` | Yes | `string` | Crisp 4–14 character memory title displayed as the modal `<h1>` heading. |
| `message` | Yes | `string` | 25–100 character heartfelt memory or personal blessing. |
| `color` | No | `"crimson" \| "gold" \| "emerald" \| "sapphire" \| "amber" \| "berry"` | Bauble enamel finish. Auto-cycled tastefully if omitted. |
| `icon` | No | `"snowflake" \| "star" \| "mug" \| "spark" \| "gift" \| "music"` | Miniature filigree icon etched onto the bauble (when no `photo` is set) and inside the memory dialog header emblem. |
| `photo` | No | `string` | Optional local image path (relative to `card.json` or CWD; `.jpg/.jpeg/.png/.webp/.heic`) or `data:image/...` URI. Compressed to ≤960px JPEG (quality 82, EXIF stripped) and embedded offline at build time, or uploaded directly inside the compiled HTML via the Photo Studio. |
| `photoPosition` | No | `string` | Optional CSS `object-position` crop focus for the ornament bauble and memory photo frame. Defaults to `"50% 22%"` (portrait face-safe framing). |
| `photoCaption` | No | `string` | Optional short handwritten-style caption rendered beneath the photo inside the Washi-taped memory frame and print sheet. |

## Build-Time Photo CLI Flags

- `--photos-dir <dir>`: Automatically sorts supported image files (`.jpg`, `.jpeg`, `.png`, `.webp`, `.heic`) inside `<dir>` and maps them onto `ornaments[0..5]` that do not already declare `photo`.
- `--photo-filter warm-film|polaroid|original`: Overrides top-level `photoFilter`.
- `--gift-mode`: Sets `giftMode: true` in the embedded `<script id="card-data">` payload.

## Live Personalization Slots, Photo Studio & Self-Cloning Export

The compiled HTML automatically supports live personalization and offline self-cloning without rebuilding:

1. **URL Query Parameters** (applied on load):
   - `?to=小鹿&from=阿林&monogram=L%26A&theme=nordic&photoFilter=polaroid&edit=1`
   - Supported keys: `to` (or `recipient`), `from` (or `sender`), `monogram`, `theme` (or `style`), `title`, `subtitle`, `atmosphere`, `photoFilter` (or `filter`), `open=1` (skip envelope), `edit=1` (unlock Photo Studio even when `giftMode: true`).
2. **`window.postMessage` Protocol** (for live preview galleries & iframes):
   ```js
   // Update personalization live
   iframe.contentWindow.postMessage(
     {
       type: "xmas-personalize",
       recipient: "小鹿",
       sender: "阿林",
       monogram: "L&A",
       theme: "victorian", // "victorian" | "nordic" | "gingerbread"
       photoFilter: "warm-film", // "warm-film" | "polaroid" | "original"
       giftMode: false,
       title: "冬夜来信 · 2026 圣诞立体贺卡",
       subtitle: "NORTH POLE SPECIAL DELIVERY"
     },
     "*"
   );

   // Programmatically open the in-page Photo Upload Studio
   iframe.contentWindow.postMessage({ type: "xmas-open-photo-studio" }, "*");
   ```
3. **Pristine Self-Cloning HTML Export**:
   - The runtime captures `PRISTINE_HTML` before any DOM mutation and stores all mutable card configuration inside `<script id="card-data" type="application/json">`.
   - Exporting **🎁 导出纯净送礼 HTML** (`giftMode: true`) or **🛠️ 导出可继续编辑 HTML** (`giftMode: false`) replaces only that JSON block (and syncs root theme/atmosphere/filter attributes & `<title>`), guaranteeing every exported HTML opens in its pristine sealed-envelope state with all compressed offline photos baked in.
4. **DOM `data-slot` Bindings**:
   - Dynamic nodes carry `data-slot="recipient"`, `data-slot="sender"`, `data-slot="monogram"`, `data-slot="title"`, `data-slot="subtitle"`, `data-slot="year"`, `data-slot="postmarkDate"`, `data-slot="postmarkPlace"`, `data-slot="coverTagline"`, `data-slot="letterClosing"`, or `data-slot="letterDate"`, updated exclusively through `textContent`.

## Visual Craft Guidelines

- **6 Ornaments = Complete Constellation**: Always aim for exactly **6** ornaments unless the user specifies otherwise. The tree layout balances 6 baubles across three papercut tiers (1 high, 2 mid, 3 lower) with zero overlap, and lighting all 6 unlocks the golden star-topper finale.
- **Keep Copy Warm & Concise**: The inside letter sits on the angled 3D card apron; 2 short paragraphs (~80–140 Chinese characters) preserve luxurious breathing room and paper margins.
- **No Technical Boilerplate**: Treat the card as a real boutique keepsake. The subtle footer credit (`Made with xmas-popup-card-maker`) is already placed cleanly at the bottom edge of the desk and print sheet.
