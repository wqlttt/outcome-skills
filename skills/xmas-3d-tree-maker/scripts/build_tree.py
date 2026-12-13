#!/usr/bin/env python3
"""
xmas-3d-tree-maker CLI
Compiles a personalized Three.js 3D Christmas Tree JSON spec into a single,
100% offline-ready, double-click deliverable interactive HTML gift.

Zero third-party Python dependencies (Python 3.9+ stdlib only).
Works cleanly via `python3 scripts/build_tree.py ...` or `uv run scripts/build_tree.py ...`.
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
THREE_VENDOR_PATH = RESOURCES_DIR / "vendor" / "three-bundle.min.js"

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".heic", ".bmp"}

STYLE_CATALOG: dict[str, dict[str, Any]] = {
    "starlight": {
        "name": "星辉流金 (Starlight Champagne)",
        "accent": "#ffd97d",
        "best_for": "默认首选；还原抖音爆款 Three.js 午夜星空与香槟流金光带，适配一切搞笑表情包与浪漫合照",
    },
    "aurora": {
        "name": "极光冰蓝 (Polar Aurora)",
        "accent": "#7df7e8",
        "best_for": "清冽冰川极光、星空旅行合照、极简科技与酷炫赛博风",
    },
    "sakura": {
        "name": "粉雪玫瑰 (Rose Quartz Snow)",
        "accent": "#ffb8d0",
        "best_for": "送恋人、闺蜜、甜妹萌宠或梦幻粉金少女心氛围",
    },
    "emerald": {
        "name": "翡翠森夜 (Emerald Pines)",
        "accent": "#6ef0ae",
        "best_for": "森系复古、经典圣诞树松绿与暖金灯串质感",
    },
    "nebula": {
        "name": "星云幻紫 (Cosmic Nebula)",
        "accent": "#c8a2ff",
        "best_for": "二次元角色、梦幻星系、创意整活与紫色星海氛围",
    },
    "crimson": {
        "name": "炽金圣诞 (Festive Crimson)",
        "accent": "#ff8e72",
        "best_for": "家人长辈、热闹派对、经典圣诞红金暖意",
    },
}

SHAPE_CATALOG: dict[str, str] = {
    "tree": "星光圣诞树 (Conical Spiral Tree)",
    "heart": "3D 立体爱心 (Volumetric 3D Heart)",
    "nebula": "宇宙星云散开 (Cosmic Nebula Scatter)",
    "carousel": "旋转木马星环 (Orbital Saturn Carousel)",
    "spiral": "银河双螺旋 (Twin-Helix Galaxy Vortex)",
}

MASCOT_CATALOG: dict[str, str] = {
    "chubby-star": "抱臂小黄崽（原创傲娇梨形星宝，自带爆款反差萌氛围）",
    "ginger-cat": "围巾小橘猫（冬日红围巾圣诞帽橘猫）",
    "snow-bear": "礼盒小雪熊（怀抱金丝带圣诞礼盒的北极小熊）",
    "star-bunny": "星光垂耳兔（手捧发光小星星的奶油兔）",
}

SPRITE_STYLE_CATALOG: dict[str, str] = {
    "cutout": "原图透底贴纸（自动保留 PNG 透明背景，方图自动柔化圆角）",
    "remove-bg": "智能一键去白底（客户端边缘泛洪抠图，普通白底 JPG 秒变悬浮 3D 贴纸）",
    "badge": "柔光水晶圆徽（人像偏上构图 + 发光金属光环）",
    "polaroid": "星光拍立得相片（奶油宽边发光相纸，适合合照回忆树）",
}

VALID_STYLES = set(STYLE_CATALOG.keys())
VALID_SHAPES = set(SHAPE_CATALOG.keys())
VALID_MASCOTS = set(MASCOT_CATALOG.keys())
VALID_SPRITE_STYLES = set(SPRITE_STYLE_CATALOG.keys())


def escape_inline_script(text: str) -> str:
    """Prevent accidental </script> or HTML comment breakage inside an inline <script> block."""
    return (
        text.replace("</", "<\\/")
        .replace("<!--", "<\\!--")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def escape_vendor_script(js_text: str) -> str:
    """Safely escape closing script tags inside minified third-party JS."""
    return re.sub(r"</script", "<\\/script", js_text, flags=re.IGNORECASE)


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
        while i < n and jpeg_bytes[i] == 0xFF:
            i += 1
        if i >= n:
            break
        marker = jpeg_bytes[i]
        i += 1

        if marker == 0xD9:
            out.extend(b"\xff\xd9")
            break
        if marker == 0x01 or (0xD0 <= marker <= 0xD8):
            out.extend(bytes((0xFF, marker)))
            continue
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
        if marker in (0xE1, 0xFE) or (0xE3 <= marker <= 0xEF):
            i += seg_len
            continue
        out.extend(bytes((0xFF, marker)))
        out.extend(jpeg_bytes[i : i + seg_len])
        i += seg_len

    return bytes(out)


def resolve_local_path(ref: str, base_dir: Path | None = None) -> Path | None:
    cleaned = ref.strip()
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


def _sips_query_props(src: Path) -> tuple[int, int, int, bool]:
    """Query pixelWidth, pixelHeight, orientation, and hasAlpha via macOS sips."""
    proc = subprocess.run(
        [
            "sips",
            "-g", "pixelWidth",
            "-g", "pixelHeight",
            "-g", "orientation",
            "-g", "hasAlpha",
            str(src),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    width = 0
    height = 0
    orientation = 1
    has_alpha = False
    if proc.returncode == 0:
        for line in proc.stdout.splitlines():
            m_w = re.search(r"pixelWidth:\s*(\d+)", line)
            m_h = re.search(r"pixelHeight:\s*(\d+)", line)
            m_o = re.search(r"orientation:\s*(\d+)", line)
            m_a = re.search(r"hasAlpha:\s*(\w+)", line)
            if m_w:
                width = int(m_w.group(1))
            if m_h:
                height = int(m_h.group(1))
            if m_o:
                orientation = int(m_o.group(1))
            if m_a:
                has_alpha = m_a.group(1).lower() in ("yes", "true", "1")
    return width, height, orientation, has_alpha


def embed_image(
    img_ref: str,
    base_dir: Path,
    max_dim: int = 640,
    quality: int = 84,
    preserve_alpha: bool = True,
) -> str:
    """
    Compress a local image into an offline data URI.
    - Transparent PNG/WebP cutouts keep PNG alpha transparency!
    - Opaque photos are EXIF-transposed, resized, converted to JPEG, and EXIF-stripped.
    """
    cleaned = img_ref.strip()
    if not cleaned:
        return ""
    if cleaned.startswith("data:image/"):
        return cleaned

    src = resolve_local_path(cleaned, base_dir)
    if src is None:
        raise FileNotFoundError(f"Image file not found: '{img_ref}'")

    ext = src.suffix.lower()

    # Preserve animated GIF bytes intact so the 3D WebGL engine decodes & plays all frames live!
    if ext == ".gif":
        raw_gif = src.read_bytes()
        b64 = base64.b64encode(raw_gif).decode("ascii")
        return f"data:image/gif;base64,{b64}"

    # Strategy 1: macOS sips (zero third-party Python dependencies)
    if shutil.which("sips"):
        try:
            with tempfile.TemporaryDirectory(prefix="xmas3dtree_") as tmpdir:
                w, h, orientation, has_alpha = _sips_query_props(src)
                keep_png = preserve_alpha and has_alpha and ext in (".png", ".webp", ".gif")
                dst = Path(tmpdir) / ("embedded.png" if keep_png else "embedded.jpg")

                cmd = ["sips"]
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

                if keep_png:
                    cmd += ["-s", "format", "png", str(src), "--out", str(dst)]
                else:
                    cmd += [
                        "-s", "format", "jpeg",
                        "-s", "formatOptions", str(quality),
                        str(src), "--out", str(dst),
                    ]

                res = subprocess.run(cmd, capture_output=True, text=True, check=False)
                if res.returncode == 0 and dst.is_file() and dst.stat().st_size > 0:
                    raw = dst.read_bytes()
                    if keep_png:
                        b64 = base64.b64encode(raw).decode("ascii")
                        return f"data:image/png;base64,{b64}"
                    clean_jpg = strip_jpeg_metadata(raw)
                    b64 = base64.b64encode(clean_jpg).decode("ascii")
                    return f"data:image/jpeg;base64,{b64}"
        except Exception:
            pass

    # Strategy 2: Optional PIL.Image fallback
    try:
        from PIL import Image, ImageOps  # type: ignore

        with Image.open(src) as img:
            img = ImageOps.exif_transpose(img)
            has_alpha = img.mode in ("RGBA", "LA") or (
                img.mode == "P" and "transparency" in img.info
            )
            resampling = getattr(Image, "Resampling", Image).LANCZOS
            if preserve_alpha and has_alpha:
                rgba = img.convert("RGBA")
                rgba.thumbnail((max_dim, max_dim), resampling)
                buf = io.BytesIO()
                rgba.save(buf, format="PNG", optimize=True)
                b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                return f"data:image/png;base64,{b64}"
            rgb = img.convert("RGB")
            rgb.thumbnail((max_dim, max_dim), resampling)
            buf = io.BytesIO()
            rgb.save(buf, format="JPEG", quality=quality, optimize=True)
            clean_jpg = strip_jpeg_metadata(buf.getvalue())
            b64 = base64.b64encode(clean_jpg).decode("ascii")
            return f"data:image/jpeg;base64,{b64}"
    except Exception:
        pass

    # Strategy 3: Raw base64 fallback
    raw = src.read_bytes()
    mime, _ = mimetypes.guess_type(str(src))
    if not mime or not mime.startswith("image/"):
        mime = "image/png" if ext == ".png" else "image/jpeg"
    if mime == "image/jpeg":
        raw = strip_jpeg_metadata(raw)
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:{mime};base64,{b64}"


def normalize_media_list(raw: Any) -> list[dict[str, str]]:
    if not isinstance(raw, list):
        return []
    out: list[dict[str, str]] = []
    for item in raw:
        if isinstance(item, str) and item.strip():
            out.append({"src": item.strip(), "caption": ""})
        elif isinstance(item, dict) and isinstance(item.get("src"), str) and item["src"].strip():
            out.append({
                "src": item["src"].strip(),
                "caption": str(item.get("caption") or "").strip(),
            })
    return out


def collect_images_from_dir(dir_path: Path, limit: int = 16) -> list[dict[str, str]]:
    if not dir_path.is_dir():
        raise FileNotFoundError(f"Image directory not found: {dir_path}")
    files = sorted(
        p for p in dir_path.iterdir()
        if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in IMAGE_EXTS
    )
    return [
        {"src": str(p.resolve()), "caption": p.stem[:24]}
        for p in files[:limit]
    ]


def load_spec_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Input tree spec not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("Tree spec root must be a JSON object.")
    return data


def default_monogram(recipient: str) -> str:
    cleaned = recipient.strip()
    return cleaned[0].upper() if cleaned else "✦"


def validate_spec(
    data: dict[str, Any],
    base_dir: Path | None = None,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    for field in ("title", "style", "recipient", "sender", "letter"):
        val = data.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            errors.append(f"Missing required field: '{field}'")

    style = data.get("style")
    if style and style not in VALID_STYLES:
        errors.append(f"Unknown style '{style}'. Must be one of: {', '.join(sorted(VALID_STYLES))}")

    shape = data.get("shape", "tree")
    if shape not in VALID_SHAPES:
        errors.append(f"Unknown shape '{shape}'. Must be one of: {', '.join(sorted(VALID_SHAPES))}")

    mascot = data.get("mascot", "chubby-star")
    if mascot not in VALID_MASCOTS:
        errors.append(f"Unknown mascot '{mascot}'. Must be one of: {', '.join(sorted(VALID_MASCOTS))}")

    sprite_style = data.get("spriteStyle", "cutout")
    if sprite_style not in VALID_SPRITE_STYLES:
        errors.append(
            f"Unknown spriteStyle '{sprite_style}'. Must be one of: {', '.join(sorted(VALID_SPRITE_STYLES))}"
        )

    sprite_count = data.get("spriteCount")
    if sprite_count is not None:
        if not isinstance(sprite_count, int) or isinstance(sprite_count, bool):
            errors.append("'spriteCount' must be an integer between 18 and 56.")
        elif not (18 <= sprite_count <= 56):
            warnings.append(f"'spriteCount' ({sprite_count}) is outside 18–56; it will be clamped at runtime.")

    sprite_scale = data.get("spriteScale")
    if sprite_scale is not None:
        if not isinstance(sprite_scale, (int, float)) or isinstance(sprite_scale, bool):
            errors.append("'spriteScale' must be a number between 0.65 and 1.45.")
        elif not (0.65 <= float(sprite_scale) <= 1.45):
            warnings.append(f"'spriteScale' ({sprite_scale}) is outside 0.65–1.45; it will be clamped at runtime.")

    bg_tol = data.get("bgTolerance")
    if bg_tol is not None:
        if not isinstance(bg_tol, int) or isinstance(bg_tol, bool):
            errors.append("'bgTolerance' must be an integer between 20 and 110.")
        elif not (20 <= bg_tol <= 110):
            warnings.append(f"'bgTolerance' ({bg_tol}) is outside 20–110; it will be clamped at runtime.")

    topper_photo = data.get("topperPhoto")
    if topper_photo is not None:
        if not isinstance(topper_photo, str):
            errors.append("'topperPhoto' must be a local image path or data:image/... URI.")
        elif topper_photo.strip() and not topper_photo.strip().startswith("data:image/"):
            if resolve_local_path(topper_photo, base_dir) is None:
                errors.append(f"Local image for 'topperPhoto' does not exist: '{topper_photo}'")

    for list_field in ("heroSprites", "memoryPhotos"):
        raw_list = data.get(list_field)
        if raw_list is not None:
            if not isinstance(raw_list, list):
                errors.append(f"'{list_field}' must be a list of file paths, data URIs, or {{src, caption}} objects.")
            else:
                for idx, item in enumerate(raw_list):
                    src = item if isinstance(item, str) else (item.get("src") if isinstance(item, dict) else None)
                    if not isinstance(src, str) or not src.strip():
                        errors.append(f"'{list_field}[{idx}]' must contain a non-empty image path or data URI.")
                    elif not src.strip().startswith("data:image/"):
                        if resolve_local_path(src, base_dir) is None:
                            errors.append(f"Local image for '{list_field}[{idx}]' does not exist: '{src}'")

    letter = data.get("letter")
    if isinstance(letter, dict):
        paragraphs = letter.get("paragraphs")
        if not isinstance(paragraphs, list) or len(paragraphs) == 0:
            errors.append("'letter.paragraphs' must be a non-empty list of strings.")
        else:
            for idx, p in enumerate(paragraphs):
                if not isinstance(p, str) or not p.strip():
                    errors.append(f"'letter.paragraphs[{idx}]' must be a non-empty string.")
    elif letter is not None:
        errors.append("'letter' must be a JSON object.")

    return errors, warnings


def apply_cli_overrides(data: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    cfg = copy.deepcopy(data)
    old_recipient = str(cfg.get("recipient", "")).strip()
    year = str(cfg.get("year") or "2026").strip()

    if getattr(args, "style", None):
        cfg["style"] = args.style
    if getattr(args, "shape", None):
        cfg["shape"] = args.shape
    if getattr(args, "mascot", None):
        cfg["mascot"] = args.mascot
    if getattr(args, "sprite_style", None):
        cfg["spriteStyle"] = args.sprite_style
    if getattr(args, "sprite_count", None) is not None:
        cfg["spriteCount"] = max(18, min(56, args.sprite_count))
    if getattr(args, "sprite_scale", None) is not None:
        cfg["spriteScale"] = max(0.65, min(1.45, args.sprite_scale))
    if getattr(args, "bg_tolerance", None) is not None:
        cfg["bgTolerance"] = max(20, min(110, args.bg_tolerance))
    if getattr(args, "no_sticker_glow", False):
        cfg["stickerGlow"] = False
    if getattr(args, "topper_photo", None):
        tp = args.topper_photo.strip()
        p = Path(tp).expanduser()
        cfg["topperPhoto"] = str(p.resolve()) if p.is_file() else tp
    cli_captions = [c.strip() for c in (getattr(args, "caption", None) or []) if c and c.strip()]
    if cli_captions:
        cfg["captions"] = cli_captions[:8]
        cfg["caption"] = cli_captions[0]

    # Hero sprite CLI flags
    cli_sprites: list[dict[str, str]] = []
    if getattr(args, "sprites_dir", None):
        cli_sprites.extend(collect_images_from_dir(Path(args.sprites_dir).expanduser(), limit=16))
    for sp in getattr(args, "sprite", None) or []:
        cleaned = sp.strip()
        if cleaned:
            p = Path(cleaned).expanduser()
            resolved = str(p.resolve()) if p.is_file() else cleaned
            cap = p.stem[:24] if not cleaned.startswith("data:image/") else ""
            cli_sprites.append({"src": resolved, "caption": cap})
    if cli_sprites:
        cfg["heroSprites"] = cli_sprites

    if getattr(args, "photos_dir", None):
        cfg["memoryPhotos"] = collect_images_from_dir(Path(args.photos_dir).expanduser(), limit=16)

    if getattr(args, "to", None):
        new_recipient = args.to.strip()
        cfg["recipient"] = new_recipient
        if old_recipient and new_recipient != old_recipient:
            if isinstance(cfg.get("title"), str) and old_recipient in cfg["title"]:
                cfg["title"] = cfg["title"].replace(old_recipient, new_recipient)
            letter = cfg.get("letter")
            if isinstance(letter, dict) and isinstance(letter.get("title"), str):
                if old_recipient in letter["title"]:
                    letter["title"] = letter["title"].replace(old_recipient, new_recipient)

    if getattr(args, "from_sender", None):
        cfg["sender"] = args.from_sender.strip()
    if getattr(args, "monogram", None):
        cfg["monogram"] = args.monogram.strip()
    if getattr(args, "gift_mode", False):
        cfg["giftMode"] = True
    else:
        cfg["giftMode"] = bool(cfg.get("giftMode", False))

    # Defaults & normalization
    recipient = str(cfg["recipient"]).strip()
    sender = str(cfg["sender"]).strip()
    cfg["year"] = year
    cfg["recipient"] = recipient
    cfg["sender"] = sender
    cfg["monogram"] = str(cfg.get("monogram") or default_monogram(recipient)).strip()[:4]
    cfg["shape"] = str(cfg.get("shape") or "tree")
    cfg["mascot"] = str(cfg.get("mascot") or "chubby-star")
    cfg["spriteStyle"] = str(cfg.get("spriteStyle") or "cutout")
    cfg["spriteCount"] = max(18, min(56, int(cfg.get("spriteCount") or 42)))
    cfg["spriteScale"] = round(max(0.65, min(1.45, float(cfg.get("spriteScale") or 1.0))), 2)
    cfg["bgTolerance"] = max(20, min(110, int(cfg.get("bgTolerance") or 52)))
    cfg["stickerGlow"] = bool(cfg.get("stickerGlow", True))
    cfg["topperPhoto"] = str(cfg.get("topperPhoto") or "").strip()
    cfg["customAccent"] = str(cfg.get("customAccent") or "").strip()
    raw_caps = cfg.get("captions")
    if isinstance(raw_caps, list):
        clean_caps = [str(s).strip() for s in raw_caps if str(s).strip()][:8]
    else:
        clean_caps = []
    primary_cap = str(cfg.get("caption") or (clean_caps[0] if clean_caps else f"愿这一树星光与偏爱，只为{recipient}亮起")).strip()
    cfg["captions"] = clean_caps if clean_caps else [primary_cap]
    cfg["caption"] = cfg["captions"][0]
    cfg["subtitle"] = str(
        cfg.get("subtitle") or "拖拽 360° 旋转 · 滚轮缩放 · 双击画面放星光烟花 · 拖入图片即可一键换装"
    ).strip()
    cfg["bloomEnabled"] = bool(cfg.get("bloomEnabled", True))
    cfg["autoRotate"] = bool(cfg.get("autoRotate", True))
    cfg["heroSprites"] = normalize_media_list(cfg.get("heroSprites"))[:16]
    cfg["memoryPhotos"] = normalize_media_list(cfg.get("memoryPhotos"))[:16]

    letter = cfg["letter"]
    if isinstance(letter, dict):
        letter["title"] = str(letter.get("title") or f"亲爱的{recipient}：").strip()
        letter["date"] = str(letter.get("date") or f"{year} 年冬 · 平安夜").strip()
        letter["closing"] = str(letter.get("closing") or "愿新的一年，岁岁有星光，事事皆欢喜。").strip()
        letter["signOff"] = str(letter.get("signOff") or "来自").strip()
        if isinstance(letter.get("paragraphs"), list):
            letter["paragraphs"] = [str(p).strip() for p in letter["paragraphs"] if str(p).strip()]

    return cfg


def cmd_list_styles(_args: argparse.Namespace) -> int:
    catalog = {
        "styles": STYLE_CATALOG,
        "shapes": SHAPE_CATALOG,
        "mascots": MASCOT_CATALOG,
        "spriteStyles": SPRITE_STYLE_CATALOG,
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
        "shape": data.get("shape", "tree"),
        "mascot": data.get("mascot", "chubby-star"),
        "spriteStyle": data.get("spriteStyle", "cutout"),
        "heroSpritesCount": len(normalize_media_list(data.get("heroSprites"))),
        "memoryPhotosCount": len(normalize_media_list(data.get("memoryPhotos"))),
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
        cfg = apply_cli_overrides(raw_data, args)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    errors, warnings = validate_spec(cfg, base_dir=input_path.parent)
    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    # Embed all heroSprites (preserving PNG transparency!) & memoryPhotos
    embedded_notes: list[str] = []
    for field, max_dim, preserve_alpha in (("heroSprites", 560, True), ("memoryPhotos", 720, False)):
        items = cfg.get(field, [])
        embedded_items: list[dict[str, str]] = []
        total_kb = 0.0
        for item in items:
            try:
                uri = embed_image(
                    item["src"],
                    base_dir=input_path.parent,
                    max_dim=max_dim,
                    quality=84,
                    preserve_alpha=preserve_alpha,
                )
                total_kb += (len(uri) * 3 / 4) / 1024.0
                embedded_items.append({"src": uri, "caption": item.get("caption", "")})
            except Exception as exc:
                print(f"ERROR: Failed to embed '{field}' image '{item['src']}': {exc}", file=sys.stderr)
                return 1
        cfg[field] = embedded_items
        if embedded_items:
            embedded_notes.append(f"{field}={len(embedded_items)} ({total_kb:.1f}KB)")

    if cfg.get("topperPhoto"):
        try:
            tp_uri = embed_image(
                cfg["topperPhoto"],
                base_dir=input_path.parent,
                max_dim=640,
                quality=84,
                preserve_alpha=True,
            )
            cfg["topperPhoto"] = tp_uri
            tp_kb = (len(tp_uri) * 3 / 4) / 1024.0
            embedded_notes.append(f"topperPhoto={tp_kb:.1f}KB")
        except Exception as exc:
            print(f"ERROR: Failed to embed 'topperPhoto': {exc}", file=sys.stderr)
            return 1

    if not TEMPLATE_PATH.exists():
        print(f"ERROR: Template not found at {TEMPLATE_PATH}", file=sys.stderr)
        return 1
    if not THREE_VENDOR_PATH.exists():
        print(f"ERROR: Vendored Three.js bundle not found at {THREE_VENDOR_PATH}", file=sys.stderr)
        return 1

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    vendor_three = escape_vendor_script(THREE_VENDOR_PATH.read_text(encoding="utf-8"))

    letter = cfg["letter"]
    paragraphs_html = "\n        ".join(
        f"<p>{html.escape(p)}</p>" for p in letter["paragraphs"]
    )

    replacements = {
        "{{PAGE_TITLE}}": html.escape(cfg["title"]),
        "{{THEME_ID}}": html.escape(cfg["style"]),
        "{{SHAPE_ID}}": html.escape(cfg["shape"]),
        "{{SPRITE_STYLE}}": html.escape(cfg["spriteStyle"]),
        "{{GIFT_MODE}}": "true" if cfg["giftMode"] else "false",
        "{{CAPTION}}": html.escape(cfg["caption"]),
        "{{SUBTITLE}}": html.escape(cfg["subtitle"]),
        "{{RECIPIENT}}": html.escape(cfg["recipient"]),
        "{{SENDER}}": html.escape(cfg["sender"]),
        "{{MONOGRAM}}": html.escape(cfg["monogram"]),
        "{{YEAR}}": html.escape(cfg["year"]),
        "{{LETTER_TITLE}}": html.escape(letter["title"]),
        "{{LETTER_DATE}}": html.escape(letter["date"]),
        "{{LETTER_CLOSING}}": html.escape(letter["closing"]),
        "{{LETTER_SIGNOFF}}": html.escape(letter["signOff"]),
        "{{LETTER_PARAGRAPHS_HTML}}": paragraphs_html,
        "{{TREE_CONFIG_JSON}}": escape_inline_script(json.dumps(cfg, ensure_ascii=False)),
        "{{THREE_VENDOR_JS}}": vendor_three,
    }

    final_html = template
    for token, value in replacements.items():
        final_html = final_html.replace(token, value)

    if "{{" in final_html and "}}" in final_html:
        leftover = sorted(set(re.findall(r"\{\{[A-Z0-9_]+\}\}", final_html)))
        if leftover:
            print(f"ERROR: Unresolved template placeholders: {', '.join(leftover)}", file=sys.stderr)
            return 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(final_html, encoding="utf-8")

    size_kb = output_path.stat().st_size / 1024.0
    extra = (", " + ", ".join(embedded_notes)) if embedded_notes else ""
    print(
        f"Success! Built standalone Three.js 3D Christmas Tree HTML ({size_kb:.1f} KB, "
        f"style={cfg['style']}, shape={cfg['shape']}, mascot={cfg['mascot']}, "
        f"spriteStyle={cfg['spriteStyle']}, giftMode={cfg['giftMode']}, "
        f"to={cfg['recipient']}, from={cfg['sender']}{extra})\n"
        f"Output: {output_path}"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="build_tree.py",
        description="Build a 100% offline interactive Three.js 3D Christmas Tree HTML gift with replaceable images.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_list = subparsers.add_parser(
        "list-styles", help="List available 3D color themes, morph shapes, mascots, and sprite cutout styles."
    )
    p_list.set_defaults(func=cmd_list_styles)

    p_val = subparsers.add_parser("validate", help="Validate a 3D tree JSON specification.")
    p_val.add_argument("--input", required=True, help="Path to input JSON spec.")
    p_val.add_argument("--output", help="Optional path to write JSON validation report.")
    p_val.set_defaults(func=cmd_validate)

    p_build = subparsers.add_parser(
        "build", help="Compile a JSON spec into a 100% offline standalone Three.js .html gift."
    )
    p_build.add_argument("--input", required=True, help="Path to input JSON spec.")
    p_build.add_argument("--output", required=True, help="Path to output standalone .html file.")
    p_build.add_argument("--style", choices=sorted(VALID_STYLES), help="Override 3D color theme.")
    p_build.add_argument("--shape", choices=sorted(VALID_SHAPES), help="Override initial 3D morph formation.")
    p_build.add_argument("--mascot", choices=sorted(VALID_MASCOTS), help="Override default built-in mascot.")
    p_build.add_argument(
        "--sprite-style",
        dest="sprite_style",
        choices=sorted(VALID_SPRITE_STYLES),
        help="Cutout / framing mode (cutout, remove-bg, badge, or polaroid).",
    )
    p_build.add_argument(
        "--sprite",
        action="append",
        help="Local image path (or data URI) to spiral around the 3D tree (repeatable for multi-image cycling).",
    )
    p_build.add_argument(
        "--sprites-dir",
        dest="sprites_dir",
        help="Directory of local images to embed as spiraling hero sprites (up to 16).",
    )
    p_build.add_argument(
        "--photos-dir",
        dest="photos_dir",
        help="Directory of local photos to embed into the interspersed glowing memory frames (up to 16).",
    )
    p_build.add_argument("--sprite-count", dest="sprite_count", type=int, help="Number of spiraling hero sprites (18–56).")
    p_build.add_argument("--sprite-scale", dest="sprite_scale", type=float, help="Sprite size scale multiplier (0.65–1.45).")
    p_build.add_argument("--bg-tolerance", dest="bg_tolerance", type=int, help="White-background removal tolerance (20–110, default 52).")
    p_build.add_argument("--no-sticker-glow", dest="no_sticker_glow", action="store_true", help="Disable luminous sticker outline glow.")
    p_build.add_argument("--topper-photo", dest="topper_photo", help="Local image path (or data URI) for the C-position crown medallion / 3D heart center.")
    p_build.add_argument("--caption", action="append", help="Override top floating copywriting banner (repeatable for multi-quote cycling).")
    p_build.add_argument("--to", help="Override recipient name.")
    p_build.add_argument("--from", dest="from_sender", help="Override sender name.")
    p_build.add_argument("--monogram", help="Override letter seal monogram (1–4 chars).")
    p_build.add_argument(
        "--gift-mode",
        dest="gift_mode",
        action="store_true",
        help="Hide the top-bar image studio button for clean recipient gifting (reopenable via ?edit=1).",
    )
    p_build.set_defaults(func=cmd_build)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
