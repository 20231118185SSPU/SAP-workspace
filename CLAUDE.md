# workspace/

Agent 运行时环境。sa 后端运行时扫描此目录发现技能和配置。

## Structure

- `skills/` — 已安装的 SKILL.md 技能包（第三方，不要修改）
- `scripts/` — MCP 辅助脚本（Python）
- `docs/` — 开发文档与参考
- `models/` — 模型配置（resolve_map.json）

## Gotchas

- `skills/` 下的技能为第三方安装，不要修改
- 技能在运行时被 sa 后端热发现，修改后无需重启
- 技能格式：每个目录包含 SKILL.md
