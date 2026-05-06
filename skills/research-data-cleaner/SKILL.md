---
name: research-data-cleaner
description: >
  通用科研数据清洗技能。This skill should be used when the user needs to clean,
  preprocess, or standardize research datasets, including:
  privacy anonymization (de-identification), code/label standardization,
  name unification, measurement value normalization with unit stripping
  and anomaly flagging, date standardization with interval calculation,
  endpoint event standardization for analysis, missing value
  handling with domain rules, and cleaning audit report generation.
  Covers experimental data, longitudinal monitoring data, intervention/treatment data,
  classification/coding data, free-text records, and measurement/reports data.
  Trigger keywords include:
  数据清洗、科研数据预处理、data cleaning, data preprocessing,
  lab data normalization, measurement standardization,
  de-identification, anonymization, code standardization,
  research data preprocessing, experimental data, engineering data cleaning,
  measurement data, sensor data, long-term monitoring data, missing value handling.
---

# 通用科研数据清洗技能

## 核心原则（所有操作必须遵守）

- **原始数据绝不修改原件**：始终复制一份副本操作，保留溯源路径
- **不盲目删异常**：极端值只标记不删除，标注「异常待复核」
- **不随便填均值**：核心终点/关键指标空值禁止自动填充
- **隐私必脱敏**：所有涉及个人身份信息的列必须脱敏，生成匿名科研 ID
- **全程留痕**：所有脱敏、替换、标注、剔除操作均写入清洗日志

## 数据类型识别

收到数据后，首先识别属于以下哪种类型，选择对应清洗模板：

1. **实验/测量数据** — 实验室检测、传感器读数、仿真输出数据
2. **纵向/时间序列数据** — 长期监测、运行记录、时序观测
3. **干预/处理数据** — 实验处理参数、工艺条件、配方数据
4. **分类/编码数据** — 标准编码、分类标签、离散变量
5. **文本数据** — 开放式记录、日志、问卷文本
6. **报告/图像数据** — 测量报告、检测记录、图像标注数据

如数据包含多种类型混合，按上述顺序分模块逐一清洗。

## 清洗工作流

### 第一阶段：前置准备

1. 使用 `scripts/clean_research_data.py` 的 `copy_original` 函数创建数据副本，保留原始文件路径记录
2. 识别数据类型，加载对应的 references 模板确认字段映射
3. 读取 `references/domain_reference.md` 获取领域合理参考范围

### 第二阶段：隐私脱敏（第一优先级，如涉及个人信息）

对所有含身份信息的列执行脱敏规则：

- **姓名/标识**：替换为 `X**` 格式
- **联系方式**：中间位替换为 `****`
- **身份证号**：保留前6位（地区码）和后4位，中间用 `********` 替代
- **详细住址**：清空，替换为 `[已脱敏]`
- **原始编号**：保留但新增「匿名科研 ID」列（UUID 格式），用匿名 ID 替代原始编号参与后续分析
- **禁止删除原始编号**，全程保留脱敏映射日志

> 注：如数据不涉及个人信息，此阶段可跳过。

### 第三阶段：分类型执行清洗

根据数据类型，执行对应清洗流程。详细字段定义见 `references/data_templates.md`。

#### A. 实验/测量数据清洗

执行顺序：

1. **数值列清洗**：
   - 剥离单位文字（如 `W/mK`、`MPa`、`mm²`、`℃`、`%`），只保留纯数值
   - 提取异常符号（↑↓<>±），新增「异常标识」列记录方向
   - 对照 `references/domain_reference.md` 中的阈值范围，超范围值标注「异常待复核」
   - 空值区分处理：空白/NaN 标注为「未测量」；核心指标禁止自动填充；常规指标空值仅备注不补数

2. **时间列清洗**：
   - 统一为 `yyyy-MM-dd` 纯日期格式
   - 剔除时分秒、乱码、手写模糊日期
   - 删除无效文本描述

3. **文本列清洗**：
   - 归一为标准名称，清除乱码、换行、无关字符

#### B. 纵向/时间序列数据清洗

执行顺序：

1. **ID 与标识列清洗**：
   - 按匿名 ID + 基线日期精准去重，合并同一对象多条记录，保留最新有效记录行
   - 关键字段：剔除 >合理上限 或 <0 的异常值，标红待复核，不擅自删除
   - 文本字段标准化

2. **日期列清洗**：
   - 全部统一为 `yyyy-MM-dd`
   - 强制逻辑校验：结束时间 >= 开始时间、观测时间逻辑正确
   - 时间倒置行标注「时间逻辑错误，禁止入模」
   - 剔除模糊时间行

3. **终点事件核心列标准化**（适配 R / SPSS / Python）：
   - 主要终点：事件 = 1、非事件/截尾 = 0
   - 次要终点：事件 = 1、非事件/截尾 = 0
   - 口语化内容全部替换为标准 0/1 编码
   - 可疑案例单独导出待复核清单

4. **时长列**：
   - 基于结束与开始日期自动重新核算
   - 剔除负数、极端异常时长
   - 输出可直接导入 R/Python 做统计分析的格式

#### C. 干预/处理数据清洗

1. **名称标准化**：
   - 商品名/缩写 → 通用名/标准名
   - 常见对照表见 `references/domain_reference.md` 的名称映射部分
   - 未识别名称标注「待人工核对」

2. **参数与单位统一**：
   - 统一为纯数值 + 标准单位
   - 剔除无效文本
   - 空值标注「未记录」，不自动填充

3. **时间逻辑校验**：
   - 结束时间 > 开始时间，否则标错
   - 自动计算处理时长

4. **分类标准化**：
   - 归类为标准分类，参考 `references/domain_reference.md` 分类部分
   - 清除口语化描述

#### D. 分类/编码数据清洗

1. **编码标准化**：
   - 匹配标准编码（如领域标准编码 / 国际标准编码）
   - 操作/工序匹配对应标准编码
   - 拆分主次分类为独立列

2. **数值字段统一**：
   - 统一为数值格式，剔除乱码
   - 时长 = 结束 - 开始，逻辑异常标注
   - 结局标准化

3. **隐私脱敏**（如涉及个人信息）：
   - 编号生成匿名科研 ID
   - 同第二阶段脱敏规则

#### E. 文本数据清洗（NLP 预处理）

1. 清除特殊符号、多余换行、冗余批注、广告、无关水印
2. 脱敏隐私内容
3. AI 提取关键信息，规整为结构化文本，方便后续关键词挖掘

#### F. 报告/图像数据清洗

1. 提取定量指标纯数值
2. 标记结果标准化编码：阳性 = 1、阴性 = 0、待查 = 99
3. 模糊描述单独标记
4. 统一报告日期格式

### 第四阶段：缺失值与去重

**去重规则**：
- 开启「ID + 观察时间」精准去重
- 不删除重复阳性记录（如同一对象多次异常均保留）

**缺失值规则（严禁通用填充）**：
- 核心终点/关键指标空值：高亮标注「人工复核」
- 常规指标空值：同领域同组中位数填充（仅限非关键指标）
- 未做测量的指标：标注「未测量」，留存备注，不填数

### 第五阶段：生成报告与导出

自动生成《数据清洗明细报告》，包含：
- 每列缺失量统计
- 异常值标记统计
- 脱敏条数统计
- 替换/标准化操作明细
- 剔除记录清单及原因

导出 2 份文件：
1. **清洗后建模可用数据表**：适配主流分析工具
2. **异常/可疑数据清单**：单独导出，方便二次核对

存档要求：原始数据、清洗中间数据、最终建模数据分 3 个文件夹存档。

## 使用 `scripts/clean_research_data.py`

核心清洗脚本提供以下函数，按需调用：

- `copy_original(input_path)` — 创建数据副本
- `anonymize_privacy(df, id_cols)` — 隐私脱敏并生成匿名科研 ID
- `clean_measurement_values(df, value_cols)` — 数值剥离单位+异常标记
- `standardize_dates(df, date_cols)` — 日期标准化+逻辑校验
- `standardize_endpoints(df, endpoint_cols)` — 终点标准化
- `standardize_names(df, name_col)` — 通用名/标准名替换
- `clean_code_classification(df, code_col)` — 编码标准化（通用版）
- `handle_missing_domain(df, rules)` — 领域缺失值处理
- `deduplicate_records(df, id_col, date_col)` — 精准去重
- `generate_cleaning_report(df_original, df_cleaned, log)` — 生成清洗报告
- `export_results(df_clean, df_suspicious, output_dir)` — 导出结果文件

## 参考文件

- `references/domain_reference.md` — 领域参考范围、名称映射、编码标准
- `references/data_templates.md` — 各类数据字段定义、清洗规则和执行指令模板
