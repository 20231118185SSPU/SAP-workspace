---
name: pdf-analyzer
description: >
  Extract and analyze PDF file content including text, tables, metadata, bookmarks, and images.
  Use when you need to read a PDF file, extract text from PDF, get PDF information,
  parse PDF tables, read PDF bookmarks/outline, or handle scanned PDFs with OCR.
  Triggers: read PDF, extract PDF, PDF text, PDF content, parse PDF, PDF tables,
  PDF metadata, PDF bookmarks, scanned PDF, OCR PDF, PDF analysis.
---

# PDF Analyzer

Extract text, tables, metadata, bookmarks, and images from PDF files.

## When to Use

- User provides a `.pdf` file and asks about its content
- Need to extract text from a PDF for analysis
- Need to parse tables from a PDF document
- Need to check PDF metadata (author, title, creation date)
- Handling scanned PDFs that require OCR
- Reading PDF bookmarks / table of contents

## Prerequisites

The script requires `pdfplumber` (required) and optionally `PyMuPDF` (fitz) for metadata/outline/images, and `pytesseract` + `Pillow` for OCR.

```bash
# Install dependencies (if not already installed)
pip install pdfplumber PyMuPDF pytesseract Pillow
```

**Note**: Tesseract OCR must be installed on the system for `--ocr` mode. On Windows, it is typically at `E:\Tesseract-OCR\tesseract.exe`.

## Commands

All commands use the script at `${SA_SKILL_DIR}/scripts/pdf_extract.py`.

### 1. Extract Text (default)

```bash
python "${SA_SKILL_DIR}/scripts/pdf_extract.py" text "<filepath>"
```

**Options:**
- `--pages "1,3,5-7"` — Only extract specific pages
- `--max-chars 30000` — Limit total output (default: 50000)
- `--layout` — Layout-preserving mode (better for multi-column PDFs)
- `--ocr` — Use OCR for scanned/image-based PDFs

**Examples:**
```bash
# Full text extraction
python "${SA_SKILL_DIR}/scripts/pdf_extract.py" text "report.pdf"

# First 3 pages only
python "${SA_SKILL_DIR}/scripts/pdf_extract.py" text "report.pdf" --pages "1-3"

# Layout mode for a 2-column paper
python "${SA_SKILL_DIR}/scripts/pdf_extract.py" text "paper.pdf" --layout --pages "1-5"

# OCR for scanned document
python "${SA_SKILL_DIR}/scripts/pdf_extract.py" text "scanned.pdf" --ocr

# Limited chars for quick preview
python "${SA_SKILL_DIR}/scripts/pdf_extract.py" text "large.pdf" --max-chars 5000
```

### 2. Get Page Info

```bash
python "${SA_SKILL_DIR}/scripts/pdf_extract.py" pages "<filepath>"
```

Returns page count, width, and height for each page.

### 3. Extract Metadata

```bash
python "${SA_SKILL_DIR}/scripts/pdf_extract.py" meta "<filepath>"
```

Returns: title, author, subject, keywords, creator, producer, dates, encryption status, file size, page count.

### 4. Extract Bookmarks / Outline

```bash
python "${SA_SKILL_DIR}/scripts/pdf_extract.py" outline "<filepath>"
```

Returns the PDF's table of contents with level, title, and page number for each entry.

### 5. Extract Tables

```bash
python "${SA_SKILL_DIR}/scripts/pdf_extract.py" tables "<filepath>"
```

**Options:**
- `--pages "1,3"` — Limit to specific pages

Returns structured table data with headers and rows as JSON.

### 6. List Images

```bash
python "${SA_SKILL_DIR}/scripts/pdf_extract.py" images "<filepath>"
```

Returns info about embedded images: page, format, dimensions, file size.

## Recommended Workflow

1. **Quick check**: Run `meta` command first to understand the PDF
2. **Assess structure**: Run `outline` to see if bookmarks exist
3. **Extract text**: Use `text` command; if text is empty, try `--ocr`
4. **Extract tables**: Use `tables` if the PDF contains tabular data
5. **Handle large PDFs**: Use `--pages` and `--max-chars` to manage output size

## Error Handling

- If `pdfplumber` fails: the PDF may be encrypted or corrupted
- If text extraction returns empty: the PDF is likely scanned/image-based → use `--ocr`
- If OCR is unavailable: inform the user and suggest the `images` command as a fallback
- For encrypted PDFs: the `meta` command will report encryption status

## Tips

- Always use absolute file paths
- For academic papers with complex layouts, `--layout` mode produces better results
- `--ocr` is significantly slower (requires rendering each page at 300 DPI)
- Table extraction works best with clearly bordered tables; sparse tables may need manual review
