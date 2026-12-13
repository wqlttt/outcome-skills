#!/usr/bin/env python3
"""
kids-flipbook-maker CLI
Compiles a structured zero-image-gen children's picture book JSON spec into
a single, 100% offline-ready, double-click deliverable HTML flipbook.

Zero third-party Python dependencies (Python 3.9+ stdlib only).
Works cleanly via `uv run scripts/build_book.py ...` or `python3 scripts/build_book.py ...`.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any

SKILL_ROOT = Path(__file__).resolve().parent.parent
RESOURCES_DIR = SKILL_ROOT / "resources"
STYLES_DIR = RESOURCES_DIR / "styles"
VENDOR_DIR = RESOURCES_DIR / "vendor"
TEMPLATE_PATH = RESOURCES_DIR / "shell-template.html"

STYLE_CATALOG: dict[str, dict[str, Any]] = {
    "papercut": {
        "name": "剪纸科普风 (Papercut Science)",
        "age_range": "6–10 岁",
        "best_for": "自然科普、人体生物、地下/海洋/太空剖面、生活探索、奇幻冒险",
        "default_engine": "curl",
        "default_pinyin": True,
        "needs_rough": False,
        "css_file": "theme-papercut.css",
        "reference": "references/style-papercut.md",
    },
    "sketch": {
        "name": "手绘手账风 (Rough.js Sketch Journal)",
        "age_range": "8–12 岁",
        "best_for": "校园幽默、侦探解谜、密室推理、日记手账、科学小实验",
        "default_engine": "curl",
        "default_pinyin": False,
        "needs_rough": True,
        "css_file": "theme-sketch.css",
        "reference": "references/style-sketch.md",
    },
    "atlas": {
        "name": "复古博物风 (Vintage Engraving Atlas)",
        "age_range": "7–12 岁",
        "best_for": "天文星空、历史地理、古诗词、动植物百科图鉴、神话传说",
        "default_engine": "curl",
        "default_pinyin": False,
        "needs_rough": False,
        "css_file": "theme-atlas.css",
        "reference": "references/style-atlas.md",
    },
}

VALID_ENGINES = {"curl", "hard3d"}


def escape_inline_script(js_text: str) -> str:
    """Prevent accidental </script> closure inside an inline HTML <script> block."""
    return js_text.replace("</script>", "<\\/script>").replace("</SCRIPT>", "<\\/SCRIPT>")


def load_book_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Input book spec not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("Book spec root must be a JSON object.")
    return data


def validate_book(data: dict[str, Any]) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) after static QA checks on a book spec."""
    errors: list[str] = []
    warnings: list[str] = []

    for field in ("title", "style", "pages"):
        if field not in data or not data[field]:
            errors.append(f"Missing required field: '{field}'")

    style = data.get("style")
    if style and style not in STYLE_CATALOG:
        errors.append(f"Unknown style '{style}'. Must be one of: {', '.join(STYLE_CATALOG.keys())}")

    engine = data.get("engine")
    if engine and engine not in VALID_ENGINES:
        errors.append(f"Unknown engine '{engine}'. Must be one of: {', '.join(sorted(VALID_ENGINES))}")

    pages = data.get("pages")
    if isinstance(pages, list):
        count = len(pages)
        if count < 4:
            errors.append(f"Book must have at least 4 pages (cover + 1 spread + back cover); got {count}.")
        if count % 2 != 0:
            errors.append(f"Book page count must be even for double-page spreads; got {count}.")

        if count >= 2:
            if pages[0].get("density", "hard") != "hard":
                warnings.append("Page 0 (Front Cover) should set density='hard'.")
            if pages[-1].get("density", "hard") != "hard":
                warnings.append(f"Page {count - 1} (Back Cover) should set density='hard'.")

        for idx, page in enumerate(pages):
            if not isinstance(page, dict):
                errors.append(f"Page {idx} must be a JSON object.")
                continue
            page_html = page.get("html", "")
            if not isinstance(page_html, str) or not page_html.strip():
                errors.append(f"Page {idx} has empty 'html'.")
                continue

            # Check SVG open/close tag balance
            svg_opens = len(re.findall(r"<svg\b", page_html, flags=re.IGNORECASE))
            svg_closes = len(re.findall(r"</svg>", page_html, flags=re.IGNORECASE))
            if svg_opens != svg_closes:
                errors.append(f"Page {idx} has mismatched SVG tags ({svg_opens} <svg> vs {svg_closes} </svg>).")

            # Check interactive buttons include data-interactive guard against accidental flips
            for match in re.finditer(r"<button\b[^>]*>", page_html, flags=re.IGNORECASE):
                tag = match.group(0)
                if "data-interactive" not in tag:
                    warnings.append(
                        f"Page {idx} has a <button> without 'data-interactive'; add data-interactive so clicks never trigger accidental page flips."
                    )

            # Check for inline onclick handlers (discouraged; use mountScript addEventListener)
            if re.search(r"\bonclick\s*=", page_html, flags=re.IGNORECASE):
                warnings.append(f"Page {idx} uses inline 'onclick='; prefer mountScript addEventListener().")

            # Check multi-character <ruby> annotations that align unevenly in Chromium
            if re.search(r"<ruby>[^<]{2,}<rt>", page_html):
                warnings.append(
                    f"Page {idx} groups multiple CJK characters inside one <ruby> tag; wrap each character individually (<ruby>字<rt>zì</rt></ruby>) for crisp alignment."
                )
    elif pages is not None:
        errors.append("'pages' must be a list of page objects.")

    return errors, warnings


def build_engine_switcher_html(initial_engine: str, allow_switch: bool) -> str:
    if not allow_switch:
        return ""
    curl_active = " is-active" if initial_engine == "curl" else ""
    hard_active = " is-active" if initial_engine == "hard3d" else ""
    curl_pressed = "true" if initial_engine == "curl" else "false"
    hard_pressed = "true" if initial_engine == "hard3d" else "false"
    return (
        '<div class="engine-segmented" role="group" aria-label="翻页手感切换">'
        f'<button type="button" class="seg-btn{curl_active}" data-engine="curl" aria-pressed="{curl_pressed}">拟真卷页</button>'
        f'<button type="button" class="seg-btn{hard_active}" data-engine="hard3d" aria-pressed="{hard_pressed}">立体硬翻</button>'
        "</div>"
    )


def cmd_list_styles(_args: argparse.Namespace) -> int:
    print(json.dumps(STYLE_CATALOG, ensure_ascii=False, indent=2))
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    input_path = Path(args.input).resolve()
    try:
        data = load_book_json(input_path)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    errors, warnings = validate_book(data)
    report = {
        "file": str(input_path),
        "title": data.get("title", ""),
        "style": data.get("style", ""),
        "page_count": len(data.get("pages", [])) if isinstance(data.get("pages"), list) else 0,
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
        data = load_book_json(input_path)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    errors, warnings = validate_book(data)
    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    style_id = data["style"]
    style_meta = STYLE_CATALOG[style_id]

    engine = args.engine or data.get("engine") or style_meta["default_engine"]
    if engine not in VALID_ENGINES:
        print(f"ERROR: Invalid engine '{engine}'. Choose 'curl' or 'hard3d'.", file=sys.stderr)
        return 1

    allow_switch = (
        not args.lock_engine
        if args.lock_engine
        else bool(data.get("allowEngineSwitch", True))
    )

    supports_pinyin = bool(data.get("supportsPinyin", style_meta["default_pinyin"]))
    needs_rough = bool(data.get("needsRough", style_meta["needs_rough"]))
    needs_pageflip = (engine == "curl") or allow_switch

    # Load template, CSS, and selective offline vendor scripts
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    core_css = (STYLES_DIR / "core.css").read_text(encoding="utf-8")
    theme_css = (STYLES_DIR / style_meta["css_file"]).read_text(encoding="utf-8")
    custom_css = str(data.get("customCss", ""))
    custom_svg_defs = str(data.get("customSvgDefs", ""))

    vendor_pageflip = ""
    if needs_pageflip:
        pf_js = (VENDOR_DIR / "page-flip.browser.js").read_text(encoding="utf-8")
        vendor_pageflip = f"<script>\n{escape_inline_script(pf_js)}\n</script>"

    vendor_rough = ""
    if needs_rough:
        rough_js = (VENDOR_DIR / "rough.js").read_text(encoding="utf-8")
        vendor_rough = f"<script>\n{escape_inline_script(rough_js)}\n</script>"

    mount_script = ""
    if args.mount_script:
        mount_script = Path(args.mount_script).resolve().read_text(encoding="utf-8")
    elif data.get("mountScript"):
        mount_script = str(data["mountScript"])

    book_payload = {
        "title": data["title"],
        "style": style_id,
        "ageRange": data.get("ageRange", style_meta["age_range"]),
        "pages": data["pages"],
    }

    age_badge = data.get("ageBadge") or f"{data.get('ageRange', style_meta['age_range'])} · {style_meta['name'].split(' ')[0]}"
    hint = data.get("hint") or "拖拽书角、点击左右箭头或按键盘 ← → 翻页 · 试试点开页内纸面机关"

    replacements = {
        "{{BOOK_TITLE}}": html.escape(str(data["title"])),
        "{{BOOK_AGE_BADGE}}": html.escape(str(age_badge)),
        "{{BOOK_HINT}}": html.escape(str(hint)),
        "{{THEME_ID}}": html.escape(style_id),
        "{{PAGE_COUNT}}": str(len(data["pages"])),
        "{{PINYIN_DEFAULT}}": "on" if supports_pinyin else "off",
        "{{PINYIN_PRESSED}}": "true" if supports_pinyin else "false",
        "{{PINYIN_HIDDEN_ATTR}}": "" if supports_pinyin else "hidden",
        "{{ENGINE_SWITCHER_HTML}}": build_engine_switcher_html(engine, allow_switch),
        "{{CORE_CSS}}": core_css,
        "{{THEME_CSS}}": theme_css,
        "{{CUSTOM_CSS}}": custom_css,
        "{{CUSTOM_SVG_DEFS}}": custom_svg_defs,
        "{{VENDOR_PAGEFLIP_SCRIPT}}": vendor_pageflip,
        "{{VENDOR_ROUGH_SCRIPT}}": vendor_rough,
        "{{BOOK_DATA_JSON}}": escape_inline_script(json.dumps(book_payload, ensure_ascii=False)),
        "{{INITIAL_ENGINE_JSON}}": json.dumps(engine),
        "{{MOUNT_SCRIPT}}": escape_inline_script(mount_script),
    }

    final_html = template
    for token, value in replacements.items():
        final_html = final_html.replace(token, value)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(final_html, encoding="utf-8")

    size_kb = output_path.stat().st_size / 1024.0
    print(
        f"Success! Built standalone flipbook HTML ({size_kb:.1f} KB, style={style_id}, engine={engine}, pages={len(data['pages'])})\n"
        f"Output: {output_path}"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="build_book.py",
        description="Build a zero-image-gen, 100% offline interactive HTML children's flipbook (ages 6-12).",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_list = subparsers.add_parser("list-styles", help="List available picture book styles and auto-selection rules.")
    p_list.set_defaults(func=cmd_list_styles)

    p_val = subparsers.add_parser("validate", help="Run static quality checks on a book.json spec.")
    p_val.add_argument("--input", required=True, help="Path to input book.json file.")
    p_val.add_argument("--output", help="Optional path to save JSON validation report.")
    p_val.set_defaults(func=cmd_validate)

    p_build = subparsers.add_parser("build", help="Compile book.json into a single offline-ready deliverable .html file.")
    p_build.add_argument("--input", required=True, help="Path to input book.json file.")
    p_build.add_argument("--output", required=True, help="Path to output standalone .html file.")
    p_build.add_argument("--engine", choices=sorted(VALID_ENGINES), help="Override default flip engine (curl or hard3d).")
    p_build.add_argument("--lock-engine", action="store_true", help="Hide the curl/hard3d toggle bar for an ultra-minimal reader UI.")
    p_build.add_argument("--mount-script", help="Optional external JS file containing interactive page mount logic.")
    p_build.set_defaults(func=cmd_build)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
