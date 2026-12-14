"""
子公司独立分析报告生成脚本
HR诊断官技能 - 子公司专项分析模块

功能：
1. 针对特定子公司进行深度分析
2. 生成独立的诊断报告
3. 与集团整体数据进行对比

使用方法：
python scripts/generate_subsidiary_reports.py <花名册路径> <子公司名称> [-o <输出目录>]

示例：
python scripts/generate_subsidiary_reports.py "花名册.xlsx" "【模拟公司】科技"
python scripts/generate_subsidiary_reports.py "花名册.xlsx" "【模拟公司】精密"
"""

import pandas as pd
import argparse
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import parse_xml
from pathlib import Path
from datetime import datetime
import sys

sys.path.insert(0, str(Path(__file__).parent))
from analyze_roster import (
    load_and_validate, calc_level_structure, calc_stability_metrics,
    TENURE_BINS, TENURE_LABELS, AGE_BINS, AGE_LABELS
)

# ============================================================
# 样式常量
# ============================================================

DARK_BLUE = RGBColor(31, 78, 121)
ORANGE = RGBColor(212, 168, 67)
WHITE = RGBColor(255, 255, 255)
RED = RGBColor(231, 76, 60)
GREEN = RGBColor(46, 204, 113)

HEADER_BG = "1F4E79"
ALT_ROW_BG = "E8F4F8"
WARN_BG = "FADBD8"  # 淡红色背景
GOOD_BG = "D5F5E3"  # 淡绿色背景


# ============================================================
# 工具函数
# ============================================================

def set_cell_bg(cell, color_hex):
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)


def set_cell_text(cell, text, bold=False, color=None, size=10.5, align='left'):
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
    heading = doc.add_heading(text, level=level)
    if color:
        for run in heading.runs:
            run.font.color.rgb = color
    return heading


def add_table_with_header(doc, headers, rows, title=None, highlight_cols=None):
    if title:
        p = doc.add_paragraph(title)
        p.runs[0].font.bold = True
        p.runs[0].font.size = Pt(11)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    header_row = table.rows[0]
    for i, header in enumerate(headers):
        cell = header_row.cells[i]
        set_cell_bg(cell, HEADER_BG)
        set_cell_text(cell, header, bold=True, color=WHITE, size=10, align='center')

    for row_idx, row_data in enumerate(rows):
        row = table.rows[row_idx + 1]
        bg = ALT_ROW_BG if row_idx % 2 == 0 else "FFFFFF"

        # 检查是否需要高亮
        if highlight_cols:
            for col_idx, val in enumerate(row_data):
                if col_idx in highlight_cols:
                    try:
                        val_num = float(str(val).replace('%', '').replace('岁', '').replace('年', ''))
                        if val_num > 40:  # 新员工占比过高的预警
                            bg = WARN_BG
                        elif val_num < 15:  # 核心稳定期占比过低的预警
                            bg = WARN_BG
                    except:
                        pass

        for col_idx, cell_text in enumerate(row_data):
            cell = row.cells[col_idx]
            set_cell_bg(cell, bg)
            set_cell_text(cell, cell_text, size=9.5)

    return table


def add_paragraph(doc, text, bold=False, indent=False):
    p = doc.add_paragraph(text)
    if bold:
        p.runs[0].font.bold = True
    if indent:
        p.paragraph_format.left_indent = Cm(1)
    return p


def add_bullet(doc, text, level=0):
    p = doc.add_paragraph(text, style='List Bullet')
    if level > 0:
        p.paragraph_format.left_indent = Cm(1 + level * 0.5)
    return p


# ============================================================
# 子公司分析函数
# ============================================================

def analyze_subsidiary(df, comp_name, group_df):
    """针对单个子公司进行深度分析"""

    total = len(group_df)
    avg_age = round(group_df['年龄'].mean(), 1)
    median_age = int(group_df['年龄'].median())
    avg_tenure = round(group_df['司龄'].mean(), 1)
    median_tenure = round(group_df['司龄'].median(), 1)

    # 学历统计
    bachelor_plus = len(group_df[group_df['最高学历'].isin(['本科', '硕士', '博士'])])
    bachelor_rate = bachelor_plus / total * 100

    # 司龄分布
    group_df['司龄段'] = pd.cut(group_df['司龄'], bins=TENURE_BINS, labels=TENURE_LABELS)
    tenure_dist = group_df['司龄段'].value_counts().sort_index()
    tenure_pct = (tenure_dist / total * 100).round(1)

    # 年龄分布
    group_df['年龄段'] = pd.cut(group_df['年龄'], bins=AGE_BINS, labels=AGE_LABELS)
    age_dist = group_df['年龄段'].value_counts().sort_index()

    # 序列分布
    seq_dist = group_df['职族'].value_counts().to_dict()

    # 稳定性指标
    new_staff = len(group_df[group_df['司龄'] < 1])
    old_staff = len(group_df[group_df['司龄'] > 15])
    core_stable = len(group_df[(group_df['司龄'] >= 3) & (group_df['司龄'] <= 10)])

    new_rate = new_staff / total * 100
    old_rate = old_staff / total * 100
    stable_rate = core_stable / total * 100

    # 职级分布
    level_struct = {}
    for seq in group_df['职族'].unique():
        seq_df = group_df[group_df['职族'] == seq]
        level_stats = seq_df.groupby('职级').agg({'司龄': ['mean', 'count']}).round(2)
        level_stats.columns = ['平均司龄', '人数']
        level_struct[seq] = {
            '总人数': len(seq_df),
            '职级分布': level_stats.to_dict('index')
        }

    # 专业线分布（如有）
    pl_dist = None
    if '专业线' in group_df.columns:
        pl_labeled = group_df[group_df['专业线'].notna()]
        if len(pl_labeled) > 0:
            pl_dist = pl_labeled['专业线'].value_counts().to_dict()

    # 部门分布
    dept_dist = group_df['部门'].value_counts().head(10).to_dict()

    # 职类分布
    lei_dist = group_df['职类'].value_counts().head(10).to_dict()

    # 与集团对比
    group_total = len(df)
    group_avg_age = round(df['年龄'].mean(), 1)
    group_avg_tenure = round(df['司龄'].mean(), 1)
    group_bachelor = len(df[df['最高学历'].isin(['本科', '硕士', '博士'])]) / group_total * 100

    return {
        'base': {
            'total': total,
            'avg_age': avg_age,
            'median_age': median_age,
            'avg_tenure': avg_tenure,
            'median_tenure': median_tenure,
            'bachelor_rate': round(bachelor_rate, 1),
            'bachelor_count': bachelor_plus,
        },
        'tenure': {
            'distribution': tenure_dist.to_dict(),
            'percentage': tenure_pct.to_dict(),
        },
        'age': {
            'distribution': age_dist.to_dict(),
        },
        'sequence': seq_dist,
        'stability': {
            'new_staff': new_staff,
            'new_rate': round(new_rate, 1),
            'old_staff': old_staff,
            'old_rate': round(old_rate, 1),
            'core_stable': core_stable,
            'stable_rate': round(stable_rate, 1),
        },
        'level_structure': level_struct,
        'professional_line': pl_dist,
        'department': dept_dist,
        'position_type': lei_dist,
        'comparison': {
            'group_total': group_total,
            'group_avg_age': group_avg_age,
            'group_avg_tenure': group_avg_tenure,
            'group_bachelor_rate': round(group_bachelor, 1),
            'age_diff': round(avg_age - group_avg_age, 1),
            'tenure_diff': round(avg_tenure - group_avg_tenure, 1),
            'edu_diff': round(bachelor_rate - group_bachelor, 1),
        }
    }


# ============================================================
# 报告生成函数
# ============================================================

def generate_subsidiary_report(doc, comp_name, analysis, group_df):
    """生成子公司独立报告"""

    a = analysis

    # ===== 报告标题 =====
    title = doc.add_heading(f'{comp_name}组织健康度诊断报告', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.color.rgb = DARK_BLUE

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run(f'—— 与集团整体数据对比分析')
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(100, 100, 100)

    info = doc.add_paragraph()
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = info.add_run(f'生成日期：{datetime.now().strftime("%Y年%m月%d日")}')
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(150, 150, 150)

    doc.add_paragraph()

    # ===== 一、公司概况 =====
    add_heading(doc, '一、公司概况', level=1, color=DARK_BLUE)

    base_headers = ['指标', f'{comp_name}', '集团整体', '差异']
    base_rows = [
        ['员工人数', f'{a["base"]["total"]}人', f'{a["comparison"]["group_total"]}人',
         f'占比{a["base"]["total"]/a["comparison"]["group_total"]*100:.1f}%'],
        ['平均年龄', f'{a["base"]["avg_age"]}岁', f'{a["comparison"]["group_avg_age"]}岁',
         f'{a["comparison"]["age_diff"]:+.1f}岁'],
        ['年龄中位数', f'{a["base"]["median_age"]}岁', '-', '-'],
        ['平均司龄', f'{a["base"]["avg_tenure"]}年', f'{a["comparison"]["group_avg_tenure"]}年',
         f'{a["comparison"]["tenure_diff"]:+.1f}年'],
        ['司龄中位数', f'{a["base"]["median_tenure"]}年', '-', '-'],
        ['本科及以上', f'{a["base"]["bachelor_count"]}人({a["base"]["bachelor_rate"]}%)',
         f'{a["comparison"]["group_bachelor_rate"]}%', f'{a["comparison"]["edu_diff"]:+.1f}%'],
    ]
    add_table_with_header(doc, base_headers, base_rows)

    # ===== 二、人员结构分析 =====
    add_heading(doc, '二、人员结构分析', level=1, color=DARK_BLUE)

    # 2.1 司龄分布
    add_heading(doc, '2.1 司龄分布', level=2, color=DARK_BLUE)

    tenure_headers = ['司龄段', '人数', '占比', '集团参考', '差异']
    tenure_rows = []
    for segment in TENURE_LABELS:
        count = a['tenure']['distribution'].get(segment, 0)
        pct = a['tenure']['percentage'].get(segment, 0)

        # 集团参考值（简单估算）
        group_pct = 100 / len(TENURE_LABELS)  # 理想均匀分布

        diff = pct - group_pct
        diff_str = f'{diff:+.1f}%' if diff != 0 else '-'

        bg = ''
        if pct > 30 and segment in ['<1年', '1-3年']:
            bg = WARN_BG
        elif pct > 30 and segment in ['3-5年', '5-10年']:
            bg = GOOD_BG

        tenure_rows.append([segment, str(count), f'{pct}%', f'~{group_pct:.0f}%', diff_str])

    add_table_with_header(doc, tenure_headers, tenure_rows, highlight_cols=[2])

    # 稳定性评估
    add_paragraph(doc, '稳定性评估：', bold=True)

    if a['stability']['new_rate'] > 25:
        add_paragraph(doc, f'⚠️ 新员工(<1年)占比{a["stability"]["new_rate"]}%，偏高。需关注入职融入机制和早期离职风险。', indent=True)
    elif a['stability']['new_rate'] < 10:
        add_paragraph(doc, f'✅ 新员工(<1年)占比{a["stability"]["new_rate"]}%，较低。团队稳定性好。', indent=True)
    else:
        add_paragraph(doc, f'📊 新员工(<1年)占比{a["stability"]["new_rate"]}%，处于合理区间。', indent=True)

    if a['stability']['stable_rate'] < 30:
        add_paragraph(doc, f'⚠️ 核心稳定期(3-10年)占比{a["stability"]["stable_rate"]}%，偏低。需关注人才断层风险。', indent=True)
    elif a['stability']['stable_rate'] > 45:
        add_paragraph(doc, f'✅ 核心稳定期(3-10年)占比{a["stability"]["stable_rate"]}%，较高。核心人才储备充足。', indent=True)
    else:
        add_paragraph(doc, f'📊 核心稳定期(3-10年)占比{a["stability"]["stable_rate"]}%，处于合理区间。', indent=True)

    # 2.2 年龄分布
    add_heading(doc, '2.2 年龄分布', level=2, color=DARK_BLUE)

    age_headers = ['年龄段', '人数', '占比']
    age_rows = []
    for segment in AGE_LABELS:
        count = a['age']['distribution'].get(segment, 0)
        pct = count / a['base']['total'] * 100
        age_rows.append([segment, str(count), f'{pct:.1f}%'])
    add_table_with_header(doc, age_headers, age_rows)

    # 年龄结构评估
    add_paragraph(doc, '年龄结构评估：', bold=True)

    if a['base']['avg_age'] < 34:
        add_paragraph(doc, f'📊 团队平均年龄{a["base"]["avg_age"]}岁，整体偏年轻。有活力但经验积累相对不足。', indent=True)
    elif a['base']['avg_age'] > 40:
        add_paragraph(doc, f'📊 团队平均年龄{a["base"]["avg_age"]}岁，相对成熟。经验丰富但需关注梯队建设。', indent=True)
    else:
        add_paragraph(doc, f'✅ 团队平均年龄{a["base"]["avg_age"]}岁，年龄结构较为合理。', indent=True)

    # 2.3 序列分布
    add_heading(doc, '2.3 序列分布', level=2, color=DARK_BLUE)

    seq_headers = ['职族', '人数', '占比']
    seq_rows = []
    for seq, count in a['sequence'].items():
        pct = count / a['base']['total'] * 100
        seq_rows.append([seq, str(count), f'{pct:.1f}%'])
    add_table_with_header(doc, seq_headers, seq_rows)

    # 2.4 职级结构
    add_heading(doc, '2.4 职级结构', level=2, color=DARK_BLUE)

    for seq, stats in a['level_structure'].items():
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

    # 2.5 专业线分布
    if a['professional_line']:
        add_heading(doc, '2.5 专业线分布', level=2, color=DARK_BLUE)

        pl_headers = ['专业线', '人数', '占比']
        pl_rows = []
        for pl, count in a['professional_line'].items():
            pct = count / a['base']['total'] * 100
            pl_rows.append([pl, str(count), f'{pct:.1f}%'])
        add_table_with_header(doc, pl_headers, pl_rows)

    # 2.6 部门分布
    add_heading(doc, '2.6 部门分布（TOP10）', level=2, color=DARK_BLUE)

    dept_headers = ['部门', '人数', '占比']
    dept_rows = []
    for dept, count in list(a['department'].items())[:10]:
        pct = count / a['base']['total'] * 100
        dept_rows.append([dept, str(count), f'{pct:.1f}%'])
    add_table_with_header(doc, dept_headers, dept_rows)

    # 2.7 职类分布
    add_heading(doc, '2.7 职类分布（TOP10）', level=2, color=DARK_BLUE)

    lei_headers = ['职类', '人数', '占比']
    lei_rows = []
    for lei, count in list(a['position_type'].items())[:10]:
        pct = count / a['base']['total'] * 100
        lei_rows.append([lei, str(count), f'{pct:.1f}%'])
    add_table_with_header(doc, lei_headers, lei_rows)

    # ===== 三、诊断结论与建议 =====
    add_heading(doc, '三、诊断结论与建议', level=1, color=DARK_BLUE)

    # 3.1 核心发现
    add_heading(doc, '3.1 核心发现', level=2, color=DARK_BLUE)

    findings = [
        f'• 人员规模：{a["base"]["total"]}人，占集团总人数{a["base"]["total"]/a["comparison"]["group_total"]*100:.1f}%'
    ]

    # 年龄发现
    if a['comparison']['age_diff'] < -2:
        findings.append(f'• 团队年轻化：平均年龄{a["base"]["avg_age"]}岁，比集团均值低{a["comparison"]["age_diff"]:+.1f}岁')
    elif a['comparison']['age_diff'] > 2:
        findings.append(f'• 团队成熟化：平均年龄{a["base"]["avg_age"]}岁，比集团均值高{a["comparison"]["age_diff"]:+.1f}岁')
    else:
        findings.append(f'• 年龄结构：平均年龄{a["base"]["avg_age"]}岁，与集团均值基本持平')

    # 司龄发现
    if a['comparison']['tenure_diff'] < -1:
        findings.append(f'• 人员流动：平均司龄{a["base"]["avg_tenure"]}年，比集团均值低{a["comparison"]["tenure_diff"]:+.1f}年，流动性较大')
    elif a['comparison']['tenure_diff'] > 1:
        findings.append(f'• 团队稳定：平均司龄{a["base"]["avg_tenure"]}年，比集团均值高{a["comparison"]["tenure_diff"]:+.1f}年，稳定性好')
    else:
        findings.append(f'• 司龄结构：平均司龄{a["base"]["avg_tenure"]}年，与集团均值基本持平')

    # 学历发现
    if a['comparison']['edu_diff'] > 5:
        findings.append(f'• 学历水平：本科+占比{a["base"]["bachelor_rate"]}%，高于集团均值{a["comparison"]["edu_diff"]:+.1f}%')
    elif a['comparison']['edu_diff'] < -5:
        findings.append(f'• 学历水平：本科+占比{a["base"]["bachelor_rate"]}%，低于集团均值{a["comparison"]["edu_diff"]:+.1f}%')
    else:
        findings.append(f'• 学历水平：本科+占比{a["base"]["bachelor_rate"]}%，与集团均值基本持平')

    for finding in findings:
        add_paragraph(doc, finding, indent=True)

    # 3.2 风险预警
    add_heading(doc, '3.2 风险预警', level=2, color=DARK_BLUE)

    risks = []

    if a['stability']['new_rate'] > 25:
        risks.append(('高', '新员工流失风险', f'新员工(<1年)占比{a["stability"]["new_rate"]}%偏高，建议加强入职融入机制'))

    if a['stability']['stable_rate'] < 30:
        risks.append(('高', '人才断层风险', f'核心稳定期占比{a["stability"]["stable_rate"]}%偏低，建议制定人才梯队计划'))

    if a['base']['avg_age'] < 32:
        risks.append(('中', '经验积累不足', f'平均年龄偏低，可能存在经验传承断层风险'))

    if a['base']['avg_tenure'] < 3:
        risks.append(('中', '组织记忆缺失', f'平均司龄较短，需关注企业文化和经验积累'))

    if not risks:
        add_paragraph(doc, '✅ 未发现明显风险预警信号', indent=True)
    else:
        risk_headers = ['风险等级', '风险类型', '具体描述']
        risk_rows = [[r[0], r[1], r[2]] for r in risks]
        add_table_with_header(doc, risk_headers, risk_rows)

    # 3.3 改进建议
    add_heading(doc, '3.3 改进建议', level=2, color=DARK_BLUE)

    suggestions = []

    if a['stability']['new_rate'] > 20:
        suggestions.append(('优化新员工融入机制', [
            '完善入职引导计划，缩短适应周期',
            '建立导师制度，提供持续支持',
            '关注入职3个月内的离职风险'
        ]))

    if a['stability']['stable_rate'] < 35:
        suggestions.append(('加强核心人才保留', [
            '识别高潜力人才，制定保留计划',
            '优化薪酬竞争力，留住关键岗位',
            '建立职业发展通道，提供晋升空间'
        ]))

    if a['base']['avg_age'] < 34:
        suggestions.append(('促进经验传承', [
            '建立师徒制度，促进知识传递',
            '关键岗位设置AB角，培养后备',
            '定期组织经验分享和案例复盘'
        ]))

    if not suggestions:
        suggestions.append(('保持现状', [
            '当前人员结构较为健康',
            '建议持续监控关键指标变化',
            '定期进行人才盘点'
        ]))

    for title, items in suggestions:
        add_paragraph(doc, f'► {title}', bold=True)
        for item in items:
            add_paragraph(doc, f'  • {item}', indent=True)

    # ===== 附录 =====
    add_heading(doc, '附录：数据说明', level=1, color=DARK_BLUE)

    add_paragraph(doc, f'1. 本报告数据来源于集团花名册，{comp_name}员工{a["base"]["total"]}人。')
    add_paragraph(doc, '2. 集团整体数据为所有子公司的汇总统计。')
    add_paragraph(doc, '3. 杨三角理论框架来源：杨国安教授《组织能力的杨三角》。')
    add_paragraph(doc, f'4. 报告生成时间：{datetime.now().strftime("%Y-%m-%d %H:%M")}')


# ============================================================
# 主函数
# ============================================================

def main():
    parser = argparse.ArgumentParser(description='生成子公司独立分析报告')
    parser.add_argument('input_file', help='花名册Excel文件路径')
    parser.add_argument('company', help='子公司名称')
    parser.add_argument('-o', '--output', default='./output', help='输出目录')
    args = parser.parse_args()

    print(f'📊 HR诊断官 - 子公司独立报告生成工具')
    print(f'{"=" * 50}')

    # 1. 加载数据
    print(f'\n[1/4] 加载数据...')
    df, validation = load_and_validate(args.input_file)

    if validation['errors']:
        print(f'\n❌ 数据验证失败:')
        for err in validation['errors']:
            print(f'   - {err}')
        return

    # 2. 筛选子公司数据
    print(f'\n[2/4] 筛选{args.company}数据...')
    companies = df['公司'].unique()

    # 模糊匹配
    matched_comp = None
    for comp in companies:
        if args.company.lower() in comp.lower():
            matched_comp = comp
            break

    if not matched_comp:
        print(f'\n❌ 未找到匹配的子公司。可选公司：')
        for comp in companies:
            print(f'   - {comp}')
        return

    group_df = df[df['公司'] == matched_comp]
    print(f'   ✅ 找到 {matched_comp}：{len(group_df)} 人')

    # 3. 分析
    print(f'\n[3/4] 进行深度分析...')
    analysis = analyze_subsidiary(df, matched_comp, group_df)

    # 4. 生成报告
    print(f'\n[4/4] 生成报告...')
    doc = Document()
    generate_subsidiary_report(doc, matched_comp, analysis, group_df)

    # 保存
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / f'组织健康度诊断_{matched_comp}_独立报告.docx'

    doc.save(str(output_file))

    print(f'\n{"=" * 50}')
    print(f'✅ 报告生成完成!')
    print(f'   输出文件: {output_file}')

    # 打印摘要
    print(f'\n📋 快速摘要（{matched_comp}）:')
    print(f'   人数: {analysis["base"]["total"]}人')
    print(f'   平均年龄: {analysis["base"]["avg_age"]}岁（集团{analysis["comparison"]["group_avg_age"]}岁）')
    print(f'   平均司龄: {analysis["base"]["avg_tenure"]}年（集团{analysis["comparison"]["group_avg_tenure"]}年）')
    print(f'   本科+: {analysis["base"]["bachelor_rate"]}%（集团{analysis["comparison"]["group_bachelor_rate"]}%）')
    print(f'   新员工占比: {analysis["stability"]["new_rate"]}%')
    print(f'   核心稳定期占比: {analysis["stability"]["stable_rate"]}%')


if __name__ == '__main__':
    main()
