# SAP-6.2 缓存机制调研报告

## 一、整体架构概览

SAP-6.2 中涉及"缓存"的机制分为 **四大层次**：

```
┌─────────────────────────────────────────────────────────────┐
│  第1层: LLM 远端 KV-Cache (DeepSeek 自动前缀缓存)          │
│  - SA 不主动控制，依赖 prompt 前缀稳定性自然命中             │
│  - 没有 cache_control / prefix_caching 字段发送             │
├─────────────────────────────────────────────────────────────┤
│  第2层: LLM 响应 Usage 解析 (ChatUsage 缓存字段)           │
│  - 解析 DeepSeek/Anthropic/OpenAI 三家的 cache 返回字段     │
│  - 用于统计和监控，不直接影响请求                            │
├─────────────────────────────────────────────────────────────┤
│  第3层: 应用层缓存监控 (CacheMonitor + CostBudget)          │
│  - 跟踪缓存命中率、成本节省                                  │
│  - DeepSeek 定价模型硬编码                                  │
├─────────────────────────────────────────────────────────────┤
│  第4层: 本地工具/数据缓存 (MemoryCache + ToolCache)          │
│  - 文件内容 LRU 缓存 + 文件索引内存缓存                     │
│  - 与 LLM 缓存无关，属于本地性能优化                        │
└─────────────────────────────────────────────────────────────┘
```

---

## 二、逐文件详细分析

### 2.1 `cache_monitor.rs` — 缓存性能监控 (DeepSeek 专属)

**文件**: `sa-core/src/cache_monitor.rs` (662 行)

**功能**：实时追踪 LLM API 调用的 KV-Cache 命中率、成本节省。

**核心结构**：
```rust
pub struct CacheMonitor {
    hit_rate_history: VecDeque<CacheHitSnapshot>,  // 历史快照
    max_history_size: usize,                        // 最大1000条
    pricing: DeepSeekPricing,                       // ⚠️ 硬编码 DeepSeek 定价
}

pub struct CacheHitSnapshot {
    cache_hit_tokens: u64,     // 缓存命中 token 数
    cache_miss_tokens: u64,    // 缓存未命中 token 数
    hit_rate: f64,             // 命中率 0.0~1.0
    estimated_cost_usd: f64,   // 预估成本 (美元)
    estimated_savings_usd: f64, // 缓存节省 (美元)
}
```

**DeepSeek 硬编码点**：
- `CacheMonitor::new()` → `pricing: DeepSeekPricing::v4_flash()`
- `CacheMonitor::with_max_history()` → `pricing: DeepSeekPricing::v4_flash()`
- `load_from_file()` → 接收 `DeepSeekPricing` 参数
- 全部测试用例用 `"deepseek-v4-flash"` 模型名

**工作流程**：
```
LLM 响应 → ChatUsage(cache_read_tokens) → CacheMonitor::record_from_usage()
                                         → 计算 hit/miss/cost
                                         → 存入 VecDeque 历史
                                         → 生成报告 (性能+建议)
```

---

### 2.2 `openai.rs` — HTTP 请求/响应 + Cache Usage 解析

**文件**: `sa-core/src/openai.rs` (3666 行)

#### ChatCompletionsRequest 结构体（第 869-914 行）

```rust
pub struct ChatCompletionsRequest {
    pub model: String,
    pub messages: Vec<ChatMessage>,
    pub max_tokens: Option<u32>,
    pub reasoning_effort: Option<String>,
    pub tools: Option<Vec<ToolDefinition>>,
    pub tool_choice: Option<Value>,
    pub stream: Option<bool>,
    pub temperature: Option<f64>,
    pub top_p: Option<f64>,
}
```

**🔴 关键发现：没有任何缓存控制字段！**
- 没有 `cache_control`
- 没有 `prefix_caching`
- 没有 `enable_cache`
- 没有 `cache_breakpoint`
- 没有 DeepSeek 特有的 `prefix_cache` 参数

SA 完全依赖 DeepSeek **自动的** 前缀缓存机制，即只要请求的前缀 token 一致就自动缓存，不需要在请求体中显式声明。

#### ChatMessage 结构体（第 987-1029 行）

```rust
pub struct ChatMessage {
    pub role: String,
    pub content: Option<MessageContent>,
    pub tool_calls: Option<Vec<ToolCall>>,
    pub tool_call_id: Option<String>,
    pub request_usage: Option<ChatUsage>,          // 本地使用，不发送
    pub responses_input_items: Option<Vec<...>>,    // Responses API 专用
}
```

**🔴 没有缓存相关字段**：没有 `cache_control`，没有 `cache_breakpoint`。

#### ChatUsage 结构体（第 1110-1201 行） — 统一缓存 Usage 解析

```rust
pub struct ChatUsage {
    pub input_tokens: Option<u64>,
    pub output_tokens: Option<u64>,
    pub total_tokens: Option<u64>,
    
    // ⭐ 三套缓存字段，兼容不同 Provider：
    
    // 1. OpenAI 嵌套式 (prompt_tokens_details.cached_tokens)
    pub prompt_tokens_details: Option<PromptTokenDetails>,
    
    // 2. Responses API 式 (input_tokens_details.cached_tokens)  
    pub input_tokens_details: Option<InputTokenDetails>,
    
    // 3. Anthropic/DeepSeek 顶层字段 (cache_read_input_tokens / cache_creation_input_tokens)
    pub cache_read_input_tokens: Option<u64>,
    pub cache_creation_input_tokens: Option<u64>,
    
    pub completion_tokens_details: Option<OutputTokenDetails>,
    pub output_tokens_details: Option<OutputTokenDetails>,
}
```

**缓存读取辅助方法**（第 1148-1200 行）：

| 方法 | 作用 | 优先级 |
|------|------|--------|
| `explicit_cache_read_tokens()` | Anthropic 顶层 cache_read_input_tokens | 显式字段 |
| `cached_input_tokens_detail()` | OpenAI 嵌套 prompt_tokens_details.cached_tokens | 嵌套详情 |
| `cache_read_tokens()` | 综合方法：先显式 → 再嵌套详情 | 自动降级 |
| `cache_write_tokens()` | 缓存写入 token 数 | 简单包装 |

**这些方法已经具备了多 Provider 适配能力！**

#### Anthropic 请求转换（第 1500-1600 行）

```rust
struct AnthropicMessagesRequest {
    model: String,
    max_tokens: u32,
    system: Option<String>,
    messages: Vec<AnthropicMessage>,
    tools: Option<Vec<AnthropicToolDefinition>>,
}
```

**🔴 Anthropic 请求也没有 cache_control 断点**。对比 galadriel skill 中的参考实现（下面会详述）。

---

### 2.3 `cost_budget.rs` — 成本预算与 DeepSeek 定价

**文件**: `sa-core/src/cost_budget.rs` (663 行)

**DeepSeek 硬编码结构**：

```rust
pub enum DeepSeekModel {
    V4Flash,
    V4Pro,
}

pub struct DeepSeekPricing {
    pub model: DeepSeekModel,
    pub cache_hit_price_per_million: f64,   // $0.0028 (Flash) / $0.003625 (Pro)
    pub cache_miss_price_per_million: f64,  // $0.14 (Flash) / $0.435 (Pro)
    pub output_price_per_million: f64,      // $0.28 (Flash) / $0.87 (Pro)
}
```

**CostBudgetTracker 中的 DeepSeek 专属字段**：
- `cache_hit_tokens_today: u64`
- `cache_miss_tokens_today: u64`
- `record_deepseek_usage()` — 专门方法
- `deepseek_budget_status_line()` — 专门状态输出

---

### 2.4 `prompt_optimizer.rs` — 提示词缓存优化分析

**文件**: `sa-core/src/prompt_optimizer.rs` (409 行)

**功能**：分析 system prompt 稳定性，为 DeepSeek V4 缓存优化提供建议。

**检查的动态内容类型**：
- 时间戳模式 (`{{timestamp}}`, `当前时间`, `Now is`)
- 请求 ID (`{{request_id}}`, `{{uuid}}`)
- 动态内容 (`{{date}}`, `{{time}}`)
- Prompt 长度是否足够缓存

**核心思想**：稳定内容在前，变量内容在后 — 这是 DeepSeek 前缀缓存的核心策略，但同样适用于所有支持前缀缓存的 Provider。

---

### 2.5 `cache/memory_cache.rs` — 本地内存缓存

**文件**: `sa-core/src/cache/memory_cache.rs` (56 行)

```rust
pub struct MemoryCache {
    search_cache: Cache<String, Vec<MemorySearchResult>>,  // moka, 1000条, 300s TTL
    file_cache: Cache<String, String>,                     // moka, 500条, 600s TTL
}
```

这是 **应用层本地缓存**，与 LLM 缓存无关。缓存搜索结果和文件内容，避免重复磁盘 I/O。

---

### 2.6 `tool_cache.rs` — 工具层缓存

**文件**: `sa-core/src/tool_cache.rs` (167 行)

```rust
pub struct FileContentCache { ... }   // 文件内容 LRU, 200条, 120s TTL
pub struct FileIndexCache { ... }     // 文件索引常驻内存
```

同样是 **本地缓存**，优化 Read 工具和 SearchIndex 工具的 I/O 性能。

---

### 2.7 `agent.rs` — Agent 主循环中的缓存集成

**关键调用点**：
1. **第 385-401 行**：构建 ChatCompletionsRequest（无缓存控制字段）
2. **第 443-446 行**：从响应中提取 usage 存入 assistant.request_usage
3. **第 866-871 行**：第二次 LLM 调用（同样无缓存控制）
4. **第 952-961 行**：第二次响应处理

**在 main.rs 中**（第 2543-2551 行）：
```rust
if let Some(usage) = &assistant_usage {
    self.cache_monitor.lock().record_from_usage(request_id, model, usage);
    self.broadcast_cache_stats();
}
```

---

### 2.8 `compact.rs` — 历史压缩中的缓存 Usage 处理

**build_request_messages()**（第 299-332 行）：
- system_message 固定在第一位（最稳定前缀）
- compaction summary 紧随其后（如果有的话）
- 对话消息按序追加，过滤空 assistant

**calculate_request_tokens_from_usage()**（第 687-710 行）：
- 统一处理 Anthropic 和 OpenAI 两种 cache 字段格式
- 注意不重复计算 cached_tokens（它是 prompt_tokens 的子集）

---

## 三、主流模型缓存机制对比

| 维度 | DeepSeek | OpenAI GPT-4o | Anthropic Claude | Google Gemini |
|------|----------|---------------|-------------------|---------------|
| **缓存类型** | 自动前缀缓存 | 自动缓存 (50% 折扣) | 显式 cache_control 断点 | 无显式缓存控制 |
| **是否需要声明** | 不需要 | 不需要 | 需要 cache_control: {type: "ephemeral"} | 不需要 |
| **缓存粒度** | 从头匹配前缀 | 从头匹配前缀 | 可标记任意内容块为缓存断点 | 自动 (有限支持) |
| **缓存命中回报** | prompt_tokens_details.cached_tokens 或 cache_read_input_tokens | prompt_tokens_details.cached_tokens | cache_creation_input_tokens + cache_read_input_tokens | — |
| **缓存写入成本** | 缓存 miss 价 | 无额外费用 | cache_creation_input_tokens 额外计费 | — |
| **缓存读取折扣** | 约 1/50 miss 价格 | 约 1/2 价格 | 约 1/10 价格 | — |
| **最小缓存单位** | 无特殊要求 | 1024 tokens | 1024 tokens (Anthropic) | — |
| **跨会话缓存** | 是 (取决于 TTL) | 否 (仅请求内) | 否 (仅请求内) | — |

### SA 当前的适配状态

**已做好的**：
- ChatUsage 已经能解析 DeepSeek、OpenAI、Anthropic 三种 cache 返回字段
- cache_read_tokens() 方法自动降级获取缓存命中数
- build_request_messages() 保持 system_prompt 在最前（天然适配所有前缀缓存模型）

**未做好的**：
- 没有为 Anthropic 发送 cache_control 断点（这是 Anthropic 缓存的必要条件）
- CacheMonitor 和 CostBudgetTracker 完全硬编码为 DeepSeek 定价
- prompt_optimizer.rs 只针对 DeepSeek V4 写文档/注释（但实际逻辑是通用的）

---

## 四、硬编码 DeepSeek 逻辑清单

### 4.1 代码级硬编码

| 文件 | 位置 | 硬编码内容 | 严重程度 |
|------|------|------------|----------|
| cache_monitor.rs L1 | 模块文档 | "Cache performance monitoring for DeepSeek V4 API" | 仅注释 |
| cache_monitor.rs L12 | 依赖导入 | `use crate::cost_budget::DeepSeekPricing` | 强依赖 |
| cache_monitor.rs L30 | 字段类型 | `pricing: DeepSeekPricing` | 强类型绑定 |
| cache_monitor.rs L130,148 | 默认值 | `DeepSeekPricing::v4_flash()` | 硬编码默认 |
| cost_budget.rs L47-55 | 枚举 | `DeepSeekModel { V4Flash, V4Pro }` | 仅两个型号 |
| cost_budget.rs L62 | 结构体 | `DeepSeekPricing` 只含 DeepSeek 价格 | 扩展性差 |
| cost_budget.rs L160-165 | 字段注释 | "DeepSeek V4 specific" | 仅注释 |
| cost_budget.rs L281 | 方法名 | `record_deepseek_usage()` | 方法名专属 |
| cost_budget.rs L368-371 | 方法名 | `deepseek_budget_status_line()` | 方法名专属 |
| prompt_optimizer.rs L1-4 | 模块文档 | "DeepSeek V4 cache optimization" | 仅注释 |
| prompt_optimizer.rs L58 | 文档 | "Prompt structure optimizer for DeepSeek V4" | 仅注释 |
| prompt_optimizer.rs L283 | 文档 | "optimized for DeepSeek V4 caching" | 仅注释 |

### 4.2 测试用例硬编码

`cache_monitor.rs` 中所有 8 个测试用例都用 `"deepseek-v4-flash"` 模型名。

### 4.3 main.rs 集成

```rust
// L392: Hub 中直接持有 CacheMonitor
cache_monitor: Mutex<sa_core::cache_monitor::CacheMonitor>,

// L453: 初始化用默认值（即 DeepSeek v4_flash 定价）
cache_monitor: Mutex::new(sa_core::cache_monitor::CacheMonitor::new()),
```

---

## 五、多模型适配修改建议

### 5.1 最小改动（仅解耦 DeepSeek 硬编码）

**A. 将 DeepSeekPricing 泛化为 ProviderPricing**

```rust
pub struct ProviderPricing {
    pub provider: String,              // "deepseek", "openai", "anthropic"
    pub model: String,                 // 模型名
    pub cache_hit_price_per_million: f64,
    pub cache_miss_price_per_million: f64,
    pub output_price_per_million: f64,
}

impl ProviderPricing {
    pub fn deepseek_v4_flash() -> Self { ... }
    pub fn deepseek_v4_pro() -> Self { ... }
    pub fn openai_gpt4o() -> Self { ... }
    pub fn anthropic_claude_sonnet() -> Self { ... }
}
```

**B. CacheMonitor 改用 ProviderPricing**

```rust
pub struct CacheMonitor {
    pricing: ProviderPricing,  // 不再硬编码 DeepSeek
    ...
}
```

**C. 方法名去 DeepSeek 前缀**

```rust
// Before:
record_deepseek_usage()
deepseek_budget_status_line()

// After:
record_provider_usage()
enhanced_budget_status_line()
```

### 5.2 中等改动（支持 Anthropic cache_control 断点）

**在 ChatMessage 中添加可选的 cache_control**：

```rust
pub struct ChatMessage {
    // ... 现有字段 ...
    
    #[serde(skip_serializing_if = "Option::is_none")]
    pub cache_control: Option<CacheControl>,
}

pub struct CacheControl {
    #[serde(rename = "type")]
    pub control_type: String,  // "ephemeral"
}
```

**Anthropic 请求构建时注入断点**（参考 galadriel skill 的实现）：

```
Anthropic Messages API 需要：
1. system 块标记 cache_control
2. 最后一条消息的最后内容块标记 cache_control
3. 最后一个 tool 定义标记 cache_control
```

### 5.3 完整改动（多 Provider 缓存策略）

```
1. config.rs: 新增 cache_config 字段
   [cache]
   provider = "auto"  # auto, deepseek, openai, anthropic, none
   
2. openai.rs: ChatCompletionsRequest 新增 optional cache 参数
   - DeepSeek: 无需特殊字段（自动前缀缓存）
   - Anthropic: 在 messages 的 content blocks 上附加 cache_control
   - OpenAI: 无需特殊字段（自动缓存，prompt_tokens_details 返回缓存命中数）
   
3. cache_monitor.rs: 泛化为支持任意 Provider
   - 接受 ProviderPricing 而非 DeepSeekPricing
   - 根据 model 名自动选择定价策略
   
4. cost_budget.rs: 
   - 保留 DeepSeekPricing 作为子类型
   - 新增通用 ProviderPricing
   - record_deepseek_usage → record_cache_aware_usage
```

---

## 六、总结

### 当前状态
SAP-6.2 的缓存机制在被动层面做得很好：
- prompt 前缀结构天然适配所有前缀缓存模型
- ChatUsage 统一解析了 3 家 Provider 的缓存返回字段
- 本地工具缓存（MemoryCache/ToolCache）实现了透明的 I/O 优化
- CacheMonitor 提供了详细的命中率统计和成本分析

### 主要问题
- **CacheMonitor 和 CostBudgetTracker 完全绑定 DeepSeek 定价**
- **没有为 Anthropic 发送 cache_control 断点**（这是 Anthropic 缓存生效的必要条件）
- prompt_optimizer 只针对 DeepSeek V4 写文档/注释（但实际逻辑是通用的）

### 影响评估
- 对 **OpenAI GPT-4o**：当前代码已经能工作（自动前缀缓存 + usage 解析正常）
- 对 **Anthropic Claude**：能工作但缓存不会命中（需要 cache_control 断点）
- 对 **Gemini**：基本工作（Gemini 缓存机制较简单）
- 成本统计只有 DeepSeek 模型有精确数据，其他模型显示全价成本
