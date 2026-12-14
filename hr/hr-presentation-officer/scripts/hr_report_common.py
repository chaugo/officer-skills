#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
from pathlib import Path
from datetime import datetime

import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_VERTICAL_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor

plt.rcParams['font.sans-serif'] = ['WenQuanYi Zen Hei', 'Microsoft YaHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

THEMES = {
    'classic_business': {
        'label': '数字孪生作者经典商务风',
        'primary': RGBColor(0, 82, 147),
        'secondary': RGBColor(0, 122, 194),
        'accent': RGBColor(46, 204, 113),
        'warning': RGBColor(243, 156, 18),
        'danger': RGBColor(231, 76, 60),
        'light_bg': RGBColor(236, 240, 246),
        'text': RGBColor(52, 73, 94),
        'subtext': RGBColor(110, 120, 130),
        'border': RGBColor(210, 218, 226),
    },
    'consulting': {
        'label': '数字孪生作者咨询顾问风',
        'primary': RGBColor(24, 43, 73),
        'secondary': RGBColor(74, 111, 165),
        'accent': RGBColor(0, 153, 110),
        'warning': RGBColor(224, 143, 46),
        'danger': RGBColor(192, 57, 43),
        'light_bg': RGBColor(245, 247, 250),
        'text': RGBColor(45, 52, 54),
        'subtext': RGBColor(99, 110, 114),
        'border': RGBColor(223, 230, 233),
    },
    'executive_minimal': {
        'label': '数字孪生作者极简高管风',
        'primary': RGBColor(34, 34, 34),
        'secondary': RGBColor(90, 90, 90),
        'accent': RGBColor(0, 120, 212),
        'warning': RGBColor(196, 128, 0),
        'danger': RGBColor(176, 0, 32),
        'light_bg': RGBColor(248, 248, 248),
        'text': RGBColor(34, 34, 34),
        'subtext': RGBColor(120, 120, 120),
        'border': RGBColor(225, 225, 225),
    },
    'brand_custom': {
        'label': '数字孪生作者定制风格',
        'primary': RGBColor(14, 72, 136),
        'secondary': RGBColor(36, 110, 186),
        'accent': RGBColor(28, 170, 120),
        'warning': RGBColor(214, 142, 34),
        'danger': RGBColor(198, 64, 52),
        'light_bg': RGBColor(242, 247, 252),
        'text': RGBColor(36, 48, 64),
        'subtext': RGBColor(105, 116, 128),
        'border': RGBColor(206, 220, 232),
    },
}

WHITE = RGBColor(255, 255, 255)
ACTIVE_STYLE = 'classic_business'
CURRENT_THEME = THEMES['classic_business']

COVER_COPY = {
    'classic_business': {
        'kicker': 'HR BUSINESS REPORT',
        'subtitle': '面向管理层的经营分析与决策参考',
        'meta_label': 'Business Presentation',
        'brand_name': 'AI数字孪生 | HR × AI实践',
        'brand_tagline': '用专业方法+AI执行重新定义人力资源',
        'footer_text': 'AI数字孪生 | HR × AI实践   用专业方法+AI执行重新定义人力资源',
        'closing_title': '结论与后续动作',
        'closing_footer': '将分析结果转化为行动，才是汇报真正的价值。',
    },
    'consulting': {
        'kicker': 'HR MANAGEMENT REVIEW',
        'subtitle': '围绕关键指标、风险问题与改进动作的专项汇报',
        'meta_label': 'Consulting Style',
        'brand_name': 'AI数字孪生 | HR × AI实践',
        'brand_tagline': '用专业方法+AI执行重新定义人力资源',
        'footer_text': 'AI数字孪生 | HR × AI实践   用专业方法+AI执行重新定义人力资源',
        'closing_title': '管理建议总结',
        'closing_footer': '报告的价值不止于展示结果，更在于推动管理动作落地。',
    },
    'executive_minimal': {
        'kicker': 'HR EXECUTIVE BRIEF',
        'subtitle': '支持经营判断的人力数据复盘',
        'meta_label': 'Executive Briefing',
        'brand_name': 'AI数字孪生 | HR × AI实践',
        'brand_tagline': '用专业方法+AI执行重新定义人力资源',
        'footer_text': 'AI数字孪生 | HR × AI实践   用专业方法+AI执行重新定义人力资源',
        'closing_title': '下一阶段重点建议',
        'closing_footer': '聚焦关键问题、明确责任与节奏，才能真正形成管理闭环。',
    },
    'brand_custom': {
        'kicker': 'HR BRANDED REPORT',
        'subtitle': 'AI 驱动的人力经营分析与管理决策支持',
        'meta_label': 'Brand Custom Delivery',
        'brand_name': 'AI数字孪生 | HR × AI实践',
        'brand_tagline': '用专业方法+AI执行重新定义人力资源',
        'footer_text': 'AI数字孪生 | HR × AI实践   用专业方法+AI执行重新定义人力资源',
        'closing_title': '品牌版管理建议',
        'closing_footer': '让每一份汇报都成为可复用、可交付、可决策的品牌化成果。',
    },
}


def _hex_to_rgb(value):
    if isinstance(value, RGBColor):
        return value
    raw = str(value).strip().lstrip('#')
    if len(raw) != 6:
        raise ValueError(f'非法颜色值: {value}')
    return RGBColor(int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16))


DEFAULT_BRAND_THEME = dict(THEMES['brand_custom'])
DEFAULT_BRAND_COPY = dict(COVER_COPY['brand_custom'])


def _resolve_asset_path(value, base_path=None):
    if not value:
        return None
    path = Path(value)
    if path.is_absolute() and path.exists():
        return str(path)
    if base_path:
        candidate = (base_path / value).resolve()
        if candidate.exists():
            return str(candidate)
    candidate = Path(value).resolve()
    if candidate.exists():
        return str(candidate)
    return str(path)


def get_logo_path(variant='default'):
    # Always check brand_custom config first (it holds logo paths)
    copy = COVER_COPY.get('brand_custom', {})
    key_map = {
        'default': 'logo_path',
        'dark': 'logo_dark_path',
        'light': 'logo_light_path',
        'icon': 'icon_path',
        'icon_dark': 'icon_dark_path',
    }
    logo_path = copy.get(key_map.get(variant, 'logo_path')) or copy.get('logo_path')
    if not logo_path:
        return None
    path = Path(logo_path)
    return str(path) if path.exists() else None


def add_logo(slide, x, y, w=None, h=None, variant='default'):
    logo_path = get_logo_path(variant)
    if not logo_path:
        return False
    kwargs = {}
    if w is not None:
        kwargs['width'] = Inches(w)
    if h is not None:
        kwargs['height'] = Inches(h)
    slide.shapes.add_picture(logo_path, Inches(x), Inches(y), **kwargs)
    return True


def load_brand_config(config_path=None):
    THEMES['brand_custom'] = dict(DEFAULT_BRAND_THEME)
    COVER_COPY['brand_custom'] = dict(DEFAULT_BRAND_COPY)
    if not config_path:
        return

    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f'品牌配置文件不存在: {config_path}')

    with path.open('r', encoding='utf-8') as f:
        data = json.load(f)

    theme_keys = ['primary', 'secondary', 'accent', 'warning', 'danger', 'light_bg', 'text', 'subtext', 'border']
    copy_keys = ['kicker', 'subtitle', 'meta_label', 'brand_name', 'brand_tagline', 'footer_text', 'closing_title', 'closing_footer', 'logo_path', 'logo_dark_path', 'logo_light_path', 'icon_path', 'icon_dark_path']

    for key in theme_keys:
        if key in data and data[key]:
            THEMES['brand_custom'][key] = _hex_to_rgb(data[key])
    for key in copy_keys:
        if key in data and data[key] is not None:
            value = data[key]
            if key == 'logo_path' and value:
                value = _resolve_asset_path(value, path.parent)
            COVER_COPY['brand_custom'][key] = value
    if data.get('label'):
        THEMES['brand_custom']['label'] = data['label']


def set_theme(style):
    global CURRENT_THEME, ACTIVE_STYLE
    ACTIVE_STYLE = style
    CURRENT_THEME = THEMES[style]


def C(name):
    return CURRENT_THEME[name]


def ensure_dir(path: str):
    Path(path).mkdir(parents=True, exist_ok=True)


def load_data(data_path: str) -> pd.DataFrame:
    if not os.path.exists(data_path):
        raise FileNotFoundError(f'数据文件不存在: {data_path}')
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
        return f'{n:,}'
    return str(n)


def fmt_pct(v):
    return f'{v:.1f}%'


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
    add_textbox(slide, 0.45, 0.22, 9.0, 0.42, title, 25, WHITE, True)
    add_textbox(slide, 10.4, 0.26, 2.3, 0.25, datetime.now().strftime('%Y-%m-%d'), 10, WHITE, False, PP_ALIGN.RIGHT)


def add_footer(slide, text=None):
    # gray line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.4), Inches(6.92), Inches(12.5), Inches(0.015))
    line.fill.solid()
    line.fill.fore_color.rgb = C('border')
    line.line.fill.background()
    # footer text below line, left side
    copy = get_cover_copy()
    footer_text = text or copy.get('footer_text', 'Generated by HR Report Suite')
    add_textbox(slide, 0.45, 6.98, 7.2, 0.2, footer_text, 9, C('subtext'))
    # small logo below line, right side, tight to the line
    added = add_logo(slide, 12.00, 6.94, w=0.42, variant='icon')
    if not added:
        add_textbox(slide, 10.9, 6.98, 1.7, 0.18, copy.get('brand_name', 'HR Report Suite'), 8.5, C('subtext'), True, PP_ALIGN.RIGHT)


def get_cover_copy():
    return COVER_COPY.get(ACTIVE_STYLE, COVER_COPY['classic_business'])


def add_metric_card(slide, x, y, w, h, title, value, subtitle=''):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.fill.solid()
    card.fill.fore_color.rgb = C('light_bg')
    card.line.color.rgb = C('secondary')
    card.line.width = Pt(1.3)
    add_textbox(slide, x, y + 0.10, w, 0.20, title, 11, C('subtext'), False, PP_ALIGN.CENTER)
    add_textbox(slide, x, y + 0.36, w, 0.34, value, 21, C('primary'), True, PP_ALIGN.CENTER)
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
    ax.tick_params(axis='x', rotation=25)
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


def add_cover_slide(prs, title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    copy = get_cover_copy()
    add_full_bg(slide, C('primary'))

    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.18))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = C('accent')
    top_bar.line.fill.background()

    mid_line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(4.62), Inches(9.35), Inches(0.05))
    mid_line.fill.solid()
    mid_line.fill.fore_color.rgb = C('accent')
    mid_line.line.fill.background()

    label_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.82), Inches(0.72), Inches(2.35), Inches(0.48))
    label_box.fill.solid()
    label_box.fill.fore_color.rgb = C('secondary')
    label_box.line.fill.background()
    add_textbox(slide, 0.95, 0.80, 2.0, 0.18, copy['kicker'], 10.5, WHITE, True)

    add_textbox(slide, 0.82, 1.55, 9.4, 0.70, title, 28, WHITE, True)
    add_textbox(slide, 0.85, 2.52, 9.0, 0.42, subtitle, 16, WHITE, False)
    add_textbox(slide, 0.85, 3.05, 8.9, 0.32, copy['subtitle'], 12.5, WHITE, False)

    meta_panel = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.82), Inches(5.15), Inches(5.4), Inches(1.10))
    meta_panel.fill.solid()
    meta_panel.fill.fore_color.rgb = WHITE
    meta_panel.fill.transparency = 0.08
    meta_panel.line.color.rgb = C('accent')
    meta_panel.line.width = Pt(1.2)
    add_textbox(slide, 1.05, 5.32, 1.2, 0.18, '生成日期', 9.5, C('subtext'), True)
    add_textbox(slide, 1.05, 5.55, 1.5, 0.22, datetime.now().strftime('%Y.%m.%d'), 13, C('primary'), True)
    add_textbox(slide, 2.75, 5.32, 1.0, 0.18, '风格', 9.5, C('subtext'), True)
    add_textbox(slide, 2.75, 5.55, 1.3, 0.22, CURRENT_THEME['label'], 13, C('primary'), True)
    add_textbox(slide, 4.35, 5.32, 1.3, 0.18, '交付定位', 9.5, C('subtext'), True)
    add_textbox(slide, 4.35, 5.55, 1.6, 0.22, copy['meta_label'], 13, C('primary'), True)

    add_textbox(slide, 0.86, 6.45, 9.4, 0.22, copy.get('brand_name', 'HR Report Suite'), 11.5, WHITE, True)
    add_textbox(slide, 0.86, 6.68, 9.4, 0.18, copy.get('brand_tagline', ''), 9.5, WHITE, False)

    added = add_logo(slide, 9.95, 0.74, w=4.13, variant='dark')
    if not added:
        add_textbox(slide, 10.62, 0.98, 1.90, 0.22, copy.get('brand_name', 'HR Report Suite'), 12, WHITE, True, PP_ALIGN.CENTER)


def add_closing_slide(prs, closing_text):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    copy = get_cover_copy()
    add_full_bg(slide, C('primary'))

    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.18))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = C('accent')
    top_bar.line.fill.background()

    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.86), Inches(2.18), Inches(4.1), Inches(0.05))
    line.fill.solid()
    line.fill.fore_color.rgb = C('accent')
    line.line.fill.background()

    add_textbox(slide, 0.86, 1.28, 4.0, 0.24, copy['closing_title'], 12, WHITE, True)
    add_textbox(slide, 0.82, 2.42, 7.2, 0.60, closing_text, 24, WHITE, True)
    add_textbox(slide, 0.86, 3.28, 6.8, 0.24, copy['closing_footer'], 12, WHITE, False)
    add_textbox(slide, 0.86, 6.64, 5.9, 0.20, copy.get('footer_text', 'Generated by HR Report Suite'), 10, WHITE, False)

    added = add_logo(slide, 9.82, 0.76, w=4.32, variant='dark')
    if not added:
        add_textbox(slide, 10.70, 1.02, 1.85, 0.22, copy.get('brand_name', 'HR Report Suite'), 11, WHITE, True, PP_ALIGN.CENTER)
