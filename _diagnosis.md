# 🔍 记忆面板报错排查

## 当前状态
小天说"一点开记忆面板就后台报错"，但我看不到后端日志。

## 已排查
- ✅ memory/ 目录结构完整（6个md + 2个json/lock + dreams/2个md）
- ✅ MEMORY.md 正常（3349 bytes）
- ✅ .dream-state.json 格式正确
- ✅ 所有 md 文件编码正常（utf-8）
- ✅ memory/topics/ 目录存在（但为空）

## 可能原因
1. 新启用的模块（working_memory/cold_storage/privacy/cost/mmr_rerank）期望某些数据结构但还没初始化
2. `.dream.lock` 是空文件（0 bytes），可能触发解析错误
3. `memory/topics/` 目录为空，某些模块期望至少有内容

## 需要
- 小天复制终端里的具体报错信息
