#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, argparse
from datetime import datetime
from hr_report_common import *
TONE={'classic_business':{'subtitle':'组织架构调整、岗位变动与人员安排方案经营分析','closing':'建议把架构调整从组织图变更升级为组织效率工程。'},'consulting':{'subtitle':'围绕架构层级、岗位变化与过渡期管理的经营复盘','closing':'下一阶段应同步做好组织设计、岗位落位与沟通实施。'},'executive_minimal':{'subtitle':'面向管理层的组织架构调整简报','closing':'组织调整的关键是明确权责、降低摩擦、提升效率。'},'brand_custom':{'subtitle':'AI驱动的品牌化经营分析与管理决策支持','closing':'让每一份汇报都成为可复用、可交付、可决策的品牌化成果。'}}
def build_report(prs, df, output_dir, style):
    req=['department','before_layers','after_layers','before_positions','after_positions','affected_employees','manager_spans','estimated_efficiency_gain','implementation_risk']
    for c in req:
        if c not in df.columns: raise ValueError(f'缺少字段: {c}')
    for c in ['before_layers','after_layers','before_positions','after_positions','affected_employees','manager_spans']: df[c]=df[c].apply(safe_int)
    for c in ['estimated_efficiency_gain','implementation_risk']: df[c]=df[c].apply(safe_float)
    total_affected=int(df['affected_employees'].sum()); before_pos=int(df['before_positions'].sum()); after_pos=int(df['after_positions'].sum()); pos_change=after_pos-before_pos; avg_gain=df['estimated_efficiency_gain'].mean(); avg_risk=df['implementation_risk'].mean()
    df['layer_change']=df['after_layers']-df['before_layers']; df['position_change']=df['after_positions']-df['before_positions']
    key=df.sort_values('affected_employees',ascending=False).iloc[0]['department']; risk=df.sort_values('implementation_risk',ascending=False).iloc[0]['department']
    chart_dir=os.path.join(output_dir,'_charts'); ensure_dir(chart_dir); tag=THEMES[style]['label']
    layer_chart=create_grouped_bar_chart(df.sort_values('before_layers',ascending=False),'department',['before_layers','after_layers'],['调整前层级','调整后层级'],'组织层级变化',chart_dir,f'org_layers_{tag}.png',colors=['#95A5A6','#007AC2'])
    position_chart=create_grouped_bar_chart(df.sort_values('before_positions',ascending=False),'department',['before_positions','after_positions'],['调整前岗位','调整后岗位'],'岗位数量变化',chart_dir,f'org_positions_{tag}.png',colors=['#95A5A6','#2ECC71'])
    affected_chart=create_bar_chart(df.sort_values('affected_employees',ascending=False),'department','affected_employees','受影响人数',chart_dir,f'org_affected_{tag}.png',color='#F39C12')
    risk_chart=create_grouped_bar_chart(df.sort_values('implementation_risk',ascending=False),'department',['estimated_efficiency_gain','implementation_risk'],['效率提升预估','实施风险'], '收益与风险对比', chart_dir, f'org_risk_{tag}.png', colors=['#16A085','#E74C3C'])
    pie=create_pie_chart(df.sort_values('affected_employees',ascending=False),'department','affected_employees','变动影响范围占比',chart_dir,f'org_pie_{tag}.png')
    detail=df[['department','layer_change','position_change','affected_employees','implementation_risk']].copy().sort_values('affected_employees',ascending=False); detail['implementation_risk']=detail['implementation_risk'].map(lambda x: round(x,1)); detail.columns=['部门','层级变化','岗位变化','影响人数','实施风险']
    add_cover_slide(prs,'组织架构调整报告',TONE[style]['subtitle'])
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📌 管理层摘要')
    add_kpi_box(slide,0.55,1.15,2.35,1.05,'影响人数',fmt_num(total_affected),'总计',C('accent')); add_kpi_box(slide,3.00,1.15,2.35,1.05,'岗位变化',fmt_num(pos_change),'净变化',C('secondary')); add_kpi_box(slide,5.45,1.15,2.35,1.05,'效率提升',fmt_pct(avg_gain),'均值预估',C('warning')); add_kpi_box(slide,7.90,1.15,2.35,1.05,'关键部门',key,'影响最大',C('accent')); add_kpi_box(slide,10.35,1.15,2.35,1.05,'高风险部门',risk,'实施承压',C('danger'))
    add_summary_box(slide,0.7,2.6,5.85,2.35,'核心结论',[f'本次调整影响 {fmt_num(total_affected)} 人，岗位净变化 {fmt_num(pos_change)} 个',f'平均效率提升预估 {fmt_pct(avg_gain)}',f'实施风险最高部门为 {risk}'],C('secondary')); add_summary_box(slide,6.75,2.6,5.85,2.35,'管理建议',['先明确关键部门的落位与权责','对高风险部门制定过渡期沟通与人员安排方案','把架构调整结果与业务效率目标绑定'],C('accent')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'🏢 调整总览')
    cards=[('调整前岗位',fmt_num(before_pos),'总数'),('调整后岗位',fmt_num(after_pos),'总数'),('影响人数',fmt_num(total_affected),'总计'),('平均风险',f'{avg_risk:.1f}','评分'),('效率提升',fmt_pct(avg_gain),'均值'),('关键部门',key,'影响最大')]
    x=0.45
    for t,v,s in cards: add_metric_card(slide,x,1.15,2.05,1.10,t,v,s); x+=2.13
    add_chart_image(slide,position_chart,0.6,2.65,6.1,3.45); add_chart_image(slide,pie,7.15,2.65,5.0,3.45); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📐 层级与岗位变化'); add_chart_image(slide,layer_chart,0.55,1.25,6.1,4.45); add_chart_image(slide,position_chart,6.95,1.25,5.65,4.45); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'👥 影响范围与人员安排'); add_chart_image(slide,affected_chart,0.55,1.25,6.1,4.45); add_table(slide,'影响部门明细',detail.head(6),6.95,1.55,5.55,3.85,highlight_col='影响人数'); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'⚖️ 收益与风险评估'); add_chart_image(slide,risk_chart,0.55,1.25,6.1,4.45)
    risk_df=df[['department','estimated_efficiency_gain','implementation_risk','manager_spans']].copy().sort_values('implementation_risk',ascending=False); risk_df['estimated_efficiency_gain']=risk_df['estimated_efficiency_gain'].map(fmt_pct); risk_df['implementation_risk']=risk_df['implementation_risk'].map(lambda x: round(x,1)); risk_df.columns=['部门','效率提升预估','实施风险','管理跨度']
    add_table(slide,'风险收益明细',risk_df.head(6),6.95,1.55,5.55,3.85,highlight_col='实施风险'); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'🔍 过渡期管理重点'); add_summary_box(slide,0.70,1.35,3.80,2.10,'重点一｜人员落位',[f'影响最大的部门：{key}','需先明确岗位归属与汇报线'],C('warning')); add_summary_box(slide,4.75,1.35,3.80,2.10,'重点二｜沟通节奏',[f'高风险部门：{risk}','需安排分层沟通和答疑机制'],C('danger')); add_summary_box(slide,8.80,1.35,3.80,2.10,'重点三｜权责划分',['组织调整后需同步重绘权限和流程边界','避免结构变了、协同未变'],C('accent')); add_summary_box(slide,0.70,3.90,11.90,2.05,'管理判断',['组织架构调整成功的关键不在图纸本身，而在实施过程中的清晰、稳定和执行'],C('primary')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📍 关键部门与过渡风险'); add_summary_box(slide,0.70,1.35,3.80,2.10,'影响最大部门',[f'受影响人数最多：{key}','需优先完成岗位落位与汇报线确认'],C('warning')); add_summary_box(slide,4.75,1.35,3.80,2.10,'高风险部门',[f'实施风险最高：{risk}','需加密沟通和专项答疑'],C('danger')); add_summary_box(slide,8.80,1.35,3.80,2.10,'组织机会',['借调整同步优化层级、岗位和协同流程','提升管理效率'],C('accent')); add_summary_box(slide,0.70,3.90,11.90,2.05,'管理判断',['架构调整要把“组织设计正确”与“落地过程稳定”同时做到位'],C('primary')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'🗓️ 实施计划与建议'); add_summary_box(slide,0.70,1.35,3.80,2.10,'动作一｜定方案',['先完成关键岗位和关键部门落位确认','明确过渡期负责人'],C('accent')); add_summary_box(slide,4.75,1.35,3.80,2.10,'动作二｜做沟通',['按高层、经理、员工三层设计沟通节奏','减少组织不确定性'],C('warning')); add_summary_box(slide,8.80,1.35,3.80,2.10,'动作三｜跟效果',['跟踪效率、离职、协同和管理跨度变化','月度复盘调整效果'],C('danger')); add_summary_box(slide,0.70,3.90,11.90,2.05,'下期跟踪指标',['1）岗位落位完成率  2）组织效率提升  3）调整后流失率  4）协同问题数  5）高风险部门稳定性'],C('primary')); add_footer(slide)
    add_closing_slide(prs,TONE[style]['closing'])

def main():
    p=argparse.ArgumentParser(description='组织架构调整报告生成器'); p.add_argument('--data',required=True); p.add_argument('--output',default='./output'); p.add_argument('--style',default='classic_business',choices=sorted(THEMES.keys())); p.add_argument('--brand-config'); a=p.parse_args(); load_brand_config(a.brand_config); set_theme(a.style); ensure_dir(a.output); df=load_data(a.data); prs=create_presentation(); build_report(prs,df,a.output,a.style); out=os.path.join(a.output,f"org_structure_{a.style}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx"); prs.save(out); print(f'📄 页数：{len(prs.slides)}'); print(f'🎉 汇报生成成功：{out}')
if __name__=='__main__': main()
