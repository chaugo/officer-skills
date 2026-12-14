#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, argparse
from datetime import datetime
from hr_report_common import *
TONE={'classic_business':{'subtitle':'合同、社保、工时与劳动关系风险年度复盘','closing':'建议把劳动合规从事后纠偏升级为前置预警机制。'},'consulting':{'subtitle':'围绕用工合规、工时管理与风险预警的经营复盘','closing':'下一阶段应形成月度合规监控与年度专题复盘。'},'executive_minimal':{'subtitle':'面向管理层的劳动合规简报','closing':'关键是提前识别风险并快速闭环。'},'brand_custom':{'subtitle':'AI驱动的品牌化经营分析与管理决策支持','closing':'让每一份汇报都成为可复用、可交付、可决策的品牌化成果。'}}
def build_report(prs, df, output_dir, style):
    req=['department','employee_count','contract_signed_rate','social_security_rate','overtime_hours','annual_leave_used_rate','dispute_cases','safety_incidents','payroll_ontime_rate']
    for c in req:
        if c not in df.columns: raise ValueError(f'缺少字段: {c}')
    df['employee_count']=df['employee_count'].apply(safe_int); df['dispute_cases']=df['dispute_cases'].apply(safe_int); df['safety_incidents']=df['safety_incidents'].apply(safe_int)
    for c in ['contract_signed_rate','social_security_rate','overtime_hours','annual_leave_used_rate','payroll_ontime_rate']: df[c]=df[c].apply(safe_float)
    total_emp=int(df['employee_count'].sum()); total_disputes=int(df['dispute_cases'].sum()); total_safety=int(df['safety_incidents'].sum())
    avg_contract=df['contract_signed_rate'].mean(); avg_social=df['social_security_rate'].mean(); avg_overtime=df['overtime_hours'].mean(); avg_payroll=df['payroll_ontime_rate'].mean()
    df['risk_score']=(100-df['contract_signed_rate'])*0.3+(100-df['social_security_rate'])*0.2+df['overtime_hours']*0.8+df['dispute_cases']*8+df['safety_incidents']*12+(100-df['payroll_ontime_rate'])*0.3
    risk=df.sort_values('risk_score',ascending=False).iloc[0]['department']; overtime=df.sort_values('overtime_hours',ascending=False).iloc[0]['department']; dispute=df.sort_values('dispute_cases',ascending=False).iloc[0]['department']
    chart_dir=os.path.join(output_dir,'_charts'); ensure_dir(chart_dir); tag=THEMES[style]['label']
    contract_chart=create_grouped_bar_chart(df.sort_values('contract_signed_rate',ascending=False),'department',['contract_signed_rate','social_security_rate','payroll_ontime_rate'],['合同签订率','社保覆盖率','准时发薪率'],'核心合规率对比',chart_dir,f'compliance_rates_{tag}.png')
    overtime_chart=create_bar_chart(df.sort_values('overtime_hours',ascending=False),'department','overtime_hours','部门加班时长',chart_dir,f'compliance_overtime_{tag}.png',color='#E67E22')
    dispute_chart=create_grouped_bar_chart(df.sort_values('dispute_cases',ascending=False),'department',['dispute_cases','safety_incidents'],['纠纷数','安全事件'],'劳动关系风险事件',chart_dir,f'compliance_risks_{tag}.png',colors=['#E74C3C','#8E44AD'])
    pie=create_pie_chart(df.sort_values('employee_count',ascending=False),'department','employee_count','用工样本分布',chart_dir,f'compliance_pie_{tag}.png')
    detail=df[['department','contract_signed_rate','social_security_rate','overtime_hours','dispute_cases']].copy().sort_values('overtime_hours',ascending=False)
    detail['contract_signed_rate']=detail['contract_signed_rate'].map(fmt_pct); detail['social_security_rate']=detail['social_security_rate'].map(fmt_pct); detail['overtime_hours']=detail['overtime_hours'].map(lambda x: round(x,1)); detail.columns=['部门','合同签订率','社保覆盖率','加班时长','纠纷数']
    add_cover_slide(prs,'劳动合规年度报告',TONE[style]['subtitle'])
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📌 管理层摘要')
    add_kpi_box(slide,0.55,1.15,2.35,1.05,'覆盖人数',fmt_num(total_emp),'样本',C('accent')); add_kpi_box(slide,3.00,1.15,2.35,1.05,'合同签订率',fmt_pct(avg_contract),'均值',C('secondary')); add_kpi_box(slide,5.45,1.15,2.35,1.05,'社保覆盖率',fmt_pct(avg_social),'均值',C('warning')); add_kpi_box(slide,7.90,1.15,2.35,1.05,'高加班部门',overtime,'重点关注',C('accent')); add_kpi_box(slide,10.35,1.15,2.35,1.05,'高风险部门',risk,'优先治理',C('danger'))
    add_summary_box(slide,0.7,2.6,5.85,2.35,'核心结论',[f'合同签订率均值 {fmt_pct(avg_contract)}，社保覆盖率 {fmt_pct(avg_social)}',f'劳动纠纷累计 {fmt_num(total_disputes)} 起，安全事件 {fmt_num(total_safety)} 起',f'高风险部门为 {risk}'],C('secondary'))
    add_summary_box(slide,6.75,2.6,5.85,2.35,'管理建议',['把高风险部门纳入月度合规稽核',f'优先治理 {overtime} 的工时风险与 {dispute} 的劳动关系风险','建立红黄灯预警机制'],C('accent')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📊 合规总览')
    cards=[('合同签订',fmt_pct(avg_contract),'均值'),('社保覆盖',fmt_pct(avg_social),'均值'),('准时发薪',fmt_pct(avg_payroll),'均值'),('平均加班',f'{avg_overtime:.1f}h','均值'),('纠纷数',fmt_num(total_disputes),'累计'),('安全事件',fmt_num(total_safety),'累计')]
    x=0.45
    for t,v,s in cards: add_metric_card(slide,x,1.15,2.05,1.10,t,v,s); x+=2.13
    add_chart_image(slide,contract_chart,0.6,2.65,6.1,3.45); add_chart_image(slide,pie,7.15,2.65,5.0,3.45); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'⏱️ 工时与休假管理'); add_chart_image(slide,overtime_chart,0.55,1.25,6.1,4.45); add_table(slide,'工时与合规明细',detail.head(6),6.95,1.55,5.55,3.85,highlight_col='加班时长'); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'⚠️ 劳动关系与安全风险'); add_chart_image(slide,dispute_chart,0.55,1.25,6.1,4.45)
    risk_df=df[['department','dispute_cases','safety_incidents','payroll_ontime_rate']].copy().sort_values('dispute_cases',ascending=False); risk_df['payroll_ontime_rate']=risk_df['payroll_ontime_rate'].map(fmt_pct); risk_df.columns=['部门','纠纷数','安全事件','准时发薪率']
    add_table(slide,'风险事件明细',risk_df.head(6),6.95,1.55,5.55,3.85,highlight_col='纠纷数'); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'🔍 高风险部门诊断'); add_summary_box(slide,0.70,1.35,3.80,2.10,'合同与社保',['低于标准的签订率与覆盖率会直接放大合规风险','需前置排查'],C('warning')); add_summary_box(slide,4.75,1.35,3.80,2.10,'工时管理',[f'{overtime} 加班时长偏高','需检查排班、审批和补休机制'],C('danger')); add_summary_box(slide,8.80,1.35,3.80,2.10,'劳动关系',[f'{dispute} 纠纷较多','需复盘用工流程与沟通机制'],C('accent')); add_summary_box(slide,0.70,3.90,11.90,2.05,'管理判断',['劳动合规不是法务单点任务，而是 HR、业务和管理者的共同责任'],C('primary')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📍 风险地图与重点场景'); add_summary_box(slide,0.70,1.35,3.80,2.10,'高风险部门',[f'综合风险最高：{risk}','建议纳入重点稽核名单'],C('danger')); add_summary_box(slide,4.75,1.35,3.80,2.10,'工时风险',[f'高加班部门：{overtime}','需关注审批、补休和排班'],C('warning')); add_summary_box(slide,8.80,1.35,3.80,2.10,'纠纷风险',[f'纠纷高发部门：{dispute}','需前置沟通与证据链管理'],C('accent')); add_summary_box(slide,0.70,3.90,11.90,2.05,'管理判断',['合规治理要抓重点部门、重点场景、重点时间点，而不是平均用力'],C('primary')); add_footer(slide)
    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'🛠️ 年度改进措施'); add_summary_box(slide,0.70,1.35,3.80,2.10,'动作一｜补基础',['补齐合同、社保、发薪等底线动作','建立月度检查表'],C('accent')); add_summary_box(slide,4.75,1.35,3.80,2.10,'动作二｜控工时',['高加班部门专项治理','把工时与休假数据纳入看板'],C('warning')); add_summary_box(slide,8.80,1.35,3.80,2.10,'动作三｜防纠纷',['纠纷高发场景建立标准流程与证据链','强化经理培训'],C('danger'));    slide=prs.slides.add_slide(prs.slide_layouts[6]); add_header(slide,'📌 下年治理重点')
    add_summary_box(slide,0.70,1.35,3.80,2.10,'重点一｜底线合规',['保持合同、社保、发薪等底线指标稳定', '对异常数据设自动预警'],C('accent'))
    add_summary_box(slide,4.75,1.35,3.80,2.10,'重点二｜高风险部门',[f'优先治理 {risk}、{overtime}、{dispute} 等重点部门/场景', '形成专项稽核台账'],C('danger'))
    add_summary_box(slide,8.80,1.35,3.80,2.10,'重点三｜经理赋能',['对业务管理者做工时、休假、纠纷预防培训', '把合规责任前置'],C('warning'))
    add_summary_box(slide,0.70,3.90,11.90,2.05,'管理判断',['真正有效的合规治理，是让问题更早暴露、更快闭环、重复率更低'],C('primary')); add_footer(slide)
    add_closing_slide(prs,TONE[style]['closing'])

def main():
    p=argparse.ArgumentParser(description='劳动合规年度报告生成器'); p.add_argument('--data',required=True); p.add_argument('--output',default='./output'); p.add_argument('--style',default='classic_business',choices=sorted(THEMES.keys())); p.add_argument('--brand-config'); a=p.parse_args(); load_brand_config(a.brand_config); set_theme(a.style); ensure_dir(a.output); df=load_data(a.data); prs=create_presentation(); build_report(prs,df,a.output,a.style); out=os.path.join(a.output,f"labor_compliance_{a.style}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx"); prs.save(out); print(f'📄 页数：{len(prs.slides)}'); print(f'🎉 汇报生成成功：{out}')
if __name__=='__main__': main()
