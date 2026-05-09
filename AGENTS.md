<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-05-09 | Updated: 2026-05-09 -->

# workspace/

## Purpose

Agent 运行时环境目录。包含已安装的技能包、MCP 辅助脚本、开发文档、模型配置等。sa 后端在运行时扫描此目录以发现技能和配置。

## Key Files

| File | Description |
|------|-------------|
| `README.md` | workspace 说明文档 |

## Subdirectories

| Directory | Purpose |
|-----------|---------|
| `skills/` | 已安装的 SKILL.md 技能包（见 `skills/AGENTS.md`） |
| `scripts/` | MCP 辅助脚本（见 `scripts/AGENTS.md`） |
| `docs/` | 开发文档与参考（见 `docs/AGENTS.md`） |
| `models/` | 模型配置 |

## For AI Agents

### Working In This Directory
- `skills/` 下的技能为第三方安装，不要修改
- `scripts/` 下的 Python 脚本是 MCP 工具辅助
- `docs/` 包含开发参考文档，为只读

### Common Patterns
- 技能格式：每个技能一个目录，包含 SKILL.md
- 技能在运行时被 sa 后端热发现，修改后无需重启

## Dependencies

### Internal
- `sa/` 后端 — 运行时扫描此目录发现技能和配置

<!-- MANUAL: -->
