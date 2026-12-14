#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import importlib.util
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = BASE_DIR / 'scripts'
DEFAULT_OUTPUT = BASE_DIR / 'output'

REPORT_SCRIPTS = {
    'monthly_manpower': SCRIPTS_DIR / 'generate_monthly_manpower_report.py',
    'recruitment_review': SCRIPTS_DIR / 'generate_recruitment_review_report.py',
    'cost_analysis': SCRIPTS_DIR / 'generate_cost_analysis_report.py',
    'campus_recruitment': SCRIPTS_DIR / 'generate_campus_recruitment_report.py',
    'talent_review': SCRIPTS_DIR / 'generate_talent_review_report.py',
    'performance_review': SCRIPTS_DIR / 'generate_performance_review_report.py',
    'training_review': SCRIPTS_DIR / 'generate_training_review_report.py',
    'employee_satisfaction': SCRIPTS_DIR / 'generate_employee_satisfaction_report.py',
    'labor_compliance': SCRIPTS_DIR / 'generate_labor_compliance_report.py',
    'probation_review': SCRIPTS_DIR / 'generate_probation_review_report.py',
    'mobility_analysis': SCRIPTS_DIR / 'generate_mobility_analysis_report.py',
    'org_structure': SCRIPTS_DIR / 'generate_org_structure_report.py',
}

STYLE_ENABLED_REPORTS = set(REPORT_SCRIPTS.keys())


def load_module(script_path: Path, module_name: str):
    import sys
    scripts_dir = str(script_path.parent)
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    spec = importlib.util.spec_from_file_location(module_name, script_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f'无法加载脚本: {script_path}')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description='HR 汇报统一入口')
    parser.add_argument('--type', required=True, choices=sorted(REPORT_SCRIPTS.keys()), help='报表类型')
    parser.add_argument('--data', required=True, help='CSV/Excel 数据文件路径')
    parser.add_argument('--output', default=str(DEFAULT_OUTPUT), help='输出目录')
    parser.add_argument('--style', default='classic_business', help='风格：classic_business / consulting / executive_minimal / brand_custom')
    parser.add_argument('--brand-config', help='brand_custom 外部品牌配置 JSON 路径')
    args = parser.parse_args()

    script_path = REPORT_SCRIPTS[args.type]
    if not script_path.exists():
        raise FileNotFoundError(f'脚本不存在: {script_path}')

    module = load_module(script_path, f'hr_report_{args.type}')
    if not hasattr(module, 'main'):
        raise AttributeError(f'{script_path.name} 未暴露 main()')

    print(f'🚀 开始生成报表：{args.type}')

    import sys
    original_argv = sys.argv[:]
    try:
        sys.argv = [str(script_path), '--data', args.data, '--output', args.output]
        if args.type in STYLE_ENABLED_REPORTS:
            sys.argv += ['--style', args.style]
        # Always load brand config so logo paths are available for all styles
        brand_config = args.brand_config or str(BASE_DIR / 'brand_assets' / 'brand_config.json')
        if Path(brand_config).exists():
            sys.argv += ['--brand-config', brand_config]
        module.main()
    finally:
        sys.argv = original_argv


if __name__ == '__main__':
    main()
