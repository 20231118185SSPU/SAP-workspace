---
name: xlsx-analyzer
description: >
  Read, analyze and extract data from Excel spreadsheets (.xlsx, .xlsm, .csv).
  Use when you need to read an Excel file, extract spreadsheet data, get sheet info,
  analyze columns, search within a workbook, or list formulas.
  Triggers: read Excel, read spreadsheet, xlsx, xls, Excel data, sheet info,
  column stats, search Excel, find in spreadsheet, workbook info, read CSV.
---

# XLSX Analyzer

Read, analyze, and extract structured data from Excel spreadsheet files.

## When to Use

- User provides a `.xlsx`, `.xlsm`, or `.csv` file and asks about its content
- Need to read specific sheets or cell ranges from an Excel file
- Need to understand the structure of a spreadsheet (sheets, columns, data types)
- Need column statistics (min, max, avg, unique counts)
- Need to search for specific values across a workbook
- Need to list formulas used in a spreadsheet

## Prerequisites

```bash
# Install dependency (if not already installed)
pip install openpyxl
```

**Note**: `openpyxl` supports `.xlsx` and `.xlsm` formats. For legacy `.xls` files, conversion to `.xlsx` is needed first.

## Commands

All commands use the script at `${SA_SKILL_DIR}/scripts/xlsx_extract.py`.

### 1. Workbook Info (start here)

```bash
python "${SA_SKILL_DIR}/scripts/xlsx_extract.py" info "<filepath>"
```

Returns: file size, total sheets, each sheet's name, row count, column count, dimensions.

### 2. Read Sheet Data

```bash
# Read first sheet, first 100 rows
python "${SA_SKILL_DIR}/scripts/xlsx_extract.py" read "<filepath>"

# Read specific sheet
python "${SA_SKILL_DIR}/scripts/xlsx_extract.py" read "<filepath>" --sheet "Sheet2"

# Read specific range
python "${SA_SKILL_DIR}/scripts/xlsx_extract.py" read "<filepath>" --range "A1:F50"

# Custom header row and row limit
python "${SA_SKILL_DIR}/scripts/xlsx_extract.py" read "<filepath>" --header-row 3 --max-rows 200
```

Returns structured JSON with headers and row data.

### 3. Get Headers Only

```bash
python "${SA_SKILL_DIR}/scripts/xlsx_extract.py" headers "<filepath>" --sheet "Data"
```

Returns column letters, header values, and types for quick structure inspection.

### 4. Column Statistics

```bash
python "${SA_SKILL_DIR}/scripts/xlsx_extract.py" stats "<filepath>" --sheet "Sales"
```

Returns for each column:
- **Numeric columns**: min, max, sum, average, non-empty count
- **Text columns**: unique value count, sample values
- All columns: empty rate percentage

### 5. Search Workbook

```bash
python "${SA_SKILL_DIR}/scripts/xlsx_extract.py" search "<filepath>" --query "关键词"
```

Searches all sheets for the query string. Returns matching cell coordinates and values.

### 6. List Formulas

```bash
python "${SA_SKILL_DIR}/scripts/xlsx_extract.py" formulas "<filepath>" --sheet "Calculations"
```

Lists all formulas in a sheet (e.g., `=SUM(A1:A10)`).

## Recommended Workflow

1. **Overview**: Run `info` to see all sheets and dimensions
2. **Structure**: Run `headers` on target sheet to see column names
3. **Statistics**: Run `stats` to understand data distribution and types
4. **Read**: Use `read` with appropriate `--max-rows` for actual data
5. **Search**: Use `search` when looking for specific values

## Tips

- Always start with `info` to understand the workbook structure
- For large workbooks, use `--max-rows` to limit output and avoid excessive memory usage
- `stats` command samples up to 10,000 rows for statistics — sufficient for most analysis
- For CSV files, `openpyxl` can read them, but for very large CSVs consider using Bash commands:
  ```bash
  head -n 100 "file.csv"        # Preview first 100 lines
  wc -l "file.csv"              # Line count
  awk -F',' 'NR==1{print NF}' "file.csv"  # Count columns
  ```
- Formula listing opens the file in non-readonly mode — slower but necessary to see formulas
- Data returned by `read` uses `data_only=True`, so formulas show their computed values
