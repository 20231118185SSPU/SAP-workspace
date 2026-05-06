#!/usr/bin/env python3
"""
mcp_ocr.py - OCR MCP Server for SA
Provides OCR tools via Tesseract and Ollama Vision.
MCP stdio transport (JSON-RPC 2.0).
"""

import json
import sys
import os
import base64
import traceback
from pathlib import Path
from typing import Any

# Force UTF-8 on stdout/stderr to avoid GBK encoding issues on Windows.
# Rust's BufReader::lines() expects valid UTF-8 from MCP child process stdout.
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ── Tesseract OCR ──────────────────────────────────────────────────────────────
TESSERACT_CMD = r"E:\Tesseract-OCR\tesseract.exe"
TESSDATA_PREFIX = r"E:\Tesseract-OCR\tessdata"

try:
    import pytesseract
    from PIL import Image

    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD
    os.environ["TESSDATA_PREFIX"] = TESSDATA_PREFIX
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

# ── Ollama Vision ──────────────────────────────────────────────────────────────
try:
    import requests

    OLLAMA_BASE = "http://127.0.0.1:11434"
    OLLAMA_VISION_MODEL = "llava"
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False

# ──────────────────────────────────────────────────────────────────────────────
# MCP Protocol helpers
# ──────────────────────────────────────────────────────────────────────────────

def send(obj: dict) -> None:
    line = json.dumps(obj, ensure_ascii=False)
    sys.stdout.write(line + "\n")
    sys.stdout.flush()


def ok(req_id: Any, result: Any) -> None:
    send({"jsonrpc": "2.0", "id": req_id, "result": result})


def err(req_id: Any, code: int, message: str) -> None:
    send({"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}})


# ──────────────────────────────────────────────────────────────────────────────
# OCR implementations
# ──────────────────────────────────────────────────────────────────────────────

def _tesseract_ocr(image_path: str, lang: str = "chi_sim+eng") -> str:
    if not TESSERACT_AVAILABLE:
        raise RuntimeError("pytesseract / Pillow not available")
    img = Image.open(image_path)
    return pytesseract.image_to_string(img, lang=lang)


def _ollama_vision(image_path: str, prompt: str = "请识别并输出图片中的所有文字，保持原有格式。") -> str:
    if not OLLAMA_AVAILABLE:
        raise RuntimeError("requests package not available")
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    payload = {
        "model": OLLAMA_VISION_MODEL,
        "prompt": prompt,
        "images": [b64],
        "stream": False,
    }
    resp = requests.post(f"{OLLAMA_BASE}/api/generate", json=payload, timeout=120)
    resp.raise_for_status()
    return resp.json().get("response", "")


def _ocr_pdf(pdf_path: str, lang: str = "chi_sim+eng", max_pages: int = 10) -> str:
    """OCR a PDF by converting pages to images first."""
    try:
        from pdf2image import convert_from_path
    except ImportError:
        raise RuntimeError("pdf2image not available. Install with: pip install pdf2image")

    if not TESSERACT_AVAILABLE:
        raise RuntimeError("pytesseract / Pillow not available")

    images = convert_from_path(pdf_path, dpi=200, last_page=max_pages)
    results = []
    for i, img in enumerate(images, 1):
        text = pytesseract.image_to_string(img, lang=lang)
        if text.strip():
            results.append(f"[第 {i} 页]\n{text.strip()}")
    return "\n\n".join(results) if results else "(未识别到文字)"


# ──────────────────────────────────────────────────────────────────────────────
# Tool handlers
# ──────────────────────────────────────────────────────────────────────────────

def handle_ocr_image(args: dict) -> str:
    """Tesseract OCR on an image file."""
    path = args.get("path", "").strip()
    lang = args.get("lang", "chi_sim+eng")
    engine = args.get("engine", "tesseract")  # "tesseract" | "ollama" | "auto"

    if not path:
        raise ValueError("Missing required argument: path")
    if not Path(path).exists():
        raise FileNotFoundError(f"File not found: {path}")

    if engine == "ollama":
        text = _ollama_vision(path, args.get("prompt", "请识别并输出图片中的所有文字，保持原有格式。"))
    elif engine == "auto":
        # Try Tesseract first, fallback to Ollama
        try:
            text = _tesseract_ocr(path, lang)
            if not text.strip() and OLLAMA_AVAILABLE:
                text = _ollama_vision(path)
        except Exception:
            text = _ollama_vision(path)
    else:
        text = _tesseract_ocr(path, lang)

    return text.strip() or "(未识别到文字)"


def handle_ocr_pdf(args: dict) -> str:
    """OCR a PDF document page by page."""
    path = args.get("path", "").strip()
    lang = args.get("lang", "chi_sim+eng")
    max_pages = int(args.get("max_pages", 10))

    if not path:
        raise ValueError("Missing required argument: path")
    if not Path(path).exists():
        raise FileNotFoundError(f"File not found: {path}")

    return _ocr_pdf(path, lang, max_pages)


def handle_ollama_vision_analyze(args: dict) -> str:
    """Use Ollama Vision model to analyze an image with a custom prompt."""
    path = args.get("path", "").strip()
    prompt = args.get("prompt", "请详细描述这张图片的内容。")

    if not path:
        raise ValueError("Missing required argument: path")
    if not Path(path).exists():
        raise FileNotFoundError(f"File not found: {path}")

    return _ollama_vision(path, prompt)


def handle_check_status(_args: dict) -> dict:
    """Return availability status of OCR engines."""
    return {
        "tesseract": {
            "available": TESSERACT_AVAILABLE,
            "executable": TESSERACT_CMD,
            "tessdata": TESSDATA_PREFIX,
        },
        "ollama": {
            "available": OLLAMA_AVAILABLE,
            "base_url": OLLAMA_BASE if OLLAMA_AVAILABLE else None,
            "model": OLLAMA_VISION_MODEL if OLLAMA_AVAILABLE else None,
        },
    }


# ──────────────────────────────────────────────────────────────────────────────
# MCP schema
# ──────────────────────────────────────────────────────────────────────────────

TOOLS = [
    {
        "name": "ocr_image",
        "description": "对图片文件进行 OCR 文字识别，支持中英文，可选 Tesseract 或 Ollama Vision 引擎。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "图片文件的绝对路径（支持 png/jpg/bmp/tiff 等）"},
                "lang": {"type": "string", "description": "Tesseract 语言代码，默认 chi_sim+eng", "default": "chi_sim+eng"},
                "engine": {
                    "type": "string",
                    "enum": ["tesseract", "ollama", "auto"],
                    "description": "OCR 引擎选择：tesseract(快速准确)、ollama(理解力强)、auto(自动回退)",
                    "default": "auto",
                },
                "prompt": {"type": "string", "description": "仅 ollama 引擎有效：给 Vision 模型的提示词"},
            },
            "required": ["path"],
        },
    },
    {
        "name": "ocr_pdf",
        "description": "对 PDF 文件逐页进行 OCR 文字识别，适合扫描版 PDF。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "PDF 文件的绝对路径"},
                "lang": {"type": "string", "description": "Tesseract 语言代码，默认 chi_sim+eng", "default": "chi_sim+eng"},
                "max_pages": {"type": "integer", "description": "最多识别的页数，默认 10", "default": 10},
            },
            "required": ["path"],
        },
    },
    {
        "name": "ollama_vision_analyze",
        "description": "使用本地 Ollama llava 视觉模型分析图片内容，支持自定义提示词，适合图表理解、内容描述等复杂任务。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "图片文件的绝对路径"},
                "prompt": {"type": "string", "description": "给 Vision 模型的提示词，默认为'请详细描述这张图片的内容。'"},
            },
            "required": ["path"],
        },
    },
    {
        "name": "ocr_status",
        "description": "检查 Tesseract 和 Ollama Vision OCR 引擎的可用状态。",
        "inputSchema": {
            "type": "object",
            "properties": {},
        },
    },
]

TOOL_HANDLERS = {
    "ocr_image": handle_ocr_image,
    "ocr_pdf": handle_ocr_pdf,
    "ollama_vision_analyze": handle_ollama_vision_analyze,
    "ocr_status": handle_check_status,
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
                    "serverInfo": {"name": "mcp-ocr", "version": "1.0.0"},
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
                pass  # fire-and-forget
            else:
                err(req_id, -32601, f"Method not found: {method}")
        except Exception as exc:
            err(req_id, -32000, f"{type(exc).__name__}: {exc}\n{traceback.format_exc()}")


if __name__ == "__main__":
    main()
