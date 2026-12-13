#!/usr/bin/env python3
"""
xmas-wax-seal-letter-maker CLI
Compiles a structured Christmas wax-seal letter JSON spec into a single,
100% offline-ready, zero-CDN interactive HTML keepsake with:
  - Act 1: 3D cracking wax-seal envelope
  - Act 2: Tri-folded cotton stationery + candle-revealed invisible ink
  - Act 3: Vintage Polar Express ticket + real star-cutout hole punch

Zero third-party Python dependencies (Python 3.9+ stdlib only).
Works via `python3 scripts/build_letter.py ...` or `uv run scripts/build_letter.py ...`.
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
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = SKILL_ROOT / "resources" / "template.html"

STYLE_CATALOG: dict[str, dict[str, Any]] = {
    "burgundy": {
        "name": "酒红火漆棉纸古典信 (Burgundy Wax & Cotton)",
        "palette": {
            "desk": "#1d1210",
            "paper": "#faf3e6",
            "wax": "#8f1d24",
            "gold": "#cfa14a",
        },
        "best_for": "恋人、挚友、家人、深情壁炉平安夜长信、古典浪漫仪式感（默认推荐）",
    },
    "pine": {
        "name": "松林烫金极地冬夜信 (Nordic Pine & Gold Foil)",
        "palette": {
            "desk": "#0f1d1b",
            "paper": "#f5f2ea",
            "wax": "#1d5a46",
            "gold": "#dfc174",
        },
        "best_for": "极地特快派对邀约、朋友/同事/孩子、北欧星空森林与新年启程",
    },
    "ivory": {
        "name": "暖白炉火手写私语信 (Ivory Hearth & Linen)",
        "palette": {
            "desk": "#e9dfd1",
            "paper": "#fffdf8",
            "wax": "#b24c3e",
            "ink": "#5c3d2e",
        },
        "best_for": "师长、前辈、客户致谢、温柔克制的年末回望、浅色手写信美学",
    },
}

DEFAULT_PUNCH_MARKS = [
    {"symbol": "★", "word": "常暖"},
    {"symbol": "✦", "word": "顺遂"},
    {"symbol": "❄", "word": "可期"},
]

VALID_PHOTO_FILTERS = ("warm-film", "polaroid", "original")
DEFAULT_PHOTO_FILTER = "warm-film"
DEFAULT_LETTER_PHOTO_POS = "50% 22%"
DEFAULT_TICKET_PHOTO_POS = "50% 20%"

STAR_CUTOUT_PATH = (
    "M63 26 L68.6 38.2 L82 39.8 L72.1 49.0 L74.7 62.2 "
    "L63 55.6 L51.3 62.2 L53.9 49.0 L44 39.8 L57.4 38.2 Z"
)


def escape_inline_script(js_text: str) -> str:
    """Prevent accidental </script> closure inside an inline HTML <script> block."""
    return js_text.replace("</", "<\\/")


def strip_jpeg_metadata(jpeg_bytes: bytes) -> bytes:
    """Remove EXIF/GPS/IPTC/XMP/COM segments from a JPEG byte stream (stdlib only)."""
    if len(jpeg_bytes) < 4 or jpeg_bytes[:2] != b"\xff\xd8":
        return jpeg_bytes

    out = bytearray(b"\xff\xd8")
    i = 2
    n = len(jpeg_bytes)
    try:
        while i < n:
            if jpeg_bytes[i] != 0xFF:
                return jpeg_bytes
            while i < n and jpeg_bytes[i] == 0xFF:
                i += 1
            if i >= n:
                break
            marker = jpeg_bytes[i]
            i += 1

            # SOS (Start of Scan): append marker + rest of file untouched
            if marker == 0xDA:
                out.extend(b"\xff\xda")
                out.extend(jpeg_bytes[i:])
                return bytes(out)

            # EOI or standalone markers without length
            if marker == 0xD9:
                out.extend(b"\xff\xd9")
                return bytes(out)
            if marker == 0x01 or (0xD0 <= marker <= 0xD7):
                out.extend(bytes([0xFF, marker]))
                continue

            if i + 2 > n:
                return jpeg_bytes
            seg_len = int.from_bytes(jpeg_bytes[i : i + 2], "big")
            if seg_len < 2 or i + seg_len > n:
                return jpeg_bytes

            # Drop EXIF/XMP (APP1=0xE1), IPTC/Adobe/other APP3..APP15 (0xE3..0xEF), COM (0xFE)
            drop = marker == 0xE1 or (0xE3 <= marker <= 0xEF) or marker == 0xFE
            if not drop:
                out.extend(bytes([0xFF, marker]))
                out.extend(jpeg_bytes[i : i + seg_len])
            i += seg_len
    except Exception:
        return jpeg_bytes

    return bytes(out) if len(out) > 2 else jpeg_bytes


def resolve_photo_path(photo_ref: str, base_dir: Path | None = None) -> Path | None:
    """Resolve a local photo path relative to base_dir (falling back to CWD)."""
    raw = str(photo_ref or "").strip()
    if not raw or raw.startswith("data:image/"):
        return None
    candidate = Path(raw).expanduser()
    if candidate.is_absolute():
        return candidate if candidate.is_file() else None
    if base_dir is not None:
        rel = (base_dir / candidate).resolve()
        if rel.is_file():
            return rel
    cwd_rel = (Path.cwd() / candidate).resolve()
    if cwd_rel.is_file():
        return cwd_rel
    return None


def _parse_sips_props(text: str) -> dict[str, str]:
    props: dict[str, str] = {}
    for line in text.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            props[k.strip()] = v.strip()
    return props


def embed_photo(
    photo_ref: str,
    base_dir: Path,
    max_dim: int = 960,
    quality: int = 82,
) -> str:
    """Compress a local photo to an EXIF-stripped JPEG data URI with zero third-party deps.

    Pipeline: macOS `sips` -> `PIL.Image` fallback -> raw base64 fallback.
    """
    ref = str(photo_ref or "").strip()
    if not ref:
        return ""
    if ref.startswith("data:image/"):
        return ref

    src_path = resolve_photo_path(ref, base_dir)
    if src_path is None:
        raise FileNotFoundError(f"Photo file not found: {ref}")

    # 1. macOS `sips` path (supports JPEG, PNG, HEIC, WebP, TIFF natively)
    sips_bin = shutil.which("sips")
    if sips_bin:
        try:
            with tempfile.TemporaryDirectory(prefix="xmas_letter_photo_") as tmpdir:
                out_jpg = Path(tmpdir) / "photo.jpg"
                info_proc = subprocess.run(
                    [sips_bin, "-g", "pixelWidth", "-g", "pixelHeight", "-g", "orientation", str(src_path)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                props = _parse_sips_props(info_proc.stdout)
                try:
                    w = int(float(props.get("pixelWidth", "0")))
                    h = int(float(props.get("pixelHeight", "0")))
                except ValueError:
                    w, h = 0, 0

                cmd = [
                    sips_bin,
                    "-s",
                    "format",
                    "jpeg",
                    "-s",
                    "formatOptions",
                    str(quality),
                ]
                if max(w, h) > max_dim or (w == 0 and h == 0):
                    cmd.extend(["-Z", str(max_dim)])
                cmd.extend([str(src_path), "--out", str(out_jpg)])

                conv = subprocess.run(cmd, capture_output=True, text=True, check=False)
                if conv.returncode == 0 and out_jpg.is_file() and out_jpg.stat().st_size > 0:
                    # Bake residual EXIF orientation before stripping EXIF metadata
                    out_info = subprocess.run(
                        [sips_bin, "-g", "orientation", str(out_jpg)],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    out_orient = _parse_sips_props(out_info.stdout).get("orientation", "")
                    rotate_map = {"3": "180", "6": "90", "8": "270"}
                    if out_orient in rotate_map:
                        subprocess.run(
                            [sips_bin, "-r", rotate_map[out_orient], str(out_jpg)],
                            capture_output=True,
                            text=True,
                            check=False,
                        )
                    raw_jpg = strip_jpeg_metadata(out_jpg.read_bytes())
                    b64 = base64.b64encode(raw_jpg).decode("ascii")
                    return f"data:image/jpeg;base64,{b64}"
        except Exception:
            pass

    # 2. Pillow (PIL.Image) fallback
    try:
        from PIL import Image, ImageOps  # type: ignore

        with Image.open(src_path) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode in ("RGBA", "LA", "PA") or (
                img.mode == "P" and "transparency" in img.info
            ):
                rgba = img.convert("RGBA")
                bg = Image.new("RGB", rgba.size, (250, 243, 230))
                bg.paste(rgba, mask=rgba.split()[-1])
                img = bg
            elif img.mode != "RGB":
                img = img.convert("RGB")

            if max(img.size) > max_dim:
                resample = getattr(Image, "Resampling", Image).LANCZOS
                img.thumbnail((max_dim, max_dim), resample)

            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=quality, optimize=True)
            raw_jpg = strip_jpeg_metadata(buf.getvalue())
            b64 = base64.b64encode(raw_jpg).decode("ascii")
            return f"data:image/jpeg;base64,{b64}"
    except Exception:
        pass

    # 3. Raw base64 fallback (still strips EXIF if JPEG)
    raw = src_path.read_bytes()
    mime, _ = mimetypes.guess_type(str(src_path))
    if not mime or not mime.startswith("image/"):
        ext_map = {
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".png": "image/png",
            ".webp": "image/webp",
            ".gif": "image/gif",
            ".avif": "image/avif",
        }
        mime = ext_map.get(src_path.suffix.lower(), "image/jpeg")
    if mime == "image/jpeg":
        raw = strip_jpeg_metadata(raw)
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"


def load_letter_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Input letter spec not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("Letter spec root must be a JSON object.")
    return data


def validate_letter(
    data: dict[str, Any], base_dir: Path | None = None
) -> tuple[list[str], list[str]]:
    """Run static schema & quality checks on a letter.json specification."""
    errors: list[str] = []
    warnings: list[str] = []

    for field in ("title", "theme", "recipient", "sender", "monogram", "letter", "secrets", "ticket"):
        if field not in data or data[field] in (None, "", []):
            errors.append(f"Missing required field: '{field}'")

    theme = data.get("theme")
    if theme and theme not in STYLE_CATALOG:
        errors.append(
            f"Unknown theme '{theme}'. Must be one of: {', '.join(STYLE_CATALOG.keys())}"
        )

    monogram = str(data.get("monogram", "")).strip()
    if monogram and len(monogram) > 2:
        warnings.append(
            f"Monogram '{monogram}' has {len(monogram)} characters; 1–2 characters fit best inside the sculpted wax seal."
        )

    letter = data.get("letter")
    para_count = 0
    if isinstance(letter, dict):
        for req in ("dateline", "paragraphs", "closing"):
            if not letter.get(req):
                errors.append(f"Missing required field: 'letter.{req}'")
        paragraphs = letter.get("paragraphs")
        if isinstance(paragraphs, list):
            para_count = len(paragraphs)
            if para_count == 0:
                errors.append("'letter.paragraphs' must contain at least 1 paragraph.")
            for idx, p in enumerate(paragraphs):
                if not isinstance(p, str) or not p.strip():
                    errors.append(f"'letter.paragraphs[{idx}]' must be a non-empty string.")
        elif paragraphs is not None:
            errors.append("'letter.paragraphs' must be a list of strings.")
    elif letter is not None:
        errors.append("'letter' must be a JSON object.")

    secrets = data.get("secrets")
    if isinstance(secrets, list):
        if len(secrets) == 0:
            errors.append("'secrets' must contain at least 1 invisible-ink secret.")
        elif len(secrets) > 5:
            errors.append(f"'secrets' supports at most 5 items; got {len(secrets)}.")
        elif len(secrets) != 3:
            warnings.append(
                f"Recommended secret count is 3 for balanced candle-baking pacing; got {len(secrets)}."
            )
        for idx, item in enumerate(secrets):
            if not isinstance(item, dict):
                errors.append(f"'secrets[{idx}]' must be a JSON object.")
                continue
            if not isinstance(item.get("text"), str) or not item["text"].strip():
                errors.append(f"'secrets[{idx}].text' must be a non-empty string.")
            after_p = item.get("afterParagraph")
            if after_p is not None:
                if not isinstance(after_p, int) or after_p < 1 or (para_count and after_p > para_count):
                    warnings.append(
                        f"'secrets[{idx}].afterParagraph' ({after_p}) is outside 1..{para_count}; it will be clamped."
                    )
    elif secrets is not None:
        errors.append("'secrets' must be a list of secret objects.")

    ticket = data.get("ticket")
    if isinstance(ticket, dict):
        for req in ("fromStation", "toStation", "date", "boardingNote"):
            if not isinstance(ticket.get(req), str) or not ticket[req].strip():
                errors.append(f"Missing required field: 'ticket.{req}'")
        punch_marks = ticket.get("punchMarks")
        if punch_marks is not None:
            if not isinstance(punch_marks, list) or len(punch_marks) != 3:
                errors.append("'ticket.punchMarks' must be a list of exactly 3 objects ({symbol, word}).")
            else:
                for idx, pm in enumerate(punch_marks):
                    if not isinstance(pm, dict) or not pm.get("word"):
                        errors.append(f"'ticket.punchMarks[{idx}]' must include a non-empty 'word'.")
    elif ticket is not None:
        errors.append("'ticket' must be a JSON object.")

    # Optional photo & gift-mode fields validation
    photo_filter = data.get("photoFilter")
    if photo_filter is not None and photo_filter != "":
        if not isinstance(photo_filter, str) or photo_filter not in VALID_PHOTO_FILTERS:
            errors.append(
                f"Invalid 'photoFilter' value '{photo_filter}'. Must be one of: {', '.join(VALID_PHOTO_FILTERS)}"
            )

    for bool_field in ("candleDevelopPhoto", "giftMode"):
        if bool_field in data and data[bool_field] is not None:
            if not isinstance(data[bool_field], bool):
                errors.append(f"'{bool_field}' must be a boolean (true/false).")

    for str_field in (
        "letterPhotoPosition",
        "letterPhotoCaption",
        "letterPhotoBackNote",
        "ticketPhotoPosition",
    ):
        if str_field in data and data[str_field] is not None:
            if not isinstance(data[str_field], str):
                errors.append(f"'{str_field}' must be a string.")

    for photo_field in ("letterPhoto", "ticketPhoto"):
        val = data.get(photo_field)
        if val is None or val == "":
            continue
        if not isinstance(val, str):
            errors.append(f"'{photo_field}' must be a local file path or 'data:image/...' string.")
            continue
        trimmed = val.strip()
        if trimmed.startswith(("http://", "https://")):
            errors.append(
                f"'{photo_field}' cannot use remote URLs ('{trimmed}'); provide a local image path or 'data:image/...' URI."
            )
        elif not trimmed.startswith("data:image/"):
            resolved = resolve_photo_path(trimmed, base_dir)
            if resolved is None:
                errors.append(f"Photo file not found for '{photo_field}': '{trimmed}'")

    return errors, warnings


def render_secret_band_html(idx: int, secret: dict[str, Any]) -> str:
    label = html.escape(str(secret.get("label") or f"密语 · {idx + 1}"))
    prompt_hint = html.escape(
        str(secret.get("promptHint") or "此处似乎藏着隐形墨水… 拖动蜡烛靠近烘烤")
    )
    text = html.escape(str(secret["text"]))
    return (
        f'<div class="secret-band" data-secret-index="{idx}">'
        '<div class="secret-toast-glow" aria-hidden="true"></div>'
        '<div class="heat-shimmer" aria-hidden="true"></div>'
        '<div class="secret-header">'
        f'<span class="secret-tag">{label}</span>'
        '<span class="secret-status-pill">未显影 · 需烛火烘烤</span>'
        "</div>"
        '<div class="secret-body-stack">'
        f'<div class="secret-watermark" aria-hidden="true">{prompt_hint}</div>'
        f'<p class="secret-ink-text">{text}</p>'
        "</div>"
        '<div class="secret-heat-bar" aria-hidden="true"><div class="secret-heat-fill"></div></div>'
        "</div>"
    )


def render_letter_panels(
    paragraphs: list[str], secrets: list[dict[str, Any]]
) -> tuple[str, str, str]:
    """Interleave paragraphs & secret bands, then split cleanly into 3 tri-fold panels."""
    n_paras = len(paragraphs)
    buckets: dict[int, list[str]] = {i: [] for i in range(1, n_paras + 1)}

    for idx, secret in enumerate(secrets):
        after_p = secret.get("afterParagraph")
        if isinstance(after_p, int):
            target = max(1, min(n_paras, after_p))
        else:
            # Spread evenly across paragraphs
            target = max(1, min(n_paras, round(((idx + 1) * n_paras) / (len(secrets) + 1))))
        buckets[target].append(render_secret_band_html(idx, secret))

    blocks: list[str] = []
    for p_idx, para in enumerate(paragraphs, start=1):
        blocks.append(f'<p class="letter-para">{html.escape(para)}</p>')
        blocks.extend(buckets[p_idx])

    total = len(blocks)
    if total <= 2:
        return "".join(blocks), "", ""
    if total == 3:
        return blocks[0], blocks[1], blocks[2]

    # Balanced tri-fold split (top panel already hosts crest + salutation; bot hosts signature)
    cut1 = max(1, round(total * 0.3))
    cut2 = max(cut1 + 1, round(total * 0.72))
    cut2 = min(total - 1, cut2)

    top_html = "\n".join(blocks[:cut1])
    mid_html = "\n".join(blocks[cut1:cut2])
    bot_html = "\n".join(blocks[cut2:])
    return top_html, mid_html, bot_html


def render_ticket_punch_cells(punch_marks: list[dict[str, Any]]) -> tuple[str, str]:
    cells: list[str] = []
    chips: list[str] = []

    for idx, mark in enumerate(punch_marks[:3]):
        symbol = html.escape(str(mark.get("symbol") or "★"))
        word = html.escape(str(mark.get("word") or f"福{idx + 1}"))
        mask_id = f"punch-mask-{idx}"
        aria_label = f"检票打孔 {idx + 1}：{word}"

        cell_html = (
            f'<button type="button" class="punch-cell" data-punch-index="{idx}" '
            f'data-word="{word}" aria-label="{aria_label}">'
            '<svg class="punch-cell-svg" viewBox="0 0 126 104" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
            "<defs>"
            f'<mask id="{mask_id}">'
            '<rect x="0" y="0" width="126" height="104" fill="white" />'
            f'<path class="punch-star-cutout" d="{STAR_CUTOUT_PATH}" fill="black" />'
            "</mask>"
            "</defs>"
            f'<g mask="url(#{mask_id})">'
            '<rect x="0" y="0" width="126" height="104" fill="var(--ticket-stub-tint)" />'
            '<rect x="6" y="6" width="114" height="92" rx="3" fill="none" stroke="rgba(181,131,46,0.34)" stroke-width="1" />'
            "</g>"
            '<circle class="punch-target-ring" cx="63" cy="46" r="19" fill="rgba(181,131,46,0.08)" stroke="var(--ticket-frame)" stroke-width="1.3" stroke-dasharray="3 2.5" />'
            f'<text class="punch-glyph" x="63" y="52" text-anchor="middle" fill="var(--ticket-frame)" font-size="16">{symbol}</text>'
            f'<path class="punch-star-rim" d="{STAR_CUTOUT_PATH}" fill="none" stroke="rgba(96,58,20,0.62)" stroke-width="1.6" />'
            "</svg>"
            f'<span class="punch-word">{word}</span>'
            "</button>"
        )
        cells.append(cell_html)
        chips.append(f'<span class="blessing-chip" data-chip-index="{idx}">{symbol} {word}</span>')

    return "\n".join(cells), "\n".join(chips)


def cmd_list_styles(_args: argparse.Namespace) -> int:
    print(json.dumps(STYLE_CATALOG, ensure_ascii=False, indent=2))
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    input_path = Path(args.input).resolve()
    try:
        data = load_letter_json(input_path)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    errors, warnings = validate_letter(data, base_dir=input_path.parent)
    report = {
        "file": str(input_path),
        "title": data.get("title", ""),
        "theme": data.get("theme", ""),
        "recipient": data.get("recipient", ""),
        "sender": data.get("sender", ""),
        "monogram": data.get("monogram", ""),
        "secret_count": len(data.get("secrets", [])) if isinstance(data.get("secrets"), list) else 0,
        "has_letter_photo": bool(str(data.get("letterPhoto") or "").strip()),
        "has_ticket_photo": bool(str(data.get("ticketPhoto") or "").strip()),
        "photo_filter": str(data.get("photoFilter") or DEFAULT_PHOTO_FILTER),
        "candle_develop_photo": bool(data.get("candleDevelopPhoto", False)),
        "gift_mode": bool(data.get("giftMode", False)),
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
        data = load_letter_json(input_path)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    # Apply CLI overrides prior to validation so overrides are checked cleanly
    if args.style:
        data["theme"] = args.style
    if args.to:
        data["recipient"] = args.to.strip()
    if args.from_sender:
        data["sender"] = args.from_sender.strip()
    if args.monogram:
        data["monogram"] = args.monogram.strip()
    if args.letter_photo:
        lp = args.letter_photo.strip()
        if not lp.startswith("data:image/"):
            p_cwd = Path(lp).expanduser()
            if not p_cwd.is_absolute() and (Path.cwd() / p_cwd).is_file():
                lp = str((Path.cwd() / p_cwd).resolve())
        data["letterPhoto"] = lp
    if args.ticket_photo:
        tp = args.ticket_photo.strip()
        if not tp.startswith("data:image/"):
            p_cwd = Path(tp).expanduser()
            if not p_cwd.is_absolute() and (Path.cwd() / p_cwd).is_file():
                tp = str((Path.cwd() / p_cwd).resolve())
        data["ticketPhoto"] = tp
    if args.candle_develop_photo:
        data["candleDevelopPhoto"] = True
    if args.photo_filter:
        data["photoFilter"] = args.photo_filter
    if args.gift_mode:
        data["giftMode"] = True

    errors, warnings = validate_letter(data, base_dir=input_path.parent)
    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    if not TEMPLATE_PATH.exists():
        print(f"ERROR: Template not found: {TEMPLATE_PATH}", file=sys.stderr)
        return 1

    theme_id = str(data["theme"])
    recipient = str(data["recipient"]).strip()
    sender = str(data["sender"]).strip()
    monogram = str(data["monogram"]).strip()[:2]
    if monogram.isascii():
        monogram = monogram.upper()

    env = data.get("envelope") if isinstance(data.get("envelope"), dict) else {}
    letter = data["letter"]
    secrets = data["secrets"]
    ticket = data["ticket"]

    opening_quote = str(letter.get("openingQuote", "")).strip()
    opening_quote_html = (
        f'<blockquote class="letter-epigraph">{html.escape(opening_quote)}</blockquote>'
        if opening_quote
        else ""
    )

    postscript = str(letter.get("postscript", "")).strip()
    postscript_html = (
        f'<p class="letter-ps">{html.escape(postscript)}</p>'
        if postscript
        else ""
    )

    top_html, mid_html, bot_html = render_letter_panels(letter["paragraphs"], secrets)

    ticket_route = f"{ticket['fromStation']} ⟶ {ticket['toStation']}"
    car = str(ticket.get("car") or "CAR 12").strip()
    seat = str(ticket.get("seat") or "SEAT 25").strip()
    ticket_date_seat = f"{ticket['date']} · {car} · {seat}"

    punch_marks = ticket.get("punchMarks") or DEFAULT_PUNCH_MARKS
    punch_buttons_html, blessing_chips_html = render_ticket_punch_cells(punch_marks)

    photo_filter = str(data.get("photoFilter") or DEFAULT_PHOTO_FILTER).strip()
    if photo_filter not in VALID_PHOTO_FILTERS:
        photo_filter = DEFAULT_PHOTO_FILTER
    gift_mode = bool(data.get("giftMode", False))
    candle_develop_photo = bool(data.get("candleDevelopPhoto", False))
    letter_photo_pos = str(data.get("letterPhotoPosition") or DEFAULT_LETTER_PHOTO_POS).strip() or DEFAULT_LETTER_PHOTO_POS
    letter_photo_caption = str(data.get("letterPhotoCaption") or "").strip()
    letter_photo_back_note = str(data.get("letterPhotoBackNote") or "").strip()
    ticket_photo_pos = str(data.get("ticketPhotoPosition") or DEFAULT_TICKET_PHOTO_POS).strip() or DEFAULT_TICKET_PHOTO_POS

    try:
        letter_photo_data = embed_photo(
            str(data.get("letterPhoto") or ""),
            input_path.parent,
            max_dim=960,
            quality=82,
        )
        ticket_photo_data = embed_photo(
            str(data.get("ticketPhoto") or ""),
            input_path.parent,
            max_dim=480,
            quality=82,
        )
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    runtime_payload = {
        "title": data["title"],
        "theme": theme_id,
        "recipient": recipient,
        "sender": sender,
        "monogram": monogram,
        "ticketRoute": ticket_route,
        "ticketDate": ticket_date_seat,
        "secretCount": len(secrets),
        "photoFilter": photo_filter,
        "giftMode": gift_mode,
        "letterPhoto": letter_photo_data,
        "letterPhotoPosition": letter_photo_pos,
        "letterPhotoCaption": letter_photo_caption,
        "letterPhotoBackNote": letter_photo_back_note,
        "candleDevelopPhoto": candle_develop_photo,
        "ticketPhoto": ticket_photo_data,
        "ticketPhotoPosition": ticket_photo_pos,
    }

    replacements = {
        "{{THEME_ID}}": html.escape(theme_id),
        "{{PHOTO_FILTER}}": html.escape(photo_filter),
        "{{PAGE_TITLE}}": html.escape(str(data["title"])),
        "{{RECIPIENT}}": html.escape(recipient),
        "{{SENDER}}": html.escape(sender),
        "{{MONOGRAM}}": html.escape(monogram),
        "{{ENVELOPE_TOP}}": html.escape(str(env.get("addressTop") or "2026 · 岁末冬夜特快专递")),
        "{{ENVELOPE_FROM_SUFFIX}}": html.escape(str(env.get("fromSuffix") or "北境炉火邮局")),
        "{{STAMP_VALUE}}": html.escape(str(env.get("stampValue") or "25¢")),
        "{{STAMP_TITLE}}": html.escape(str(env.get("stampTitle") or "NORTH POLE EXPRESS")),
        "{{POSTMARK_DATE}}": html.escape(str(env.get("postmarkDate") or "DEC 25 2026")),
        "{{POSTMARK_CITY}}": html.escape(str(env.get("postmarkCity") or "WINTER POST")),
        "{{SEAL_HINT}}": html.escape(str(env.get("sealHint") or "轻按火漆印章 · 启封冬夜来信")),
        "{{LETTER_CREST}}": html.escape(str(letter.get("crest") or "NORTH POLE CORRESPONDENCE · 2026")),
        "{{LETTER_DATELINE}}": html.escape(str(letter["dateline"])),
        "{{LETTER_SALUTATION_PREFIX}}": html.escape(str(letter.get("salutationPrefix", "亲爱的"))),
        "{{LETTER_SALUTATION_SUFFIX}}": html.escape(str(letter.get("salutationSuffix", "："))),
        "{{LETTER_OPENING_QUOTE_HTML}}": opening_quote_html,
        "{{LETTER_PANEL_TOP_HTML}}": top_html,
        "{{LETTER_PANEL_MID_HTML}}": mid_html,
        "{{LETTER_PANEL_BOT_HTML}}": bot_html,
        "{{LETTER_CLOSING}}": html.escape(str(letter["closing"])),
        "{{LETTER_SIGNATURE_PREFIX}}": html.escape(str(letter.get("signaturePrefix") or "致以冬日最暖的问候")),
        "{{LETTER_POSTSCRIPT_HTML}}": postscript_html,
        "{{SECRET_COUNT}}": str(len(secrets)),
        "{{TICKET_SERIES}}": html.escape(str(ticket.get("series") or "THE POLAR EXPRESS · 极地特快纪念票")),
        "{{TICKET_SERIAL}}": html.escape(str(ticket.get("serial") or "NO. 2026-1225")),
        "{{TICKET_ROUTE}}": html.escape(ticket_route),
        "{{TICKET_DATE_SEAT}}": html.escape(ticket_date_seat),
        "{{TICKET_CLASS}}": html.escape(str(ticket.get("classLabel") or "FIRST CLASS · 暖炉观星座")),
        "{{TICKET_BOARDING_NOTE}}": html.escape(str(ticket["boardingNote"])),
        "{{TICKET_STAMPED_LABEL}}": html.escape(str(ticket.get("stampedLabel") or "已检票 · 准予登车")),
        "{{TICKET_BLESSING_WORD}}": html.escape(str(ticket.get("blessingWord") or "BELIEVE · 愿你常暖")),
        "{{TICKET_PUNCH_BUTTONS_HTML}}": punch_buttons_html,
        "{{TICKET_BLESSING_CHIPS_HTML}}": blessing_chips_html,
        "{{LETTER_DATA_JSON}}": escape_inline_script(json.dumps(runtime_payload, ensure_ascii=False)),
    }

    final_html = TEMPLATE_PATH.read_text(encoding="utf-8")
    for token, value in replacements.items():
        final_html = final_html.replace(token, value)

    # Adjust wax monogram font-size cleanly if 2-character monogram
    if len(monogram) > 1:
        final_html = final_html.replace('font-size="34" font-weight="600"', 'font-size="25" font-weight="600"')

    leftovers = re.findall(r"\{\{[A-Z0-9_]+\}\}", final_html)
    if leftovers:
        print(f"ERROR: Unreplaced template tokens found: {sorted(set(leftovers))}", file=sys.stderr)
        return 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(final_html, encoding="utf-8")

    size_kb = output_path.stat().st_size / 1024.0
    print(
        f"Success! Built standalone wax-seal letter HTML "
        f"({size_kb:.1f} KB, theme={theme_id}, to={recipient}, from={sender}, monogram={monogram}, "
        f"secrets={len(secrets)}, letterPhoto={'yes' if letter_photo_data else 'no'}, "
        f"ticketPhoto={'yes' if ticket_photo_data else 'no'}, filter={photo_filter}, "
        f"candleDevelop={'on' if candle_develop_photo else 'off'}, giftMode={'on' if gift_mode else 'off'})\n"
        f"Output: {output_path}"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="build_letter.py",
        description="Build a 100% offline interactive HTML Christmas wax-seal letter & Polar Express ticket.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_list = subparsers.add_parser("list-styles", help="List built-in letter themes and auto-selection guidance.")
    p_list.set_defaults(func=cmd_list_styles)

    p_val = subparsers.add_parser("validate", help="Run static schema & quality checks on a letter JSON spec.")
    p_val.add_argument("--input", required=True, help="Path to input letter JSON file.")
    p_val.add_argument("--output", help="Optional path to save JSON validation report.")
    p_val.set_defaults(func=cmd_validate)

    p_build = subparsers.add_parser("build", help="Compile letter JSON into a single 100% offline .html keepsake.")
    p_build.add_argument("--input", required=True, help="Path to input letter JSON file.")
    p_build.add_argument("--output", required=True, help="Path to output standalone .html file.")
    p_build.add_argument(
        "--style",
        choices=sorted(STYLE_CATALOG.keys()),
        help="Override visual theme (burgundy, pine, ivory).",
    )
    p_build.add_argument("--to", help="Override recipient name.")
    p_build.add_argument("--from", dest="from_sender", help="Override sender name.")
    p_build.add_argument("--monogram", help="Override wax seal monogram (1–2 characters).")
    p_build.add_argument("--letter-photo", help="Embed a local photo (or data URI) tucked inside the cotton letter.")
    p_build.add_argument("--ticket-photo", help="Embed a local portrait (or data URI) as a vintage oval stamp on the Polar Express ticket.")
    p_build.add_argument(
        "--candle-develop-photo",
        action="store_true",
        help="Start the letter photo as a faded sepia negative that warms & develops under the beeswax candle.",
    )
    p_build.add_argument(
        "--photo-filter",
        choices=list(VALID_PHOTO_FILTERS),
        help="Photo aesthetic tone: warm-film (default), polaroid, or original.",
    )
    p_build.add_argument(
        "--gift-mode",
        action="store_true",
        help="Hide the in-page photo upload studio button for clean recipient gifting (still reachable via ?edit=1).",
    )
    p_build.set_defaults(func=cmd_build)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
