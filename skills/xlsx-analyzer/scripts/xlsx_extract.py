#!/usr/bin/env python3
"""Excel file analysis and data extraction tool for SAP.V5 xlsx-analyzer skill.

Usage:
    python xlsx_extract.py <command> <filepath> [options]

Commands:
    info        Get workbook overview (sheets, dimensions)
    read        Read cell data from a sheet
    headers     Get header row of a sheet
    stats       Get column statistics
    search      Search for text/values across workbook
    formulas    List formulas in a sheet

Options:
    --sheet NAME     Target sheet name (default: first sheet)
    --range A1:Z100  Cell range to read
    --max-rows N     Limit rows returned (default: 100)
    --header-row N   Header row number, 1-indexed (default: 1)
    --query TEXT     Search query string
"""

import sys
import os
import argparse
import json
from pathlib import Path

try:
    import openpyxl
except ImportError:
    print("ERROR: openpyxl not installed. Run: pip install openpyxl", file=sys.stderr)
    sys.exit(1)


def get_workbook_info(filepath):
    """Get comprehensive workbook overview."""
    result = {"file": filepath}

    try:
        wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
    except Exception as e:
        return {"error": f"Failed to open workbook: {e}"}

    result["sheets"] = []
    result["total_sheets"] = len(wb.sheetnames)

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        info = {
            "name": sheet_name,
            "max_row": ws.max_row,
            "max_column": ws.max_column,
            "dimensions": ws.dimensions,
        }
        result["sheets"].append(info)

    wb.close()

    # File size
    result["file_size"] = os.path.getsize(filepath)
    result["file_size_readable"] = f"{os.path.getsize(filepath) / 1024:.1f} KB"

    return result


def read_sheet(filepath, sheet_name=None, cell_range=None, max_rows=100, header_row=1):
    """Read data from a sheet, optionally with header detection."""
    result = {"file": filepath}

    try:
        wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
    except Exception as e:
        return {"error": f"Failed to open workbook: {e}"}

    if sheet_name and sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
    elif sheet_name:
        return {"error": f"Sheet '{sheet_name}' not found. Available: {wb.sheetnames}"}
    else:
        ws = wb.active
        sheet_name = ws.title

    result["sheet"] = sheet_name

    # Determine read range
    if cell_range:
        rows = ws[cell_range]
        result["range"] = cell_range
    else:
        rows = ws.iter_rows(max_row=min(max_rows + header_row, ws.max_row or max_rows + header_row))
        result["range"] = f"A1:{openpyxl.utils.get_column_letter(ws.max_column or 1)}{min(max_rows + header_row, ws.max_row or max_rows + header_row)}"

    all_rows = []
    headers = None
    data_rows = []

    for i, row in enumerate(rows):
        row_values = []
        for cell in row:
            val = cell.value
            if isinstance(val, (int, float)):
                row_values.append(val)
            elif val is None:
                row_values.append("")
            else:
                row_values.append(str(val))

        if i + 1 == header_row:
            # Clean headers
            headers = [str(v).strip() if v else f"col_{k}" for k, v in enumerate(row_values)]
        elif i + 1 > header_row:
            if headers and len(row_values) == len(headers):
                data_rows.append(dict(zip(headers, row_values)))
            else:
                # Fallback: return as list
                data_rows.append(row_values)

    result["headers"] = headers
    result["rows"] = data_rows
    result["row_count"] = len(data_rows)
    result["header_row"] = header_row

    wb.close()
    return result


def get_headers(filepath, sheet_name=None, header_row=1):
    """Get just the header row of a sheet."""
    try:
        wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
    except Exception as e:
        return {"error": str(e)}

    if sheet_name and sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
    else:
        ws = wb.active
        sheet_name = ws.title

    result = {"sheet": sheet_name, "header_row": header_row}

    if ws.max_column:
        cell_range = f"A{header_row}:{openpyxl.utils.get_column_letter(ws.max_column)}{header_row}"
        row = list(ws[cell_range])[0]
        headers = []
        for cell in row:
            val = cell.value
            headers.append({"column": cell.column_letter, "value": str(val).strip() if val else "", "type": type(val).__name__})
        result["headers"] = headers
    else:
        result["headers"] = []

    wb.close()
    return result


def get_column_stats(filepath, sheet_name=None):
    """Get basic statistics for each column in a sheet."""
    try:
        wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
    except Exception as e:
        return {"error": str(e)}

    if sheet_name and sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
    else:
        ws = wb.active
        sheet_name = ws.title

    result = {"sheet": sheet_name, "columns": []}

    if not ws.max_column or not ws.max_row:
        wb.close()
        return result

    # Read header
    header_row = list(ws.iter_rows(min_row=1, max_row=1, max_col=ws.max_column))[0]
    headers = [str(c.value).strip() if c.value else f"col_{c.column}" for c in header_row]

    # Read all data rows
    for col_idx in range(ws.max_column):
        col_letter = openpyxl.utils.get_column_letter(col_idx + 1)
        values = []
        non_empty = 0
        numeric_count = 0
        numeric_min = None
        numeric_max = None
        numeric_sum = 0

        for row in ws.iter_rows(min_row=2, max_row=min(ws.max_row, 10001), min_col=col_idx + 1, max_col=col_idx + 1):
            val = row[0].value
            if val is not None and str(val).strip() != "":
                non_empty += 1
                values.append(val)
                if isinstance(val, (int, float)):
                    numeric_count += 1
                    numeric_sum += val
                    if numeric_min is None or val < numeric_min:
                        numeric_min = val
                    if numeric_max is None or val > numeric_max:
                        numeric_max = val

        col_info = {
            "column": col_letter,
            "header": headers[col_idx] if col_idx < len(headers) else f"col_{col_idx + 1}",
            "total_cells": ws.max_row - 1,
            "non_empty": non_empty,
            "empty_rate": f"{(1 - non_empty / max(ws.max_row - 1, 1)) * 100:.1f}%",
        }

        if numeric_count > non_empty * 0.5:
            col_info["type"] = "numeric"
            col_info["numeric_count"] = numeric_count
            col_info["min"] = numeric_min
            col_info["max"] = numeric_max
            col_info["sum"] = numeric_sum
            col_info["avg"] = round(numeric_sum / numeric_count, 2) if numeric_count > 0 else 0
        else:
            col_info["type"] = "text"
            # Get unique count (sample first 1000)
            sample = values[:1000]
            unique = len(set(str(v) for v in sample))
            col_info["unique_values_sample"] = unique
            if len(sample) > 0:
                col_info["sample_values"] = [str(v) for v in sample[:5]]

        result["columns"].append(col_info)

    result["total_columns"] = len(result["columns"])
    wb.close()
    return result


def search_workbook(filepath, query, sheet_name=None):
    """Search for a text/value across the workbook."""
    result = {"file": filepath, "query": query, "matches": []}

    try:
        wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
    except Exception as e:
        return {"error": str(e)}

    target_sheets = [sheet_name] if sheet_name and sheet_name in wb.sheetnames else wb.sheetnames
    query_lower = query.lower()

    for sname in target_sheets:
        ws = wb[sname]
        for row in ws.iter_rows(max_row=min(ws.max_row or 1, 10001)):
            for cell in row:
                if cell.value is not None and query_lower in str(cell.value).lower():
                    result["matches"].append({
                        "sheet": sname,
                        "cell": cell.coordinate,
                        "value": str(cell.value),
                    })

    result["total_matches"] = len(result["matches"])
    # Limit output
    if result["total_matches"] > 50:
        result["matches"] = result["matches"][:50]
        result["note"] = f"Showing first 50 of {result['total_matches']} matches"

    wb.close()
    return result


def list_formulas(filepath, sheet_name=None):
    """List formulas in a sheet (requires non-data-only mode)."""
    result = {"file": filepath}

    try:
        wb = openpyxl.load_workbook(filepath, read_only=False, data_only=False)
    except Exception as e:
        return {"error": str(e)}

    if sheet_name and sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
    else:
        ws = wb.active
        sheet_name = ws.title

    result["sheet"] = sheet_name
    formulas = []

    for row in ws.iter_rows(max_row=min(ws.max_row or 1, 10001)):
        for cell in row:
            if cell.value and isinstance(cell.value, str) and cell.value.startswith("="):
                formulas.append({
                    "cell": cell.coordinate,
                    "formula": cell.value,
                })

    result["formulas"] = formulas[:200]
    result["total_formulas"] = len(formulas)
    if len(formulas) > 200:
        result["note"] = f"Showing first 200 of {len(formulas)} formulas"

    wb.close()
    return result


def main():
    parser = argparse.ArgumentParser(description="Excel extraction tool")
    parser.add_argument("command", choices=["info", "read", "headers", "stats", "search", "formulas"],
                       help="Extraction command")
    parser.add_argument("filepath", help="Path to Excel file (.xlsx, .xlsm, .csv)")
    parser.add_argument("--sheet", default=None, help="Sheet name")
    parser.add_argument("--range", default=None, dest="cell_range", help="Cell range (e.g. A1:Z100)")
    parser.add_argument("--max-rows", type=int, default=100, help="Max rows to read")
    parser.add_argument("--header-row", type=int, default=1, help="Header row number (1-indexed)")
    parser.add_argument("--query", default=None, help="Search query")

    args = parser.parse_args()

    if not os.path.isfile(args.filepath):
        print(json.dumps({"error": f"File not found: {args.filepath}"}))
        sys.exit(1)

    if args.command == "info":
        result = get_workbook_info(args.filepath)
    elif args.command == "read":
        result = read_sheet(args.filepath, args.sheet, args.cell_range, args.max_rows, args.header_row)
    elif args.command == "headers":
        result = get_headers(args.filepath, args.sheet, args.header_row)
    elif args.command == "stats":
        result = get_column_stats(args.filepath, args.sheet)
    elif args.command == "search":
        if not args.query:
            print(json.dumps({"error": "--query is required for search command"}))
            sys.exit(1)
        result = search_workbook(args.filepath, args.query, args.sheet)
    elif args.command == "formulas":
        result = list_formulas(args.filepath, args.sheet)
    else:
        result = {"error": f"Unknown command: {args.command}"}

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
