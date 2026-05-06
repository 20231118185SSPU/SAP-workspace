---
name: file-inspector
description: >
  Identify file type, encoding, format and metadata. Use when you need to determine
  what kind of file you're dealing with, check file size/encoding, detect binary formats,
  or get file information before processing. Triggers: file type, file info, file encoding,
  identify file, check file, file metadata, what format, is this binary, file size, stat.
---

# File Inspector

Identify file types, detect encodings, inspect metadata, and determine the best approach for processing files.

## When to Use

- Before reading an unknown file
- When Read tool fails with encoding errors
- When you need to know file size, type, or metadata
- When deciding which analysis skill to use next
- When encountering unfamiliar file extensions

## Workflow

### Step 1: Basic File Info

Use Bash to get essential metadata:

```bash
# Check existence and size
stat --format="Size: %s bytes" "<filepath>"

# Detect MIME type and encoding (Git Bash built-in)
file --mime-type --mime-encoding "<filepath>"

# Full stat info (timestamps, permissions)
stat "<filepath>"
```

### Step 2: Type-Specific Inspection

Based on the MIME type detected, choose the appropriate next step:

**Text files** (`text/*`):
- If encoding is UTF-8: use the Read tool directly
- If encoding is NOT UTF-8 (e.g., `iso-8859-1`, `gbk`): convert first
  ```bash
  iconv -f <detected_encoding> -t utf-8 "<filepath>"
  ```

**PDF files** (`application/pdf`):
- Invoke the `pdf-analyzer` skill for text extraction

**Spreadsheets** (`application/vnd.openxmlformats-*`, `application/vnd.ms-excel`):
- Invoke the `xlsx-analyzer` skill for structured reading

**Word documents** (`application/vnd.openxmlformats-officedocument.wordprocessingml*`):
- Use the `docx` skill

**Images** (`image/*`):
- Use Show tool to display to the user
- For image metadata (dimensions, format):
  ```bash
  python -c "from PIL import Image; img=Image.open('<filepath>'); print(f'Format: {img.format}, Size: {img.size}, Mode: {img.mode}')"
  ```

**Archives** (`application/zip`, `application/x-tar`, etc.):
- List contents without extracting:
  ```bash
  # ZIP
  python -c "import zipfile; z=zipfile.ZipFile('<filepath>'); print('\n'.join(f'{i.file_size:>10}  {i.filename}' for i in z.infolist()))"
  ```

**JSON/YAML/TOML**:
- Read with Read tool, then parse with Python if needed

### Step 3: Large File Handling

For files over 200KB (Read tool limit):
```bash
# Preview first/last lines
head -n 50 "<filepath>"
tail -n 20 "<filepath>"

# Line count
wc -l "<filepath>"
```

## Tips

- Always inspect before processing unknown files
- `file --mime-type` is more reliable than file extensions
- `iconv -l` lists all supported encodings for conversion
- For recursive directory inspection, use `find` + `file`:
  ```bash
  find . -type f -exec file --mime-type --mime-encoding {} \;
  ```
