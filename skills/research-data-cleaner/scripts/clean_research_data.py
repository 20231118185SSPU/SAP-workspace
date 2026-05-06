#!/usr/bin/env python3
"""
通用科研数据清洗脚本
General Research Data Cleaning Script

功能：隐私脱敏、数值清洗与单位剥离、日期标准化、分类标签标准化、
     缺失值处理、去重、异常标注、清洗报告生成。

适用场景：实验室测量数据、工程测试数据、传感器数据、仿真输出数据、
          回顾性研究数据、问卷/调查数据等各类科研数据。

使用方式：import 后按需调用函数，或通过命令行执行完整清洗流程
"""

import pandas as pd
import numpy as np
import re
import os
import json
import hashlib
import uuid
from datetime import datetime
from pathlib import Path
from copy import deepcopy
from typing import Dict, List, Optional, Tuple, Any, Callable


# ============================================================
# 通用科研参考阈值（请根据具体研究领域替换）
# ============================================================

# 格式: 'col_key': {'name': '显示名称', 'unit': '单位', 'low': 下限, 'high': 上限,
#                   'critical_low': 极低阈值, 'critical_high': 极高阈值}
# 【说明】以下为通用理工科参考范围示例，请替换为你的具体领域参数
MEASUREMENT_THRESHOLDS = {
    # 温度类
    'temperature': {'name': '温度', 'unit': '°C', 'low': -40, 'high': 200, 'critical_low': -60, 'critical_high': 300},
    'surface_temp': {'name': '表面温度', 'unit': '°C', 'low': -20, 'high': 500, 'critical_low': -40, 'critical_high': 800},
    'ambient_temp': {'name': '环境温度', 'unit': '°C', 'low': 0, 'high': 50, 'critical_low': -10, 'critical_high': 80},

    # 压力/应力类
    'pressure': {'name': '压力', 'unit': 'MPa', 'low': 0, 'high': 100, 'critical_low': -1, 'critical_high': 200},
    'stress': {'name': '应力', 'unit': 'MPa', 'low': 0, 'high': 1000, 'critical_low': -10, 'critical_high': 2000},
    'strain': {'name': '应变', 'unit': '%', 'low': 0, 'high': 5, 'critical_low': -0.1, 'critical_high': 10},

    # 热物性参数
    'thermal_conductivity': {'name': '热导率', 'unit': 'W/(m·K)', 'low': 0.01, 'high': 500, 'critical_low': 0, 'critical_high': 1000},
    'heat_flux': {'name': '热流密度', 'unit': 'kW/m²', 'low': 0, 'high': 1000, 'critical_low': -10, 'critical_high': 5000},
    'heat_transfer_coeff': {'name': '对流换热系数', 'unit': 'W/(m²·K)', 'low': 1, 'high': 50000, 'critical_low': 0, 'critical_high': 100000},

    # 流量/速度类
    'flow_rate': {'name': '体积流量', 'unit': 'L/min', 'low': 0, 'high': 100, 'critical_low': -1, 'critical_high': 500},
    'velocity': {'name': '流速', 'unit': 'm/s', 'low': 0, 'high': 50, 'critical_low': -1, 'critical_high': 100},

    # 电学参数
    'voltage': {'name': '电压', 'unit': 'V', 'low': 0, 'high': 400, 'critical_low': -10, 'critical_high': 500},
    'current': {'name': '电流', 'unit': 'A', 'low': 0, 'high': 20, 'critical_low': -1, 'critical_high': 50},
    'power': {'name': '功率', 'unit': 'W', 'low': 0, 'high': 5000, 'critical_low': -10, 'critical_high': 10000},
    'resistance': {'name': '电阻', 'unit': 'Ω', 'low': 0, 'high': 1e6, 'critical_low': -100, 'critical_high': 1e7},

    # 浓度/pH
    'concentration': {'name': '浓度', 'unit': 'mol/L', 'low': 0, 'high': 10, 'critical_low': -0.1, 'critical_high': 20},
    'ph': {'name': 'pH值', 'unit': '', 'low': 0, 'high': 14, 'critical_low': -1, 'critical_high': 15},
    'conductivity': {'name': '电导率', 'unit': 'S/m', 'low': 0, 'high': 100, 'critical_low': -1, 'critical_high': 500},

    # 通用参数
    'dimension': {'name': '几何尺寸', 'unit': 'mm', 'low': 0, 'high': 1000, 'critical_low': -10, 'critical_high': 5000},
    'mass': {'name': '质量', 'unit': 'g', 'low': 0, 'high': 10000, 'critical_low': -1, 'critical_high': 50000},
    'time': {'name': '时长', 'unit': 's', 'low': 0, 'high': 86400, 'critical_low': -1, 'critical_high': 1e6},
}

# ============================================================
# 清洗日志
# ============================================================

class CleaningLog:
    """清洗操作日志记录器"""

    def __init__(self):
        self.entries = []

    def log(self, step: str, action: str, detail: str, affected_count: int = 0):
        self.entries.append({
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'step': step,
            'action': action,
            'detail': detail,
            'affected_count': affected_count
        })

    def to_dict(self) -> List[Dict]:
        return deepcopy(self.entries)

    def to_json(self, filepath: str):
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.entries, f, ensure_ascii=False, indent=2)

    def summary(self) -> Dict:
        stats = {}
        for entry in self.entries:
            step = entry['step']
            if step not in stats:
                stats[step] = {'actions': [], 'total_affected': 0}
            stats[step]['actions'].append(entry['action'])
            stats[step]['total_affected'] += entry['affected_count']
        return stats


# ============================================================
# 核心清洗函数
# ============================================================

def copy_original(input_path: str, output_dir: Optional[str] = None) -> Tuple[str, str]:
    """
    创建原始数据副本，保留溯源路径。

    Args:
        input_path: 原始数据文件路径（Excel 或 CSV）
        output_dir: 输出目录，默认为 input_path 同级目录下的 cleaned/ 子目录

    Returns:
        (copy_path, trace_id) - 副本路径和溯源 ID
    """
    input_path = os.path.abspath(input_path)
    trace_id = hashlib.md5(f"{input_path}{datetime.now().isoformat()}".encode()).hexdigest()[:12]

    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(input_path), 'cleaned')

    os.makedirs(output_dir, exist_ok=True)

    ext = os.path.splitext(input_path)[1].lower()
    base_name = os.path.splitext(os.path.basename(input_path))[0]
    copy_path = os.path.join(output_dir, f"{base_name}_副本_{trace_id}{ext}")

    if ext in ('.xlsx', '.xls'):
        df = pd.read_excel(input_path)
        df.to_excel(copy_path, index=False)
    else:
        df = pd.read_csv(input_path, encoding='utf-8-sig', low_memory=False)
        df.to_csv(copy_path, index=False, encoding='utf-8-sig')

    trace_info = {
        'trace_id': trace_id,
        'original_path': input_path,
        'copy_path': copy_path,
        'created_at': datetime.now().isoformat(),
        'original_hash': hashlib.md5(open(input_path, 'rb').read()).hexdigest()
    }
    trace_path = os.path.join(output_dir, f"trace_{trace_id}.json")
    with open(trace_path, 'w', encoding='utf-8') as f:
        json.dump(trace_info, f, ensure_ascii=False, indent=2)

    return copy_path, trace_id


def anonymize_privacy(
    df: pd.DataFrame,
    id_cols: List[str],
    log: Optional[CleaningLog] = None
) -> Tuple[pd.DataFrame, Dict[str, str]]:
    """
    隐私脱敏并生成匿名科研 ID。

    对姓名脱敏为 X**，手机号中间4位打码，身份证保留前6后4，
    生成 UUID 格式的匿名科研 ID。

    Args:
        df: 原始 DataFrame
        id_cols: 需要脱敏的列名列表（自动识别姓名/手机/身份证）
        log: 清洗日志记录器

    Returns:
        (脱敏后 DataFrame, 脱敏映射字典)
    """
    df = df.copy()
    anonym_map = {}
    anon_id_map = {}
    privacy_log = CleaningLog() if log is None else log

    for col in df.columns:
        col_lower = col.lower().strip()

        # 姓名脱敏
        if any(k in col_lower for k in ['姓名', 'name', 'subject_name', '受试者姓名']):
            for idx, val in df[col].items():
                if pd.notna(val) and str(val).strip():
                    original = str(val).strip()
                    anonymized = 'X**'
                    anonym_map[f"{col}_{idx}"] = {'original': original, 'anonymized': anonymized}
                    df.at[idx, col] = anonymized
            privacy_log.log('隐私脱敏', '姓名脱敏', f'列 [{col}] 已脱敏为 X**', len(anonym_map))

        # 手机号脱敏
        elif any(k in col_lower for k in ['手机', 'phone', 'tel', '联系电话']):
            count = 0
            for idx, val in df[col].items():
                if pd.notna(val) and str(val).strip():
                    phone = re.sub(r'\D', '', str(val).strip())
                    if len(phone) >= 11:
                        masked = phone[:3] + '****' + phone[7:]
                        anonym_map[f"{col}_{idx}"] = {'original': str(val).strip(), 'anonymized': masked}
                        df.at[idx, col] = masked
                        count += 1
            privacy_log.log('隐私脱敏', '手机号脱敏', f'列 [{col}] 已脱敏 {count} 条', count)

        # 身份证脱敏
        elif any(k in col_lower for k in ['身份证', 'id_card', 'idcard']):
            count = 0
            for idx, val in df[col].items():
                if pd.notna(val) and str(val).strip():
                    id_num = re.sub(r'\D', '', str(val).strip())
                    if len(id_num) >= 15:
                        if len(id_num) == 18:
                            masked = id_num[:6] + '********' + id_num[14:]
                        else:
                            masked = id_num[:6] + '******' + id_num[12:]
                        anonym_map[f"{col}_{idx}"] = {'original': str(val).strip(), 'anonymized': masked}
                        df.at[idx, col] = masked
                        count += 1
            privacy_log.log('隐私脱敏', '身份证脱敏', f'列 [{col}] 已脱敏 {count} 条', count)

        # 住址脱敏
        elif any(k in col_lower for k in ['住址', '地址', 'address']):
            count = 0
            for idx, val in df[col].items():
                if pd.notna(val) and str(val).strip():
                    anonym_map[f"{col}_{idx}"] = {'original': str(val).strip(), 'anonymized': '[已脱敏]'}
                    df.at[idx, col] = '[已脱敏]'
                    count += 1
            privacy_log.log('隐私脱敏', '住址脱敏', f'列 [{col}] 已脱敏 {count} 条', count)

        # 原始编号：保留原值，新增匿名科研 ID
        elif any(k in col_lower for k in ['原始编号', 'subject_id', 'patient_id', 'participant_id', '样本编号', 'sample_id']):
            if '匿名科研_ID' not in df.columns:
                df['匿名科研_ID'] = ''
                count = 0
                for idx in df.index:
                    anon_id = f"ANO-{uuid.uuid4().hex[:10].upper()}"
                    df.at[idx, '匿名科研_ID'] = anon_id
                    original_val = str(df.at[idx, col]) if pd.notna(df.at[idx, col]) else ''
                    anon_id_map[original_val] = anon_id
                    count += 1
                privacy_log.log('隐私脱敏', '生成匿名科研ID', f'基于列 [{col}] 生成 {count} 个匿名科研ID', count)

    return df, anonym_map


def clean_measurement_values(
    df: pd.DataFrame,
    value_cols: Optional[List[str]] = None,
    thresholds: Optional[Dict] = None,
    log: Optional[CleaningLog] = None
) -> pd.DataFrame:
    """
    测量数值剥离单位 + 异常标记。

    从测量值中提取纯数值，分离单位文字和方向符号（↑↓<>±），
    根据参考阈值标注超范围异常值。

    Args:
        df: 包含测量数据的 DataFrame
        value_cols: 测量列名列表，如不指定则自动匹配 MEASUREMENT_THRESHOLDS
        thresholds: 自定义阈值字典（覆盖默认阈值）
        log: 清洗日志记录器

    Returns:
        清洗后的 DataFrame
    """
    df = df.copy()
    clean_log = CleaningLog() if log is None else log
    ref = thresholds or MEASUREMENT_THRESHOLDS

    # 自动匹配列名
    if value_cols is None:
        value_cols = []
        col_mapping = {
            'temperature': ['temperature', 'temp', '温度', 't_', '表面温度', '环境温度'],
            'surface_temp': ['surface_temp', 'surface', '表面温度'],
            'ambient_temp': ['ambient', '环境温度', '室温'],
            'pressure': ['pressure', '压力', '压强'],
            'stress': ['stress', '应力'],
            'strain': ['strain', '应变'],
            'thermal_conductivity': ['thermal_conductivity', 'k_', '热导率', '导热系数'],
            'heat_flux': ['heat_flux', 'q_', '热流', '热通量'],
            'heat_transfer_coeff': ['htc', 'convection', '对流系数', '换热系数', 'h_'],
            'flow_rate': ['flow', 'flow_rate', '流量'],
            'velocity': ['velocity', 'v_', '流速', '速度'],
            'voltage': ['voltage', 'v_', '电压'],
            'current': ['current', 'i_', '电流'],
            'power': ['power', 'p_', 'w_', '功率'],
            'resistance': ['resistance', 'r_', '电阻'],
            'concentration': ['concentration', 'c_', '浓度'],
            'ph': ['ph', 'pH'],
            'conductivity': ['conductivity', '电导率'],
            'dimension': ['dimension', '尺寸', 'length', 'width', '高度', '直径'],
            'mass': ['mass', 'm_', '质量', '重量'],
            'time': ['duration', 'time_', '时长', '持续时间'],
        }
        for col in df.columns:
            col_lower = col.lower().strip()
            for key, aliases in col_mapping.items():
                if any(alias in col_lower for alias in aliases):
                    value_cols.append(col)
                    break

    # 添加异常标识列
    if '测量异常标识' not in df.columns:
        df['测量异常标识'] = ''

    for col in value_cols:
        if col not in df.columns:
            continue

        matched_key = None
        col_lower = col.lower().strip()
        for key, threshold in ref.items():
            if any(alias in col_lower for alias in [key, threshold['name'], threshold.get('unit', '')]):
                matched_key = key
                break

        count_stripped = 0
        count_anomaly = 0
        count_empty = 0

        for idx, val in df[col].items():
            if pd.isna(val) or str(val).strip() == '' or str(val).strip().lower() in ('nan', 'none', 'null', '-', 'N/A'):
                df.at[idx, col] = np.nan
                count_empty += 1
                continue

            val_str = str(val).strip()

            # 提取方向符号
            direction = ''
            if '↑' in val_str or '>' in val_str:
                direction = '偏高'
            elif '↓' in val_str or '<' in val_str:
                direction = '偏低'
            elif '±' in val_str:
                direction = '临界'

            # 提取纯数值
            numeric_match = re.search(r'[\-+]?\d*\.?\d+(?:[eE][\-+]?\d+)?', val_str)
            if numeric_match:
                try:
                    numeric_val = float(numeric_match.group())
                    df.at[idx, col] = numeric_val
                    count_stripped += 1

                    # 基于阈值自动判断方向
                    if matched_key and direction == '':
                        threshold = ref[matched_key]
                        if numeric_val < threshold['low']:
                            direction = '偏低'
                        elif numeric_val > threshold['high']:
                            direction = '偏高'

                    # 标注极值
                    if matched_key:
                        threshold = ref[matched_key]
                        if numeric_val < threshold.get('critical_low', threshold['low']) or \
                           numeric_val > threshold.get('critical_high', threshold['high']):
                            direction = f'{direction}（极值待复核）'

                    if direction:
                        existing = df.at[idx, '测量异常标识']
                        if existing and str(existing).strip():
                            df.at[idx, '测量异常标识'] = f"{existing}; {col}: {direction}"
                        else:
                            df.at[idx, '测量异常标识'] = f"{col}: {direction}"
                        count_anomaly += 1
                except (ValueError, OverflowError):
                    pass

        clean_log.log('数值清洗', f'列 [{col}]',
                      f'剥离单位 {count_stripped} 条, 标注异常 {count_anomaly} 条, 空值 {count_empty} 条',
                      count_stripped + count_anomaly + count_empty)

    return df


def standardize_dates(
    df: pd.DataFrame,
    date_cols: Optional[List[str]] = None,
    check_logic: bool = True,
    start_col: Optional[str] = None,
    end_col: Optional[str] = None,
    log: Optional[CleaningLog] = None
) -> pd.DataFrame:
    """
    日期标准化 + 逻辑校验。

    将所有日期统一为 yyyy-MM-dd 格式，可选执行时间逻辑校验。

    Args:
        df: 包含日期列的 DataFrame
        date_cols: 日期列名列表，不指定则自动识别含日期关键字的列
        check_logic: 是否执行时间逻辑校验
        start_col: 起始时间列名（如不指定自动识别）
        end_col: 结束时间列名（如不指定自动识别）
        log: 清洗日志记录器

    Returns:
        清洗后的 DataFrame
    """
    df = df.copy()
    date_log = CleaningLog() if log is None else log

    if date_cols is None:
        date_cols = []
        date_keywords = ['日期', '时间', 'date', 'time', '开始', '结束', 'start', 'end',
                          '测量日期', '采集日期', '实验日期', '送检日期', '观测日期']
        for col in df.columns:
            col_lower = col.lower()
            if any(k in col_lower for k in date_keywords):
                date_cols.append(col)

    invalid_patterns = ['近日', '复查', '术前', '术后', '不详', '多年前', '数月后', '不清楚', '未知', '待定']

    for col in date_cols:
        if col not in df.columns:
            continue

        count_standardized = 0
        count_invalid = 0

        for idx, val in df[col].items():
            if pd.isna(val) or str(val).strip() == '':
                continue

            val_str = str(val).strip()

            if any(p in val_str for p in invalid_patterns):
                df.at[idx, col] = None
                count_invalid += 1
                continue

            parsed = None
            date_formats = [
                '%Y-%m-%d', '%Y/%m/%d', '%Y年%m月%d日',
                '%Y.%m.%d', '%Y%m%d', '%Y-%m-%d %H:%M:%S',
                '%Y/%m/%d %H:%M:%S',
            ]
            for fmt in date_formats:
                try:
                    parsed = datetime.strptime(val_str, fmt).strftime('%Y-%m-%d')
                    break
                except ValueError:
                    continue

            if parsed:
                df.at[idx, col] = parsed
                count_standardized += 1
            else:
                df.at[idx, col] = None
                count_invalid += 1

        date_log.log('日期标准化', f'列 [{col}]',
                     f'标准化 {count_standardized} 条, 无效标记 {count_invalid} 条',
                     count_standardized + count_invalid)

    # 时间逻辑校验
    if check_logic:
        if start_col is None or end_col is None:
            for col in df.columns:
                col_lower = col.lower()
                if not start_col and any(k in col_lower for k in ['开始', 'start', '起始']):
                    start_col = col
                elif not end_col and any(k in col_lower for k in ['结束', 'end', '截止', '观测结束']):
                    end_col = col

        if start_col and end_col and '时间逻辑错误' not in df.columns:
            df['时间逻辑错误'] = ''
            count_logic_error = 0
            for idx in df.index:
                errors = []
                start_val = df.at[idx, start_col]
                end_val = df.at[idx, end_col]

                if start_val and end_val:
                    try:
                        d1 = datetime.strptime(str(start_val), '%Y-%m-%d')
                        d2 = datetime.strptime(str(end_val), '%Y-%m-%d')
                        if d2 < d1:
                            errors.append('结束时间早于开始时间')
                    except ValueError:
                        pass

                if errors:
                    df.at[idx, '时间逻辑错误'] = '；'.join(errors) + '，禁止入模'
                    count_logic_error += 1

            if count_logic_error > 0:
                date_log.log('日期校验', '时间逻辑校验',
                             f'发现 {count_logic_error} 条时间逻辑错误', count_logic_error)

    return df


def standardize_labels(
    df: pd.DataFrame,
    label_col: str,
    standard_map: Dict[str, str],
    log: Optional[CleaningLog] = None
) -> pd.DataFrame:
    """
    分类标签标准化。将任意格式的分类标签统一为标准值。

    Args:
        df: 包含分类标签的 DataFrame
        label_col: 标签列名
        standard_map: 标准化映射字典 {原值: 标准值}
        log: 清洗日志记录器

    Returns:
        清洗后的 DataFrame
    """
    df = df.copy()
    label_log = CleaningLog() if log is None else log

    if label_col not in df.columns:
        label_log.log('标签标准化', '错误', f'列 [{label_col}] 不存在', 0)
        return df

    count_replaced = 0
    count_unknown = 0

    for idx, val in df[label_col].items():
        if pd.isna(val) or str(val).strip() == '':
            continue
        val_str = str(val).strip()
        for original, standard in standard_map.items():
            if original.lower() == val_str.lower() or original in val_str:
                df.at[idx, label_col] = standard
                count_replaced += 1
                break
        else:
            count_unknown += 1

    label_log.log('标签标准化', f'列 [{label_col}]',
                  f'标准化 {count_replaced} 条, 未识别 {count_unknown} 条待人工核对',
                  count_replaced + count_unknown)

    return df


def standardize_numeric_field(
    df: pd.DataFrame,
    col: str,
    log: Optional[CleaningLog] = None
) -> pd.DataFrame:
    """
    数值字段统一。将口语化/混合编码统一为数值格式（0/1）。

    适用场景：事件标记、成功/失败、阳性/阴性等二元结果字段。

    Args:
        df: 包含数值字段的 DataFrame
        col: 列名
        log: 清洗日志记录器

    Returns:
        清洗后的 DataFrame
    """
    df = df.copy()
    num_log = CleaningLog() if log is None else log

    if col not in df.columns:
        num_log.log('数值标准化', '错误', f'列 [{col}] 不存在', 0)
        return df

    positive_set = {'1', 'yes', 'y', 'true', '成功', '阳性', '通过', '是', '有效', '发生', '1.0'}
    negative_set = {'0', 'no', 'n', 'false', '失败', '阴性', '不通过', '否', '无效', '未发生', '0.0'}
    uncertain_set = ['可疑', '待定', '不确定', '疑似']

    count_std = 0
    count_uncertain = 0

    for idx, val in df[col].items():
        if pd.isna(val) or str(val).strip() == '':
            continue
        val_str = str(val).strip().lower()

        if val_str in positive_set:
            df.at[idx, col] = 1
            count_std += 1
        elif val_str in negative_set:
            df.at[idx, col] = 0
            count_std += 1
        elif any(u in str(val).strip() for u in uncertain_set):
            df.at[idx, col] = 99  # 可疑标记
            count_uncertain += 1

    num_log.log('数值标准化', f'列 [{col}]',
                f'标准化 {count_std} 条, 可疑 {count_uncertain} 条',
                count_std + count_uncertain)

    return df


def deduplicate_records(
    df: pd.DataFrame,
    id_col: str = '匿名科研_ID',
    date_col: Optional[str] = None,
    log: Optional[CleaningLog] = None
) -> pd.DataFrame:
    """
    精准去重。基于样本/对象 ID + 观测时间去重，
    合并同一对象多条记录，保留最新有效数据。

    Args:
        df: 待去重的 DataFrame
        id_col: 样本/对象标识列名
        date_col: 日期列名（用于保留最新记录）
        log: 清洗日志记录器

    Returns:
        去重后的 DataFrame
    """
    df = df.copy()
    dedup_log = CleaningLog() if log is None else log

    original_count = len(df)

    if id_col not in df.columns:
        dedup_log.log('去重', '错误', f'列 [{id_col}] 不存在，跳过去重', 0)
        return df

    if date_col and date_col in df.columns:
        df['_sort_date'] = pd.to_datetime(df[date_col], errors='coerce')
        df_sorted = df.sort_values([id_col, '_sort_date'], ascending=[True, False])
        df_deduped = df_sorted.drop_duplicates(subset=[id_col], keep='first')
        df_deduped = df_deduped.drop(columns=['_sort_date'])
    else:
        df_deduped = df.drop_duplicates(subset=[id_col], keep='last')

    deduped_count = len(df_deduped)
    removed_count = original_count - deduped_count

    dedup_log.log('去重', '精准去重',
                  f'原始 {original_count} 行 → 去重后 {deduped_count} 行，移除 {removed_count} 条重复记录',
                  removed_count)

    return df_deduped.reset_index(drop=True)


def handle_missing_domain(
    df: pd.DataFrame,
    rules: Optional[Dict[str, str]] = None,
    log: Optional[CleaningLog] = None
) -> pd.DataFrame:
    """
    科研缺失值处理。遵循领域规则，不盲目填充。

    规则：
    - 核心终点/关键指标空值：标注「人工复核」
    - 常规测量空值：保留空值不填充
    - 不自动用均值/中位数填充核心指标

    Args:
        df: 待处理的 DataFrame
        rules: 自定义缺失值处理规则 {列名: 处理方式}
               处理方式: 'forbid_fill'（禁止填充）/'median'（领域同组中位数）/'zero'（填零）
        log: 清洗日志记录器

    Returns:
        处理后的 DataFrame
    """
    df = df.copy()
    missing_log = CleaningLog() if log is None else log

    # 核心指标列（禁止自动填充）
    critical_keywords = ['终点', 'outcome', 'event', '主要结果', 'primary', '结论', '核心指标']
    critical_cols = [col for col in df.columns if any(k in col.lower() for k in critical_keywords)]

    for col in critical_cols:
        if col in df.columns:
            null_count = df[col].isna().sum()
            if null_count > 0:
                if '待复核' not in df.columns:
                    df['待复核'] = ''
                for idx in df[df[col].isna()].index:
                    existing = df.at[idx, '待复核']
                    if existing and str(existing).strip():
                        df.at[idx, '待复核'] = f"{existing}; [{col}] 核心指标空值-人工复核"
                    else:
                        df.at[idx, '待复核'] = f"[{col}] 核心指标空值-人工复核"
                missing_log.log('缺失值处理', '核心指标空值',
                                f'列 [{col}] {null_count} 条空值已标记人工复核', null_count)

    # 应用自定义规则
    if rules:
        for col, action in rules.items():
            if col not in df.columns:
                continue
            null_count = df[col].isna().sum()
            if null_count == 0:
                continue

            if action == 'forbid_fill':
                missing_log.log('缺失值处理', f'列 [{col}]', f'{null_count} 条空值已标注（禁止自动填充）', null_count)
            elif action == 'zero':
                df[col] = df[col].fillna(0)
                missing_log.log('缺失值处理', f'列 [{col}]', f'{null_count} 条空值已填零', null_count)
            elif action == 'median':
                median_val = df[col].median()
                df[col] = df[col].fillna(median_val)
                missing_log.log('缺失值处理', f'列 [{col}]', f'{null_count} 条空值已填中位数 {median_val}', null_count)

    return df


def generate_cleaning_report(
    df_original: pd.DataFrame,
    df_cleaned: pd.DataFrame,
    log: CleaningLog,
    output_path: Optional[str] = None
) -> str:
    """
    生成《科研数据清洗明细报告》。

    Args:
        df_original: 原始 DataFrame
        df_cleaned: 清洗后 DataFrame
        log: 清洗日志
        output_path: 报告输出路径

    Returns:
        报告文件路径
    """
    if output_path is None:
        output_path = os.path.join(os.getcwd(), '科研数据清洗明细报告.txt')

    report_lines = []
    report_lines.append('=' * 70)
    report_lines.append('           科研数据清洗明细报告')
    report_lines.append(f'           生成时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    report_lines.append('=' * 70)
    report_lines.append('')

    report_lines.append('【基本信息】')
    report_lines.append(f'原始数据行数：{len(df_original)}')
    report_lines.append(f'原始数据列数：{len(df_original.columns)}')
    report_lines.append(f'清洗后数据行数：{len(df_cleaned)}')
    report_lines.append(f'清洗后列数：{len(df_cleaned.columns)}')
    report_lines.append('')

    report_lines.append('【各列缺失量统计】')
    for col in df_cleaned.columns:
        null_count = df_cleaned[col].isna().sum()
        empty_count = (df_cleaned[col].astype(str).str.strip() == '').sum()
        if null_count > 0 or empty_count > 0:
            report_lines.append(f'  {col}: 缺失 {null_count} 条, 空值 {empty_count} 条')
    report_lines.append('')

    report_lines.append('【异常标记统计】')
    for anomaly_col in ['测量异常标识', '时间逻辑错误', '待复核']:
        if anomaly_col in df_cleaned.columns:
            non_empty = df_cleaned[anomaly_col].astype(str).str.strip() != ''
            count = non_empty.sum()
            if count > 0:
                report_lines.append(f'  {anomaly_col}: {count} 条')

    report_lines.append('')
    report_lines.append('【清洗操作日志】')
    for entry in log.to_dict():
        report_lines.append(
            f"  [{entry['timestamp']}] {entry['step']} - {entry['action']}: "
            f"{entry['detail']} (影响 {entry['affected_count']} 条)"
        )
    report_lines.append('')

    report_lines.append('【列变更记录】')
    original_cols = set(df_original.columns)
    cleaned_cols = set(df_cleaned.columns)
    added = cleaned_cols - original_cols
    removed = original_cols - cleaned_cols
    if added:
        report_lines.append(f'  新增列：{", ".join(sorted(added))}')
    if removed:
        report_lines.append(f'  移除列：{", ".join(sorted(removed))}')
    if not added and not removed:
        report_lines.append('  无列变更')
    report_lines.append('')

    report_lines.append('=' * 70)
    report_lines.append('           报告结束')
    report_lines.append('=' * 70)

    report_text = '\n'.join(report_lines)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report_text)

    return output_path


def export_results(
    df_clean: pd.DataFrame,
    df_suspicious: Optional[pd.DataFrame] = None,
    output_dir: str = './cleaned_output',
    log: Optional[CleaningLog] = None,
    original_df: Optional[pd.DataFrame] = None
) -> Dict[str, str]:
    """
    导出清洗结果。生成建模可用数据表和异常/可疑数据清单。

    Args:
        df_clean: 清洗后数据
        df_suspicious: 可疑数据（如不提供则自动从待复核列提取）
        output_dir: 输出目录
        log: 清洗日志
        original_df: 原始数据（用于生成报告）

    Returns:
        导出文件路径字典
    """
    export_log = CleaningLog() if log is None else log
    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    results = {}

    clean_path = os.path.join(output_dir, f'清洗后建模数据_{timestamp}.xlsx')
    if isinstance(df_clean, pd.DataFrame):
        df_clean.to_excel(clean_path, index=False)
        results['clean_data'] = clean_path
        export_log.log('导出', '建模可用数据', f'导出至 {clean_path}', len(df_clean))

    if df_suspicious is not None and len(df_suspicious) > 0:
        suspicious_path = os.path.join(output_dir, f'可疑数据清单_{timestamp}.xlsx')
        df_suspicious.to_excel(suspicious_path, index=False)
        results['suspicious_data'] = suspicious_path
        export_log.log('导出', '可疑数据清单', f'导出至 {suspicious_path}', len(df_suspicious))
    elif isinstance(df_clean, pd.DataFrame) and '待复核' in df_clean.columns:
        suspicious_rows = df_clean[df_clean['待复核'].astype(str).str.strip() != '']
        if len(suspicious_rows) > 0:
            suspicious_path = os.path.join(output_dir, f'可疑数据清单_{timestamp}.xlsx')
            suspicious_rows.to_excel(suspicious_path, index=False)
            results['suspicious_data'] = suspicious_path
            export_log.log('导出', '可疑数据清单', f'导出至 {suspicious_path}', len(suspicious_rows))

    if original_df is not None and isinstance(original_df, pd.DataFrame):
        report_path = os.path.join(output_dir, f'科研数据清洗明细报告_{timestamp}.txt')
        generate_cleaning_report(original_df, df_clean, export_log, report_path)
        results['cleaning_report'] = report_path

    return results


# ============================================================
# 完整清洗流程（一键执行）
# ============================================================

def full_cleaning_pipeline(
    input_path: str,
    data_type: str = 'measurement',
    output_dir: Optional[str] = None,
    export: bool = True,
    custom_thresholds: Optional[Dict] = None
) -> Dict[str, Any]:
    """
    完整清洗流程一键执行。

    Args:
        input_path: 输入数据文件路径（Excel/CSV）
        data_type: 数据类型
                   - 'measurement': 实验室测量数据
                   - 'longitudinal': 纵向/时间序列数据
                   - 'process': 工艺/处理参数数据
                   - 'classification': 分类/编码数据
                   - 'survey': 问卷/调查数据
                   - 'text': 文本/日志数据
        output_dir: 输出目录
        export: 是否导出结果文件
        custom_thresholds: 自定义测量阈值（覆盖默认阈值）

    Returns:
        包含清洗结果和日志的字典
    """
    log = CleaningLog()

    copy_path, trace_id = copy_original(input_path, output_dir)
    log.log('前置准备', '数据副本创建', f'副本路径: {copy_path}, 溯源ID: {trace_id}')

    ext = os.path.splitext(copy_path)[1].lower()
    if ext in ('.xlsx', '.xls'):
        df = pd.read_excel(copy_path)
    else:
        df = pd.read_csv(copy_path, encoding='utf-8-sig', low_memory=False)

    df_original = df.copy()
    log.log('前置准备', '数据读取', f'读取 {len(df)} 行 × {len(df.columns)} 列', len(df))

    # Step 1: 隐私脱敏
    id_cols = [col for col in df.columns if any(k in col.lower() for k in
              ['姓名', '手机', '身份证', '住址', 'name', 'phone', 'id', 'subject', 'participant'])]
    if id_cols:
        df, anonym_map = anonymize_privacy(df, id_cols, log)

    # Step 2: 测量数据清洗
    if data_type == 'measurement':
        df = clean_measurement_values(df, thresholds=custom_thresholds, log=log)
        df = standardize_dates(df, log=log)

    # Step 3: 纵向时间序列数据
    elif data_type in ('longitudinal', 'time_series'):
        df = standardize_dates(df, check_logic=True, log=log)
        if '匿名科研_ID' in df.columns:
            df = deduplicate_records(df, log=log)

    # Step 4: 工艺/处理数据
    elif data_type in ('process', 'process_params'):
        df = standardize_dates(df, log=log)
        df = clean_measurement_values(df, thresholds=custom_thresholds, log=log)

    # Step 5: 分类/编码数据
    elif data_type in ('classification', 'coded'):
        for col in df.columns:
            if df[col].dtype == object:
                unique_vals = df[col].dropna().unique()
                if set(str(v) for v in unique_vals).issubset({'0', '1', 'yes', 'no', 'y', 'n', 'true', 'false', '成功', '失败', '阳性', '阴性', '是', '否'}):
                    df = standardize_numeric_field(df, col, log=log)

    # Step 6: 缺失值处理
    df = handle_missing_domain(df, log=log)

    result = {
        'trace_id': trace_id,
        'cleaned_df': df,
        'log': log.to_dict(),
        'anonym_map': anonym_map if id_cols else {},
        'original_rows': len(df_original),
        'cleaned_rows': len(df),
    }

    if export:
        actual_output_dir = output_dir or os.path.join(os.path.dirname(input_path), 'cleaned_output')
        export_results(df, output_dir=actual_output_dir, log=log, original_df=df_original)
        result['output_dir'] = actual_output_dir

    return result


# ============================================================
# 命令行入口
# ============================================================

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='通用科研数据清洗工具')
    parser.add_argument('input', help='输入数据文件路径（Excel/CSV）')
    parser.add_argument('--type', '-t', default='measurement',
                        choices=['measurement', 'longitudinal', 'process', 'classification', 'survey', 'text'],
                        help='数据类型：measurement=测量数据, longitudinal=纵向时序, process=工艺参数, '
                             'classification=分类编码, survey=问卷, text=文本日志')
    parser.add_argument('--output', '-o', default=None, help='输出目录')
    parser.add_argument('--no-export', action='store_true', help='不导出文件，仅返回结果')

    args = parser.parse_args()

    result = full_cleaning_pipeline(
        input_path=args.input,
        data_type=args.type,
        output_dir=args.output,
        export=not args.no_export
    )

    print(f"\n{'='*50}")
    print(f"科研数据清洗完成")
    print(f"溯源ID: {result['trace_id']}")
    print(f"原始行数: {result['original_rows']}")
    print(f"清洗后行数: {result['cleaned_rows']}")
    if 'output_dir' in result:
        print(f"输出目录: {result['output_dir']}")
    print(f"{'='*50}")
