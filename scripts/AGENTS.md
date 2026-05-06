<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-05-06 | Updated: 2026-05-06 -->

# scripts/

## Purpose

MCP 辅助脚本集合。提供 OCR、文件分析、图片处理等 Python 能力，通过 MCP 协议暴露给 SA Agent。

## Key Files

| File | Description |
|------|-------------|
| `mcp_ocr.py` | OCR 文字识别服务 |
| `mcp_fileanalyzer.py` | 文件分析服务 |
| `mcp_imageproc.py` | 图片处理服务 |
| `model_resolver.py` | 模型路由解析器 |

## For AI Agents

### Working In This Directory
- Python 脚本，依赖见各文件顶部 import
- 通过 MCP stdio 传输被 sa-core 的 mcp_client 调用
- 工具名格式：`mcp__<server>__<tool>`

<!-- MANUAL: -->
