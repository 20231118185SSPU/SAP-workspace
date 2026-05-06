---
name: markdown-to-docx-original-texts
description: Markdown 转 Word 工具——LaTeX 数学公式、表格、代码高亮、主题配置的参考规范
---

# Markdown 转 Word——参考规范

> ⚠️ **通用模板说明**：本文件为 Markdown 转 Word 工具的配置参考，请根据你的排版需求调整配置参数。

---

## 一、支持的 Markdown 语法

### 基础语法

| Markdown 语法 | 渲染效果 |
|--------------|---------|
| `# 标题` | 一级标题 |
| `**粗体**` | **粗体** |
| `*斜体*` | *斜体* |
| `[链接](URL)` | 链接 |
| `![图片](URL)` | 图片 |
| `> 引用` | 引用块 |

### LaTeX 数学公式

| 语法 | 说明 |
|------|------|
| `$E=mc^2$` | 行内公式 |
| `$$\int_0^1 x^2 dx$$` | 独立公式块 |
| `\frac{a}{b}` | 分数 |
| `\sum_{i=1}^n` | 求和 |
| `\alpha, \beta, \gamma` | 希腊字母 |

### 表格

```markdown
| 列1 | 列2 | 列3 |
|-----|-----|-----|
| 内容 | 内容 | 内容 |
```

### 代码块

````markdown
```python
def hello():
    print("Hello")
```
````

---

## 二、主题配置规范

### 主题结构

```json
{
  "name": "主题名称",
  "fonts": {
    "heading": "Times New Roman",
    "body": "Arial",
    "code": "Courier New"
  },
  "headingStyles": {
    "Heading1": {
      "size": 16,
      "bold": true,
      "font": "Times New Roman"
    },
    "Heading2": {
      "size": 14,
      "bold": true,
      "font": "Times New Roman"
    }
  },
  "page": {
    "size": "A4",
    "margin": {
      "top": 2.54,
      "bottom": 2.54,
      "left": 3.17,
      "right": 3.17
    }
  },
  "lineSpacing": 1.5
}
```

---

## 三、常见问题处理

### 图片处理

- 分辨率：确保图片 DPI ≥ 150，导出时建议 300 DPI
- 路径：支持相对路径和绝对路径
- 格式：支持 PNG、JPEG、SVG

### 表格转换

- 三线表：通过样式配置实现（保留顶线、标题线、底线）
- 复杂表格：建议先在 Word 中绘制，再用图片方式嵌入

### 代码高亮

- 支持主流语言：Python、R、MATLAB、C++、Java 等
- 主题：可配置亮色/暗色代码主题
