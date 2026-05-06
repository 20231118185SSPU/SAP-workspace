#!/usr/bin/env python3
"""pptx_extract.py — Extract text, structure, tables, images, and notes from .pptx files."""

import argparse
import json
import math
import os
import sys
from pathlib import Path

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt, Emu
except ImportError:
    print("ERROR: python-pptx is required. Install with: pip install python-pptx", file=sys.stderr)
    sys.exit(1)


def parse_slide_ranges(s: str, total: int) -> list[int]:
    """Parse '1,3,5-7' into a sorted list of 1-indexed slide numbers."""
    result: set[int] = set()
    for part in s.split(","):
        part = part.strip()
        if "-" in part:
            lo, hi = part.split("-", 1)
            lo, hi = int(lo.strip()), int(hi.strip())
            result.update(range(max(1, lo), min(total, hi) + 1))
        else:
            n = int(part)
            if 1 <= n <= total:
                result.add(n)
    return sorted(result)


def cmd_info(filepath: str) -> None:
    prs = Presentation(filepath)
    w_emu = prs.slide_width
    h_emu = prs.slide_height

    def emu_to_inches(v: int) -> float:
        return round(v / 914400, 2)

    props = prs.core_properties
    info = {
        "file": os.path.basename(filepath),
        "file_size_bytes": os.path.getsize(filepath),
        "slide_width_inches": emu_to_inches(w_emu),
        "slide_height_inches": emu_to_inches(h_emu),
        "total_slides": len(prs.slides),
        "title": props.title or "",
        "author": props.author or "",
        "subject": props.subject or "",
        "keywords": props.keywords or "",
        "created": str(props.created) if props.created else "",
        "modified": str(props.modified) if props.modified else "",
        "last_modified_by": props.last_modified_by or "",
        "revision": props.revision,
    }
    print(json.dumps(info, indent=2, ensure_ascii=False, default=str))


def _shape_text(shape, indent: int = 0) -> list[str]:
    """Recursively extract text from a shape (handles GroupShapes)."""
    lines: list[str] = []
    prefix = "  " * indent
    if hasattr(shape, "text_frame"):
        tf = shape.text_frame
        for para in tf.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            level = para.level
            bullet_prefix = "  " * level + ("• " if level == 0 else "- ")
            lines.append(f"{prefix}{bullet_prefix}{text}")
    if shape.has_text_frame and hasattr(shape, "shapes"):
        # GroupShape
        for child in shape.shapes:
            lines.extend(_shape_text(child, indent + 1))
    return lines


def cmd_text(filepath: str, slides_str: str | None, notes: bool, max_chars: int) -> None:
    prs = Presentation(filepath)
    total = len(prs.slides)
    slide_nums = parse_slide_ranges(slides_str, total) if slides_str else list(range(1, total + 1))

    output: list[str] = []
    char_count = 0

    for num in slide_nums:
        slide = prs.slides[num - 1]
        lines: list[str] = []
        lines.append(f"━━━ Slide {num} ━━━")

        for shape in slide.shapes:
            shape_lines = _shape_text(shape)
            for line in shape_lines:
                if char_count + len(line) > max_chars:
                    print(f"\n{''.join(output)}\n\n[Output truncated at {max_chars} characters]", flush=True)
                    return
                lines.append(line)
                char_count += len(line)

        if notes:
            notes_slide = slide.notes_slide
            if notes_slide and notes_slide.notes_text_frame:
                note_text = notes_slide.notes_text_frame.text.strip()
                if note_text:
                    note_line = f"  📝 Speaker Notes: {note_text}"
                    if char_count + len(note_line) <= max_chars:
                        lines.append(note_line)
                        char_count += len(note_line)

        output.append("\n".join(lines))
        output.append("")

    print("\n".join(output), flush=True)


def cmd_notes(filepath: str) -> None:
    prs = Presentation(filepath)
    total = len(prs.slides)
    output: list[str] = []

    for num in range(1, total + 1):
        slide = prs.slides[num - 1]
        notes_slide = slide.notes_slide
        if notes_slide and notes_slide.notes_text_frame:
            text = notes_slide.notes_text_frame.text.strip()
            if text:
                output.append(f"━━━ Slide {num} ━━━")
                output.append(text)
                output.append("")

    if not output:
        print("No speaker notes found in this presentation.")
    else:
        print("\n".join(output), flush=True)


def cmd_structure(filepath: str, slides_str: str | None) -> None:
    prs = Presentation(filepath)
    total = len(prs.slides)
    slide_nums = parse_slide_ranges(slides_str, total) if slides_str else list(range(1, total + 1))

    for num in slide_nums:
        slide = prs.slides[num - 1]
        layout_name = slide.slide_layout.name if slide.slide_layout else "Unknown"

        shape_counts: dict[str, int] = {}
        for shape in slide.shapes:
            st = shape.shape_type
            name = str(st).replace("MSO_SHAPE_TYPE.", "").replace("PLACEHOLDER.", "")
            shape_counts[name] = shape_counts.get(name, 0) + 1

        has_notes = False
        try:
            ns = slide.notes_slide
            if ns and ns.notes_text_frame and ns.notes_text_frame.text.strip():
                has_notes = True
        except Exception:
            pass

        entry = {
            "slide": num,
            "layout": layout_name,
            "shapes": shape_counts,
            "total_shapes": sum(shape_counts.values()),
            "has_notes": has_notes,
        }
        print(json.dumps(entry, indent=2, ensure_ascii=False))


def cmd_images(filepath: str) -> None:
    prs = Presentation(filepath)
    total = len(prs.slides)
    results: list[dict] = []

    for num in range(1, total + 1):
        slide = prs.slides[num - 1]
        img_idx = 0
        for shape in slide.shapes:
            if shape.shape_type == 13:  # MSO_SHAPE_TYPE.PICTURE
                img_idx += 1
                try:
                    image = shape.image
                    results.append({
                        "slide": num,
                        "index": img_idx,
                        "content_type": image.content_type,
                        "width_px": int(round(shape.width / 914400 * 96)),
                        "height_px": int(round(shape.height / 914400 * 96)),
                        "size_bytes": len(image.blob),
                    })
                except Exception:
                    results.append({
                        "slide": num,
                        "index": img_idx,
                        "content_type": "unknown",
                        "width_px": 0,
                        "height_px": 0,
                        "size_bytes": 0,
                    })

    if not results:
        print("No embedded images found.")
    else:
        print(json.dumps(results, indent=2, ensure_ascii=False))


def cmd_tables(filepath: str, slides_str: str | None) -> None:
    prs = Presentation(filepath)
    total = len(prs.slides)
    slide_nums = parse_slide_ranges(slides_str, total) if slides_str else list(range(1, total + 1))

    tables_output: list[dict] = []

    for num in slide_nums:
        slide = prs.slides[num - 1]
        tbl_idx = 0
        for shape in slide.shapes:
            if shape.has_table:
                tbl_idx += 1
                table = shape.table
                rows_data: list[list[str]] = []
                for row in table.rows:
                    row_data: list[str] = []
                    for cell in row.cells:
                        row_data.append(cell.text.strip())
                    rows_data.append(row_data)

                tables_output.append({
                    "slide": num,
                    "table_index": tbl_idx,
                    "rows": len(rows_data),
                    "cols": len(rows_data[0]) if rows_data else 0,
                    "headers": rows_data[0] if rows_data else [],
                    "data": rows_data[1:] if len(rows_data) > 1 else [],
                })

    if not tables_output:
        print("No tables found in the specified slides.")
    else:
        print(json.dumps(tables_output, indent=2, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract content from .pptx files")
    sub = parser.add_subparsers(dest="command", required=True)

    # info
    p_info = sub.add_parser("info", help="Presentation metadata and overview")
    p_info.add_argument("filepath", help="Path to .pptx file")

    # text
    p_text = sub.add_parser("text", help="Extract text from slides")
    p_text.add_argument("filepath", help="Path to .pptx file")
    p_text.add_argument("--slides", default=None, help='Slide range, e.g. "1,3,5-7"')
    p_text.add_argument("--notes", action="store_true", help="Include speaker notes")
    p_text.add_argument("--max-chars", type=int, default=50000, help="Max output characters (default: 50000)")

    # notes
    p_notes = sub.add_parser("notes", help="Extract speaker notes")
    p_notes.add_argument("filepath", help="Path to .pptx file")

    # structure
    p_struct = sub.add_parser("structure", help="Slide structure analysis")
    p_struct.add_argument("filepath", help="Path to .pptx file")
    p_struct.add_argument("--slides", default=None, help='Slide range, e.g. "1-5"')

    # images
    p_imgs = sub.add_parser("images", help="List embedded images")
    p_imgs.add_argument("filepath", help="Path to .pptx file")

    # tables
    p_tbl = sub.add_parser("tables", help="Extract tables")
    p_tbl.add_argument("filepath", help="Path to .pptx file")
    p_tbl.add_argument("--slides", default=None, help='Slide range, e.g. "2,4"')

    args = parser.parse_args()

    filepath = os.path.abspath(args.filepath)
    if not os.path.isfile(filepath):
        print(f"ERROR: File not found: {filepath}", file=sys.stderr)
        sys.exit(1)

    cmd_map = {
        "info": lambda: cmd_info(filepath),
        "text": lambda: cmd_text(filepath, args.slides, args.notes, args.max_chars),
        "notes": lambda: cmd_notes(filepath),
        "structure": lambda: cmd_structure(filepath, args.slides),
        "images": lambda: cmd_images(filepath),
        "tables": lambda: cmd_tables(filepath, args.slides),
    }

    try:
        cmd_map[args.command]()
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
