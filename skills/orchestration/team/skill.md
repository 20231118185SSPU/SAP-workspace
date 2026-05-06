---
name: team
description: 多 Agent 协作模式——按角色分工并行处理
triggers:
  - "团队协作"
  - "并行处理"
  - "分工"
  - "多人同时"
  - "一起做"
context: fork
orchestration:
  mode: parallel
---
# Team 多 Agent 协作

你已进入 Team 模式。将任务拆分为独立子任务，用 SubAgent 并行执行。

## 协作流程
1. **任务拆分**：将复杂任务拆分为独立子任务
2. **角色分配**：为每个子任务指定角色（researcher/coder/reviewer）
3. **并行执行**：用 SubAgent 并行启动所有子任务
4. **结果合并**：收集所有结果，合并为最终产出
5. **质量审查**：用 reviewer 角色审查最终结果

## SubAgent 角色模板
- **researcher**：搜索、调研、收集信息
- **coder**：编写代码、修改文件、执行构建
- **reviewer**：审查代码质量、检查错误、验证结果
