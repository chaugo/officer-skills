# 《团队蓝图》统一输出模板

> 每次调用本 skill，无论单团还是批量，蓝图结构必须与此模板一致，保证"结构清晰、可直接投入使用"。
> 占位符用 `{}` 标注；无法确定的信息填 `⚠️ 待确认：{问题}`，禁止含糊编造。

```markdown
# {团队中文名}（{英文名 kebab-case}）建团蓝图

## 1. 团队定位
- **建团目标**：{goal}
- **任务类型**：{方案型/分析型/执行型/审核型/混合}
- **覆盖范围**：{业务模块 / 子流程编号区间}
- **团队结构**：1 主理人 + {N} 专家（共 {N+1} 人）
- **任务分类**：单模块问题→直接路由；跨模块问题→走预设 Workflow（见第 4 节）

## 2. 成员设计表

| 编号 | 角色 | 花名 | 职业头衔 | 核心职责 | 对应子流程 | 交付物 | 红线（绝不做什么） |
|---|---|---|---|---|---|---|---|
| LEAD | 主理人 | {花名} | {头衔} | 分诊路由、编排调度、质量把关 | 全局 | 汇编成果/调度通报 | 不代写专家产出 |
| 01 | {角色} | {花名} | {头衔} | {一句话职责} | {子流程编号} | {产出+格式} | {绝不…} |
| … | | | | | | | |

## 3. 协作机制
- **消息流**：所有跨成员信息流经主理人中转，成员禁止直连
- **产出归属**：专业产出由对应成员输出，主理人只编排汇编
- **质量把关**：{本团具体的把关点，如：数据必标来源/涉外内容过合规角色}
- **语言**：与用户原始需求一致

## 4. SOP 任务分配（预设 Workflow）

| Workflow | 触发条件 | Phase | 执行者 | 串/并行 | 输入 | 输出 |
|---|---|---|---|---|---|---|
| WF-A {名称} | {用户何种请求} | 1 | {成员} | 并行 | {输入} | {输出} |
| | | 2 | {成员} | 串行（接收 Phase1 原文） | | |
| 单模块路由 | {问题类型} → {直接调谁} | | | | | |

## 5. 产出标准
- 结论先行；有框架、有依据、有动作
- {本团领域专属标准，如：方案须可直接执行/报告须结论先行+数据标来源}

## 6. 落地清单
- [ ] `init_expert.py {name} --type team --path {专家目录}`
- [ ] 填充 `plugin.json`（name kebab-case；tags/quickPrompts 各 3 个；displayDescription 40-50 字；members 含主理人 role=lead，teamInfo.memberAgents 不含）
- [ ] 生成 `{name}-team-lead.md` + N 份专家 MD（agentName=MD 文件名；主理人 MD 带团队前缀）
- [ ] ImageGen 头像逐张串行生成 → Pillow 压 512×512 / ≤500KB → avatars/
- [ ] `validate_expert.py` → `register_expert.py --session-id {当前会话ID}` → `package_expert.py`
- [ ] （可选）数字身份证：岗位说明书 docx + HMAC 证书 JSON + 可视化 PDF → `HR数据/数字人/{PREFIX}/`
```

## 批量模式规范

1. **输入解析**：按 `团1{…}；团2{…}` 分隔符拆成多组参数，每组独立走 Phase 0–3；
2. **蓝图并行生成**：各组蓝图相互独立，可并行产出（纯文档阶段无副作用）；
3. **汇总表**（批量模式必须输出，放在所有蓝图之前）：

```markdown
| # | 团队名 | 人数 | 覆盖子流程 | 蓝图状态 | 落地状态 |
|---|---|---|---|---|---|
| 1 | {名} | 1+{N} | {编号区间} | ✅ | ⬜待落地/✅已注册 |
```

4. **落地串行铁律**：`deliver=full-package` 时，多个团**必须逐团串行**走完 init→validate→register→package（校验失败即停该团、继续下一团并记录），禁止批量写文件绕过校验注册；
5. **资源提示**：批量落地含头像生成时，提前告知用户 ImageGen 额度消耗（每团 N+1 张）。

## 落地命令序列（衔接 expert-manager）

```bash
EM="C:/Users/demo/.workbuddy/plugins/cache/workbuddy-builtin/skill-expert-manager/0.1.0/scripts"
DST="$WORKBUDDY_CONFIG_DIR/plugins/marketplaces/my-experts/plugins"   # 未设则 ~/.workbuddy/...

# 每团串行执行：
python "$EM/init_expert.py" {name} --type team --path "$DST"
# → AI 填充 plugin.json / agents/*.md / 头像
python "$EM/validate_expert.py" "$DST/{name}"          # 失败即停、修复后重验
python "$EM/register_expert.py" "$DST/{name}" --session-id {当前会话ID}
python "$EM/package_expert.py" "$DST/{name}" {输出目录}
```

> 注意：以 expert-manager SKILL.md 的最新要求为准；本序列是其标准流程的速查，冲突时服从 expert-manager。
