# SAP-6.2 ContextBar 不显示问题 — 根因调查报告

## 结论

**ContextBar 没有显示有 2 个 bug，其中第 1 个是根本原因：**

1. **[根本原因] `parse.ts` 缺少 `context_info` case** — 消息解析器不认识 `context_info` 类型，直接抛异常，消息永远到不了 handler
2. **[次要] `types.ts` 的 `ServerMessage` 联合类型缺少 `context_info` 变体** — TypeScript 类型不完整
3. **[潜在] `CommandBar/index.tsx` 导入路径大小写不一致** — Linux 部署时会报错

---

## 数据流追踪

### 后端发送链路 — ✅ 正常

| 文件 | 状态 | 说明 |
|------|------|------|
| `sa-core/src/ws_protocol.rs:294` | ✅ | 定义了 `ServerMessage::ContextInfo { used_tokens, max_tokens, message_count }` |
| `sa-core/src/agent.rs:189-208` | ✅ | `emit_context_info()` 方法正确估算 token 并调用回调 |
| `sa-core/src/agent.rs:449, 964` | ✅ | 在 LLM 响应后调用 `emit_context_info()` |
| `sa/src/main.rs:460-473` | ✅ | 正确设置 `context_info_emit` 回调，通过 `hub.broadcast_server_message` 广播 |

**后端确认会发出 `{"type":"context_info", "used_tokens":..., "max_tokens":..., "message_count":...}` 消息。**

### 前端接收链路 — ❌ 在解析步骤断裂

| 文件 | 状态 | 说明 |
|------|------|------|
| `useConnection.ts:185-196` | ✅ | `processServerFrame` 调用 `parseServerMessageJson(text)` |
| **`lib/sa-protocol/parse.ts:141-142`** | **❌ BUG** | **`switch(type)` 没有 `case 'context_info'`，走到 `default` 直接 `throw Error("未知的服务端消息类型：context_info")`** |
| `useConnection.ts:193` | — | 错误被 catch，作为协议错误推送给 UI，消息丢失 |
| `useServerMessage/index.ts:139-161` | — | `handleContextInfo` 在 dispatcher 链中（第 157 行），但永远不会被调用，因为消息在解析阶段就被丢弃了 |
| `messagehandlers.ts:201-208` | ✅（未到达） | `handleContextInfo` 实现正确 |
| `conversationstore.ts:119-121` | ✅（未到达） | `setContextInfo` 实现正确 |
| `contextbar/index.tsx:20-22` | — | 组件正确读取 `contextInfo`，但因为 store 始终为 `null`，始终返回 `null`（不渲染） |

---

## 根本原因详解

### Bug 1（阻断性）：`parse.ts` 缺少 `context_info` 解析分支

**文件：** `SAP-6.2/WebUI/src/lib/sa-protocol/parse.ts`

当前的 `parseServerMessageData` 函数的 switch 语句处理了所有已知的 ServerMessage 类型（`server_hello`、`accepted`、`event`、`question` 等），但**没有** `case 'context_info':` 分支。

当后端发送：
```json
{"type": "context_info", "used_tokens": 12345, "max_tokens": 128000, "message_count": 42}
```

解析器走到 `default` 分支，执行：
```ts
default:
  throw new Error(`未知的服务端消息类型：${type}`);
```

这个错误在 `useConnection.ts:193` 被 catch，变成一个协议错误通知，**消息被完全丢弃**，永远不会到达 `handleContextInfo`。

### Bug 2（类型不完整）：`types.ts` 的 ServerMessage 缺少 context_info

**文件：** `SAP-6.2/WebUI/src/lib/sa-protocol/types.ts`（第 230-347 行）

`ServerMessage` 联合类型以 `memory_operation_result` 结尾，**没有** `context_info` 变体。

注意：自动生成的 `lib/sa-protocol/generated/servermessage.ts` **已经** 包含了 `context_info` 类型定义：
```ts
| { "type": "context_info", used_tokens: number, max_tokens: number, message_count: number }
```

但手写的 `types.ts` 没有同步更新，而 `parse.ts` 和 `messagehandlers.ts` 使用的是手写的 `types.ts`。

### Bug 3（潜在部署问题）：CommandBar 导入路径大小写不一致

**文件：** `SAP-6.2/WebUI/src/components/CommandBar/index.tsx:12`

```ts
import { ContextBar } from '../ContextBar';  // 大写 C
```

但实际目录名是 `contextbar`（小写 c）：
```
SAP-6.2/WebUI/src/components/contextbar/index.tsx
```

- **Windows/macOS**（大小写不敏感文件系统）：此导入正常工作
- **Linux**（大小写敏感）：会报模块找不到错误

---

## 修复方案

### 修复 1（必须）：在 `parse.ts` 添加 `context_info` 解析

在 `SAP-6.2/WebUI/src/lib/sa-protocol/parse.ts` 的 switch 语句中，`memory_operation_result` case 之后添加：

```ts
case 'context_info':
  return {
    type,
    used_tokens: expectInteger(record.used_tokens, 'context_info.used_tokens'),
    max_tokens: expectInteger(record.max_tokens, 'context_info.max_tokens'),
    message_count: expectInteger(record.message_count, 'context_info.message_count'),
  };
```

### 修复 2（必须）：在 `types.ts` 添加 context_info 类型

在 `SAP-6.2/WebUI/src/lib/sa-protocol/types.ts` 的 `ServerMessage` 联合类型中，在 `memory_operation_result` 之后添加：

```ts
| {
    /** Real-time context window usage information. */
    type: 'context_info';
    /** Current estimated tokens used. */
    used_tokens: number;
    /** Compaction trigger threshold. */
    max_tokens: number;
    /** Number of messages in the current conversation. */
    message_count: number;
  }
```

### 修复 3（建议）：修正 CommandBar 导入路径

在 `SAP-6.2/WebUI/src/components/CommandBar/index.tsx:12`，将：
```ts
import { ContextBar } from '../ContextBar';
```
改为：
```ts
import { ContextBar } from '../contextbar';
```

---

## 修复后完整数据流

```
后端 emit_context_info() → hub.broadcast_server_message(ContextInfo{...})
  → WebSocket JSON frame {"type":"context_info",...}
    → useConnection.onmessage → processServerFrame()
      → parseServerMessageJson() → case 'context_info': return {type, used_tokens, ...} ✅
        → wrappedHandleServerMessage() → serverMessage.handleServerMessage()
          → handleContextInfo() → setContextInfo({usedTokens, maxTokens, messageCount}) ✅
            → useConversationStore.contextInfo updated
              → ContextBar re-renders with progress bar ✅
```
