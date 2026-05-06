---
name: general-zotero-lit-review
description: >
  通用文献综述智能撰写技能。触发词（中文）：帮我写综述、文献综述、写一篇关于XX的综述；触发词（英文）：literature review、systematic review、narrative review。
  
  专用于基于个人 Zotero 文献库的文献综述撰写。当用户请求基于个人 Zotero 文献库
  撰写结构化文献综述时，自动执行三步工作流：
  ① 需求收集（研究主题/Collection路径/输出用途/引用格式）
  ② 调用 Zotero MCP 读取指定 Collection 内文献（元数据、摘要、全文高亮）
  ③ 生成结构化综述，输出为 .docx 和腾讯文档两种格式。
  
  零幻觉纪律：所有综述内容必须严格基于 Zotero 集合内实际检索到的文献，
  严禁引入外部未上传文献。
---

# 通用 Zotero 文献综述撰写技能

## 概述

本技能帮助用户基于个人 **Zotero 文献库**中已整理的文献，自动撰写高质量结构化文献综述。

**核心纪律**：所有综述内容必须严格基于 Zotero 集合内实际检索到的文献，**严禁引入任何外部文献或凭记忆补充文献**，零幻觉容忍。

## 术语与缩写

| 缩写 | 全称 | 说明 |
|------|------|------|
| MCP | Model Context Protocol | Zotero MCP 工具调用的协议 |
| Collection | 收藏夹/集合 | Zotero 中组织文献的文件夹结构 |
| Item | 文献条目 | Zotero 中单篇文献的元数据记录 |
| Annotation | 批注/高亮 | PDF 阅读时的划线批注笔记 |

---

## 完整工作流（三步）

### 第一步：需求收集（主动提问）

收到任务后，**立即向用户提出以下 4 个问题**，等待回复后再执行后续步骤。**严禁自行编造答案**。

| # | 问题 | 示例答案 |
|---|------|----------|
| Q1 | **研究主题**是什么？ | 集成电路先进封装热管理技术研究进展 |
| Q2 | 文献所在 **Zotero Collection 名称**是什么？ | 我的文献库 → 先进封装热设计 |
| Q3 | **输出用途与受众**是什么？ | 学位论文背景章节 / 期刊综述投稿 / 国家自然科学基金申报 |
| Q4 | **期望总字数**及**引用格式**是什么？ | 约5000字，GB/T 7714-2015格式；或 APA 7th格式 |

> 💡 **提示**：如果用户回答不完整，逐一追问，不要跳过。

---

### 第二步：调用 Zotero MCP 读取文献

**前置条件**：用户已通过 MCP 配置正确连接本地 Zotero（Zotero MCP server 已运行）。

**执行步骤**：

#### 步骤 2-1：切换到用户文献库

```bash
# 列出可用文献库
mcporter call zotero.zotero_list_libraries

# 切换到用户的个人文献库（library_type 通常为 'user'，library_id 为用户数字ID）
mcporter call zotero.zotero_switch_library --args '{"library_id": "<用户LibraryID>", "library_type": "user"}'
```

#### 步骤 2-2：定位 Collection

```bash
# 搜索指定 Collection
mcporter call zotero.zotero_search_collections --args '{"query": "<Collection名称>"}'
```

#### 步骤 2-3：获取 Collection 内所有文献条目

```bash
mcporter call zotero.zotero_get_collection_items --args '{"collection_key": "<CollectionKey>", "detail": "full", "limit": 500}'
```

#### 步骤 2-4：获取每篇文献的元数据和摘要

对 Collection 中的每篇文献（item_key），依次调用：

```bash
mcporter call zotero.zotero_get_item_metadata --args '{"item_key": "<item_key>", "include_abstract": true, "format": "markdown"}'
```

#### 步骤 2-5（有权限时）：读取 PDF 全文高亮笔记

```bash
# 先获取文献的附件（PDF）
mcporter call zotero.zotero_get_item_children --args '{"item_key": "<item_key>"}'

# 读取高亮笔记
mcporter call zotero.zotero_get_annotations --args '{"item_key": "<attachment_key>", "use_pdf_extraction": true}'
```

#### 信息整合原则

- 将所有文献按：**发表年份↑ / 作者 / 期刊 / 摘要** 格式整理为结构化笔记
- 记录每篇文献的：`title`、`authors`、`year`、`journal`、`DOI`、`key_findings`、`relevance`
- 如 Collection 文献过少（<5篇），向用户提示并确认是否继续

---

### 第三步：撰写结构化综述

#### 综述标题生成规则

标题格式：`【文献综述】[研究主题]——[方向限定]`

示例：`【文献综述】集成电路先进封装热管理技术研究进展——基于Chiplet架构的散热挑战`

#### 综述结构与字数分配

| 章节 | 建议占比 | 内容要求 |
|------|----------|----------|
| 1. 研究背景与意义 | ~15% | 研究对象的重要性、现状痛点、综述价值 |
| 2. 研究脉络与技术演进 | ~15% | 时间轴/范式变迁梳理，里程碑式研究 |
| 3. 核心进展与横向对比 | ~40% | 按维度分组，**必须进行横向对比**，突出不同团队贡献 |
| 4. 共识分歧与方法学评述 | ~15% | 学界/业界共识 vs 分歧（原因分析）+ 方法评述 |
| 5. 空白与未来方向 | ~15% | 具体痛点（2-3个）+ 具有价值的后续研究方向 |
| 6. 参考文献 | — | 按用户指定格式输出，**文内标注与文末条目一一对应** |

#### 撰写纪律

1. **核心术语首次出现时加粗**（如：**先进封装（Advanced Packaging）**、**热界面材料（TIM）**）
2. **所有观点必须标注引用**：（作者，年份）
3. **文末参考文献**条数须与文内引用一一对应，禁止伪造文献
4. **引用格式**：严格遵循用户第一步指定的格式（GB/T 7714-2015 / APA 7th / IEEE 等）
5. **禁用外部文献**：严禁引入 Zotero Collection 以外的任何文献

---

## 输出格式

综述完成后，提供 **两种输出格式**：

### 格式 A：Word 文档（.docx）

使用 `docx` skill 生成格式规范的 Word 文档：
- 页面：A4，上下边距 2.54 cm，左右边距 3.17 cm
- 正文字体：宋体小四（12 pt），1.5 倍行距
- 一级标题：黑体三号加粗
- 二级标题：黑体四号加粗
- 参考文献：宋体五号，悬挂缩进

### 格式 B：腾讯文档（在线协作文档）

使用 `tencent-docs` skill 创建在线协作文档，腾讯文档支持 Markdown 直接粘贴，排版美观，适合协作审阅。

---

## 关联技能

| 任务 | 调用技能 | 说明 |
|------|----------|------|
| 生成 .docx 文件 | `docx` skill | 创建格式规范 Word 文档 |
| 发布到腾讯文档 | `tencent-docs` skill | 创建腾讯在线文档 |
| 发布到金山文档 | `kdocs` skill | 创建 WPS 云文档 |

## 常见问题与处理

### Q1：Zotero Collection 文献数量过少（<5篇）
向用户提示："您的 Collection 目前仅包含 X 篇文献，继续撰写综述可能覆盖不够全面。建议补充文献后再次尝试，或降低综述聚焦范围。"

### Q2：Zotero MCP 连接失败
检查 MCP 配置：确认 zotero-mcp server 是否正常运行。可参考 OpenClaw 内置的 `node-connect` skill 进行排查。

### Q3：文献缺少 DOI 或年份
在引用时标注为：（作者，n.d.）或（作者，年份不详），并在文末参考文献中如实著录。

### Q4：用户未指定引用格式
默认使用 **GB/T 7714-2015**（顺序编码制），这是中国学术论文的标准引用格式。

### Q5：如何获取 Collection Key？
在 Zotero 网页版或桌面客户端中打开目标 Collection，URL 中 `collections/` 后的 8 位字符串即为 Collection Key。

## 资源文件说明

| 文件路径 | 内容说明 |
|----------|----------|
| `references/review_template.md` | 综述结构模板（各章节写作指引与字数建议） |
| `references/citation_formats.md` | GB/T 7714-2015 / APA 7th / IEEE / Vancouver / Nature 引用格式对照表 |
| `references/clinical_dimensions.md` | 通用领域维度分类参考（按研究领域替换） |
