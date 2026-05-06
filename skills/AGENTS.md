<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-05-06 | Updated: 2026-05-06 -->

# skills/

## Purpose

SA Agent 的技能包集合。每个技能是一个目录，包含 `SKILL.md` 描述文件和可选的脚本/参考文档。通过 `sa.toml` 的 `skills.dirs` 配置加载路径。

## Skill Categories

### 学术研究
| Skill | Description |
|-------|-------------|
| `zotero-lit-review/` | Zotero 文献综述 |
| `literature-search/` | 文献检索 |
| `research-data-cleaner/` | 研究数据清洗 |
| `research-topic-advisor/` | 研究选题建议 |
| `general-lit-review/` | 通用文献综述 |
| `academic-typesetting/` | 学术排版 |
| `claude-scientific-skills/` | 科学计算技能 |

### 文件处理
| Skill | Description |
|-------|-------------|
| `docx/` | Word 文档处理 |
| `markdown-to-docx/` | Markdown 转 Word |
| `pdf-analyzer/` | PDF 分析 |
| `pptx-analyzer/` | PPT 分析 |
| `xlsx-analyzer/` | Excel 分析 |
| `epub-analyzer/` | EPUB 电子书分析 |
| `file-inspector/` | 文件检查器 |

### 自动化
| Skill | Description |
|-------|-------------|
| `playwright/` | 浏览器自动化（Playwright） |
| `find-skills/` | 技能搜索 |
| `skill-creator/` | 技能创建工具 |

### 华数内容创作
| Skill | Description |
|-------|-------------|
| `huashu-slides/` | 华数幻灯片 |
| `huashu-data-pro/` | 华数数据专业 |
| `huashu-douyin-script/` | 华数抖音脚本 |
| `huashu-design/` | 华数设计 |
| `huashu-proofreading/` | 华数校对 |
| `huashu-material-search/` | 华数素材搜索 |
| `huashu-article-edit/` | 华数文章编辑 |
| `huashu-article-to-x/` | 华数文章转推文 |
| `huashu-topic-gen/` | 华数选题生成 |
| `huashu-research/` | 华数研究 |
| `huashu-info-search/` | 华数信息搜索 |
| `huashu-video-check/` | 华数视频审核 |
| `huashu-video-outline/` | 华数视频大纲 |
| `huashu-script-polish/` | 华数脚本润色 |
| `huashu-wechat-image/` | 华数微信图片 |
| `huashu-xhs-image/` | 华数小红书图片 |
| `huashu-image-upload/` | 华数图片上传 |
| `huashu-md-to-pdf/` | 华数 Markdown 转 PDF |
| `huashu-speech-coach/` | 华数演讲教练 |
| `huashu-agent-swarm/` | 华数多 Agent 协作 |
| `huashu-prompt-save/` | 华数提示词保存 |

### 名人思维模型
| Skill | Description |
|-------|-------------|
| `feynman-skill/` | 费曼学习法 |
| `steve-jobs-skill/` | 乔布斯思维 |
| `elon-musk-skill/` | 马斯克思维 |
| `karpathy-skill/` | Karpathy 思维 |
| `paul-graham-skill/` | Paul Graham 思维 |
| `naval-skill/` | Naval 思维 |
| `taleb-skill/` | 塔勒布思维 |
| `munger-skill/` | 芒格思维 |
| `trump-skill/` | 特朗普思维 |
| `ilya-sutskever-skill/` | Sutskever 思维 |
| `mrbeast-skill/` | MrBeast 思维 |
| `x-mentor-skill/` | X 导师思维 |
| `zhangxuefeng-skill/` | 张雪峰思维 |
| `zhang-yiming-skill/` | 张一鸣思维 |

### 其他
| Skill | Description |
|-------|-------------|
| `qiushi-skill/` | 求是思维（毛泽东思想方法论） |
| `nuwa-skill/` | 女娲技能 |
| `darwin-skill/` | 达尔文技能 |

## For AI Agents

### Working In This Directory
- 每个技能目录必须有 `SKILL.md`
- SA Agent 通过 `Skill` 工具按名称读取技能内容
- 不向模型暴露宿主机真实路径
- 新技能：创建目录 + `SKILL.md`，在 `sa.toml` 的 `skills.dirs` 添加路径

### Common Patterns
- `SKILL.md` 包含：名称、描述、触发条件、使用说明
- 部分技能包含 `scripts/`（Python/Shell 脚本）
- 部分技能包含 `references/`（参考文档）
- 部分技能包含 `original-texts.md`（原文引用）

<!-- MANUAL: -->
