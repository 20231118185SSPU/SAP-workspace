# General Academic Literature Search

通用学术文献检索工具 - 融合 PubMed/Web of Science 检索、论文分析与文献综述能力。

适用于所有学科：理工科、工程、材料、生物、化学、物理、计算机等。

## 功能特性

### 🔍 文献检索
- 关键词搜索（支持布尔运算、MeSH 术语）
- 高级过滤（作者、期刊、日期、文章类型）
- 元数据获取（标题、摘要、作者、期刊、DOI 等）
- 多数据库支持（PubMed、Web of Science 补充）

### 📊 论文分析
- 深度分析框架（背景、方法、结果、局限性）
- 证据等级评估
- 偏倚风险分析

### 📥 导出功能
- 多格式输出（Console、JSON、Markdown、表格）
- BibTeX 引用生成
- PDF 下载（开放获取文章）

### 📝 综述辅助
- 系统性文献检索工作流
- 段落反向溯源引用
- 最新进展追踪

## 安装

```bash
# 安装依赖
pip install -r requirements.txt

# 验证安装
python pubmed_search.py --help
```

## 使用示例

```bash
# 关键词搜索
python pubmed_search.py search --keywords "thermal management microchannel" --results 10

# 高级搜索
python pubmed_search.py search \
  --term "heat transfer" \
  --author "Zhang" \
  --journal "International Journal of Heat and Mass Transfer" \
  --start-date "2020/01/01" \
  --end-date "2025/12/31"

# 按文章类型过滤
python pubmed_search.py search \
  --keywords "machine learning materials" \
  --article-type "Review" \
  --results 20

# 获取元数据
python pubmed_search.py metadata --pmid 12345678

# 深度分析
python pubmed_search.py analyze --pmid 12345678 --output analysis.md

# 下载 PDF
python pubmed_search.py download --pmid 12345678 --output-dir ./papers/

# 生成 BibTeX
python pubmed_search.py bibtex --pmid 12345678
```

## 配置

基础使用无需配置。如需更高速率限制，可配置 API Key：

```bash
cp .env.example .env
# 编辑 .env 文件，填入您的 API Key
```

获取免费 API Key：https://www.ncbi.nlm.nih.gov/account/

## 速率限制

| 状态 | 请求限制 |
|------|----------|
| 无 API Key | 3 次/秒 |
| 有 API Key | 10 次/秒 |

## 目标用户

- 科研人员
- 研究生
- 工程师
- 高校教师
- 博士后

## 融合来源

本技能融合了以下能力：
1. **PubMed** - 检索技巧与批判性评价框架
2. **PubMed-Search** - Python 工具实现
3. **General-Literature-Search** - 通用文献综述工作流
