---
name: pptx-analyzer
description: >
  Read, analyze and extract content from PowerPoint presentations (.pptx).
  Use when you need to read a PPTX file, extract slide text, get presentation info,
  analyze slide layouts, extract notes, or read speaker notes.
  Triggers: read PPT, read PPTX, read PowerPoint, presentation content, slide text,
  PPTX analysis, extract slides, speaker notes, slide notes, presentation info.
---

# PPTX Analyzer

Read, analyze, and extract structured content from PowerPoint (.pptx) files.

## When to Use

- User provides a `.pptx` file and asks about its content
- Need to extract text from specific slides or all slides
- Need to understand the structure of a presentation (slides, layouts, masters)
- Need to read speaker notes from a presentation
- Need to check presentation metadata (author, title, creation date)
- Need to analyze images, tables, or charts in slides

## Prerequisites

```bash
# Install dependency (if not already installed)
pip install python-pptx Pillow
```

**Note**: `python-pptx` supports `.pptx` format only. For legacy `.ppt` files, conversion to `.pptx` is needed first (e.g., via LibreOffice).

## Commands

All commands use the script at `${SA_SKILL_DIR}/scripts/pptx_extract.py`.

### 1. Presentation Info (start here)

```bash
python "${SA_SKILL_DIR}/scripts/pptx_extract.py" info "<filepath>"
```

Returns: file size, total slides, slide width/height, core properties (title, author, subject, keywords, creation/modification dates).

### 2. Extract All Text

```bash
# Extract text from all slides
python "${SA_SKILL_DIR}/scripts/pptx_extract.py" text "<filepath>"

# Extract text from specific slides (1-indexed)
python "${SA_SKILL_DIR}/scripts/pptx_extract.py" text "<filepath>" --slides "1,3,5-7"

# Include speaker notes
python "${SA_SKILL_DIR}/scripts/pptx_extract.py" text "<filepath>" --notes

# Limit output characters
python "${SA_SKILL_DIR}/scripts/pptx_extract.py" text "<filepath>" --max-chars 10000
```

Returns structured text per slide with shape-level detail. Each shape shows its type, position, and text content.

### 3. Extract Speaker Notes

```bash
python "${SA_SKILL_DIR}/scripts/pptx_extract.py" notes "<filepath>"
```

Returns speaker notes for all slides that have them, with slide number reference.

### 4. Slide Structure

```bash
# All slides
python "${SA_SKILL_DIR}/scripts/pptx_extract.py" structure "<filepath>"

# Specific slides
python "${SA_SKILL_DIR}/scripts/pptx_extract.py" structure "<filepath>" --slides "1-5"
```

Returns for each slide: layout name, number of shapes (grouped by type), transition type, and whether notes exist.

### 5. List Images

```bash
python "${SA_SKILL_DIR}/scripts/pptx_extract.py" images "<filepath>"
```

Returns info about embedded images per slide: content type (PNG/JPEG/etc.), dimensions, and approximate file size.

### 6. Extract Tables

```bash
# All tables across all slides
python "${SA_SKILL_DIR}/scripts/pptx_extract.py" tables "<filepath>"

# Tables from specific slides
python "${SA_SKILL_DIR}/scripts/pptx_extract.py" tables "<filepath>" --slides "2,4"
```

Returns structured table data with headers and rows as JSON, similar to xlsx-analyzer output.

## Recommended Workflow

1. **Overview**: Run `info` to see slide count and metadata
2. **Structure**: Run `structure` to understand slide layouts and shape types
3. **Extract text**: Use `text` for actual content (use `--notes` if speaker notes matter)
4. **Tables**: Use `tables` if slides contain tabular data
5. **Images**: Use `images` to see what graphics are embedded

## Tips

- Always use absolute file paths
- For large presentations with 100+ slides, use `--slides` and `--max-chars` to manage output
- Group shapes (e.g., SmartArt) are flattened — their individual text items are listed
- Text extraction handles bullet points, numbered lists, and nested shapes
- Table extraction works with both native PPTX tables and embedded Excel objects (as far as python-pptx can access them)
