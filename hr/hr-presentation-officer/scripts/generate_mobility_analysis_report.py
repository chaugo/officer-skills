#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, argparse
from datetime import datetime
from hr_report_common import *
TONE={'classic_business':{'subtitle':'入职、离职、转岗与调动全链路异动复盘','closing':'建议把人员异动分析升级为组织稳定性经营看板。'},'consulting':{'subtitle':'围绕异动结构、关键部门波动与组织稳定性的经营复盘','closing':'下一阶段应建立人员异动预警与组织容量联动机制。'},'executive_minimal':{'subtitle':'面向管理层的人员异动简报','closing':'关注波动来源，优先稳住关键岗位与关键团队。'},'brand_custom':{'subtitle':'AI驱动的品牌化经营分析与管理决策支持','closing':'让每一份汇报都成为可复用、可交付、可决策的品牌化成果。'}}
def build_report(prs, df, output_dir, style):
    req=['department','opening_headcount','new_hires','resignations','transfers_in','transfers_out','promotions','ending_headcount']
    for c in req:
        if c not in df.columns: raise ValueError(f'缺少字段: {c}')
    for c in req[1:]: df[c]=df[c].apply(safe_int)
    total_open=int(df['opening_headcount'].sum()); total_end=int(df['ending_headcount'].sum()); hires=int(df['new_hires'].sum()); resign=int(df['resignations'].sum()); trans_in=int(df['transfers_in'].sum()); trans_out=int(df['transfers_out'].sum()); promotions=int(df['promotions'].sum())
    turnover=resign/total_open*100 if total_open else 0; net_growth=total_end-total_open
    df['net_change']=df['ending_headcount']-df['opening_headcount']; df['turnover_rate']=df.apply(lambda r:(r['resignations']/r['opening_headcount']*100) if r['opening_headcount'] else 0,axis=1); df['mobility_score']=df['new_hires']+df['resignations']+df['transfers_in']+df['transfers_out']
    risk=df.sort_values('turnover_rate',ascending=False).iloc[0]['department']; move=df.sort_values('mobility_score',ascending=False).iloc[0]['department']
    chart_dir=os.path.join(output_dir,'_charts'); ensure_dir(chart_dir); tag=THEMES[style]['label']
    flow_chart=create_grouped_bar_chart(df.sort_values('mobility_score',ascending=False),'department',['new_hires','resignations','transfers_in','transfers_out'],['入职','离职','调入','调出'],'部门异动结构',chart_dir,f'mobility_flow_{tag}.png',colors=['#2ECC71','#E74C3C','#3498DB','#F39C12'])
    net_chart=create_bar_chart(df.sort_values('net_change',ascending=False),'department','net_change','部门净变化',chart_dir,f'mobility_net_{tag}.png',color='#16A085')
    turnover_chart=create_bar_chart(df.sort_values('turnover_rate',ascending=False),'department','turnover_rate','部门离职率',chart_dir,f'mobility_turnover_{tag}.png',color='#E67E22')
    pie=create_pie_chart(df.sort_values('ending_headcount',ascending=False),'department','ending_headcount','期末人数分布',chart_dir,f'mobility_pie_{tag}.png')
    detail=df[['department','new_hires','resignations','transfers_in','transfers_out','turnover_rate']].copy().sort_values('turnover_rate',ascending=False); detail['turnover_rate']=detail['turnover_rate'].map(fmt_pct); detail.columns=['部门','入职','离职','调入','调出','离职率']
    add_cover_slide(prs,'人员异动分析',TONE[style]['subtitle'])
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📌 管理层摘要')
    add_kpi_box(slide,0.55,1.15,2.35,1.05,'期初人数',fmt_num(total_open),'组织规模',C('accent')); add_kpi_box(slide,3.00,1.15,2.35,1.05,'期末人数',fmt_num(total_end),'组织规模',C('secondary')); add_kpi_box(slide,5.45,1.15,2.35,1.05,'离职率',fmt_pct(turnover),'整体',C('warning')); add_kpi_box(slide,7.90,1.15,2.35,1.05,'波动最大',move,'重点观察',C('accent')); add_kpi_box(slide,10.35,1.15,2.35,1.05,'高离职部门',risk,'优先治理',C('danger'))
    add_summary_box(slide,0.7,2.6,5.85,2.35,'核心结论',[f'本期净变化 {fmt_num(net_growth)} 人，整体离职率 {fmt_pct(turnover)}',f'波动最大的部门为 {move}',f'离职率最高部门为 {risk}'],C('secondary')); add_summary_box(slide,6.75,2.6,5.85,2.35,'管理建议',['对高离职部门优先做流失归因', '对高流动部门结合编制与业务需求同步看','将异动监控纳入月度经营例会'],C('accent')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'👥 异动总览')
    cards=[('入职',fmt_num(hires),'人数'),('离职',fmt_num(resign),'人数'),('调入',fmt_num(trans_in),'人数'),('调出',fmt_num(trans_out),'人数'),('晋升',fmt_num(promotions),'人数'),('净变化',fmt_num(net_growth),'人数')]
    x=0.45
    for t,v,s in cards: add_metric_card(slide,x,1.15,2.05,1.10,t,v,s); x+=2.13
    add_chart_image(slide,flow_chart,0.6,2.65,6.1,3.45); add_chart_image(slide,pie,7.15,2.65,5.0,3.45); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'🔄 异动结构分析'); add_chart_image(slide,flow_chart,0.55,1.25,6.1,4.45); add_table(slide,'异动明细',detail.head(6),6.95,1.55,5.55,3.85,highlight_col='离职率'); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📈 净变化与组织容量'); add_chart_image(slide,net_chart,0.55,1.25,6.1,4.45); add_chart_image(slide,turnover_chart,6.95,1.25,5.65,4.45); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'⚠️ 高波动部门诊断'); add_summary_box(slide,0.70,1.35,3.80,2.10,'高流动部门',[f'异动总量最高：{move}','建议联动招聘、调岗与管理动作'],C('warning')); add_summary_box(slide,4.75,1.35,3.80,2.10,'高离职部门',[f'离职率最高：{risk}','需优先复盘岗位压力、管理和薪酬'],C('danger')); add_summary_box(slide,8.80,1.35,3.80,2.10,'容量判断',['净增不一定代表健康，关键看是否匹配业务需求','需同步观察编制和产出'],C('accent')); add_summary_box(slide,0.70,3.90,11.90,2.05,'管理判断',['人员异动分析的核心不是记录流动，而是解释波动并提前做动作'],C('primary')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📍 波动原因与重点观察'); add_summary_box(slide,0.70,1.35,3.80,2.10,'波动来源',[f'异动总量最高：{move}','需拆解招聘、离职、调岗三类来源'],C('warning')); add_summary_box(slide,4.75,1.35,3.80,2.10,'稳定性风险',[f'离职率最高：{risk}','建议优先关注关键岗位连续流失'],C('danger')); add_summary_box(slide,8.80,1.35,3.80,2.10,'机会',['用调岗和晋升替代部分外部补人','提升组织内部流动效率'],C('accent')); add_summary_box(slide,0.70,3.90,11.90,2.05,'管理判断',['异动管理的目标不是零流动，而是让流动更可控、更高质量'],C('primary')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'🛠️ 管理动作建议'); add_summary_box(slide,0.70,1.35,3.80,2.10,'动作一｜控离职',['对高离职部门启动专项治理','结合离职访谈做归因'],C('danger')); add_summary_box(slide,4.75,1.35,3.80,2.10,'动作二｜调结构',['把调入调出与组织能力缺口联动管理','避免无效流动'],C('warning')); add_summary_box(slide,8.80,1.35,3.80,2.10,'动作三｜稳关键岗',['关键岗位提前建立替补与保留动作','降低波动冲击'],C('accent'));    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📌 下期经营重点')
    add_summary_box(slide,0.70,1.35,3.80,2.10,'重点一｜稳离职',['对高离职部门持续跟踪离职原因和关闭动作', '优先稳住关键岗位'],C('danger'))
    add_summary_box(slide,4.75,1.35,3.80,2.10,'重点二｜优流动',['推动内部调岗、晋升与人才盘点联动', '提升内部流动质量'],C('accent'))
    add_summary_box(slide,8.80,1.35,3.80,2.10,'重点三｜看容量',['结合业务节奏复盘净增减是否合理', '避免盲目扩编或被动收缩'],C('warning'))
    add_summary_box(slide,0.70,3.90,11.90,2.05,'管理判断',['人员异动经营的核心，是让组织在变化中仍保持稳定与效率'],C('primary')); add_footer(slide)
    add_closing_slide(prs,TONE[style]['closing'])

def main():
    p=argparse.ArgumentParser(description='人员异动分析生成器'); p.add_argument('--data',required=True); p.add_argument('--output',default='./output'); p.add_argument('--style',default='classic_business',choices=sorted(THEMES.keys())); p.add_argument('--brand-config'); a=p.parse_args(); load_brand_config(a.brand_config); set_theme(a.style); ensure_dir(a.output); df=load_data(a.data); prs=create_presentation(); build_report(prs,df,a.output,a.style); out=os.path.join(a.output,f"mobility_analysis_{a.style}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx"); prs.save(out); print(f'📄 页数：{len(prs.slides)}'); print(f'🎉 汇报生成成功：{out}')
if __name__=='__main__': main()
