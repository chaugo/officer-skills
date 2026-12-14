# Officer Skills · HR 官与财务官技能体系

AI 数字孪生「官」系列技能集，包含 HR 官（29 个）、财务官（20 个）与通用工具官（3 个）三套体系，合计 52 个可直接安装的 Skill。

> 本仓库为公开发布版本，所有真实公司名、域名、邮箱、花名及本地路径均已替换为模拟值（如 `【模拟公司】`、`example.com`、`demo`）。技能逻辑与方法论不受影响；如需在企业内部使用，请在本地将占位符替换回贵司实际配置。

## 关注公众号

扫码关注作者公众号，获取技能更新、方法论文章与落地案例：

<img src="assets/wechat-qrcode.jpg" width="180" alt="公众号二维码">

## 目录结构

| 目录 | 内容 | 数量 |
|------|------|------|
| `hr/` | HR 官技能体系（招聘、培训、绩效、薪酬、员工关系、组织发展等） | 29 个 Skill |
| `finance/` | 财务官技能体系（核算、预算、资金、成本、税务、内控审计、经营分析等） | 20 个 Skill + 框架文档 |
| `tools/` | 通用工具官（图表选型、专家团搭建、工厂干部 AI 赋能） | 3 个 Skill |
| `assets/` | 公众号二维码 | 1 张图片 |

每个 Skill 目录以 `SKILL.md` 为入口，可选携带 `references/`、`scripts/`、`assets/`、`test-prompts.json`。

## 三层架构

两套体系同构，均采用三层架构：

- **底座层**：数字孪生角色官（HR 角色官 / CFO 角色官）
- **调度层**：运营官（HR 运营官 / 财务运营官），编排各工作流
- **执行层**：各领域官（HR 29 官 / 财务 18 官）

## 通用工具官（tools/）

| 技能目录名 | 中文名 | 核心职责 |
|------------|--------|----------|
| `chart-type-advisor` | 图表选型官 | 按数据形态与场景推荐图表类型+配色风格，输出可解释的《图表选型卡》 |
| `expert-team-builder` | WB 批量建专家团 | 把建团需求变成可落地的《团队蓝图》，支持一次批量生成多团 |
| `factory-officer-ai` | 工厂干部 AI 赋能官 | 7 大模块方法论赋能车间主任/班组长等工厂中层干部的 AI 应用 |

## 安装

将任一 Skill 目录复制到你的 Agent skills 目录即可，例如：

```bash
cp -r hr/hr-recruiting-officer ~/.workbuddy/skills/
cp -r finance/fin-budget-officer ~/.workbuddy/skills/
cp -r tools/chart-type-advisor ~/.workbuddy/skills/
```

也可使用 skillhub CLI 安装（若已发布至 SkillHub）。

## 体系文档

- HR 官：见各 Skill 的 `SKILL.md` 与 `references/`
- 财务官：`finance/财务官Skill体系框架_v1.0.md`（3 层架构、18 官设计、知识库映射）、`finance/README.md`（20 官清单）

## 许可

仅供学习与内部参考。方法论与模板可按需复用，请勿用于对外商业分发。
