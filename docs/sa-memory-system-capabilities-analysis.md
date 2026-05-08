# SA 记忆/缓存能力 — 自评 vs 实际 事实核查报告

> 核查日期：2026-05-05
> 核查范围：`SAP-6.2/sa/crates/sa-core/src/` 全部 Rust 源码
> 核查方法：逐文件代码审计，交叉对照 SA agent 自评（MEMORY.md + memory/*.md）

---

## 一、核心结论

**SA 的 agent 严重低估了自身的记忆/缓存能力。** 根因是 agent 通过读取 workspace `.md` 文件来认知自身，只能看到 MEMORY.md 的文字描述，完全无法感知 Rust 后端实现的 12 个记忆子系统模块。

---

## 二、自评 vs 实际 — 逐项对比

### 2.1 "没有内存缓存"

| 维度 | SA 自评 | 代码实际 |
|------|---------|---------|
| 陈述 | "没有内存缓存" | `cache/memory_cache.rs` — moka 双层缓存 |
| 搜索缓存 | 无 | 1000 条，300 秒 TTI 淘汰 |
| 文件缓存 | 无 | 500 条，600 秒 TTI 淘汰 |
| 失效策略 | 无 | `invalidate_path()` 精确失效 + `invalidate_all()` 全量失效 |
| 依赖 | 无 | moka（高性能并发缓存库） |

**差距评定：🔴 严重低估**

### 2.2 "不会自动维护记忆"

| 维度 | SA 自评 | 代码实际 |
|------|---------|---------|
| 陈述 | "不会自动维护" | `memory_metabolism.rs` — 419 行完整生命周期管理 |
| 生命周期 | 无 | 5 级：Working → ShortTerm → LongTerm → Archive → Deprecated |
| 自动归档 | 无 | 30 天未访问 + 重要度 < 0.3 → 自动归档 |
| 自动晋升 | 无 | 访问 ≥ 10 次 → 自动晋升到更高层级 |
| 重要度衰减 | 无 | 指数衰减 `e^(-rate * days)`，速率 0.01/天 |
| 自动清理 | 无 | Deprecated 状态 90 天后硬删除 |
| 每轮上限 | 无 | 最多归档 10 条/轮，避免震荡 |

**差距评定：🔴 严重低估**

### 2.3 "检索只有关键词搜索"

| 维度 | SA 自评 | 代码实际 |
|------|---------|---------|
| 陈述 | "只有关键词搜索" | 4 层检索架构 |
| L1 Index | 无 | `memory_l1_index.rs` — 关键词→文件路径快速索引，注入系统 prompt（<1K tokens） |
| 词汇检索 | 简单关键词 | `memory.rs` — 路径安全、多目录扫描、评分排序 |
| 向量语义搜索 | 无 | `vector_store.rs`（543 行）+ `memory_indexer.rs`（429 行）— SQLite 存储 384 维嵌入向量，余弦相似度搜索，支持 ANN 加速 |
| SPO 知识图谱 | 无 | `semantic_memory.rs`（753 行）— SQLite 三元组表，BFS 图遍历，干扰遗忘算法，容量淘汰，快照导出 |
| Pointer 懒加载 | 无 | `memory_pointer.rs`（386 行）— MEMORY.md 只存指针，按需加载子文件 |
| MMR 重排序 | 无 | `mmr_rerank.rs`（336 行）— λ=0.7 平衡相关性与多样性 |
| 时间线检索 | 无 | `timeline_retrieval.rs`（469 行）— 日期范围、相对时间、时间线生成 |

**差距评定：🔴 严重低估**（实际是 4 层混合检索 + 重排序 + 知识图谱）

### 2.4 "没有渐进式上下文管理"

| 维度 | SA 自评 | 代码实际 |
|------|---------|---------|
| 陈述 | "没有渐进管理" | `working_memory.rs` — 863 行三段式热缓冲 |
| 三段结构 | 无 | hot_buffer（最近消息环形缓冲）+ pinned_slots（永不过期钉选槽）+ scratchpad（推理草稿） |
| 容量控制 | 无 | 默认 12 条消息 / 8000 字符 / 10MB |
| 溢出压缩 | 无 | 超限时最旧 1/3 消息由 LLM 压缩为摘要留在缓冲头部 |
| 重要度评分 | 无 | 规则引擎实时评分（实体信号 0.3 + 偏好关键词 0.6 + 情感强度 0.6 + 显式标记 0.2） |
| 钉选机制 | 无 | `PinMemory` / `UnpinMemory` 工具控制，钉选条目永不被淘汰 |
| 衰减扫描 | 无 | `scan_and_decay()` 周期扫描，衰减后低重要度条目标记为 dream 整合候选 |
| 噪声评估 | 无 | `noise_assessment.rs`（373 行）— 检测重复、过期、无关内容，输出噪声比和降噪建议 |

**差距评定：🔴 严重低估**

### 2.5 "会话重启清零"（误判为缺陷）

| 维度 | SA 自评 | 代码实际 |
|------|---------|---------|
| 陈述 | "会话重启会清零" | 有意设计，非缺陷 |
| 设计哲学 | 缺陷 | Stateless Agent + File Persistence — 每个 quantum 独立，状态全在文件 |
| 热缓冲 | 清零 | working_memory 设计为 `stateless across calls`（第 17 行注释） |
| 钉选槽 | 清零 | 可选持久化：`save_pinned_to_file()` / `load_pinned_from_file()` |
| 长期记忆 | 清零 | ✅ 不清零 — MEMORY.md、memory/*.md、semantic.db 全部持久化在磁盘 |
| 会话历史 | 清零 | ✅ 不清零 — sessions/*.jsonl 持久化，dream 会回读 |
| 恢复机制 | 无 | Dream Recovery — 每晚自动审计、整合、生成长期记忆 |

**差距评定：🟡 部分误判** — 热缓冲确实清零（有意设计），但长期记忆层完全持久化，且有 dream 自动恢复机制。

---

## 三、SA 实际拥有的记忆子系统完整清单

### 源码模块（12 个文件，共 ~6,800 行 Rust 代码）

| # | 模块 | 文件 | 行数 | 功能 |
|---|------|------|------|------|
| 1 | 核心记忆 | `memory.rs` | 1591 | Markdown 记忆加载、搜索、写入、路径安全 |
| 2 | 工作记忆 | `working_memory.rs` | 863 | 三段热缓冲、重要度评分、溢出压缩、衰减、钉选 |
| 3 | 语义记忆 | `semantic_memory.rs` | 753 | SQLite SPO 知识图谱、BFS 遍历、LLM 三元组提取、干扰遗忘 |
| 4 | 梦境审计 | `dream.rs` | 789 | 夜间自动审计、记忆整合、长期记忆维护 |
| 5 | 时间线检索 | `timeline_retrieval.rs` | 469 | 日期范围查询、相对时间、时间线生成 |
| 6 | 向量索引 | `vector_store.rs` | 543 | SQLite 向量存储、余弦相似度、ANN 加速 |
| 7 | 记忆索引 | `memory_indexer.rs` | 429 | 分块、嵌入生成、批量索引、容量淘汰 |
| 8 | 记忆代谢 | `memory_metabolism.rs` | 419 | 5 级生命周期、自动归档/晋升/清理/衰减 |
| 9 | 指针系统 | `memory_pointer.rs` | 386 | MEMORY.md 指针层、懒加载、分层组织 |
| 10 | 噪声评估 | `noise_assessment.rs` | 373 | 重复检测、过期检测、噪声比、降噪建议 |
| 11 | MMR 重排 | `mmr_rerank.rs` | 336 | 最大边际相关性、相关性-多样性平衡 |
| 12 | 记忆过滤 | `memory_filter.rs` | 189 | PII 检测、自动脱敏、作用域降级 |

### 附加模块

| # | 模块 | 文件 | 功能 |
|---|------|------|------|
| 13 | L1 索引 | `memory_l1_index.rs` | 轻量关键词→文件索引，注入系统 prompt |
| 14 | 记忆缓存 | `cache/memory_cache.rs` | moka 双层缓存（搜索 + 文件） |
| 15 | 冷存储 | `cold_store.rs` | L2 归档 + 软删除回收站 + 硬删除 |
| 16 | 程序记忆 | `procedural_memory.rs` | 自动从会话中发现重复工具调用模式，生成技能文件 |
| 17 | 结晶器 | `crystallizer.rs` | Plan 执行路径自动转化为可复用 YAML 工作流 |
| 18 | 记忆作用域 | `memory_scope.rs` | Session / User / Shared / Global 四级作用域 |
| 19 | PII 检测 | `pii_detector.rs` | 个人信息检测与脱敏 |
| 20 | 搜索反馈 | `search_feedback.rs` | 搜索结果反馈优化 |

### 检索流水线（4 层 + 重排序）

```
用户查询
  ├─ L1 Index（<1K tokens 系统 prompt 注入，快速定位文件）
  ├─ 词汇检索（memory.rs — 路径安全扫描 + 评分排序）
  ├─ 向量语义搜索（vector_store + memory_indexer — 384 维嵌入 + 余弦相似度）
  ├─ SPO 知识图谱（semantic_memory.rs — SQLite 三元组 + BFS 遍历）
  └─ MMR 重排序（mmr_rerank.rs — λ=0.7 相关性-多样性平衡）
```

---

## 四、根因分析

### 4.1 Agent 自评的方法论缺陷

SA 的 agent 评估自身能力的方式是：

```
1. 读取 MEMORY.md → 获取能力描述
2. 读取 memory/*.md → 获取运行时记忆
3. 基于上述内容生成自评报告
```

**问题**：agent 无法读取 `sa/crates/sa-core/src/*.rs` 源码，因此：
- 不知道 moka 缓存存在 → 误判"没有缓存"
- 不知道 memory_metabolism.rs 存在 → 误判"不会自动维护"
- 不知道 vector_store + semantic_memory 存在 → 误判"只有关键词搜索"
- 不知道 working_memory.rs 存在 → 误判"没有渐进管理"

### 4.2 MEMORY.md 中缺少"后端能力清单"章节

MEMORY.md 中关于记忆系统的描述停留在"文件层"：
- 提到了 MEMORY.md、memory/*.md 等文件结构
- 提到了 dream 审计机制
- **没有提及任何 Rust 后端实现的子系统**

这导致 agent 形成了"只有 Markdown 文件"的认知模型。

---

## 五、建议：MEMORY.md 补充"后端能力清单"

在 MEMORY.md 中添加以下章节，使 agent 能正确认知自身能力：

```markdown
## 后端能力清单（Rust 实现，非文件层）

### 记忆缓存
- moka 双层缓存：搜索结果 1000 条 + 文件内容 500 条，自动 TTI 淘汰
- 精确路径失效 + 全量失效

### 工作记忆（热缓冲）
- 三段结构：hot_buffer + pinned_slots（钉选） + scratchpad（推理草稿）
- 默认 12 条 / 8000 字符 / 10MB
- 超限时 LLM 自动压缩最旧 1/3 为摘要
- 规则引擎实时重要度评分（实体/偏好/情感/显式标记）

### 记忆生命周期（自动代谢）
- 5 级：Working → ShortTerm → LongTerm → Archive → Deprecated
- 30 天未访问 + 低重要度 → 自动归档
- 10 次以上访问 → 自动晋升
- Deprecated 90 天后硬删除
- 指数衰减：0.01/天

### 多层检索
- L1 Index：关键词→文件路径，注入系统 prompt
- 词汇检索：路径安全扫描 + 评分排序
- 向量语义搜索：384 维嵌入 + 余弦相似度 + ANN 加速
- SPO 知识图谱：SQLite 三元组 + BFS 遍历 + 干扰遗忘
- MMR 重排序：相关性-多样性平衡（λ=0.7）
- 时间线检索：日期范围 + 相对时间查询

### 知识图谱
- SQLite 存储 (subject, predicate, object) 三元组
- LLM 自动提取事实
- 指数衰减 + 干扰遗忘 + 容量淘汰
- BFS 图遍历（多跳关系推理）

### 程序记忆
- 自动扫描 sessions/*.jsonl 发现重复工具调用模式
- 生成 Markdown 技能文件到 memory/procedures/
- 最少 5 次出现 + 80% 成功率

### 隐私保护
- PII 检测 + 自动脱敏
- 4 级记忆作用域：Session / User / Shared / Global
- 作用域自动降级

### 冷存储
- L2 月度归档（memory/archive/YYYY-MM.md）
- 软删除回收站（memory/deleted/）
- 30 天恢复期后硬删除

### 噪声评估
- 重复/过期/无关内容检测
- 噪声比量化 + 降噪建议
```

---

## 六、结论

SA 拥有一个**远超其自评**的记忆系统。12 个 Rust 模块、~6,800 行代码实现了完整的分层记忆架构，包括：
- 4 层混合检索 + 重排序
- 自动生命周期管理（5 级代谢）
- 双层缓存
- 知识图谱（SPO 三元组 + BFS）
- 向量语义搜索
- 程序记忆自动发现
- 噪声评估与隐私保护

agent 的自评偏差完全是由于**信息不对称**造成的——MEMORY.md 中缺少对后端实现的描述。补充"后端能力清单"章节即可修正。
