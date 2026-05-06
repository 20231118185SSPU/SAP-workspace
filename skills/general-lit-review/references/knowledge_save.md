# 综述保存至知识库流程（通用版）

> ⚠️ **通用模板说明**：本文档为领域通用版。上传标签请替换为你所在研究领域的关键词。

## 工具

使用 `ima-skill`（IMA OpenAPI 技能）将结构化综述保存至腾讯 IMA 知识库。

## 操作步骤

### 1. 确定知识库空间

- 综述以 Markdown 格式保存本地文件（`review_output.md`）
- 或直接在当前对话中输出，用户手动复制粘贴至 IMA 知识库

### 2. 编程上传（进阶）

参考 `ima-skill` 的 `notes_create` 或 `knowledge_upload` 工具：
- 调用 `openclaw mcp tools IMA` 相关工具
- 上传格式：`review_output.md`
- 标签建议：`【你的研究领域】`、`【核心主题】`、`【关键技术/方法】`、`文献综述`、`Zotero`

### 3. 文件命名建议

```
{主题缩写}_{日期}.md
例: Thermal_IC_Packaging_Review_20260418.md
```

### 4. 知识库元数据（上传时标注）

在文件开头 YAML frontmatter 标注：

```yaml
---
title: 【研究主题】文献综述
topic: 【你的研究领域】
keywords: [【关键词1】, 【关键词2】, 【关键词3】, 文献综述, Zotero]
date: YYYY-MM-DD
collection: 【Zotero Collection 名称】
---
```
