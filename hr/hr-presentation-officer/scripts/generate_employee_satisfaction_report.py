#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, argparse
from datetime import datetime
from hr_report_common import (
    THEMES, set_theme, C, ensure_dir, load_data, safe_float, safe_int, fmt_num, fmt_pct,
    create_presentation, add_header, add_footer, add_metric_card, add_kpi_box, add_summary_box,
    add_table, create_bar_chart, create_grouped_bar_chart, create_pie_chart, add_chart_image,
    add_cover_slide, add_closing_slide, load_brand_config
)
TONE={'classic_business':{'subtitle':'满意度得分、部门差异与关键问题经营复盘','closing':'建议把满意度调研从一次性调查升级为持续改进机制。'},'consulting':{'subtitle':'围绕满意度结果、关键问题与改进动作的经营复盘','closing':'下一阶段应围绕高影响问题形成责任制闭环。'},'executive_minimal':{'subtitle':'面向管理层的员工满意度简报','closing':'聚焦关键问题、明确责任、持续跟踪。'},'brand_custom':{'subtitle':'AI驱动的品牌化经营分析与管理决策支持','closing':'让每一份汇报都成为可复用、可交付、可决策的品牌化成果。'}}
def build_report(prs, df, output_dir, style):
    required=['department','participants','satisfaction_score','engagement_score','manager_score','work_env_score','compensation_score','issue_count']
    for c in required:
        if c not in df.columns: raise ValueError(f'缺少字段: {c}')
    for c in ['participants','issue_count']: df[c]=df[c].apply(safe_int)
    for c in ['satisfaction_score','engagement_score','manager_score','work_env_score','compensation_score']: df[c]=df[c].apply(safe_float)
    total_participants=int(df['participants'].sum())
    avg_sat=df['satisfaction_score'].mean(); avg_eng=df['engagement_score'].mean(); avg_mgr=df['manager_score'].mean(); avg_comp=df['compensation_score'].mean()
    df['risk_score']=100-df['satisfaction_score']+df['issue_count']*3
    best=df.sort_values('satisfaction_score',ascending=False).iloc[0]['department']
    risk=df.sort_values('risk_score',ascending=False).iloc[0]['department']
    issue=df.sort_values('issue_count',ascending=False).iloc[0]['department']
    chart_dir=os.path.join(output_dir,'_charts'); ensure_dir(chart_dir); tag=THEMES[style]['label']
    sat_chart=create_bar_chart(df.sort_values('satisfaction_score',ascending=False),'department','satisfaction_score','部门满意度得分',chart_dir,f'sat_score_{tag}.png',color='#007AC2')
    dim_chart=create_grouped_bar_chart(df.sort_values('satisfaction_score',ascending=False),'department',['engagement_score','manager_score','work_env_score','compensation_score'],['敬业度','管理','环境','薪酬'], '满意度维度对比', chart_dir, f'sat_dims_{tag}.png', colors=['#2ECC71','#3498DB','#9B59B6','#F39C12'])
    issue_chart=create_bar_chart(df.sort_values('issue_count',ascending=False),'department','issue_count','部门问题反馈数量',chart_dir,f'sat_issue_{tag}.png',color='#E74C3C')
    pie=create_pie_chart(df.sort_values('participants',ascending=False),'department','participants','调研样本分布',chart_dir,f'sat_pie_{tag}.png')
    detail=df[['department','participants','satisfaction_score','engagement_score','issue_count']].copy().sort_values('satisfaction_score',ascending=False)
    detail['satisfaction_score']=detail['satisfaction_score'].map(lambda x: round(x,1)); detail['engagement_score']=detail['engagement_score'].map(lambda x: round(x,1)); detail.columns=['部门','样本数','满意度','敬业度','问题数']
    add_cover_slide(prs,'员工满意度分析',TONE[style]['subtitle'])
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📌 管理层摘要')
    add_kpi_box(slide,0.55,1.15,2.35,1.05,'参与人数',fmt_num(total_participants),'样本量',C('accent'))
    add_kpi_box(slide,3.00,1.15,2.35,1.05,'平均满意度',f'{avg_sat:.1f}','均值',C('secondary'))
    add_kpi_box(slide,5.45,1.15,2.35,1.05,'敬业度',f'{avg_eng:.1f}','均值',C('warning'))
    add_kpi_box(slide,7.90,1.15,2.35,1.05,'最佳部门',best,'经验可复制',C('accent'))
    add_kpi_box(slide,10.35,1.15,2.35,1.05,'风险部门',risk,'优先治理',C('danger'))
    add_summary_box(slide,0.7,2.6,5.85,2.35,'核心结论',[f'整体满意度均值 {avg_sat:.1f}，敬业度 {avg_eng:.1f}',f'满意度最佳部门为 {best}',f'问题反馈最集中部门为 {issue}'],C('secondary'))
    add_summary_box(slide,6.75,2.6,5.85,2.35,'管理建议',['围绕高频问题建立部门级改进责任制',f'优先治理 {risk} 的体验短板','对高满意度部门提炼可复用做法'],C('accent')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'😊 满意度总览')
    cards=[('满意度',f'{avg_sat:.1f}','平均'),('敬业度',f'{avg_eng:.1f}','平均'),('管理评分',f'{avg_mgr:.1f}','平均'),('薪酬评分',f'{avg_comp:.1f}','平均'),('参与人数',fmt_num(total_participants),'样本'),('问题数',fmt_num(int(df['issue_count'].sum())),'累计')]
    x=0.45
    for t,v,s in cards: add_metric_card(slide,x,1.15,2.05,1.10,t,v,s); x+=2.13
    add_chart_image(slide,sat_chart,0.6,2.65,6.1,3.45); add_chart_image(slide,pie,7.15,2.65,5.0,3.45); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📊 维度分析'); add_chart_image(slide,dim_chart,0.55,1.25,6.25,4.5); add_table(slide,'部门满意度明细',detail.head(6),6.95,1.55,5.55,3.85,highlight_col='满意度'); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'⚠️ 问题反馈分析'); add_chart_image(slide,issue_chart,0.55,1.25,6.1,4.45)
    risk_df=df[['department','issue_count','satisfaction_score','compensation_score']].copy().sort_values('issue_count',ascending=False); risk_df['satisfaction_score']=risk_df['satisfaction_score'].map(lambda x: round(x,1)); risk_df['compensation_score']=risk_df['compensation_score'].map(lambda x: round(x,1)); risk_df.columns=['部门','问题数','满意度','薪酬评分']
    add_table(slide,'问题聚焦部门',risk_df.head(6),6.95,1.55,5.55,3.85,highlight_col='问题数'); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'🔍 高风险部门诊断')
    add_summary_box(slide,0.70,1.35,3.80,2.10,'风险部门', [f'高风险部门：{risk}', '建议结合访谈和焦点小组做进一步拆解'], C('danger'))
    add_summary_box(slide,4.75,1.35,3.80,2.10,'高频主题',['管理体验、工作压力、薪酬感知通常是重点议题','需按部门拆解责任'],C('warning'))
    add_summary_box(slide,8.80,1.35,3.80,2.10,'亮点部门',[f'高满意度部门：{best}','建议复用其管理做法与团队机制'],C('accent'))
    add_summary_box(slide,0.70,3.90,11.90,2.05,'管理判断',['满意度不是单一分数，而是组织健康度和管理质量的综合结果'],C('primary')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'💡 亮点与短板总结')
    add_summary_box(slide,0.70,1.35,3.80,2.10,'亮点',[f'高满意度部门：{best}','建议提炼其管理与协作做法'],C('accent'))
    add_summary_box(slide,4.75,1.35,3.80,2.10,'短板',[f'高问题部门：{issue}','需要拆解高频议题和责任归属'],C('danger'))
    add_summary_box(slide,8.80,1.35,3.80,2.10,'机会',['可把满意度与离职、绩效、敬业度联动观察','提升治理针对性'],C('warning'))
    add_summary_box(slide,0.70,3.90,11.90,2.05,'管理判断',['满意度数据要转成动作清单，才能真正影响组织健康度'],C('primary')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'🛠️ 改进措施建议')
    add_summary_box(slide,0.70,1.35,3.80,2.10,'动作一｜管控高风险',['对高风险部门建立月度改进清单','明确负责人和完成时点'],C('danger'))
    add_summary_box(slide,4.75,1.35,3.80,2.10,'动作二｜复用亮点',['复制高满意度团队的管理节奏','建立管理经验沉淀机制'],C('accent'))
    add_summary_box(slide,8.80,1.35,3.80,2.10,'动作三｜持续追踪',['季度复测关键指标','结合离职率与敬业度做联动分析'],C('warning'))
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📌 下期治理重点')
    add_summary_box(slide,0.70,1.35,3.80,2.10,'重点一｜风险部门', [f'优先跟进 {risk} 等高风险部门', '按月复盘改进动作完成情况'], C('danger'))
    add_summary_box(slide,4.75,1.35,3.80,2.10,'重点二｜高频议题', ['围绕管理、工作压力、薪酬感知三类议题建立专项方案', '提升改进针对性'], C('warning'))
    add_summary_box(slide,8.80,1.35,3.80,2.10,'重点三｜复盘机制', ['季度复测，半年专题复盘', '形成组织健康度台账'], C('accent'))
    add_summary_box(slide,0.70,3.90,11.90,2.05,'管理判断',['满意度治理的目标不是把分数做高，而是让员工真实体验持续改善'],C('primary')); add_footer(slide)
    add_closing_slide(prs,TONE[style]['closing'])

def main():
    p=argparse.ArgumentParser(description='员工满意度分析生成器'); p.add_argument('--data',required=True); p.add_argument('--output',default='./output'); p.add_argument('--style',default='classic_business',choices=sorted(THEMES.keys())); p.add_argument('--brand-config'); a=p.parse_args(); load_brand_config(a.brand_config); set_theme(a.style); ensure_dir(a.output); df=load_data(a.data); prs=create_presentation(); build_report(prs,df,a.output,a.style); out=os.path.join(a.output,f"employee_satisfaction_{a.style}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx"); prs.save(out); print(f'📄 页数：{len(prs.slides)}'); print(f'🎉 汇报生成成功：{out}')
if __name__=='__main__': main()
