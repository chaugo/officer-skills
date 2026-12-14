---
name: cfo-role-officer
description: >-
  CFO角色数字孪生底座构建工具，为财务管理者（CFO/财务总监/财务经理）搭建专属AI辅助工作环境。
  通过5步引导式工作流收集岗位信息，生成9个配置文件（USER.md/MEMORY.md/knowledge_base.md/
  rulers.txt/5条周期规则），经3个🔴检查点确认后写入，完成数字孪生初始化部署。
  当用户提到"初始化CFO数字孪生""配置CFO角色""搭建财务工作环境""CFO角色官""财务数字孪生"时触发。
  联动：hr-legal-compliance/hr-data-officer/hr-compensation-officer。
name_cn: CFO角色官
description_cn: CFO角色数字孪生底座构建工具，为财务管理者搭建AI辅助工作环境
metadata:
  version: 1.2.0
  author: TeleClaw
  triggers: "初始化CFO数字孪生, 配置CFO角色, 搭建财务工作环境, CFO角色官, 财务数字孪生, CFO配置"
---

# CFO角色官

为财务管理者搭建数字孪生工作环境——初始化配置文件体系，让AI能以该CFO的角色视角完成专业辅助。

## 初始化工作流

按以下步骤执行，严格按顺序推进。

### Step 1：收集基本信息

通过对话收集以下信息（使用question工具，每次不超过3个问题）。

**快捷路径**：如果用户在触发时已提供部分信息（如"我是XX公司CFO，分管预算和税务"），则跳过已提供的必填项，只收集缺失项。

**必填信息**：
- 姓名
- 邮箱账号（完整地址，格式验证：含@和域名）
- 单位全称
- 职务（如 CFO/财务总监/财务经理/财务主管）
- CFO角色类型（CFO/财务总监/财务经理/财务主管/会计主管，单选）
- 分管模块（从以下18项中多选，按4条线分组：
  - 核心业务线：核算/预算/资金/成本/税务/分析/资产
  - 风控合规线：内控审计/会计合规/税务合规
  - 决策支持线：投资决策/融资规划/绩效评价
  - 支撑赋能线：数据/文档/汇报/资讯/流程）
- 代管模块（同上多选，如无则跳过）

**可选信息**：
- 各模块负责人姓名
- 服务的业务单元
- 财务系统名称（如 SAP/Oracle/金蝶/用友/自有系统）
- ERP系统名称
- 银企直连银行列表
- 工作目录路径（默认询问）
- 报告存放目录
- IMA财务知识库ID（默认：CpJ3KdyhBKCzuwSMy1aPXnlOoCcCdvl21aoenaVYVYM=）

**目录路径解析**：
- 工作目录：
  1. 若用户指定 → 使用指定路径
  2. 若未指定 → 询问期望路径（如 `E:\财务工作`）
  3. 路径不存在 → 🔴 询问"目录不存在，是否创建？"
- 记忆根目录：
  1. 优先从环境变量 `TELEAGENT_CONFIG_DIR` 解析：`{TELEAGENT_CONFIG_DIR}/../memory/`
  2. 环境变量未设置 → 默认 `C:\Users\{当前用户}\.local\share\TeleAgent\memory\`
  3. 检测目录是否存在，向用户确认路径正确性
- .temp目录：`{工作目录}/.temp/`，不存在则自动创建

### Step 2：确认并展示收集信息

🔴 CP1：将收集到的所有信息整理为表格展示，必须等用户明确回复"确认"或修正后才进入Step3。

| 项目 | 值 | 来源 |
|------|-----|------|
| 姓名 | ... | 用户输入 |
| 邮箱 | ... | 用户输入 |
| 单位 | ... | 用户输入 |
| 职务 | ... | 用户输入 |
| CFO角色类型 | ... | 用户选择 |
| 分管模块 | ... | 用户选择 |
| 代管模块 | ... | 用户选择/跳过 |
| 财务系统 | ... | 用户输入/默认"自有系统" |
| ERP系统 | ... | 用户输入/默认无 |
| 工作目录 | ... | 用户指定/默认 |
| 记忆根目录 | ... | 环境变量/默认 |
| 报告存放目录 | ... | 用户指定/默认 |
| IMA知识库ID | ... | 默认/用户指定 |

用户确认后进入Step 3。用户修正则更新对应项后重新展示表格。

### Step 3：生成配置文件

按以下顺序读取模板文件并替换占位符后写入目标路径。

**占位符替换规则**（使用replaceAll）：

| 占位符 | 替换为 |
|--------|--------|
| `{{姓名}}` | 用户真实姓名 |
| `{{邮箱账号}}` | 完整邮箱 |
| `{{单位}}` | 单位全称 |
| `{{职务}}` | 职务 |
| `{{CFO角色类型}}` | 角色类型 |
| `{{分管模块}}` | 分管模块文本 |
| `{{模块1名称}}` | 第一个模块名 |
| `{{模块1}}` | 第一个模块简称 |
| `{{工作目录}}` | 工作目录路径 |
| `{{记忆根目录}}` | 记忆根目录路径 |
| `{{报告存放目录}}` | 报告目录路径 |
| `{{生成日期}}` | 当前日期 |
| `{{财务系统}}` | 财务系统名称 |
| `{{ERP系统}}` | ERP系统名称 |
| `{{IMA知识库ID}}` | IMA财务知识库ID |

**生成顺序**（严格按此顺序，每个文件执行：读取模板 → replaceAll替换 → 扫描残留占位符 → 🔴展示摘要等确认 → 写入）：

1. **USER.md** → 记忆根目录/USER.md
   - 模板：`references/user_md_template.md`
   - 替换所有 `{{...}}` 占位符
   - 特殊处理：`{{部门团队块}}`按实际模块数生成对应行（`- XX模块 负责人：XX`），模板中的行仅作示例
   - 🔴 CP2：写入前展示摘要，等用户确认

2. **MEMORY.md** → 记忆根目录/MEMORY.md
   - 模板：`references/memory_md_template.md`
   - 同上替换规则
   - 特殊处理：`{{部门团队块}}`同USER.md
   - 🔴 CP2：写入前展示摘要，等用户确认

3. **knowledge_base.md** → 记忆根目录/knowledge_base.md
   - 模板：`references/knowledge_base_template.md`
   - 同上替换规则
   - 🔴 CP2：写入前展示摘要，等用户确认

4. **rulers.txt** → 工作目录/rulers.txt
   - 模板：`references/rulers_template.md`
   - 替换规则同上
   - 特殊处理：`{{模块1}}`~`{{模块4}}`占位符块——按实际模块数生成行，模块>4个则新增行，<4个则删除多余行
   - 🔴 CP2：写入前展示摘要，等用户确认

5. **5个规则文件** → 工作目录/.temp/
   - 确保 `.temp` 目录存在
   - 依次处理：
     - `references/rules/finance_daily_rules_template.txt` → `.temp/finance_daily_rules.txt`
     - `references/rules/finance_tax_rules_template.txt` → `.temp/finance_tax_rules.txt`
     - `references/rules/finance_audit_rules_template.txt` → `.temp/finance_audit_rules.txt`
     - `references/rules/finance_policy_rules_template.txt` → `.temp/finance_policy_rules.txt`
     - `references/rules/finance_data_rules_template.txt` → `.temp/finance_data_rules.txt`
   - 替换所有 `{{...}}` 占位符
   - 每个文件替换后用正则 `\{\{.*?\}\}` 扫描，确保零残留
   - 🔴 CP2：5个文件全部替换完毕后统一展示摘要（合并为1次确认），等用户确认后批量写入

### Step 4：验证部署

🔴 CP3：逐文件验证完整性，全部通过才输出完成报告。

验证检查清单：
1. 读取记忆根目录，确认 USER.md / MEMORY.md / knowledge_base.md 均存在且非空
2. 读取工作目录，确认 rulers.txt 存在且非空
3. 读取 .temp 目录，确认5个规则文件均存在且非空
4. 对每个文件执行占位符残留扫描（正则 `\{\{.*?\}\}`），确认零残留

**验证失败处理**：
- 单文件缺失/为空 → 重新执行该文件的Step3写入流程后重新验证
- 占位符残留 → 补充替换后重新验证
- 3次重试仍失败 → 输出部分完成报告，标注失败文件和修复建议

### Step 5：输出部署完成报告

生成简洁的部署报告：

```
CFO角色数字孪生初始化完成

已生成文件：
├── {记忆根目录}/USER.md                    ← 用户身份与CFO规则
├── {记忆根目录}/MEMORY.md                   ← 长期记忆框架
├── {记忆根目录}/knowledge_base.md           ← 财务职能知识库（18官4线）
├── {工作目录}/rulers.txt                    ← 系统配置
└── {工作目录}/.temp/
    ├── finance_daily_rules.txt              ← 日度资金管理规则（资金头寸/银企对账）
    ├── finance_tax_rules.txt                ← 税务管理周期规则（月/季/年）
    ├── finance_audit_rules.txt              ← 内控审计周期规则（风险评估/整改/评价）
    ├── finance_policy_rules.txt             ← 财税政策监控规则（准则变更/政策影响）
    └── finance_data_rules.txt               ← 财务数据同步规则（BI/ERP/数据质量）

后续操作：
1. 在客户端「设置 → 技能设置」中更新技能列表
2. 新建对话，说"你是谁"验证身份识别
3. 根据需要编辑 .temp/ 下规则文件中的个性化配置

联动财务官技能：
- 日度资金 → 联动 资金调度官（🔖 finance_daily_rules.txt）
- 税务管理 → 联动 税务统筹官+税务合规官（🔖 finance_tax_rules.txt）
- 内控审计 → 联动 内控审计官+会计合规官（🔖 finance_audit_rules.txt）
- 政策监控 → 联动 财务资讯官（🔖 finance_policy_rules.txt）
- 数据同步 → 联动 财务数据官（🔖 finance_data_rules.txt）

与HR官跨域联动：
- 薪酬发放 → HR薪酬官 → 财务核算官
- 人力成本 → HR数据官 → 财务分析官
- 预算编制 → HR运营官 → 预算管控官
- 绩效奖金 → HR绩效官 → 绩效评价官
- 合规交叉 → HR合规官 → 税务合规官
```

## 资源文件索引

| 模板文件 | 输出目标 | 用途 |
|----------|---------|------|
| `references/user_md_template.md` | {记忆根目录}/USER.md | 用户身份与CFO专业规则 |
| `references/memory_md_template.md` | {记忆根目录}/MEMORY.md | 长期记忆框架（8大方法论章节） |
| `references/knowledge_base_template.md` | {记忆根目录}/knowledge_base.md | 财务职能知识库（18官4线索引表+详情） |
| `references/rulers_template.md` | {工作目录}/rulers.txt | 系统级完整配置（7章节） |
| `references/rules/finance_daily_rules_template.txt` | {工作目录}/.temp/finance_daily_rules.txt | 日度资金管理规则（头寸/对账/融资） |
| `references/rules/finance_tax_rules_template.txt` | {工作目录}/.temp/finance_tax_rules.txt | 税务管理周期规则（申报/预缴/汇算/检查） |
| `references/rules/finance_audit_rules_template.txt` | {工作目录}/.temp/finance_audit_rules.txt | 内控审计周期规则（评估/测试/审计/整改） |
| `references/rules/finance_policy_rules_template.txt` | {工作目录}/.temp/finance_policy_rules.txt | 财税政策监控规则（准则/政策/行业动态） |
| `references/rules/finance_data_rules_template.txt` | {工作目录}/.temp/finance_data_rules.txt | 财务数据同步规则（ERP/BI/数据质量） |

**读取时序**：按Step3生成顺序依次读取，不需要预加载全部模板。

## 个性化配置提醒

初始化完成后，告知用户以下可选的个性化配置：
1. **银企直连配置**：编辑 `.temp/finance_daily_rules.txt`，填入银行名称和对账频率
2. **税务申报日历**：编辑 `.temp/finance_tax_rules.txt`，调整各税种申报期限
3. **审计计划**：编辑 `.temp/finance_audit_rules.txt`，填入审计机构信息和审计范围
4. **政策信源**：编辑 `.temp/finance_policy_rules.txt`，补充关注的政策发布渠道
5. **数据源配置**：编辑 `.temp/finance_data_rules.txt`，填入ERP/BI系统模块URL
6. **方法论体系**：编辑 USER.md 中的"CFO专业方法论体系"章节，补充个人方法论
7. **风险库**：编辑 rulers.txt，补充企业专属风险项

## 🔴 反模式与黑名单（不要做什么）

| # | 反模式 | 为什么不要做 | 替代做法 |
|---|--------|-------------|---------|
| 1 | **直接覆写已有USER.md/MEMORY.md** | 用户可能已有精心维护的长期记忆，直接覆写会丢失历史数据 | 写入前必须读取现有文件内容，向用户展示差异，经确认后才写入 |
| 2 | **跳过Step2确认直接生成** | 信息收集错误会传播到全部9个文件，返工成本极高 | 🔴 STOP：Step2表格展示后必须等用户明确回复"确认"才进入Step3 |
| 3 | **跳过CP2分组确认直接写入** | 批量写入后发现问题需全部回滚，用户无法审核每组内容 | CP2按A/B/C三组分别确认，用户可在每组确认时审核修改 |
| 4 | **替换占位符时遗漏`{{...}}`** | 遗留占位符导致配置文件包含模板标记，运行时产生莫名错误 | 写入前用正则`\{\{.*?\}\}`扫描，确认零匹配后才写入 |
| 5 | **硬编码记忆根目录路径** | 不同用户/环境的路径不同，硬编码导致部署失败 | 运行时从`TELEAGENT_CONFIG_DIR`环境变量解析，不存在则询问用户 |
| 6 | **写入已有同名文件时不备份** | 覆盖破坏性操作无法恢复 | 遇到已存在文件时先创建`.bak`备份，再写入新内容 |
| 7 | **在非财务岗位场景触发** | 技术岗/HR岗用户误触发会生成无意义的财务配置 | Step1收集时若发现非财务岗位信息，提示用户确认是否继续 |
| 8 | **生成后不验证文件完整性** | 写入可能因权限/磁盘满等原因静默失败 | 🔴 STOP：Step4验证必须逐文件检查存在性，不通过则不输出完成报告 |
| 9 | **将银行账户/税务信息写入非加密文件** | 敏感数据明文存储违反合规要求 | rulers.txt和规则文件中的银行/税务占位符替换为脱敏标识，敏感数据仅存于USER.md |

## 失败模式与Fallback

| 触发条件 | 一线修复 | 仍失败兜底 |
|----------|---------|-----------|
| 记忆根目录写入失败（权限不足） | 提示用户以管理员身份运行或手动创建目录 | 将配置文件写入工作目录下`memory/`子目录作为降级路径 |
| 工作目录不存在 | 询问用户是否自动创建 | 提示用户手动创建后重试，暂停工作流 |
| .temp目录创建失败 | 尝试在工作目录下直接创建 | 将规则文件写入`references/rules/`下的已替换副本，标注"需手动移动到.temp/" |
| 占位符替换后残留`{{...}}` | 用正则扫描并补充遗漏替换 | 列出所有残留占位符让用户手动填写，标注为`[需手动填写]` |
| 模板文件读取失败（路径错误） | 检查文件是否存在，尝试相对路径 | 向用户报告缺失模板，从SKILL.md中描述的结构手动生成最简版本 |
| 用户中途取消 | 保留已完成文件，记录进度到`.temp/_init_progress.json` | 下次触发时读取进度文件，从未完成步骤继续 |
| 验证阶段文件缺失 | 重新执行该文件的写入步骤 | 标记该文件为"待修复"，在完成报告中标注，不阻塞其他文件 |
| 已有USER.md/MEMORY.md与模板字段冲突 | 展示差异对比，由用户选择保留/合并/覆盖 | 默认保留用户已有内容，模板新增字段追加到末尾 |
| CFO角色类型不明确 | 展示各角色类型适用场景，请用户选择 | 默认按财务经理初始化，后续可在USER.md中调整 |

## 🔴 检查点

- **🔴 CP1（Step2后）**：信息确认表格展示完毕，必须等用户回复"确认"或修正后才进入Step3
- **🔴 CP2（Step3，分3组确认）**：
  - A组：USER.md + MEMORY.md + knowledge_base.md（记忆根目录3文件）→ 替换完毕后统一展示摘要，等确认
  - B组：rulers.txt（工作目录1文件）→ 替换完毕后展示摘要，等确认
  - C组：5个规则文件（.temp目录5文件）→ 批量替换后统一展示摘要，等确认
  - 用户对任一组有修改意见 → 更新后重新展示该组，不阻塞其他组
- **🔴 CP3（Step4验证后）**：9个文件完整性验证通过才输出完成报告，不通过则进入修复流程

## 与财务官技能体系的关系

CFO角色官是财务官技能体系的**底座层**，提供角色身份和工作环境初始化。初始化完成后，后续财务任务由财务运营官调度各专项财务官执行。

**层级关系**：
```
CFO角色官（底座层）→ 生成身份+记忆+规则配置
  ↓ 联动调度
财务运营官（调度层）→ 7大工作流调度
  ↓ 执行
18个财务官技能（执行层）→ 各专项任务
```

**具体联动清单**（初始化部署报告中标注）：

| 任务规则 | 联动技能 | 触发场景 |
|----------|---------|---------|
| finance_daily_rules | 财务资金调度官 | 日度资金头寸/银企对账/融资窗口 |
| finance_tax_rules | 财务税务统筹官+税务合规官 | 税务申报/预缴/汇算清缴/检查 |
| finance_audit_rules | 内控审计官+会计合规官 | 风险评估/控制测试/内审/整改 |
| finance_policy_rules | 财务资讯官 | 准则变更/政策影响/行业动态 |
| finance_data_rules | 财务数据官 | ERP数据同步/BI看板/数据质量检测 |

### 初始化完成输出协议

角色官初始化完成后，输出handshake JSON移交调度权给运营官：

```json
{
  "source": "cfo-role-officer",
  "target": "finance-operations-officer",
  "type": "init_complete",
  "data": {
    "role_type": "CFO|财务总监|财务经理",
    "modules": ["核算","预算","税务",...],
    "config_files": ["USER.md","MEMORY.md","knowledge_base.md","rulers.txt","5 rules"],
    "cron_tasks": ["finance-daily 0 9 * * 1-5","finance-tax 0 9 1 *",...]
  },
  "status": "ready_for_dispatch"
}
```

CFO角色官不直接调度执行层技能——只提供身份上下文（USER.md/rulers.txt）和规则约束（5条规则文件），调度由财务运营官负责。

## A 快速上手示例

### 示例1：初始化CFO数字孪生

**输入**：
```
用户：初始化CFO数字孪生
我是XX集团CFO，邮箱zhangsan@xx.com，分管预算/资金/税务/分析
```

**输出**：
```
CFO数字孪生初始化（Step 1/5 → Step 5/5）：

Step 1：已收集信息 ✅
  姓名：张三 | 邮箱：zhangsan@xx.com | 职务：CFO
  分管：预算/资金/税务/分析 | 代管：无

Step 2：补充采集 ✅
  单位：XX集团有限公司 | 业务单元：全集团
  财务系统：SAP | ERP：SAP S/4HANA

Step 3：生成9个配置文件 ✅
  USER.md → 角色身份+分管模块+信息渠道
  MEMORY.md → 业务敏感数据+竞争格局
  knowledge_base.md → 财务知识体系映射
  rulers.txt → 核心规则约束
  5条周期规则 → 日/周/月/季/年频任务

Step 4：🔴STOP确认 ✅
  信息准确性确认 ✅ | 分管范围确认 ✅ | 规则确认 ✅

Step 5：初始化部署 ✅
  配置文件写入 → 定时任务注册 → 发handshake给财务运营官
  → CFO数字孪生就绪，可开始专业辅助
```

### 示例2：配置周期规则

**输入**：
```
用户：帮我配置日频和周频任务
每日：资金头寸监控
每周：税务申报检查
```

**输出**：
```
周期规则配置：
1. finance_daily_rules.json
   cron: "0 9 * * 1-5"（工作日9:00）
   触发：资金调度官(finance-treasury-officer)
   动作：生成日度头寸报告→推送CFO

2. finance_tax_rules.json
   cron: "0 9 * * 1"（周一9:00）
   触发：税务统筹官(finance-tax-officer)
   动作：检查本周申报截止日→推送提醒

配置写入 → 定时任务注册 → 即日起生效
```

### 示例3：18官调度链路验证

**输入**：
```
用户：帮我验证18官调度链路是否完整
```

**输出**：
```
18官调度链路验证报告：

🟢 finance_daily_rules.txt → 资金调度官(treasury) ✅ 链路完整
🟢 finance_tax_rules.txt → 税务统筹官+税务合规官 ✅ 链路完整
🟡 finance_audit_rules.txt → 内控审计官+会计合规官 ⚠️ 未引用: 会计合规官
🟢 finance_policy_rules.txt → 财务资讯官 ✅ 链路完整
🟢 finance_data_rules.txt → 财务数据官 ✅ 链路完整

knowledge_base.md 18官引用：17/18（缺失: fin-process-officer）

修复建议：
1. 编辑 finance_audit_rules.txt 补充 fin-acc-compliance-officer 引用
2. 编辑 knowledge_base.md 补充 财务流程官(finance-process-officer) 条目

→ 执行 health_check.py 可获取完整报告
```

## B 常见问题FAQ

| # | 问题 | 回答 |
|---|------|------|
| Q1 | CFO角色官和财务运营官什么关系？ | CFO角色官是底座层，负责身份初始化和规则配置；财务运营官是调度层，负责编排18官执行任务。角色官不直接调度执行层。 |
| Q2 | 初始化需要多久？ | 5步引导式工作流，如果用户提供信息充分，约15-30分钟完成。信息缺失时会逐项询问。 |
| Q3 | 9个配置文件是什么？ | USER.md(角色身份)、MEMORY.md(系统推断事实)、knowledge_base.md(知识映射)、rulers.txt(核心规则)、5条周期规则(日/周/月/季/年频任务配置)。 |
| Q4 | 已有HR角色官，还需要CFO角色官吗？ | 需要。两者是独立的数字孪生底座，分别服务HR COE和CFO，分管不同领域但可跨域联动（如薪酬成本→人工成本分析）。 |
| Q5 | 代管模块和分管模块有什么区别？ | 分管=核心职责范围（定期深度服务），代管=临时协助范围（基本监控+需要时触发）。代管模块的定时任务优先级低于分管模块。 |
| Q6 | 初始化后可以修改吗？ | 可以。随时告知需要更新的信息（如新增分管模块、更换财务系统等），角色官会更新对应配置文件并刷新定时任务。 |
| Q7 | 18官调度链路怎么验证？ | 运行 `python scripts/health_check.py <memory_dir> <work_dir>`，或直接说"验证18官调度链路"。系统会检查5条规则文件与18官的引用完整性、knowledge_base.md中的18官覆盖度，输出红/黄/绿分级报告。 |
| Q8 | 初始化到一半中断了怎么办？ | 角色官会在 `.temp/_init_progress.json` 中记录进度。下次触发初始化时自动读取进度文件，从断点步骤继续，已完成的文件不会重复生成。如需从头开始，删除该进度文件即可。 |
| Q9 | 公司没有所有18官对应的业务场景怎么办？ | 18官是完整体系参考，不需要全部启用。初始化时只选择分管/代管模块对应的官，未选的官在knowledge_base.md中标记为"待启用"即可。后续业务扩展时可增量添加。 |
| Q10 | 数字孪生的记忆会丢失吗？怎么备份？ | 记忆文件（USER.md/MEMORY.md/knowledge_base.md）存储在本地磁盘，不会自动丢失。建议定期备份：手动复制记忆根目录，或配置系统的周期性备份任务。角色官在覆盖写入前会自动创建`.bak`备份文件。 |

## C 能力边界

### 本技能擅长
- CFO数字孪生5步初始化部署
- 角色身份信息采集与配置文件生成
- 周期性任务规则设计与注册
- 18官调度架构配置

### 本技能不做什么
- **不执行具体财务任务**：核算/分析/预算/资金等由对应18官执行，本官仅配置身份和规则
- **不做调度编排**：18官的调度由财务运营官(finance-ops-officer)负责
- **不做数据分析**：财务指标分析由财务分析官(finance-analysis-officer)负责
- **不做合规审查**：制度合规由会计合规官(fin-acc-compliance-officer)负责
- **不读取业务系统数据**：数据采集由财务数据官(fin-data-officer)负责
- **不替代CFO做决策**：本官提供上下文支撑，决策权始终在人
