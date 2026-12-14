# 财务官 Skill 体系打包（2026-11-09）

> 财务数字孪生技能群 · 三层架构 20 官 · 从 2026-09-09 快照恢复
> 配套总纲：《财务官Skill体系框架_v1.0.md》（见包内根目录）

---

## 一、体系概览

财务官 Skill 体系 v1.0 参照 HR 官体系架构打造，基于 IMA 财务知识库（1154 个内容）实证校验，共 **20 个技能**：

| 层级 | 技能 | 职责 |
|------|------|------|
| 底座层 | CFO角色官 | CFO 数字孪生初始化底座：5 步引导式工作流，生成 9 个配置文件（USER.md / MEMORY.md / knowledge_base.md / rulers.txt / 5 条周期规则） |
| 调度层 | 财务运营官 | 7 大工作流（月度关账 / 预算 / 资金 / 税务 / 内控审计 / 经营分析 / 政策与数字化）编排 18 官执行 |
| 执行层 | 18 个财务官 | 按 4 条线分工，见下表 |

## 二、20 官清单

### 核心业务线（7 官）

| 技能目录名 | 中文名 | 核心职责 | Darwin 最终评分* | 版本来源 |
|------------|--------|----------|:---:|----------|
| finance-accounting-officer | 财务核算官 | 会计核算/账务处理/三大表编制/合并报表 | 84.8 | 部署版 |
| finance-budget-officer | 预算管控官 | 全面预算/滚动预测/预算执行分析 | 80.1 | 部署版 |
| finance-treasury-officer | 资金调度官 | 现金流预测/资金池归集/融资安排/银企对账 | 84.8 | 体系版+残片 |
| finance-cost-officer | 成本管控官 | 成本核算/标准成本/降本增效 | 80.6 | 部署版 |
| finance-tax-officer | 税务统筹官 | 纳税申报/税务筹划/税收优惠适配 | 83.7 | 部署版 |
| finance-analysis-officer | 财务分析官 | 经营分析/杜邦分解/同业对标/决策支持 | 88.5 | 体系版+残片 |
| finance-asset-officer | 资产监管官 | 固定资产/无形资产/盘点/减值 | 83.5 | 部署版 |

### 风控合规线（3 官）

| 技能目录名 | 中文名 | 核心职责 | Darwin 最终评分* | 版本来源 |
|------------|--------|----------|:---:|----------|
| fin-audit-officer | 内控审计官 | 内控制度/风险矩阵/内部审计/整改追踪 | 82.4 | 部署版 |
| fin-acc-compliance-officer | 会计合规官 | 会计准则合规/信息披露/关联交易 | 84.9 | 部署版 |
| fin-tax-compliance-officer | 税务合规官 | 税法合规/发票管理/转让定价/金税四期 | 81.1 | 部署版 |

### 决策支持线（3 官）

| 技能目录名 | 中文名 | 核心职责 | Darwin 最终评分* | 版本来源 |
|------------|--------|----------|:---:|----------|
| fin-investment-officer | 投资决策官 | 项目评估/资本预算/并购估值 | 85.6 | 部署版 |
| fin-financing-officer | 融资规划官 | 融资方案/资本结构/WACC/评级维护 | 84.9 | 部署版 |
| fin-performance-eval-officer | 绩效评价官 | 经营业绩评价/责任中心/EVA考核 | 85.5 | 部署版 |

### 支撑赋能线（5 官）

| 技能目录名 | 中文名 | 核心职责 | Darwin 最终评分* | 版本来源 |
|------------|--------|----------|:---:|----------|
| fin-data-officer | 财务数据官 | 财务数据治理/BI看板/数据质量 | 82.6 | 部署版 |
| fin-doc-officer | 财务文档官 | 凭证管理/制度文件/档案合规 | 83.7 | 体系版+残片 |
| fin-report-officer | 财务汇报官 | 管理层报告/董事会材料/数据叙事 | 82.7 | 部署版 |
| fin-intelligence-officer | 财务资讯官 | 财税政策速递/准则变更/监管动态 | 82.5 | 部署版 |
| fin-process-officer | 财务流程官 | 流程优化/RPA/系统对接/自动化 | 82.6 | 部署版 |

### 底座层与调度层

| 技能目录名 | 中文名 | Darwin 最终评分* | 版本来源 |
|------------|--------|:---:|----------|
| cfo-role-officer | CFO角色官 | 84.1 | 部署版 |
| finance-ops-officer | 财务运营官 | 84.1 | 部署版 |

\* Darwin 评分为 2026-06-28 达尔文优化（基线→R1失败模式编码→R1.5黑名单升级→R2检查点补全）后的最终记录，详见 `docs/财务官达尔文优化报告_20260628.docx`。

## 三、包内清单

```
财务官技能体系打包_20261109.zip
├── README.md                              ← 本文件
├── 财务官Skill体系框架_v1.0.md              ← 体系总纲（3层架构/18官设计/7大工作流/方法论/落地路线图）
├── cfo-role-officer/SKILL.md              ← 以下 20 个技能目录，各含 SKILL.md 主文件
├── finance-ops-officer/SKILL.md
├── finance-accounting-officer/SKILL.md
├── finance-budget-officer/SKILL.md
├── finance-treasury-officer/SKILL.md
├── finance-cost-officer/SKILL.md
├── finance-tax-officer/SKILL.md
├── finance-analysis-officer/SKILL.md
├── finance-asset-officer/SKILL.md
├── fin-audit-officer/SKILL.md
├── fin-acc-compliance-officer/SKILL.md
├── fin-tax-compliance-officer/SKILL.md
├── fin-investment-officer/SKILL.md
├── fin-financing-officer/SKILL.md
├── fin-performance-eval-officer/SKILL.md
├── fin-data-officer/SKILL.md
├── fin-doc-officer/SKILL.md
├── fin-report-officer/SKILL.md
├── fin-intelligence-officer/SKILL.md
├── fin-process-officer/SKILL.md
├── _recovery_fragments/                   ← 3 份部署版尾部残片（跨官联动表+References，供对照）
│   ├── fin-doc-officer__deployed-tail-L240-274.md
│   ├── finance-analysis-officer__deployed-tail-L480-509.md
│   └── finance-treasury-officer__deployed-tail-L465-495.md
└── docs/
    └── 财务官达尔文优化报告_20260628.docx    ← Darwin 优化历史报告
```

## 四、版本来源说明（重要）

原技能目录在 2026-09-09 之后已从系统中删除，本包内容恢复自当日留存的三组快照：

- **部署版**（17 个技能）：恢复自 2026-09-09 采集的已部署 SKILL.md 快照（即 Darwin 优化后的最终运行版），行号连续性校验 1→N 无缺口，可视为各技能的最后已知完整版本。
- **体系版+残片**（3 个技能：finance-treasury-officer / finance-analysis-officer / fin-doc-officer）：部署版快照仅存尾部片段（跨官联动与 References 部分），主文件采用更早采集的体系版本快照（v1.0 初版）补全；部署版尾部残片存于 `_recovery_fragments/` 供内容对照。

## 五、已知限制

1. **子文件未随快照留存**：快照仅含各技能 SKILL.md 主文件。各技能原有的 `references/`、`scripts/`、`assets/`、`test-prompts.json` 等子文件无法恢复，如需完整技能功能，须按 SKILL.md 中的 References 索引与资源文件索引章节重建子文件。
2. **已知子文件清单**（来自调度层加载快照，采样可能不全）：
   - cfo-role-officer：test-prompts.json、assets/template_spec.md、references/{api_reference, knowledge_base_template, user_md_template, memory_md_template, rulers_template}.md、references/rules/finance_tax_rules_template.txt、scripts/{example, health_check}.py
   - finance-accounting-officer：test-prompts.json
3. **3 个体系版技能**（见第四节）的正文结构可能与最终部署版存在差异，尾部残片可用于核对 References 与联动关系。
4. SKILL.md 均为自包含主文件：角色定位、TL;DR 速查卡、诊断路由、核心工作流、检查点、红线黑名单、跨官联动等核心结构完整，可独立阅读使用。
5. 税法类内容（税务统筹官/税务合规官等）含时效声明，引用口径截至 2026 年 6 月，使用前请按最新税法核对。

## 六、使用方式

1. **作为智能体技能启用**：将各技能目录复制到技能根目录（如 `C:\Users\<用户名>\.config\TeleAgent\skills\`），重启应用后生效。
2. **作为知识资料研读**：直接阅读各 SKILL.md 与《财务官Skill体系框架_v1.0.md》，18 官方法论体系与 7 大调度工作流可直接复用于财务数字化方案设计。
3. **重建完整技能**：以 SKILL.md 为骨架，按 References 索引补充 references/ 子文件后即可完整运行。

---
打包：星辰超级智能体（TeleAgent）| 2026-11-09 | 快照来源：E:\我的文件\TeleClaw\.temp\（extracted_read_snapshots / snapshots_v2 / skill_load_snapshots）
