#!/usr/bin/env python3
"""
xmas-advent-calendar-maker CLI
Compiles a structured Christmas Advent Calendar JSON spec into a single,
100% offline-ready, double-click deliverable HTML keepsake experience.

Supports offline photo compression & base64 embedding (via macOS sips, optional
Pillow fallback, or raw stdlib fallback) with automatic EXIF stripping.

Zero third-party Python dependencies (Python 3.9+ stdlib only).
Works cleanly via `python3 scripts/build_calendar.py ...` or `uv run scripts/build_calendar.py ...`.
"""

from __future__ import annotations

import argparse
import base64
import copy
import html
import io
import json
import mimetypes
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
RESOURCES_DIR = SKILL_ROOT / "resources"
TEMPLATE_PATH = RESOURCES_DIR / "template.html"

THEME_CATALOG: dict[str, dict[str, str]] = {
    "manor": {
        "name": "欧式暖灯雪夜老洋房 (European Winter Manor)",
        "best_for": "情侣/挚友年度回忆、浪漫雪夜、温暖童话氛围",
        "palette": "午夜蓝雪夜 #101b2d · 暖砖奶油墙面 · 金色窗格微光 #f5c76b · 松绿花环",
    },
    "mahogany": {
        "name": "复古红木黄铜百宝格 (Heirloom Mahogany Cabinet)",
        "best_for": "轻奢典藏礼盒、送伴侣/长辈/重要挚友、珍贵信笺与礼券",
        "palette": "胡桃红木 #26120e · 拉丝黄铜 #d8ab54 · 丝绒酒红内格 #7a1c24 · 象牙信笺",
    },
    "nordic-wood": {
        "name": "北欧松木红白手作盒 (Nordic Birch Keepsake Box)",
        "best_for": "闺蜜/家人/亲子互动、清新手作感、趣味冬日猜谜与投喂券",
        "palette": "白桦松木 #efe4d2 · 北欧浆果红 #b8322c · 云杉松绿 #264e3e · 棉麻手账纸",
    },
}

VALID_DOOR_COUNTS = {7, 12, 24}
VALID_MECHANICS = {"tear", "scratch", "shutter"}
VALID_TYPES = {"memory", "coupon", "riddle", "whisper"}
VALID_PHOTO_FILTERS = {"warm-film", "polaroid", "original"}
DEFAULT_PHOTO_POSITION = "50% 22%"

SUPPORTED_IMAGE_EXTS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".heic",
    ".heif",
    ".gif",
    ".bmp",
    ".tif",
    ".tiff",
}

MIME_BY_EXT = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".bmp": "image/bmp",
    ".tif": "image/tiff",
    ".tiff": "image/tiff",
    ".heic": "image/heic",
    ".heif": "image/heif",
}

VALID_MOTIFS = {
    "holly",
    "sleigh",
    "cocoa",
    "mitten",
    "star",
    "deer",
    "wreath",
    "bell",
    "candle",
    "snowflake",
    "tree",
    "gift",
}
MOTIF_ORDER = [
    "holly",
    "cocoa",
    "sleigh",
    "mitten",
    "star",
    "deer",
    "wreath",
    "bell",
    "candle",
    "snowflake",
    "tree",
    "gift",
]
VALID_SCENES = {
    "snow-walk",
    "hotpot-night",
    "cocoa-cafe",
    "christmas-market",
    "midnight-train",
    "fireplace-cat",
    "starry-roof",
}


def derive_monogram(recipient: str, explicit: str | None = None) -> str:
    """Derive a clean 1-2 character monogram from explicit override or recipient."""
    raw = (explicit or "").strip()
    if raw:
        return raw[:2].upper() if raw.isascii() else raw[:1]
    clean = recipient.strip()
    if not clean:
        return "★"
    first = clean[0]
    return first.upper() if first.isascii() else first


def escape_inline_json(data: Any) -> str:
    """Serialize JSON safely for embedding inside an inline <script> tag."""
    serialized = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return (
        serialized.replace("</", "<\\/")
        .replace("<!--", "<\\!--")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def _natural_sort_key(path: Path) -> list[Any]:
    return [int(tok) if tok.isdigit() else tok.lower() for tok in re.split(r"(\d+)", path.name)]


def resolve_photo_path(photo_ref: str, base_dir: Path | None) -> Path | None:
    """Resolve a local photo path relative to base_dir (input JSON parent) or CWD."""
    raw = photo_ref.strip()
    if not raw:
        return None
    candidate = Path(raw).expanduser()
    if candidate.is_absolute():
        return candidate if candidate.is_file() else None

    search_roots: list[Path] = []
    if base_dir is not None:
        search_roots.append(base_dir)
    cwd = Path.cwd()
    if cwd not in search_roots:
        search_roots.append(cwd)

    for root in search_roots:
        resolved = (root / candidate).resolve()
        if resolved.is_file():
            return resolved
    return None


def _strip_jpeg_metadata(raw: bytes) -> bytes:
    """Strip EXIF (APP1), IPTC (APP13), and comment (COM) segments from JPEG bytes."""
    if len(raw) < 4 or raw[0:2] != b"\xff\xd8":
        return raw

    out = bytearray(b"\xff\xd8")
    i = 2
    n = len(raw)
    try:
        while i < n:
            if raw[i] != 0xFF:
                return raw
            # Skip any fill 0xFF bytes
            while i < n and raw[i] == 0xFF:
                i += 1
            if i >= n:
                break
            marker = raw[i]
            i += 1

            # Start of Scan: copy marker + remaining entropy-coded image data verbatim
            if marker == 0xDA:
                out.extend(b"\xff\xda")
                out.extend(raw[i:])
                return bytes(out)

            # Standalone markers without length
            if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
                out.extend((0xFF, marker))
                if marker == 0xD9:
                    return bytes(out)
                continue

            if i + 2 > n:
                return raw
            seg_len = (raw[i] << 8) | raw[i + 1]
            if seg_len < 2 or i + seg_len > n:
                return raw

            # Drop APP1 (EXIF/XMP), APP13 (IPTC/Photoshop), COM (comments)
            if marker not in (0xE1, 0xED, 0xFE):
                out.extend((0xFF, marker))
                out.extend(raw[i : i + seg_len])
            i += seg_len
        return bytes(out)
    except Exception:
        return raw


def _embed_via_sips(src_path: Path, max_dim: int, quality: int) -> bytes | None:
    """Resize, compress to JPEG, bake EXIF orientation, and strip EXIF using macOS sips."""
    sips_bin = shutil.which("sips")
    if not sips_bin:
        return None

    with tempfile.TemporaryDirectory(prefix="xmas_photo_") as tmp_dir:
        tmp_work = Path(tmp_dir) / "work.jpg"
        try:
            # Query dimensions & EXIF orientation so we never upscale and keep portrait photos upright
            probe = subprocess.run(
                [sips_bin, "-g", "pixelWidth", "-g", "pixelHeight", "-g", "orientation", str(src_path)],
                check=False,
                capture_output=True,
                text=True,
            )
            width = height = 0
            orientation = 1
            if probe.returncode == 0:
                m_w = re.search(r"pixelWidth:\s*(\d+)", probe.stdout)
                m_h = re.search(r"pixelHeight:\s*(\d+)", probe.stdout)
                m_o = re.search(r"orientation:\s*(\d+)", probe.stdout)
                if m_w:
                    width = int(m_w.group(1))
                if m_h:
                    height = int(m_h.group(1))
                if m_o:
                    orientation = int(m_o.group(1))

            cmd = [sips_bin]
            if width > 0 and height > 0:
                target_dim = min(max_dim, max(width, height))
                cmd.extend(["-Z", str(target_dim)])
            else:
                cmd.extend(["-Z", str(max_dim)])

            cmd.extend(
                [
                    "-s",
                    "format",
                    "jpeg",
                    "-s",
                    "formatOptions",
                    str(quality),
                    str(src_path),
                    "--out",
                    str(tmp_work),
                ]
            )
            subprocess.run(cmd, check=True, capture_output=True)

            # If source carried non-default EXIF orientation and sips preserved it, bake into pixels before EXIF strip
            if orientation in (2, 3, 4, 5, 6, 7, 8):
                post_probe = subprocess.run(
                    [sips_bin, "-g", "orientation", str(tmp_work)],
                    check=False,
                    capture_output=True,
                    text=True,
                )
                post_o = 1
                if post_probe.returncode == 0:
                    m_po = re.search(r"orientation:\s*(\d+)", post_probe.stdout)
                    if m_po:
                        post_o = int(m_po.group(1))
                if post_o == orientation:
                    orient_ops: dict[int, list[str]] = {
                        2: ["-f", "horizontal"],
                        3: ["-r", "180"],
                        4: ["-f", "vertical"],
                        5: ["-f", "horizontal", "-r", "90"],
                        6: ["-r", "90"],
                        7: ["-f", "horizontal", "-r", "270"],
                        8: ["-r", "270"],
                    }
                    subprocess.run(
                        [sips_bin, *orient_ops[post_o], str(tmp_work)],
                        check=False,
                        capture_output=True,
                    )

            if not tmp_work.is_file():
                return None
            return _strip_jpeg_metadata(tmp_work.read_bytes())
        except Exception:
            return None


def _embed_via_pillow(src_path: Path, max_dim: int, quality: int) -> bytes | None:
    """Fallback compression using Pillow if available (optional)."""
    try:
        from PIL import Image, ImageOps  # type: ignore[import-not-found]
    except Exception:
        return None

    try:
        with Image.open(src_path) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
                rgba = img.convert("RGBA")
                bg = Image.new("RGB", rgba.size, (250, 246, 238))
                bg.paste(rgba, mask=rgba.split()[-1])
                rgb = bg
            else:
                rgb = img.convert("RGB")

            resampling = getattr(getattr(Image, "Resampling", Image), "LANCZOS", Image.BICUBIC)
            rgb.thumbnail((max_dim, max_dim), resampling)
            buf = io.BytesIO()
            rgb.save(buf, format="JPEG", quality=quality, optimize=True)
            return buf.getvalue()
    except Exception:
        return None


def embed_photo(
    photo_ref: str,
    base_dir: Path | None,
    max_dim: int = 960,
    quality: int = 82,
) -> str:
    """
    Embed a photo reference as a compact offline data URI (zero third-party deps).
    - Existing `data:image/...` strings are preserved untouched.
    - Local paths resolve relative to base_dir (or CWD).
    - Resizes/compresses via macOS `sips` -> Pillow fallback -> raw base64 with MIME.
    """
    raw = str(photo_ref).strip()
    if raw.startswith("data:image/"):
        return raw

    src_path = resolve_photo_path(raw, base_dir)
    if src_path is None:
        raise FileNotFoundError(
            f"Photo file not found: '{photo_ref}' (searched relative to {base_dir} and CWD)."
        )

    jpeg_bytes = _embed_via_sips(src_path, max_dim=max_dim, quality=quality)
    if jpeg_bytes is None:
        jpeg_bytes = _embed_via_pillow(src_path, max_dim=max_dim, quality=quality)

    if jpeg_bytes is not None:
        encoded = base64.b64encode(jpeg_bytes).decode("ascii")
        return f"data:image/jpeg;base64,{encoded}"

    # Final stdlib fallback: raw bytes with detected MIME type
    ext = src_path.suffix.lower()
    mime = MIME_BY_EXT.get(ext) or mimetypes.guess_type(src_path.name)[0] or "image/jpeg"
    encoded = base64.b64encode(src_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def collect_photos_from_dir(photos_dir: Path) -> list[Path]:
    """Scan a directory for supported image files in natural sorted order."""
    if not photos_dir.exists() or not photos_dir.is_dir():
        raise FileNotFoundError(f"--photos-dir not found or not a directory: {photos_dir}")
    images = [
        p
        for p in photos_dir.iterdir()
        if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in SUPPORTED_IMAGE_EXTS
    ]
    return sorted(images, key=_natural_sort_key)


def load_calendar_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Input calendar spec not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("Calendar spec root must be a JSON object.")
    return data


def _check_svg_balance(svg_text: str, label: str, errors: list[str]) -> None:
    opens = len(re.findall(r"<svg\b", svg_text, flags=re.IGNORECASE))
    closes = len(re.findall(r"</svg>", svg_text, flags=re.IGNORECASE))
    if opens == 0 or opens != closes:
        errors.append(f"{label}: unbalanced <svg> tags (open={opens}, close={closes}).")
    if re.search(r"<script\b|javascript:|on\w+\s*=", svg_text, flags=re.IGNORECASE):
        errors.append(f"{label}: custom SVG must not contain <script> or inline event handlers.")


def validate_calendar(
    data: dict[str, Any],
    *,
    base_dir: Path | None = None,
) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) after validating a calendar JSON specification."""
    errors: list[str] = []
    warnings: list[str] = []

    for req in ("id", "title", "recipient", "sender", "doors", "finale"):
        val = data.get(req)
        if val is None or (isinstance(val, str) and not val.strip()):
            errors.append(f"Missing required field: '{req}'.")

    theme = data.get("theme", "manor")
    if theme not in THEME_CATALOG:
        errors.append(
            f"Unknown theme '{theme}'. Must be one of: {', '.join(THEME_CATALOG.keys())}."
        )

    photo_filter = data.get("photoFilter")
    if photo_filter is not None and photo_filter not in VALID_PHOTO_FILTERS:
        errors.append(
            f"Invalid 'photoFilter' {photo_filter!r}. "
            f"Must be one of: {', '.join(sorted(VALID_PHOTO_FILTERS))}."
        )

    gift_mode = data.get("giftMode")
    if gift_mode is not None and not isinstance(gift_mode, bool):
        errors.append(f"Field 'giftMode' must be a boolean; got {gift_mode!r}.")

    year = data.get("year", 2026)
    if not isinstance(year, int) or year < 1900 or year > 2100:
        errors.append(f"Field 'year' must be an integer between 1900 and 2100; got {year!r}.")

    dec_start = data.get("decemberStartDay")
    if dec_start is not None:
        if not isinstance(dec_start, int) or not (1 <= dec_start <= 24):
            errors.append("Field 'decemberStartDay' must be an integer between 1 and 24.")

    doors = data.get("doors")
    if not isinstance(doors, list):
        errors.append("Field 'doors' must be a JSON array.")
    else:
        count = len(doors)
        if count not in VALID_DOOR_COUNTS:
            errors.append(
                f"Field 'doors' must contain exactly 7, 12, or 24 entries; got {count}."
            )

        seen_days: set[int] = set()
        used_mechanics: set[str] = set()
        used_types: set[str] = set()

        for idx, door in enumerate(doors):
            label = f"doors[{idx}]"
            if not isinstance(door, dict):
                errors.append(f"{label}: must be a JSON object.")
                continue

            day = door.get("day")
            if not isinstance(day, int) or day < 1 or (count in VALID_DOOR_COUNTS and day > count):
                errors.append(f"{label}: 'day' must be an integer in 1..{count}; got {day!r}.")
            elif day in seen_days:
                errors.append(f"{label}: duplicate day number {day}.")
            else:
                seen_days.add(day)

            mechanic = door.get("mechanic")
            if mechanic not in VALID_MECHANICS:
                errors.append(
                    f"{label} (day {day}): invalid mechanic {mechanic!r}; "
                    f"expected one of {sorted(VALID_MECHANICS)}."
                )
            else:
                used_mechanics.add(mechanic)

            item_type = door.get("type")
            if item_type not in VALID_TYPES:
                errors.append(
                    f"{label} (day {day}): invalid type {item_type!r}; "
                    f"expected one of {sorted(VALID_TYPES)}."
                )
            else:
                used_types.add(item_type)

            motif = door.get("motif")
            if motif is not None and motif not in VALID_MOTIFS:
                warnings.append(
                    f"{label} (day {day}): unrecognized motif '{motif}', will fall back to default cycle."
                )

            # Validate optional door photo fields
            photo = door.get("photo")
            if photo is not None and photo != "":
                if not isinstance(photo, str):
                    errors.append(f"{label} (day {day}): 'photo' must be a string path or data URI.")
                else:
                    photo_clean = photo.strip()
                    if photo_clean.startswith("data:image/"):
                        if "," not in photo_clean:
                            errors.append(f"{label} (day {day}): malformed 'photo' data URI.")
                    elif re.match(r"^https?://", photo_clean, flags=re.IGNORECASE):
                        errors.append(
                            f"{label} (day {day}): external photo URLs are forbidden for 100% offline builds; "
                            "use a local file path or data:image/... URI."
                        )
                    else:
                        if resolve_photo_path(photo_clean, base_dir) is None:
                            errors.append(
                                f"{label} (day {day}): local photo file not found: '{photo_clean}'."
                            )

            photo_pos = door.get("photoPosition")
            if photo_pos is not None:
                if not isinstance(photo_pos, str) or not photo_pos.strip():
                    errors.append(f"{label} (day {day}): 'photoPosition' must be a non-empty CSS object-position string.")
                elif re.search(r"[;{}<>]", photo_pos):
                    errors.append(f"{label} (day {day}): 'photoPosition' contains invalid characters.")

            photo_caption = door.get("photoCaption")
            if photo_caption is not None and not isinstance(photo_caption, str):
                errors.append(f"{label} (day {day}): 'photoCaption' must be a string.")

            content = door.get("content")
            if not isinstance(content, dict):
                errors.append(f"{label} (day {day}): missing or invalid 'content' object.")
                continue

            if item_type == "memory":
                for f in ("title", "date", "location", "body"):
                    if not isinstance(content.get(f), str) or not content[f].strip():
                        errors.append(f"{label} (day {day}, memory): missing required string '{f}'.")
                scene = content.get("scene")
                if scene is not None and scene not in VALID_SCENES:
                    warnings.append(
                        f"{label} (day {day}, memory): unknown scene '{scene}', will fall back to 'snow-walk'."
                    )
                if "svg" in content and content["svg"]:
                    if isinstance(content["svg"], str):
                        _check_svg_balance(content["svg"], f"{label}.content.svg", errors)
                    else:
                        errors.append(f"{label} (day {day}, memory): 'svg' must be a string.")

            elif item_type == "coupon":
                for f in ("title", "description", "validity"):
                    if not isinstance(content.get(f), str) or not content[f].strip():
                        errors.append(f"{label} (day {day}, coupon): missing required string '{f}'.")

            elif item_type == "riddle":
                for f in ("title", "question", "explanation"):
                    if not isinstance(content.get(f), str) or not content[f].strip():
                        errors.append(f"{label} (day {day}, riddle): missing required string '{f}'.")
                options = content.get("options")
                if not isinstance(options, list) or len(options) != 3 or not all(
                    isinstance(o, str) and o.strip() for o in options
                ):
                    errors.append(
                        f"{label} (day {day}, riddle): 'options' must be an array of exactly 3 non-empty strings."
                    )
                ans = content.get("answerIndex")
                if not isinstance(ans, int) or ans not in (0, 1, 2):
                    errors.append(
                        f"{label} (day {day}, riddle): 'answerIndex' must be integer 0, 1, or 2; got {ans!r}."
                    )

            elif item_type == "whisper":
                for f in ("title", "quote", "postscript"):
                    if not isinstance(content.get(f), str) or not content[f].strip():
                        errors.append(f"{label} (day {day}, whisper): missing required string '{f}'.")

        if count in VALID_DOOR_COUNTS and seen_days != set(range(1, count + 1)):
            errors.append(f"Doors must be numbered sequentially 1..{count}.")

        if len(used_mechanics) < 2 and count >= 7:
            warnings.append(
                f"Only {len(used_mechanics)} unwrapping mechanic used ({sorted(used_mechanics)}). "
                "Consider mixing 'tear', 'scratch', and 'shutter' for richer tactile variety."
            )
        if len(used_types) < 2 and count >= 7:
            warnings.append(
                f"Only {len(used_types)} card type used ({sorted(used_types)}). "
                "Consider mixing memories, coupons, riddles, and whispers."
            )

    finale = data.get("finale")
    if isinstance(finale, dict):
        for f in ("title", "salutation", "body", "closing"):
            if not isinstance(finale.get(f), str) or not finale[f].strip():
                errors.append(f"finale: missing required string '{f}'.")
    elif finale is not None:
        errors.append("Field 'finale' must be a JSON object.")

    return errors, warnings


def normalize_calendar(
    data: dict[str, Any],
    *,
    base_dir: Path | None = None,
    style_override: str | None = None,
    to_override: str | None = None,
    from_override: str | None = None,
    monogram_override: str | None = None,
    photos_dir: Path | None = None,
    photo_filter_override: str | None = None,
    gift_mode_override: bool = False,
) -> tuple[dict[str, Any], list[str]]:
    """Return (normalized_cfg, warnings) with CLI overrides, photo matching & offline embedding applied."""
    cfg = copy.deepcopy(data)
    warnings: list[str] = []

    if style_override:
        if style_override not in THEME_CATALOG:
            raise ValueError(
                f"Unknown --style '{style_override}'. Valid values: {', '.join(THEME_CATALOG.keys())}"
            )
        cfg["theme"] = style_override
    else:
        cfg.setdefault("theme", "manor")

    if photo_filter_override:
        if photo_filter_override not in VALID_PHOTO_FILTERS:
            raise ValueError(
                f"Unknown --photo-filter '{photo_filter_override}'. "
                f"Valid values: {', '.join(sorted(VALID_PHOTO_FILTERS))}"
            )
        cfg["photoFilter"] = photo_filter_override
    else:
        pf = cfg.get("photoFilter")
        cfg["photoFilter"] = pf if pf in VALID_PHOTO_FILTERS else "polaroid"

    if gift_mode_override:
        cfg["giftMode"] = True
    else:
        cfg["giftMode"] = bool(cfg.get("giftMode", False))

    if to_override is not None and to_override.strip():
        cfg["recipient"] = to_override.strip()
    if from_override is not None and from_override.strip():
        cfg["sender"] = from_override.strip()

    cfg["monogram"] = derive_monogram(
        str(cfg.get("recipient", "")),
        monogram_override if monogram_override is not None else cfg.get("monogram"),
    )
    cfg.setdefault("year", 2026)
    cfg.setdefault("unlockAllByDefault", True)

    door_count = len(cfg["doors"])
    default_start = 1
    start_day = int(cfg.get("decemberStartDay") or default_start)
    cfg["decemberStartDay"] = start_day

    if not cfg.get("subtitle"):
        cfg["subtitle"] = f"来自 {{sender}} 的 {door_count} 份冬日心意"

    # Sort doors sequentially by day and fill optional defaults
    cfg["doors"] = sorted(cfg["doors"], key=lambda d: int(d["day"]))

    # Auto-match photos from --photos-dir onto memory doors first, then remaining empty doors
    if photos_dir is not None:
        dir_photos = collect_photos_from_dir(photos_dir)
        if not dir_photos:
            warnings.append(f"No supported image files found in --photos-dir: {photos_dir}")
        else:
            memory_targets = [d for d in cfg["doors"] if d.get("type") == "memory" and not d.get("photo")]
            other_targets = [d for d in cfg["doors"] if d.get("type") != "memory" and not d.get("photo")]
            targets = memory_targets + other_targets
            for door, img_path in zip(targets, dir_photos):
                door["photo"] = str(img_path)
            if len(dir_photos) > len(targets):
                warnings.append(
                    f"--photos-dir contained {len(dir_photos)} images, but only {len(targets)} "
                    "door(s) did not already have a photo; extra images were skipped."
                )

    for idx, door in enumerate(cfg["doors"]):
        dec_day = min(25, start_day + idx)
        door.setdefault("dateLabel", f"12月{dec_day}日")
        door["decemberDay"] = dec_day
        if not door.get("motif") or door["motif"] not in VALID_MOTIFS:
            door["motif"] = MOTIF_ORDER[idx % len(MOTIF_ORDER)]

        # Compress & embed any configured photo into an offline data URI
        photo_ref = door.get("photo")
        if isinstance(photo_ref, str) and photo_ref.strip():
            door["photo"] = embed_photo(photo_ref.strip(), base_dir)
            pos = door.get("photoPosition")
            door["photoPosition"] = pos.strip() if isinstance(pos, str) and pos.strip() else DEFAULT_PHOTO_POSITION
            if isinstance(door.get("photoCaption"), str):
                door["photoCaption"] = door["photoCaption"].strip()
        else:
            door.pop("photo", None)

        content = door["content"]
        if door["type"] == "coupon":
            content.setdefault("code", f"XMAS-{cfg['year']}-{door['day']:02d}")
            content.setdefault("stampText", "已核销 · 永久有效")
            content.setdefault("icon", door["motif"])
        elif door["type"] == "memory":
            if not content.get("scene") or content["scene"] not in VALID_SCENES:
                content["scene"] = "snow-walk"

    cfg["finale"].setdefault("badge", f"{cfg['year']} 圣诞全收集纪念")
    return cfg, warnings


def build_html(cfg: dict[str, Any], template_path: Path = TEMPLATE_PATH) -> str:
    if not template_path.exists():
        raise FileNotFoundError(f"Template file not found: {template_path}")

    template = template_path.read_text(encoding="utf-8")
    recipient = str(cfg["recipient"])
    sender = str(cfg["sender"])
    monogram = str(cfg["monogram"])
    title = str(cfg["title"])
    subtitle = str(cfg.get("subtitle", ""))
    year = str(cfg.get("year", 2026))
    theme = str(cfg.get("theme", "manor"))
    photo_filter = str(cfg.get("photoFilter", "polaroid"))
    gift_mode = "true" if cfg.get("giftMode") else "false"
    door_count = str(len(cfg["doors"]))

    page_title = f"致 {recipient} · {title}"

    # Render initial HTML subtitle safely (JS will hydrate live {recipient}/{sender} slots on load too)
    initial_subtitle = (
        html.escape(subtitle)
        .replace("{recipient}", f'<span data-slot="recipient">{html.escape(recipient)}</span>')
        .replace("{sender}", f'<span data-slot="sender">{html.escape(sender)}</span>')
        .replace("{monogram}", f'<span data-slot="monogram">{html.escape(monogram)}</span>')
    )

    replacements = {
        "{{PAGE_TITLE}}": html.escape(page_title),
        "{{THEME}}": html.escape(theme),
        "{{PHOTO_FILTER}}": html.escape(photo_filter),
        "{{GIFT_MODE}}": gift_mode,
        "{{RECIPIENT}}": html.escape(recipient),
        "{{SENDER}}": html.escape(sender),
        "{{MONOGRAM}}": html.escape(monogram),
        "{{YEAR}}": html.escape(year),
        "{{CALENDAR_TITLE}}": html.escape(title),
        "{{CALENDAR_SUBTITLE}}": initial_subtitle,
        "{{DOOR_COUNT}}": door_count,
        "{{CALENDAR_DATA_JSON}}": escape_inline_json(cfg),
    }

    rendered = template
    for token, value in replacements.items():
        rendered = rendered.replace(token, value)

    leftover = re.findall(r"\{\{[A-Z0-9_]+\}\}", rendered)
    if leftover:
        raise RuntimeError(f"Unreplaced template placeholders found: {sorted(set(leftover))}")

    return rendered


def cmd_list_styles(_args: argparse.Namespace) -> int:
    print("Available Xmas Advent Calendar Themes:\n")
    for key, info in THEME_CATALOG.items():
        print(f"  - {key:<12} {info['name']}")
        print(f"    适用场景: {info['best_for']}")
        print(f"    视觉材质: {info['palette']}\n")
    print("Available Photo Filters (--photo-filter): polaroid (default) | warm-film | original\n")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    input_path = Path(args.input).resolve()
    try:
        data = load_calendar_json(input_path)
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    errors, warnings = validate_calendar(data, base_dir=input_path.parent)
    for warn in warnings:
        print(f"[WARN]  {warn}")
    for err in errors:
        print(f"[ERROR] {err}", file=sys.stderr)

    if errors:
        print(f"\nValidation FAILED with {len(errors)} error(s) and {len(warnings)} warning(s).", file=sys.stderr)
        return 1

    doors = data.get("doors", [])
    photo_count = sum(1 for d in doors if isinstance(d, dict) and d.get("photo"))
    print(
        f"[OK] Validation passed: {input_path.name} "
        f"({len(doors)} doors, photos={photo_count}, theme='{data.get('theme', 'manor')}', "
        f"filter='{data.get('photoFilter', 'polaroid')}', "
        f"to='{data.get('recipient')}', from='{data.get('sender')}', "
        f"{len(warnings)} warning(s))."
    )
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    input_path = Path(args.input).resolve()
    output_path = Path(args.output).resolve()
    photos_dir = Path(args.photos_dir).expanduser().resolve() if args.photos_dir else None

    try:
        raw_data = load_calendar_json(input_path)
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    errors, warnings = validate_calendar(raw_data, base_dir=input_path.parent)
    for warn in warnings:
        print(f"[WARN]  {warn}")
    if errors:
        for err in errors:
            print(f"[ERROR] {err}", file=sys.stderr)
        print(f"\nBuild aborted: {len(errors)} validation error(s).", file=sys.stderr)
        return 1

    try:
        cfg, norm_warnings = normalize_calendar(
            raw_data,
            base_dir=input_path.parent,
            style_override=args.style,
            to_override=args.to,
            from_override=args.from_name,
            monogram_override=args.monogram,
            photos_dir=photos_dir,
            photo_filter_override=args.photo_filter,
            gift_mode_override=bool(args.gift_mode),
        )
        for warn in norm_warnings:
            print(f"[WARN]  {warn}")
        out_html = build_html(cfg)
    except Exception as exc:
        print(f"[ERROR] Build failed: {exc}", file=sys.stderr)
        return 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(out_html, encoding="utf-8")
    size_kb = output_path.stat().st_size / 1024.0
    embedded_photos = sum(1 for d in cfg["doors"] if d.get("photo"))

    print(f"[OK] Built standalone Advent Calendar: {output_path}")
    print(
        f"     Theme: {cfg['theme']} | Doors: {len(cfg['doors'])} | "
        f"Photos: {embedded_photos} (filter={cfg['photoFilter']}) | "
        f"GiftMode: {cfg['giftMode']} | "
        f"To: {cfg['recipient']} | From: {cfg['sender']} | Monogram: {cfg['monogram']} | "
        f"Size: {size_kb:.1f} KB"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="build_calendar.py",
        description="Validate and build 100% offline single-file HTML Christmas Advent Calendars.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list-styles", help="List built-in Advent Calendar visual themes.")
    p_list.set_defaults(func=cmd_list_styles)

    p_val = sub.add_parser("validate", help="Validate a calendar JSON specification.")
    p_val.add_argument("--input", "-i", required=True, help="Path to calendar JSON file.")
    p_val.set_defaults(func=cmd_validate)

    p_build = sub.add_parser("build", help="Compile a calendar JSON spec into standalone HTML.")
    p_build.add_argument("--input", "-i", required=True, help="Path to calendar JSON file.")
    p_build.add_argument("--output", "-o", required=True, help="Destination .html file path.")
    p_build.add_argument(
        "--style",
        choices=sorted(THEME_CATALOG.keys()),
        default=None,
        help="Override visual theme (manor | mahogany | nordic-wood).",
    )
    p_build.add_argument("--to", default=None, help="Override recipient display name.")
    p_build.add_argument(
        "--from",
        dest="from_name",
        default=None,
        help="Override sender display name.",
    )
    p_build.add_argument("--monogram", default=None, help="Override 1-2 character monogram crest.")
    p_build.add_argument(
        "--photos-dir",
        default=None,
        help="Directory of local photos to auto-match onto memory doors first, then remaining empty doors.",
    )
    p_build.add_argument(
        "--photo-filter",
        choices=sorted(VALID_PHOTO_FILTERS),
        default=None,
        help="Override photo tone filter (warm-film | polaroid | original).",
    )
    p_build.add_argument(
        "--gift-mode",
        action="store_true",
        help="Set giftMode=true to hide the in-page photo upload studio button for a pure recipient gift.",
    )
    p_build.set_defaults(func=cmd_build)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
