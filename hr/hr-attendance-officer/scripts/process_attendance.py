#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HR考勤明细处理脚本 (process_attendance.py)

功能：
1. 识别保安门卫特殊排班（上一休一），按实际打卡时间填充浅蓝色，不覆盖迟到/缺卡颜色
2. 条件格式：含"迟到"→橙色填充；含"缺卡/请假/病假"→黄色填充
3. 最右侧新增3列（表头浅蓝）：出勤统计、出差补贴、部门说明
4. 出勤统计只显示非0项：正常出勤天数(排除休)、迟到次数、缺卡次数、出差次数、请假次数、病假次数
5. HR合规校验：统计准确性、格式规范性、逻辑一致性
6. 输出处理摘要表格

用法：
    python process_attendance.py <input.xlsx> [--output <output.xlsx>] [--trip-rate <金额>] [--verbose]

依赖：openpyxl (pip install openpyxl)
"""

import re
import sys
import argparse
from pathlib import Path
from datetime import datetime, date

try:
    import openpyxl
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    print("ERROR: openpyxl not installed. Run: pip install openpyxl", file=sys.stderr)
    sys.exit(1)


# ============================================================
# 颜色与样式定义
# ============================================================
COLOR_LIGHT_BLUE = "B7DEE8"   # 浅蓝色 - 保安门卫实际出勤
COLOR_ORANGE = "F4B084"       # 橙色 - 迟到
COLOR_YELLOW = "FFE699"       # 黄色 - 缺卡/请假
COLOR_HEADER_BLUE = "BDD7EE"  # 表头浅蓝

FILL_LIGHT_BLUE = PatternFill(start_color=COLOR_LIGHT_BLUE, end_color=COLOR_LIGHT_BLUE, fill_type="solid")
FILL_ORANGE = PatternFill(start_color=COLOR_ORANGE, end_color=COLOR_ORANGE, fill_type="solid")
FILL_YELLOW = PatternFill(start_color=COLOR_YELLOW, end_color=COLOR_YELLOW, fill_type="solid")
FILL_HEADER = PatternFill(start_color=COLOR_HEADER_BLUE, end_color=COLOR_HEADER_BLUE, fill_type="solid")

THIN_BORDER = Border(
    left=Side(style="thin"), right=Side(style="thin"),
    top=Side(style="thin"), bottom=Side(style="thin")
)
CENTER_ALIGN = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT_ALIGN = Alignment(horizontal="left", vertical="center", wrap_text=True)


# ============================================================
# 关键词定义
# ============================================================
SECURITY_KEYWORDS = ["保安", "门卫"]
LATE_KEYWORDS = ["迟到"]
MISSING_CARD_KEYWORDS = ["缺卡"]
LEAVE_KEYWORDS = ["请假", "事假", "调休", "年假", "婚假", "丧假", "产假", "陪产假", "哺乳假"]
SICK_LEAVE_KEYWORDS = ["病假"]
BUSINESS_TRIP_KEYWORDS = ["出差"]
REST_KEYWORDS = ["休", "休息", "公休", "调休休"]

# 打卡时间正则：匹配"上班：06:59"或"下班：17:35"格式（排除"上班： 正常"等无时间状态）
PUNCH_TIME_PATTERN = re.compile(r'[上下]班[：:]\s*\d{1,2}[:：]\d{2}')
# 通用时间正则（保留兼容旧格式）
TIME_PATTERN = re.compile(r'\d{1,2}[:：]\d{2}|\d{1,2}时\d{1,2}分|\d{3,4}')


# ============================================================
# 辅助函数
# ============================================================
def to_str(value):
    """安全转字符串，处理 None / 数字 / 日期"""
    if value is None:
        return ""
    if isinstance(value, (datetime, date)):
        return value.strftime("%H:%M") if isinstance(value, datetime) else str(value)
    return str(value).strip()


def contains_any(text, keywords):
    """检查文本是否包含任一关键词"""
    text_lower = text.lower() if text else ""
    return any(kw in text or kw.lower() in text_lower for kw in keywords)


def get_first_line(text):
    """获取单元格内容的第一行（排班名称）"""
    if not text:
        return ""
    return text.split('\n')[0].strip()


def has_punch_time(text):
    """判断单元格是否有实际打卡时间（上班：06:59 格式，排除'上班： 正常'等无时间状态）"""
    if not text:
        return False
    # 优先用专用打卡时间模式匹配
    if PUNCH_TIME_PATTERN.search(text):
        return True
    # 兼容旧格式：独立时间模式（非排班时间段）
    first_line = get_first_line(text)
    # 排除排班时间段行（如"（09:00-17:30）"）
    lines = text.split('\n')
    for line in lines:
        line = line.strip()
        # 跳过排班时间段行
        if line.startswith('（') or line.startswith('('):
            continue
        # 跳过排班名称行
        if line == first_line:
            continue
        # 在"上班："/"下班："行中检查
        if line.startswith('上班') or line.startswith('下班'):
            if TIME_PATTERN.search(line):
                return True
    return False


def is_rest_day(text):
    """判断是否为休息日排班（第一行为'休'）"""
    first_line = get_first_line(text)
    return first_line == "休" or first_line.startswith("休")


def is_no_punch_shift(text):
    """判断是否为免打卡排班（第一行为'无打卡'）"""
    first_line = get_first_line(text)
    return first_line == "无打卡"


def has_normal_status(text):
    """判断是否有'正常'打卡状态（即使无具体时间，系统认定正常出勤）"""
    if not text:
        return False
    for line in text.split('\n'):
        line = line.strip()
        if (line.startswith('上班：') or line.startswith('上班:')) and '正常' in line:
            return True
    return False


def is_security_shift(text):
    """判断单元格排班是否含保安门卫"""
    first_line = get_first_line(text)
    return contains_any(first_line, SECURITY_KEYWORDS)


def is_security_guard(position_text):
    """判断岗位是否为保安门卫"""
    return contains_any(position_text, SECURITY_KEYWORDS)


def is_security_by_row(ws, row_idx, date_cols):
    """通过整行日期单元格内容判断是否为保安门卫"""
    for col in date_cols:
        text = to_str(ws.cell(row=row_idx, column=col).value)
        if is_security_shift(text):
            return True
    return False


def classify_cell(text, is_security=False):
    """
    分类单元格内容，返回类型标签。
    适配多行文本格式（排班名\\n时间段\\n上班：时间 状态\\n下班：时间 状态）。
    优先级：迟到 > 缺卡 > 病假 > 请假 > 出差 > 保安休息日打卡 > 休 > 正常出勤 > 空
    """
    if not text:
        return "empty"
    # 优先级1: 迟到（含"迟到"关键词）
    if contains_any(text, LATE_KEYWORDS):
        return "late"
    # 优先级2: 缺卡
    if contains_any(text, MISSING_CARD_KEYWORDS):
        return "missing_card"
    # 优先级3: 病假
    if contains_any(text, SICK_LEAVE_KEYWORDS):
        return "sick_leave"
    # 优先级4: 请假
    if contains_any(text, LEAVE_KEYWORDS):
        return "leave"
    # 优先级5: 出差
    if contains_any(text, BUSINESS_TRIP_KEYWORDS):
        return "business_trip"
    # 优先级6: 休息日
    if is_rest_day(text):
        # 保安在休息日有打卡 → 实际出勤（浅蓝标记）
        if is_security and has_punch_time(text):
            return "security_overtime"
        # 非保安休息日有打卡 → 正常出勤（加班）
        if has_punch_time(text):
            return "normal_attendance"
        return "rest"
    # 优先级7: 免打卡排班（状态正常 → 算出勤）
    if is_no_punch_shift(text):
        return "normal_attendance"
    # 优先级8: 有打卡时间 → 正常出勤
    if has_punch_time(text):
        return "normal_attendance"
    # 优先级9: 有"正常"状态但无打卡时间 → 算正常出勤（系统认定正常）
    if has_normal_status(text):
        return "normal_attendance"
    return "other"


# ============================================================
# 结构检测
# ============================================================
def detect_structure(ws):
    """
    自动检测考勤表结构。
    返回 dict:
      - header_row: 表头行号 (1-based)
      - info_cols: {field: col_idx} 员工信息列 (工号/姓名/部门/岗位)
      - date_cols: [col_idx, ...] 日期列
      - data_start_row: 数据起始行
      - data_end_row: 数据结束行
    """
    max_row = ws.max_row
    max_col = ws.max_column

    # 检测表头行：寻找包含"姓名"或"工号"的行
    header_row = None
    for row_idx in range(1, min(max_row + 1, 6)):  # 前5行找表头
        row_values = [to_str(ws.cell(row=row_idx, column=c).value).lower() for c in range(1, max_col + 1)]
        row_text = " ".join(row_values)
        if "姓名" in row_text or "工号" in row_text or "员工" in row_text:
            header_row = row_idx
            break
    if header_row is None:
        header_row = 1  # 默认第1行

    # 读取表头
    headers = {}
    for c in range(1, max_col + 1):
        val = to_str(ws.cell(row=header_row, column=c).value)
        headers[c] = val

    # 识别信息列
    info_cols = {}
    for c, h in headers.items():
        h_lower = h.lower()
        if "工号" in h or "编号" in h or "emp" in h_lower:
            info_cols["工号"] = c
        elif "姓名" in h or "名字" in h:
            info_cols["姓名"] = c
        elif "部门" in h or "科室" in h or "单位" in h:
            info_cols["部门"] = c
        elif "岗位" in h or "职位" in h or "职务" in h or "工种" in h:
            info_cols["岗位"] = c

    # 识别日期列：表头为数字1-31、日期格式（含 MM-DD 星期 格式）
    date_cols = []
    for c, h in headers.items():
        h_stripped = h.strip()
        # 纯数字1-31
        if h_stripped.isdigit() and 1 <= int(h_stripped) <= 31:
            date_cols.append(c)
            continue
        # 日期格式 (如 06-01, 7/1, 2026-07-01, 06-01 一)
        if re.match(r'\d{1,2}[/-]\d{1,2}', h_stripped) or re.match(r'\d{4}-\d{1,2}-\d{1,2}', h_stripped):
            date_cols.append(c)
            continue
        # 含"日"或"号"
        if re.match(r'\d{1,2}[日号]', h_stripped):
            date_cols.append(c)
            continue
        # 如果表头为空但该列有打卡数据，也算日期列
        if not h_stripped and c not in info_cols.values():
            # 检查该列是否有时间数据
            sample = to_str(ws.cell(row=header_row + 1, column=c).value) if header_row + 1 <= max_row else ""
            if has_punch_time(sample) or contains_any(sample, LATE_KEYWORDS + MISSING_CARD_KEYWORDS + REST_KEYWORDS):
                date_cols.append(c)

    # 数据行范围
    data_start_row = header_row + 1
    data_end_row = max_row
    # 去除尾部空行
    while data_end_row > data_start_row:
        row_has_data = any(
            to_str(ws.cell(row=data_end_row, column=c).value)
            for c in range(1, max_col + 1)
        )
        if row_has_data:
            break
        data_end_row -= 1

    return {
        "header_row": header_row,
        "info_cols": info_cols,
        "date_cols": sorted(date_cols),
        "data_start_row": data_start_row,
        "data_end_row": data_end_row,
        "headers": headers,
    }


# ============================================================
# 统计计算
# ============================================================
def calculate_stats(row_values_by_col, date_cols, is_security=False):
    """
    计算单行员工的考勤统计。
    返回 dict:
      - normal_days: 正常出勤天数(排除休)
      - late_count: 迟到次数
      - missing_count: 缺卡次数
      - trip_count: 出差次数
      - leave_count: 请假次数(不含病假)
      - sick_count: 病假次数
    """
    stats = {
        "normal_days": 0,
        "late_count": 0,
        "missing_count": 0,
        "trip_count": 0,
        "leave_count": 0,
        "sick_count": 0,
    }

    for col in date_cols:
        text = to_str(row_values_by_col.get(col, ""))
        cell_type = classify_cell(text, is_security)

        if cell_type == "late":
            stats["late_count"] += 1
            stats["normal_days"] += 1  # 迟到仍算出勤
        elif cell_type == "missing_card":
            stats["missing_count"] += 1
        elif cell_type == "sick_leave":
            stats["sick_count"] += 1
        elif cell_type == "leave":
            stats["leave_count"] += 1
        elif cell_type == "business_trip":
            stats["trip_count"] += 1
        elif cell_type == "security_overtime":
            stats["normal_days"] += 1  # 保安休息日实际出勤
        elif cell_type == "normal_attendance":
            stats["normal_days"] += 1
        elif cell_type == "rest":
            pass  # 休，不计入出勤
        # empty / other: 不计

    return stats


def format_stats_text(stats):
    """格式化出勤统计文本，只显示非0项"""
    parts = []
    if stats["normal_days"] > 0:
        parts.append(f"出勤{stats['normal_days']}天")
    if stats["late_count"] > 0:
        parts.append(f"迟到{stats['late_count']}次")
    if stats["missing_count"] > 0:
        parts.append(f"缺卡{stats['missing_count']}次")
    if stats["trip_count"] > 0:
        parts.append(f"出差{stats['trip_count']}次")
    if stats["leave_count"] > 0:
        parts.append(f"请假{stats['leave_count']}次")
    if stats["sick_count"] > 0:
        parts.append(f"病假{stats['sick_count']}次")
    return "  ".join(parts) if parts else ""


# ============================================================
# 主处理逻辑
# ============================================================
def process_attendance(input_path, output_path=None, trip_rate=0, verbose=False):
    """
    主处理函数。
    返回 (output_path, summary_list, compliance_report)
    """
    input_path = Path(input_path)
    if not input_path.exists():
        print(f"ERROR: 文件不存在: {input_path}", file=sys.stderr)
        sys.exit(1)

    if output_path is None:
        stem = input_path.stem
        output_path = input_path.parent / f"{stem}_已处理.xlsx"
    else:
        output_path = Path(output_path)

    # 加载工作簿（保留原格式）
    wb = openpyxl.load_workbook(input_path, data_only=False)
    ws = wb.active

    # 检测结构
    struct = detect_structure(ws)
    if verbose:
        print(f"[结构检测] 表头行: {struct['header_row']}")
        print(f"[结构检测] 信息列: {struct['info_cols']}")
        print(f"[结构检测] 日期列: {struct['date_cols']}")
        print(f"[结构检测] 数据行: {struct['data_start_row']}-{struct['data_end_row']}")

    if not struct["date_cols"]:
        print("ERROR: 未检测到日期列，请检查表头结构或手动指定列范围", file=sys.stderr)
        sys.exit(1)

    info_cols = struct["info_cols"]
    date_cols = struct["date_cols"]

    # 获取岗位列索引（可能没有岗位列）
    position_col = info_cols.get("岗位")

    # 处理每行数据
    summary_list = []
    for row_idx in range(struct["data_start_row"], struct["data_end_row"] + 1):
        # 读取员工信息
        emp_id = to_str(ws.cell(row=row_idx, column=info_cols.get("工号", 0)).value) if "工号" in info_cols else ""
        emp_name = to_str(ws.cell(row=row_idx, column=info_cols.get("姓名", 0)).value) if "姓名" in info_cols else ""
        dept = to_str(ws.cell(row=row_idx, column=info_cols.get("部门", 0)).value) if "部门" in info_cols else ""
        position = to_str(ws.cell(row=row_idx, column=position_col).value) if position_col else ""

        # 保安识别：优先通过岗位列，无岗位列则通过单元格排班名称检测
        if position_col:
            is_security = is_security_guard(position)
        else:
            is_security = is_security_by_row(ws, row_idx, date_cols)

        # 读取日期列数据并应用格式
        row_values = {}
        for col in date_cols:
            cell = ws.cell(row=row_idx, column=col)
            text = to_str(cell.value)
            row_values[col] = text
            cell_type = classify_cell(text, is_security)

            # 应用条件格式（按优先级）
            if cell_type == "late":
                cell.fill = FILL_ORANGE
            elif cell_type == "missing_card":
                cell.fill = FILL_YELLOW
            elif cell_type == "sick_leave":
                cell.fill = FILL_YELLOW
            elif cell_type == "leave":
                cell.fill = FILL_YELLOW
            elif cell_type == "security_overtime":
                # 保安休息日实际出勤 → 浅蓝色
                cell.fill = FILL_LIGHT_BLUE
            elif cell_type == "normal_attendance" and is_security:
                # 保安门卫正常出勤 → 浅蓝色（不覆盖迟到/缺卡颜色）
                cell.fill = FILL_LIGHT_BLUE
            # rest / business_trip / empty / other: 不填充

        # 计算统计
        stats = calculate_stats(row_values, date_cols, is_security)
        stats_text = format_stats_text(stats)

        # 记录摘要
        summary_list.append({
            "row": row_idx,
            "工号": emp_id,
            "姓名": emp_name,
            "部门": dept,
            "岗位": position if position else ("保安" if is_security else ""),
            "保安": is_security,
            **stats,
            "统计文本": stats_text,
        })

    # ============================================================
    # 新增3列：出勤统计、出差补贴、部门说明
    # ============================================================
    max_col = ws.max_column
    stat_col = max_col + 1
    subsidy_col = max_col + 2
    note_col = max_col + 3

    # 写表头（浅蓝填充）
    header_row = struct["header_row"]
    for col, title in [(stat_col, "出勤统计"), (subsidy_col, "出差补贴"), (note_col, "部门说明")]:
        hcell = ws.cell(row=header_row, column=col, value=title)
        hcell.fill = FILL_HEADER
        hcell.font = Font(bold=True)
        hcell.alignment = CENTER_ALIGN
        hcell.border = THIN_BORDER

    # 写数据
    for item in summary_list:
        row_idx = item["row"]
        # 出勤统计
        scell = ws.cell(row=row_idx, column=stat_col, value=item["统计文本"])
        scell.alignment = LEFT_ALIGN
        scell.border = THIN_BORDER
        # 出差补贴
        subsidy_value = item["trip_count"] * trip_rate if trip_rate > 0 else ""
        sicell = ws.cell(row=row_idx, column=subsidy_col, value=subsidy_value)
        sicell.alignment = CENTER_ALIGN
        sicell.border = THIN_BORDER
        # 部门说明（留空待填）
        ncell = ws.cell(row=row_idx, column=note_col, value="")
        ncell.alignment = LEFT_ALIGN
        ncell.border = THIN_BORDER

    # 调整新增列宽
    ws.column_dimensions[get_column_letter(stat_col)].width = 28
    ws.column_dimensions[get_column_letter(subsidy_col)].width = 12
    ws.column_dimensions[get_column_letter(note_col)].width = 20

    # 保存
    wb.save(output_path)

    # ============================================================
    # HR合规校验
    # ============================================================
    compliance = compliance_check(summary_list, date_cols)

    return str(output_path), summary_list, compliance


# ============================================================
# 合规校验
# ============================================================
def compliance_check(summary_list, date_cols):
    """
    HR合规校验：统计准确性、格式规范性、逻辑一致性。
    返回 dict: {passed: bool, checks: [...], warnings: [...], errors: [...]}
    """
    checks = []
    warnings = []
    errors = []

    total_employees = len(summary_list)
    total_days = len(date_cols)

    # 检查1: 统计准确性 - 验证出勤天数+各类天数 <= 总天数
    for item in summary_list:
        counted = (item["normal_days"] + item["missing_count"] + item["trip_count"]
                   + item["leave_count"] + item["sick_count"])
        # normal_days 已含迟到天数
        if counted > total_days:
            errors.append(
                f"[{item['姓名']}] 统计天数({counted})超过总日历天数({total_days})，请核查"
            )

    checks.append(f"统计准确性: 校验{total_employees}名员工，天数汇总逻辑正常" if not errors
                  else f"统计准确性: 发现{len(errors)}处异常")

    # 检查2: 格式规范 - 出勤统计是否只含非0项
    format_issues = 0
    for item in summary_list:
        text = item["统计文本"]
        # 检查是否不包含独立的"0天"或"0次"（用正则排除10天、20次等）
        if re.search(r'(?<!\d)0[天次]', text):
            format_issues += 1
            warnings.append(f"[{item['姓名']}] 出勤统计含0值项: {text}")
    checks.append(f"格式规范: 出勤统计仅显示非0项" if format_issues == 0
                  else f"格式规范: {format_issues}处含0值需修正")

    # 检查3: 逻辑一致 - 迟到天数应包含在出勤天数内
    logic_issues = 0
    for item in summary_list:
        if item["late_count"] > 0 and item["normal_days"] == 0:
            logic_issues += 1
            warnings.append(f"[{item['姓名']}] 有迟到但出勤天数为0，请核查打卡数据")
    checks.append(f"逻辑一致: 迟到计入出勤天数，逻辑正常" if logic_issues == 0
                  else f"逻辑一致: {logic_issues}处迟到未计入出勤")

    # 检查4: 保安门卫识别
    security_count = sum(1 for item in summary_list if item["保安"])
    checks.append(f"特殊排班: 识别保安门卫{security_count}人，浅蓝标记实际出勤")

    # 检查5: 缺卡异常预警
    high_missing = [item for item in summary_list if item["missing_count"] >= 3]
    if high_missing:
        for item in high_missing:
            warnings.append(f"[{item['姓名']}] 缺卡{item['missing_count']}次，建议跟进补卡")
    checks.append(f"缺卡预警: {len(high_missing)}人缺卡≥3次" if high_missing
                  else "缺卡预警: 无高频缺卡")

    # 检查6: 考勤完整性 - 全勤/全休校验
    full_attendance = [item for item in summary_list
                       if item["normal_days"] == total_days and not any([
                           item["late_count"], item["missing_count"],
                           item["leave_count"], item["sick_count"], item["trip_count"]
                       ])]
    all_rest = [item for item in summary_list if item["normal_days"] == 0 and not any([
        item["late_count"], item["missing_count"], item["trip_count"],
        item["leave_count"], item["sick_count"]
    ])]
    checks.append(f"考勤概览: 全勤{len(full_attendance)}人，全月无记录{len(all_rest)}人")
    if all_rest:
        for item in all_rest:
            warnings.append(f"[{item['姓名']}] 全月无任何考勤记录，请确认是否在岗")

    passed = len(errors) == 0
    return {
        "passed": passed,
        "checks": checks,
        "warnings": warnings,
        "errors": errors,
    }


# ============================================================
# 摘要表格输出
# ============================================================
def print_summary_table(summary_list, compliance):
    """以清晰表格输出处理结果"""
    print("\n" + "=" * 80)
    print("  HR考勤处理结果摘要")
    print("=" * 80)

    # 表头
    header = f"{'姓名':<8} {'部门':<10} {'岗位':<10} {'出勤':>4} {'迟到':>4} {'缺卡':>4} {'出差':>4} {'请假':>4} {'病假':>4} {'保安':>4}"
    print(header)
    print("-" * 80)

    for item in summary_list:
        sec = "是" if item["保安"] else "-"
        line = (f"{item['姓名']:<8} {item['部门']:<10} {item['岗位']:<10} "
                f"{item['normal_days']:>4} {item['late_count']:>4} {item['missing_count']:>4} "
                f"{item['trip_count']:>4} {item['leave_count']:>4} {item['sick_count']:>4} {sec:>4}")
        print(line)

    print("-" * 80)
    print(f"  合计: {len(summary_list)}人")
    print()

    # 合规校验结果
    print("=" * 80)
    print("  HR合规校验报告")
    print("=" * 80)
    status = "✅ 通过" if compliance["passed"] else "❌ 未通过"
    print(f"  校验结果: {status}")
    print()
    for chk in compliance["checks"]:
        print(f"  • {chk}")

    if compliance["warnings"]:
        print(f"\n  ⚠ 警告 ({len(compliance['warnings'])}项):")
        for w in compliance["warnings"]:
            print(f"    - {w}")

    if compliance["errors"]:
        print(f"\n  ✘ 错误 ({len(compliance['errors'])}项):")
        for e in compliance["errors"]:
            print(f"    - {e}")

    print("\n" + "=" * 80)


# ============================================================
# 入口
# ============================================================
def main():
    parser = argparse.ArgumentParser(description="HR考勤明细处理工具")
    parser.add_argument("input", help="输入考勤Excel文件路径")
    parser.add_argument("--output", "-o", default=None, help="输出文件路径（默认: 原文件名_已处理.xlsx）")
    parser.add_argument("--trip-rate", type=float, default=0, help="出差补贴单日金额（默认0=留空待填）")
    parser.add_argument("--verbose", "-v", action="store_true", help="显示详细调试信息")
    args = parser.parse_args()

    output_path, summary, compliance = process_attendance(
        args.input, args.output, args.trip_rate, args.verbose
    )

    print(f"\n✅ 处理完成，输出文件: {output_path}")
    print_summary_table(summary, compliance)

    # 退出码
    sys.exit(0 if compliance["passed"] else 1)


if __name__ == "__main__":
    main()
