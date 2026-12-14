"""
花名册数据基础分析脚本
HR诊断官技能 - 核心分析模块

功能：
1. 数据加载与验证
2. 基础结构指标计算
3. 多维度分布分析
4. 子公司对比分析
5. 专业线分析（如有）

使用方法：
python scripts/analyze_roster.py <花名册路径> [--output <输出目录>]
"""

import pandas as pd
import argparse
import json
from pathlib import Path
from datetime import datetime

# ============================================================
# 一、配置
# ============================================================

# 花名册标准字段
REQUIRED_FIELDS = ['姓名', '公司', '部门', '职族', '职类', '职级', '等级',
                   '年龄', '司龄', '最高学历', '证书类型', '职称等级']

# 司龄分组
TENURE_BINS = [0, 1, 3, 5, 10, 15, 20, 100]
TENURE_LABELS = ['<1年', '1-3年', '3-5年', '5-10年', '10-15年', '15-20年', '20年+']

# 年龄分组
AGE_BINS = [20, 25, 30, 35, 40, 45, 50, 55, 60, 100]
AGE_LABELS = ['20-24', '25-29', '30-34', '35-39', '40-44', '45-49', '50-54', '55-59', '60+']

# 学历映射
EDU_LEVELS = ['博士', '硕士', '本科', '大专', '中专', '高中及以下']


# ============================================================
# 二、数据加载与验证
# ============================================================

def load_and_validate(filepath):
    """
    加载花名册数据并进行基础验证
    返回：(df, validation_report)
    """
    df = pd.read_excel(filepath)

    validation_report = {
        'total_rows': len(df),
        'total_columns': len(df.columns),
        'columns_found': list(df.columns),
        'columns_missing': [],
        'warnings': [],
        'errors': []
    }

    # 检查必填字段
    for field in REQUIRED_FIELDS:
        if field not in df.columns:
            validation_report['columns_missing'].append(field)
            validation_report['errors'].append(f"缺少必填字段: {field}")

    # 检查空值
    for field in df.columns:
        null_rate = df[field].isna().sum() / len(df) * 100
        if null_rate > 20:
            validation_report['warnings'].append(f"{field}空值率较高: {null_rate:.1f}%")

    # 数据类型检查
    if '年龄' in df.columns:
        age_outliers = df[(df['年龄'] < 18) | (df['年龄'] > 65)]
        if len(age_outliers) > 0:
            validation_report['warnings'].append(f"年龄异常值: {len(age_outliers)}条")

    if '司龄' in df.columns:
        tenure_outliers = df[df['司龄'] < 0]
        if len(tenure_outliers) > 0:
            validation_report['errors'].append(f"司龄不能为负: {len(tenure_outliers)}条")

    return df, validation_report


# ============================================================
# 三、基础指标计算
# ============================================================

def calc_basic_metrics(df):
    """计算基础结构指标"""
    total = len(df)

    metrics = {
        'total': total,
        'basic_stats': {
            '平均年龄': round(df['年龄'].mean(), 1),
            '年龄中位数': int(df['年龄'].median()),
            '年龄最小': int(df['年龄'].min()),
            '年龄最大': int(df['年龄'].max()),
            '平均司龄': round(df['司龄'].mean(), 1),
            '司龄中位数': round(df['司龄'].median(), 1),
            '司龄最小': round(df['司龄'].min(), 1),
            '司龄最大': round(df['司龄'].max(), 1),
        },
        'edu_stats': calc_edu_stats(df, total),
        'seq_stats': calc_seq_stats(df),
        'tenure_structure': calc_tenure_structure(df),
        'age_structure': calc_age_structure(df),
    }

    return metrics


def calc_edu_stats(df, total):
    """学历结构统计"""
    bachelor_plus = len(df[df['最高学历'].isin(['本科', '硕士', '博士'])])
    edu_dist = df['最高学历'].value_counts().to_dict()

    return {
        '本科及以上人数': bachelor_plus,
        '本科及以上占比': round(bachelor_plus / total * 100, 1),
        '学历分布': edu_dist,
    }


def calc_seq_stats(df):
    """职族分布统计"""
    seq_dist = df['职族'].value_counts().to_dict()

    # 各序列平均年龄/司龄
    seq_stats = df.groupby('职族').agg({
        '年龄': 'mean',
        '司龄': ['mean', 'count']
    }).round(1)
    seq_stats.columns = ['平均年龄', '平均司龄', '人数']

    return {
        '序列分布': seq_dist,
        '序列详情': seq_stats.to_dict('index'),
    }


def calc_tenure_structure(df):
    """司龄结构分析"""
    df['司龄段'] = pd.cut(df['司龄'], bins=TENURE_BINS, labels=TENURE_LABELS)
    tenure_dist = df['司龄段'].value_counts().sort_index()

    total = len(df)
    tenure_pct = (tenure_dist / total * 100).round(1)

    # 稳定性评估
    new_rate = tenure_pct.get('<1年', 0)
    stable_rate = tenure_pct.get('3-5年', 0) + tenure_pct.get('5-10年', 0)
    old_rate = tenure_pct.get('15年+', 0) + tenure_pct.get('20年+', 0)

    if stable_rate >= 40:
        structure_type = '纺锤型（理想）'
        risk_level = 'green'
    elif new_rate > 25:
        structure_type = '金字塔型'
        risk_level = 'yellow'
    elif old_rate > 20:
        structure_type = '倒金字塔型'
        risk_level = 'yellow'
    else:
        structure_type = '混合型'
        risk_level = 'neutral'

    return {
        '分布': tenure_dist.to_dict(),
        '占比': tenure_pct.to_dict(),
        '结构类型': structure_type,
        '风险等级': risk_level,
    }


def calc_age_structure(df):
    """年龄结构分析"""
    df['年龄段'] = pd.cut(df['年龄'], bins=AGE_BINS, labels=AGE_LABELS)
    age_dist = df['年龄段'].value_counts().sort_index()

    total = len(df)
    age_pct = (age_dist / total * 100).round(1)

    return {
        '分布': age_dist.to_dict(),
        '占比': age_pct.to_dict(),
    }


# ============================================================
# 四、子公司对比分析
# ============================================================

def calc_subsidiary_comparison(df):
    """子公司多维度对比"""
    comp_stats = df.groupby('公司').agg({
        '姓名': 'count',
        '年龄': ['mean', 'min', 'max'],
        '司龄': ['mean', 'median', 'min', 'max'],
    }).round(2)

    comp_stats.columns = ['人数', '平均年龄', '最小年龄', '最大年龄',
                         '平均司龄', '中位司龄', '最短司龄', '最长司龄']

    # 本科及以上占比
    bachelor_rate = df.groupby('公司').apply(
        lambda x: len(x[x['最高学历'].isin(['本科', '硕士', '博士'])]) / len(x) * 100
    ).round(1)

    # 序列分布
    seq_by_comp = pd.crosstab(df['公司'], df['职族'], margins=True)

    return {
        '基础指标': comp_stats.to_dict('index'),
        '本科及以上占比': bachelor_rate.to_dict(),
        '序列分布': seq_by_comp.to_dict(),
    }


# ============================================================
# 五、专业线分析（如有）
# ============================================================

def calc_professional_line(df):
    """专业线结构分析"""
    if '专业线' not in df.columns:
        return None

    labeled = df[df['专业线'].notna()]
    unlabeled = df[df['专业线'].isna()]

    pl_dist = labeled['专业线'].value_counts().to_dict()

    # 各专业线详细统计
    pl_stats = labeled.groupby('专业线').agg({
        '姓名': 'count',
        '年龄': ['mean', 'min', 'max'],
        '司龄': ['mean', 'median', 'min', 'max'],
    }).round(1)

    pl_stats.columns = ['人数', '平均年龄', '最年轻', '最年长',
                        '平均司龄', '中位司龄', '最短司龄', '最长司龄']

    # 未标注专业线的人员职类分布
    unlabeled_lei = unlabeled['职类'].value_counts().head(10).to_dict()

    return {
        '已标注人数': len(labeled),
        '未标注人数': len(unlabeled),
        '标注率': round(len(labeled) / len(df) * 100, 1),
        '分布': pl_dist,
        '详细统计': pl_stats.to_dict('index'),
        '未标注职类分布': unlabeled_lei,
    }


# ============================================================
# 六、职级结构分析
# ============================================================

def calc_level_structure(df):
    """职级结构分析（M/T/P分别）"""
    result = {}

    for seq in ['管理序列（M）', '技术序列（T）', '专业序列（P）']:
        seq_df = df[df['职族'] == seq]
        if len(seq_df) == 0:
            continue

        # 各职级人数和平均司龄
        level_stats = seq_df.groupby('职级').agg({
            '司龄': ['mean', 'count']
        }).round(2)

        if len(level_stats) > 0:
            level_stats.columns = ['平均司龄', '人数']
            result[seq] = {
                '总人数': len(seq_df),
                '职级分布': level_stats.to_dict('index'),
            }

    return result


# ============================================================
# 七、稳定性分析
# ============================================================

def calc_stability_metrics(df):
    """稳定性指标计算"""
    total = len(df)

    new_staff = df[df['司龄'] < 1]
    old_staff = df[df['司龄'] > 15]
    core_stable = df[(df['司龄'] >= 3) & (df['司龄'] <= 10)]

    # 按公司分组稳定性
    stability_by_comp = {}
    for comp in df['公司'].unique():
        comp_df = df[df['公司'] == comp]
        stability_by_comp[comp] = {
            '新员工占比': round(len(comp_df[comp_df['司龄'] < 1]) / len(comp_df) * 100, 1),
            '老员工占比': round(len(comp_df[comp_df['司龄'] > 15]) / len(comp_df) * 100, 1),
            '核心稳定期占比': round(len(comp_df[(comp_df['司龄'] >= 3) & (comp_df['司龄'] <= 10)]) / len(comp_df) * 100, 1),
        }

    return {
        '新员工(<1年)': {
            '人数': len(new_staff),
            '占比': round(len(new_staff) / total * 100, 1),
        },
        '老员工(>15年)': {
            '人数': len(old_staff),
            '占比': round(len(old_staff) / total * 100, 1),
        },
        '核心稳定期(3-10年)': {
            '人数': len(core_stable),
            '占比': round(len(core_stable) / total * 100, 1),
        },
        '各公司稳定性': stability_by_comp,
    }


# ============================================================
# 八、主函数
# ============================================================

def main():
    parser = argparse.ArgumentParser(description='HR花名册数据分析')
    parser.add_argument('input_file', help='花名册Excel文件路径')
    parser.add_argument('--output', '-o', default='./output', help='输出目录')
    args = parser.parse_args()

    print(f"📊 HR诊断官 - 花名册分析工具")
    print(f"=" * 50)

    # 1. 加载数据
    print(f"\n[1/6] 加载数据: {args.input_file}")
    df, validation = load_and_validate(args.input_file)

    if validation['errors']:
        print(f"\n⚠️ 数据验证发现错误:")
        for err in validation['errors']:
            print(f"   - {err}")
        return

    print(f"✅ 加载完成: {validation['total_rows']} 条记录")
    print(f"   字段: {len(validation['columns_found'])} 个")

    if validation['warnings']:
        print(f"\n⚠️ 警告:")
        for warn in validation['warnings']:
            print(f"   - {warn}")

    # 2. 计算基础指标
    print(f"\n[2/6] 计算基础结构指标...")
    metrics = calc_basic_metrics(df)
    print(f"   总人数: {metrics['total']}")
    print(f"   平均年龄: {metrics['basic_stats']['平均年龄']}岁")
    print(f"   平均司龄: {metrics['basic_stats']['平均司龄']}年")
    print(f"   本科及以上: {metrics['edu_stats']['本科及以上占比']}%")

    # 3. 子公司对比
    print(f"\n[3/6] 子公司对比分析...")
    sub_comp = calc_subsidiary_comparison(df)
    for comp, stats in sub_comp['基础指标'].items():
        print(f"   {comp}: {int(stats['人数'])}人, 平均{stats['平均年龄']}岁, 本科+{sub_comp['本科及以上占比'].get(comp, 0)}%")

    # 4. 专业线分析
    print(f"\n[4/6] 专业线分析...")
    pl_analysis = calc_professional_line(df)
    if pl_analysis:
        print(f"   已标注: {pl_analysis['标注率']}%")
        for pl, count in list(pl_analysis['分布'].items())[:5]:
            print(f"   - {pl}: {count}人")
    else:
        print(f"   ⚠️ 数据中无专业线字段")

    # 5. 职级结构
    print(f"\n[5/6] 职级结构分析...")
    level_struct = calc_level_structure(df)
    for seq, stats in level_struct.items():
        print(f"   {seq}: {stats['总人数']}人")
        for lv, lv_stats in list(stats['职级分布'].items())[:3]:
            print(f"      {lv}: {int(lv_stats['人数'])}人(司龄{lv_stats['平均司龄']}年)")

    # 6. 稳定性分析
    print(f"\n[6/6] 稳定性分析...")
    stability = calc_stability_metrics(df)
    print(f"   新员工(<1年): {stability['新员工(<1年)']['占比']}%")
    print(f"   核心稳定期(3-10年): {stability['核心稳定期(3-10年)']['占比']}%")
    print(f"   司龄结构: {metrics['tenure_structure']['结构类型']}")

    # 保存结果
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    report = {
        'generated_at': datetime.now().isoformat(),
        'input_file': args.input_file,
        'validation': validation,
        'metrics': metrics,
        'subsidiary_comparison': sub_comp,
        'professional_line': pl_analysis,
        'level_structure': level_struct,
        'stability': stability,
    }

    output_file = output_dir / 'analysis_report.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"\n{'=' * 50}")
    print(f"✅ 分析完成! 结果已保存至: {output_file}")
    print(f"\n📋 快速诊断结论:")
    print(f"   • 人才规模: {metrics['total']}人，平均{metrics['basic_stats']['平均年龄']}岁")
    print(f"   • 学历水平: 本科+占比{metrics['edu_stats']['本科及以上占比']}%")
    print(f"   • 司龄结构: {metrics['tenure_structure']['结构类型']}，{metrics['tenure_structure']['风险等级']}")


if __name__ == '__main__':
    main()
