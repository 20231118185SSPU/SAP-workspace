---
name: epub-analyzer
description: >
  Read, analyze and extract content from EPUB e-books and other e-book formats.
  Use when you need to read an EPUB file, extract book text, get book metadata,
  parse table of contents, extract chapters, or read e-book content.
  Triggers: read EPUB, read ebook, read e-book, book content, EPUB text,
  EPUB analysis, extract chapters, table of contents, book info, electronic book.
---

# EPUB Analyzer

Read, analyze, and extract structured content from EPUB e-book files.

## When to Use

- User provides an `.epub` file and asks about its content
- Need to extract text from an e-book for analysis or summarization
- Need to understand the structure of an e-book (chapters, TOC, metadata)
- Need to get book metadata (title, author, publisher, language, etc.)
- Need to extract specific chapters from a book
- Need to get the table of contents / navigation structure

## Prerequisites

```bash
# Install dependency (if not already installed)
pip install ebooklib beautifulsoup4 lxml
```

**Note**: `ebooklib` supports EPUB 2 and EPUB 3 formats. For other e-book formats:
- `.mobi`: Convert to EPUB first using Calibre's `ebook-convert` tool
- `.azw3` / `.kf8`: Convert to EPUB first

## Commands

All commands use the script at `${SA_SKILL_DIR}/scripts/epub_extract.py`.

### 1. Book Info (start here)

```bash
python "${SA_SKILL_DIR}/scripts/epub_extract.py" info "<filepath>"
```

Returns: file size, title, author(s), publisher, language, identifier (ISBN/UUID), publication date, total chapters, total characters, description/summary.

### 2. Extract All Text

```bash
# Extract text from all chapters
python "${SA_SKILL_DIR}/scripts/epub_extract.py" text "<filepath>"

# Extract text from specific chapters (1-indexed)
python "${SA_SKILL_DIR}/scripts/epub_extract.py" text "<filepath>" --chapters "1,3,5-10"

# Limit output characters
python "${SA_SKILL_DIR}/scripts/epub_extract.py" text "<filepath>" --max-chars 10000
```

Returns structured text per chapter with chapter title and content.

### 3. Table of Contents

```bash
python "${SA_SKILL_DIR}/scripts/epub_extract.py" toc "<filepath>"
```

Returns the book's table of contents as a hierarchical structure with titles, levels, and chapter indices.

### 4. Chapter List

```bash
python "${SA_SKILL_DIR}/scripts/epub_extract.py" chapters "<filepath>"
```

Returns all spine items (chapters/sections) with their index, title (if available), and character count.

### 5. Extract Images List

```bash
python "${SA_SKILL_DIR}/scripts/epub_extract.py" images "<filepath>"
```

Returns info about embedded images: media type, file name within the EPUB, and size in bytes.

## Recommended Workflow

1. **Overview**: Run `info` to see book metadata and chapter count
2. **Structure**: Run `toc` to see the table of contents
3. **Assess**: Run `chapters` to see chapter sizes and plan extraction
4. **Extract**: Use `text` with `--chapters` for specific sections, or full text for the whole book
5. **Handle large books**: Use `--max-chars` and `--chapters` to manage output size

## Tips

- Always use absolute file paths
- For very long books (100k+ chars), always use `--max-chars` to limit output
- HTML tags are stripped from chapter content; only plain text is returned
- Some EPUBs may not have a proper TOC — `chapters` gives a reliable flat list
- Image extraction only lists metadata, not the actual image data
- The `text` command preserves paragraph structure with blank lines between paragraphs
