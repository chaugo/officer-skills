# 财务官 Skill 体系

> 财务数字孪生技能群 · 三层架构 20 官
> 配套总纲：《财务官Skill体系框架_v1.0.md》（见包内根目录）

---

## 一、体系概览

财务官 Skill 体系 v1.0 参照 HR 官体系架构打造，基于 IMA 财务知识库实证校验，共 **20 个技能**：

| 层级 | 技能 | 职责 |
|------|------|------|
| 底座层 | CFO角色官 | CFO 数字孪生初始化底座：5 步引导式工作流，生成 9 个配置文件（USER.md / MEMORY.md / knowledge_base.md / rulers.txt / 5 条周期规则） |
| 调度层 | 财务运营官 | 7 大工作流（月度关账 / 预算 / 资金 / 税务 / 内控审计 / 经营分析 / 政策与数字化）编排 18 官执行 |
| 执行层 | 18 个财务官 | 按 4 条线分工，见下表 |

## 二、20 官清单

### 核心业务线（7 官）

| 技能目录名 | 中文名 | 核心职责 |
|------------|--------|----------|
| finance-accounting-officer | 财务核算官 | 会计核算/账务处理/三大表编制/合并报表 |
| finance-budget-officer | 预算管控官 | 全面预算/滚动预测/预算执行分析 |
| finance-treasury-officer | 资金调度官 | 现金流预测/资金池归集/融资安排/银企对账 |
| finance-cost-officer | 成本管控官 | 成本核算/标准成本/降本增效 |
| finance-tax-officer | 税务统筹官 | 纳税申报/税务筹划/税收优惠适配 |
| finance-analysis-officer | 财务分析官 | 经营分析/杜邦分解/同业对标/决策支持 |
| finance-asset-officer | 资产监管官 | 固定资产/无形资产/盘点/减值 |

### 风控合规线（3 官）

| 技能目录名 | 中文名 | 核心职责 |
|------------|--------|----------|
| fin-audit-officer | 内控审计官 | 内控制度/风险矩阵/内部审计/整改追踪 |
| fin-acc-compliance-officer | 会计合规官 | 会计准则合规/信息披露/关联交易 |
| fin-tax-compliance-officer | 税务合规官 | 税法合规/发票管理/转让定价/金税四期 |

### 决策支持线（3 官）

| 技能目录名 | 中文名 | 核心职责 |
|------------|--------|----------|
| fin-investment-officer | 投资决策官 | 项目评估/资本预算/并购估值 |
| fin-financing-officer | 融资规划官 | 融资方案/资本结构/WACC/评级维护 |
| fin-performance-eval-officer | 绩效评价官 | 经营业绩评价/责任中心/EVA考核 |

### 支撑赋能线（5 官）

| 技能目录名 | 中文名 | 核心职责 |
|------------|--------|----------|
| fin-data-officer | 财务数据官 | 财务数据治理/BI看板/数据质量 |
| fin-doc-officer | 财务文档官 | 凭证管理/制度文件/档案合规 |
| fin-report-officer | 财务汇报官 | 管理层报告/董事会材料/数据叙事 |
| fin-intelligence-officer | 财务资讯官 | 财税政策速递/准则变更/监管动态 |
| fin-process-officer | 财务流程官 | 流程优化/RPA/系统对接/自动化 |

### 底座层与调度层

| 技能目录名 | 中文名 |
|------------|--------|
| cfo-role-officer | CFO角色官 |
| finance-ops-officer | 财务运营官 |

## 三、包内清单

```
finance/
├── README.md                         ← 本文件
├── 财务官Skill体系框架_v1.0.md         ← 体系总纲（3层架构/18官设计/7大工作流/方法论/落地路线图）
└── 20 个技能目录                       ← 各含 SKILL.md 主文件
    ├── cfo-role-officer/
    ├── finance-ops-officer/
    ├── finance-accounting-officer/
    ├── finance-budget-officer/
    ├── finance-treasury-officer/
    ├── finance-cost-officer/
    ├── finance-tax-officer/
    ├── finance-analysis-officer/
    ├── finance-asset-officer/
    ├── fin-audit-officer/
    ├── fin-acc-compliance-officer/
    ├── fin-tax-compliance-officer/
    ├── fin-investment-officer/
    ├── fin-financing-officer/
    ├── fin-performance-eval-officer/
    ├── fin-data-officer/
    ├── fin-doc-officer/
    ├── fin-report-officer/
    ├── fin-intelligence-officer/
    └── fin-process-officer/
```

## 四、说明

1. 各技能 `SKILL.md` 均为自包含主文件：角色定位、速查卡、诊断路由、核心工作流、检查点、红线黑名单、跨官联动等核心结构完整，可独立阅读使用。
2. 体系方法论与 7 大调度工作流见《财务官Skill体系框架_v1.0.md》，可直接复用于财务数字化方案设计。
3. 税法类内容（税务统筹官/税务合规官等）含时效声明，引用口径截至 2026 年 6 月，使用前请按最新税法核对。

## 五、使用方式

1. **作为智能体技能启用**：将各技能目录复制到技能根目录（如 `~/.workbuddy/skills/`），重启应用后生效。
2. **作为知识资料研读**：直接阅读各 SKILL.md 与《财务官Skill体系框架_v1.0.md》。
