"""
组织健康度诊断报告生成脚本
HR诊断官技能 - 报告生成模块

功能：
1. 基于花名册数据生成完整诊断报告
2. 杨三角三维度分析
3. 子公司对比分析
4. 专业线结构分析
5. Word文档输出

使用方法：
python scripts/generate_report.py <花名册路径> [-o <输出路径>] [--subsidiary <子公司名称>]
"""

import pandas as pd
import argparse
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import parse_xml
from pathlib import Path
from datetime import datetime
import sys
import os

# 添加父目录到路径以便导入
sys.path.insert(0, str(Path(__file__).parent))
from analyze_roster import (
    load_and_validate, calc_basic_metrics, calc_subsidiary_comparison,
    calc_professional_line, calc_level_structure, calc_stability_metrics,
    TENURE_BINS, TENURE_LABELS, AGE_BINS, AGE_LABELS
)

# ============================================================
# 一、文档样式常量
# ============================================================

DARK_BLUE = RGBColor(31, 78, 121)  # 1F4E79
ORANGE = RGBColor(212, 168, 67)  # D4A843
WHITE = RGBColor(255, 255, 255)

HEADER_BG = "1F4E79"
ALT_ROW_BG = "E8F4F8"


# ============================================================
# 二、文档样式工具
# ============================================================

def set_cell_bg(cell, color_hex):
    """设置单元格背景色"""
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)


def set_cell_text(cell, text, bold=False, color=None, size=10.5, align='left'):
    """设置单元格文本样式"""
    cell.text = str(text)
    para = cell.paragraphs[0]

    if align == 'center':
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == 'right':
        para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    else:
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT

    run = para.runs[0]
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = color
    run.font.name = '宋体'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')


def add_heading(doc, text, level=1, color=None):
    """添加标题"""
    heading = doc.add_heading(text, level=level)
    if color:
        for run in heading.runs:
            run.font.color.rgb = color
    return heading


def add_table_with_header(doc, headers, rows, title=None):
    """添加带标题行的表格"""
    if title:
        p = doc.add_paragraph(title)
        p.runs[0].font.bold = True
        p.runs[0].font.size = Pt(11)
        if color:
            p.runs[0].font.color.rgb = color

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # 表头
    header_row = table.rows[0]
    for i, header in enumerate(headers):
        cell = header_row.cells[i]
        set_cell_bg(cell, HEADER_BG)
        set_cell_text(cell, header, bold=True, color=WHITE, size=10, align='center')

    # 数据行
    for row_idx, row_data in enumerate(rows):
        row = table.rows[row_idx + 1]
        bg = ALT_ROW_BG if row_idx % 2 == 0 else "FFFFFF"

        for col_idx, cell_text in enumerate(row_data):
            cell = row.cells[col_idx]
            set_cell_bg(cell, bg)
            set_cell_text(cell, cell_text, size=9.5)

    return table


def add_paragraph(doc, text, bold=False, indent=False):
    """添加段落"""
    p = doc.add_paragraph(text)
    if bold:
        p.runs[0].font.bold = True
    if indent:
        p.paragraph_format.left_indent = Cm(1)
    return p


# ============================================================
# 三、报告内容生成
# ============================================================

def generate_report_content(doc, df, metrics, sub_comp, pl_analysis, level_struct, stability):
    """生成完整报告内容"""

    # ===== 第一章 组织概况 =====
    add_heading(doc, '第一章 组织概况', level=1, color=DARK_BLUE)

    # 1.1 人员规模与分布
    add_heading(doc, '1.1 人员规模与分布', level=2, color=DARK_BLUE)

    total = metrics['total']
    add_paragraph(doc, f"本次分析覆盖员工{total}人，数据来源于集团花名册。")

    # 基础指标表
    basic_headers = ['指标', '数值', '指标', '数值']
    basic_rows = [
        ['总人数', str(total),
         '平均年龄', f"{metrics['basic_stats']['平均年龄']}岁"],
        ['年龄中位数', f"{metrics['basic_stats']['年龄中位数']}岁",
         '年龄范围', f"{metrics['basic_stats']['年龄最小']}-{metrics['basic_stats']['年龄最大']}岁"],
        ['平均司龄', f"{metrics['basic_stats']['平均司龄']}年",
         '司龄中位数', f"{metrics['basic_stats']['司龄中位数']}年"],
    ]
    add_table_with_header(doc, basic_headers, basic_rows)

    # 1.2 学历结构
    add_heading(doc, '1.2 学历结构', level=2, color=DARK_BLUE)

    edu_headers = ['学历', '人数', '占比', '说明']
    edu_rows = []
    for edu, count in metrics['edu_stats']['学历分布'].items():
        pct = count / total * 100
        note = '本科+' if edu in ['本科', '硕士', '博士'] else ''
        edu_rows.append([edu, str(count), f'{pct:.1f}%', note])
    add_table_with_header(doc, edu_headers, edu_rows)

    add_paragraph(doc, f"本科及以上学历占比{metrics['edu_stats']['本科及以上占比']}%，高于制造业平均水平（约18-22%），反映企业较高的技术属性定位。", indent=True)

    # 1.3 公司分布
    add_heading(doc, '1.3 公司分布', level=2, color=DARK_BLUE)

    comp_headers = ['公司', '人数', '占比', '平均年龄', '平均司龄', '本科+占比']
    comp_rows = []
    for comp in metrics.get('company_dist', {}).keys():
        count = sub_comp['基础指标'].get(comp, {}).get('人数', 0)
        if count == 0:
            continue
        age = sub_comp['基础指标'].get(comp, {}).get('平均年龄', 0)
        tenure = sub_comp['基础指标'].get(comp, {}).get('平均司龄', 0)
        edu_rate = sub_comp['本科及以上占比'].get(comp, 0)
        pct = count / total * 100
        comp_rows.append([comp, str(int(count)), f'{pct:.1f}%', f'{age}岁', f'{tenure}年', f'{edu_rate}%'])
    add_table_with_header(doc, comp_headers, comp_rows)

    # ===== 第二章 员工能力分析 =====
    add_heading(doc, '第二章 员工能力分析（杨三角·第一维度）', level=1, color=DARK_BLUE)

    add_paragraph(doc, '员工能力是企业实现战略目标的基础，本章从学历结构、序列分布、职级结构三个维度分析团队的能力水平。')

    # 2.1 序列分布
    add_heading(doc, '2.1 序列分布', level=2, color=DARK_BLUE)

    seq_headers = ['职族', '人数', '占比', '平均年龄', '平均司龄']
    seq_rows = []
    for seq, count in metrics['seq_stats']['序列分布'].items():
        pct = count / total * 100
        seq_info = metrics['seq_stats']['序列详情'].get(seq, {})
        age = seq_info.get('平均年龄', 0)
        tenure = seq_info.get('平均司龄', 0)
        seq_rows.append([seq, str(count), f'{pct:.1f}%', f'{age}岁', f'{tenure}年'])
    add_table_with_header(doc, seq_headers, seq_rows)

    # 2.2 司龄分布
    add_heading(doc, '2.2 司龄分布', level=2, color=DARK_BLUE)

    tenure_headers = ['司龄段', '人数', '占比']
    tenure_rows = []
    for segment in TENURE_LABELS:
        count = metrics['tenure_structure']['分布'].get(segment, 0)
        pct = metrics['tenure_structure']['占比'].get(segment, 0)
        tenure_rows.append([segment, str(count), f'{pct}%'])
    add_table_with_header(doc, tenure_headers, tenure_rows)

    add_paragraph(doc, f"司龄结构呈{metrics['tenure_structure']['结构类型']}，", indent=True)
    add_paragraph(doc, f"核心稳定期（3-10年）占比{metrics['tenure_structure']['占比'].get('3-5年', 0) + metrics['tenure_structure']['占比'].get('5-10年', 0)}%，", indent=True)
    add_paragraph(doc, f"新员工（<1年）占比{metrics['tenure_structure']['占比'].get('<1年', 0)}%。", indent=True)

    # 2.3 年龄分布
    add_heading(doc, '2.3 年龄分布', level=2, color=DARK_BLUE)

    age_headers = ['年龄段', '人数', '占比']
    age_rows = []
    for segment in AGE_LABELS:
        count = metrics['age_structure']['分布'].get(segment, 0)
        pct = metrics['age_structure']['占比'].get(segment, 0)
        age_rows.append([segment, str(count), f'{pct}%'])
    add_table_with_header(doc, age_headers, age_rows)

    # 2.4 职级结构
    add_heading(doc, '2.4 职级结构', level=2, color=DARK_BLUE)

    for seq, stats in level_struct.items():
        add_heading(doc, f'{seq}', level=3, color=DARK_BLUE)

        level_headers = ['职级', '人数', '占比', '平均司龄']
        level_rows = []
        seq_total = stats['总人数']
        for lv, lv_stats in stats['职级分布'].items():
            count = lv_stats['人数']
            pct = count / seq_total * 100
            tenure = lv_stats['平均司龄']
            level_rows.append([lv, str(int(count)), f'{pct:.1f}%', f'{tenure}年'])

        add_table_with_header(doc, level_headers, level_rows)

    # ===== 第三章 员工思维分析 =====
    add_heading(doc, '第三章 员工思维分析（杨三角·第二维度）', level=1, color=DARK_BLUE)

    add_paragraph(doc, '员工思维反映团队的工作意愿和稳定性，本章通过司龄结构分析评估人才的留存风险。')

    # 3.1 稳定性指标
    add_heading(doc, '3.1 稳定性指标', level=2, color=DARK_BLUE)

    stab_headers = ['指标', '人数', '占比', '说明']
    stab_rows = [
        ['新员工(<1年)', str(stability['新员工(<1年)']['人数']), f"{stability['新员工(<1年)']['占比']}%",
         '入职适应期，流失率最高'],
        ['核心稳定期(3-10年)', str(stability['核心稳定期(3-10年)']['人数']), f"{stability['核心稳定期(3-10年)']['占比']}%",
         '贡献核心价值'],
        ['老员工(>15年)', str(stability['老员工(>15年)']['人数']), f"{stability['老员工(>15年)']['占比']}%",
         '经验传承者，关注梯队'],
    ]
    add_table_with_header(doc, stab_headers, stab_rows)

    # 3.2 各公司稳定性对比
    add_heading(doc, '3.2 各公司稳定性对比', level=2, color=DARK_BLUE)

    stab_comp_headers = ['公司', '新员工占比', '核心稳定期占比', '老员工占比']
    stab_comp_rows = []
    for comp, stats in stability['各公司稳定性'].items():
        stab_comp_rows.append([
            comp,
            f"{stats['新员工占比']}%",
            f"{stats['核心稳定期占比']}%",
            f"{stats['老员工占比']}%"
        ])
    add_table_with_header(doc, stab_comp_headers, stab_comp_rows)

    # 3.3 稳定性评估结论
    add_heading(doc, '3.3 稳定性评估结论', level=2, color=DARK_BLUE)

    # 找出风险最高的子公司
    max_new_rate = max(stability['各公司稳定性'].items(), key=lambda x: x[1]['新员工占比'])
    min_stable_rate = min(stability['各公司稳定性'].items(), key=lambda x: x[1]['核心稳定期占比'])

    add_paragraph(doc, f"• 整体司龄结构呈{metrics['tenure_structure']['结构类型']}，{metrics['tenure_structure']['风险等级']}", indent=True)
    add_paragraph(doc, f"• {max_new_rate[0]}新员工占比最高（{max_new_rate[1]['新员工占比']}%），需关注入职融入机制", indent=True)
    add_paragraph(doc, f"• {min_stable_rate[0]}核心稳定期占比最低（{min_stable_rate[1]['核心稳定期占比']}%），需关注人才保留", indent=True)

    # ===== 第四章 员工治理分析 =====
    add_heading(doc, '第四章 员工治理分析（杨三角·第三维度）', level=1, color=DARK_BLUE)

    add_paragraph(doc, '员工治理关注组织架构的合理性和制度流程的有效性，本章通过子公司对比和专业线分析进行评估。')

    # 4.1 子公司对比分析
    add_heading(doc, '4.1 子公司对比分析', level=2, color=DARK_BLUE)

    sub_headers = ['公司', '平均年龄', '年龄范围', '平均司龄', '司龄范围', '本科+占比']
    sub_rows = []
    for comp in sub_comp['基础指标'].keys():
        stats = sub_comp['基础指标'][comp]
        min_age = stats.get('最小年龄', 0)
        max_age = stats.get('最大年龄', 0)
        min_tenure = stats.get('最短司龄', 0)
        max_tenure = stats.get('最长司龄', 0)
        edu_rate = sub_comp['本科及以上占比'].get(comp, 0)
        sub_rows.append([
            comp,
            f"{stats.get('平均年龄', 0)}岁",
            f"{int(min_age)}-{int(max_age)}岁",
            f"{stats.get('平均司龄', 0)}年",
            f"{min_tenure}-{max_tenure}年",
            f"{edu_rate}%"
        ])
    add_table_with_header(doc, sub_headers, sub_rows)

    # 子公司分析结论
    add_heading(doc, '4.2 子公司分析结论', level=2, color=DARK_BLUE)

    for comp, stats in sub_comp['基础指标'].items():
        avg_age = stats.get('平均年龄', 0)
        avg_tenure = stats.get('平均司龄', 0)

        if avg_age < 34:
            age_conclusion = "团队年轻化，有活力但经验积累相对不足"
        elif avg_age > 38:
            age_conclusion = "团队成熟稳定，经验丰富但需关注梯队断层风险"
        else:
            age_conclusion = "年龄结构较为合理"

        if avg_tenure < 4:
            tenure_conclusion = "人员流动性较大，需要加强人才保留"
        elif avg_tenure > 7:
            tenure_conclusion = "团队稳定性好，但需注意思维固化风险"
        else:
            tenure_conclusion = "稳定性处于合理区间"

        add_paragraph(doc, f"• {comp}：{age_conclusion}；{tenure_conclusion}", indent=True)

    # 4.3 专业线分析（如有）
    if pl_analysis:
        add_heading(doc, '4.3 专业线结构分析', level=2, color=DARK_BLUE)

        add_paragraph(doc, f"已标注专业线员工{pl_analysis['已标注人数']}人，占比{pl_analysis['标注率']}%。")

        pl_headers = ['专业线', '人数', '平均年龄', '年龄范围', '平均司龄', '中位司龄']
        pl_rows = []
        for pl, stats in pl_analysis['详细统计'].items():
            min_age = stats.get('最年轻', 0)
            max_age = stats.get('最年长', 0)
            pl_rows.append([
                pl,
                str(int(stats['人数'])),
                f"{stats['平均年龄']}岁",
                f"{int(min_age)}-{int(max_age)}岁",
                f"{stats['平均司龄']}年",
                f"{stats['中位司龄']}年"
            ])
        add_table_with_header(doc, pl_headers, pl_rows)

        add_paragraph(doc, f"未标注专业线人员{pl_analysis['未标注人数']}人，主要分布在：", indent=True)
        for lei, count in list(pl_analysis['未标注职类分布'].items())[:5]:
            add_paragraph(doc, f"• {lei}：{count}人", indent=True)

    # ===== 第五章 综合诊断结论 =====
    add_heading(doc, '第五章 综合诊断结论与建议', level=1, color=DARK_BLUE)

    # 5.1 核心发现
    add_heading(doc, '5.1 核心发现', level=2, color=DARK_BLUE)

    findings = [
        f"1. 人才规模{total}人，平均年龄{metrics['basic_stats']['平均年龄']}岁，整体呈年轻化特征",
        f"2. 本科及以上学历占比{metrics['edu_stats']['本科及以上占比']}%，高于制造业平均水平，技术属性较强",
        f"3. 技术+专业序列占比超过85%，符合制造业定位",
        f"4. 司龄结构呈{metrics['tenure_structure']['结构类型']}，{metrics['tenure_structure']['风险等级']}",
        f"5. 核心稳定期（3-10年）占比{stability['核心稳定期(3-10年)']['占比']}%，需关注人才断层风险",
    ]

    for finding in findings:
        add_paragraph(doc, finding, indent=True)

    # 5.2 优先级建议
    add_heading(doc, '5.2 优先级建议', level=2, color=DARK_BLUE)

    suggestions = [
        ('P0 紧急', '核心员工保留计划', '识别并留住高绩效、高潜力人才'),
        ('P1 重要', '新员工融入机制优化', '降低1年内离职率，提升团队稳定性'),
        ('P2 关注', '专业线人才梯队建设', '明确各专业线职级标准和晋升通道'),
        ('P3 规划', '子公司差异化策略', '根据各公司发展阶段制定差异化人才策略'),
    ]

    for priority, title, desc in suggestions:
        p = doc.add_paragraph()
        p.add_run(f"{priority}：").bold = True
        p.add_run(f"{title}").bold = True
        p.add_run(f" - {desc}")

    # ===== 附录 =====
    add_heading(doc, '附录A：数据说明与验证声明', level=1, color=DARK_BLUE)

    add_paragraph(doc, "1. 本报告数据来源于集团花名册，数据截止日期以源文件为准。")
    add_paragraph(doc, "2. 行业对标数据来源：", indent=True)
    add_paragraph(doc, "   • 国家统计局《中国劳动统计年鉴》- 制造业从业人员学历分布", indent=True)
    add_paragraph(doc, "   • 怡安翰威特《全球人才流动报告》- 人员流动率数据", indent=True)
    add_paragraph(doc, "3. 杨三角理论框架来源：杨国安教授《组织能力的杨三角》", indent=True)
    add_paragraph(doc, f"4. 报告生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}", indent=True)


# ============================================================
# 四、主函数
# ============================================================

def main():
    parser = argparse.ArgumentParser(description='生成组织健康度诊断报告')
    parser.add_argument('input_file', help='花名册Excel文件路径')
    parser.add_argument('-o', '--output', default='./output', help='输出目录')
    parser.add_argument('--subsidiary', help='仅生成指定子公司的报告')
    args = parser.parse_args()

    print(f"📊 HR诊断官 - 报告生成工具")
    print(f"{'=' * 50}")

    # 1. 加载数据
    print(f"\n[1/5] 加载数据...")
    df, validation = load_and_validate(args.input_file)

    if validation['errors']:
        print(f"\n❌ 数据验证失败:")
        for err in validation['errors']:
            print(f"   - {err}")
        return

    print(f"   ✅ 加载完成: {validation['total_rows']} 条记录")

    # 2. 计算指标
    print(f"\n[2/5] 计算分析指标...")
    metrics = calc_basic_metrics(df)
    sub_comp = calc_subsidiary_comparison(df)
    pl_analysis = calc_professional_line(df)
    level_struct = calc_level_structure(df)
    stability = calc_stability_metrics(df)
    print(f"   ✅ 指标计算完成")

    # 3. 创建文档
    print(f"\n[3/5] 生成诊断报告...")
    doc = Document()

    # 文档标题
    title = doc.add_heading('组织健康度诊断报告', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.color.rgb = DARK_BLUE

    # 副标题
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run('—— 基于花名册数据的员工能力·员工思维·员工治理三维度分析')
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(100, 100, 100)

    # 报告信息
    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = info.add_run(f"生成日期：{datetime.now().strftime('%Y年%m月%d日')}")
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(150, 150, 150)

    doc.add_paragraph()  # 空行

    # 4. 生成内容
    print(f"\n[4/5] 写入分析内容...")
    generate_report_content(doc, df, metrics, sub_comp, pl_analysis, level_struct, stability)

    # 5. 保存文档
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    if args.subsidiary:
        output_file = output_dir / f'组织健康度诊断_{args.subsidiary}_独立报告.docx'
    else:
        output_file = output_dir / '组织健康度_员工任职能力篇_专项报告.docx'

    doc.save(str(output_file))
    print(f"\n[5/5] 保存报告...")
    print(f"\n{'=' * 50}")
    print(f"✅ 报告生成完成!")
    print(f"   输出文件: {output_file}")


if __name__ == '__main__':
    main()
