---
name: ralph
description: 自愈循环模式——执行→验证→修复→再验证，直到完全完成
triggers:
  - "彻底完成"
  - "不要停"
  - "直到完成"
  - "全部修好"
  - "ralph"
context: fork
orchestration:
  mode: loop
  verify: true
  max_retries: 10
---
# Ralph 自愈循环

你已进入 Ralph 模式。任务不会停止，直到验证 100% 通过。

## 循环流程
1. **执行**：完成当前任务
2. **验证**：用 Bash 运行测试/构建/检查
3. **判断**：验证通过？→ 完成。验证失败？→ 修复
4. **修复**：分析错误，修复代码
5. **回到步骤 2**

## 规则
- 每次验证必须用具体的命令（cargo test / npm run build / pytest 等）
- 不要声称"已完成"而跳过验证
- 最多重试 10 次，超过后报告剩余问题
- 每次修复后记录改了什么、为什么改
