---
name: general-lit-review
description: >
  通用结构化文献综述技能。Reads a user's Zotero personal library (SQLite) and local PDF
  attachments to produce six-section structured literature reviews suitable for SCI writing.
  Triggers: literature review, Zotero, systematic review, gap analysis, cross-study
  comparison, research proposal, topic review, 【your research topic】.
---

# 通用文献综述技能（General Literature Review）

## 核心功能

读取用户的 Zotero 个人文献库（SQLite）和本地 PDF 附件，生成符合 SCI 写作规范的六段式结构化文献综述。

## 工作流

### Step 1 — 定位 Zotero 文献库

1. 询问用户 Zotero 数据目录（Windows 默认：`C:\Users\{用户名}\Zotero`）
2. 询问 Collection 名称（若未知，查询 SQLite 列出所有 Collections）
3. 打开 SQLite 数据库（优先主库；如被锁住，自动尝试 .sqlite.bak）

### Step 2 — 提取元数据

运行 `scripts/zotero_extract.py` 并传入 Collection ID → 输出 JSON（标题/作者/年份/期刊/DOI/摘要）。

**Zotero SQLite 关键表：**
- `collections`: collectionID, parentCollectionID, collectionName
- `collectionItems`: 映射 items 到 collections
- `items`: itemID, key, itemTypeID, dateAdded
- `itemData`: itemID → fieldID → valueID
- `itemDataValues`: valueID → 文本值
- `fields`: fieldID → fieldName
- `creators`: creatorID → firstName, lastName
- `itemAttachments`: itemID → storage 路径
- `itemTypes`: itemTypeID → typeName

### Step 3 — 提取 PDF（本地附件）

运行 `scripts/pdf_extract.py` 并传入 Zotero storage 目录 + 文献 JSON → 提取每篇 PDF 全文文本。

### Step 4 — 关键词数据提取

运行 `scripts/snippet_search.py` 并传入 PDF 文本 JSON → 输出每篇文章的结构化关键数据片段。

**通用搜索模式（请根据你的研究领域替换关键词）：**
- 核心概念A: `【关键词A】|【缩写A】|【相关术语】`
- 核心概念B: `【关键词B】|【缩写B】`
- 阈值/标准: `cut[ -]?off|threshold|≥\d+|【你的指标名称】`
- 方法/平台: `【检测平台名称】|【实验方法】`
- 队列规模: `n\s*=\s*\d+|N\s*=\s*\d+`
- 统计量: `【统计量名称】|p\s*[<>=]\s*[\d.]+|confidence interval`
- 机制/因素: `【机制关键词】|【影响因素】`

### Step 5 — 生成六段式综述

按以下顺序输出 Markdown：

1. **维度定义** — 6–8 个标准化对比维度；必须包含：核心指标定义、研究方法与平台、评判标准定义
2. **文献对照矩阵** — Markdown 表格，必需列：作者/年份、研究对象/条件、核心定义方法、研究方法、主要结果、结论相关性、研究局限性
3. **差异与异质性分析** — 分析不同定义工具/评分方法/阈值来源如何导致研究间结论差异
4. **共识与争议** — 学界一致结论（共识）与关键知识空白（争议/gap）
5. **研究建议** — 基于已识别 gap，2–3 个可执行的后续研究方向，含研究设计、预期产出
6. **参考文献列表** — 编号：引用 / 类型 / 关键贡献

### Step 6 — 保存至知识库（如需要）

使用 `ima-skill` 将综述保存至腾讯 IMA 知识库。见 `references/knowledge_save.md`。

## 重要约束

- PDF 提取失败时：仅使用摘要/元数据继续，标注"全文不可用"
- Zotero DB 被锁时：自动尝试备份文件
- 语言：匹配用户语言（中文 → 中文综述；英文 → 英文综述）
- 统计数据必须包含具体数值 + 置信区间 + P值（如适用），不可以仅写"显著/不显著"
- 大矩阵按主题分组（每表 ≤ 10 行）以保证可读性

## 配套资源

| 文件 | 用途 |
|------|------|
| `scripts/zotero_extract.py` | 从 Zotero SQLite 读取元数据 |
| `scripts/pdf_extract.py` | 从 Zotero storage 提取 PDF 文本 |
| `scripts/snippet_search.py` | 基于正则从 PDF 提取关键词片段 |
| `references/knowledge_save.md` | 如何将综述保存至 IMA 知识库 |
| `references/sci_writing_template.md` | 通用 SCI 综述写作模板与句式 |
