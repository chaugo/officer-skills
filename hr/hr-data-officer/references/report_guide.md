---
AIGC:
  ContentProducer: '001191110102MAD55U9H0F10002'
  ContentPropagator: '001191110102MAD55U9H0F10002'
  Label: '1'
  ProduceID: '1ab18f1e-4947-4802-885f-1fad35e8ebe1'
  PropagateID: '1ab18f1e-4947-4802-885f-1fad35e8ebe1'
  ReservedCode1: '7ba5827e-3d10-4d40-95d7-02dc01104724'
  ReservedCode2: '7ba5827e-3d10-4d40-95d7-02dc01104724'
---

# HR数据报告输出指南

> 集成hr-presentation-officer技能，实现分析结果→商务级PPT一键输出

---

## §1 报告类型映射

| 分析场景 | --type 参数 | 页数 | 关键数据字段 |
|----------|------------|------|-------------|
| 月度人力状况 | `monthly_manpower` | 10页 | 总人数/入离职/人工成本/效率指标 |
| 招聘效率分析 | `recruitment_review` | 10页 | 漏斗转化/渠道贡献度/招聘成本 |
| 人力成本分析 | `cost_analysis` | 10页 | 人事费用率/劳动分配率/ROI |
| 校招/社招总结 | `campus_recruitment` | 标准版 | 渠道效果/录用质量/费用对比 |
| 人才盘点 | `talent_review` | 标准版 | 九宫格分布/能力结构/继任梯队 |
| 绩效复盘 | `performance_review` | 标准版 | 绩效分布/目标达成/问题诊断 |
| 培训效果评估 | `training_review` | 标准版 | 满意度/行为改变/ROI |
| 员工满意度 | `employee_satisfaction` | 标准版 | 维度得分/部门对比/行动建议 |
| 离职分析 | `mobility_analysis` | 标准版 | 离职率趋势/司龄分布/流向 |
| 试用期转正 | `probation_review` | 标准版 | 转正率/绩效分布/淘汰原因 |

---

## §2 风格选择指南

| --style | 风格 | 适用场景 | 特点 |
|---------|------|---------|------|
| `classic_business` | 经典商务风 | 月度经营汇报、常规汇报 | 深蓝稳重 |
| `consulting` | 咨询顾问风 | 专题汇报、管理层review | 结论先行+洞察框 |
| `executive_minimal` | 极简高管风 | 向老板简报、投资人汇报 | 大面积留白 |
| `brand_custom` | 品牌定制风 | 对外交付、品牌展示 | 自定义Logo+配色 |

对COE的默认推荐：
- 内部日常汇报 → `classic_business`
- 战略分析项目成果 → `consulting`（结论先行最匹配TDRP逻辑）
- 向CEO/董事会汇报 → `executive_minimal`

---

## §3 调用方式

### 3.1 命令行方式

```bash
python examples/hr-report-suite/main.py \
  --type <报表类型> \
  --data <数据文件.csv> \
  --output <输出目录> \
  --style <风格>
```

### 3.2 自然语言方式

直接用自然语言描述需求，AI会自动：
1. 识别分析场景
2. 匹配报表类型
3. 整理数据为所需格式
4. 生成PPT

示例：
- "帮我生成3月份的月度人力报表，用咨询顾问风"
- "做一份Q1招聘复盘PPT"
- "生成离职分析报告，极简高管风"

---

## §4 数据准备规范

### 4.1 通用数据格式

CSV文件，首行为字段名，建议包含：

**月度人力报表必须字段**：
- period（月份）, headcount（人数）, new_hires（入职）, departures（离职）, turnover_rate（离职率）, labor_cost（人工成本）, revenue（营收）

**招聘复盘必须字段**：
- channel（渠道）, applications（简历数）, interviews（面试数）, offers（录用数）, onboarded（到岗数）, cost（费用）

**离职分析必须字段**：
- month（月份）, department（部门）, departures（离职数）, headcount（总人数）, avg_tenure（平均司龄）, top_reason（主因）

### 4.2 数据质量检查

生成报告前必须验证：
- [ ] 无缺失关键字段
- [ ] 数值型字段类型正确（非文本）
- [ ] 离职率在合理范围（0-100%）
- [ ] 人数为正整数
- [ ] 时间格式统一（YYYY-MM或YYYY-MM-DD）

---

## §5 品牌定制

通过 `--brand-config` 传入JSON配置文件：

```json
{
  "label": "公司名",
  "brand_name": "XX公司HR数据中心",
  "brand_tagline": "数据驱动组织效能",
  "footer_text": "XX公司人力资源部",
  "primary": "#0E4888",
  "secondary": "#246EBA",
  "accent": "#1CAA78"
}
```