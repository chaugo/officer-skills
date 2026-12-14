#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, argparse
from datetime import datetime
from hr_report_common import *
TONE={'classic_business':{'subtitle':'转正通过率、试用期流失与评估有效性经营复盘','closing':'建议把试用期管理从结果审批升级为过程经营。'},'consulting':{'subtitle':'围绕转正表现、流失原因与评估标准有效性的经营复盘','closing':'下一阶段应建立试用期风险预警与转正评估闭环。'},'executive_minimal':{'subtitle':'面向管理层的转正分析简报','closing':'关键是提前识别风险，提升试用期转化质量。'},'brand_custom':{'subtitle':'AI驱动的品牌化经营分析与管理决策支持','closing':'让每一份汇报都成为可复用、可交付、可决策的品牌化成果。'}}
def build_report(prs, df, output_dir, style):
    req=['department','due_count','approved_count','extended_count','rejected_count','probation_attrition','avg_probation_days','one_year_retention','evaluation_score']
    for c in req:
        if c not in df.columns: raise ValueError(f'缺少字段: {c}')
    for c in ['department']: pass
    for c in ['due_count','approved_count','extended_count','rejected_count','probation_attrition']: df[c]=df[c].apply(safe_int)
    for c in ['avg_probation_days','one_year_retention','evaluation_score']: df[c]=df[c].apply(safe_float)
    total_due=int(df['due_count'].sum()); total_approved=int(df['approved_count'].sum()); total_extended=int(df['extended_count'].sum()); total_rejected=int(df['rejected_count'].sum()); total_attrition=int(df['probation_attrition'].sum())
    approval_rate=total_approved/total_due*100 if total_due else 0; attrition_rate=total_attrition/total_due*100 if total_due else 0; avg_retention=df['one_year_retention'].mean(); avg_eval=df['evaluation_score'].mean()
    df['approval_rate']=df.apply(lambda r:(r['approved_count']/r['due_count']*100) if r['due_count'] else 0,axis=1); df['risk_score']=df['probation_attrition']*8+(100-df['approval_rate'])*0.3+(100-df['one_year_retention'])*0.4
    best=df.sort_values('approval_rate',ascending=False).iloc[0]['department']; risk=df.sort_values('risk_score',ascending=False).iloc[0]['department']
    chart_dir=os.path.join(output_dir,'_charts'); ensure_dir(chart_dir); tag=THEMES[style]['label']
    rate_chart=create_grouped_bar_chart(df.sort_values('approval_rate',ascending=False),'department',['approval_rate','one_year_retention'],['转正通过率','一年留任率'],'转正与留任对比',chart_dir,f'probation_rate_{tag}.png')
    volume_chart=create_grouped_bar_chart(df.sort_values('due_count',ascending=False),'department',['approved_count','extended_count','rejected_count','probation_attrition'],['转正','延期','淘汰','试用期离职'],'试用期结果分布',chart_dir,f'probation_volume_{tag}.png',colors=['#2ECC71','#F39C12','#E74C3C','#8E44AD'])
    eval_chart=create_bar_chart(df.sort_values('evaluation_score',ascending=False),'department','evaluation_score','评估标准有效性评分',chart_dir,f'probation_eval_{tag}.png',color='#3498DB')
    pie=create_pie_chart(df.sort_values('approved_count',ascending=False),'department','approved_count','转正人数分布',chart_dir,f'probation_pie_{tag}.png')
    detail=df[['department','due_count','approval_rate','probation_attrition','one_year_retention']].copy().sort_values('approval_rate',ascending=False); detail['approval_rate']=detail['approval_rate'].map(fmt_pct); detail['one_year_retention']=detail['one_year_retention'].map(fmt_pct); detail.columns=['部门','到期人数','通过率','试用期离职','一年留任率']
    add_cover_slide(prs,'试用期员工转正分析',TONE[style]['subtitle'])
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📌 管理层摘要')
    add_kpi_box(slide,0.55,1.15,2.35,1.05,'到期人数',fmt_num(total_due),'总计',C('accent')); add_kpi_box(slide,3.00,1.15,2.35,1.05,'转正通过率',fmt_pct(approval_rate),'整体',C('secondary')); add_kpi_box(slide,5.45,1.15,2.35,1.05,'试用期流失率',fmt_pct(attrition_rate),'整体',C('warning')); add_kpi_box(slide,7.90,1.15,2.35,1.05,'最佳部门',best,'可复制',C('accent')); add_kpi_box(slide,10.35,1.15,2.35,1.05,'风险部门',risk,'优先治理',C('danger'))
    add_summary_box(slide,0.7,2.6,5.85,2.35,'核心结论',[f'整体转正通过率 {fmt_pct(approval_rate)}，试用期流失率 {fmt_pct(attrition_rate)}',f'一年留任率均值 {fmt_pct(avg_retention)}',f'高风险部门为 {risk}'],C('secondary')); add_summary_box(slide,6.75,2.6,5.85,2.35,'管理建议',['对高风险部门前置预警与辅导', '把转正结果与一年留任结果联动看','持续校准评估标准有效性'],C('accent')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'👥 试用期整体情况')
    cards=[('转正',fmt_num(total_approved),'人数'),('延期',fmt_num(total_extended),'人数'),('淘汰',fmt_num(total_rejected),'人数'),('试用期离职',fmt_num(total_attrition),'人数'),('留任率',fmt_pct(avg_retention),'均值'),('评估有效性',f'{avg_eval:.1f}','均值')]
    x=0.45
    for t,v,s in cards: add_metric_card(slide,x,1.15,2.05,1.10,t,v,s); x+=2.13
    add_chart_image(slide,volume_chart,0.6,2.65,6.1,3.45); add_chart_image(slide,pie,7.15,2.65,5.0,3.45); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📊 转正通过率分析'); add_chart_image(slide,rate_chart,0.55,1.25,6.1,4.45); add_table(slide,'转正明细',detail.head(6),6.95,1.55,5.55,3.85,highlight_col='通过率'); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📉 试用期离职与延期分析')
    risk_df=df[['department','extended_count','probation_attrition','approval_rate','avg_probation_days']].copy().sort_values('probation_attrition',ascending=False); risk_df['approval_rate']=risk_df['approval_rate'].map(fmt_pct); risk_df['avg_probation_days']=risk_df['avg_probation_days'].map(lambda x: round(x,1)); risk_df.columns=['部门','延期人数','试用期离职','通过率','平均试用天数']
    add_table(slide,'高风险部门明细',risk_df.head(6),0.70,1.45,12.0,4.25,highlight_col='试用期离职'); add_summary_box(slide,0.85,5.95,11.40,0.82,'页面结论',['延期和离职不一定是坏事，但需要判断是否由招聘画像不准、带教不足或评估标准模糊引起'],C('warning')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'🧪 评估标准有效性'); add_chart_image(slide,eval_chart,0.55,1.25,6.1,4.45)
    eval_df=df[['department','evaluation_score','approval_rate','one_year_retention']].copy().sort_values('evaluation_score',ascending=False); eval_df['approval_rate']=eval_df['approval_rate'].map(fmt_pct); eval_df['one_year_retention']=eval_df['one_year_retention'].map(fmt_pct); eval_df['evaluation_score']=eval_df['evaluation_score'].map(lambda x: round(x,1)); eval_df.columns=['部门','评估有效性','通过率','一年留任率']
    add_table(slide,'评估有效性明细',eval_df.head(6),6.95,1.55,5.55,3.85,highlight_col='评估有效性'); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'🔍 关键问题诊断'); add_summary_box(slide,0.70,1.35,3.80,2.10,'问题1｜画像偏差',['试用期离职高可能意味着招聘阶段画像不准','需追溯招聘质量'],C('danger')); add_summary_box(slide,4.75,1.35,3.80,2.10,'问题2｜带教不足',['延期率高可能意味着入职培养机制不足','需检查导师与试用计划'],C('warning')); add_summary_box(slide,8.80,1.35,3.80,2.10,'问题3｜标准不清',['评估有效性低说明标准和执行需再校准','避免主观随意'],C('secondary')); add_summary_box(slide,0.70,3.90,11.90,2.05,'管理判断',['试用期管理的关键不在审批本身，而在前置识别风险和提升转化质量'],C('primary')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📍 部门差异与关键发现'); add_summary_box(slide,0.70,1.35,3.80,2.10,'最佳部门',[f'转正表现较好：{best}','可沉淀带教与评估做法'],C('accent')); add_summary_box(slide,4.75,1.35,3.80,2.10,'风险部门',[f'高风险部门：{risk}','需重点治理试用期流失和延期'],C('danger')); add_summary_box(slide,8.80,1.35,3.80,2.10,'核心机会',['把转正结果与招聘质量、一年留任联动分析','提升判断准确性'],C('warning')); add_summary_box(slide,0.70,3.90,11.90,2.05,'管理判断',['试用期分析既要看通过率，也要看通过后的真实留任与绩效表现'],C('primary')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'🛠️ 优化方案'); add_summary_box(slide,0.70,1.35,3.80,2.10,'动作一｜前置预警',['对试用期第30/60/90天设置预警点','提前干预高风险员工'],C('accent')); add_summary_box(slide,4.75,1.35,3.80,2.10,'动作二｜优化带教',['标准化试用期培养计划与导师机制','建立部门级模板'],C('warning')); add_summary_box(slide,8.80,1.35,3.80,2.10,'动作三｜校准标准',['复盘转正结果与一年留任匹配度','优化评估标准'],C('danger')); add_summary_box(slide,0.70,3.90,11.90,2.05,'下期跟踪指标',['1）转正通过率  2）试用期流失率  3）延期率  4）一年留任率  5）评估有效性得分'],C('primary')); add_footer(slide)
    add_closing_slide(prs,TONE[style]['closing'])

def main():
    p=argparse.ArgumentParser(description='试用期员工转正分析生成器'); p.add_argument('--data',required=True); p.add_argument('--output',default='./output'); p.add_argument('--style',default='classic_business',choices=sorted(THEMES.keys())); p.add_argument('--brand-config'); a=p.parse_args(); load_brand_config(a.brand_config); set_theme(a.style); ensure_dir(a.output); df=load_data(a.data); prs=create_presentation(); build_report(prs,df,a.output,a.style); out=os.path.join(a.output,f"probation_review_{a.style}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx"); prs.save(out); print(f'📄 页数：{len(prs.slides)}'); print(f'🎉 汇报生成成功：{out}')
if __name__=='__main__': main()
