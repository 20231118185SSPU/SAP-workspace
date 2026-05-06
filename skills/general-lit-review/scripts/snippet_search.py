# -*- coding: utf-8 -*-
"""
snippet_search.py
关键词正则抽取——从已提取的PDF文本中提取关键数据段落。
用法: python snippet_search.py <pdf_texts_json> <output_json>

通用版：所有搜索模式均为占位符，请根据你的研究领域替换 SEARCH_PATTERNS。
"""
import json, re, sys

# ============================================================
# 搜索模式（请根据你的研究领域替换以下内容）
# ============================================================
# 以下为通用科研关键词示例占位符：
# - 热管理领域：将"核心指标"替换为热阻/热导率/对流系数等
# - 材料领域：将"核心指标"替换为强度/模量/延展性等
# - 电子领域：将"核心指标"替换为功耗/频率/增益等
# 模式格式: "标签": r'(?i)关键词1|关键词2|关键词3'
# (?i) 表示不区分大小写
# ============================================================

SEARCH_PATTERNS = {
    # --- 通用搜索模式（所有领域通用）---
    "Cohort_N":         r'(?i)n\s*=\s*\d+|N\s*=\s*\d+|sample.*\d+|cohort.*\d+|共\d+',
    "P_value":          r'(?i)P\s*[<>=:]?\s*0\.0\d+|P\s*=\s*\.\d+|p.?value|significant',
    "Statistical_HR":    r'(?i)HR\s*[=:]\s*[\d.]+|hazard.*ratio|odds.*ratio|RR\s*[=:]|relative.*risk',
    "Confidence_Interval": r'(?i)CI|confidence.*interval|95%\s*[CI:]|置信区间',
    "Mean_SD":          r'(?i)mean\s*[=:]\s*[\d.]+\s*[±+-]\s*[\d.]+|平均值\s*[±]\s*标准差',
    "Percentage":       r'(?i)\d+\.\d+\s*%|percent|百分比|有效率|达标率',

    # --- 核心指标定义（请替换为你的具体研究指标）---
    # 格式: "指标名": r'(?i)缩写|英文全称|中文名|其他同义名'
    "Core_Parameter_1": r'(?i)【指标英文缩写】|【指标英文全称】|【指标中文名】',
    "Core_Parameter_2": r'(?i)【指标英文缩写】|【指标英文全称】|【指标中文名】',
    "Core_Parameter_3": r'(?i)【指标英文缩写】|【指标英文全称】|【指标中文名】',

    # --- 方法/平台检测 ---
    "Method_Platform":  r'(?i)【检测方法名称】|【设备型号】|【实验平台】|method|platform|measurement|检测|测量|表征',

    # --- 阈值/标准定义 ---
    "Threshold_Cutoff": r'(?i)cut[ -]?off|threshold|临界值|阈值|>=|=<|大于等于|小于等于|标准值',

    # --- 性能/效果结果 ---
    "Performance_Result": r'(?i)improvement|increase|decrease|enhance|reduc|优化|提升|降低|改善|性能|效果',
    "Efficiency":         r'(?i)efficiency|effectiveness|rate|ratio|系数|效率|比率|得率|产率',

    # --- 实验条件/参数 ---
    "Experimental_Condition": r'(?i)condition|parameter|setting|实验条件|工艺参数|温度|pressure|流量|浓度|压力|温度|速度',
    "Control_Group":     r'(?i)control|reference|baseline|standard|对照组|参照组|基准|标准组',
    "Treatment_Group":   r'(?i)treatment|experimental|treated|实验组|处理组|干预组',

    # --- 对比/差异分析 ---
    "Comparison":        r'(?i)compar|vs\.?|versus|differ|signific|对比|比较|差异|显著|优于|劣于',
    "Correlation":       r'(?i)corr|relat|associat|相关性|关联|相关系数|r\s*[=:]\s*[\d.]+',

    # --- 结论/发现 ---
    "Key_Finding":       r'(?i)conclu|finding|result|suggest|indicat|demonstrat|结论|发现|结果表明|证实|表明',
    "Limitation":        r'(?i)limit|caveat|不足|局限|缺陷|需进一步',

    # --- 模型/公式 ---
    "Model_Formula":     r'(?i)model|equation|formula|simulat|numer|公式|模型|仿真|计算',
    "FEA_CFD":          r'(?i)FEA|finite.*element|CFD|computational.*fluid|仿真|模拟|数值',

    # --- 材料/结构表征 ---
    "Material_Property": r'(?i)thermal.*conductivity|mechanical.*strength|viscosity|composition|热导率|强度|粘度|组成',
    "Microstructure":    r'(?i)SEM|TEM|XRD|EDS| morphology|crystal|微观|结构|形貌|晶相',

    # --- 关键词3：批次/样本 ---
    "Batch_Info":        r'(?i)batch|lot|sample|specimen|批次|样品|样本|试件',
}

def extract_snippets(text, keyword, context_chars=200, max_snippets=3):
    """提取关键词周围的上下文片段"""
    pattern = re.compile(keyword)
    snippets = []
    for m in pattern.finditer(text):
        start = max(0, m.start() - context_chars)
        end = min(len(text), m.end() + context_chars)
        snippet = re.sub(r'\s+', ' ', text[start:end]).strip()
        snippets.append(snippet)
        if len(snippets) >= max_snippets:
            break
    return snippets

def extract_numeric(text, patterns):
    """尝试从文本中提取数字（样本量/百分比/HR等）"""
    results = {}
    for name, pat in patterns.items():
        m = re.search(pat, text)
        if m:
            results[name] = m.group(0)
    return results

def analyze_item(item, patterns=SEARCH_PATTERNS):
    """对单篇文献执行全部分析"""
    text = item.get('pdf_text', '')
    if not text:
        return {}

    # 提取摘要段落（前2000字，接近摘要区域）
    abstract_region = text[:3000]

    results = {}
    for cat, pat in patterns.items():
        # 全文献搜索
        results[cat] = extract_snippets(text, pat, context_chars=180, max_snippets=3)
        # 摘要区域优先
        abstract_snippets = extract_snippets(abstract_region, pat, context_chars=180, max_snippets=2)
        if abstract_snippets:
            results[f"{cat}_abstract"] = abstract_snippets

    return results

def main():
    args = sys.argv[1:]
    if len(args) < 2:
        print("用法: python snippet_search.py <pdf_texts_json> <output_json>")
        sys.exit(1)

    pdf_json_path = args[0]
    output_path = args[1]

    with open(pdf_json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    items = data.get('items', []) if isinstance(data, dict) else data

    print(f"Processing {len(items)} items...")

    all_results = {}
    for item in items:
        key = item.get('key', item.get('itemID', 'unknown'))
        title = item.get('title', '')[:80]
        text_len = len(item.get('pdf_text', ''))

        analysis = analyze_item(item)

        # 摘要关键数据（优先保留前几条）
        summary = {}
        for cat, snippets in analysis.items():
            if snippets:
                summary[cat] = snippets

        all_results[key] = {
            "title": title,
            "year": item.get('year', ''),
            "journal": item.get('journal', ''),
            "pdf_found": item.get('pdf_found', False),
            "text_len": text_len,
            "analysis": summary,
            # 保留摘要区域前2000字（便于后续LLM分析）
            "abstract_region": item.get('pdf_text', '')[:2000],
        }

        found_cats = list(summary.keys())
        print(f"  {key}: {len(found_cats)} categories matched | {text_len} chars")

    output = {"total": len(all_results), "items": all_results}
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\nDone. Saved to {output_path}")

if __name__ == "__main__":
    main()
