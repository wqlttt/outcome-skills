#!/usr/bin/env python3
"""
xmas-popup-card-maker CLI
Compiles a personalized Christmas pop-up card JSON specification into a single,
100% offline-ready, double-click deliverable HTML keepsake with a wax-sealed
envelope, true CSS 3D kirigami folding card, 6 interactive glowing memory
ornaments (supporting embedded personal photos & in-page upload studio), and a
pure Web Audio hand-cranked mechanical music box.

Zero third-party Python dependencies (Python 3.9+ stdlib only).
"""

from __future__ import annotations

import argparse
import base64
import html
import io
import json
import mimetypes
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = SKILL_ROOT / "resources" / "template.html"

THEME_CATALOG: dict[str, dict[str, Any]] = {
    "victorian": {
        "name": "维多利亚深绿烫金剪纸 (Victorian Gold-Foil Papercut)",
        "palette": {
            "evergreen": "#0d261f",
            "crimson": "#8c1d28",
            "gold_foil": "#e8c574",
            "cotton_cream": "#fcf6e8",
        },
        "default_atmosphere": "hearth",
        "best_for": "伴侣/挚友、复古奢华仪式感、典雅高级圣诞礼赠（默认首选）",
    },
    "nordic": {
        "name": "北欧雪白木刻版画 (Nordic Woodcut Snow)",
        "palette": {
            "slate_night": "#18293a",
            "snow_paper": "#f6f4ef",
            "berry_red": "#c94132",
            "spruce_green": "#2e5c4c",
        },
        "default_atmosphere": "aurora",
        "best_for": "极简清冷美学、设计师/文艺挚友、极光雪景、清新雅致祝福",
    },
    "gingerbread": {
        "name": "温暖姜饼可可手绘 (Warm Gingerbread Cocoa)",
        "palette": {
            "roasted_cocoa": "#2b1a12",
            "vanilla_icing": "#f9eedc",
            "gingerbread_caramel": "#c46d3b",
            "honey_gold": "#d99b38",
        },
        "default_atmosphere": "hearth",
        "best_for": "家人/闺蜜/孩子、温暖烘焙氛围、童趣温馨暖棕手账感",
    },
}

VALID_ATMOSPHERES = {"hearth", "aurora"}
VALID_MELODIES = {"jingle-bells", "we-wish"}
VALID_ORNAMENT_COLORS = {"crimson", "gold", "emerald", "sapphire", "amber", "berry"}
VALID_ORNAMENT_ICONS = {"snowflake", "star", "mug", "spark", "gift", "music"}
VALID_PHOTO_FILTERS = {"warm-film", "polaroid", "original"}
SUPPORTED_PHOTO_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
DEFAULT_PHOTO_POSITION = "50% 22%"

MIME_FALLBACK_MAP = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".heic": "image/heic",
    ".gif": "image/gif",
}

HTML_TAG_RE = re.compile(r"<[a-zA-Z/][^>]*>")


def escape_inline_script(text: str) -> str:
    """Prevent accidental </script> or HTML comment closure inside an inline <script> block."""
    escaped = re.sub(r"</script", r"<\/script", text, flags=re.IGNORECASE)
    return escaped.replace("<!--", r"<\!--")


def render_slot_template(raw_text: str, recipient: str, default_html: str) -> str:
    """Safely escape plain text while wrapping any recipient occurrence in a live data-slot."""
    cleaned = raw_text.strip()
    if not cleaned:
        return default_html
    if recipient and recipient in cleaned:
        before, after = cleaned.split(recipient, 1)
        return (
            f"{html.escape(before)}"
            f'<span data-slot="recipient">{html.escape(recipient)}</span>'
            f"{html.escape(after)}"
        )
    return html.escape(cleaned)


def resolve_photo_path(photo_ref: str, base_dir: Path | None = None) -> Path | None:
    """Resolve a local photo path relative to base_dir (input JSON parent) or CWD."""
    cleaned = photo_ref.strip()
    if not cleaned:
        return None
    raw = Path(cleaned).expanduser()
    if raw.is_absolute():
        return raw if raw.is_file() else None
    if base_dir is not None:
        candidate = (base_dir / raw).resolve()
        if candidate.is_file():
            return candidate
    cwd_candidate = (Path.cwd() / raw).resolve()
    if cwd_candidate.is_file():
        return cwd_candidate
    return None


def read_jpeg_exif_orientation(raw_bytes: bytes) -> int:
    """Pure-stdlib EXIF Orientation tag reader (returns 1..8, defaults to 1)."""
    if len(raw_bytes) < 12 or raw_bytes[0:2] != b"\xff\xd8":
        return 1
    pos = 2
    n = len(raw_bytes)
    while pos + 4 <= n:
        while pos < n and raw_bytes[pos] == 0xFF:
            pos += 1
        if pos >= n:
            break
        marker = raw_bytes[pos]
        pos += 1
        if marker in (0xD9, 0xDA):
            break
        if marker in (0xD0, 0xD1, 0xD2, 0xD3, 0xD4, 0xD5, 0xD6, 0xD7, 0xD8, 0x01):
            continue
        if pos + 2 > n:
            break
        seg_len = struct.unpack(">H", raw_bytes[pos : pos + 2])[0]
        if seg_len < 2 or pos + seg_len > n:
            break
        seg_data = raw_bytes[pos + 2 : pos + seg_len]
        pos += seg_len
        if marker == 0xE1 and seg_data.startswith(b"Exif\x00\x00"):
            tiff = seg_data[6:]
            if len(tiff) < 8:
                return 1
            endian = "<" if tiff[0:2] == b"II" else (">" if tiff[0:2] == b"MM" else "")
            if not endian:
                return 1
            ifd_offset = struct.unpack(endian + "I", tiff[4:8])[0]
            if ifd_offset + 2 > len(tiff):
                return 1
            entry_count = struct.unpack(endian + "H", tiff[ifd_offset : ifd_offset + 2])[0]
            entry_pos = ifd_offset + 2
            for _ in range(entry_count):
                if entry_pos + 12 > len(tiff):
                    break
                tag, field_type, count = struct.unpack(
                    endian + "HHI", tiff[entry_pos : entry_pos + 8]
                )
                if tag == 0x0112 and field_type == 3 and count >= 1:
                    val = struct.unpack(endian + "H", tiff[entry_pos + 8 : entry_pos + 10])[0]
                    return val if 1 <= val <= 8 else 1
                entry_pos += 12
            return 1
    return 1


def strip_jpeg_metadata(raw_bytes: bytes) -> bytes:
    """Strip EXIF/XMP (APP1), IPTC (APP13), and COM segments from a JPEG cleanly."""
    if len(raw_bytes) < 4 or raw_bytes[0:2] != b"\xff\xd8":
        return raw_bytes
    out = bytearray(b"\xff\xd8")
    pos = 2
    n = len(raw_bytes)
    while pos < n:
        if raw_bytes[pos] != 0xFF:
            return raw_bytes
        while pos < n and raw_bytes[pos] == 0xFF:
            pos += 1
        if pos >= n:
            break
        marker = raw_bytes[pos]
        pos += 1
        if marker == 0xDA:  # Start of Scan — keep remainder verbatim
            out.extend(b"\xff\xda")
            out.extend(raw_bytes[pos:])
            return bytes(out)
        if marker == 0xD9:  # End of Image
            out.extend(b"\xff\xd9")
            return bytes(out)
        if marker in (0xD0, 0xD1, 0xD2, 0xD3, 0xD4, 0xD5, 0xD6, 0xD7, 0xD8, 0x01):
            out.extend(bytes([0xFF, marker]))
            continue
        if pos + 2 > n:
            return raw_bytes
        seg_len = struct.unpack(">H", raw_bytes[pos : pos + 2])[0]
        if seg_len < 2 or pos + seg_len > n:
            return raw_bytes
        segment = raw_bytes[pos : pos + seg_len]
        pos += seg_len
        # Drop APP1 (EXIF/XMP), APP13 (IPTC/Photoshop), COM (comments)
        if marker in (0xE1, 0xED, 0xFE):
            continue
        out.extend(bytes([0xFF, marker]))
        out.extend(segment)
    return bytes(out)


def sips_get_dimensions(src_path: Path) -> tuple[int, int] | None:
    """Query image pixelWidth and pixelHeight using macOS sips."""
    try:
        proc = subprocess.run(
            ["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(src_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            return None
        w_match = re.search(r"pixelWidth:\s*(\d+)", proc.stdout)
        h_match = re.search(r"pixelHeight:\s*(\d+)", proc.stdout)
        if w_match and h_match:
            return int(w_match.group(1)), int(h_match.group(1))
    except OSError:
        return None
    return None


def embed_photo(
    photo_ref: str,
    base_dir: Path,
    max_dim: int = 960,
    quality: int = 82,
) -> str:
    """
    Compress, auto-orient, strip EXIF, and base64-embed a photo into a data URI.
    Zero third-party dependencies required:
      1. Keeps existing data:image/... URIs as-is.
      2. Tries macOS `sips` (+ pure-Python EXIF orientation bake & APP1 strip).
      3. Falls back to `PIL.Image` (`ImageOps.exif_transpose` + JPEG without EXIF).
      4. Final fallback: raw base64 with MIME detection.
    """
    cleaned = str(photo_ref).strip()
    if cleaned.startswith("data:image/"):
        return cleaned

    src_path = resolve_photo_path(cleaned, base_dir)
    if src_path is None:
        raise FileNotFoundError(f"Photo file not found: {photo_ref}")

    # Strategy 1: macOS sips (zero Python third-party deps, supports JPG/PNG/WEBP/HEIC)
    sips_bin = shutil.which("sips")
    if sips_bin:
        try:
            with tempfile.TemporaryDirectory() as tmp_dir:
                out_jpg = Path(tmp_dir) / "photo.jpg"
                cmd = [sips_bin]

                # Bake EXIF orientation into pixels before stripping EXIF metadata
                raw_head = src_path.read_bytes()
                orientation = read_jpeg_exif_orientation(raw_head)
                orient_flags: dict[int, list[str]] = {
                    2: ["-f", "horizontal"],
                    3: ["-r", "180"],
                    4: ["-f", "vertical"],
                    5: ["-r", "90", "-f", "horizontal"],
                    6: ["-r", "90"],
                    7: ["-r", "270", "-f", "horizontal"],
                    8: ["-r", "270"],
                }
                if orientation in orient_flags:
                    cmd.extend(orient_flags[orientation])

                # Only downscale when larger than max_dim (avoid upscaling small images)
                dims = sips_get_dimensions(src_path)
                if dims is None or max(dims) > max_dim:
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
                        str(out_jpg),
                    ]
                )
                proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
                if proc.returncode == 0 and out_jpg.is_file() and out_jpg.stat().st_size > 0:
                    jpg_bytes = strip_jpeg_metadata(out_jpg.read_bytes())
                    encoded = base64.b64encode(jpg_bytes).decode("ascii")
                    return f"data:image/jpeg;base64,{encoded}"
        except OSError:
            pass

    # Strategy 2: Pillow (optional fallback on Linux/Windows)
    try:
        from PIL import Image, ImageOps  # type: ignore

        with Image.open(src_path) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
                rgba = img.convert("RGBA")
                bg = Image.new("RGB", rgba.size, (252, 248, 240))
                bg.paste(rgba, mask=rgba.split()[-1])
                img = bg
            elif img.mode != "RGB":
                img = img.convert("RGB")

            resample = getattr(getattr(Image, "Resampling", Image), "LANCZOS", Image.BICUBIC)
            img.thumbnail((max_dim, max_dim), resample)

            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=quality, optimize=True)
            encoded = base64.b64encode(buf.getvalue()).decode("ascii")
            return f"data:image/jpeg;base64,{encoded}"
    except Exception:
        pass

    # Strategy 3: Raw base64 fallback with MIME detection
    mime, _ = mimetypes.guess_type(str(src_path))
    if not mime or not mime.startswith("image/"):
        mime = MIME_FALLBACK_MAP.get(src_path.suffix.lower(), "image/jpeg")
    encoded = base64.b64encode(src_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def collect_photos_from_dir(photos_dir: Path) -> list[Path]:
    """Return sorted supported image files inside a directory."""
    if not photos_dir.exists() or not photos_dir.is_dir():
        raise FileNotFoundError(f"Photos directory not found: {photos_dir}")
    files = [
        p
        for p in sorted(photos_dir.iterdir(), key=lambda item: item.name.lower())
        if p.is_file()
        and not p.name.startswith(".")
        and p.suffix.lower() in SUPPORTED_PHOTO_EXTS
    ]
    return files


def load_card_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Input card spec not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("Card spec root must be a JSON object.")
    return data


def resolve_theme(data: dict[str, Any]) -> str:
    return str(data.get("theme") or data.get("style") or "").strip().lower()


def validate_card(
    data: dict[str, Any],
    base_dir: Path | None = None,
) -> tuple[list[str], list[str]]:
    """Run static quality, personalization, photo path, and safety validation on a card JSON spec."""
    errors: list[str] = []
    warnings: list[str] = []

    for field in ("title", "recipient", "sender", "monogram", "letter", "ornaments"):
        if field not in data or not data[field]:
            errors.append(f"Missing required field: '{field}'")

    theme = resolve_theme(data)
    if not theme:
        errors.append("Missing required field: 'theme' (or alias 'style').")
    elif theme not in THEME_CATALOG:
        errors.append(
            f"Unknown theme '{theme}'. Must be one of: {', '.join(THEME_CATALOG.keys())}"
        )

    atmosphere = data.get("atmosphere")
    if atmosphere is not None and str(atmosphere) not in VALID_ATMOSPHERES:
        errors.append(
            f"Invalid atmosphere '{atmosphere}'. Must be one of: {', '.join(sorted(VALID_ATMOSPHERES))}"
        )

    melody = data.get("melody")
    if melody is not None and str(melody) not in VALID_MELODIES:
        errors.append(
            f"Invalid melody '{melody}'. Must be one of: {', '.join(sorted(VALID_MELODIES))}"
        )

    photo_filter = data.get("photoFilter")
    if photo_filter is not None and str(photo_filter).strip().lower() not in VALID_PHOTO_FILTERS:
        errors.append(
            f"Invalid photoFilter '{photo_filter}'. Must be one of: {', '.join(sorted(VALID_PHOTO_FILTERS))}"
        )

    gift_mode = data.get("giftMode")
    if gift_mode is not None and not isinstance(gift_mode, bool):
        errors.append("Field 'giftMode' must be a boolean (true or false).")

    monogram = str(data.get("monogram", "")).strip()
    if monogram and len(monogram) > 4:
        warnings.append(
            f"Monogram '{monogram}' is {len(monogram)} characters; keep 1-4 characters so it fits cleanly inside the embossed wax seal."
        )

    # Check plain-text slots for unintended raw HTML tags
    for text_field in (
        "title",
        "subtitle",
        "recipient",
        "sender",
        "monogram",
        "coverTagline",
        "musicBoxPlaque",
    ):
        val = data.get(text_field)
        if isinstance(val, str) and HTML_TAG_RE.search(val):
            warnings.append(
                f"Field '{text_field}' contains HTML-like tags; all slots render as plain text via html.escape/textContent."
            )

    # Validate inside letter
    letter = data.get("letter")
    if isinstance(letter, dict):
        paragraphs = letter.get("paragraphs")
        if isinstance(paragraphs, str):
            paragraphs = [p.strip() for p in paragraphs.splitlines() if p.strip()]
        if not isinstance(paragraphs, list) or len(paragraphs) == 0:
            errors.append("letter.paragraphs must be a non-empty list of strings.")
        else:
            total_chars = 0
            for idx, p in enumerate(paragraphs):
                if not isinstance(p, str) or not p.strip():
                    errors.append(f"letter.paragraphs[{idx}] must be a non-empty string.")
                else:
                    total_chars += len(p.strip())
                    if HTML_TAG_RE.search(p):
                        warnings.append(
                            f"letter.paragraphs[{idx}] contains HTML tags; will be escaped as plain text."
                        )
            if total_chars > 260:
                warnings.append(
                    f"Inside letter body is {total_chars} characters; consider keeping <= 220 characters for airy apron layout."
                )
    elif letter is not None:
        errors.append("'letter' must be a JSON object.")

    # Validate ornaments
    ornaments = data.get("ornaments")
    if isinstance(ornaments, list):
        count = len(ornaments)
        if count < 4 or count > 8:
            errors.append(
                f"'ornaments' must contain between 4 and 8 items (6 recommended); got {count}."
            )
        elif count != 6:
            warnings.append(
                f"'ornaments' has {count} items; 6 is the recommended balanced tree layout."
            )

        seen_ids: set[str] = set()
        for idx, item in enumerate(ornaments):
            if not isinstance(item, dict):
                errors.append(f"ornaments[{idx}] must be a JSON object.")
                continue
            oid = str(item.get("id", "")).strip()
            if not oid:
                errors.append(f"ornaments[{idx}] is missing required 'id'.")
            elif oid in seen_ids:
                errors.append(f"Duplicate ornament id '{oid}' at ornaments[{idx}].")
            else:
                seen_ids.add(oid)

            for req in ("date", "title", "message"):
                val = item.get(req)
                if not isinstance(val, str) or not val.strip():
                    errors.append(f"ornaments[{idx}] is missing required non-empty '{req}'.")
                elif HTML_TAG_RE.search(val):
                    warnings.append(
                        f"ornaments[{idx}].{req} contains HTML tags; will render safely as plain text."
                    )

            color = item.get("color")
            if color is not None and str(color) not in VALID_ORNAMENT_COLORS:
                warnings.append(
                    f"ornaments[{idx}].color '{color}' is not in {sorted(VALID_ORNAMENT_COLORS)}; will auto-fallback."
                )
            icon = item.get("icon")
            if icon is not None and str(icon) not in VALID_ORNAMENT_ICONS:
                warnings.append(
                    f"ornaments[{idx}].icon '{icon}' is not in {sorted(VALID_ORNAMENT_ICONS)}; will auto-fallback."
                )

            photo = item.get("photo")
            if photo is not None and photo != "":
                if not isinstance(photo, str):
                    errors.append(f"ornaments[{idx}].photo must be a file path string or data URI.")
                else:
                    p_str = photo.strip()
                    if p_str and not p_str.startswith("data:image/"):
                        resolved = resolve_photo_path(p_str, base_dir)
                        if resolved is None:
                            errors.append(
                                f"ornaments[{idx}].photo local file not found: '{p_str}'"
                            )

            photo_pos = item.get("photoPosition")
            if photo_pos is not None:
                if not isinstance(photo_pos, str):
                    errors.append(f"ornaments[{idx}].photoPosition must be a CSS object-position string.")
                elif HTML_TAG_RE.search(photo_pos):
                    warnings.append(
                        f"ornaments[{idx}].photoPosition contains HTML-like characters; use CSS object-position like '50% 22%'."
                    )

            photo_caption = item.get("photoCaption")
            if photo_caption is not None:
                if not isinstance(photo_caption, str):
                    errors.append(f"ornaments[{idx}].photoCaption must be a string.")
                elif HTML_TAG_RE.search(photo_caption):
                    warnings.append(
                        f"ornaments[{idx}].photoCaption contains HTML tags; will render safely as plain text."
                    )
    elif ornaments is not None:
        errors.append("'ornaments' must be a list of ornament objects.")

    return errors, warnings


def cmd_list_styles(_args: argparse.Namespace) -> int:
    print(json.dumps(THEME_CATALOG, ensure_ascii=False, indent=2))
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    input_path = Path(args.input).resolve()
    try:
        data = load_card_json(input_path)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    errors, warnings = validate_card(data, base_dir=input_path.parent)
    ornaments = data.get("ornaments", []) if isinstance(data.get("ornaments"), list) else []
    photo_count = sum(
        1
        for item in ornaments
        if isinstance(item, dict) and isinstance(item.get("photo"), str) and item.get("photo", "").strip()
    )

    report = {
        "file": str(input_path),
        "title": data.get("title", ""),
        "theme": resolve_theme(data),
        "recipient": data.get("recipient", ""),
        "sender": data.get("sender", ""),
        "monogram": data.get("monogram", ""),
        "photo_filter": str(data.get("photoFilter") or "warm-film").strip().lower(),
        "gift_mode": bool(data.get("giftMode", False)),
        "ornament_count": len(ornaments),
        "photo_count": photo_count,
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
    }

    if args.output:
        out_path = Path(args.output).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Validation report written to: {out_path}")
    else:
        print(json.dumps(report, ensure_ascii=False, indent=2))

    return 0 if report["valid"] else 1


def cmd_build(args: argparse.Namespace) -> int:
    input_path = Path(args.input).resolve()
    output_path = Path(args.output).resolve()

    try:
        data = load_card_json(input_path)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    # Apply CLI personalization overrides before validation
    if args.style:
        data["theme"] = args.style.strip().lower()
    if args.to:
        data["recipient"] = args.to.strip()
    if args.from_sender:
        data["sender"] = args.from_sender.strip()
    if args.monogram:
        data["monogram"] = args.monogram.strip()
    if args.atmosphere:
        data["atmosphere"] = args.atmosphere.strip().lower()
    if args.photo_filter:
        data["photoFilter"] = args.photo_filter.strip().lower()
    if args.gift_mode:
        data["giftMode"] = True

    # Auto-match sorted photos from --photos-dir onto ornaments[0..5] lacking explicit photo
    if args.photos_dir:
        photos_dir = Path(args.photos_dir).expanduser().resolve()
        try:
            dir_photos = collect_photos_from_dir(photos_dir)
        except FileNotFoundError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        ornaments_list = data.get("ornaments")
        if isinstance(ornaments_list, list):
            file_cursor = 0
            for idx in range(min(6, len(ornaments_list))):
                item = ornaments_list[idx]
                if not isinstance(item, dict):
                    continue
                existing = str(item.get("photo") or "").strip()
                if not existing and file_cursor < len(dir_photos):
                    item["photo"] = str(dir_photos[file_cursor])
                    file_cursor += 1
            if file_cursor == 0 and len(dir_photos) == 0:
                print(
                    f"WARNING: No supported image files ({', '.join(sorted(SUPPORTED_PHOTO_EXTS))}) found in {photos_dir}",
                    file=sys.stderr,
                )

    errors, warnings = validate_card(data, base_dir=input_path.parent)
    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    theme_id = resolve_theme(data)
    theme_meta = THEME_CATALOG[theme_id]
    atmosphere_id = str(data.get("atmosphere") or theme_meta["default_atmosphere"])
    melody_id = str(data.get("melody") or "jingle-bells")
    photo_filter = str(data.get("photoFilter") or "warm-film").strip().lower()
    gift_mode = bool(data.get("giftMode", False))

    recipient = str(data["recipient"]).strip()
    sender = str(data["sender"]).strip()
    monogram = str(data["monogram"]).strip()
    title = str(data["title"]).strip()
    subtitle = str(data.get("subtitle") or "NORTH POLE SPECIAL DELIVERY").strip()
    year = str(data.get("year") or "2026").strip()
    postmark_date = str(data.get("postmarkDate") or f"{year}.12.25").strip()
    postmark_place = str(data.get("postmarkPlace") or "NORTH POLE").strip()
    cover_tagline = str(
        data.get("coverTagline") or "愿这盏冬夜里的立体圣诞树，照亮你新一年的温暖旅程"
    ).strip()

    letter = data["letter"]
    raw_paragraphs = letter.get("paragraphs", [])
    if isinstance(raw_paragraphs, str):
        paragraphs = [p.strip() for p in raw_paragraphs.splitlines() if p.strip()]
    else:
        paragraphs = [str(p).strip() for p in raw_paragraphs if str(p).strip()]

    letter_greeting_raw = str(letter.get("greeting") or "").strip()
    letter_greeting_html = render_slot_template(
        letter_greeting_raw,
        recipient,
        f'亲爱的 <span data-slot="recipient">{html.escape(recipient)}</span>：',
    )
    letter_paragraphs_html = "".join(f"<p>{html.escape(p)}</p>" for p in paragraphs)
    letter_closing = str(letter.get("closing") or "圣诞快乐，岁岁常安").strip()
    letter_date = str(letter.get("date") or f"{year} 年 12 月 25 日").strip()

    plaque_raw = str(data.get("musicBoxPlaque") or "").strip()
    plaque_html = render_slot_template(
        plaque_raw,
        recipient,
        f'献给 <span data-slot="recipient">{html.escape(recipient)}</span> · {html.escape(year)}',
    )

    # Normalize ornaments and embed any local photos into compressed offline data URIs
    compiled_ornaments: list[dict[str, Any]] = []
    embedded_photo_count = 0
    for item in data["ornaments"]:
        entry: dict[str, Any] = {
            "id": str(item.get("id", "")).strip(),
            "date": str(item.get("date", "")).strip(),
            "title": str(item.get("title", "")).strip(),
            "message": str(item.get("message", "")).strip(),
        }
        if item.get("color"):
            entry["color"] = str(item["color"]).strip()
        if item.get("icon"):
            entry["icon"] = str(item["icon"]).strip()

        raw_photo = str(item.get("photo") or "").strip()
        if raw_photo:
            try:
                entry["photo"] = embed_photo(raw_photo, input_path.parent)
                embedded_photo_count += 1
            except FileNotFoundError as exc:
                print(f"ERROR: {exc}", file=sys.stderr)
                return 1
            entry["photoPosition"] = (
                str(item.get("photoPosition") or DEFAULT_PHOTO_POSITION).strip()
                or DEFAULT_PHOTO_POSITION
            )
        elif item.get("photoPosition"):
            entry["photoPosition"] = str(item["photoPosition"]).strip()

        raw_caption = str(item.get("photoCaption") or "").strip()
        if raw_caption:
            entry["photoCaption"] = raw_caption

        compiled_ornaments.append(entry)

    # All mutable card config lives cleanly in this single JSON payload for 100% pristine self-cloning
    runtime_payload = {
        "title": title,
        "subtitle": subtitle,
        "theme": theme_id,
        "atmosphere": atmosphere_id,
        "melody": melody_id,
        "recipient": recipient,
        "sender": sender,
        "monogram": monogram,
        "year": year,
        "postmarkDate": postmark_date,
        "postmarkPlace": postmark_place,
        "coverTagline": cover_tagline,
        "musicBoxPlaque": plaque_raw,
        "photoFilter": photo_filter,
        "giftMode": gift_mode,
        "letter": {
            "greeting": letter_greeting_raw,
            "paragraphs": paragraphs,
            "closing": letter_closing,
            "date": letter_date,
        },
        "ornaments": compiled_ornaments,
    }

    if not TEMPLATE_PATH.exists():
        print(f"ERROR: Template not found: {TEMPLATE_PATH}", file=sys.stderr)
        return 1

    template = TEMPLATE_PATH.read_text(encoding="utf-8")

    replacements = {
        "{{THEME_ID}}": html.escape(theme_id),
        "{{ATMOSPHERE_ID}}": html.escape(atmosphere_id),
        "{{PHOTO_FILTER}}": html.escape(photo_filter),
        "{{TITLE}}": html.escape(title),
        "{{SUBTITLE}}": html.escape(subtitle),
        "{{RECIPIENT}}": html.escape(recipient),
        "{{SENDER}}": html.escape(sender),
        "{{MONOGRAM}}": html.escape(monogram),
        "{{YEAR}}": html.escape(year),
        "{{POSTMARK_DATE}}": html.escape(postmark_date),
        "{{POSTMARK_PLACE}}": html.escape(postmark_place),
        "{{COVER_TAGLINE}}": html.escape(cover_tagline),
        "{{LETTER_GREETING_HTML}}": letter_greeting_html,
        "{{LETTER_PARAGRAPHS_HTML}}": letter_paragraphs_html,
        "{{LETTER_CLOSING}}": html.escape(letter_closing),
        "{{LETTER_DATE}}": html.escape(letter_date),
        "{{MUSIC_BOX_PLAQUE_HTML}}": plaque_html,
        "{{CARD_DATA_JSON}}": escape_inline_script(json.dumps(runtime_payload, ensure_ascii=False)),
    }

    final_html = template
    for token, value in replacements.items():
        final_html = final_html.replace(token, value)

    # Sanity check: ensure no unreplaced {{PLACEHOLDER}} tokens remain
    leftover = re.findall(r"\{\{[A-Z0-9_]+\}\}", final_html)
    if leftover:
        print(f"ERROR: Unreplaced template tokens detected: {sorted(set(leftover))}", file=sys.stderr)
        return 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(final_html, encoding="utf-8")

    size_kb = output_path.stat().st_size / 1024.0
    print(
        f"Success! Built standalone 3D Christmas pop-up card ({size_kb:.1f} KB, "
        f"theme={theme_id}, atmosphere={atmosphere_id}, to={recipient}, from={sender}, "
        f"monogram={monogram}, ornaments={len(compiled_ornaments)}, "
        f"photos={embedded_photo_count}, photoFilter={photo_filter}, giftMode={gift_mode})\n"
        f"Output: {output_path}"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="build_card.py",
        description="Build a zero-image-gen, 100% offline 3D Christmas pop-up card & hand-cranked Web Audio music box HTML.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_list = subparsers.add_parser("list-styles", help="List built-in themes and auto-selection guidelines.")
    p_list.set_defaults(func=cmd_list_styles)

    p_val = subparsers.add_parser("validate", help="Validate a card.json personalization spec.")
    p_val.add_argument("--input", required=True, help="Path to input card JSON file.")
    p_val.add_argument("--output", help="Optional path to write JSON validation report.")
    p_val.set_defaults(func=cmd_validate)

    p_build = subparsers.add_parser("build", help="Compile card.json into a single offline standalone .html file.")
    p_build.add_argument("--input", required=True, help="Path to input card JSON file.")
    p_build.add_argument("--output", required=True, help="Path to output standalone .html file.")
    p_build.add_argument(
        "--style",
        "--theme",
        dest="style",
        choices=sorted(THEME_CATALOG.keys()),
        help="Override visual theme.",
    )
    p_build.add_argument("--to", help="Override recipient name.")
    p_build.add_argument("--from", dest="from_sender", help="Override sender name.")
    p_build.add_argument("--monogram", help="Override 1-4 character wax seal monogram.")
    p_build.add_argument(
        "--atmosphere",
        choices=sorted(VALID_ATMOSPHERES),
        help="Override default lighting atmosphere.",
    )
    p_build.add_argument(
        "--photos-dir",
        help="Optional directory of images (.jpg/.jpeg/.png/.webp/.heic) auto-matched onto ornaments[0..5].",
    )
    p_build.add_argument(
        "--photo-filter",
        choices=sorted(VALID_PHOTO_FILTERS),
        help="Override photo filter style (warm-film, polaroid, original).",
    )
    p_build.add_argument(
        "--gift-mode",
        action="store_true",
        help="Enable pure recipient gift mode (hides the in-page upload studio button unless ?edit=1).",
    )
    p_build.set_defaults(func=cmd_build)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
