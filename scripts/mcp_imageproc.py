#!/usr/bin/env python3
"""
mcp_imageproc.py - Image Processing MCP Server for SA
Provides image manipulation tools: resize, convert, thumbnail, base64 encode/decode,
color analysis, and basic image statistics.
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

try:
    from PIL import Image, ImageFilter, ImageEnhance, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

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


def _require_pil() -> None:
    if not PIL_AVAILABLE:
        raise RuntimeError("Pillow is not available. Install with: pip install Pillow")


def _resolve_output(input_path: str, output_path: str | None, suffix: str, ext: str | None = None) -> str:
    if output_path:
        return output_path
    p = Path(input_path)
    new_ext = ext or p.suffix
    return str(p.parent / f"{p.stem}{suffix}{new_ext}")


# ──────────────────────────────────────────────────────────────────────────────
# Tool handlers
# ──────────────────────────────────────────────────────────────────────────────

def handle_resize_image(args: dict) -> dict:
    """Resize an image to specified dimensions or by scale factor."""
    _require_pil()
    path = args.get("path", "").strip()
    if not path:
        raise ValueError("Missing required argument: path")
    if not Path(path).exists():
        raise FileNotFoundError(f"File not found: {path}")

    width = args.get("width")
    height = args.get("height")
    scale = args.get("scale")
    keep_aspect = bool(args.get("keep_aspect_ratio", True))
    output_path = args.get("output_path")

    img = Image.open(path)
    orig_w, orig_h = img.size

    if scale is not None:
        new_w = int(orig_w * float(scale))
        new_h = int(orig_h * float(scale))
    elif width and height:
        new_w, new_h = int(width), int(height)
    elif width:
        new_w = int(width)
        new_h = int(orig_h * new_w / orig_w) if keep_aspect else orig_h
    elif height:
        new_h = int(height)
        new_w = int(orig_w * new_h / orig_h) if keep_aspect else orig_w
    else:
        raise ValueError("Provide width, height, or scale")

    resized = img.resize((new_w, new_h), Image.LANCZOS)
    out = _resolve_output(path, output_path, f"_resized_{new_w}x{new_h}")
    resized.save(out)

    return {
        "original_size": {"width": orig_w, "height": orig_h},
        "new_size": {"width": new_w, "height": new_h},
        "output_path": out,
    }


def handle_convert_format(args: dict) -> dict:
    """Convert an image to a different format."""
    _require_pil()
    path = args.get("path", "").strip()
    target_format = args.get("format", "").upper().strip()

    if not path:
        raise ValueError("Missing required argument: path")
    if not target_format:
        raise ValueError("Missing required argument: format (e.g. 'PNG', 'JPEG', 'WEBP', 'BMP')")
    if not Path(path).exists():
        raise FileNotFoundError(f"File not found: {path}")

    fmt_ext_map = {
        "JPEG": ".jpg", "JPG": ".jpg", "PNG": ".png",
        "WEBP": ".webp", "BMP": ".bmp", "GIF": ".gif",
        "TIFF": ".tiff", "ICO": ".ico",
    }
    ext = fmt_ext_map.get(target_format, f".{target_format.lower()}")
    output_path = args.get("output_path") or _resolve_output(path, None, "", ext)

    img = Image.open(path)

    # JPEG doesn't support transparency; convert to RGB
    if target_format in ("JPEG", "JPG") and img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGB")

    quality = int(args.get("quality", 92))
    save_kwargs: dict = {}
    if target_format in ("JPEG", "JPG"):
        save_kwargs["quality"] = quality
        save_kwargs["optimize"] = True
    elif target_format == "WEBP":
        save_kwargs["quality"] = quality

    img.save(output_path, format=target_format if target_format != "JPG" else "JPEG", **save_kwargs)

    return {
        "input_format": img.format or Path(path).suffix.lstrip(".").upper(),
        "output_format": target_format,
        "output_path": output_path,
        "size_bytes": Path(output_path).stat().st_size,
    }


def handle_create_thumbnail(args: dict) -> dict:
    """Create a thumbnail of an image."""
    _require_pil()
    path = args.get("path", "").strip()
    max_size = int(args.get("max_size", 256))

    if not path:
        raise ValueError("Missing required argument: path")
    if not Path(path).exists():
        raise FileNotFoundError(f"File not found: {path}")

    output_path = args.get("output_path") or _resolve_output(path, None, f"_thumb{max_size}")

    img = Image.open(path)
    orig_size = img.size
    img.thumbnail((max_size, max_size), Image.LANCZOS)
    img.save(output_path)

    return {
        "original_size": {"width": orig_size[0], "height": orig_size[1]},
        "thumbnail_size": {"width": img.size[0], "height": img.size[1]},
        "output_path": output_path,
    }


def handle_image_to_base64(args: dict) -> dict:
    """Encode an image file as base64 data URL."""
    path = args.get("path", "").strip()
    if not path:
        raise ValueError("Missing required argument: path")
    if not Path(path).exists():
        raise FileNotFoundError(f"File not found: {path}")

    import mimetypes
    mime, _ = mimetypes.guess_type(path)
    mime = mime or "image/png"

    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()

    include_data_url = bool(args.get("include_data_url", True))
    result: dict = {
        "mime_type": mime,
        "base64": b64,
        "size_bytes": Path(path).stat().st_size,
        "base64_length": len(b64),
    }
    if include_data_url:
        result["data_url"] = f"data:{mime};base64,{b64}"

    return result


def handle_base64_to_image(args: dict) -> dict:
    """Decode a base64 string or data URL and save as image file."""
    data = args.get("base64", "").strip()
    if not data:
        raise ValueError("Missing required argument: base64")

    # Strip data URL prefix if present
    if data.startswith("data:"):
        header, data = data.split(",", 1)
    else:
        header = ""

    output_path = args.get("output_path", "")
    if not output_path:
        raise ValueError("Missing required argument: output_path")

    raw = base64.b64decode(data)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "wb") as f:
        f.write(raw)

    return {
        "output_path": output_path,
        "size_bytes": len(raw),
    }


def handle_get_image_info(args: dict) -> dict:
    """Get detailed information about an image."""
    _require_pil()
    path = args.get("path", "").strip()
    if not path:
        raise ValueError("Missing required argument: path")
    if not Path(path).exists():
        raise FileNotFoundError(f"File not found: {path}")

    img = Image.open(path)
    info: dict = {
        "format": img.format,
        "mode": img.mode,
        "width": img.width,
        "height": img.height,
        "aspect_ratio": round(img.width / img.height, 3) if img.height else None,
        "total_pixels": img.width * img.height,
        "file_size_bytes": Path(path).stat().st_size,
        "has_transparency": img.mode in ("RGBA", "LA", "P"),
    }

    # Color stats for small/medium images
    if args.get("include_color_stats", False) and img.width * img.height <= 4_000_000:
        rgb = img.convert("RGB")
        pixels = list(rgb.getdata())
        n = len(pixels)
        avg_r = sum(p[0] for p in pixels) // n
        avg_g = sum(p[1] for p in pixels) // n
        avg_b = sum(p[2] for p in pixels) // n
        info["avg_color_rgb"] = [avg_r, avg_g, avg_b]
        info["avg_color_hex"] = f"#{avg_r:02x}{avg_g:02x}{avg_b:02x}"

    return info


def handle_apply_filter(args: dict) -> dict:
    """Apply a simple image filter."""
    _require_pil()
    path = args.get("path", "").strip()
    filter_name = args.get("filter", "").lower()

    if not path:
        raise ValueError("Missing required argument: path")
    if not filter_name:
        raise ValueError("Missing required argument: filter (blur/sharpen/edge/grayscale/brightness/contrast)")
    if not Path(path).exists():
        raise FileNotFoundError(f"File not found: {path}")

    output_path = args.get("output_path") or _resolve_output(path, None, f"_{filter_name}")
    img = Image.open(path)
    factor = float(args.get("factor", 1.5))

    filter_map = {
        "blur": lambda i: i.filter(ImageFilter.GaussianBlur(radius=factor)),
        "sharpen": lambda i: i.filter(ImageFilter.SHARPEN),
        "edge": lambda i: i.filter(ImageFilter.FIND_EDGES),
        "grayscale": lambda i: i.convert("L").convert("RGB"),
        "brightness": lambda i: ImageEnhance.Brightness(i).enhance(factor),
        "contrast": lambda i: ImageEnhance.Contrast(i).enhance(factor),
        "color": lambda i: ImageEnhance.Color(i).enhance(factor),
    }

    fn = filter_map.get(filter_name)
    if fn is None:
        raise ValueError(f"Unknown filter '{filter_name}'. Available: {', '.join(filter_map)}")

    result_img = fn(img)
    result_img.save(output_path)

    return {
        "filter_applied": filter_name,
        "factor": factor if filter_name not in ("sharpen", "edge", "grayscale") else None,
        "output_path": output_path,
    }


# ──────────────────────────────────────────────────────────────────────────────
# MCP schema
# ──────────────────────────────────────────────────────────────────────────────

TOOLS = [
    {
        "name": "resize_image",
        "description": "调整图片尺寸，支持指定宽高或缩放比例，可保持宽高比。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "图片文件绝对路径"},
                "width": {"type": "integer", "description": "目标宽度（像素）"},
                "height": {"type": "integer", "description": "目标高度（像素）"},
                "scale": {"type": "number", "description": "缩放比例，如 0.5 表示缩小一半"},
                "keep_aspect_ratio": {"type": "boolean", "default": True, "description": "是否保持宽高比"},
                "output_path": {"type": "string", "description": "输出路径，默认在原文件旁边生成"},
            },
            "required": ["path"],
        },
    },
    {
        "name": "convert_image_format",
        "description": "将图片转换为其他格式（PNG/JPEG/WEBP/BMP/GIF 等）。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "输入图片路径"},
                "format": {"type": "string", "description": "目标格式，如 'PNG' 'JPEG' 'WEBP' 'BMP'"},
                "quality": {"type": "integer", "description": "JPEG/WEBP 质量（1-100），默认 92", "default": 92},
                "output_path": {"type": "string", "description": "输出路径，默认自动生成"},
            },
            "required": ["path", "format"],
        },
    },
    {
        "name": "create_thumbnail",
        "description": "生成图片的缩略图，保持宽高比，最大边不超过指定尺寸。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "图片文件绝对路径"},
                "max_size": {"type": "integer", "description": "缩略图最大边长（像素），默认 256", "default": 256},
                "output_path": {"type": "string", "description": "输出路径，默认自动生成"},
            },
            "required": ["path"],
        },
    },
    {
        "name": "image_to_base64",
        "description": "将图片文件编码为 base64 字符串或 data URL，用于在文本中嵌入图片。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "图片文件绝对路径"},
                "include_data_url": {"type": "boolean", "description": "是否同时返回完整 data URL", "default": True},
            },
            "required": ["path"],
        },
    },
    {
        "name": "base64_to_image",
        "description": "将 base64 字符串或 data URL 解码并保存为图片文件。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "base64": {"type": "string", "description": "base64 字符串或 data URL"},
                "output_path": {"type": "string", "description": "保存路径（绝对路径）"},
            },
            "required": ["base64", "output_path"],
        },
    },
    {
        "name": "get_image_info",
        "description": "获取图片的详细信息：格式、尺寸、色彩模式、是否有透明通道等。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "图片文件绝对路径"},
                "include_color_stats": {"type": "boolean", "description": "是否计算平均颜色统计（稍慢）", "default": False},
            },
            "required": ["path"],
        },
    },
    {
        "name": "apply_image_filter",
        "description": "对图片应用简单滤镜：blur(模糊)、sharpen(锐化)、edge(边缘检测)、grayscale(灰度)、brightness(亮度)、contrast(对比度)、color(饱和度)。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "图片文件绝对路径"},
                "filter": {
                    "type": "string",
                    "enum": ["blur", "sharpen", "edge", "grayscale", "brightness", "contrast", "color"],
                    "description": "滤镜类型",
                },
                "factor": {"type": "number", "description": "强度因子（blur=半径, brightness/contrast/color=倍数）", "default": 1.5},
                "output_path": {"type": "string", "description": "输出路径，默认自动生成"},
            },
            "required": ["path", "filter"],
        },
    },
]

TOOL_HANDLERS = {
    "resize_image": handle_resize_image,
    "convert_image_format": handle_convert_format,
    "create_thumbnail": handle_create_thumbnail,
    "image_to_base64": handle_image_to_base64,
    "base64_to_image": handle_base64_to_image,
    "get_image_info": handle_get_image_info,
    "apply_image_filter": handle_apply_filter,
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
                    "serverInfo": {"name": "mcp-imageproc", "version": "1.0.0"},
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
