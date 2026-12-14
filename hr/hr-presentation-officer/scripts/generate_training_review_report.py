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
    'classic_business': {'subtitle': '覆盖率、满意度、学习效果与ROI经营复盘', 'closing': '建议将培训管理从“活动交付”升级为“能力与绩效提升经营”。'},
    'consulting': {'subtitle': '围绕培训覆盖、学习转化与成本效益的经营复盘', 'closing': '下一阶段应把培训效果评估前移到项目设计阶段。'},
    'executive_minimal': {'subtitle': '面向管理层的培训复盘简报', 'closing': '少做无效培训，多做可验证提升。'},
    'brand_custom': {'subtitle': 'AI驱动的品牌化经营分析与管理决策支持', 'closing': '让每一份汇报都成为可复用、可交付、可决策的品牌化成果。'},
}


def build_report(prs, df, output_dir, style):
    required = ['course', 'participants', 'coverage_rate', 'satisfaction', 'pass_rate', 'pre_score', 'post_score', 'cost', 'roi']
    for col in required:
        if col not in df.columns:
            raise ValueError(f'缺少字段: {col}')
    for col in ['participants']:
        df[col] = df[col].apply(safe_int)
    for col in ['coverage_rate', 'satisfaction', 'pass_rate', 'pre_score', 'post_score', 'cost', 'roi']:
        df[col] = df[col].apply(safe_float)

    total_participants = int(df['participants'].sum())
    avg_coverage = df['coverage_rate'].mean() if len(df) else 0
    avg_satisfaction = df['satisfaction'].mean() if len(df) else 0
    avg_pass = df['pass_rate'].mean() if len(df) else 0
    total_cost = float(df['cost'].sum())
    avg_roi = df['roi'].mean() if len(df) else 0
    df['score_improvement'] = df['post_score'] - df['pre_score']
    df['cost_per_participant'] = df.apply(lambda r: (r['cost'] / r['participants']) if r['participants'] else 0, axis=1)

    best_course = df.sort_values('roi', ascending=False).iloc[0]['course']
    risky_course = df.sort_values('satisfaction').iloc[0]['course']
    costly_course = df.sort_values('cost_per_participant', ascending=False).iloc[0]['course']

    chart_dir = os.path.join(output_dir, '_charts')
    ensure_dir(chart_dir)
    tag = THEMES[style]['label']
    coverage_chart = create_bar_chart(df.sort_values('coverage_rate', ascending=False), 'course', 'coverage_rate', '课程覆盖率', chart_dir, f'training_coverage_{tag}.png', color='#007AC2')
    satisfaction_chart = create_bar_chart(df.sort_values('satisfaction', ascending=False), 'course', 'satisfaction', '课程满意度', chart_dir, f'training_satisfaction_{tag}.png', color='#2ECC71')
    improve_chart = create_grouped_bar_chart(df.sort_values('score_improvement', ascending=False), 'course', ['pre_score', 'post_score'], ['培训前', '培训后'], '培训前后得分对比', chart_dir, f'training_scores_{tag}.png', colors=['#95A5A6', '#6C5CE7'])
    roi_chart = create_bar_chart(df.sort_values('roi', ascending=False), 'course', 'roi', '课程ROI', chart_dir, f'training_roi_{tag}.png', color='#16A085')
    cost_chart = create_bar_chart(df.sort_values('cost_per_participant', ascending=False), 'course', 'cost_per_participant', '课程单人成本', chart_dir, f'training_cost_{tag}.png', color='#E67E22')
    pie_chart = create_pie_chart(df.sort_values('cost', ascending=False), 'course', 'cost', '培训投入占比', chart_dir, f'training_cost_share_{tag}.png')

    detail = df[['course', 'participants', 'coverage_rate', 'satisfaction', 'score_improvement', 'roi']].copy().sort_values('roi', ascending=False)
    detail['coverage_rate'] = detail['coverage_rate'].map(fmt_pct)
    detail['satisfaction'] = detail['satisfaction'].map(lambda x: round(x, 1))
    detail['score_improvement'] = detail['score_improvement'].map(lambda x: round(x, 1))
    detail['roi'] = detail['roi'].map(lambda x: round(x, 1))
    detail.columns = ['课程', '参训人数', '覆盖率', '满意度', '能力提升', 'ROI']

    add_cover_slide(prs, '培训效果复盘', TONE[style]['subtitle'])

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📌 管理层摘要')
    add_kpi_box(slide, 0.55, 1.15, 2.35, 1.05, '参训人次', fmt_num(total_participants), '累计', C('accent'))
    add_kpi_box(slide, 3.00, 1.15, 2.35, 1.05, '平均覆盖率', fmt_pct(avg_coverage), '课程均值', C('secondary'))
    add_kpi_box(slide, 5.45, 1.15, 2.35, 1.05, '满意度', f'{avg_satisfaction:.1f}', '课程均值', C('warning'))
    add_kpi_box(slide, 7.90, 1.15, 2.35, 1.05, '最佳课程', best_course, 'ROI领先', C('accent'))
    add_kpi_box(slide, 10.35, 1.15, 2.35, 1.05, '治理重点', risky_course, '体验偏弱', C('danger'))
    add_summary_box(slide, 0.7, 2.6, 5.85, 2.35, '核心结论', [f'平均覆盖率 {fmt_pct(avg_coverage)}，平均认证通过率 {fmt_pct(avg_pass)}', f'最佳 ROI 课程为 {best_course}', f'满意度最低课程为 {risky_course}'], C('secondary'))
    add_summary_box(slide, 6.75, 2.6, 5.85, 2.35, '管理建议', ['优先复制高 ROI 课程设计逻辑', f'针对 {risky_course} 优化内容与讲师设计', '培训项目必须同步看覆盖、效果与投入'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '🎯 培训整体完成情况')
    cards = [('参训人次', fmt_num(total_participants), '累计'), ('总投入', f'¥{fmt_num(round(total_cost))}', '累计'), ('覆盖率', fmt_pct(avg_coverage), '平均'), ('满意度', f'{avg_satisfaction:.1f}', '平均'), ('通过率', fmt_pct(avg_pass), '平均'), ('平均ROI', f'{avg_roi:.1f}', '平均')]
    x = 0.45
    for title, value, subtitle in cards:
        add_metric_card(slide, x, 1.15, 2.05, 1.10, title, value, subtitle)
        x += 2.13
    add_chart_image(slide, coverage_chart, 0.6, 2.65, 6.1, 3.45)
    add_chart_image(slide, pie_chart, 7.15, 2.65, 5.0, 3.45)
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '😊 满意度与反应层分析')
    add_chart_image(slide, satisfaction_chart, 0.55, 1.25, 6.1, 4.45)
    sat_df = df[['course', 'satisfaction', 'coverage_rate', 'participants']].copy().sort_values('satisfaction', ascending=False)
    sat_df['satisfaction'] = sat_df['satisfaction'].map(lambda x: round(x, 1))
    sat_df['coverage_rate'] = sat_df['coverage_rate'].map(fmt_pct)
    sat_df.columns = ['课程', '满意度', '覆盖率', '参训人数']
    add_table(slide, '满意度明细', sat_df.head(6), 6.95, 1.55, 5.55, 3.85, highlight_col='满意度')
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📚 学习层与能力提升')
    add_chart_image(slide, improve_chart, 0.55, 1.25, 6.1, 4.45)
    learn_df = df[['course', 'pre_score', 'post_score', 'score_improvement', 'pass_rate']].copy().sort_values('score_improvement', ascending=False)
    learn_df['score_improvement'] = learn_df['score_improvement'].map(lambda x: round(x, 1))
    learn_df['pass_rate'] = learn_df['pass_rate'].map(fmt_pct)
    learn_df.columns = ['课程', '培训前', '培训后', '能力提升', '通过率']
    add_table(slide, '学习效果明细', learn_df.head(6), 6.95, 1.55, 5.55, 3.85, highlight_col='能力提升')
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '💸 成本效益分析')
    add_chart_image(slide, roi_chart, 0.55, 1.25, 6.1, 4.45)
    add_chart_image(slide, cost_chart, 6.95, 1.25, 5.65, 4.45)
    add_summary_box(slide, 0.75, 5.95, 5.65, 0.82, '效益判断', [f'最佳 ROI 课程：{best_course}', f'单人成本最高课程：{costly_course}'], C('secondary'))
    add_summary_box(slide, 6.75, 5.95, 5.45, 0.82, '治理动作', ['高成本课程需有明确业务收益解释', '低 ROI 课程需压降或重构'], C('warning'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📋 重点课程分析')
    add_table(slide, '课程效果明细', detail.head(8), 0.70, 1.45, 12.0, 4.25, highlight_col='ROI')
    add_summary_box(slide, 0.85, 5.95, 11.40, 0.82, '页面结论', ['建议优先复制高 ROI、高满意度、高提升课程的设计模式，并压缩低效课程投入'], C('accent'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '⚠️ 问题与改进建议')
    add_summary_box(slide, 0.7, 1.35, 3.9, 2.0, '问题1：体验偏弱', [f'{risky_course} 满意度偏低', '需优化内容、节奏和讲师表现'], C('danger'))
    add_summary_box(slide, 4.75, 1.35, 3.9, 2.0, '问题2：投入偏高', [f'{costly_course} 单人成本偏高', '需评估规模化与交付模式'], C('warning'))
    add_summary_box(slide, 8.8, 1.35, 3.8, 2.0, '机会：复制最佳', [f'{best_course} ROI 领先', '可作为标杆课程复制'], C('secondary'))
    add_summary_box(slide, 0.8, 3.9, 11.6, 1.72, '管理层关注点', ['培训项目是否真正改变了行为或结果？', '是否已经把课程设计与业务目标绑定？', '是否能从 ROI 角度做课程取舍？'], C('primary'))
    add_footer(slide)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, '📝 下期培训计划')
    add_summary_box(slide, 0.70, 1.35, 3.80, 2.10, '动作一｜保留高价值课程', [f'优先复制 {best_course} 的课程设计', '沉淀可复用模板'], C('accent'))
    add_summary_box(slide, 4.75, 1.35, 3.80, 2.10, '动作二｜治理低效课程', [f'优化 {risky_course} 与 {costly_course}', '必要时停开或重构'], C('danger'))
    add_summary_box(slide, 8.80, 1.35, 3.80, 2.10, '动作三｜强化评估', ['将培训前测、后测、应用追踪标准化', '形成四层评估台账'], C('warning'))
    add_summary_box(slide, 0.70, 3.90, 11.90, 2.05, '下期跟踪指标', ['1）覆盖率  2）满意度  3）通过率  4）能力提升分值  5）课程ROI  6）单人成本'], C('primary'))
    add_footer(slide)

    add_closing_slide(prs, TONE[style]['closing'])


def main():
    parser = argparse.ArgumentParser(description='培训效果复盘生成器')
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
    output_file = os.path.join(args.output, f"training_review_{args.style}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx")
    prs.save(output_file)
    print(f'📄 页数：{len(prs.slides)}')
    print(f'🎉 汇报生成成功：{output_file}')


if __name__ == '__main__':
    main()
