#!/usr/bin/env python3
"""EPUB content extraction tool.

Usage:
    python epub_extract.py info <filepath>
    python epub_extract.py text <filepath> [--chapters "1,3,5-10"] [--max-chars 10000]
    python epub_extract.py toc <filepath>
    python epub_extract.py chapters <filepath>
    python epub_extract.py images <filepath>
"""

import argparse
import os
import sys
import html
import json
from pathlib import Path

try:
    import ebooklib
    from ebooklib import epub
except ImportError:
    print("ERROR: ebooklib not installed. Run: pip install ebooklib beautifulsoup4 lxml")
    sys.exit(1)

try:
    from bs4 import BeautifulSoup
except ImportError:
    print("ERROR: beautifulsoup4 not installed. Run: pip install ebooklib beautifulsoup4 lxml")
    sys.exit(1)


def _parse_chapter_range(spec: str, total: int) -> list[int]:
    """Parse a chapter range string like '1,3,5-10' into 0-indexed list."""
    indices = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            start_s, end_s = part.split("-", 1)
            start = max(1, int(start_s))
            end = min(total, int(end_s))
            for i in range(start, end + 1):
                indices.add(i - 1)
        else:
            idx = int(part)
            if 1 <= idx <= total:
                indices.add(idx - 1)
    return sorted(indices)


def _strip_html(html_content: str) -> str:
    """Strip HTML tags and decode entities to get plain text."""
    soup = BeautifulSoup(html_content, "lxml")
    # Replace <br> and <p> with newlines
    for tag in soup.find_all(["br", "p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "li"]):
        tag.insert_after("\n")
    text = soup.get_text(separator="")
    # Clean up whitespace
    lines = [line.strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def _get_chapter_title(item) -> str:
    """Try to extract a title from an epub item."""
    # Check for <title> or <h1>-<h3> in content
    if item.get_content():
        soup = BeautifulSoup(item.get_content(), "lxml")
        for tag_name in ["title", "h1", "h2", "h3"]:
            tag = soup.find(tag_name)
            if tag and tag.get_text(strip=True):
                return tag.get_text(strip=True)
    # Fall back to file name
    return os.path.basename(item.get_name()).replace(".xhtml", "").replace(".html", "")


def cmd_info(filepath: str) -> None:
    """Display book metadata and summary."""
    path = Path(filepath)
    if not path.exists():
        print(f"ERROR: File not found: {filepath}")
        sys.exit(1)

    file_size = path.stat().st_size
    book = epub.read_epub(str(path))

    title = book.get_metadata("DC", "title")
    title_str = title[0][0] if title else "Unknown"

    creators = book.get_metadata("DC", "creator")
    author_str = "; ".join(c[0] for c in creators) if creators else "Unknown"

    publisher = book.get_metadata("DC", "publisher")
    publisher_str = publisher[0][0] if publisher else "N/A"

    language = book.get_metadata("DC", "language")
    lang_str = language[0][0] if language else "N/A"

    identifier = book.get_metadata("DC", "identifier")
    id_str = identifier[0][0] if identifier else "N/A"

    date = book.get_metadata("DC", "date")
    date_str = date[0][0] if date else "N/A"

    description = book.get_metadata("DC", "description")
    desc_str = description[0][0] if description else "N/A"
    if len(desc_str) > 500:
        desc_str = desc_str[:500] + "..."

    # Count chapters and total characters
    spine_items = list(book.spine)
    total_chars = 0
    for item_id in spine_items:
        item = book.get_item_with_id(item_id)
        if item and item.get_content():
            text = _strip_html(item.get_content())
            total_chars += len(text)

    print(f"=== EPUB Book Info ===")
    print(f"File:       {path.name}")
    print(f"File Size:  {file_size:,} bytes ({file_size / 1024:.1f} KB)")
    print(f"Title:      {title_str}")
    print(f"Author(s):  {author_str}")
    print(f"Publisher:  {publisher_str}")
    print(f"Language:   {lang_str}")
    print(f"Identifier: {id_str}")
    print(f"Date:       {date_str}")
    print(f"Chapters:   {len(spine_items)}")
    print(f"Characters: {total_chars:,}")
    print(f"Description: {desc_str}")


def cmd_text(filepath: str, chapters_spec: str | None, max_chars: int | None) -> None:
    """Extract text content from chapters."""
    path = Path(filepath)
    if not path.exists():
        print(f"ERROR: File not found: {filepath}")
        sys.exit(1)

    book = epub.read_epub(str(path))
    spine_items = list(book.spine)

    if chapters_spec:
        selected = _parse_chapter_range(chapters_spec, len(spine_items))
    else:
        selected = list(range(len(spine_items)))

    total_chars = 0
    for idx in selected:
        if max_chars and total_chars >= max_chars:
            remaining = len(selected) - selected.index(idx)
            print(f"\n... [Reached {max_chars} character limit, {remaining} chapter(s) skipped] ...")
            break

        item = book.get_item_with_id(spine_items[idx])
        if not item or not item.get_content():
            continue

        title = _get_chapter_title(item)
        text = _strip_html(item.get_content())

        if not text.strip():
            continue

        print(f"\n{'='*60}")
        print(f"Chapter {idx + 1}: {title}")
        print(f"{'='*60}")
        print(text)
        total_chars += len(text)

    print(f"\n[Total extracted: {total_chars:,} characters across {len(selected)} chapter(s)]")


def cmd_toc(filepath: str) -> None:
    """Extract the table of contents."""
    path = Path(filepath)
    if not path.exists():
        print(f"ERROR: File not found: {filepath}")
        sys.exit(1)

    book = epub.read_epub(str(path))
    toc = book.toc

    if not toc:
        print("No table of contents found in this EPUB.")
        return

    print("=== Table of Contents ===")

    def _print_toc(items, level=0):
        indent = "  " * level
        for item in items:
            if isinstance(item, tuple):
                # (section, children)
                section, children = item
                title = section.title if hasattr(section, "title") else str(section)
                href = section.href if hasattr(section, "href") else ""
                print(f"{indent}- {title}  ({href})")
                _print_toc(children, level + 1)
            else:
                # Link item
                title = item.title if hasattr(item, "title") else str(item)
                href = item.href if hasattr(item, "href") else ""
                print(f"{indent}- {title}  ({href})")

    _print_toc(toc)


def cmd_chapters(filepath: str) -> None:
    """List all spine items (chapters/sections)."""
    path = Path(filepath)
    if not path.exists():
        print(f"ERROR: File not found: {filepath}")
        sys.exit(1)

    book = epub.read_epub(str(path))
    spine_items = list(book.spine)

    print(f"=== Chapters ({len(spine_items)} items) ===")
    print(f"{'#':>4}  {'Characters':>10}  {'Title'}")
    print(f"{'-'*4}  {'-'*10}  {'-'*40}")

    for idx, item_id in enumerate(spine_items):
        item = book.get_item_with_id(item_id)
        if not item or not item.get_content():
            print(f"{idx+1:>4}  {'(empty)':>10}  {item_id}")
            continue

        title = _get_chapter_title(item)
        text = _strip_html(item.get_content())
        print(f"{idx+1:>4}  {len(text):>10,}  {title}")


def cmd_images(filepath: str) -> None:
    """List embedded images in the EPUB."""
    path = Path(filepath)
    if not path.exists():
        print(f"ERROR: File not found: {filepath}")
        sys.exit(1)

    book = epub.read_epub(str(path))
    images = book.get_items_of_type(ebooklib.ITEM_IMAGE)

    print(f"=== Embedded Images ({len(images)} found) ===")
    print(f"{'#':>4}  {'Type':>12}  {'Size':>10}  {'File Name'}")
    print(f"{'-'*4}  {'-'*12}  {'-'*10}  {'-'*40}")

    for idx, img in enumerate(images):
        content = img.get_content()
        size = len(content) if content else 0
        media_type = img.media_type if hasattr(img, "media_type") else "unknown"
        name = img.get_name() if hasattr(img, "get_name") else "unknown"
        print(f"{idx+1:>4}  {media_type:>12}  {size:>10,}  {name}")


def main():
    parser = argparse.ArgumentParser(description="EPUB content extraction tool")
    parser.add_argument("command", choices=["info", "text", "toc", "chapters", "images"],
                        help="Command to execute")
    parser.add_argument("filepath", help="Path to EPUB file")

    # text-specific options
    parser.add_argument("--chapters", default=None,
                        help="Chapter range, e.g. '1,3,5-10'")
    parser.add_argument("--max-chars", type=int, default=None,
                        help="Maximum characters to extract")

    args = parser.parse_args()

    if args.command == "info":
        cmd_info(args.filepath)
    elif args.command == "text":
        cmd_text(args.filepath, args.chapters, args.max_chars)
    elif args.command == "toc":
        cmd_toc(args.filepath)
    elif args.command == "chapters":
        cmd_chapters(args.filepath)
    elif args.command == "images":
        cmd_images(args.filepath)


if __name__ == "__main__":
    main()
