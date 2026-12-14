     1|# HR Report Suite
     2|
     3|第一版目标：交付可直接运行的 HR 汇报整套方案，覆盖多类 HR 商务版 PPT 自动生成。
     4|
     5|## 目录说明
     6|- template/：后续放 PPT 母版
     7|- brand_assets/：后续放 logo 与 colors.json
     8|- data/：Excel/CSV 数据模板与样例数据
     9|- output/：PPT 输出目录
    10|- docs/：字段说明、使用说明
    11|- scripts/：各类报告生成脚本
    12|- main.py：统一入口脚本
    13|
    14|## 当前可用能力
    15|- 月度人力报表：`monthly_manpower`
    16|- 招聘复盘：`recruitment_review`
    17|- 成本分析：`cost_analysis`
    18|- 校招/社招专项总结：`campus_recruitment`
    19|- 人才盘点：`talent_review`
    20|- 绩效复盘：`performance_review`
    21|- 培训效果复盘：`training_review`
    22|- 员工满意度分析：`employee_satisfaction`
    23|- 劳动合规年度报告：`labor_compliance`
    24|- 试用期员工转正分析：`probation_review`
    25|- 人员异动分析：`mobility_analysis`
    26|- 组织架构调整报告：`org_structure`
    27|- 以上类型均支持 CSV/Excel 输入并生成可编辑 PPT
    28|- 以上类型支持风格切换：`classic_business` / `consulting` / `executive_minimal` / `brand_custom`
    29|
    30|## 推荐统一命令
    31|```bash
    32|python3 examples/hr-report-suite/main.py --type monthly_manpower --data examples/hr-report-suite/data/sample_monthly_manpower.csv --output examples/hr-report-suite/output --style classic_business
    33|python3 examples/hr-report-suite/main.py --type employee_satisfaction --data examples/hr-report-suite/data/sample_employee_satisfaction.csv --output examples/hr-report-suite/output --style consulting
    34|python3 examples/hr-report-suite/main.py --type org_structure --data examples/hr-report-suite/data/sample_org_structure.csv --output examples/hr-report-suite/output --style executive_minimal
    35|python3 examples/hr-report-suite/main.py --type monthly_manpower --data examples/hr-report-suite/data/sample_monthly_manpower.csv --output examples/hr-report-suite/output --style brand_custom
python3 examples/hr-report-suite/main.py --type monthly_manpower --data examples/hr-report-suite/data/sample_monthly_manpower.csv --output examples/hr-report-suite/output --style brand_custom --brand-config examples/hr-report-suite/brand_assets/brand_config.json
    36|```
    37|
    38|## 样例数据
    39|- `data/sample_monthly_manpower.csv`
    40|- `data/sample_recruitment_review.csv`
    41|- `data/sample_cost_analysis.csv`
    42|- `data/sample_campus_recruitment.csv`
    43|- `data/sample_talent_review.csv`
    44|- `data/sample_performance_review.csv`
    45|- `data/sample_training_review.csv`
    46|- `data/sample_employee_satisfaction.csv`
    47|- `data/sample_labor_compliance.csv`
    48|- `data/sample_probation_review.csv`
    49|- `data/sample_mobility_analysis.csv`
    50|- `data/sample_org_structure.csv`
    51|
    52|## 已交付脚本
    53|- `scripts/generate_monthly_manpower_report.py`
    54|- `scripts/generate_recruitment_review_report.py`
    55|- `scripts/generate_cost_analysis_report.py`
    56|- `scripts/generate_campus_recruitment_report.py`
    57|- `scripts/generate_talent_review_report.py`
    58|- `scripts/generate_performance_review_report.py`
    59|- `scripts/generate_training_review_report.py`
    60|- `scripts/generate_employee_satisfaction_report.py`
    61|- `scripts/generate_labor_compliance_report.py`
    62|- `scripts/generate_probation_review_report.py`
    63|- `scripts/generate_mobility_analysis_report.py`
    64|- `scripts/generate_org_structure_report.py`
    65|- `scripts/hr_report_common.py`
    66|- `main.py`
    67|