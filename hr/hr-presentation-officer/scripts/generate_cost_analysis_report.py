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
        "cover_subtitle": "人工成本结构、预算执行与效率经营分析",
        "summary_title": "📌 管理层摘要",
        "tone": {
            "summary": "本期人工成本总体可控，但局部类别存在超预算与波动放大，需要将资源向高价值投入集中。",
            "action": "建议围绕成本结构优化、预算治理和人均效率提升三条主线推进经营动作。",
            "closing": "建议把成本分析从财务结果复盘升级为资源配置决策依据。",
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
        "cover_subtitle": "围绕成本效率与预算健康度的经营复盘",
        "summary_title": "📌 Executive Summary",
        "tone": {
            "summary": "核心问题不是总额异常，而是结构分布、预算精度和资源投向效率仍有提升空间。",
            "action": "建议围绕“压降低效项、保障关键项、提升人均产出”重构成本治理逻辑。",
            "closing": "下一阶段应形成成本分析与业务经营联动的月度节奏。",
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
        "cover_subtitle": "面向管理层的成本经营简报",
        "summary_title": "📌 管理摘要",
        "tone": {
            "summary": "成本整体稳定，但少数类别已成为效率提升的关键抓手。",
            "action": "建议少看总额、多看结构与效率，把预算资源集中到高价值投入。",
            "closing": "更少投入，更高效率，更清晰的资源配置。",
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
CURRENT_THEME = THEMES['classic_business']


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
    add_textbox(slide, x, y + 0.10, w, 0.20, title, 11, C('subtext'), False, PP_ALIGN.CENTER)
    add_textbox(slide, x, y + 0.36, w, 0.34, value, 22, C('primary'), True, PP_ALIGN.CENTER)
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
                bg = RGBColor(255, 242, 229)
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
    ax.tick_params(axis='x', rotation=25)
    ax.grid(axis='y', linestyle='--', alpha=0.3)
    fig.tight_layout()
    return save_chart(fig, chart_dir, filename)


def create_comparison_chart(df, category_col, current_col, previous_col, title, chart_dir, filename):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    x = range(len(df))
    width = 0.38
    ax.bar([i - width / 2 for i in x], df[previous_col], width=width, label='上期', color='#95A5A6')
    ax.bar([i + width / 2 for i in x], df[current_col], width=width, label='本期', color='#007AC2')
    ax.set_xticks(list(x))
    ax.set_xticklabels(df[category_col].astype(str), rotation=25)
    ax.set_title(title, fontsize=14)
    ax.grid(axis='y', linestyle='--', alpha=0.3)
    ax.legend()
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
    _common_cover(prs, '成本分析报告', CURRENT_THEME.get('cover_subtitle', ''))


def add_closing_slide(prs):
    from hr_report_common import add_closing_slide as _common_closing
    _common_closing(prs, CURRENT_THEME['tone']['closing'])


def build_report(prs, df, output_dir):
    for col in ['category', 'amount']:
        if col not in df.columns:
            raise ValueError(f'缺少字段: {col}')
    if 'last_period' not in df.columns:
        df['last_period'] = 0
    if 'budget' not in df.columns:
        df['budget'] = df['amount']
    if 'headcount' not in df.columns:
        df['headcount'] = 0

    for col in ['amount', 'last_period', 'budget', 'headcount']:
        df[col] = df[col].apply(safe_float)

    total_amount = float(df['amount'].sum())
    total_last_period = float(df['last_period'].sum())
    total_budget = float(df['budget'].sum())
    headcount = int(df['headcount'].max()) if len(df) else 0
    avg_cost_per_head = total_amount / headcount if headcount else 0
    budget_usage = total_amount / total_budget * 100 if total_budget else 0
    yoy_change = (total_amount - total_last_period) / total_last_period * 100 if total_last_period else 0

    df['change_rate'] = df.apply(lambda r: ((r['amount'] - r['last_period']) / r['last_period'] * 100) if r['last_period'] else 0, axis=1)
    df['budget_usage'] = df.apply(lambda r: (r['amount'] / r['budget'] * 100) if r['budget'] else 0, axis=1)
    df['variance'] = df['amount'] - df['budget']
    df['share'] = df.apply(lambda r: (r['amount'] / total_amount * 100) if total_amount else 0, axis=1)
    df['per_capita_cost'] = df.apply(lambda r: (r['amount'] / r['headcount']) if r['headcount'] else 0, axis=1)

    amount_sorted = df.sort_values('amount', ascending=False)
    share_sorted = df.sort_values('share', ascending=False)
    usage_sorted = df.sort_values('budget_usage', ascending=False)
    variance_sorted = df.sort_values('variance', ascending=False)
    change_sorted = df.sort_values('change_rate', ascending=False)

    biggest_cost = amount_sorted.iloc[0]['category'] if len(amount_sorted) else '-'
    highest_usage = usage_sorted.iloc[0]['category'] if len(usage_sorted) else '-'
    fastest_growth = change_sorted.iloc[0]['category'] if len(change_sorted) else '-'

    chart_dir = os.path.join(output_dir, '_charts')
    ensure_dir(chart_dir)
    tag = CURRENT_THEME['label']

    amount_chart = create_bar_chart(amount_sorted, 'category', 'amount', '各成本项金额分布', chart_dir, f'cost_amount_{tag}.png', color='#007AC2')
    compare_chart = create_comparison_chart(amount_sorted, 'category', 'amount', 'last_period', '本期 vs 上期成本对比', chart_dir, f'cost_compare_{tag}.png')
    share_pie = create_pie_chart(share_sorted, 'category', 'amount', '成本结构占比', chart_dir, f'cost_share_{tag}.png')
    usage_chart = create_bar_chart(usage_sorted, 'category', 'budget_usage', '预算使用率', chart_dir, f'budget_usage_{tag}.png', color='#F39C12')
    variance_chart = create_bar_chart(variance_sorted, 'category', 'variance', '预算偏差金额', chart_dir, f'variance_bar_{tag}.png', color='#E74C3C')
    change_chart = create_bar_chart(change_sorted, 'category', 'change_rate', '成本变化率', chart_dir, f'change_rate_{tag}.png', color='#16A085')
    triple_chart = create_grouped_bar_chart(df.sort_values('amount', ascending=False), 'category', ['amount', 'budget', 'last_period'], ['本期', '预算', '上期'], '成本/预算/上期三维对比', chart_dir, f'cost_triple_{tag}.png', colors=['#007AC2', '#F39C12', '#95A5A6'])
    per_capita_chart = create_bar_chart(df.sort_values('per_capita_cost', ascending=False), 'category', 'per_capita_cost', '各成本项人均成本', chart_dir, f'per_capita_{tag}.png', color='#6C5CE7')

    over_budget_df = variance_sorted[variance_sorted['variance'] > 0].head(3)
    high_growth_df = change_sorted.head(3)

    summary_table = df[['category', 'amount', 'budget', 'budget_usage', 'change_rate']].copy()
    summary_table['amount'] = summary_table['amount'].map(lambda x: f"¥{fmt_num(round(x))}")
    summary_table['budget'] = summary_table['budget'].map(lambda x: f"¥{fmt_num(round(x))}")
    summary_table['budget_usage'] = summary_table['budget_usage'].map(fmt_pct)
    summary_table['change_rate'] = summary_table['change_rate'].map(fmt_pct)
    summary_table.columns = ['成本项', '本期金额', '预算', '预算使用率', '变化率']
    summary_table = summary_table.head(6)

    risk_table = df[['category', 'variance', 'budget_usage', 'change_rate', 'share', 'per_capita_cost']].copy()
    risk_table['risk_score'] = risk_table['variance'].apply(lambda v: max(v, 0) / 10000) + risk_table['budget_usage'] * 0.2 + risk_table['change_rate'].apply(lambda v: max(v, 0)) * 0.4
    risk_table = risk_table.sort_values(['risk_score', 'variance', 'change_rate'], ascending=False).head(5)
    risk_table['variance'] = risk_table['variance'].map(lambda x: f"¥{fmt_num(round(x))}")
    risk_table['budget_usage'] = risk_table['budget_usage'].map(fmt_pct)
    risk_table['change_rate'] = risk_table['change_rate'].map(fmt_pct)
    risk_table['share'] = risk_table['share'].map(fmt_pct)
    risk_table['per_capita_cost'] = risk_table['per_capita_cost'].map(lambda x: f"¥{fmt_num(round(x))}")
    risk_table.columns = ['成本项', '预算偏差', '预算使用率', '变化率', '结构占比', '人均成本', '风险分']

    add_cover_slide(prs)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, CURRENT_THEME['summary_title'])
    add_kpi_box(slide, 0.55, 1.15, 2.35, 1.05, '本期总成本', f'¥{fmt_num(round(total_amount))}', '累计', C('accent'))
    add_kpi_box(slide, 3.00, 1.15, 2.35, 1.05, '预算使用率', fmt_pct(budget_usage), '本期/预算', C('secondary'))
    add_kpi_box(slide, 5.45, 1.15, 2.35, 1.05, '人均成本', f'¥{fmt_num(round(avg_cost_per_head))}', '平均', C('warning'))
    add_kpi_box(slide, 7.90, 1.15, 2.35, 1.05, '最大成本项', biggest_cost, '结构核心', C('danger'))
    add_kpi_box(slide, 10.35, 1.15, 2.35, 1.05, '治理重点', highest_usage, '预算承压', C('accent'))
    add_summary_box(slide, 0.7, 2.6, 5.85, 2.40, '核心结论', [CURRENT_THEME['tone']['summary'], f'当前最大成本项为 {biggest_cost}，预算使用率 {fmt_pct(budget_usage)}', f'变化最快的成本项为 {fastest_growth}'], C('secondary'))
    add_summary_box(slide, 6.75, 2.6, 5.85, 2.40, '管理建议', [CURRENT_THEME['tone']['action'], f'建议优先治理 {highest_usage} 等高使用率项目', '同时对高波动项目建立滚动预测机制'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '💰 成本总览')
    cards = [
        ('本期总成本', f'¥{fmt_num(round(total_amount))}', '累计'),
        ('上期总成本', f'¥{fmt_num(round(total_last_period))}', '对比基线'),
        ('预算总额', f'¥{fmt_num(round(total_budget))}', '预算口径'),
        ('预算使用率', fmt_pct(budget_usage), '本期/预算'),
        ('人均成本', f'¥{fmt_num(round(avg_cost_per_head))}', '本期均值'),
        ('环比变化', fmt_pct(yoy_change), '本期 vs 上期'),
    ]
    x = 0.45
    for title, value, subtitle in cards:
        add_metric_card(slide, x, 1.15, 2.05, 1.10, title, value, subtitle)
        x += 2.13
    add_chart_image(slide, amount_chart, 0.6, 2.65, 6.1, 3.45)
    add_chart_image(slide, share_pie, 7.15, 2.65, 5.0, 3.45)
    add_summary_box(slide, 0.8, 6.08, 11.55, 0.72, '页面结论', [f'当前成本结构中 {biggest_cost} 占比最高，成本治理重点应从总额控制转向结构优化'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🧱 成本结构明细')
    add_chart_image(slide, amount_chart, 0.55, 1.25, 5.95, 4.45)
    add_table(slide, '核心成本项清单', summary_table, 6.75, 1.55, 5.6, 3.85, highlight_col='预算使用率')
    add_summary_box(slide, 0.75, 5.95, 5.55, 0.82, '结构判断', ['重点不是压缩全部成本，而是识别高占比且低效率投入', f'当前结构核心项为 {biggest_cost}'], C('secondary'))
    add_summary_box(slide, 6.75, 5.95, 5.55, 0.82, '管理动作', ['对高占比项目建立经营归因口径', '区分“必须投入”与“可优化投入”两类治理方式'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📉 本期 vs 上期变化')
    add_chart_image(slide, compare_chart, 0.55, 1.25, 6.1, 4.50)
    add_chart_image(slide, change_chart, 6.95, 1.25, 5.65, 4.50)
    add_summary_box(slide, 0.75, 5.95, 5.65, 0.82, '波动关注项', [f"{r['category']} 变化 {fmt_pct(r['change_rate'])}" for _, r in high_growth_df.iterrows()], C('warning'))
    add_summary_box(slide, 6.75, 5.95, 5.45, 0.82, '判断', ['高波动不一定是问题，但必须有业务解释与预算映射', '建议对异常波动项建立月度复盘说明'], C('danger'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📊 预算执行分析')
    add_chart_image(slide, usage_chart, 0.55, 1.25, 6.1, 4.50)
    add_chart_image(slide, variance_chart, 6.95, 1.25, 5.65, 4.50)
    add_summary_box(slide, 0.75, 5.95, 5.65, 0.82, '超预算重点项', [f"{r['category']} 超预算 ¥{fmt_num(round(r['variance']))}" for _, r in over_budget_df.iterrows()] or ['本期无超预算项目'], C('danger'))
    add_summary_box(slide, 6.75, 5.95, 5.45, 0.82, '治理建议', [f'优先治理 {highest_usage} 等预算承压项目', '对预算偏差较大的项目建立前置预警'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🔍 三维经营对比')
    add_chart_image(slide, triple_chart, 0.55, 1.25, 6.1, 4.45)
    add_chart_image(slide, per_capita_chart, 6.95, 1.25, 5.65, 4.45)
    add_summary_box(slide, 0.75, 5.90, 5.65, 0.87, '综合观察', ['将本期、预算、上期三口径放在一起，更容易识别结构性问题', '建议管理层优先关注连续两期上升且预算吃紧的项目'], C('secondary'))
    add_summary_box(slide, 6.75, 5.90, 5.45, 0.87, '效率观察', [f'整体人均成本约 ¥{fmt_num(round(avg_cost_per_head))}', '高人均成本项目应判断其是否对应关键能力与必要投入'], C('warning'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '⚠️ 风险与机会清单')
    add_table(slide, '综合风险成本项（按超预算/高使用率/高波动综合排序）', risk_table, 0.70, 1.50, 12.0, 3.80, highlight_col='风险分')
    add_summary_box(slide, 0.85, 5.70, 5.45, 0.90, '高风险特征', ['典型表现为：预算偏差为正 + 使用率高 + 变化率高', '建议对前 3 项形成专项说明与动作闭环'], C('danger'))
    add_summary_box(slide, 6.80, 5.70, 5.35, 0.90, '优化机会', ['对低价值、低必要性的费用项优先做压降', '对关键能力建设相关费用项保留必要投入'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📝 下阶段行动计划')
    add_summary_box(slide, 0.70, 1.35, 3.80, 2.10, '动作一｜治理超预算', [f'优先处理 {highest_usage} 等高使用率项目', '明确责任人、目标降幅与复盘周期'], C('danger'))
    add_summary_box(slide, 4.75, 1.35, 3.80, 2.10, '动作二｜优化结构', [f'围绕 {biggest_cost} 等高占比项目优化投向', '区分保增长投入与可压降投入'], C('warning'))
    add_summary_box(slide, 8.80, 1.35, 3.80, 2.10, '动作三｜提升效率', ['跟踪人均成本变化并结合业务产出判断质量', '建立按月滚动预测机制'], C('secondary'))

def main():
    global CURRENT_THEME
    parser = argparse.ArgumentParser(description='人工成本分析报告生成器')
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
    add_closing_slide(prs)
    output_file = os.path.join(args.output, f"cost_analysis_{args.style}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx")
    prs.save(output_file)
    print(f'📄 页数：{len(prs.slides)}')
    print(f'🎉 汇报生成成功：{output_file}')


if __name__ == '__main__':
    main()