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
        "cover_subtitle": "渠道效果、漏斗转化与效率分析",
        "summary_title": "📌 管理层摘要",
        "tone": {
            "summary": "本期招聘表现呈现“高产出渠道集中、高成本渠道分化”的结构性特征。",
            "action": "建议将预算资源进一步向高转化渠道集中，并同步治理高成本低产出渠道。",
            "closing": "建议将招聘复盘机制升级为月度经营分析机制。",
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
        "cover_subtitle": "基于渠道效率与成本结构的经营复盘",
        "summary_title": "📌 Executive Summary",
        "tone": {
            "summary": "核心问题不是渠道数量不足，而是渠道结构与预算配置效率仍有提升空间。",
            "action": "建议围绕“高转化、高接受、高性价比”三条主线重构渠道策略。",
            "closing": "下一阶段应形成按岗位、按区域、按渠道的精细化经营节奏。",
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
        "cover_subtitle": "面向管理层的招聘经营复盘",
        "summary_title": "📌 管理摘要",
        "tone": {
            "summary": "本期招聘结果达成，但结构效率仍有优化空间。",
            "action": "建议压缩低效投入，强化高价值渠道的持续供给能力。",
            "closing": "下一阶段应追求更少投入、更高质量、更稳定交付。",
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
    card.line.width = Pt(1.4)
    add_textbox(slide, x, y + 0.10, w, 0.22, title, 11, C('subtext'), False, PP_ALIGN.CENTER)
    add_textbox(slide, x, y + 0.37, w, 0.36, value, 22, C('primary'), True, PP_ALIGN.CENTER)
    if subtitle:
        add_textbox(slide, x, y + h - 0.22, w, 0.16, subtitle, 9, C('secondary'), False, PP_ALIGN.CENTER)


def add_summary_box(slide, x, y, w, h, title, lines, border_color=None):
    border_color = border_color or C('secondary')
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = WHITE
    box.line.color.rgb = border_color
    box.line.width = Pt(1.2)
    add_textbox(slide, x + 0.2, y + 0.10, w - 0.4, 0.26, title, 14, C('primary'), True)
    cur_y = y + 0.42
    for line in lines[:5]:
        add_textbox(slide, x + 0.25, cur_y, w - 0.5, 0.24, f'• {line}', 10.5, C('text'))
        cur_y += 0.25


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


def save_chart(fig, chart_dir, filename):
    ensure_dir(chart_dir)
    path = os.path.join(chart_dir, filename)
    fig.savefig(path, dpi=200, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return path


def create_bar_chart(df, category_col, value_col, title, chart_dir, filename, color=None):
    color = color or '#007AC2'
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(df[category_col].astype(str), df[value_col], color=color)
    ax.set_title(title, fontsize=14)
    ax.tick_params(axis='x', rotation=25)
    ax.grid(axis='y', linestyle='--', alpha=0.3)
    fig.tight_layout()
    return save_chart(fig, chart_dir, filename)


def create_grouped_bar_chart(df, category_col, value_cols, labels, title, chart_dir, filename, colors=None):
    colors = colors or ['#007AC2', '#2ECC71', '#F39C12']
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    x = list(range(len(df)))
    width = 0.22
    offsets = [-(len(value_cols)-1)/2 * width + i * width for i in range(len(value_cols))]
    for idx, col in enumerate(value_cols):
        ax.bar([v + offsets[idx] for v in x], df[col], width=width, label=labels[idx], color=colors[idx % len(colors)])
    ax.set_xticks(x)
    ax.set_xticklabels(df[category_col].astype(str), rotation=25)
    ax.set_title(title, fontsize=14)
    ax.grid(axis='y', linestyle='--', alpha=0.3)
    ax.legend()
    fig.tight_layout()
    return save_chart(fig, chart_dir, filename)


def create_funnel_chart(stage_df, title, chart_dir, filename):
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    stages = stage_df['stage'].tolist()
    values = stage_df['value'].tolist()
    colors = ['#182B49', '#4A6FA5', '#7EA6E0', '#2ECC71']
    ax.barh(stages, values, color=colors[:len(stages)])
    ax.invert_yaxis()
    ax.set_title(title, fontsize=14)
    ax.grid(axis='x', linestyle='--', alpha=0.3)
    for i, v in enumerate(values):
        ax.text(v, i, f' {fmt_num(int(v))}', va='center', fontsize=10)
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


def add_cover_slide(prs):
    from hr_report_common import add_cover_slide as _common_cover
    _common_cover(prs, '招聘复盘报告', CURRENT_THEME.get('cover_subtitle', ''))


def add_closing_slide(prs):
    from hr_report_common import add_closing_slide as _common_closing
    _common_closing(prs, CURRENT_THEME['tone']['closing'])


def build_report(prs, df, output_dir):
    for col in ['channel', 'resumes', 'interviews', 'offers', 'hires']:
        if col not in df.columns:
            raise ValueError(f'缺少字段: {col}')
    if 'cost' not in df.columns:
        df['cost'] = 0

    for col in ['resumes', 'interviews', 'offers', 'hires', 'cost']:
        df[col] = df[col].apply(safe_float)

    total_resumes = int(df['resumes'].sum())
    total_interviews = int(df['interviews'].sum())
    total_offers = int(df['offers'].sum())
    total_hires = int(df['hires'].sum())
    total_cost = float(df['cost'].sum())
    interview_rate = total_interviews / total_resumes * 100 if total_resumes else 0
    offer_rate = total_offers / total_interviews * 100 if total_interviews else 0
    hire_rate = total_hires / total_offers * 100 if total_offers else 0
    overall_hire_rate = total_hires / total_resumes * 100 if total_resumes else 0
    cost_per_hire = total_cost / total_hires if total_hires else 0

    df['interview_rate'] = df.apply(lambda r: (r['interviews'] / r['resumes'] * 100) if r['resumes'] else 0, axis=1)
    df['offer_rate'] = df.apply(lambda r: (r['offers'] / r['interviews'] * 100) if r['interviews'] else 0, axis=1)
    df['hire_rate'] = df.apply(lambda r: (r['hires'] / r['resumes'] * 100) if r['resumes'] else 0, axis=1)
    df['offer_accept_rate'] = df.apply(lambda r: (r['hires'] / r['offers'] * 100) if r['offers'] else 0, axis=1)
    df['cost_per_hire'] = df.apply(lambda r: (r['cost'] / r['hires']) if r['hires'] else 0, axis=1)
    df['resume_per_hire'] = df.apply(lambda r: (r['resumes'] / r['hires']) if r['hires'] else 0, axis=1)
    df['cost_share'] = df.apply(lambda r: (r['cost'] / total_cost * 100) if total_cost else 0, axis=1)

    chart_dir = os.path.join(output_dir, '_charts')
    ensure_dir(chart_dir)
    hire_chart = create_bar_chart(df.sort_values('hires', ascending=False), 'channel', 'hires', '各渠道入职人数', chart_dir, f'recruit_hires_{CURRENT_THEME["label"]}.png', color='#2ECC71')
    cost_chart = create_bar_chart(df.sort_values('cost_per_hire', ascending=False), 'channel', 'cost_per_hire', '各渠道单人成本', chart_dir, f'recruit_cost_{CURRENT_THEME["label"]}.png', color='#F39C12')
    stage_df = pd.DataFrame({'stage': ['简历', '面试', 'Offer', '入职'], 'value': [total_resumes, total_interviews, total_offers, total_hires]})
    stage_pie = create_pie_chart(stage_df, 'stage', 'value', '招聘阶段占比', chart_dir, f'recruit_stage_pie_{CURRENT_THEME["label"]}.png')
    funnel_chart = create_funnel_chart(stage_df, '招聘漏斗转化', chart_dir, f'recruit_funnel_{CURRENT_THEME["label"]}.png')
    conv_chart = create_grouped_bar_chart(df.sort_values('hire_rate', ascending=False), 'channel', ['interview_rate', 'offer_rate', 'offer_accept_rate'], ['简历→面试', '面试→Offer', 'Offer→入职'], '各渠道转化率对比', chart_dir, f'recruit_conversion_{CURRENT_THEME["label"]}.png')
    volume_chart = create_grouped_bar_chart(df.sort_values('resumes', ascending=False), 'channel', ['resumes', 'interviews', 'hires'], ['简历量', '面试量', '入职量'], '各渠道量级对比', chart_dir, f'recruit_volume_{CURRENT_THEME["label"]}.png')
    cost_share_chart = create_pie_chart(df.sort_values('cost', ascending=False), 'channel', 'cost', '渠道成本占比', chart_dir, f'recruit_cost_share_{CURRENT_THEME["label"]}.png')

    best_channel = df.sort_values('hire_rate', ascending=False).iloc[0]['channel'] if len(df) else '-'
    costly_channel = df.sort_values('cost_per_hire', ascending=False).iloc[0]['channel'] if len(df) else '-'
    biggest_volume_channel = df.sort_values('resumes', ascending=False).iloc[0]['channel'] if len(df) else '-'
    best_offer_accept = df.sort_values('offer_accept_rate', ascending=False).iloc[0]['channel'] if len(df) else '-'
    best_interview = df.sort_values('interview_rate', ascending=False).iloc[0]['channel'] if len(df) else '-'

    add_cover_slide(prs)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, CURRENT_THEME['summary_title'])
    add_kpi_box(slide, 0.55, 1.15, 2.35, 1.05, '入职人数', fmt_num(total_hires), '本周期累计', C('accent'))
    add_kpi_box(slide, 3.00, 1.15, 2.35, 1.05, '整体转化率', fmt_pct(overall_hire_rate), '简历→入职', C('secondary'))
    add_kpi_box(slide, 5.45, 1.15, 2.35, 1.05, '单人成本', f'¥{fmt_num(round(cost_per_hire))}', '平均', C('warning'))
    add_kpi_box(slide, 7.90, 1.15, 2.35, 1.05, '最佳渠道', best_channel, '建议加码', C('accent'))
    add_kpi_box(slide, 10.35, 1.15, 2.35, 1.05, '治理重点', costly_channel, '成本偏高', C('danger'))
    add_summary_box(slide, 0.7, 2.6, 5.85, 2.35, '核心结论', [CURRENT_THEME['tone']['summary'], f'本期共获取简历 {fmt_num(total_resumes)} 份，最终入职 {fmt_num(total_hires)} 人', f'高转化渠道主要集中在 {best_channel}'], C('secondary'))
    add_summary_box(slide, 6.75, 2.6, 5.85, 2.35, '管理建议', [CURRENT_THEME['tone']['action'], f'建议优先优化 {costly_channel} 的投入产出比', '形成核心渠道、补充渠道、试验渠道的三级管理机制'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🎯 招聘总览')
    cards = [('简历总量', fmt_num(total_resumes), '累计'), ('面试人数', fmt_num(total_interviews), f'转化 {fmt_pct(interview_rate)}'), ('Offer数', fmt_num(total_offers), f'转化 {fmt_pct(offer_rate)}'), ('入职人数', fmt_num(total_hires), f'接受率 {fmt_pct(hire_rate)}'), ('总成本', f'¥{fmt_num(round(total_cost))}', '累计'), ('单人成本', f'¥{fmt_num(round(cost_per_hire))}', '平均')]
    x = 0.45
    for title, value, subtitle in cards:
        add_metric_card(slide, x, 1.15, 2.05, 1.10, title, value, subtitle)
        x += 2.13
    add_chart_image(slide, hire_chart, 0.6, 2.65, 6.1, 3.45)
    add_chart_image(slide, stage_pie, 7.2, 2.65, 5.0, 3.45)
    add_summary_box(slide, 0.8, 6.08, 11.55, 0.72, '页面结论', [f'整体简历转入职转化率 {fmt_pct(overall_hire_rate)}，后续重点不只是扩量，更是提升结构质量'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🧭 招聘漏斗分析')
    add_chart_image(slide, funnel_chart, 0.65, 1.25, 5.8, 4.6)
    add_chart_image(slide, conv_chart, 6.65, 1.25, 5.95, 4.6)
    add_summary_box(slide, 0.8, 5.95, 5.45, 0.82, '漏斗结论', [f'简历→面试：{fmt_pct(interview_rate)}', f'面试→Offer：{fmt_pct(offer_rate)}', f'Offer→入职：{fmt_pct(hire_rate)}'], C('secondary'))
    add_summary_box(slide, 6.8, 5.95, 5.4, 0.82, '亮点渠道', [f'面试转化最佳：{best_interview}', f'Offer接受最佳：{best_offer_accept}'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📱 渠道效果分析')
    add_chart_image(slide, cost_chart, 0.6, 1.25, 6.1, 4.55)
    add_chart_image(slide, hire_chart, 6.9, 1.25, 5.9, 4.55)
    add_summary_box(slide, 0.8, 5.98, 5.75, 0.82, '投入产出判断', [f'建议继续加码 {best_channel}', f'优先治理 {costly_channel}'], C('accent'))
    add_summary_box(slide, 6.75, 5.98, 5.45, 0.82, '效率提醒', [f'平均单人成本 ¥{fmt_num(round(cost_per_hire))}', f'总成本投入 ¥{fmt_num(round(total_cost))}'], C('warning'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '💸 成本结构与预算投向')
    add_chart_image(slide, cost_share_chart, 0.65, 1.25, 5.3, 4.55)
    spend_df = df[['channel', 'cost', 'cost_share', 'hires']].copy().sort_values('cost', ascending=False)
    spend_df.columns = ['渠道', '成本', '成本占比', '入职']
    spend_df['成本'] = spend_df['成本'].apply(lambda v: f'¥{fmt_num(round(v))}')
    spend_df['成本占比'] = spend_df['成本占比'].apply(fmt_pct)
    spend_df['入职'] = spend_df['入职'].apply(lambda v: int(round(v)))
    add_table(slide, '渠道成本明细表', spend_df.head(6), 6.25, 1.6, 6.05, 3.8, highlight_col='成本占比')
    add_summary_box(slide, 0.8, 5.98, 11.35, 0.78, '页面结论', [f'当前预算更多投向 {biggest_volume_channel} 等大流量渠道，但后续应更加看重真实入职效率与成本占比'], C('warning'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📊 渠道量级与明细')
    add_chart_image(slide, volume_chart, 0.55, 1.2, 6.2, 4.5)
    detail_df = df[['channel', 'resumes', 'interviews', 'offers', 'hires']].copy()
    detail_df.columns = ['渠道', '简历', '面试', 'Offer', '入职']
    detail_df = detail_df.sort_values('入职', ascending=False).head(6)
    for col in ['简历', '面试', 'Offer', '入职']:
        detail_df[col] = detail_df[col].apply(lambda v: int(round(v)))
    add_table(slide, '渠道量级明细表', detail_df, 6.95, 1.5, 5.6, 3.95, highlight_col='入职')
    add_summary_box(slide, 0.8, 5.98, 11.5, 0.78, '页面结论', ['高简历量渠道未必带来最高入职，建议把渠道评估从“量”升级为“量+质+成本”联合判断'], C('secondary'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🧾 渠道效率明细')
    efficiency_df = df[['channel', 'hire_rate', 'offer_accept_rate', 'cost_per_hire', 'resume_per_hire']].copy()
    efficiency_df.columns = ['渠道', '入职转化率', 'Offer接受率', '单人成本', '单次入职所需简历']
    efficiency_df = efficiency_df.sort_values('入职转化率', ascending=False).head(6)
    efficiency_df['入职转化率'] = efficiency_df['入职转化率'].apply(fmt_pct)
    efficiency_df['Offer接受率'] = efficiency_df['Offer接受率'].apply(fmt_pct)
    efficiency_df['单人成本'] = efficiency_df['单人成本'].apply(lambda v: f'¥{fmt_num(round(v))}')
    efficiency_df['单次入职所需简历'] = efficiency_df['单次入职所需简历'].apply(lambda v: round(v, 1))
    add_table(slide, '渠道效率评分表', efficiency_df, 0.55, 1.4, 12.1, 4.7, highlight_col='入职转化率')
    add_summary_box(slide, 0.8, 6.18, 11.5, 0.58, '页面结论', ['应保留高接受率渠道作为核心供给池，对高成本低转化渠道实施预算收缩或重新谈价'], C('danger'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '⚠️ 关键问题诊断')
    add_summary_box(slide, 0.7, 1.35, 3.9, 2.0, '问题1：成本集中', [f'{costly_channel} 单人成本偏高，对总预算形成压力', '需核查外部合作报价与交付质量'], C('danger'))
    add_summary_box(slide, 4.75, 1.35, 3.9, 2.0, '问题2：量质失衡', [f'{biggest_volume_channel} 提供大量简历，但仍需审视最终入职产出', '避免被表面流量误导'], C('warning'))
    add_summary_box(slide, 8.8, 1.35, 3.8, 2.0, '问题3：结构模糊', ['核心渠道与试验渠道预算边界仍不清晰', '建议建立复盘与淘汰机制'], C('secondary'))
    add_summary_box(slide, 0.8, 3.9, 11.6, 1.72, '管理层关注点', ['是否存在持续占用预算却没有稳定产出的渠道？', '是否已将高接受率渠道沉淀为长期合作资源？', '是否具备岗位级、区域级、渠道级的精细化打法？'], C('primary'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🗓️ 下阶段行动计划')
    add_summary_box(slide, 0.8, 1.35, 3.8, 2.0, '动作A：预算优化', ['下周期对高成本低转化渠道降配 20%~30%', '释放预算到高接受率渠道'], C('accent'))
    add_summary_box(slide, 4.8, 1.35, 3.8, 2.0, '动作B：过程治理', ['按周追踪简历→面试→Offer→入职四段转化', '建立异常波动预警'], C('secondary'))
    add_summary_box(slide, 8.8, 1.35, 3.8, 2.0, '动作C：渠道分层', ['核心渠道保供给', '补充渠道保弹性', '试验渠道小额试投'], C('warning'))
    add_summary_box(slide, 0.8, 3.95, 11.6, 1.7, '下月目标建议', [f'保持 {best_channel} 等高转化渠道的资源优先级', f'针对 {costly_channel} 制定专项优化方案', CURRENT_THEME['tone']['closing']], C('accent'))
    add_footer(slide)

    add_closing_slide(prs)


def main():
    global CURRENT_THEME
    parser = argparse.ArgumentParser(description='招聘复盘报告生成器')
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
    output_file = os.path.join(args.output, f"recruitment_review_{args.style}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx")
    prs.save(output_file)
    print(f'📄 页数：{len(prs.slides)}')
    print(f'🎉 汇报生成成功：{output_file}')


if __name__ == '__main__':
    main()