# -*- coding: utf-8 -*-
"""
pdf_extract.py
从Zotero storage目录提取PDF全文文本。
用法: python pdf_extract.py <zotero_storage_dir> <literature_json> <output_json_path>
  literature_json: zotero_extract.py输出的JSON文件路径（包含items和key列表）
  输出: 为每篇文献附加提取的PDF文本（按storageKey匹配）
"""
import os, json, sys, pdfplumber, re
from pathlib import Path

# Zotero storage key → item key 的映射关系（从storage目录结构读取）
# storage目录中，每个子目录名就是attachment key

def extract_pdf_text(pdf_path, max_chars=None):
    """从单个PDF提取文本"""
    try:
        parts = []
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                t = page.extract_text()
                if t:
                    parts.append(f"[Page {i+1}]\n{t}")
        text = "\n\n".join(parts)
        if max_chars:
            text = text[:max_chars]
        return text, len(pdf.pages)
    except Exception as e:
        return f"ERROR: {e}", 0

def build_storage_key_map(storage_dir):
    """建立storage目录中子目录名（key）到item key的隐式映射"""
    # 通过匹配文件名中的文献作者/年份
    key_map = {}
    if not os.path.isdir(storage_dir):
        return key_map
    for folder in os.listdir(storage_dir):
        folder_path = os.path.join(storage_dir, folder)
        if not os.path.isdir(folder_path):
            continue
        pdfs = [f for f in os.listdir(folder_path)
                if f.lower().endswith('.pdf') and not f.startswith('.')]
        if pdfs:
            # storage key = folder name; pdf filename含作者年份信息
            key_map[folder] = {
                "pdf_file": pdfs[0],
                "pdf_path": os.path.join(folder_path, pdfs[0]),
            }
    return key_map

def fuzzy_match(storage_entry, item):
    """模糊匹配：尝试从item信息中找到对应的storage entry"""
    title = (item.get('title') or '').lower()
    authors = (item.get('authors') or '').lower()
    year = item.get('year', '')

    # 从storage_entry的pdf_file名中提取作者和年份
    pdf_file = storage_entry.get('pdf_file', '').lower()

    # 简单匹配：作者姓氏 + 年份同时出现在pdf文件名中
    # 提取第一作者姓氏
    first_author = authors.split(';')[0].strip()
    if first_author:
        # 取逗号前部分（已处理为 "Last, First" 格式）
        last_name = first_author.split(',')[0].strip().replace(' ', '')
        # 检查是否在pdf文件名中
        if last_name.lower() in pdf_file or authors[:3].lower() in pdf_file:
            if year in pdf_file or year in storage_entry.get('pdf_path', ''):
                return True
    return False

def main():
    args = sys.argv[1:]
    if len(args) < 3:
        print("用法: python pdf_extract.py <storage_dir> <literature_json> <output_json_path>")
        sys.exit(1)

    storage_dir = args[0]
    lit_json_path = args[1]
    output_path = args[2]

    # 读取文献列表
    with open(lit_json_path, 'r', encoding='utf-8') as f:
        lit_data = json.load(f)

    items = lit_data.get('items', []) if isinstance(lit_data, dict) else lit_data

    # 建立storage映射
    storage_map = build_storage_key_map(storage_dir)

    # 逐篇尝试匹配
    results = []
    matched = 0
    for item in items:
        item_key = item.get('key', '')
        storage_key = item.get('storageKey', '')

        pdf_info = None

        # 策略1: 直接用storageKey匹配（标准Zotero附件）
        if storage_key and storage_key in storage_map:
            pdf_info = storage_map[storage_key]
        else:
            # 策略2: fuzzy match by author+year
            for sk, info in storage_map.items():
                if fuzzy_match(info, item):
                    pdf_info = info
                    break

        if pdf_info:
            pdf_path = pdf_info['pdf_path']
            text, n_pages = extract_pdf_text(pdf_path)
            matched += 1
            print(f"  [MATCH] {item_key}: {n_pages}p, {len(text)}chars <- {pdf_info['pdf_file'][:60]}")
        else:
            text = ""
            n_pages = 0
            print(f"  [NO MATCH] {item_key}: {item.get('title','')[:50]}")

        results.append({
            **item,
            "pdf_found": bool(text),
            "n_pages": n_pages,
            "pdf_text": text,
            "pdf_file": pdf_info.get('pdf_file', '') if pdf_info else '',
        })

    output = {"count": len(results), "matched_pdf": matched, "items": results}
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\nDone. Matched PDF: {matched}/{len(results)}")
    print(f"Saved to: {output_path}")

if __name__ == "__main__":
    main()
