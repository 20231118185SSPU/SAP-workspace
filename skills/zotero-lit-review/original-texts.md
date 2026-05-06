---
name: zotero-lit-review-original-texts
description: Zotero 文献综述——引用格式标准、综述维度模板、综述写作规范的通用参考
---

# Zotero 文献综述——参考规范

> ⚠️ **通用模板说明**：本文件为领域通用版，所有引用示例和综述维度均为占位符，请根据你的研究领域替换为具体参考文献和维度。

---

## 一、引用格式标准

### GB/T 7714-2015

> 国家标准 GB/T 7714-2015《信息与文献 参考文献著录规则》

**格式示例：**
```
[1] Smith J, Johnson A, Williams B. Title of article[J]. Journal Name, 2023, 12(3): 123-145.
[2] 张伟, 李娜. 文章标题[J]. 期刊名称, 2023, 44(2): 125-130.
```

### IEEE 格式

```
[1] J. Smith, A. Johnson, and B. Williams, "Title of article," Journal Name, vol. 12, no. 3, pp. 123-145, 2023.
```

### APA 7th Edition

```
Smith, J., Johnson, A., & Williams, B. (2023). Title of article. Journal Name, 12(3), 123-145. https://doi.org/10.xxxx/xxxxx
```

---

## 二、综述维度模板

> ⚠️ 以下为通用维度分类占位符，请根据你的研究领域替换为具体维度

### 综述维度分类模板

| 维度类别 | 维度名称 | 说明 |
|---------|---------|------|
| 【维度类别A】 | 【维度1】 | 【说明】 |
| 【维度类别A】 | 【维度2】 | 【说明】 |
| 【维度类别B】 | 【维度3】 | 【说明】 |
| 【维度类别B】 | 【维度4】 | 【说明】 |
| 【维度类别C】 | 【维度5】 | 【说明】 |

### 维度评估标准模板

| 维度 | 评估指标 | 检测方法 | 技术/应用意义 |
|------|---------|---------|--------------|
| 【维度1】 | 【指标】 | 【方法】 | 【意义】 |
| 【维度2】 | 【指标】 | 【方法】 | 【意义】 |

---

## 三、综述写作模板

### 综述结构模板

```
一、引言
   1.1 研究背景
   1.2 存在的问题或知识空白
   1.3 综述的目的和范围

二、综述主体
   2.1 [主题1]
       2.1.1 [子主题1]
       2.1.2 [子主题2]
   2.2 [主题2]
       2.2.1 [子主题1]
       2.2.2 [子主题2]

三、讨论
   3.1 各主题之间的关系
   3.2 主要发现总结
   3.3 局限性
   3.4 研究空白与未来方向

四、结论
```

### 引言写作要点

- **背景**（2–3段）：说明研究领域的重要性，引出综述的主题
- **范围界定**（1段）：明确综述覆盖的内容和边界
- **结构预览**（1段）：简要说明综述的组织结构
- **字数**：引言通常占全文的 10–15%

---

## 四、Zotero API 使用规范

> Zotero API Documentation: https://www.zotero.org/support/dev/web_api/v3/start

**API 基本用法：**
```bash
# 获取库中的文献列表
curl "https://api.zotero.org/users/{userID}/items?key={APIKEY}"

# 获取特定条目
curl "https://api.zotero.org/users/{userID}/items/{itemKey}?key={APIKEY}"
```

**API Key 申请：**
1. 登录 Zotero → Settings → Feeds/API
2. 创建新的 API Key
3. 使用 API Key 访问个人文献库

---

## 五、知识保存规范

### 文献元数据保存格式

```yaml
zotero_entry:
  key: "[Zotero item key]"
  title: "[文章标题]"
  authors:
    - "[作者1]"
    - "[作者2]"
  year: "[年份]"
  journal: "[期刊名]"
  volume: "[卷]"
  issue: "[期]"
  pages: "[页码]"
  doi: "[DOI]"
  url: "[URL]"
  accessed_date: "[访问日期]"
  tags:
    - "[标签1]"
    - "[标签2]"
  abstract: "[摘要]"
```

> ⚠️ 以上为通用占位符，请根据你的具体研究领域和文献管理软件替换为相应的格式和标签体系。
