#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
import argparse
from pathlib import Path
from datetime import datetime

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pptx import Presentation
from hr_report_common import set_theme as _set_theme_from_common, add_logo, COVER_COPY, add_footer as _common_add_footer_import
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_VERTICAL_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor

plt.rcParams["font.sans-serif"] = ["WenQuanYi Zen Hei", "Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

THEMES = {
    "classic_business": {
        "label": "商务蓝",
        "primary": RGBColor(0, 82, 147),
        "secondary": RGBColor(0, 122, 194),
        "accent": RGBColor(46, 204, 113),
        "warning": RGBColor(243, 156, 18),
        "danger": RGBColor(231, 76, 60),
        "light_bg": RGBColor(236, 240, 246),
        "text": RGBColor(52, 73, 94),
        "subtext": RGBColor(110, 120, 130),
        "border": RGBColor(210, 218, 226),
        "cover_subtitle": "数据驱动的人力结构与编制经营分析",
        "summary_title": "📌 管理层摘要",
        "tone": {
            "summary": "本期人力盘面整体稳定，但编制缺口与结构性失衡并存，需从补编优先级与流失治理双线推进。",
            "action": "建议将月报从静态描述升级为组织经营动作看板，聚焦关键部门补编、核心岗位保留和薪酬资源倾斜。",
            "closing": "建议形成按部门、按岗位、按关键人才的持续经营机制。",
        },
    },
    "consulting": {
        "label": "咨询风",
        "primary": RGBColor(24, 43, 73),
        "secondary": RGBColor(74, 111, 165),
        "accent": RGBColor(0, 153, 110),
        "warning": RGBColor(224, 143, 46),
        "danger": RGBColor(192, 57, 43),
        "light_bg": RGBColor(245, 247, 250),
        "text": RGBColor(45, 52, 54),
        "subtext": RGBColor(99, 110, 114),
        "border": RGBColor(223, 230, 233),
        "cover_subtitle": "围绕组织健康度、编制达成与人员流动的经营复盘",
        "summary_title": "📌 Executive Summary",
        "tone": {
            "summary": "当前核心矛盾不是总量不足，而是高需求部门补编速度、人员流动和薪酬吸引力之间的平衡尚未建立。",
            "action": "建议围绕“关键部门优先、缺口分层治理、流失前置预警”三条主线开展人力经营。",
            "closing": "下一阶段需把人力月报升级为经营例会中的关键输入材料。",
        },
    },
    "executive_minimal": {
        "label": "极简高管风",
        "primary": RGBColor(34, 34, 34),
        "secondary": RGBColor(90, 90, 90),
        "accent": RGBColor(0, 120, 212),
        "warning": RGBColor(196, 128, 0),
        "danger": RGBColor(176, 0, 32),
        "light_bg": RGBColor(248, 248, 248),
        "text": RGBColor(34, 34, 34),
        "subtext": RGBColor(120, 120, 120),
        "border": RGBColor(225, 225, 225),
        "cover_subtitle": "面向管理层的人力经营简报",
        "summary_title": "📌 管理摘要",
        "tone": {
            "summary": "总人数稳定，但关键岗位缺口与重点部门流失仍需管理层关注。",
            "action": "建议少讲现象、多讲动作，把补编、保留和效率提升绑定到同一管理节奏。",
            "closing": "更少信息，更强结论，更快推动组织动作。",
        },
    },
    "brand_custom": {
        "label": "品牌定制风",
        "primary": RGBColor(14, 72, 136),
        "secondary": RGBColor(36, 110, 186),
        "accent": RGBColor(28, 170, 120),
        "warning": RGBColor(214, 142, 34),
        "danger": RGBColor(198, 64, 52),
        "light_bg": RGBColor(242, 247, 252),
        "text": RGBColor(36, 48, 64),
        "subtext": RGBColor(105, 116, 128),
        "border": RGBColor(206, 220, 232),
        "cover_subtitle": "AI驱动的品牌化经营分析与管理决策支持",
        "summary_title": "📌 品牌版管理摘要",
        "tone": {
            "summary": "当前结果已具备品牌化交付基础，重点是让结论更统一、动作更清晰、表达更高级。",
            "action": "建议将关键指标、风险问题与后续动作统一沉淀为可复用的品牌模板资产。",
            "closing": "让每一份汇报都成为可复用、可交付、可决策的品牌化成果。",
        },
    },
}

WHITE = RGBColor(255, 255, 255)
CURRENT_THEME = THEMES["classic_business"]


def _hex_to_rgb(value):
    raw = str(value).strip().lstrip('#')
    return RGBColor(int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16))


from hr_report_common import load_brand_config  # use common module


def C(name):
    return CURRENT_THEME[name]


def ensure_dir(path: str):
    Path(path).mkdir(parents=True, exist_ok=True)


def load_data(data_path: str) -> pd.DataFrame:
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"数据文件不存在: {data_path}")
    lower = data_path.lower()
    if lower.endswith('.csv'):
        try:
            return pd.read_csv(data_path, encoding='utf-8-sig')
        except Exception:
            return pd.read_csv(data_path, encoding='gbk')
    if lower.endswith('.xlsx') or lower.endswith('.xls'):
        return pd.read_excel(data_path)
    raise ValueError('仅支持 CSV / Excel 文件')


def safe_float(value, default=0.0):
    try:
        if pd.isna(value):
            return default
        if isinstance(value, str):
            value = value.replace('%', '').replace(',', '').replace('¥', '').strip()
        return float(value)
    except Exception:
        return default


def safe_int(value, default=0):
    return int(round(safe_float(value, default)))


def fmt_num(n):
    if isinstance(n, float) and n.is_integer():
        n = int(n)
    if isinstance(n, (int, float)):
        return f"{n:,}"
    return str(n)


def fmt_pct(v):
    return f"{v:.1f}%"


def create_presentation() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def add_textbox(slide, x, y, w, h, text, font_size=18, color=None, bold=False, align=PP_ALIGN.LEFT):
    color = color or C('text')
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.vertical_anchor = MSO_VERTICAL_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.text = str(text)
    p.alignment = align
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color
    return box


def add_full_bg(slide, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def add_header(slide, title):
    header = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    header.fill.solid()
    header.fill.fore_color.rgb = C('primary')
    header.line.fill.background()
    add_textbox(slide, 0.45, 0.22, 8.8, 0.42, title, 26, WHITE, True)
    add_textbox(slide, 10.4, 0.26, 2.3, 0.25, datetime.now().strftime('%Y-%m-%d'), 10, WHITE, False, PP_ALIGN.RIGHT)


def add_footer(slide, text=None):
    from hr_report_common import add_footer as _common_footer
    _common_footer(slide, text)


def add_metric_card(slide, x, y, w, h, title, value, subtitle=''):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.fill.solid()
    card.fill.fore_color.rgb = C('light_bg')
    card.line.color.rgb = C('secondary')
    card.line.width = Pt(1.3)
    add_textbox(slide, x, y + 0.10, w, 0.22, title, 11, C('subtext'), False, PP_ALIGN.CENTER)
    add_textbox(slide, x, y + 0.37, w, 0.36, value, 22, C('primary'), True, PP_ALIGN.CENTER)
    if subtitle:
        add_textbox(slide, x, y + h - 0.22, w, 0.16, subtitle, 9, C('secondary'), False, PP_ALIGN.CENTER)


def add_kpi_box(slide, x, y, w, h, title, value, footnote, color=None):
    color = color or C('accent')
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = WHITE
    box.line.color.rgb = color
    box.line.width = Pt(1.4)
    add_textbox(slide, x + 0.10, y + 0.08, w - 0.2, 0.20, title, 10.5, C('subtext'), False, PP_ALIGN.CENTER)
    add_textbox(slide, x + 0.10, y + 0.34, w - 0.2, 0.28, value, 20, color, True, PP_ALIGN.CENTER)
    add_textbox(slide, x + 0.10, y + h - 0.18, w - 0.2, 0.16, footnote, 8.5, C('subtext'), False, PP_ALIGN.CENTER)


def add_summary_box(slide, x, y, w, h, title, lines, border_color=None):
    border_color = border_color or C('secondary')
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = WHITE
    box.line.color.rgb = border_color
    box.line.width = Pt(1.2)
    add_textbox(slide, x + 0.2, y + 0.10, w - 0.4, 0.26, title, 14, C('primary'), True)
    cur_y = y + 0.42
    max_lines = max(1, min(5, int((h - 0.45) / 0.25)))
    for line in lines[:max_lines]:
        add_textbox(slide, x + 0.25, cur_y, w - 0.5, 0.24, f'• {line}', 10.5, C('text'))
        cur_y += 0.25


def add_table(slide, title, df, x, y, w, h, highlight_col=None):
    rows, cols = len(df) + 1, len(df.columns)
    table = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(h)).table
    col_width = w / cols
    for i in range(cols):
        table.columns[i].width = Inches(col_width)
    for j, col in enumerate(df.columns):
        cell = table.cell(0, j)
        cell.text = str(col)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C('primary')
        p = cell.text_frame.paragraphs[0]
        p.font.bold = True
        p.font.size = Pt(10)
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER
    for i, (_, row) in enumerate(df.iterrows(), start=1):
        for j, col in enumerate(df.columns):
            cell = table.cell(i, j)
            cell.text = str(row[col])
            cell.fill.solid()
            bg = WHITE if i % 2 == 1 else C('light_bg')
            if highlight_col and col == highlight_col:
                bg = RGBColor(232, 244, 252)
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(9)
            p.font.color.rgb = C('text')
            p.alignment = PP_ALIGN.CENTER
    add_textbox(slide, x, y - 0.30, w, 0.2, title, 13, C('primary'), True)


def save_chart(fig, chart_dir, filename):
    ensure_dir(chart_dir)
    path = os.path.join(chart_dir, filename)
    fig.savefig(path, dpi=200, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return path


def create_bar_chart(df, category_col, value_col, title, chart_dir, filename, color='#007AC2'):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(df[category_col].astype(str), df[value_col], color=color)
    ax.set_title(title, fontsize=14)
    ax.tick_params(axis='x', rotation=28)
    ax.grid(axis='y', linestyle='--', alpha=0.3)
    fig.tight_layout()
    return save_chart(fig, chart_dir, filename)


def create_grouped_bar_chart(df, category_col, value_cols, labels, title, chart_dir, filename, colors=None):
    colors = colors or ['#007AC2', '#2ECC71', '#F39C12']
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    x = list(range(len(df)))
    width = 0.22
    offsets = [-(len(value_cols) - 1) / 2 * width + i * width for i in range(len(value_cols))]
    for idx, col in enumerate(value_cols):
        ax.bar([v + offsets[idx] for v in x], df[col], width=width, label=labels[idx], color=colors[idx % len(colors)])
    ax.set_xticks(x)
    ax.set_xticklabels(df[category_col].astype(str), rotation=25)
    ax.set_title(title, fontsize=14)
    ax.grid(axis='y', linestyle='--', alpha=0.3)
    ax.legend()
    fig.tight_layout()
    return save_chart(fig, chart_dir, filename)


def create_pie_chart(df, category_col, value_col, title, chart_dir, filename):
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(df[value_col], labels=df[category_col].astype(str), autopct='%1.1f%%', startangle=90)
    ax.set_title(title, fontsize=14)
    fig.tight_layout()
    return save_chart(fig, chart_dir, filename)


def add_chart_image(slide, image_path, x, y, w, h):
    slide.shapes.add_picture(image_path, Inches(x), Inches(y), Inches(w), Inches(h))


def add_cover_slide(prs):
    from hr_report_common import add_cover_slide as _common_cover
    _common_cover(prs, '月度人力报表', CURRENT_THEME.get('cover_subtitle', ''))


def add_closing_slide(prs):
    from hr_report_common import add_closing_slide as _common_closing
    _common_closing(prs, CURRENT_THEME['tone']['closing'])


def build_report(prs, df, output_dir):
    for col in ['department', 'headcount']:
        if col not in df.columns:
            raise ValueError(f'缺少字段: {col}')
    for col in ['new_hires', 'resignations', 'budget_positions', 'avg_salary']:
        if col not in df.columns:
            df[col] = 0

    for col in ['headcount', 'new_hires', 'resignations', 'budget_positions']:
        df[col] = df[col].apply(safe_int)
    df['avg_salary'] = df['avg_salary'].apply(safe_float)

    total_headcount = int(df['headcount'].sum())
    total_new_hires = int(df['new_hires'].sum())
    total_resignations = int(df['resignations'].sum())
    budget_total = int(df['budget_positions'].sum()) if df['budget_positions'].sum() > 0 else total_headcount
    turnover_rate = (total_resignations / total_headcount * 100) if total_headcount else 0
    attainment_rate = (total_headcount / budget_total * 100) if budget_total else 0
    avg_salary = df['avg_salary'].mean() if len(df) else 0

    df['vacancy'] = (df['budget_positions'] - df['headcount']).clip(lower=0)
    df['net_growth'] = df['new_hires'] - df['resignations']
    df['hire_rate'] = df.apply(lambda r: (r['new_hires'] / r['headcount'] * 100) if r['headcount'] else 0, axis=1)
    df['turnover_rate'] = df.apply(lambda r: (r['resignations'] / r['headcount'] * 100) if r['headcount'] else 0, axis=1)
    df['attainment_rate'] = df.apply(lambda r: (r['headcount'] / r['budget_positions'] * 100) if r['budget_positions'] else 100, axis=1)
    df['salary_gap'] = df['avg_salary'] - avg_salary

    dept_sorted = df.sort_values('headcount', ascending=False)
    vacancy_sorted = df.sort_values('vacancy', ascending=False)
    net_sorted = df.sort_values('net_growth', ascending=False)
    salary_sorted = df.sort_values('avg_salary', ascending=False)
    turnover_sorted = df.sort_values('turnover_rate', ascending=False)

    largest_dept = dept_sorted.iloc[0]['department'] if len(dept_sorted) else '-'
    biggest_gap = vacancy_sorted.iloc[0]['department'] if len(vacancy_sorted) and vacancy_sorted.iloc[0]['vacancy'] > 0 else '暂无明显缺口'
    highest_turnover = turnover_sorted.iloc[0]['department'] if len(turnover_sorted) else '-'
    highest_salary = salary_sorted.iloc[0]['department'] if len(salary_sorted) else '-'

    chart_dir = os.path.join(output_dir, '_charts')
    ensure_dir(chart_dir)
    tag = CURRENT_THEME['label']

    dept_chart = create_bar_chart(dept_sorted, 'department', 'headcount', '部门人数分布', chart_dir, f'dept_bar_{tag}.png', color='#007AC2')
    pie_chart = create_pie_chart(dept_sorted.head(6), 'department', 'headcount', '部门人数占比', chart_dir, f'dept_pie_{tag}.png')
    vacancy_chart = create_bar_chart(vacancy_sorted, 'department', 'vacancy', '各部门编制缺口', chart_dir, f'vacancy_bar_{tag}.png', color='#F39C12')
    movement_chart = create_grouped_bar_chart(df.sort_values('new_hires', ascending=False), 'department', ['new_hires', 'resignations', 'net_growth'], ['入职', '离职', '净增'], '部门异动对比', chart_dir, f'movement_bar_{tag}.png', colors=['#2ECC71', '#E74C3C', '#007AC2'])
    growth_chart = create_bar_chart(net_sorted, 'department', 'net_growth', '各部门净增人数', chart_dir, f'net_growth_{tag}.png', color='#2ECC71')
    salary_chart = create_bar_chart(salary_sorted, 'department', 'avg_salary', '部门平均薪酬对比', chart_dir, f'salary_bar_{tag}.png', color='#6C5CE7')
    turnover_chart = create_bar_chart(turnover_sorted, 'department', 'turnover_rate', '部门离职率对比', chart_dir, f'turnover_bar_{tag}.png', color='#E67E22')
    attainment_chart = create_bar_chart(df.sort_values('attainment_rate', ascending=False), 'department', 'attainment_rate', '部门编制达成率', chart_dir, f'attainment_bar_{tag}.png', color='#16A085')

    top_gap = vacancy_sorted[vacancy_sorted['vacancy'] > 0].head(3)
    top_turnover = turnover_sorted.head(3)
    top_growth = net_sorted.head(3)
    low_growth = df.sort_values('net_growth').head(3)

    summary_table = dept_sorted[['department', 'headcount', 'budget_positions', 'vacancy', 'turnover_rate']].copy()
    summary_table['turnover_rate'] = summary_table['turnover_rate'].map(fmt_pct)
    summary_table.columns = ['部门', '人数', '编制', '缺口', '离职率']
    summary_table = summary_table.head(6)

    risk_table = df[['department', 'vacancy', 'turnover_rate', 'net_growth', 'avg_salary']].copy()
    risk_table['risk_score'] = risk_table['vacancy'] * 3 + risk_table['turnover_rate'] + risk_table['net_growth'].apply(lambda v: abs(min(v, 0)) * 2)
    risk_table = risk_table.sort_values(['risk_score', 'vacancy', 'turnover_rate'], ascending=False).head(5)
    risk_table['turnover_rate'] = risk_table['turnover_rate'].map(fmt_pct)
    risk_table['avg_salary'] = risk_table['avg_salary'].map(lambda x: f"¥{fmt_num(round(x))}")
    risk_table.columns = ['部门', '缺口', '离职率', '净增', '平均薪资', '风险分']

    add_cover_slide(prs)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, CURRENT_THEME['summary_title'])
    add_kpi_box(slide, 0.55, 1.15, 2.35, 1.05, '在岗人数', fmt_num(total_headcount), '当前总量', C('accent'))
    add_kpi_box(slide, 3.00, 1.15, 2.35, 1.05, '编制达成', fmt_pct(attainment_rate), '在岗/编制', C('secondary'))
    add_kpi_box(slide, 5.45, 1.15, 2.35, 1.05, '离职率', fmt_pct(turnover_rate), '月度', C('warning'))
    add_kpi_box(slide, 7.90, 1.15, 2.35, 1.05, '关键缺口', biggest_gap, '优先补编', C('danger'))
    add_kpi_box(slide, 10.35, 1.15, 2.35, 1.05, '重点关注', highest_turnover, '流失偏高', C('accent'))
    add_summary_box(slide, 0.7, 2.6, 5.85, 2.40, '核心结论', [CURRENT_THEME['tone']['summary'], f'目前总人数 {fmt_num(total_headcount)} 人，人数规模最大部门为 {largest_dept}', f'当前最大编制缺口集中在 {biggest_gap}'], C('secondary'))
    add_summary_box(slide, 6.75, 2.6, 5.85, 2.40, '管理建议', [CURRENT_THEME['tone']['action'], f'建议优先处理 {highest_turnover} 的流失治理与 {biggest_gap} 的补编动作', '把关键部门补编和保留动作纳入月度经营复盘'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📊 人力总览')
    cards = [
        ('总人数', fmt_num(total_headcount), '截至本月'),
        ('本月入职', fmt_num(total_new_hires), '新增'),
        ('本月离职', fmt_num(total_resignations), '流失'),
        ('离职率', fmt_pct(turnover_rate), '月度'),
        ('编制达成', fmt_pct(attainment_rate), '在岗/编制'),
        ('平均薪资', f'¥{fmt_num(round(avg_salary))}', '部门均值'),
    ]
    x = 0.45
    for title, value, subtitle in cards:
        add_metric_card(slide, x, 1.15, 2.05, 1.10, title, value, subtitle)
        x += 2.13
    add_chart_image(slide, dept_chart, 0.6, 2.65, 6.1, 3.45)
    add_chart_image(slide, pie_chart, 7.15, 2.65, 5.0, 3.45)
    add_summary_box(slide, 0.8, 6.08, 11.55, 0.72, '页面结论', [f'组织规模整体稳定，当前最大的组织单元为 {largest_dept}，头部部门占比需要结合关键岗位投入持续监控'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🏢 组织结构与重点部门')
    add_chart_image(slide, dept_chart, 0.55, 1.25, 5.95, 4.45)
    add_table(slide, '重点部门清单', summary_table, 6.75, 1.55, 5.6, 3.85, highlight_col='缺口')
    add_summary_box(slide, 0.75, 5.95, 5.55, 0.82, '结构判断', [f'头部部门 {largest_dept} 决定整体组织容量', '建议重点审视头部部门的人均产出与补编节奏'], C('secondary'))
    add_summary_box(slide, 6.75, 5.95, 5.55, 0.82, '管理动作', ['对高人数部门建立编制、流失、招聘到岗三联动机制', '中小部门关注编制弹性与复合岗设计'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📈 编制健康度分析')
    add_chart_image(slide, vacancy_chart, 0.55, 1.25, 6.1, 4.50)
    add_chart_image(slide, attainment_chart, 6.95, 1.25, 5.65, 4.50)
    gap_lines = [f"{r['department']} 缺口 {fmt_num(int(r['vacancy']))} 人，达成率 {fmt_pct(r['attainment_rate'])}" for _, r in top_gap.iterrows()] or ['当前无明显编制缺口']
    add_summary_box(slide, 0.75, 5.95, 5.65, 0.82, '重点补编部门', gap_lines, C('warning'))
    add_summary_box(slide, 6.75, 5.95, 5.45, 0.82, '判断', ['建议将关键缺口部门优先级前置到招聘资源分配', '低达成率部门需要同步评估岗位价值与需求真实性'], C('danger'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🔄 人员异动分析')
    add_chart_image(slide, movement_chart, 0.55, 1.25, 6.1, 4.50)
    add_chart_image(slide, growth_chart, 6.95, 1.25, 5.65, 4.50)
    add_summary_box(slide, 0.75, 5.95, 5.65, 0.82, '净增靠前部门', [f"{r['department']} 净增 {fmt_num(int(r['net_growth']))} 人" for _, r in top_growth.iterrows()], C('accent'))
    add_summary_box(slide, 6.75, 5.95, 5.45, 0.82, '净流失/承压部门', [f"{r['department']} 净增 {fmt_num(int(r['net_growth']))} 人" for _, r in low_growth.iterrows()], C('danger'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '💸 薪酬与吸引力分析')
    add_chart_image(slide, salary_chart, 0.55, 1.25, 6.1, 4.45)
    add_chart_image(slide, turnover_chart, 6.95, 1.25, 5.65, 4.45)
    add_summary_box(slide, 0.75, 5.90, 5.65, 0.87, '薪酬观察', [f'平均薪资最高部门为 {highest_salary}', f'整体平均薪资约 ¥{fmt_num(round(avg_salary))}', '建议结合关键岗位市场价位评估吸引力'], C('secondary'))
    add_summary_box(slide, 6.75, 5.90, 5.45, 0.87, '流失观察', [f'离职率最高部门为 {highest_turnover}', '高流失部门需结合薪酬、管理与岗位压力做联合诊断'], C('warning'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '⚠️ 风险部门清单')
    add_table(slide, '综合风险部门（按缺口/离职率/净流失综合排序）', risk_table, 0.70, 1.50, 12.0, 3.80, highlight_col='风险分')
    add_summary_box(slide, 0.85, 5.70, 5.45, 0.90, '高风险特征', ['典型表现为：高缺口 + 高流失 + 负净增', '建议对前 3 个高风险部门设专项跟进机制'], C('danger'))
    add_summary_box(slide, 6.80, 5.70, 5.35, 0.90, '建议动作', ['短期：补关键岗；中期：控流失；长期：优化组织与岗位设计', '把风险部门纳入下月重点跟踪名单'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📝 下阶段行动计划')
    add_summary_box(slide, 0.70, 1.35, 3.80, 2.10, '动作一｜关键补编', [f'优先补齐 {biggest_gap} 等关键缺口部门', '对关键岗位设置到岗周期与负责人'], C('accent'))
    add_summary_box(slide, 4.75, 1.35, 3.80, 2.10, '动作二｜流失治理', [f'针对 {highest_turnover} 等高流失部门做专题复盘', '建立高风险员工预警与留任动作'], C('warning'))
    add_summary_box(slide, 8.80, 1.35, 3.80, 2.10, '动作三｜薪酬校准', ['对关键岗位薪酬竞争力做快速校准', '必要时做差异化激励和预算倾斜'], C('secondary'))
    add_summary_box(slide, 0.70, 3.90, 11.90, 2.05, '下月跟踪指标', ['1）关键缺口关闭率  2）重点部门离职率变化  3）净增修复情况  4）招聘到岗周期  5）关键岗位薪酬竞争力校准结果'], C('primary'))
    add_footer(slide)

    add_closing_slide(prs)


def main():
    global CURRENT_THEME
    parser = argparse.ArgumentParser(description='月度人力报表生成器')
    parser.add_argument('--data', required=True, help='CSV/Excel 数据文件路径')
    parser.add_argument('--output', default='./output', help='输出目录')
    parser.add_argument('--style', default='classic_business', choices=sorted(THEMES.keys()), help='风格：classic_business / consulting / executive_minimal')
    parser.add_argument('--brand-config', help='brand_custom 外部品牌配置 JSON 路径')
    args = parser.parse_args()

    load_brand_config(args.brand_config)
    _set_theme_from_common(args.style)
    ensure_dir(args.output)
    df = load_data(args.data)
    prs = create_presentation()
    build_report(prs, df, args.output)
    output_file = os.path.join(args.output, f"monthly_manpower_{args.style}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx")
    prs.save(output_file)
    print(f'📄 页数：{len(prs.slides)}')
    print(f'🎉 汇报生成成功：{output_file}')


if __name__ == '__main__':
    main()