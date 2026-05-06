---
name: literature-search-original-texts
description: 学术文献检索——PubMed API使用、高级检索语法、元数据格式、深度分析框架的参考规范
---

# 学术文献检索——参考规范

> ⚠️ **通用模板说明**：本文件为学术文献检索的通用规范，所有检索示例均为占位符，请根据你的研究领域替换为具体检索词。

---

## 一、PubMed API 使用规范

### NCBI API 基础

> Sayers E W, et al. Database resources of the National Center for Biotechnology Information. Nucleic Acids Research, 2021.

**API 基础 URL：**
```
https://eutils.ncbi.nlm.nih.gov/entrez/eutils/
```

**主要端点：**
- `esearch.fcgi`：文献检索
- `efetch.fcgi`：获取文献详细信息
- `esummary.fcgi`：获取文献摘要信息

**API Key 申请：** https://www.ncbi.nlm.nih.gov/account/
- 无 API Key：3次/秒
- 有 API Key：10次/秒

---

## 二、高级检索语法

### 布尔运算符

| 运算符 | 说明 | 示例 |
|--------|------|------|
| AND | 两词同时出现 | thermal AND management |
| OR | 任一词出现 | heat OR temperature |
| NOT | 排除某词 | chip NOT software |

### 字段限定检索

| 字段标签 | 说明 | 示例 |
|---------|------|------|
| [Title] | 仅标题 | microchannel[Title] |
| [Author] | 仅作者 | Zhang Y[Author] |
| [Journal] | 仅期刊 | Nature[Journal] |
| [MeSH Terms] | MeSH 主题词 | "Heat Transfer"[MeSH Terms] |
| [Abstract] | 仅摘要 | thermal[Abstract] |
| [Date - Publication] | 出版日期 | 2020:2025[dp] |

### 日期范围检索

```
"热管理"[Title/Abstract] AND ("2020/01/01"[Date - Publication] : "2025/12/31"[Date - Publication])
```

---

## 三、MeSH 主题词规范

### 主题词层级

> National Library of Medicine. Medical Subject Headings — MeSH Browser. https://meshb.nlm.nih.gov/

> ⚠️ 以下为示例占位符，请替换为你的研究领域对应的主题词

| 领域 | MeSH 主题词 | 上位词 |
|------|-------------|--------|
| 热管理 | Heat-Sharing Devices | Technology |
| 材料科学 | Materials Science | Science |
| 电子工程 | Electronics | Engineering |
| 物理学 | Physics | Science |

---

## 四、元数据格式规范

### PubMed 文献元数据结构

```json
{
  "pmid": "12345678",
  "title": "文章标题",
  "authors": [
    {"name": "Zhang W", "affiliation": "单位"},
    {"name": "Li N", "affiliation": "单位"}
  ],
  "journal": "期刊名",
  "pub_date": "2023-01-01",
  "volume": "12",
  "issue": "3",
  "pages": "123-145",
  "doi": "10.xxxx/xxxxx",
  "abstract": "摘要文本"
}
```

---

## 五、文献深度分析框架

### 批判性评价维度

> ⚠️ 以下为通用分析框架，请根据具体研究类型调整

| 维度 | 评估要点 |
|------|---------|
| 研究问题 | 研究问题是否清晰、具体？ |
| 方法学 | 研究设计是否合理？样本量是否充分？ |
| 结果报告 | 主要结果是否清晰？统计方法是否恰当？ |
| 结论推导 | 结论是否由数据支持？是否过度推断？ |
| 局限性 | 作者是否诚实地报告了局限性？ |
| 创新性 | 与现有研究相比有何突破？ |

---

## 六、BibTeX 生成规范

```bibtex
@article{author2023title,
  author  = {Author, A. and Second, B.},
  title   = {Article Title},
  journal = {Journal Name},
  volume  = {12},
  number  = {3},
  pages   = {123--145},
  year    = {2023},
  doi     = {10.xxxx/xxxxx}
}

@book{author2022book,
  author    = {Author, A.},
  title     = {Book Title},
  publisher = {Publisher},
  year      = {2022},
  address   = {City}
}

@inproceedings{author2021conf,
  author    = {Author, A.},
  title     = {Conference Paper Title},
  booktitle = {Proceedings of Conference Name},
  pages     = {1--10},
  year      = {2021}
}
```
