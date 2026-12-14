---
slug: hr-role-officer
displayName: HR角色官
version: 1.2.0
summary: HR角色数字孪生底座构建工具，为HR管理者搭建AI辅助工作环境
description: >-
  HR角色数字孪生底座构建工具，为HR管理者（COE/HRD/HRBP）搭建专属AI辅助工作环境。
  通过5步引导式工作流收集岗位信息，生成9个配置文件（USER.md/MEMORY.md/knowledge_base.md/
  rulers.txt/5条周期规则），经3个🔴检查点确认后写入，完成数字孪生初始化部署。
  当用户提到"初始化HR数字孪生""配置HR角色""搭建HR工作环境""HR角色官"时触发。
  联动：hr-legal-compliance/hr-data-officer/hr-doc-officer。
tags: AI Agent, 工作流编排, 上下文管理, 记忆增强, HR
license: MIT
name: hr-role-officer
name_cn: HR角色官
description_cn: HR角色数字孪生底座构建工具，为HR管理者搭建AI辅助工作环境
create_source: super-agent-skill-creator
author: TeleClaw
triggers: "初始化HR数字孪生, 配置HR角色, 搭建HR工作环境, HR角色官, 数字孪生初始化, HR角色配置, 设置HR助手, HR环境配置, 新建HR工作空间, HR数字人, HR AI助手配置, 角色初始化, 人效框架, 穆胜方法论"
---

# HR角色官

为HR管理者搭建数字孪生工作环境——初始化配置文件体系，让AI能以该HR管理者的角色视角完成专业辅助。

## 适用范围与限制

**适用人群**：企业HR管理者（COE/HRD/HRBP/HR经理/HR专员）
**不适用**：非HR岗位（技术/财务/运营等）——误触发会生成无意义配置，Step1会校验并提示

**前置条件**：
- 已安装TeleAgent客户端
- 工作目录可读写
- 记忆根目录可写入（或可自动创建）

**已知限制**：
- 仅支持Windows系统（路径解析基于Windows）
- 每次初始化仅支持一个HR角色（多角色需分开工作目录）
- 生成5条cron规则需用户手动在scheduler中注册

## 快速示例

**输入**："帮我初始化HR数字孪生，我是集团人力COE，分管OD、TD、C&B"
**输出**：5步交互后生成9个配置文件，输出部署完成报告

**输入**："更新我的HR角色配置，新增代管员工关系模块"
**输出**：读取现有配置→展示修改差异→确认后更新USER.md/MEMORY.md/rulers.md

## 初始化工作流（WF1）

按以下步骤执行，严格按顺序推进。

### Step 1：收集基本信息

通过对话收集以下信息（使用question工具，每次不超过3个问题）。

**快捷路径**：如果用户在触发时已提供部分信息（如"我是XX公司HRD，分管OD和TD"），则跳过已提供的必填项，只收集缺失项。

**必填信息**：
- 姓名
- 邮箱账号（完整地址，格式验证：含@和域名）
- 邮箱前缀（@前部分，自动从邮箱提取）
- 单位全称
- 职务（如 集团人力COE/HRD/HRBP/HR经理）
- HR角色类型（COE/HRD/HRBP/HR经理/专员，单选）
- 分管模块（从以下8项中多选：OD/TD/C&B/绩效管理/招聘/L&D/ER/合规）
- 代管模块（同上多选，如无则跳过）

**可选信息**：
- 各模块负责人姓名
- 人才覆盖领域
- 服务业务单元
- HR系统名称（如 北森/SAP SF/Workday/自有系统）
- 工作目录路径（默认询问）
- 报告存放目录

**目录路径解析**：
- 工作目录：
  1. 若用户指定 → 使用指定路径
  2. 若未指定 → 询问期望路径（如 `E:\HR工作`）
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
| 邮箱前缀 | ... | 自动提取 |
| 单位 | ... | 用户输入 |
| 职务 | ... | 用户输入 |
| HR角色类型 | ... | 用户选择 |
| 分管模块 | ... | 用户选择 |
| 代管模块 | ... | 用户选择/跳过 |
| HR系统 | ... | 用户输入/默认"自有系统" |
| 工作目录 | ... | 用户指定/默认 |
| 记忆根目录 | ... | 环境变量/默认 |
| 报告存放目录 | ... | 用户指定/默认 |

用户确认后进入Step 3。用户修正则更新对应项后重新展示表格。

### Step 3：生成配置文件

按以下顺序读取模板文件并替换占位符后写入目标路径。

**占位符替换规则**（使用replaceAll）：

| 占位符 | 替换为 |
|--------|--------|
| `{{姓名}}` | 用户真实姓名 |
| `{{邮箱账号}}` | 完整邮箱 |
| `{{邮箱前缀}}` | @前部分 |
| `{{单位}}` | 单位全称 |
| `{{职务}}` | 职务 |
| `{{HR角色类型}}` | 角色类型 |
| `{{分管模块}}` | 分管模块文本 |
| `{{模块1名称}}` | 第一个模块名 |
| `{{模块1}}` | 第一个模块简称 |
| `{{工作目录}}` | 工作目录路径 |
| `{{记忆根目录}}` | 记忆根目录路径 |
| `{{报告存放目录}}` | 报告目录路径 |
| `{{素材暂存目录}}` | 素材暂存路径 |
| `{{生成日期}}` | 当前日期（格式YYYY-MM-DD） |
| `{{代管模块行}}` | 若有代管模块：`- 代管模块：{模块列表}`，若无则删除此行 |
| `{{部门团队块}}` | 按实际模块数生成行，每行格式：`- {模块名}模块 负责人：{负责人姓名或待补充}`，模块数=分管模块数+代管模块数 |
| `{{模块列表块}}` | 按实际模块数生成行，每行格式：`{模块N名称}: {模块N简称}`，模块数与rulers.txt中的模块对应 |

**模板读取策略**：
1. 优先读取 `references/` 目录下的模板文件
2. 若读取失败（文件不存在/路径错误/内容为空）→ 回退到本文件末尾的"内联模板"章节对应模板
3. 回退时在CP2确认中标注"⚠️ 使用内联模板（references模板缺失）"

**生成顺序**（严格按此顺序，每个文件执行：检测模板来源 → 读取模板 → replaceAll替换 → 扫描残留占位符 → 🔴展示摘要等确认 → 写入）：

1. **USER.md** → 记忆根目录/USER.md
   - 模板：`references/user_md_template.md`（缺失则用内联模板"USER.md 最简模板"）
   - 替换所有 `{{...}}` 占位符
   - 特殊处理：
     - `{{部门团队块}}`：按实际模块数生成，每行 `- {模块名}模块 负责人：{负责人姓名或"待补充"}`，模板中的示例行全部替换
     - `{{代管模块行}}`：有代管模块时生成 `- 代管模块：{模块列表}`，无代管模块时删除该行（不留空行）
   - 🔴 CP2：写入前展示摘要，等用户确认

2. **MEMORY.md** → 记忆根目录/MEMORY.md
   - 模板：`references/memory_md_template.md`（缺失则用内联模板"MEMORY.md 最简模板"）
   - 同上替换规则
   - 特殊处理：
     - `{{部门团队块}}`：同USER.md处理逻辑
     - `{{代管模块行}}`：同USER.md处理逻辑
   - 🔴 CP2：写入前展示摘要，等用户确认

3. **knowledge_base.md** → 记忆根目录/knowledge_base.md
   - 模板：`references/knowledge_base_template.md`（缺失则用内联模板"knowledge_base.md 最简模板"）
   - 同上替换规则
   - 特殊处理：根据用户分管模块，在内联模板的10个模块详情中仅保留用户分管/代管的模块，其余标记为"关联模块（非分管）"
   - 🔴 CP2：写入前展示摘要，等用户确认

4. **rulers.txt** → 工作目录/rulers.txt
   - 模板：`references/rulers_template.md`（缺失则用内联模板"rulers.txt 最简模板"）
   - 替换规则同上
   - 特殊处理：
     - `{{模块1}}`~`{{模块4}}`占位符块——按实际模块数生成行，模块>4个则新增行，<4个则删除多余行，行格式`- {{模块N名称}}`
     - `{{模块列表块}}`：按实际模块数生成，每行 `{模块N名称}: {模块N简称}`
   - 🔴 CP2：写入前展示摘要，等用户确认

5. **5个规则文件** → 工作目录/.temp/
   - 确保 `.temp` 目录存在（`mkdir -p`等效操作）
   - 依次处理（每个文件若references模板缺失则用内联模板对应"5个规则文件最简模板"）：
     - `references/rules/hr_mail_rules_template.txt` → `.temp/hr_mail_rules.txt`
     - `references/rules/hr_knowledge_scan_rules_template.txt` → `.temp/hr_knowledge_scan_rules.txt`
     - `references/rules/hr_data_sync_rules_template.txt` → `.temp/hr_data_sync_rules.txt`
     - `references/rules/hr_learning_rules_template.txt` → `.temp/hr_learning_rules.txt`
     - `references/rules/hr_compliance_rules_template.txt` → `.temp/hr_compliance_rules.txt`
   - 替换所有 `{{...}}` 占位符
   - 每个文件替换后用正则 `\{\{.*?\}\}` 扫描，确保零残留
   - 🔴 CP2：5个文件全部替换完毕后统一展示摘要（合并为1次确认，非逐文件确认），等用户确认后批量写入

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
HR角色数字孪生初始化完成

已生成文件：
├── {记忆根目录}/USER.md                    ← 用户身份与HR规则
├── {记忆根目录}/MEMORY.md                   ← 长期记忆框架
├── {记忆根目录}/knowledge_base.md           ← HR职能知识库（10模块）
├── {工作目录}/rulers.txt                    ← 系统配置
└── {工作目录}/.temp/
    ├── hr_mail_rules.txt                    ← HR工作邮箱整理规则
    ├── hr_knowledge_scan_rules.txt          ← HR知识扫描规则
    ├── hr_data_sync_rules.txt               ← HR数据同步规则
    ├── hr_learning_rules.txt                ← 学习追踪规则
    └── hr_compliance_rules.txt              ← HR合规巡检规则

后续操作：
1. 在客户端「设置 → 技能设置」中更新技能列表
2. 新建对话，说"你是谁"验证身份识别
3. 根据需要编辑 .temp/ 下规则文件中的个性化配置

联动HR官技能：
- 邮件整理 → 联动 hr-recruiting-officer（🔖 hr_mail_rules.txt 消费者：hr-mail，招聘邮件发送已内联入招聘官）
- 合规巡检 → 联动 hr-legal-compliance（🔖 hr_compliance_rules.txt 消费者：hr-legal-compliance）
- 数据分析 → 联动 hr-data-officer（🔖 hr_data_sync_rules.txt 消费者：hr-data-officer）
- 文档输出 → 联动 hr-doc-officer（🔖 hr_knowledge_scan_rules.txt 消费者：hr-doc-officer）
- 学习追踪 → 联动 hr-learning-officer（🔖 hr_learning_rules.txt 消费者：hr-learning-officer + hr_compliance_rules.txt 消费者：hr-legal-compliance）
```

## 资源文件索引

| 模板文件 | 输出目标 | 用途 |
|----------|---------|------|
| `references/user_md_template.md` | {记忆根目录}/USER.md | 用户身份与HR专业规则 |
| `references/memory_md_template.md` | {记忆根目录}/MEMORY.md | 长期记忆框架（5个知识章节） |
| `references/knowledge_base_template.md` | {记忆根目录}/knowledge_base.md | HR职能知识库（10模块索引表+模块详情） |
| `references/rulers_template.md` | {工作目录}/rulers.txt | 系统级完整配置（7章节） |
| `references/rules/hr_mail_rules_template.txt` | {工作目录}/.temp/hr_mail_rules.txt | HR工作邮箱整理规则（5部分） |
| `references/rules/hr_knowledge_scan_rules_template.txt` | {工作目录}/.temp/hr_knowledge_scan_rules.txt | HR知识扫描规则（7章节） |
| `references/rules/hr_data_sync_rules_template.txt` | {工作目录}/.temp/hr_data_sync_rules.txt | HR数据同步规则（4项数据） |
| `references/rules/hr_learning_rules_template.txt` | {工作目录}/.temp/hr_learning_rules.txt | 学习追踪规则（3维度） |
| `references/rules/hr_compliance_rules_template.txt` | {工作目录}/.temp/hr_compliance_rules.txt | 合规巡检规则（6大范围+4级风险） |

**读取时序**：按Step3生成顺序依次读取，不需要预加载全部模板。

## 个性化配置提醒

初始化完成后，告知用户以下可选的个性化配置：
1. **HR系统地址**：编辑 `.temp/hr_data_sync_rules.txt`，填入实际HR系统模块URL
2. **知识扫描目录**：编辑 `.temp/hr_knowledge_scan_rules.txt`，调整扫描的本地目录
3. **合规风险库**：编辑 `.temp/hr_compliance_rules.txt`，补充企业专属合规项
4. **方法论体系**：编辑 USER.md 中的"HR专业方法论体系"章节，补充个人方法论
5. **报告风格**：编辑 USER.md 中的"工作流与记忆规范"章节

## FAQ

| # | 问题 | 答案 |
|---|------|------|
| 1 | 已有USER.md会被覆盖吗？ | 不会。写入前读取现有文件→展示差异→用户选择保留/合并/覆盖 |
| 2 | 能不能只更新部分配置？ | 可以。触发时说"更新XX配置"，使用WF2配置更新工作流，仅修改变更项 |
| 3 | 不是HR岗位能用吗？ | 不建议。Step1校验到非HR信息会提示确认，默认不继续 |
| 4 | 初始化要多久？ | 5步交互约5-10分钟（含3次确认等待），纯生成<1分钟 |
| 5 | cron任务自动注册吗？ | 不自动。生成规则文件后需用户在scheduler中手动注册 |
| 6 | 支持Mac/Linux吗？ | 当前仅支持Windows路径格式，Mac/Linux需手动调整路径 |
| 7 | 初始化中途取消怎么办？ | 进度保存到`.temp/_init_progress.json`，下次触发自动续接 |
| 8 | 模板文件找不到怎么办？ | 见下方"内联模板"章节，可从SKILL.md直接生成最简版本 |

## 🔴 反例与黑名单（不要做什么）

| # | 反模式 | 为什么不要做 | 替代做法 |
|---|--------|-------------|---------|
| 1 | **直接覆写已有USER.md/MEMORY.md** | 用户可能已有精心维护的长期记忆，直接覆写会丢失历史数据 | 写入前必须读取现有文件内容，向用户展示差异，经确认后才写入 |
| 2 | **跳过Step2确认直接生成** | 信息收集错误会传播到全部9个文件，返工成本极高 | 🔴 STOP：Step2表格展示后必须等用户明确回复"确认"才进入Step3 |
| 3 | **跳过CP2分组确认直接写入** | 批量写入后发现问题需全部回滚，用户无法审核每组内容 | CP2按A/B/C三组分别确认，用户可在每组确认时审核修改 |
| 4 | **替换占位符时遗漏`{{...}}`** | 遗留占位符导致配置文件包含模板标记，运行时产生莫名错误 | 写入前用正则`\\{\\{.*?\\}\\}`扫描，确认零匹配后才写入 |
| 5 | **硬编码记忆根目录路径** | 不同用户/环境的路径不同，硬编码导致部署失败 | 运行时从`TELEAGENT_CONFIG_DIR`环境变量解析，不存在则询问用户 |
| 6 | **写入已有同名文件时不备份** | 覆盖破坏性操作无法恢复 | 遇到已存在文件时先创建`.bak`备份，再写入新内容 |
| 7 | **在非HR岗位场景触发** | 技术岗/财务岗用户误触发会生成无意义的HR配置 | Step1收集时若发现非HR岗位信息，提示用户确认是否继续 |
| 8 | **生成后不验证文件完整性** | 写入可能因权限/磁盘满等原因静默失败 | 🔴 STOP：Step4验证必须逐文件检查存在性，不通过则不输出完成报告 |
| 9 | **将薪酬/个人信息写入非加密文件** | 敏感数据明文存储违反PIPL合规 | rulers.txt和规则文件中的薪酬/个人信息相关占位符替换为脱敏标识，敏感数据仅存于USER.md |

## 失败模式与Fallback

| 触发条件 | 一线修复 | 仍失败兜底 |
|----------|---------|-----------|
| 记忆根目录写入失败（权限不足） | 提示用户以管理员身份运行或手动创建目录 | 将配置文件写入工作目录下`memory/`子目录作为降级路径 |
| 工作目录不存在 | 询问用户是否自动创建 `mkdir -p` | 提示用户手动创建后重试，暂停工作流 |
| .temp目录创建失败 | 尝试在工作目录下直接创建 | 将规则文件写入`references/rules/`下的已替换副本，标注"需手动移动到.temp/" |
| 占位符替换后残留`{{...}}` | 用正则扫描并补充遗漏替换 | 列出所有残留占位符让用户手动填写，标注为`[需手动填写]` |
| 模板文件读取失败（路径错误） | 检查文件是否存在，尝试相对路径 | 向用户报告缺失模板，从SKILL.md中描述的结构手动生成最简版本 |
| 用户中途取消 | 保留已完成文件，记录进度到`.temp/_init_progress.json` | 下次触发时读取进度文件，从未完成步骤继续 |
| 验证阶段文件缺失 | 重新执行该文件的写入步骤 | 标记该文件为"待修复"，在完成报告中标注，不阻塞其他文件 |
| 已有USER.md/MEMORY.md与模板字段冲突 | 展示差异对比（已有内容 vs 模板内容），由用户选择保留/合并/覆盖 | 默认保留用户已有内容，模板新增字段追加到末尾 |
| 用户HR角色类型不明确（如"负责人力"未指定COE/HRD/HRBP） | 展示3种角色类型的适用场景说明，请用户选择 | 默认按HRBP初始化，后续可在USER.md中调整 |

## 🔴 检查点

- **🔴 CP1（Step2后）**：信息确认表格展示完毕，必须等用户回复"确认"或修正后才进入Step3
- **🔴 CP2（Step3，分3组确认）**：
  - A组：USER.md + MEMORY.md + knowledge_base.md（记忆根目录3文件）→ 替换完毕后统一展示摘要，等确认
  - B组：rulers.txt（工作目录1文件）→ 替换完毕后展示摘要，等确认
  - C组：5个规则文件（.temp目录5文件）→ 批量替换后统一展示摘要，等确认
  - 用户对任一组有修改意见 → 更新后重新展示该组，不阻塞其他组
- **🔴 CP3（Step4验证后）**：9个文件完整性验证通过才输出完成报告，不通过则进入修复流程

## 与HR官技能体系的关系

HR角色官是HR官技能体系的**底座层**，提供角色身份和工作环境初始化。初始化完成后，后续HR任务由HR运营官调度各专项HR官执行。

**层级关系**：
```
HR角色官（底座层）→ 生成身份+记忆+规则配置
  ↓ 联动调度
HR运营官（调度层）→ 7大工作流调度
  ↓ 执行
26个HR官技能（执行层）→ 各专项任务
```

**具体联动清单**（初始化部署报告中标注）：

| 任务规则 | 联动技能 | 触发场景 |
|----------|---------|---------|
| hr_mail_rules | hr-recruiting-officer | 邮件整理中识别到招聘邮件需发送面试邀请/录用通知（招聘邮件已内联入招聘官） |
| hr_compliance_rules | hr-legal-compliance | 合规巡检发现劳动法风险项需专业条款审查 |
| hr_data_sync_rules | hr-data-officer | HR数据同步后需进行人才数据分析或报表生成 |
| hr_knowledge_scan_rules | hr-doc-officer | 知识扫描后需将制度文件输出为规范化DOCX |
| hr_learning_rules | hr-learning-officer | 学习追踪后需生成知识卡片或培训ROI报告 |

### 初始化完成输出协议

角色官初始化完成后，输出handshake JSON移交调度权给运营官：

```json
{
  "source": "hr-role-officer",
  "target": "hr-operations-team",
  "type": "init_complete",
  "data": {
    "role_type": "COE|HRD|HRBP",
    "modules": ["OD","TD","C&B",...],
    "config_files": ["USER.md","MEMORY.md","knowledge_base.md","rulers.txt","5 cron rules"],
    "cron_tasks": ["hr-mail 0 9 * * 1-5","hr-knowledge 0 9 * * 1",...]
  },
  "status": "ready_for_dispatch"
}
```

HR角色官不直接调度执行层技能——只提供身份上下文（USER.md/rukers.txt）和规则约束（5条规则文件），调度由HR运营官负责。

## 配置更新工作流（WF2）

当用户说"更新HR角色配置""新增XX模块""修改分管范围"时触发，跳过WF1的Step1收集和Step2确认，直接进入增量修改。

### Step 1：读取现有配置

1. 读取记忆根目录/USER.md → 提取当前分管模块、代管模块、职务等关键字段
2. 读取记忆根目录/MEMORY.md → 提取当前联动技能列表
3. 读取工作目录/rulers.txt → 提取当前模块列表和cron规则路径

### Step 2：确认修改范围

🔴 UPD-CP1：展示修改前后对比表，等用户确认。

| 配置项 | 当前值 | 修改为 | 影响文件 |
|--------|--------|--------|---------|
| 代管模块 | ER | ER, L&D | USER.md, MEMORY.md, rulers.txt, knowledge_base.md |

用户确认后进入Step3。用户修正则更新对应项后重新展示。

### Step 3：增量更新文件

按影响范围逐一更新，每个文件更新后用正则 `\{\{.*?\}\}` 扫描确认无残留占位符。

1. **USER.md** → 增量修改：仅更新变更的字段行，保留其余内容不变
2. **MEMORY.md** → 增量修改：同步更新联动技能列表
3. **knowledge_base.md** → 增量修改：新增模块则追加模块详情，删除模块则标注"已移除"
4. **rulers.txt** → 增量修改：更新模块列表块

🔴 UPD-CP2：4个文件全部更新后统一展示变更摘要，等用户确认后写入。

写入规则：
- 遇已存在文件先创建 `.bak` 备份
- 不涉及的文件不修改

### Step 4：验证更新

🔴 UPD-CP3：验证更新后的文件与修改范围一致，无遗漏无多余变更。

### Step 5：输出更新报告

```
HR角色配置更新完成

变更内容：
- 代管模块：ER → ER, L&D（新增L&D）
- 影响文件：USER.md, MEMORY.md, knowledge_base.md, rulers.txt

已更新文件：
├── {记忆根目录}/USER.md                    ← 已更新代管模块字段
├── {记忆根目录}/MEMORY.md                   ← 已更新联动技能列表
├── {记忆根目录}/knowledge_base.md           ← 已新增L&D模块详情
└── {工作目录}/rulers.txt                    ← 已更新模块列表

提醒：若L&D模块需配置定时任务，请编辑 hr_learning_rules.txt 后在scheduler中注册
```

## 内联模板（Fallback用）

当 `references/` 目录下模板文件缺失时，使用以下最简模板生成配置文件。优先使用 `references/` 模板，仅当读取失败时回退到此。

### USER.md 最简模板

```markdown
---
AIGC:
  ContentProducer: '001191110102MAD55U9H0F10002'
  ContentPropagator: '001191110102MAD55U9H0F10002'
  Label: '1'
  ProduceID: '52735be5-0e4a-4b70-8cef-652187449248'
  PropagateID: '52735be5-0e4a-4b70-8cef-652187449248'
  ReservedCode1: '7a5bba17-1047-4a99-963b-cbb6522ee65d'
  ReservedCode2: '7a5bba17-1047-4a99-963b-cbb6522ee65d'
---

## 用户身份
- 姓名：{{姓名}}
- 邮箱账号：{{邮箱账号}}
- 所属单位：{{单位}}

## 岗位与分管范围
- 职务：{{职务}}
- HR角色类型：{{HR角色类型}}
- 分管模块：{{分管模块}}
{{代管模块行}}

## 部门核心团队
{{部门团队块}}

## 工作目录
- 工作目录：{{工作目录}}
- 报告存放目录：{{报告存放目录}}
- 素材暂存目录：{{素材暂存目录}}

## 信息获取渠道
- 定期获取：工作邮箱整理、HR系统数据同步、本地目录扫描
- 需用户补充：高管会/党委会口头部署、领导直接电话/当面口头部署

## 核心技能与工具链
- 办公软件：Microsoft Office (Word/Excel/PPT)
- HR系统：待配置
- 通讯工具：企业微信/钉钉/飞书
- 文件格式：Word (.docx)、Excel (.xlsx)、PowerPoint (.pptx)、PDF (.pdf)

## HR专业方法论体系
- 组织诊断：杨三角·员工能力/思维/治理
- 人效管理：House模型(HE=DT×CRH)、三明治模型、MOS模型、Fish区域定位、人效战略地图6步法、人效矩阵2.0、MPU计量、瀑布式人才规划法、PHDM商业计划书模型
- 人才评估：九宫格、T型人才、冰山模型
- 绩效管理：六步循环、PBC绩效承诺、人效矩阵2.0指标选择工具
- 薪酬激励：345薪酬、宽带薪酬、加薪矩阵、CRH弹性诊断、人效包干
- 培训发展：721法则、柯氏四级评估
- 招聘选人：OBER提问法则、STAR深度追问
- 文化建设：上中下三路法
- 教练赋能：PHDM商业计划书追问法、ORACLE模型、GROW模型

## 安全边界与规则
- 可读写目录：{{工作目录}}
- 敏感数据处理：薪酬数据、个人信息等敏感内容仅限授权范围内处理
- 需用户手动确认：对外发送/提交操作、薪酬调整操作、劳动合同修改、个人信息操作

## 周期性任务
- 每日工作邮箱整理：cron 0 9 * * 1-5
- 每周HR知识扫描：cron 0 9 * * 1
- 每周HR数据同步：cron 30 9 * * 1
- 每周学习追踪：cron 0 17 * * 2
- 每周合规巡检：cron 0 17 * * 5

## 称呼偏好
- 在任务报告及对话中称呼为"主人"

## 工作习惯
- 任务完成后及时清理临时文件
- 中间文件统一存放在.temp/子目录
- 最终交付物才放在工作目录根
```

### MEMORY.md 最简模板

```markdown
## 身份与职责
- {{职务}}，{{分管模块}}
- 核心技能：HR官3层架构（底座层HR角色官、调度层HR运营官、执行层HR官技能）

## 工作方法与规范
- 回复风格：有框架、有依据、有动作
- 思维方法：数据先行，用矛盾论、实践论分析问题
- AI协作：输入素材输出可直接用的东西

## 工具与技能
- 本地工具：PaddleOCR
- 协作工具：企业邮箱、企微Webhook
- 安全边界：可读写目录{{工作目录}}

## 工作流与质量保障
- 定时任务与工作流：TeleAgent scheduler已启用
- 邮箱整理：每日工作日9:00
- HR知识扫描：每周一9:00
- HR数据同步：每周一9:30
- 学习追踪：每周二17:00
- 合规巡检：每周五17:00

## 联动HR官技能
- 邮件整理 → hr-mail
- 合规巡检 → hr-legal-compliance
- 数据分析 → hr-data-officer
- 文档输出 → hr-doc-officer
- 学习追踪 → hr-learning-officer

## 信息获取渠道
- 定期获取：工作邮箱整理、HR系统数据同步、本地目录扫描
- 需主人补充：高管会/党委会口头部署、领导直接部署

## 生成日期
- {{生成日期}}
```

### knowledge_base.md 最简模板

```markdown
# HR职能知识库

## 模块索引表

| # | 模块名称 | 简称 | 关联方法论 | 关联HR官技能 |
|---|---------|------|-----------|-------------|
| 1 | 组织发展 | OD | 杨三角、V模型、六盒子 | hr-org-officer |
| 2 | 人才发展 | TD | 差距缩小器、3P1F、5B策略 | hr-talent-officer |
| 3 | 人效管理 | HE | House模型、MOS模型、三明治模型、Fish区域、人效战略地图、人效矩阵2.0、瀑布式人才规划法 | hr-diagnostician, hr-compensation-officer, hr-org-officer |
| 4 | 薪酬管理 | C&B | 宽带薪酬、要素计点法、345薪酬、CRH弹性诊断、人效包干 | hr-compensation-officer |
| 5 | 绩效管理 | PM | 六步循环、PBC、九宫格、人效矩阵2.0指标选择工具 | hr-performance-officer |
| 6 | 招聘管理 | REC | 冰山模型、OBER、STAR | hr-recruiting-officer, hr-screening-officer, hr-selection-officer |
| 7 | 学习发展 | L&D | 721法则、柯氏四级、训战方法论 | hr-learning-officer, hr-internal-trainer |
| 8 | 员工关系 | ER | eNPS、EAP、申诉调解 | hr-employee-relations-officer |
| 9 | 合规管理 | COM | 121项用工风险库、劳动法合规 | hr-legal-compliance |
| 10 | 数据分析 | DA | 人才分析、HR量化管理、HED人效仪表盘 | hr-data-officer |
| 11 | 文档管理 | DOC | 制度规范、泳道图 | hr-doc-officer |
| 12 | 教练赋能 | COA | PHDM商业计划书模型、ORACLE、GROW | hr-coaching-officer |

## 模块详情

### 1. 组织发展（OD）
- 核心能力：组织诊断、架构设计、文化塑造
- 方法论：杨三角（员工能力·思维·治理）、V模型、六盒子
- 方法论(穆胜)：House模型(专业体系静态结构)、三明治模型(价值观→规则→知识)、MOS模型(政策选择标准)、Fish区域定位、人效战略地图6步法
- 联动技能：hr-org-officer

### 2. 人才发展（TD）
- 核心能力：人才盘点、培训设计、领导力发展
- 方法论：差距缩小器、5B策略、3P1F
- 方法论(穆胜)：瀑布式人才规划法(Buy→Build→Bind三层节奏)、MPU计量法、核心人才仓管理
- 联动技能：hr-talent-officer

### 3. 人效管理（HE）
- 核心能力：人效诊断、人效战略定位、人效指标设计、人效包干、动态管控
- 方法论(穆胜)：House模型(HE=DT×CRH)、三明治模型、MOS模型、Fish区域、人效战略地图6步法、人效矩阵2.0(MPU计量+四分层+House三层校验)、双杀效应预警、HEA三因子分解、人效包干计算
- 联动技能：hr-diagnostician(诊断+双杀检测+HEA分解), hr-compensation-officer(CRH+人效包干WF10), hr-org-officer(Fish+战略地图), hr-data-officer(HED仪表盘)

### 4. 薪酬管理（C&B）
- 核心能力：薪酬诊断、岗位价值评估、薪酬方案设计
- 方法论：宽带薪酬5步法、要素计点法4维度、345薪酬
- 方法论(穆胜)：CRH弹性诊断与释放、人效包干计算、预算三次分配法、守恒原则
- 联动技能：hr-compensation-officer

### 5. 绩效管理（PM）
- 核心能力：绩效工具选型、指标设计、结果应用
- 方法论：六步循环、PBC绩效承诺、九宫格
- 方法论(穆胜)：人效矩阵2.0指标选择工具(MPU计量+四分层+House三层校验+5S校验)、CRH挂钩浮动薪酬兑现率矩阵
- 联动技能：hr-performance-officer

### 6. 招聘管理（REC）
- 核心能力：寻访、筛选、面试、决策
- 方法论：冰山模型、OBER提问、STAR追问
- 联动技能：hr-recruiting-officer, hr-screening-officer, hr-selection-officer

### 7. 学习发展（L&D）
- 核心能力：知识卡片、培训ROI、体系升级
- 方法论：721法则、柯氏四级评估、训战方法论
- 联动技能：hr-learning-officer, hr-internal-trainer

### 8. 员工关系（ER）
- 核心能力：满意度管理、争议预防、离职管理
- 方法论：eNPS追踪、EAP对接、申诉调解
- 联动技能：hr-employee-relations-officer

### 9. 合规管理（COM）
- 核心能力：合同审查、风险诊断、合规检查
- 方法论：121项用工风险库、劳动法合规体系
- 联动技能：hr-legal-compliance

### 10. 数据分析（DA）
- 核心能力：HR量化管理、指标计算、数据报告
- 方法论：TDRP、四框模型、描述性/预测性分析
- 方法论(穆胜)：HED人效仪表盘(三大支点+双杀状态+红利空间)、HEA三因子分解
- 联动技能：hr-data-officer

### 11. 文档管理（DOC）
- 核心能力：制度规范、流程泳道图、配套表单
- 方法论：合规审查、法律条款
- 联动技能：hr-doc-officer

### 12. 教练赋能（COA）
- 核心能力：一对一辅导、领导力发展、绩效辅导、PHDM商业计划书追问
- 方法论：ORACLE模型、GROW模型、ABCD法则
- 方法论(穆胜)：PHDM商业计划书模型(P战略定位+H人力准备+D战略解码+M激励赋能)
- 联动技能：hr-coaching-officer
- 联动技能：hr-doc-officer
```

### rulers.txt 最简模板

```markdown
# 系统配置
# 生成日期：{{生成日期}}
# 用户：{{姓名}} | {{职务}} | {{单位}}

## 基本配置
user_name: {{姓名}}
user_email: {{邮箱账号}}
user_role: {{HR角色类型}}
company: {{单位}}

## 工作目录
work_dir: {{工作目录}}
report_dir: {{报告存放目录}}
material_dir: {{素材暂存目录}}

## 分管模块
{{模块1名称}}: {{模块1}}
{{模块列表块}}

## 联动技能
mail: hr-mail
compliance: hr-legal-compliance
data: hr-data-officer
doc: hr-doc-officer
learning: hr-learning-officer

## cron规则文件路径
hr_mail_rules: {{工作目录}}/.temp/hr_mail_rules.txt
hr_knowledge_scan_rules: {{工作目录}}/.temp/hr_knowledge_scan_rules.txt
hr_data_sync_rules: {{工作目录}}/.temp/hr_data_sync_rules.txt
hr_learning_rules: {{工作目录}}/.temp/hr_learning_rules.txt
hr_compliance_rules: {{工作目录}}/.temp/hr_compliance_rules.txt
```

### 5个规则文件最简模板

**hr_mail_rules.txt**：
```
# HR工作邮箱整理规则
# 邮箱：{{邮箱账号}}
# 频率：工作日9:00
## 分类：待办/通知/报告/制度/招聘/其他
## 生成日报：HR工作邮箱日报_YYYYMMDD.docx
```

**hr_knowledge_scan_rules.txt**：
```
# HR知识扫描规则
# 扫描目录：{{工作目录}}
# 频率：每周一9:00
## 扫描：新制度文件/政策文件/行业报告
## 输出：知识卡片推送IMA
```

**hr_data_sync_rules.txt**：
```
# HR数据同步规则
# 工作目录：{{工作目录}}
# 频率：每周一9:30
## 同步：花名册/组织架构/薪酬数据
## 输出：数据摘要报告
```

**hr_learning_rules.txt**：
```
# 学习追踪规则
# 频率：每周二17:00
## 追踪：HR知识卡片/培训ROI/方法论更新
## 输出：学习周报
```

**hr_compliance_rules.txt**：
```
# HR合规巡检规则
# 频率：每周五17:00
## 巡检：劳动合同/规章制度/个人信息保护/用工风险
## 输出：合规周报+风险预警
```
