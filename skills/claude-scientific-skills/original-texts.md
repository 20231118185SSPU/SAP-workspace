---
name: claude-scientific-skills-original-texts
description: 科学计算工具箱——数据库检索、数据分析、可视化、科研工作流的参考标准和工具指南
---

# 科学计算工具箱——参考规范

> ⚠️ **通用模板说明**：本文件为领域通用版，所有工具和数据库均为占位符，请根据你的研究领域替换为具体工具和数据库。

---

## 一、数据库检索规范

### NCBI 数据库

> Sayers E W, et al. Database resources of the National Center for Biotechnology Information. Nucleic Acids Research, 2021, 49(D1): D10–D17.

**主要数据库：**
- PubMed：生物医学文献检索
- GenBank：核酸序列
- RefSeq：参考序列
- GEO：基因表达数据
- SRA：测序原始数据

### 通用工程/材料数据库

> ⚠️ 请根据你的研究领域替换

- **Materials Project**：晶体结构、热力学性质（https://materialsproject.org）
- **OQMD**：DFT 计算材料数据库（http://oqmd.org）
- **NIST WebBook**：热物性数据库（https://webbook.nist.gov）
- **Springer Materials**：材料性质数据库（需订阅）

---

## 二、数据分析规范

### 通用数据处理流程

```
数据获取 → 数据清洗 → 质量控制（PCA/批次校正）
→ 差异分析 → 功能富集 → 可视化 → 报告生成
```

### 统计学方法选择指南

| 数据类型 | 分析方法 | 工具 |
|---------|---------|------|
| 两组比较 | t-test / Wilcoxon | scipy / R |
| 多组比较 | ANOVA / Kruskal-Wallis | scipy / R |
| 相关性分析 | Pearson / Spearman | pandas / R |
| 回归分析 | 线性回归 / Logistic 回归 | statsmodels / R |
| 降维分析 | PCA / t-SNE / UMAP | scikit-learn |
| 生存分析 | Kaplan-Meier / Cox | lifelines / R |

---

## 三、可视化规范

### 图表制作原则

> Tufte E R. The Visual Display of Quantitative Information. Graphics Press, 2001.

- **数据墨水比最大化**：去掉不必要的装饰性元素
- **最小感知面积原则**：每个数据点所占据的感知面积应与其数值成正比
- **避免图表作弊**：不要截断坐标轴或使用非等比例缩放

### 通用配色方案

| 类型 | 推荐 | 说明 |
|------|------|------|
| 连续变量 | Viridis / Plasma | 色盲友好 |
| 分类变量 | ColorBrewer Set2 | 最多9类 |
| 热图 | RdBu / coolwarm | 正负对比 |
| 散点图 | 单色渐变 | 按第三变量着色 |

---

## 四、科研工作流参考

### 计算材料学工作流

```
结构构建 → 几何优化 → 性质计算 → 后处理分析 → 与实验对比
```

### 实验数据工作流

```
原始数据 → 数据清洗 → 统计分析 → 可视化 → 结论提炼 → 撰写报告
```

---

## 五、科学包推荐

### Python

| 任务 | 包名 | 官方文档 |
|------|------|---------|
| 数值计算 | NumPy / SciPy | numpy.org |
| 数据处理 | Pandas | pandas.pydata.org |
| 机器学习 | scikit-learn | scikit-learn.org |
| 深度学习 | PyTorch / TensorFlow | pytorch.org |
| 可视化 | Matplotlib / Seaborn / Plotly | matplotlib.org |
| 统计分析 | statsmodels | statsmodels.org |

### R

| 任务 | 包名 | 官方文档 |
|------|------|---------|
| 数据处理 | tidyverse | tidyverse.org |
| 可视化 | ggplot2 | ggplot2.tidyverse.org |
| 统计分析 | stats | stat.ethz.ch |
| 机器学习 | caret / tidymodels | caret.tidyverse.org |
| 生物信息 | Bioconductor | bioconductor.org |

> ⚠️ 以上工具为领域通用占位符，请根据你的具体研究领域替换为相应的专业工具。
