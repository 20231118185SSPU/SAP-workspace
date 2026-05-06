---
name: literature-search
description: |
  通用文献检索一站式技能 - 融合 PubMed/Scholar 检索、论文分析与文献综述能力。
  
  触发场景：
  - 用户提到"文献检索"、"PubMed检索"、"系统性综述"、"文献综述"
  - 用户提到"论文写作"、"引言"、"讨论部分"、"参考文献推荐"
  - 用户提到"科学研究"、"实验方法"、"数据分析"等科研主题
  - 用户说"帮我找文献"、"推荐参考文献"、"追踪最新进展"
  - 用户粘贴论文段落并要求"溯源引用"、"推荐文献"
  - 用户需要搜索、分析、下载文献
  
  English: Trigger when the user needs to search, analyze, or download academic papers,
  write literature reviews, find supporting references for specific claims, or track
  the latest research progress in any scientific field.
---

# 通用文献检索技能

融合了三大核心能力：
1. **文献检索** - 关键词搜索、高级过滤、元数据获取
2. **论文分析** - 深度分析、批判性评价、PDF下载
3. **综述辅助** - 系统性检索、段落溯源、最新进展追踪

---

## 工具调用

### 核心脚本

```bash
# 位于本 skill 目录下
python pubmed_search.py [command] [options]
```

### 可用命令

| 命令 | 功能 | 示例 |
|------|------|------|
| `search` | 搜索文章 | `python pubmed_search.py search --keywords "thermal management chip" --results 20` |
| `metadata` | 获取元数据 | `python pubmed_search.py metadata --pmid 12345678` |
| `analyze` | 深度分析 | `python pubmed_search.py analyze --pmid 12345678` |
| `download` | 下载PDF | `python pubmed_search.py download --pmid 12345678 --output-dir ./papers/` |

### 搜索选项

```bash
# 基础关键词搜索
python pubmed_search.py search --keywords "microchannel heat sink" --results 10

# 高级搜索（多条件组合）
python pubmed_search.py search \
  --term "thermal interface material" \
  --author "Smith" \
  --journal "Nature" \
  --start-date "2020/01/01" \
  --end-date "2025/12/31" \
  --results 20

# 输出格式
python pubmed_search.py search --keywords "heat dissipation" --format json --output results.json
python pubmed_search.py search --keywords "heat dissipation" --format markdown --output results.md
```

---

## 工作流程

### 场景一：系统性文献检索

当用户请求系统性文献检索时，按以下流程执行：

#### Step 0: 前期背景确认（必做）

在正式检索前，**必须先问用户一个问题**：

> "请问您是否有前期的研究背景数据（例如特定的实验方法、关键技术参数、或已关注的文献/理论）？请粘贴给我，我将自动分析其内涵以精准缩小检索范围。"

等待用户回答后再继续。

#### Step 1: 执行检索

使用本 skill 的 Python 脚本进行文献检索：

```bash
python pubmed_search.py search --keywords "[用户主题]" --results 30 --format markdown
```

#### Step 2: 结果分类

将检索结果按三大核心模块分类：

- **模块A**：基础理论与机制
- **模块B**：研究方法与技术
- **模块C**：应用进展与前沿

#### Step 3: 输出格式

```markdown
## 检索结果：[研究主题]

### 模块A：基础理论与机制

| 文献标题 | 第一/通讯作者 | 期刊与年份 | 研究核心发现（<=30字） | DOI/PMID |
|---------|-------------|-----------|---------------------|----------|
| ... | ... | ... | ... | [链接](url) |

### 模块B：研究方法与技术
...

### 模块C：应用进展与前沿
...
```

---

### 场景二：段落反向溯源引用

当用户提供论文段落时，为其推荐最契合的参考文献。

#### 执行步骤

1. 分析段落核心论点
2. 提取关键概念/术语
3. 使用文献检索工具搜索相关文献
4. 筛选高相关、高质量文献

#### 输出格式

```markdown
## 段落溯源引用推荐

**原文段落**：[用户提供的段落摘要]

### 推荐文献

1. **[APA格式参考文献]**
   - 推荐理由：[1句话说明为何能佐证该段落]
   - 证据类型：[大样本实验研究/多中心对照实验/理论分析/权威综述]
   - 链接：[DOI/PMID](url)

2. ...
```

---

### 场景三：论文深度分析

当用户需要对单篇论文进行深度分析时：

```bash
# 获取论文元数据
python pubmed_search.py metadata --pmid 12345678

# 生成深度分析提示
python pubmed_search.py analyze --pmid 12345678 --output analysis.md
```

分析框架：

1. **研究背景与意义** - 该研究领域背景、研究创新点
2. **主要研究问题/假设** - 研究试图解决的问题
3. **方法论概述** - 研究方法、实验设计评估
4. **关键发现与结果** - 主要结果、数据支持程度
5. **结论与影响** - 主要结论、领域影响
6. **研究局限性** - 存在的局限、改进建议
7. **未来研究方向** - 可探索的方向
8. **总体评价** - 适用性和可靠性评估

---

### 场景四：最新进展追踪

使用多搜索引擎追踪最新研究进展。

#### 检索范围

- **时间限定**：2023-2025
- **文献类型**：实验报告、高质量系统评价/综述、顶级学术会议报告
- **检索工具**：本 skill + `multi-search-engine` + `web_search`

#### 输出要求

- 输出 **5-8篇** 最高相关结果
- 自动去重、过滤低相关条目
- 每篇文献提供 **"一句话核心结论"**

#### 输出格式

```markdown
## 最新进展追踪（2023-2025）

| 标题 | 作者 | 年份 | 期刊/会议 | 链接 | 一句话核心结论 |
|-----|------|-----|----------|------|-------------------------------|
| ... | ... | ... | ... | [链接](url) | ... |
```

---

## 检索质量控制

### 数据库范围

- PubMed / MEDLINE（理工科通用）
- Web of Science
- Scopus
- Google Scholar（补充）
- IEEE Xplore（工程类）
- arXiv（预印本）
- CNKI / 万方（中文文献）

### 检索要求

| 维度 | 要求 |
|------|------|
| **时间范围** | 优先近五年（2020-2025） |
| **期刊权威性** | Nature, Science, Cell, PNAS, Physical Review Letters, 各领域顶刊 |
| **被引量** | 不强制>=100，优先高被引或标志性研究；近两年新文献即使低被引也纳入 |
| **真实性** | 严禁编造文献（Hallucination），PMID/DOI必须可验证 |

### 研究层次优先级

1. **Systematic reviews / Meta-analyses** - 多研究综合
2. **大样本实验/对照研究** - 实证研究金标准
3. **前瞻性研究** - 纵向追踪
4. **案例研究** - 深度单点分析
5. **综述/指南** - 证据综合推荐

---

## 文献检索技巧

### 查询构建

```bash
# 术语精确搜索
python pubmed_search.py search --keywords "thermal management[Title] AND chip"

# 布尔运算（必须大写）
python pubmed_search.py search --keywords "microchannel AND (heat sink OR cooling)"

# 字段限定
python pubmed_search.py search --keywords "thermal interface[Title] AND material[Title]"

# 截断符
python pubmed_search.py search --keywords "nanostruct*"
```

### 关键过滤器

| 过滤器 | 用途 |
|--------|------|
| `Systematic Review[pt]` | 系统综述 |
| `Meta-Analysis[pt]` | 荟萃分析 |
| `Review[pt]` | 综述 |
| `free full text[sb]` | 免费全文 |

### 研究问题构建框架（PECO / SPIDER）

构建研究问题时使用通用框架：

- **P**opulation / Problem - 研究对象/问题
- **E**xposure / Intervention - 暴露因素/干预措施
- **C**omparison - 对照条件
- **O**utcome - 结局指标

示例：
```bash
python pubmed_search.py search --keywords "microchannel[P] AND nanofluid[E] AND water[C] AND heat_transfer_coefficient[O]"
```

---

## 导出功能

用户可要求导出检索结果，支持以下格式：

### 1. Word 导出

```
用户说："导出为 Word" -> 调用 docx 技能生成 .docx 文件
```

### 2. Excel 导出

```
用户说："导出为 Excel" -> 调用 xlsx 技能生成 .xlsx 文件
```

### 3. Zotero 格式导出

```
用户说："导出为 Zotero 格式" -> 生成 BibTeX 格式文本
```

**BibTeX 格式模板**：

```bibtex
@article{PMID12345678,
  author = {Author1, A. and Author2, B.},
  title = {Article Title},
  journal = {Journal Name},
  year = {2024},
  volume = {XX},
  pages = {XX-XX},
  doi = {10.xxxx/xxxxx},
  pmid = {12345678}
}
```

---

## 配置说明

### 环境变量（可选）

本 skill 使用免费的 PubMed E-utilities API，基础使用无需认证。如需更高速率限制：

```bash
# 复制配置模板
cp .env.example .env

# 编辑 .env 文件
PUBMED_API_KEY=your_api_key_here
PUBMED_EMAIL=your_email@example.com
PUBMED_TOOL=literature-search
```

### 速率限制

| 状态 | 请求限制 |
|------|----------|
| 无 API Key | 3 次/秒 |
| 有 API Key | 10 次/秒 |

获取免费 API Key：https://www.ncbi.nlm.nih.gov/account/

---

## 质量控制清单

每次检索完成后，自查以下项目：

- [ ] 所有 PMID/DOI 已验证真实存在
- [ ] 时间范围符合要求（优先2020-2025）
- [ ] 期刊权威性已评估
- [ ] 结果已按三大模块分类（如适用）
- [ ] 无编造文献（无 Hallucination）
- [ ] 如有不确定文献，已标注"可能存在不确定性"

---

## 红旗警示

评估论文时注意以下警示信号：

- 实验研究无对照组
- 结论不被数据支持
- 统计分析缺失或不当
- 选择性报告结局
- 未披露利益冲突
- 撤稿论文（检查 Retraction Watch）
- 掠夺性期刊（验证期刊声誉）
- 预印本未同行评审

---

## 相关技能

- `multi-search-engine` - 多搜索引擎聚合
- `web_search` / `online-search` - 通用搜索
- `docx` - Word 文档导出
- `xlsx` - Excel 表格导出
- `general-lit-review` - 通用结构化文献综述（Zotero集成）
- `zotero-lit-review` - Zotero 文献综述撰写
