#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import argparse
from datetime import datetime

from hr_report_common import (
    THEMES, set_theme, C, ensure_dir, load_data, safe_float, safe_int, fmt_num, fmt_pct,
    create_presentation, add_header, add_footer, add_metric_card, add_kpi_box, add_summary_box,
    add_table, create_bar_chart, create_grouped_bar_chart, create_pie_chart, add_chart_image,
    add_cover_slide, add_closing_slide, load_brand_config
)

TONE = {
    'classic_business': {'subtitle': '九宫格分布、继任覆盖与高潜人才经营分析', 'closing': '建议将人才盘点结果转化为继任与发展动作，而不止停留在评估。'},
    'consulting': {'subtitle': '围绕关键岗位继任、高潜储备与人才风险的经营复盘', 'closing': '下一阶段应形成关键岗位人才供给与发展节奏的一体化机制。'},
    'executive_minimal': {'subtitle': '面向管理层的人才盘点简报', 'closing': '聚焦关键岗位、关键人才、关键风险。'},
    'brand_custom': {'subtitle': 'AI驱动的品牌化经营分析与管理决策支持', 'closing': '让每一份汇报都成为可复用、可交付、可决策的品牌化成果。'},
}


def build_report(prs, df, output_dir, style):
    required = ['department', 'talent_count', 'high_potential', 'ready_successor', 'critical_positions', 'performance_score', 'potential_score', 'retention_risk']
    for col in required:
        if col not in df.columns:
            raise ValueError(f'缺少字段: {col}')
    for col in ['talent_count', 'high_potential', 'ready_successor', 'critical_positions']:
        df[col] = df[col].apply(safe_int)
    for col in ['performance_score', 'potential_score', 'retention_risk']:
        df[col] = df[col].apply(safe_float)

    total_talent = int(df['talent_count'].sum())
    total_high_potential = int(df['high_potential'].sum())
    total_ready = int(df['ready_successor'].sum())
    total_critical = int(df['critical_positions'].sum())
    successor_coverage = total_ready / total_critical * 100 if total_critical else 0
    high_potential_ratio = total_high_potential / total_talent * 100 if total_talent else 0
    avg_risk = df['retention_risk'].mean() if len(df) else 0

    df['hipo_ratio'] = df.apply(lambda r: (r['high_potential'] / r['talent_count'] * 100) if r['talent_count'] else 0, axis=1)
    df['coverage_rate'] = df.apply(lambda r: (r['ready_successor'] / r['critical_positions'] * 100) if r['critical_positions'] else 0, axis=1)
    df['risk_score'] = df['retention_risk'] * 0.5 + (100 - df['coverage_rate']) * 0.3 + (100 - df['hipo_ratio']) * 0.2
    df['ninebox_zone'] = df.apply(lambda r: '高绩效高潜力' if r['performance_score'] >= 4 and r['potential_score'] >= 4 else ('高绩效中潜力' if r['performance_score'] >= 4 and r['potential_score'] >= 3 else ('中绩效高潜力' if r['performance_score'] >= 3 and r['potential_score'] >= 4 else '其他')), axis=1)

    key_department = df.sort_values('high_potential', ascending=False).iloc[0]['department']
    risky_department = df.sort_values('retention_risk', ascending=False).iloc[0]['department']
    weak_successor_department = df.sort_values('coverage_rate').iloc[0]['department']

    chart_dir = os.path.join(output_dir, '_charts')
    ensure_dir(chart_dir)
    tag = THEMES[style]['label']
    hipo_chart = create_bar_chart(df.sort_values('high_potential', ascending=False), 'department', 'high_potential', '各部门高潜人数', chart_dir, f'talent_hipo_{tag}.png', color='#2ECC71')
    successor_chart = create_grouped_bar_chart(df.sort_values('critical_positions', ascending=False), 'department', ['critical_positions', 'ready_successor'], ['关键岗位', '即战继任者'], '关键岗位继任覆盖对比', chart_dir, f'talent_successor_{tag}.png', colors=['#007AC2', '#F39C12'])
    risk_chart = create_bar_chart(df.sort_values('retention_risk', ascending=False), 'department', 'retention_risk', '部门人才流失风险', chart_dir, f'talent_risk_{tag}.png', color='#E74C3C')
    score_chart = create_grouped_bar_chart(df.sort_values('performance_score', ascending=False), 'department', ['performance_score', 'potential_score'], ['绩效得分', '潜力得分'], '绩效与潜力对比', chart_dir, f'talent_scores_{tag}.png', colors=['#6C5CE7', '#16A085'])
    pie_chart = create_pie_chart(df.groupby('ninebox_zone', as_index=False)['talent_count'].sum().sort_values('talent_count', ascending=False), 'ninebox_zone', 'talent_count', '九宫格关键象限占比', chart_dir, f'talent_ninebox_{tag}.png')

    table_df = df[['department', 'talent_count', 'high_potential', 'coverage_rate', 'retention_risk']].copy().sort_values('retention_risk', ascending=False)
    table_df['coverage_rate'] = table_df['coverage_rate'].map(fmt_pct)
    table_df['retention_risk'] = table_df['retention_risk'].map(lambda x: round(x, 1))
    table_df.columns = ['部门', '人才数', '高潜人数', '继任覆盖率', '流失风险']

    add_cover_slide(prs, '人才盘点报告', TONE[style]['subtitle'])

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📌 管理层摘要')
    add_kpi_box(slide, 0.55, 1.15, 2.35, 1.05, '盘点人数', fmt_num(total_talent), '覆盖范围', C('accent'))
    add_kpi_box(slide, 3.00, 1.15, 2.35, 1.05, '高潜占比', fmt_pct(high_potential_ratio), '高潜储备', C('secondary'))
    add_kpi_box(slide, 5.45, 1.15, 2.35, 1.05, '继任覆盖', fmt_pct(successor_coverage), '关键岗位', C('warning'))
    add_kpi_box(slide, 7.90, 1.15, 2.35, 1.05, '高潜集中', key_department, '重点培养', C('accent'))
    add_kpi_box(slide, 10.35, 1.15, 2.35, 1.05, '风险最高', risky_department, '优先保留', C('danger'))
    add_summary_box(slide, 0.7, 2.6, 5.85, 2.35, '核心结论', [f'高潜人才共 {fmt_num(total_high_potential)} 人，占比 {fmt_pct(high_potential_ratio)}', f'关键岗位继任覆盖率 {fmt_pct(successor_coverage)}', f'流失风险最高部门为 {risky_department}'], C('secondary'))
    add_summary_box(slide, 6.75, 2.6, 5.85, 2.35, '管理建议', ['将高潜识别与发展资源绑定', f'对 {weak_successor_department} 等低覆盖部门优先补继任', '对高风险部门建立关键人才保留动作'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '👥 组织人才总览')
    cards = [('人才总数', fmt_num(total_talent), '覆盖'), ('高潜人数', fmt_num(total_high_potential), '储备'), ('关键岗位', fmt_num(total_critical), '总数'), ('即战继任', fmt_num(total_ready), '储备'), ('继任覆盖', fmt_pct(successor_coverage), '关键岗位'), ('平均风险', f'{avg_risk:.1f}', '评分')]
    x = 0.45
    for title, value, subtitle in cards:
        add_metric_card(slide, x, 1.15, 2.05, 1.10, title, value, subtitle)
        x += 2.13
    add_chart_image(slide, hipo_chart, 0.6, 2.65, 6.1, 3.45)
    add_chart_image(slide, pie_chart, 7.15, 2.65, 5.0, 3.45)
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🧭 九宫格与人才结构')
    add_chart_image(slide, score_chart, 0.55, 1.25, 6.1, 4.45)
    add_chart_image(slide, pie_chart, 6.95, 1.25, 5.0, 4.45)
    add_summary_box(slide, 0.75, 5.95, 5.65, 0.82, '结构判断', ['高绩效高潜力群体是未来干部和关键岗位的主要供给池', '需重点关注中绩效高潜力人群的培养提速'], C('secondary'))
    add_summary_box(slide, 6.75, 5.95, 5.45, 0.82, '动作', ['建立九宫格结果与发展动作的映射表', '分层制定高潜、稳态、风险人才动作'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🪜 关键岗位继任计划')
    add_chart_image(slide, successor_chart, 0.55, 1.25, 6.1, 4.45)
    add_table(slide, '继任覆盖明细', table_df.sort_values('继任覆盖率').head(6), 6.95, 1.55, 5.55, 3.85, highlight_col='继任覆盖率')
    add_summary_box(slide, 0.75, 5.95, 5.65, 0.82, '继任判断', [f'整体继任覆盖率 {fmt_pct(successor_coverage)}', f'最薄弱部门：{weak_successor_department}'], C('warning'))
    add_summary_box(slide, 6.75, 5.95, 5.45, 0.82, '动作', ['关键岗位至少配置 1 名 ready now 或 ready soon 继任者', '对无继任岗位建立专项补齐计划'], C('danger'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🌟 高潜人才分析')
    add_chart_image(slide, hipo_chart, 0.55, 1.25, 6.1, 4.45)
    hipo_df = df[['department', 'high_potential', 'hipo_ratio', 'performance_score', 'potential_score']].copy().sort_values('high_potential', ascending=False)
    hipo_df['hipo_ratio'] = hipo_df['hipo_ratio'].map(fmt_pct)
    hipo_df['performance_score'] = hipo_df['performance_score'].map(lambda x: round(x, 1))
    hipo_df['potential_score'] = hipo_df['potential_score'].map(lambda x: round(x, 1))
    hipo_df.columns = ['部门', '高潜人数', '高潜占比', '绩效得分', '潜力得分']
    add_table(slide, '高潜人才明细', hipo_df.head(6), 6.95, 1.55, 5.55, 3.85, highlight_col='高潜占比')
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '⚠️ 人才风险识别')
    add_chart_image(slide, risk_chart, 0.55, 1.25, 6.1, 4.45)
    risk_df = df[['department', 'retention_risk', 'coverage_rate', 'high_potential']].copy().sort_values('retention_risk', ascending=False)
    risk_df['coverage_rate'] = risk_df['coverage_rate'].map(fmt_pct)
    risk_df['retention_risk'] = risk_df['retention_risk'].map(lambda x: round(x, 1))
    risk_df.columns = ['部门', '流失风险', '继任覆盖率', '高潜人数']
    add_table(slide, '风险部门明细', risk_df.head(6), 6.95, 1.55, 5.55, 3.85, highlight_col='流失风险')
    add_summary_box(slide, 0.75, 5.95, 5.65, 0.82, '风险判断', [f'风险最高部门：{risky_department}', '高风险 + 低覆盖的部门需要优先行动'], C('danger'))
    add_summary_box(slide, 6.75, 5.95, 5.45, 0.82, '动作', ['建立关键人才保留访谈与岗位替补方案', '将风险人才纳入季度跟踪名单'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🧩 人才差距与机会')
    add_summary_box(slide, 0.70, 1.35, 3.80, 2.10, '差距一｜继任薄弱', [f'{weak_successor_department} 等部门关键岗位覆盖不足', '说明人才供给链仍需补强'], C('warning'))
    add_summary_box(slide, 4.75, 1.35, 3.80, 2.10, '差距二｜流失风险', [f'{risky_department} 风险偏高', '需同步做保留与替补'], C('danger'))
    add_summary_box(slide, 8.80, 1.35, 3.80, 2.10, '机会｜高潜集中', [f'{key_department} 的高潜储备较强', '可作为干部梯队重点来源'], C('accent'))
    add_summary_box(slide, 0.70, 3.90, 11.90, 2.05, '管理判断', ['人才盘点的重点不是“盘”而是“动”，需要把盘点结果转成继任、发展、保留三类动作'], C('primary'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📝 人才发展建议')
    add_summary_box(slide, 0.70, 1.35, 3.80, 2.10, '动作一｜补继任', ['优先修复低覆盖关键岗位', '建立岗位级继任地图'], C('warning'))
    add_summary_box(slide, 4.75, 1.35, 3.80, 2.10, '动作二｜育高潜', [f'重点培养 {key_department} 等高潜集中部门', '绑定轮岗、导师和关键项目'], C('accent'))
    add_summary_box(slide, 8.80, 1.35, 3.80, 2.10, '动作三｜控风险', [f'针对 {risky_department} 等高风险部门启动保留计划', '建立预警与替补机制'], C('danger'))
    add_summary_box(slide, 0.70, 3.90, 11.90, 2.05, '下期跟踪指标', ['1）关键岗位继任覆盖率  2）高潜保留率  3）高潜发展动作完成率  4）高风险人才预警关闭率  5）关键岗位空缺影响程度'], C('primary'))
    add_footer(slide)

    add_closing_slide(prs, TONE[style]['closing'])


def main():
    parser = argparse.ArgumentParser(description='人才盘点报告生成器')
    parser.add_argument('--data', required=True)
    parser.add_argument('--output', default='./output')
    parser.add_argument('--style', default='classic_business', choices=sorted(THEMES.keys()))
    parser.add_argument('--brand-config')
    args = parser.parse_args()
    load_brand_config(args.brand_config)
    set_theme(args.style)
    ensure_dir(args.output)
    df = load_data(args.data)
    prs = create_presentation()
    build_report(prs, df, args.output, args.style)
    output_file = os.path.join(args.output, f"talent_review_{args.style}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx")
    prs.save(output_file)
    print(f'📄 页数：{len(prs.slides)}')
    print(f'🎉 汇报生成成功：{output_file}')


if __name__ == '__main__':
    main()
