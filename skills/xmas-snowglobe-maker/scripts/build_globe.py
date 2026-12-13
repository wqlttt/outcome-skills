#!/usr/bin/env python3
"""
xmas-snowglobe-maker CLI
Compiles a personalized holiday snow globe JSON spec into a single,
100% offline-ready, museum-grade interactive HTML snow globe gift.

Zero third-party Python dependencies (Python 3.9+ stdlib only).
Works cleanly via `python3 scripts/build_globe.py ...` or `uv run scripts/build_globe.py ...`.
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

STYLE_CATALOG: dict[str, dict[str, Any]] = {
    "brass": {
        "name": "古典黄铜玻璃球 (Antique Brass & Mahogany)",
        "palette": {
            "wood": "#3e1e12",
            "metal": "#d4a84f",
            "sky": "#0c1728",
            "glow": "#ffcf70",
        },
        "best_for": "恋人、挚友、家人、长辈，偏爱典雅怀旧、暖黄壁炉与博物馆收藏质感",
        "default_scene": "cabin",
    },
    "felt": {
        "name": "北欧温暖毛毡童话球 (Nordic Birch & Cozy Felt)",
        "palette": {
            "wood": "#d8c2a6",
            "metal": "#d9a48f",
            "sky": "#2b3a55",
            "glow": "#ffe0a8",
        },
        "best_for": "闺蜜、孩子、文艺朋友、冬日烘焙/手账爱好者，偏爱柔和治愈与童话暖意",
        "default_scene": "street",
    },
    "aurora": {
        "name": "极光午夜星辉球 (Polar Aurora & Silver)",
        "palette": {
            "wood": "#151d2b",
            "metal": "#cfd8e3",
            "sky": "#07111f",
            "glow": "#7ef5d4",
        },
        "best_for": "星空/旅行爱好者、异地思念、浪漫仪式感，偏爱深邃极光与清冽星辉",
        "default_scene": "cabin",
    },
}

SCENE_CATALOG: dict[str, dict[str, str]] = {
    "cabin": {
        "name": "雪山暖灯木屋 (Alpine Timber Cabin)",
        "description": "雪峰松林间的木屋、袅袅炊烟、暖黄格子窗、红围巾雪人与趴在门阶的橘猫",
    },
    "street": {
        "name": "冬夜欧式街角 (Winter European Street)",
        "description": "尖顶烘焙店与书店街角、复古铁艺路灯、红邮筒、暖灯橱窗与窗台小猫",
    },
    "study": {
        "name": "暖灯书桌与猫 (Winter Attic Study & Cat)",
        "description": "霜花拱窗、绿罩黄铜台灯、热可可蒸汽、案头迷你圣诞树与蜷睡的猫",
    },
    "photo-frame": {
        "name": "复古黄铜相框雪景球 (Brass Photo Frame Globe)",
        "description": "球内拱形古黄铜纪念相框，雪松串灯、红围巾雪人与暖雪坡环绕，240+ 雪花与金箔飘过专属合照",
    },
}

PHOTO_FILTER_CATALOG: dict[str, str] = {
    "warm-film": "暖冬胶片 (Warm Winter Film)",
    "polaroid": "复古拍立得 (Vintage Polaroid)",
    "original": "原色通透 (Crisp Original)",
}

VALID_STYLES = set(STYLE_CATALOG.keys())
VALID_SCENES = set(SCENE_CATALOG.keys())
VALID_PHOTO_FILTERS = set(PHOTO_FILTER_CATALOG.keys())


def escape_inline_script(text: str) -> str:
    """Prevent accidental </script> or HTML comment breakage inside an inline <script> block."""
    return (
        text.replace("</", "<\\/")
        .replace("<!--", "<\\!--")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def strip_jpeg_metadata(jpeg_bytes: bytes) -> bytes:
    """Strip EXIF/XMP/IPTC/comment segments from JPEG bytes using stdlib only."""
    if len(jpeg_bytes) < 4 or jpeg_bytes[:2] != b"\xff\xd8":
        return jpeg_bytes

    out = bytearray(b"\xff\xd8")
    i = 2
    n = len(jpeg_bytes)

    while i < n:
        if jpeg_bytes[i] != 0xFF:
            out.extend(jpeg_bytes[i:])
            break

        # Skip any fill 0xFF bytes
        while i < n and jpeg_bytes[i] == 0xFF:
            i += 1
        if i >= n:
            break

        marker = jpeg_bytes[i]
        i += 1

        # EOI or standalone markers (RST0..RST7, TEM, SOI)
        if marker == 0xD9:
            out.extend(b"\xff\xd9")
            break
        if marker == 0x01 or (0xD0 <= marker <= 0xD8):
            out.extend(bytes((0xFF, marker)))
            continue

        # SOS: copy header + entire entropy-coded scan through EOI verbatim
        if marker == 0xDA:
            out.extend(b"\xff\xda")
            out.extend(jpeg_bytes[i:])
            break

        if i + 2 > n:
            break
        seg_len = int.from_bytes(jpeg_bytes[i : i + 2], "big")
        if seg_len < 2 or i + seg_len > n:
            out.extend(bytes((0xFF, marker)))
            out.extend(jpeg_bytes[i:])
            break

        # Drop EXIF/XMP (APP1=0xE1), IPTC/Photoshop (APP13=0xED), Adobe/misc APP3..APP15, COM (0xFE)
        # Keep APP0 (JFIF=0xE0) and APP2 (ICC=0xE2) and all image frame/table markers
        if marker in (0xE1, 0xFE) or (0xE3 <= marker <= 0xEF):
            i += seg_len
            continue

        out.extend(bytes((0xFF, marker)))
        out.extend(jpeg_bytes[i : i + seg_len])
        i += seg_len

    return bytes(out)


def resolve_photo_path(photo_ref: str, base_dir: Path | None = None) -> Path | None:
    """Resolve a local photo path against base_dir first, then CWD."""
    cleaned = photo_ref.strip()
    if not cleaned or cleaned.startswith("data:image/"):
        return None
    raw = Path(cleaned).expanduser()
    if raw.is_absolute():
        return raw if raw.is_file() else None
    candidates: list[Path] = []
    if base_dir is not None:
        candidates.append((base_dir / raw).resolve())
    candidates.append(raw.resolve())
    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def _sips_query_props(src: Path) -> tuple[int, int, int]:
    """Query pixelWidth, pixelHeight, and EXIF orientation via macOS sips."""
    proc = subprocess.run(
        [
            "sips",
            "-g",
            "pixelWidth",
            "-g",
            "pixelHeight",
            "-g",
            "orientation",
            str(src),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    width = 0
    height = 0
    orientation = 1
    if proc.returncode == 0:
        for line in proc.stdout.splitlines():
            m_w = re.search(r"pixelWidth:\s*(\d+)", line)
            m_h = re.search(r"pixelHeight:\s*(\d+)", line)
            m_o = re.search(r"orientation:\s*(\d+)", line)
            if m_w:
                width = int(m_w.group(1))
            if m_h:
                height = int(m_h.group(1))
            if m_o:
                orientation = int(m_o.group(1))
    return width, height, orientation


def embed_photo(
    photo_ref: str,
    base_dir: Path,
    max_dim: int = 960,
    quality: int = 82,
) -> str:
    """
    Compress a local photo and return an EXIF-stripped data:image/jpeg;base64,... URI.
    Zero third-party dependencies: macOS `sips` -> `PIL.Image` fallback -> raw base64 fallback.
    """
    if not photo_ref or not photo_ref.strip():
        return ""
    cleaned = photo_ref.strip()
    if cleaned.startswith("data:image/"):
        return cleaned

    src = resolve_photo_path(cleaned, base_dir)
    if src is None:
        raise FileNotFoundError(f"Photo file not found: '{photo_ref}'")

    # Strategy 1: macOS sips (zero Python dependencies)
    if shutil.which("sips"):
        try:
            with tempfile.TemporaryDirectory(prefix="snowglobe_sips_") as tmpdir:
                dst = Path(tmpdir) / "embedded.jpg"
                w, h, orientation = _sips_query_props(src)
                cmd = ["sips"]

                # Bake EXIF orientation into pixel data before stripping APP1 metadata
                if orientation == 2:
                    cmd += ["-f", "horizontal"]
                elif orientation == 3:
                    cmd += ["-r", "180"]
                elif orientation == 4:
                    cmd += ["-f", "vertical"]
                elif orientation == 5:
                    cmd += ["-f", "horizontal", "-r", "270"]
                elif orientation == 6:
                    cmd += ["-r", "90"]
                elif orientation == 7:
                    cmd += ["-f", "horizontal", "-r", "90"]
                elif orientation == 8:
                    cmd += ["-r", "270"]

                if max(w, h) > max_dim or (w == 0 and h == 0):
                    cmd += ["-Z", str(max_dim)]

                cmd += [
                    "-s",
                    "format",
                    "jpeg",
                    "-s",
                    "formatOptions",
                    str(quality),
                    str(src),
                    "--out",
                    str(dst),
                ]
                res = subprocess.run(cmd, capture_output=True, text=True, check=False)
                if res.returncode == 0 and dst.is_file() and dst.stat().st_size > 0:
                    raw_jpg = strip_jpeg_metadata(dst.read_bytes())
                    b64 = base64.b64encode(raw_jpg).decode("ascii")
                    return f"data:image/jpeg;base64,{b64}"
        except Exception:
            pass

    # Strategy 2: Optional PIL.Image fallback
    try:
        from PIL import Image, ImageOps  # type: ignore

        with Image.open(src) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode in ("RGBA", "LA") or (
                img.mode == "P" and "transparency" in img.info
            ):
                rgba = img.convert("RGBA")
                bg = Image.new("RGB", rgba.size, (18, 18, 24))
                bg.paste(rgba, mask=rgba.getchannel("A"))
                rgb = bg
            else:
                rgb = img.convert("RGB")

            resampling = getattr(Image, "Resampling", Image).LANCZOS
            rgb.thumbnail((max_dim, max_dim), resampling)
            buf = io.BytesIO()
            rgb.save(buf, format="JPEG", quality=quality, optimize=True)
            raw_jpg = strip_jpeg_metadata(buf.getvalue())
            b64 = base64.b64encode(raw_jpg).decode("ascii")
            return f"data:image/jpeg;base64,{b64}"
    except Exception:
        pass

    # Strategy 3: Raw base64 fallback (still strips JPEG EXIF if JPEG)
    raw = src.read_bytes()
    mime, _ = mimetypes.guess_type(str(src))
    if not mime or not mime.startswith("image/"):
        mime = "image/jpeg"
    if mime == "image/jpeg":
        raw = strip_jpeg_metadata(raw)
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"


def load_spec_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Input snow globe spec not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("Snow globe spec root must be a JSON object.")
    return data


def default_monogram(recipient: str) -> str:
    cleaned = recipient.strip()
    if not cleaned:
        return "❄"
    return cleaned[0].upper()


def validate_spec(
    data: dict[str, Any],
    base_dir: Path | None = None,
) -> tuple[list[str], list[str]]:
    """Run static QA checks on a snow globe JSON specification."""
    errors: list[str] = []
    warnings: list[str] = []

    for field in ("title", "style", "recipient", "sender", "letter"):
        val = data.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            errors.append(f"Missing required field: '{field}'")

    style = data.get("style")
    if style and style not in VALID_STYLES:
        errors.append(
            f"Unknown style '{style}'. Must be one of: {', '.join(sorted(VALID_STYLES))}"
        )

    scene = data.get("scene", "cabin")
    if scene not in VALID_SCENES:
        errors.append(
            f"Unknown scene '{scene}'. Must be one of: {', '.join(sorted(VALID_SCENES))}"
        )

    photo_filter = data.get("photoFilter")
    if photo_filter is not None:
        if not isinstance(photo_filter, str) or photo_filter not in VALID_PHOTO_FILTERS:
            errors.append(
                f"Unknown photoFilter '{photo_filter}'. Must be one of: {', '.join(sorted(VALID_PHOTO_FILTERS))}"
            )

    gift_mode = data.get("giftMode")
    if gift_mode is not None and not isinstance(gift_mode, bool):
        errors.append("'giftMode' must be a boolean (true or false).")

    for photo_field in ("globePhoto", "letterPhoto"):
        photo_val = data.get(photo_field)
        if photo_val is not None:
            if not isinstance(photo_val, str):
                errors.append(f"'{photo_field}' must be a file path or data:image/... URI.")
            elif photo_val.strip() and not photo_val.strip().startswith("data:image/"):
                if resolve_photo_path(photo_val, base_dir) is None:
                    errors.append(
                        f"Local photo file for '{photo_field}' does not exist: '{photo_val}'"
                    )

    for str_field in ("globePhotoPosition", "letterPhotoCaption", "letterPhotoBackNote"):
        str_val = data.get(str_field)
        if str_val is not None and not isinstance(str_val, str):
            errors.append(f"'{str_field}' must be a string if provided.")

    monogram = data.get("monogram")
    if monogram is not None:
        if not isinstance(monogram, str) or not monogram.strip():
            errors.append("'monogram' must be a non-empty string if provided.")
        elif len(monogram.strip()) > 3:
            warnings.append(
                f"'monogram' ('{monogram}') is longer than 3 characters; 1–2 chars fit the wax seal best."
            )

    plaque = data.get("plaqueText")
    if plaque is not None:
        if not isinstance(plaque, str) or not plaque.strip():
            errors.append("'plaqueText' must be a non-empty string if provided.")
        elif len(plaque.strip()) > 24:
            warnings.append(
                f"'plaqueText' ({len(plaque.strip())} chars) exceeds 24 characters and may wrap tightly on the brass plaque."
            )

    snow_density = data.get("snowDensity")
    if snow_density is not None:
        if not isinstance(snow_density, int) or isinstance(snow_density, bool):
            errors.append("'snowDensity' must be an integer between 120 and 360.")
        elif not (120 <= snow_density <= 360):
            warnings.append(
                f"'snowDensity' ({snow_density}) is outside recommended 120–360 range; it will be clamped at runtime."
            )

    letter = data.get("letter")
    if isinstance(letter, dict):
        paragraphs = letter.get("paragraphs")
        if not isinstance(paragraphs, list) or len(paragraphs) == 0:
            errors.append("'letter.paragraphs' must be a non-empty list of strings.")
        else:
            for idx, p in enumerate(paragraphs):
                if not isinstance(p, str) or not p.strip():
                    errors.append(f"'letter.paragraphs[{idx}]' must be a non-empty string.")
            if len(paragraphs) > 7:
                warnings.append(
                    f"'letter.paragraphs' has {len(paragraphs)} paragraphs; 2–5 paragraphs read best inside the velvet drawer."
                )
    elif letter is not None:
        errors.append("'letter' must be a JSON object.")

    return errors, warnings


def _normalize_cli_photo_arg(raw_arg: str) -> str:
    cleaned = raw_arg.strip()
    if not cleaned or cleaned.startswith("data:image/"):
        return cleaned
    cand = Path(cleaned).expanduser()
    if cand.is_file():
        return str(cand.resolve())
    return cleaned


def apply_cli_overrides(data: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    """Return a normalized copy of spec with CLI personalization flags applied."""
    cfg = copy.deepcopy(data)

    old_recipient = str(cfg.get("recipient", "")).strip()
    year = str(cfg.get("year") or "2026").strip()

    if getattr(args, "style", None):
        cfg["style"] = args.style

    cli_photo = getattr(args, "photo", None)
    if cli_photo:
        cfg["globePhoto"] = _normalize_cli_photo_arg(cli_photo)

    cli_letter_photo = getattr(args, "letter_photo", None)
    if cli_letter_photo:
        cfg["letterPhoto"] = _normalize_cli_photo_arg(cli_letter_photo)

    cli_scene = getattr(args, "scene", None)
    if cli_scene:
        cfg["scene"] = cli_scene
    elif cli_photo:
        # Automatically showcase uploaded globe photo inside the Brass Photo Frame Globe
        cfg["scene"] = "photo-frame"
    elif not cfg.get("scene"):
        if str(cfg.get("globePhoto") or "").strip():
            cfg["scene"] = "photo-frame"
        else:
            style_key = cfg.get("style", "brass")
            cfg["scene"] = STYLE_CATALOG.get(style_key, STYLE_CATALOG["brass"])["default_scene"]

    cli_filter = getattr(args, "photo_filter", None)
    if cli_filter:
        cfg["photoFilter"] = cli_filter
    elif not cfg.get("photoFilter"):
        cfg["photoFilter"] = "warm-film"

    if getattr(args, "gift_mode", False):
        cfg["giftMode"] = True
    else:
        cfg["giftMode"] = bool(cfg.get("giftMode", False))

    if getattr(args, "to", None):
        new_recipient = args.to.strip()
        cfg["recipient"] = new_recipient
        if old_recipient and new_recipient != old_recipient:
            if isinstance(cfg.get("title"), str) and old_recipient in cfg["title"]:
                cfg["title"] = cfg["title"].replace(old_recipient, new_recipient)
            if not getattr(args, "plaque", None):
                if isinstance(cfg.get("plaqueText"), str) and old_recipient in cfg["plaqueText"]:
                    cfg["plaqueText"] = cfg["plaqueText"].replace(old_recipient, new_recipient)
                else:
                    cfg["plaqueText"] = f"致{new_recipient} · {year} 雪夜"
            letter = cfg.get("letter")
            if isinstance(letter, dict) and isinstance(letter.get("title"), str):
                if old_recipient in letter["title"]:
                    letter["title"] = letter["title"].replace(old_recipient, new_recipient)

    if getattr(args, "from_sender", None):
        cfg["sender"] = args.from_sender.strip()

    if getattr(args, "monogram", None):
        cfg["monogram"] = args.monogram.strip()

    if getattr(args, "plaque", None):
        cfg["plaqueText"] = args.plaque.strip()

    # Fill defaults cleanly
    recipient = str(cfg["recipient"]).strip()
    sender = str(cfg["sender"]).strip()
    cfg["year"] = year
    cfg["recipient"] = recipient
    cfg["sender"] = sender
    cfg["monogram"] = str(cfg.get("monogram") or default_monogram(recipient)).strip()
    cfg["plaqueText"] = str(cfg.get("plaqueText") or f"致{recipient} · {year} 雪夜").strip()
    cfg["subtitle"] = str(
        cfg.get("subtitle") or "拖拽摇晃或按空格键起雪 · 轻点黄铜铭牌拉开暗格信笺"
    ).strip()
    cfg["postcardGreeting"] = str(cfg.get("postcardGreeting") or "Merry Christmas").strip()
    cfg["initialLightsOn"] = bool(cfg.get("initialLightsOn", True))

    # Normalize optional photo slots
    cfg["globePhoto"] = str(cfg.get("globePhoto") or "").strip()
    cfg["globePhotoPosition"] = str(cfg.get("globePhotoPosition") or "50% 22%").strip()
    cfg["letterPhoto"] = str(cfg.get("letterPhoto") or "").strip()
    cfg["letterPhotoCaption"] = str(
        cfg.get("letterPhotoCaption") if cfg.get("letterPhotoCaption") is not None else f"{year} 冬日合照"
    ).strip()
    cfg["letterPhotoBackNote"] = str(cfg.get("letterPhotoBackNote") or "").strip()

    density = cfg.get("snowDensity", 240)
    if isinstance(density, int) and not isinstance(density, bool):
        cfg["snowDensity"] = max(120, min(360, density))
    else:
        cfg["snowDensity"] = 240

    letter = cfg["letter"]
    if isinstance(letter, dict):
        letter["title"] = str(letter.get("title") or f"亲爱的{recipient}：").strip()
        letter["date"] = str(letter.get("date") or f"{year} 年冬 · 雪夜").strip()
        letter["closing"] = str(letter.get("closing") or "愿冬夜有光，岁岁常安。").strip()
        letter["signOff"] = str(letter.get("signOff") or "来自").strip()
        if isinstance(letter.get("paragraphs"), list):
            letter["paragraphs"] = [str(p).strip() for p in letter["paragraphs"] if str(p).strip()]
        cfg["postcardQuote"] = str(cfg.get("postcardQuote") or letter["closing"]).strip()
    else:
        cfg["postcardQuote"] = str(cfg.get("postcardQuote") or "愿冬夜有光，岁岁常安。").strip()

    return cfg


def cmd_list_styles(_args: argparse.Namespace) -> int:
    catalog = {
        "styles": STYLE_CATALOG,
        "scenes": SCENE_CATALOG,
        "photoFilters": PHOTO_FILTER_CATALOG,
    }
    print(json.dumps(catalog, ensure_ascii=False, indent=2))
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    input_path = Path(args.input).resolve()
    try:
        data = load_spec_json(input_path)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    errors, warnings = validate_spec(data, base_dir=input_path.parent)
    report = {
        "file": str(input_path),
        "title": data.get("title", ""),
        "style": data.get("style", ""),
        "scene": data.get("scene", "cabin"),
        "photoFilter": data.get("photoFilter", "warm-film"),
        "giftMode": bool(data.get("giftMode", False)),
        "hasGlobePhoto": bool(str(data.get("globePhoto") or "").strip()),
        "hasLetterPhoto": bool(str(data.get("letterPhoto") or "").strip()),
        "recipient": data.get("recipient", ""),
        "sender": data.get("sender", ""),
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
        raw_data = load_spec_json(input_path)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    cfg = apply_cli_overrides(raw_data, args)
    errors, warnings = validate_spec(cfg, base_dir=input_path.parent)
    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    # Compress & embed local photos as offline EXIF-free base64 JPEG data URIs
    embedded_notes: list[str] = []
    for photo_field, label in (("globePhoto", "globe"), ("letterPhoto", "letter")):
        raw_ref = cfg.get(photo_field, "")
        if raw_ref:
            try:
                data_uri = embed_photo(raw_ref, base_dir=input_path.parent, max_dim=960, quality=82)
                cfg[photo_field] = data_uri
                kb = (len(data_uri) * 3 / 4) / 1024.0
                embedded_notes.append(f"{label}_photo={kb:.1f}KB")
            except Exception as exc:
                print(f"ERROR: Failed to embed '{photo_field}': {exc}", file=sys.stderr)
                return 1

    if not TEMPLATE_PATH.exists():
        print(f"ERROR: Template not found at {TEMPLATE_PATH}", file=sys.stderr)
        return 1

    template = TEMPLATE_PATH.read_text(encoding="utf-8")

    letter = cfg["letter"]
    recipient = cfg["recipient"]
    letter_title = letter["title"]
    if recipient and recipient in letter_title:
        letter_prefix, letter_suffix = letter_title.split(recipient, 1)
    else:
        letter_prefix, letter_suffix = "亲爱的", "："

    paragraphs_html = "\n          ".join(
        f"<p>{html.escape(p)}</p>" for p in letter["paragraphs"]
    )

    replacements = {
        "{{PAGE_TITLE}}": html.escape(cfg["title"]),
        "{{THEME_ID}}": html.escape(cfg["style"]),
        "{{SCENE_ID}}": html.escape(cfg["scene"]),
        "{{PHOTO_FILTER}}": html.escape(cfg["photoFilter"]),
        "{{GIFT_MODE}}": "true" if cfg["giftMode"] else "false",
        "{{PLAQUE_TEXT}}": html.escape(cfg["plaqueText"]),
        "{{RECIPIENT}}": html.escape(recipient),
        "{{SENDER}}": html.escape(cfg["sender"]),
        "{{MONOGRAM}}": html.escape(cfg["monogram"]),
        "{{SUBTITLE}}": html.escape(cfg["subtitle"]),
        "{{LETTER_PREFIX}}": html.escape(letter_prefix),
        "{{LETTER_SUFFIX}}": html.escape(letter_suffix),
        "{{LETTER_DATE}}": html.escape(letter["date"]),
        "{{LETTER_CLOSING}}": html.escape(letter["closing"]),
        "{{LETTER_SIGNOFF}}": html.escape(letter["signOff"]),
        "{{LETTER_PARAGRAPHS_HTML}}": paragraphs_html,
        "{{LETTER_PHOTO_CAPTION}}": html.escape(cfg["letterPhotoCaption"]),
        "{{LETTER_PHOTO_BACK_NOTE}}": html.escape(cfg["letterPhotoBackNote"]),
        "{{YEAR}}": html.escape(cfg["year"]),
        "{{GLOBE_CONFIG_JSON}}": escape_inline_script(
            json.dumps(cfg, ensure_ascii=False)
        ),
    }

    final_html = template
    for token, value in replacements.items():
        final_html = final_html.replace(token, value)

    # Sanity check: ensure no unresolved {{...}} placeholders remain
    if "{{" in final_html and "}}" in final_html:
        leftover = sorted(set(re.findall(r"\{\{[A-Z0-9_]+\}\}", final_html)))
        if leftover:
            print(
                f"ERROR: Unresolved template placeholders: {', '.join(leftover)}",
                file=sys.stderr,
            )
            return 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(final_html, encoding="utf-8")

    size_kb = output_path.stat().st_size / 1024.0
    extra = (", " + ", ".join(embedded_notes)) if embedded_notes else ""
    print(
        f"Success! Built standalone snow globe HTML ({size_kb:.1f} KB, "
        f"style={cfg['style']}, scene={cfg['scene']}, filter={cfg['photoFilter']}, "
        f"giftMode={cfg['giftMode']}, to={cfg['recipient']}, from={cfg['sender']}{extra})\n"
        f"Output: {output_path}"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="build_globe.py",
        description="Build a museum-grade, 100% offline interactive HTML Christmas snow globe gift.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_list = subparsers.add_parser(
        "list-styles", help="List available snow globe visual themes, miniature scenes, and photo filters."
    )
    p_list.set_defaults(func=cmd_list_styles)

    p_val = subparsers.add_parser(
        "validate", help="Validate a snow globe JSON specification."
    )
    p_val.add_argument("--input", required=True, help="Path to input JSON spec.")
    p_val.add_argument("--output", help="Optional path to save JSON validation report.")
    p_val.set_defaults(func=cmd_validate)

    p_build = subparsers.add_parser(
        "build", help="Compile a JSON spec into a 100% offline standalone .html snow globe."
    )
    p_build.add_argument("--input", required=True, help="Path to input JSON spec.")
    p_build.add_argument("--output", required=True, help="Path to output standalone .html file.")
    p_build.add_argument(
        "--style",
        choices=sorted(VALID_STYLES),
        help="Override visual theme (brass, felt, or aurora).",
    )
    p_build.add_argument(
        "--scene",
        choices=sorted(VALID_SCENES),
        help="Override miniature interior diorama (cabin, street, study, or photo-frame).",
    )
    p_build.add_argument("--to", help="Override recipient name.")
    p_build.add_argument(
        "--from", dest="from_sender", help="Override sender name."
    )
    p_build.add_argument("--monogram", help="Override wax-seal monogram (1–3 chars).")
    p_build.add_argument("--plaque", help="Override brass nameplate engraving text.")
    p_build.add_argument(
        "--photo",
        help="Local image path (or data URI) to embed inside the glass globe (auto-selects photo-frame scene unless --scene is given).",
    )
    p_build.add_argument(
        "--letter-photo",
        dest="letter_photo",
        help="Local image path (or data URI) to paperclip onto the velvet drawer secret letter.",
    )
    p_build.add_argument(
        "--photo-filter",
        dest="photo_filter",
        choices=sorted(VALID_PHOTO_FILTERS),
        help="Photo color grading filter (warm-film, polaroid, or original).",
    )
    p_build.add_argument(
        "--gift-mode",
        dest="gift_mode",
        action="store_true",
        help="Hide the in-page upload studio button for clean recipient gifting (reopenable via ?edit=1).",
    )
    p_build.set_defaults(func=cmd_build)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
