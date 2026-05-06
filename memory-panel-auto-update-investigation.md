# SAP-6.2 记忆面板（Memory Panel）自动更新机制调研报告

> 调研日期：2026-05-05
> 调研范围：`E:\SA\SAP-6.2`

---

## 一、核心结论

**记忆面板在记忆审计（dream）后不会自动更新。** 原因归结为两个缺失：

1. **后端 dream 完成后没有推送内存变更通知** —— `run_background_dream` 完成时仅发布通用日志事件（`EventKind::Log`），不发送任何内存相关的 `ServerMessage`。
2. **前端 MemoryPanel 没有周期刷新机制** —— 无 `setInterval`/定时器，只在首次连接和用户手动操作时拉取数据。

即：dream 写入了文件但两端之间缺少"写后通知"的桥梁。

---

## 二、前端 MemoryPanel 更新逻辑

### 2.1 组件位置
`WebUI/src/components/MemoryPanel/MemoryPanel.tsx`

### 2.2 消息处理（第 94-120 行）
MemoryPanel 通过 `useEffect` 监听 `serverMessages` prop，仅处理以下 4 种消息类型：

| 消息类型 | 处理动作 |
|---------|---------|
| `memory_facts` | 更新 facts 列表 |
| `memory_stats` | 更新统计面板 |
| `memory_graph` | 更新图谱数据 |
| `memory_operation_result` | 弹出 toast 提示，500ms 后重新拉取 stats |

**关键发现：收到 `memory_operation_result` 后触发的 `setTimeout(() => sendMessage({ type: 'get_memory_stats' }), 500)` 是面板内唯一能自动触发数据刷新的路径。**

### 2.3 初始加载（第 153-161 行）
```typescript
useEffect(() => {
  if (isConnected) {
    const elapsed = Date.now() - lastFetchTimeRef.current;
    if (elapsed > MEMORY_CACHE_TTL_MS) { // 30秒
      fetchStats();
      fetchFacts();
    }
  }
}, [isConnected, fetchStats, fetchFacts]);
```
仅在 `isConnected` 变为 `true` 时触发一次初始加载（30 秒缓存窗口内不会重复拉取）。

### 2.4 无周期刷新
MemoryPanel **没有任何定时器**（`setInterval`、`setTimeout` 循环等）。初始连接后，如果没有用户交互或 `memory_operation_result`，面板永远不会重新拉取数据。

### 2.5 消息路由阻断（App.tsx 第 68-84 行）
在 `App.tsx` 中，`wrappedHandleServerMessage` 拦截了所有内存消息并**分流到独立的 `memoryMessages` 状态**：
```typescript
const wrappedHandleServerMessage = useCallback((msg: any) => {
  const memoryTypes = ['memory_facts', 'memory_graph', 'memory_stats', 'memory_operation_result'];
  if (msg && memoryTypes.includes(msg.type)) {
    const updated = [...memoryMessagesRef.current, msg].slice(-20);
    memoryMessagesRef.current = updated;
    setMemoryMessages(updated);
    return; // 不传给主消息处理器
  }
  // ... workflow 消息同理
  return serverMessage.handleServerMessage(msg);
}, [serverMessage.handleServerMessage]);
```
这意味着 dream 产生的通用 `Event` 消息（`type: "event"`）**不会到达 MemoryPanel**——只有上述 4 种内存专用消息才会被路由到面板。

---

## 三、后端记忆 API（WebSocket 端点）

### 3.1 协议定义
在 `sa/crates/sa-core/src/ws_protocol.rs` 中：

**客户端请求（ClientMessage）：**
| 消息类型 | 参数 | 用途 |
|---------|------|------|
| `get_memory_facts` | query, limit, offset | 查询记忆事实 |
| `get_memory_stats` | (无) | 请求统计 |
| `traverse_memory_graph` | subject, max_hops, max_results | 图谱遍历 |
| `decay_memory_facts` | (无) | 记忆衰减 |
| `prune_memory_facts` | min_confidence | 低信度剪枝 |

**服务端响应（ServerMessage）：**
| 消息类型 | 字段 | 触发条件 |
|---------|------|---------|
| `memory_facts` | facts, total, offset | 响应 `get_memory_facts` |
| `memory_stats` | total_facts, unique_subjects, ... | 响应 `get_memory_stats` |
| `memory_graph` | subject, facts, hops | 响应 `traverse_memory_graph` |
| `memory_operation_result` | operation, affected, summary | 响应 `decay` / `prune` |

**关键缺失：没有 `memory_updated`、`memory_changed` 或任何"内存数据已变更"的推送消息类型。**

### 3.2 后端处理（main.rs 第 6426-6575 行）
所有内存请求的处理方式：
```rust
ClientMessage::GetMemoryStats => {
  // 从 hub 获取 workspace_root/memory 目录
  let memory_dir = hub.workspace_root.join("memory");
  let out_tx = out_tx.clone();
  tokio::spawn(async move {
    let result = compute_memory_stats(&memory_dir).await;
    // 结果通过 send_direct_server_message 发回当前连接
    send_direct_server_message(&out_tx, ServerMessage::MemoryStats { ... });
  });
}
```
- 所有内存查询结果通过 `send_direct_server_message` **仅发回当前连接**
- 没有使用 `broadcast_server_message` 广播到所有连接
- 读取的数据源是 `workspace/memory/` 目录下的 Markdown 文件

### 3.3 数据来源
`collect_all_facts` 函数（main.rs 第 5354-5390 行）扫描 `workspace/memory/*.md` 文件，解析出主题-谓词-客体的三元组（通过 `extract_facts`）。dream 写入的 `memory/dreams/*.md` 文件也位于此目录下，因此文件层面会被扫描到——只是**前端永远不会自动重新扫描**。

---

## 四、"记忆审计"（Dream Scheduler）实现逻辑

### 4.1 DreamManager 位置
`sa/crates/sa-core/src/dream.rs`（789 行）

### 4.2 配置项（DreamConfig）
```rust
pub struct DreamConfig {
    pub enabled: bool,                         // 默认 true
    pub daily_note_lookback_days: usize,       // 默认 3 天
    pub recent_session_segments: usize,         // 默认 6 段
    pub recent_topic_files: usize,              // 默认 24 个
}
```

### 4.3 调度机制
`run_dream_scheduler`（main.rs 第 4655-4690 行）：
```rust
async fn run_dream_scheduler(hub: Arc<Hub>, dream: DreamManager, cancel: CancelToken) {
    loop {
        if cancel.is_cancelled() { return; }
        if let Err(err) = hub.run_background_dream(&dream).await {
            tracing::warn!("Dream run failed: {err:#}");
        }
        let now = chrono::Local::now();
        let next = dream.next_run_after(now); // 下一个本地午夜
        let sleep_for = (next - now).to_std()...;
        // 休眠到下一个午夜
        tokio::select! {
            _ = cancel.cancelled() => { return; }
            _ = tokio::time::sleep(sleep_for) => {}
        }
    }
}
```
**策略**：最多每天执行一次（按本地日历日期）。启动时立即尝试一次 catch-up（如果今天还没完成过），然后休眠到下一个午夜。

### 4.4 Dream 执行过程（main.rs 第 3907-3994 行）
```rust
async fn run_background_dream(self: &Arc<Self>, dream: &DreamManager) -> anyhow::Result<()> {
    // 1. 检查 should_run_now（每天最多一次）
    // 2. 尝试获取文件锁 (memory/.dream.lock)
    // 3. 准备运行：收集源文件、构建 prompt
    // 4. 标记开始 (mark_started)
    // 5. 以 isolate agent 运行 dream 任务（写入 MEMORY.md、memory/topics/*.md、memory/dreams/*.md）
    // 6. 标记完成 (mark_completed)
    // 7. ✅ 发布日志事件: publish(EventKind::Log, task_id, "[dream] completed successfully; ...")
    // ❌ 没有广播任何内存相关消息
}
```

**Dream 写入的目标文件：**
- `MEMORY.md`（长期记忆总纲）
- `memory/topics/*.md`（专题长期记忆）
- `memory/dreams/YYYY-MM-DD.md`（审计记录）

**Dream 读取的源文件：**
- `MEMORY.md` / `memory.md`
- `memory/topics/*.md`
- `memory/YYYY-MM-DD.md`（最近 3 天每日记录）
- `sessions/*.jsonl`（最近会话段）

### 4.5 Dream 状态文件
- `memory/.dream-state.json`：持久化状态（上次成功日期、开始/完成时间、审计报告路径）
- `memory/.dream.lock`：跨进程互斥锁

### 4.6 实际运行数据（`workspace/memory/`）
- 成功完成了 4 次 dream 审计（04-28、05-03、05-04、05-05）
- 最近一次完成时间：`2026-05-05T00:43:53+08:00`
- 每次 dream 在 `memory/dreams/` 下生成详细审计 Markdown

---

## 五、记忆写入后前端不更新的根本原因

### 5.1 问题链路

```
Dream Scheduler
  ↓
写入 Markdown 文件（MEMORY.md, memory/dreams/*.md, memory/topics/*.md）
  ↓
publish(EventKind::Log, ...)  ← 仅发布通用日志事件，非内存专用消息
  ↓
broadcast → events_tx.send(ServerMessage::Event { event })
  ↓
前端收到 type: "event" 消息
  ↓
wrappedHandleServerMessage 检查 → 不是 memoryTypes → 传给主消息处理器
  ↓
MemoryPanel 未收到任何消息 → 面板停留在旧数据
```

### 5.2 具体缺失点（三处）

| # | 缺失点 | 位置 | 说明 |
|---|--------|------|------|
| 1 | **Dream 完成时无内存广播** | `main.rs:3975-3982` `run_background_dream` | 仅 `publish(EventKind::Log, ...)`，应改为 `broadcast_server_message(ServerMessage::MemoryStats{...})` 或新增 `memory_updated` 消息 |
| 2 | **协议无内存变更推送类型** | `ws_protocol.rs` ServerMessage 枚举 | 缺少 `memory_updated`/`memory_changed` 等推送消息类型 |
| 3 | **MemoryPanel 无周期刷新** | `MemoryPanel.tsx` | 无 `setInterval`/定时器，仅在连接时和 `memory_operation_result` 后拉取 |

### 5.3 间接影响

- **Compaction-triggered memory refresh**（agent.rs 第 1757 行）—— compact 后执行的后台记忆整理子代理——同样只注入一个内部运行时提醒消息给主 agent，**不广播任何内存变更通知**。
- **`broadcast_cache_stats`**（main.rs 第 720 行）—— 仅广播缓存统计，不广播内存状态。
- **用户通过会话命令写入记忆**（如代理调用 Bash/Read 修改 MEMORY.md）—— 同样不触发任何广播。

---

## 六、修复建议

### 方案 A：Dream 完成后广播内存统计（最低成本）

在 `run_background_dream` 成功路径末尾，添加：
```rust
// 广播内存统计更新到所有连接的客户端
let stats = compute_memory_stats(&self.workspace_root.join("memory")).await;
if let Ok((total_facts, subjects, predicates, avg_conf, oldest, newest)) = stats {
    self.broadcast_server_message(ServerMessage::MemoryStats {
        total_facts, unique_subjects: subjects,
        unique_predicates: predicates, avg_confidence: avg_conf,
        oldest_fact: oldest, newest_fact: newest,
    });
}
```

**优点**：改动最小，dream 完成后所有客户端自动看到最新统计。
**缺点**：只推送统计，fact 列表需前端主动拉取。

### 方案 B：新增 `memory_updated` 推送消息类型（推荐）

1. 在 `ws_protocol.rs` 的 `ServerMessage` 枚举中新增：
```rust
#[serde(rename = "memory_updated")]
MemoryUpdated {
    source: String,  // "dream" | "compaction" | "manual"
    updated_at: String,
}
```
2. Dream 完成时调用 `broadcast_server_message(ServerMessage::MemoryUpdated {...})`
3. 前端 MemoryPanel 处理 `memory_updated` 消息，自动重新拉取 stats 和 facts

### 方案 C：MemoryPanel 添加定时刷新（辅助方案）

在 MemoryPanel 中添加可选定时器（如每 60 秒检查一次）：
```typescript
useEffect(() => {
  if (!isConnected) return;
  const interval = setInterval(() => {
    const elapsed = Date.now() - lastFetchTimeRef.current;
    if (elapsed > MEMORY_CACHE_TTL_MS) {
      fetchStats();
      fetchFacts();
    }
  }, 60_000);
  return () => clearInterval(interval);
}, [isConnected, fetchStats, fetchFacts]);
```

**建议采用方案 B + 方案 C 组合**：后端推送 + 前端兜底定时刷新，可靠性最高。

---

## 七、关键代码索引

| 文件 | 行号 | 内容 |
|------|------|------|
| `WebUI/src/App.tsx` | 60-98 | MemoryPanel 消息分流逻辑 |
| `WebUI/src/components/MemoryPanel/MemoryPanel.tsx` | 76-161 | 面板组件：消息处理、初始加载、无定时器 |
| `WebUI/src/hooks/useConnection.ts` | 136-344 | WebSocket 连接与消息接收 |
| `WebUI/src/hooks/useServerMessage/index.ts` | 146-177 | 服务端消息分发器（不含内存类型） |
| `WebUI/src/lib/sa-protocol/types.ts` | 138-261 | ClientMessage 定义（含内存请求类型） |
| `WebUI/src/lib/sa-protocol/types.ts` | 262-441 | ServerMessage 定义（含内存响应类型，无推送类型） |
| `sa/crates/sa-core/src/ws_protocol.rs` | 97-132 | 后端 ClientMessage 内存请求定义 |
| `sa/crates/sa-core/src/ws_protocol.rs` | 296-334 | 后端 ServerMessage 内存响应定义 |
| `sa/crates/sa/src/main.rs` | 3907-3994 | `run_background_dream` - dream 执行函数 |
| `sa/crates/sa/src/main.rs` | 4655-4690 | `run_dream_scheduler` - dream 调度循环 |
| `sa/crates/sa/src/main.rs` | 6426-6575 | 内存面板 WebSocket 处理端点 |
| `sa/crates/sa/src/main.rs` | 5228-5390 | 内存面板助手函数（统计、查询、遍历、衰减、剪枝） |
| `sa/crates/sa-core/src/dream.rs` | 1-408 | DreamManager 完整实现 |
| `sa/crates/sa-core/src/dream.rs` | 44-66 | DreamConfig 配置定义 |
| `sa/crates/sa-core/src/agent.rs` | 1757-2078 | Compaction-triggered memory refresh |
