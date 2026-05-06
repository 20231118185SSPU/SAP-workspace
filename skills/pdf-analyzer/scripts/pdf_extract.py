#!/usr/bin/env python3
"""PDF text and structure extraction tool for SAP.V5 pdf-analyzer skill.

Usage:
    python pdf_extract.py <command> <filepath> [options]

Commands:
    text      Extract text content (default)
    pages     List page info (count, sizes)
    meta      Extract metadata (title, author, etc.)
    outline   Extract table of contents / bookmarks
    tables    Extract tables from PDF
    images    List embedded images info

Options:
    --pages P1,P2...   Limit to specific pages (1-indexed, e.g. "1,3,5-7")
    --max-chars N      Limit total output characters (default: 50000)
    --encoding ENC     Output encoding (default: utf-8)
    --layout           Use layout-preserving extraction (slower, better for columns)
    --ocr              Use OCR for scanned PDFs (requires Tesseract)
"""

import sys
import os
import argparse
import json
from pathlib import Path

try:
    import pdfplumber
except ImportError:
    print("ERROR: pdfplumber not installed. Run: pip install pdfplumber", file=sys.stderr)
    sys.exit(1)

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None

try:
    import pytesseract
    from PIL import Image
    HAS_OCR = True
except ImportError:
    HAS_OCR = False

try:
    import io
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


def parse_pages(page_str):
    """Parse page specification like '1,3,5-7' into list of 0-indexed page numbers."""
    if not page_str:
        return None
    pages = []
    for part in page_str.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-", 1)
            pages.extend(range(int(start) - 1, int(end)))
        else:
            pages.append(int(part) - 1)
    return pages


def extract_text(filepath, page_filter=None, max_chars=50000, layout=False, ocr=False):
    """Extract text from PDF using pdfplumber."""
    result = {"file": filepath, "pages": [], "total_pages": 0, "truncated": False}

    try:
        pdf = pdfplumber.open(filepath)
    except Exception as e:
        return {"error": f"Failed to open PDF: {e}"}

    result["total_pages"] = len(pdf.pages)
    total_chars = 0

    for i, page in enumerate(pdf.pages):
        if page_filter is not None and i not in page_filter:
            continue

        page_info = {"page": i + 1, "text": ""}

        if ocr and HAS_OCR:
            # OCR mode: render page to image then OCR
            try:
                if fitz:
                    doc = fitz.open(filepath)
                    pix = doc[i].get_pixmap(dpi=300)
                    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                    text = pytesseract.image_to_string(img, lang="chi_sim+eng")
                elif HAS_PIL:
                    # Fallback: convert via pdfplumber page image
                    img = page.to_image(resolution=300)
                    text = pytesseract.image_to_string(img.original, lang="chi_sim+eng")
                else:
                    text = "[OCR requested but no image library available]"
                page_info["text"] = text
                page_info["method"] = "ocr"
            except Exception as e:
                page_info["text"] = f"[OCR failed: {e}]"
                page_info["method"] = "ocr_error"
        elif layout:
            page_info["text"] = page.extract_text(layout=True) or ""
            page_info["method"] = "layout"
        else:
            page_info["text"] = page.extract_text() or ""
            page_info["method"] = "standard"

        page_text = page_info["text"]
        page_info["char_count"] = len(page_text)

        # Check total char limit
        if total_chars + len(page_text) > max_chars:
            remaining = max_chars - total_chars
            if remaining > 0:
                page_info["text"] = page_text[:remaining] + "\n\n... [TRUNCATED]"
            else:
                page_info["text"] = "... [SKIPPED - char limit reached]"
            result["truncated"] = True

        total_chars += len(page_text)
        result["pages"].append(page_info)

        if result["truncated"] and total_chars >= max_chars:
            # Still add remaining pages as skipped
            remaining_pages = [j + 1 for j in range(i + 1, len(pdf.pages))
                             if page_filter is None or j in page_filter]
            if remaining_pages:
                result["skipped_pages"] = remaining_pages
            break

    pdf.close()
    return result


def extract_metadata(filepath):
    """Extract PDF metadata."""
    result = {"file": filepath}

    # Try PyMuPDF first (more detailed)
    if fitz:
        try:
            doc = fitz.open(filepath)
            meta = doc.metadata
            result["metadata"] = {
                "title": meta.get("title", ""),
                "author": meta.get("author", ""),
                "subject": meta.get("subject", ""),
                "keywords": meta.get("keywords", ""),
                "creator": meta.get("creator", ""),
                "producer": meta.get("producer", ""),
                "creation_date": meta.get("creationDate", ""),
                "modification_date": meta.get("modDate", ""),
                "format": meta.get("format", "PDF"),
                "encryption": meta.get("encryption", "None"),
                "page_count": doc.page_count,
                "file_size": os.path.getsize(filepath),
            }
            # Check for encryption
            result["is_encrypted"] = doc.is_encrypted
            doc.close()
        except Exception as e:
            result["error"] = str(e)
    else:
        # Fallback to pdfplumber
        try:
            pdf = pdfplumber.open(filepath)
            result["metadata"] = {
                "page_count": len(pdf.pages),
                "file_size": os.path.getsize(filepath),
            }
            pdf.close()
        except Exception as e:
            result["error"] = str(e)

    return result


def extract_outline(filepath):
    """Extract PDF table of contents / bookmarks."""
    if not fitz:
        return {"error": "PyMuPDF (fitz) required for outline extraction. Install: pip install PyMuPDF"}

    result = {"file": filepath, "outline": []}
    try:
        doc = fitz.open(filepath)
        toc = doc.get_toc()
        for level, title, page in toc:
            result["outline"].append({
                "level": level,
                "title": title,
                "page": page,
            })
        if not toc:
            result["outline"] = None
            result["note"] = "No bookmarks/outline found in this PDF"
        doc.close()
    except Exception as e:
        result["error"] = str(e)

    return result


def extract_tables(filepath, page_filter=None):
    """Extract tables from PDF."""
    result = {"file": filepath, "tables": []}

    try:
        pdf = pdfplumber.open(filepath)
    except Exception as e:
        return {"error": f"Failed to open PDF: {e}"}

    table_count = 0
    for i, page in enumerate(pdf.pages):
        if page_filter is not None and i not in page_filter:
            continue

        tables = page.extract_tables()
        for j, table in enumerate(tables):
            table_count += 1
            # Convert to list of dicts if header row exists
            if table and len(table) > 1:
                headers = [str(h).strip() if h else f"col_{k}" for k, h in enumerate(table[0])]
                rows = []
                for row in table[1:]:
                    if any(cell for cell in row):  # skip empty rows
                        rows.append({headers[k]: str(cell).strip() if cell else "" for k, cell in enumerate(row)})
                result["tables"].append({
                    "page": i + 1,
                    "table_index": j + 1,
                    "rows": len(table),
                    "cols": len(table[0]) if table else 0,
                    "headers": headers,
                    "data": rows,
                })

    pdf.close()
    result["total_tables"] = table_count
    return result


def list_images(filepath):
    """List embedded images in PDF."""
    if not fitz:
        return {"error": "PyMuPDF (fitz) required for image listing. Install: pip install PyMuPDF"}

    result = {"file": filepath, "images": []}
    try:
        doc = fitz.open(filepath)
        for i, page in enumerate(doc):
            image_list = page.get_images(full=True)
            for img_index, img in enumerate(image_list):
                xref = img[0]
                try:
                    base_image = doc.extract_image(xref)
                    result["images"].append({
                        "page": i + 1,
                        "index": img_index + 1,
                        "xref": xref,
                        "format": base_image.get("ext", "unknown"),
                        "width": base_image.get("width", 0),
                        "height": base_image.get("height", 0),
                        "size_bytes": base_image.get("size", 0),
                    })
                except Exception:
                    result["images"].append({
                        "page": i + 1,
                        "index": img_index + 1,
                        "xref": xref,
                        "format": "extraction_failed",
                    })

        result["total_images"] = len(result["images"])
        doc.close()
    except Exception as e:
        result["error"] = str(e)

    return result


def main():
    parser = argparse.ArgumentParser(description="PDF extraction tool")
    parser.add_argument("command", choices=["text", "pages", "meta", "outline", "tables", "images"],
                       help="Extraction command")
    parser.add_argument("filepath", help="Path to PDF file")
    parser.add_argument("--pages", default=None, help="Page range (e.g. '1,3,5-7')")
    parser.add_argument("--max-chars", type=int, default=50000, help="Max output characters")
    parser.add_argument("--layout", action="store_true", help="Layout-preserving extraction")
    parser.add_argument("--ocr", action="store_true", help="Use OCR for scanned PDFs")

    args = parser.parse_args()

    if not os.path.isfile(args.filepath):
        print(json.dumps({"error": f"File not found: {args.filepath}"}))
        sys.exit(1)

    page_filter = parse_pages(args.pages)

    if args.command == "text":
        result = extract_text(args.filepath, page_filter, args.max_chars, args.layout, args.ocr)
    elif args.command == "pages":
        # Quick page info
        try:
            pdf = pdfplumber.open(args.filepath)
            pages = []
            for i, p in enumerate(pdf.pages):
                if page_filter is not None and i not in page_filter:
                    continue
                pages.append({"page": i + 1, "width": p.width, "height": p.height})
            result = {"total_pages": len(pdf.pages), "filtered_pages": pages}
            pdf.close()
        except Exception as e:
            result = {"error": str(e)}
    elif args.command == "meta":
        result = extract_metadata(args.filepath)
    elif args.command == "outline":
        result = extract_outline(args.filepath)
    elif args.command == "tables":
        result = extract_tables(args.filepath, page_filter)
    elif args.command == "images":
        result = list_images(args.filepath)
    else:
        result = {"error": f"Unknown command: {args.command}"}

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
