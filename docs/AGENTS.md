<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-05-08 | Updated: 2026-05-08 -->

# docs

## Purpose

存放项目调查报告与分析文档。包含对 ContextBar、MemoryPanel、记忆系统等子系统的深度分析，用于指导后续开发和架构决策。

## Key Files

| File | Description |
|------|-------------|
| `contextbar-investigation-report.md` | ContextBar 组件调查报告 |
| `memory-panel-auto-update-investigation.md` | MemoryPanel 自动更新问题调查 |
| `sa-memory-system-capabilities-analysis.md` | SA 记忆系统能力分析 |

## Subdirectories

无。

## For AI Agents

### Working In This Directory
- 本目录文档为只读参考，记录已完成的调查结论
- 新增调查报告时遵循现有文件的命名规范：`{topic}-investigation-report.md` 或 `{topic}-analysis.md`
- 修改现有报告前确认结论是否仍然有效（代码可能已变更）

### Testing Requirements
- 无需测试。本目录仅包含文档。

### Common Patterns
- 报告格式：问题描述 → 调查过程 → 根因分析 → 结论/建议
- 文档引用代码路径时使用相对于项目根目录的路径（如 `sa/crates/sa-core/src/memory_store.rs`）

## Dependencies

### Internal
- 无代码依赖。报告引用 `sa/`、`WebUI/`、`workspace/` 的源码作为分析对象。

### External
- 无。

<!-- MANUAL: -->
