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
    'classic_business': {'subtitle': '绩效结果分布、目标达成与改进人群经营复盘', 'closing': '建议将绩效复盘与人才发展、干部管理同步联动。'},
    'consulting': {'subtitle': '围绕绩效分布、目标完成与高潜/待改进群体的经营复盘', 'closing': '下一阶段应实现绩效评价、发展与激励三位一体。'},
    'executive_minimal': {'subtitle': '面向管理层的绩效复盘简报', 'closing': '绩效管理要更聚焦结果，也要更驱动改进。'},
    'brand_custom': {'subtitle': 'AI驱动的品牌化经营分析与管理决策支持', 'closing': '让每一份汇报都成为可复用、可交付、可决策的品牌化成果。'},
}


def build_report(prs, df, output_dir, style):
    required = ['department', 'employee_count', 'excellent', 'good', 'qualified', 'improve_needed', 'target_achievement', 'high_potential']
    for col in required:
        if col not in df.columns:
            raise ValueError(f'缺少字段: {col}')
    for col in ['employee_count', 'excellent', 'good', 'qualified', 'improve_needed', 'high_potential']:
        df[col] = df[col].apply(safe_int)
    df['target_achievement'] = df['target_achievement'].apply(safe_float)

    total_emp = int(df['employee_count'].sum())
    total_excellent = int(df['excellent'].sum())
    total_good = int(df['good'].sum())
    total_qualified = int(df['qualified'].sum())
    total_improve = int(df['improve_needed'].sum())
    total_high_potential = int(df['high_potential'].sum())
    avg_achievement = df['target_achievement'].mean() if len(df) else 0

    df['excellent_ratio'] = df.apply(lambda r: (r['excellent'] / r['employee_count'] * 100) if r['employee_count'] else 0, axis=1)
    df['improve_ratio'] = df.apply(lambda r: (r['improve_needed'] / r['employee_count'] * 100) if r['employee_count'] else 0, axis=1)
    df['high_potential_ratio'] = df.apply(lambda r: (r['high_potential'] / r['employee_count'] * 100) if r['employee_count'] else 0, axis=1)

    best_dept = df.sort_values('target_achievement', ascending=False).iloc[0]['department']
    risky_dept = df.sort_values('improve_ratio', ascending=False).iloc[0]['department']
    hipo_dept = df.sort_values('high_potential', ascending=False).iloc[0]['department']

    chart_dir = os.path.join(output_dir, '_charts')
    ensure_dir(chart_dir)
    tag = THEMES[style]['label']
    achievement_chart = create_bar_chart(df.sort_values('target_achievement', ascending=False), 'department', 'target_achievement', '部门目标达成率', chart_dir, f'perf_achievement_{tag}.png', color='#007AC2')
    dist_chart = create_grouped_bar_chart(df.sort_values('employee_count', ascending=False), 'department', ['excellent', 'good', 'qualified', 'improve_needed'], ['优秀', '良好', '合格', '待改进'], '绩效等级分布', chart_dir, f'perf_distribution_{tag}.png', colors=['#2ECC71', '#3498DB', '#95A5A6', '#E74C3C'])
    improve_chart = create_bar_chart(df.sort_values('improve_ratio', ascending=False), 'department', 'improve_ratio', '待改进占比', chart_dir, f'perf_improve_{tag}.png', color='#E74C3C')
    hipo_chart = create_bar_chart(df.sort_values('high_potential', ascending=False), 'department', 'high_potential', '高潜人才分布', chart_dir, f'perf_hipo_{tag}.png', color='#6C5CE7')
    pie_data = df[['excellent', 'good', 'qualified', 'improve_needed']].sum().reset_index()
    pie_data.columns = ['grade', 'count']
    pie_chart = create_pie_chart(pie_data, 'grade', 'count', '整体绩效分布', chart_dir, f'perf_pie_{tag}.png')

    detail = df[['department', 'employee_count', 'target_achievement', 'excellent_ratio', 'improve_ratio']].copy().sort_values('target_achievement', ascending=False)
    detail['target_achievement'] = detail['target_achievement'].map(fmt_pct)
    detail['excellent_ratio'] = detail['excellent_ratio'].map(fmt_pct)
    detail['improve_ratio'] = detail['improve_ratio'].map(fmt_pct)
    detail.columns = ['部门', '人数', '目标达成率', '优秀占比', '待改进占比']

    add_cover_slide(prs, '绩效复盘报告', TONE[style]['subtitle'])

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📌 管理层摘要')
    add_kpi_box(slide, 0.55, 1.15, 2.35, 1.05, '评价人数', fmt_num(total_emp), '总覆盖', C('accent'))
    add_kpi_box(slide, 3.00, 1.15, 2.35, 1.05, '目标达成', fmt_pct(avg_achievement), '平均', C('secondary'))
    add_kpi_box(slide, 5.45, 1.15, 2.35, 1.05, '优秀人数', fmt_num(total_excellent), '总计', C('warning'))
    add_kpi_box(slide, 7.90, 1.15, 2.35, 1.05, '最佳部门', best_dept, '达成领先', C('accent'))
    add_kpi_box(slide, 10.35, 1.15, 2.35, 1.05, '关注部门', risky_dept, '待改进高', C('danger'))
    add_summary_box(slide, 0.7, 2.6, 5.85, 2.35, '核心结论', [f'整体平均目标达成率 {fmt_pct(avg_achievement)}', f'优秀人数 {fmt_num(total_excellent)}，待改进人数 {fmt_num(total_improve)}', f'待改进占比最高部门为 {risky_dept}'], C('secondary'))
    add_summary_box(slide, 6.75, 2.6, 5.85, 2.35, '管理建议', ['把绩效复盘与发展改进行动绑定', f'对 {risky_dept} 启动专项辅导与管理审视', f'对 {hipo_dept} 等高潜集中部门强化人才发展'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🎯 绩效周期总览')
    cards = [('总人数', fmt_num(total_emp), '覆盖'), ('优秀', fmt_num(total_excellent), '人数'), ('良好', fmt_num(total_good), '人数'), ('合格', fmt_num(total_qualified), '人数'), ('待改进', fmt_num(total_improve), '人数'), ('高潜', fmt_num(total_high_potential), '人数')]
    x = 0.45
    for title, value, subtitle in cards:
        add_metric_card(slide, x, 1.15, 2.05, 1.10, title, value, subtitle)
        x += 2.13
    add_chart_image(slide, achievement_chart, 0.6, 2.65, 6.1, 3.45)
    add_chart_image(slide, pie_chart, 7.15, 2.65, 5.0, 3.45)
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📊 绩效结果分析')
    add_chart_image(slide, dist_chart, 0.55, 1.25, 6.1, 4.45)
    add_table(slide, '绩效结果明细', detail.head(6), 6.95, 1.55, 5.55, 3.85, highlight_col='目标达成率')
    add_summary_box(slide, 0.75, 5.95, 5.65, 0.82, '结果判断', [f'目标达成最佳部门：{best_dept}', f'待改进压力最高部门：{risky_dept}'], C('secondary'))
    add_summary_box(slide, 6.75, 5.95, 5.45, 0.82, '动作', ['部门绩效结果要与目标设定质量一起复盘', '避免只看分布，不看业务背景'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📉 待改进人群分析')
    add_chart_image(slide, improve_chart, 0.55, 1.25, 6.1, 4.45)
    improve_df = df[['department', 'improve_needed', 'improve_ratio', 'target_achievement']].copy().sort_values('improve_ratio', ascending=False)
    improve_df['improve_ratio'] = improve_df['improve_ratio'].map(fmt_pct)
    improve_df['target_achievement'] = improve_df['target_achievement'].map(fmt_pct)
    improve_df.columns = ['部门', '待改进人数', '待改进占比', '目标达成率']
    add_table(slide, '待改进明细', improve_df.head(6), 6.95, 1.55, 5.55, 3.85, highlight_col='待改进占比')
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🌟 高潜与亮点人群')
    add_chart_image(slide, hipo_chart, 0.55, 1.25, 6.1, 4.45)
    hipo_df = df[['department', 'high_potential', 'high_potential_ratio', 'excellent_ratio']].copy().sort_values('high_potential', ascending=False)
    hipo_df['high_potential_ratio'] = hipo_df['high_potential_ratio'].map(fmt_pct)
    hipo_df['excellent_ratio'] = hipo_df['excellent_ratio'].map(fmt_pct)
    hipo_df.columns = ['部门', '高潜人数', '高潜占比', '优秀占比']
    add_table(slide, '高潜明细', hipo_df.head(6), 6.95, 1.55, 5.55, 3.85, highlight_col='高潜占比')
    add_summary_box(slide, 0.75, 5.95, 11.45, 0.82, '页面结论', [f'高潜集中部门为 {hipo_dept}，建议将绩效优秀且高潜突出的人群纳入下一轮重点发展名单'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '⚠️ 亮点与问题总结')
    add_summary_box(slide, 0.7, 1.35, 3.9, 2.0, '亮点：结果领先', [f'{best_dept} 目标达成表现领先', '可提炼管理做法复制推广'], C('accent'))
    add_summary_box(slide, 4.75, 1.35, 3.9, 2.0, '问题：改进压力', [f'{risky_dept} 待改进占比偏高', '需同时复盘目标设定、管理动作和人员结构'], C('danger'))
    add_summary_box(slide, 8.8, 1.35, 3.8, 2.0, '机会：人才发展', [f'{hipo_dept} 高潜储备较好', '可纳入后续继任与干部培养池'], C('secondary'))
    add_summary_box(slide, 0.8, 3.9, 11.6, 1.72, '管理层关注点', ['绩效结果是否与业务实际高度一致？', '待改进员工是能力问题、管理问题还是目标问题？', '优秀/高潜群体是否得到足够激励与发展机会？'], C('primary'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🔍 绩效管理诊断')
    add_summary_box(slide, 0.70, 1.35, 3.80, 2.10, '诊断一｜目标设置', ['需检视目标是否足够清晰且可衡量', '避免因目标质量影响绩效结果解释'], C('secondary'))
    add_summary_box(slide, 4.75, 1.35, 3.80, 2.10, '诊断二｜校准一致性', ['部门间评价标准需更一致', '避免宽严不一导致分布失真'], C('warning'))
    add_summary_box(slide, 8.80, 1.35, 3.80, 2.10, '诊断三｜发展联动', ['绩效结果应连接发展与激励动作', '避免复盘停留在结果展示'], C('accent'))
    add_summary_box(slide, 0.70, 3.90, 11.90, 2.05, '管理判断', ['绩效管理的价值不只是评价过去，更是驱动组织改进与人才发展'], C('primary'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📝 后续改进计划')
    add_summary_box(slide, 0.70, 1.35, 3.80, 2.10, '动作一｜改善低绩效', [f'对 {risky_dept} 启动专项提升计划', '设置辅导周期与复盘机制'], C('danger'))
    add_summary_box(slide, 4.75, 1.35, 3.80, 2.10, '动作二｜复制亮点', [f'沉淀 {best_dept} 的目标管理与绩效校准经验', '形成部门经理工具包'], C('accent'))
    add_summary_box(slide, 8.80, 1.35, 3.80, 2.10, '动作三｜发展高潜', [f'优先发展 {hipo_dept} 等高潜集中部门人才', '连接发展项目与激励资源'], C('warning'))
    add_summary_box(slide, 0.70, 3.90, 11.90, 2.05, '下期跟踪指标', ['1）待改进占比变化  2）优秀占比稳定性  3）目标达成率提升  4）高潜发展动作完成率  5）绩效校准一致性'], C('primary'))
    add_footer(slide)

    add_closing_slide(prs, TONE[style]['closing'])


def main():
    parser = argparse.ArgumentParser(description='绩效复盘报告生成器')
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
    output_file = os.path.join(args.output, f"performance_review_{args.style}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx")
    prs.save(output_file)
    print(f'📄 页数：{len(prs.slides)}')
    print(f'🎉 汇报生成成功：{output_file}')


if __name__ == '__main__':
    main()
