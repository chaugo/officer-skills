#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import argparse
from datetime import datetime

import pandas as pd

from hr_report_common import (
    THEMES, set_theme, C, ensure_dir, load_data, safe_float, safe_int, fmt_num, fmt_pct,
    create_presentation, add_header, add_footer, add_metric_card, add_kpi_box, add_summary_box,
    add_table, create_bar_chart, create_grouped_bar_chart, create_pie_chart, add_chart_image,
    add_cover_slide, add_closing_slide, load_brand_config
)

TONE = {
    'classic_business': {'subtitle': '校招目标、院校效果与人才质量经营复盘', 'closing': '建议将校招从活动项目升级为校园人才供应链经营。'},
    'consulting': {'subtitle': '围绕院校渠道、转化效率与校招生质量的经营复盘', 'closing': '下一阶段应把校招前置为全年雇主品牌与人才供给策略。'},
    'executive_minimal': {'subtitle': '面向管理层的校招专项简报', 'closing': '少做无效宣讲，多做高质量院校经营。'},
    'brand_custom': {'subtitle': 'AI驱动的品牌化经营分析与管理决策支持', 'closing': '让每一份汇报都成为可复用、可交付、可决策的品牌化成果。'},
}


def build_report(prs, df, output_dir, style):
    required = ['school', 'resumes', 'written_test_pass', 'interviews', 'offers', 'signups', 'cost', 'masters_ratio', 'match_score']
    for col in required:
        if col not in df.columns:
            raise ValueError(f'缺少字段: {col}')
    if 'male_ratio' not in df.columns:
        df['male_ratio'] = 50
    for col in ['resumes', 'written_test_pass', 'interviews', 'offers', 'signups']:
        df[col] = df[col].apply(safe_int)
    for col in ['cost', 'masters_ratio', 'match_score', 'male_ratio']:
        df[col] = df[col].apply(safe_float)

    total_resumes = int(df['resumes'].sum())
    total_signups = int(df['signups'].sum())
    total_offers = int(df['offers'].sum())
    total_cost = float(df['cost'].sum())
    offer_rate = total_offers / total_resumes * 100 if total_resumes else 0
    signup_rate = total_signups / total_offers * 100 if total_offers else 0
    cost_per_signup = total_cost / total_signups if total_signups else 0
    avg_match = df['match_score'].mean() if len(df) else 0

    df['written_rate'] = df.apply(lambda r: (r['written_test_pass'] / r['resumes'] * 100) if r['resumes'] else 0, axis=1)
    df['interview_rate'] = df.apply(lambda r: (r['interviews'] / r['written_test_pass'] * 100) if r['written_test_pass'] else 0, axis=1)
    df['offer_rate'] = df.apply(lambda r: (r['offers'] / r['interviews'] * 100) if r['interviews'] else 0, axis=1)
    df['signup_rate'] = df.apply(lambda r: (r['signups'] / r['offers'] * 100) if r['offers'] else 0, axis=1)
    df['cost_per_signup'] = df.apply(lambda r: (r['cost'] / r['signups']) if r['signups'] else 0, axis=1)

    top_school = df.sort_values('signups', ascending=False).iloc[0]['school']
    best_signup_school = df.sort_values('signup_rate', ascending=False).iloc[0]['school']
    costly_school = df.sort_values('cost_per_signup', ascending=False).iloc[0]['school']

    chart_dir = os.path.join(output_dir, '_charts')
    ensure_dir(chart_dir)
    tag = THEMES[style]['label']
    school_signup_chart = create_bar_chart(df.sort_values('signups', ascending=False), 'school', 'signups', '各院校签约人数', chart_dir, f'campus_signups_{tag}.png', color='#2ECC71')
    school_cost_chart = create_bar_chart(df.sort_values('cost_per_signup', ascending=False), 'school', 'cost_per_signup', '各院校单人签约成本', chart_dir, f'campus_cost_{tag}.png', color='#F39C12')
    funnel_chart = create_grouped_bar_chart(df.sort_values('resumes', ascending=False), 'school', ['resumes', 'offers', 'signups'], ['投递', 'Offer', '签约'], '院校漏斗量级对比', chart_dir, f'campus_funnel_{tag}.png', colors=['#007AC2', '#4A6FA5', '#2ECC71'])
    rate_chart = create_grouped_bar_chart(df.sort_values('signup_rate', ascending=False), 'school', ['written_rate', 'offer_rate', 'signup_rate'], ['笔试通过率', 'Offer转化率', '签约率'], '院校转化率对比', chart_dir, f'campus_rates_{tag}.png')
    quality_chart = create_grouped_bar_chart(df.sort_values('match_score', ascending=False), 'school', ['match_score', 'masters_ratio'], ['专业匹配度', '硕士占比'], '人才质量对比', chart_dir, f'campus_quality_{tag}.png', colors=['#6C5CE7', '#16A085'])
    cost_pie = create_pie_chart(df.sort_values('cost', ascending=False), 'school', 'cost', '院校投入占比', chart_dir, f'campus_cost_share_{tag}.png')

    detail = df[['school', 'resumes', 'offers', 'signups', 'signup_rate', 'cost_per_signup']].copy().sort_values('signups', ascending=False)
    detail['signup_rate'] = detail['signup_rate'].map(fmt_pct)
    detail['cost_per_signup'] = detail['cost_per_signup'].map(lambda x: f'¥{fmt_num(round(x))}')
    detail.columns = ['院校', '投递', 'Offer', '签约', '签约率', '单人成本']

    add_cover_slide(prs, '校招专项总结', TONE[style]['subtitle'])

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📌 管理层摘要')
    add_kpi_box(slide, 0.55, 1.15, 2.35, 1.05, '签约人数', fmt_num(total_signups), '总签约', C('accent'))
    add_kpi_box(slide, 3.00, 1.15, 2.35, 1.05, 'Offer转化', fmt_pct(offer_rate), '投递→Offer', C('secondary'))
    add_kpi_box(slide, 5.45, 1.15, 2.35, 1.05, '签约率', fmt_pct(signup_rate), 'Offer→签约', C('warning'))
    add_kpi_box(slide, 7.90, 1.15, 2.35, 1.05, '最佳院校', best_signup_school, '建议加码', C('accent'))
    add_kpi_box(slide, 10.35, 1.15, 2.35, 1.05, '治理重点', costly_school, '成本偏高', C('danger'))
    add_summary_box(slide, 0.7, 2.6, 5.85, 2.35, '核心结论', [f'本期共收到简历 {fmt_num(total_resumes)} 份，签约 {fmt_num(total_signups)} 人', f'签约表现最佳院校为 {best_signup_school}', f'整体人才匹配度均值 {avg_match:.1f} 分'], C('secondary'))
    add_summary_box(slide, 6.75, 2.6, 5.85, 2.35, '管理建议', ['对高签约院校加大校企合作深度', f'优先治理 {costly_school} 的投入产出效率', '把院校经营从活动式转为长期关系建设'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🎯 目标完成总览')
    cards = [('投递总量', fmt_num(total_resumes), '累计'), ('Offer数', fmt_num(total_offers), '累计'), ('签约人数', fmt_num(total_signups), '累计'), ('总成本', f'¥{fmt_num(round(total_cost))}', '累计'), ('单人成本', f'¥{fmt_num(round(cost_per_signup))}', '平均'), ('匹配度', f'{avg_match:.1f}', '平均分')]
    x = 0.45
    for title, value, subtitle in cards:
        add_metric_card(slide, x, 1.15, 2.05, 1.10, title, value, subtitle)
        x += 2.13
    add_chart_image(slide, school_signup_chart, 0.6, 2.65, 6.1, 3.45)
    add_chart_image(slide, cost_pie, 7.15, 2.65, 5.0, 3.45)
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🧭 校招漏斗分析')
    add_chart_image(slide, funnel_chart, 0.55, 1.25, 6.1, 4.5)
    add_chart_image(slide, rate_chart, 6.95, 1.25, 5.65, 4.5)
    add_summary_box(slide, 0.75, 5.95, 5.65, 0.82, '漏斗判断', [f'投递→Offer 转化 {fmt_pct(offer_rate)}', f'Offer→签约 转化 {fmt_pct(signup_rate)}', f'签约效果最佳院校：{best_signup_school}'], C('secondary'))
    add_summary_box(slide, 6.75, 5.95, 5.45, 0.82, '优化方向', ['重点提升笔试后到面试、Offer后到签约两段关键转化', '对高流量低签约院校做专项诊断'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🏫 院校效果对比')
    add_chart_image(slide, school_signup_chart, 0.55, 1.25, 6.1, 4.45)
    add_table(slide, '院校效果明细', detail.head(6), 6.95, 1.55, 5.55, 3.85, highlight_col='签约率')
    add_summary_box(slide, 0.75, 5.95, 5.65, 0.82, '亮点院校', [f'签约产出最高院校：{top_school}', f'签约转化最佳院校：{best_signup_school}'], C('accent'))
    add_summary_box(slide, 6.75, 5.95, 5.45, 0.82, '动作', ['把头部院校纳入重点合作清单', '院校分层管理：核心校 / 重点校 / 试投校'], C('warning'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🧪 人才质量评估')
    add_chart_image(slide, quality_chart, 0.55, 1.25, 6.1, 4.5)
    quality_df = df[['school', 'masters_ratio', 'male_ratio', 'match_score']].copy().sort_values('match_score', ascending=False)
    quality_df['masters_ratio'] = quality_df['masters_ratio'].map(fmt_pct)
    quality_df['male_ratio'] = quality_df['male_ratio'].map(fmt_pct)
    quality_df['match_score'] = quality_df['match_score'].map(lambda x: round(x, 1))
    quality_df.columns = ['院校', '硕士占比', '男生占比', '专业匹配度']
    add_table(slide, '人才质量明细', quality_df.head(6), 6.95, 1.55, 5.55, 3.85, highlight_col='专业匹配度')
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '💸 成本效率分析')
    add_chart_image(slide, school_cost_chart, 0.55, 1.25, 6.1, 4.5)
    add_chart_image(slide, cost_pie, 6.95, 1.25, 5.2, 4.5)
    add_summary_box(slide, 0.75, 5.95, 5.65, 0.82, '成本观察', [f'单人签约成本最高院校：{costly_school}', f'整体平均单人签约成本 ¥{fmt_num(round(cost_per_signup))}'], C('danger'))
    add_summary_box(slide, 6.75, 5.95, 5.45, 0.82, '治理动作', ['对高成本院校优化雇主品牌活动和流程设计', '压缩无效曝光，增加定向触达'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '⚠️ 关键问题与复盘')
    add_summary_box(slide, 0.7, 1.35, 3.9, 2.0, '问题1：签约转化分化', [f'{best_signup_school} 与其他院校签约率差异明显', '说明院校结构需要进一步优化'], C('warning'))
    add_summary_box(slide, 4.75, 1.35, 3.9, 2.0, '问题2：成本承压', [f'{costly_school} 单人成本偏高', '需要重新评估投放与活动形式'], C('danger'))
    add_summary_box(slide, 8.8, 1.35, 3.8, 2.0, '问题3：质量波动', ['高签约未必代表高匹配度', '需把质量指标纳入校招复盘核心'], C('secondary'))
    add_summary_box(slide, 0.8, 3.9, 11.6, 1.72, '管理层关注点', ['是否已沉淀可持续复用的头部院校合作机制？', '是否区分了规模扩张目标与高质量签约目标？', '是否建立了按岗位和专业的院校经营策略？'], C('primary'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🗓️ 下年校招规划')
    add_summary_box(slide, 0.8, 1.35, 3.8, 2.0, '动作A：院校分层', ['聚焦头部院校深耕合作', '缩减低产出院校投入'], C('accent'))
    add_summary_box(slide, 4.8, 1.35, 3.8, 2.0, '动作B：过程治理', ['强化 Offer 后签约管理', '提高关键节点转化'], C('secondary'))
    add_summary_box(slide, 8.8, 1.35, 3.8, 2.0, '动作C：质量提升', ['按岗位重构画像与评估标准', '把匹配度纳入项目KPI'], C('warning'))
    add_summary_box(slide, 0.8, 3.95, 11.6, 1.7, '下期目标建议', [f'继续加码 {best_signup_school} 等高质量院校', '形成院校经营台账与年度复盘机制', TONE[style]['closing']], C('accent'))
    add_footer(slide)

    add_closing_slide(prs, TONE[style]['closing'])


def main():
    parser = argparse.ArgumentParser(description='校招专项总结生成器')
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
    output_file = os.path.join(args.output, f"campus_recruitment_{args.style}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx")
    prs.save(output_file)
    print(f'📄 页数：{len(prs.slides)}')
    print(f'🎉 汇报生成成功：{output_file}')


if __name__ == '__main__':
    main()
