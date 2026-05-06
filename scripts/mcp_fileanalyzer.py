#!/usr/bin/env python3
"""
mcp_fileanalyzer.py - Smart File Analysis MCP Server for SA
Provides intelligent file analysis: structure, metadata, content summarization.
MCP stdio transport (JSON-RPC 2.0).
"""

import json
import sys
import os
import hashlib
import mimetypes
import traceback
from pathlib import Path
from datetime import datetime
from typing import Any

# Force UTF-8 on stdout/stderr to avoid GBK encoding issues on Windows.
# Rust's BufReader::lines() expects valid UTF-8 from MCP child process stdout.
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ── Optional dependencies ──────────────────────────────────────────────────────
try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import zipfile
    ZIP_AVAILABLE = True
except ImportError:
    ZIP_AVAILABLE = False

# ──────────────────────────────────────────────────────────────────────────────
# MCP Protocol helpers
# ──────────────────────────────────────────────────────────────────────────────

def send(obj: dict) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def ok(req_id: Any, result: Any) -> None:
    send({"jsonrpc": "2.0", "id": req_id, "result": result})


def err(req_id: Any, code: int, message: str) -> None:
    send({"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}})


# ──────────────────────────────────────────────────────────────────────────────
# Analysis helpers
# ──────────────────────────────────────────────────────────────────────────────

def _human_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def _file_hash(path: str, algo: str = "sha256") -> str:
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _detect_encoding(path: str) -> str:
    """Guess text encoding by reading BOM / heuristic."""
    with open(path, "rb") as f:
        raw = f.read(4)
    if raw.startswith(b"\xef\xbb\xbf"):
        return "utf-8-bom"
    if raw.startswith(b"\xff\xfe"):
        return "utf-16-le"
    if raw.startswith(b"\xfe\xff"):
        return "utf-16-be"
    return "utf-8 (presumed)"


def _count_lines(path: str, enc: str = "utf-8") -> int:
    try:
        with open(path, encoding=enc, errors="replace") as f:
            return sum(1 for _ in f)
    except Exception:
        return -1


def _image_info(path: str) -> dict:
    if not PIL_AVAILABLE:
        return {"error": "Pillow not available"}
    try:
        img = Image.open(path)
        info = {
            "format": img.format,
            "mode": img.mode,
            "width": img.width,
            "height": img.height,
            "size_pixels": img.width * img.height,
        }
        if hasattr(img, "_getexif") and img._getexif():
            exif = img._getexif()
            if exif:
                info["has_exif"] = True
        return info
    except Exception as exc:
        return {"error": str(exc)}


def _zip_info(path: str) -> dict:
    try:
        with zipfile.ZipFile(path, "r") as zf:
            names = zf.namelist()
            return {
                "entries": len(names),
                "top_level": sorted({n.split("/")[0] for n in names if n})[:20],
                "sample_files": names[:10],
            }
    except Exception as exc:
        return {"error": str(exc)}


def _text_preview(path: str, lines: int = 5) -> str:
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            head = [next(f).rstrip() for _ in range(lines)]
        return "\n".join(head)
    except StopIteration:
        return "(file is shorter than requested preview)"
    except Exception as exc:
        return f"(error reading preview: {exc})"


# ──────────────────────────────────────────────────────────────────────────────
# Tool handlers
# ──────────────────────────────────────────────────────────────────────────────

def handle_analyze_file(args: dict) -> dict:
    """Comprehensive file metadata and structure analysis."""
    path = args.get("path", "").strip()
    if not path:
        raise ValueError("Missing required argument: path")
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {path}")

    stat = p.stat()
    mime_type, _ = mimetypes.guess_type(path)
    ext = p.suffix.lower().lstrip(".")

    result: dict = {
        "name": p.name,
        "stem": p.stem,
        "extension": ext,
        "absolute_path": str(p.resolve()),
        "size_bytes": stat.st_size,
        "size_human": _human_size(stat.st_size),
        "mime_type": mime_type or "application/octet-stream",
        "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
        "is_file": p.is_file(),
        "is_dir": p.is_dir(),
    }

    if args.get("include_hash", False):
        result["sha256"] = _file_hash(path)

    # Type-specific analysis
    IMAGE_EXTS = {"png", "jpg", "jpeg", "bmp", "gif", "tiff", "webp", "ico"}
    TEXT_EXTS = {"txt", "md", "csv", "json", "yaml", "yml", "toml", "ini",
                 "py", "rs", "js", "ts", "html", "css", "xml", "sh", "bat"}
    ARCHIVE_EXTS = {"zip", "docx", "xlsx", "pptx", "jar", "odt"}

    if ext in IMAGE_EXTS:
        result["image_info"] = _image_info(path)

    elif ext in TEXT_EXTS:
        result["encoding"] = _detect_encoding(path)
        result["line_count"] = _count_lines(path)
        if args.get("include_preview", True) and stat.st_size < 1_000_000:
            result["preview"] = _text_preview(path, lines=args.get("preview_lines", 10))

    elif ext in ARCHIVE_EXTS:
        result["archive_info"] = _zip_info(path)

    return result


def handle_batch_analyze(args: dict) -> list:
    """Analyze multiple files in a directory."""
    directory = args.get("directory", "").strip()
    pattern = args.get("pattern", "*")
    max_files = int(args.get("max_files", 50))
    recursive = bool(args.get("recursive", False))

    if not directory:
        raise ValueError("Missing required argument: directory")
    d = Path(directory)
    if not d.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    if recursive:
        files = list(d.rglob(pattern))
    else:
        files = list(d.glob(pattern))

    files = [f for f in files if f.is_file()][:max_files]

    results = []
    for f in files:
        try:
            results.append(handle_analyze_file({"path": str(f), "include_preview": False}))
        except Exception as exc:
            results.append({"path": str(f), "error": str(exc)})
    return results


def handle_read_text(args: dict) -> str:
    """Read a text file with optional line range."""
    path = args.get("path", "").strip()
    if not path:
        raise ValueError("Missing required argument: path")
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {path}")

    start = int(args.get("start_line", 1))
    end = args.get("end_line")

    with open(path, encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    start_idx = max(0, start - 1)
    end_idx = int(end) if end is not None else len(lines)
    selected = lines[start_idx:end_idx]

    return "".join(selected)


def handle_diff_files(args: dict) -> str:
    """Show line-by-line diff between two text files."""
    import difflib

    path_a = args.get("path_a", "").strip()
    path_b = args.get("path_b", "").strip()
    if not path_a or not path_b:
        raise ValueError("Both path_a and path_b are required")

    with open(path_a, encoding="utf-8", errors="replace") as f:
        lines_a = f.readlines()
    with open(path_b, encoding="utf-8", errors="replace") as f:
        lines_b = f.readlines()

    diff = list(difflib.unified_diff(lines_a, lines_b, fromfile=path_a, tofile=path_b, lineterm=""))
    if not diff:
        return "文件内容相同，无差异。"
    return "\n".join(diff[:500])  # cap at 500 diff lines


# ──────────────────────────────────────────────────────────────────────────────
# MCP schema
# ──────────────────────────────────────────────────────────────────────────────

TOOLS = [
    {
        "name": "analyze_file",
        "description": "深度分析单个文件的元信息与结构：文件大小、MIME 类型、行数、编码方式、图片尺寸、压缩包内容等。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "文件的绝对路径"},
                "include_hash": {"type": "boolean", "description": "是否计算 SHA256 哈希值（较慢）", "default": False},
                "include_preview": {"type": "boolean", "description": "是否包含文本文件的前几行预览", "default": True},
                "preview_lines": {"type": "integer", "description": "预览行数，默认 10", "default": 10},
            },
            "required": ["path"],
        },
    },
    {
        "name": "batch_analyze",
        "description": "批量分析目录下的多个文件，返回每个文件的元信息摘要。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "directory": {"type": "string", "description": "目录的绝对路径"},
                "pattern": {"type": "string", "description": "文件匹配模式，如 '*.py' '*.png'，默认 '*'", "default": "*"},
                "max_files": {"type": "integer", "description": "最多分析的文件数，默认 50", "default": 50},
                "recursive": {"type": "boolean", "description": "是否递归子目录", "default": False},
            },
            "required": ["directory"],
        },
    },
    {
        "name": "read_text_file",
        "description": "读取文本文件的内容，支持指定起始/结束行范围，适合读取大文件的局部内容。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "文本文件的绝对路径"},
                "start_line": {"type": "integer", "description": "起始行号（从 1 开始），默认第 1 行", "default": 1},
                "end_line": {"type": "integer", "description": "结束行号（包含），默认读到文件末尾"},
            },
            "required": ["path"],
        },
    },
    {
        "name": "diff_files",
        "description": "对比两个文本文件的差异，以 unified diff 格式输出，方便了解文件改动。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path_a": {"type": "string", "description": "基准文件路径"},
                "path_b": {"type": "string", "description": "对比文件路径"},
            },
            "required": ["path_a", "path_b"],
        },
    },
]

TOOL_HANDLERS = {
    "analyze_file": handle_analyze_file,
    "batch_analyze": handle_batch_analyze,
    "read_text_file": handle_read_text,
    "diff_files": handle_diff_files,
}

# ──────────────────────────────────────────────────────────────────────────────
# Main loop
# ──────────────────────────────────────────────────────────────────────────────

def main() -> None:
    for raw in sys.stdin:
        raw = raw.strip()
        if not raw:
            continue
        try:
            req = json.loads(raw)
        except json.JSONDecodeError:
            continue

        req_id = req.get("id")
        method = req.get("method", "")
        params = req.get("params", {})

        try:
            if method == "initialize":
                ok(req_id, {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "mcp-fileanalyzer", "version": "1.0.0"},
                })
            elif method == "tools/list":
                ok(req_id, {"tools": TOOLS})
            elif method == "tools/call":
                tool_name = params.get("name", "")
                tool_args = params.get("arguments", {})
                handler = TOOL_HANDLERS.get(tool_name)
                if handler is None:
                    err(req_id, -32601, f"Unknown tool: {tool_name}")
                    continue
                result = handler(tool_args)
                if isinstance(result, str):
                    ok(req_id, {"content": [{"type": "text", "text": result}]})
                else:
                    ok(req_id, {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}]})
            elif method in ("notifications/initialized", "ping"):
                pass
            else:
                err(req_id, -32601, f"Method not found: {method}")
        except Exception as exc:
            err(req_id, -32000, f"{type(exc).__name__}: {exc}\n{traceback.format_exc()}")


if __name__ == "__main__":
    main()
