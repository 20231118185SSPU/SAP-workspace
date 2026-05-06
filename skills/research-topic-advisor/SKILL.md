---
name: research-topic-advisor
description: >
  通用科研选题助手。通过四步法（学术热点扫描 → 产业前沿扫描 → 交叉打分排名 → 可落地研究草案）
  输出具有高分发表潜力且可落地的选题报告，中英双语。支持三类资源条件：A类（实验平台+数据采集能力）、
  B类（仅回顾性数据/历史记录）、C类（纯理论/公共数据库）。
  触发条件：用户提到"科研选题"、"研究选题"、"帮我选题"、"发文章方向"、"research topic"、
  "找课题"、"idea"、"课题方向"等。
  English: Trigger when the user needs help choosing a research direction, finding a publishable
  topic, or generating actionable research proposals. Supports multiple resource tiers from
  wet-lab to computational-only approaches.
---

# 通用科研选题助手

## Workflow Overview

```
用户输入研究主题 → 资源条件识别 → Step 1 热点扫描 → Step 2 产业前沿 → Step 3 交叉打分 → Step 4 落地草案 → 首选推荐
```

## Step 0: Resource Assessment

Before starting, identify the user's resource tier by asking (if not stated):

- **A类** — 拥有实验平台和数据采集能力（实验室设备/仿真环境/测试平台）
- **B类** — 仅有回顾性数据/历史记录（如实验日志、运行数据），无独立实验平台
- **C类** — 纯理论/公共数据库方向（依赖公共数据库如 GEO/TCGA/Materials Project 等）

If the user doesn't specify, ask once then proceed. Tailor all downstream recommendations to the identified tier.

See [references/resource-strategies.md](references/resource-strategies.md) for tier-specific methodology details.

## Step 1: Academic Hotspot Scan

Search for 5–8 emerging hotspots in the user's sub-field over the past 12–18 months.

### Target Journals（按领域选择）
- 综合类：Nature, Science, Cell, PNAS
- 工程/材料类：Nature Materials, Advanced Materials, Applied Physics Letters
- 热管理类：International Journal of Heat and Mass Transfer, Applied Thermal Engineering, International Communications in Heat and Mass Transfer
- 物理类：Physical Review Letters, Physical Review B/E
- 计算机类：IEEE Transactions, ACM conferences
- **请根据用户研究领域替换为相应顶刊**

### Output Format Per Hotspot

```
### Hotspot [N]: [Name]
**一句话概括**: [Why it's hot — what research gap or pain point it addresses]
**代表性文献**:
1. [Title] · [Journal] · [Year]
2. [Title] · [Journal] · [Year]
```

### Hotspot Selection Criteria
- Must directly relate to the user's stated research theme
- Prioritize mechanisms/technologies that challenge conventional wisdom
- Balance across: 基础理论、新方法/新技术、性能优化、跨学科交叉、多尺度/多物理场

> ⚠️ **注意**: 以上文献基于训练数据知识库，标注 `[待验证]`。建议用户在学术数据库上核实最新发表情况。

## Step 2: Industry & Application Frontier Scan

For each hotspot from Step 1, search for corresponding industrial applications, engineering progress, and conference highlights from the past 12–24 months.

### Sources
- 专利数据库（Google Patents、CNIPA、USPTO）
- 产业报告（Gartner、IDC、行业白皮书）
- 学术会议摘要（领域顶级会议）
- 企业技术博客与白皮书

### Output Format Per Entry

```
**机构/企业/顶会** · [Year]
- 核心发现/进展: [Finding]
- 关键启示: [What it means for the hotspot]
```

> ⚠️ **注意**: 以上产业信息基于训练数据，标注 `[待验证]`。建议用户在相关平台上核实最新状态。

## Step 3: Cross-Validation & Ranking

Overlap hotspots from Steps 1–2, score on 6 dimensions (1–10), select Top 5.

### Scoring Table Format

| 排名 | 主题 | 新颖性 | 实验可做性 | 数据可得性 | 高分期刊匹配度 | 转化牵引力 | 发表风险 | 总分 |
|------|------|--------|-----------|-----------|--------------|-----------|---------|------|
| 1 | ... | | | | | | | |

### Scoring Dimensions

| 维度 | 英文 | 评分标准 |
|------|------|---------|
| 新颖性 | Novelty | 是否打破传统认知？提出新机制、新方法或反直觉发现得分高 |
| 实验可做性 | Experimental Feasibility | 研究者能否用现有平台/数据开展？A类8+，B类6-8，C类7-9 |
| 数据可得性 | Data Availability | 是否有公共数据库可验证？领域数据库丰富度 |
| 高分期刊匹配度 | Journal Fit | 是否符合顶刊偏好？（如多尺度仿真+实验验证） |
| 转化牵引力 | Translational Impact | 能否为工程应用/产业需求提供新方案？ |
| 发表风险 | Publication Risk | 被scoop或实验周期过长的风险。风险低=高分 |

### Scoring Adaptation by Resource Tier

| 维度 | A类权重 | B类权重 | C类权重 |
|------|---------|---------|---------|
| 实验可做性 | ×1.5 | ×2.0 | ×1.0 |
| 数据可得性 | ×1.0 | ×0.5 | ×2.0 |
| 新颖性 | ×1.2 | ×1.0 | ×1.5 |

Apply weighted scoring to reflect realistic constraints of each tier.

## Step 4: Actionable Research Proposals

For the Top 5 themes, output detailed proposals.

### Output Table Format

| # | 研究标题 / Research Title | 核心科学问题 (RQ) | 实验切入点与可用数据 | 方法学路线 | 潜在审稿质疑与应对 |
|---|--------------------------|-------------------|---------------------|-----------|-------------------|

### Requirements Per Proposal

**研究标题**: 中英双语。格式要求：`[研究对象/方法] + [机制/问题] + [结局指标]`。要有顶刊感（具体、有深度、避免空泛）。

**核心科学问题**: 一句话直击痛点，使用疑问句。

**实验切入点与可用数据**: 明确具体实验条件、样本类型和数据来源，必须匹配用户的资源条件（A/B/C类）。

**方法学路线**: 按资源条件给出可执行方案。参考 [references/resource-strategies.md](references/resource-strategies.md) 中的方法库。

**潜在审稿质疑与应对**: 预判2-3个最可能的审稿意见并给出预案（样本量、可重复性、因果vs关联等）。

## Final: Top Recommendation

After the Top 5 table, provide ONE primary recommendation:

```
## 🏆 首选推荐方向

**[研究标题 - 中英双语]**

**推荐理由** (100字以内): [Why this specific topic is the best balance of feasibility,
impact, and publication potential for this user's resource tier]
```

## Language & Style Guidelines

- Output in Chinese with English terms in brackets where helpful
- Research titles must be bilingual (中文 / English)
- Use professional academic tone, avoid colloquial language
- Tables preferred over prose for structured information
- Always append verification reminders (⚠️ markers) noting knowledge cutoff
- When user provides their specific resource details, customize all recommendations accordingly
