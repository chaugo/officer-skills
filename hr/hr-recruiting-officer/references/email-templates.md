---
AIGC:
  ContentProducer: '001191110102MAD55U9H0F10002'
  ContentPropagator: '001191110102MAD55U9H0F10002'
  Label: '1'
  ProduceID: '548e372a-64ef-4a65-b815-0169ee47eb81'
  PropagateID: '548e372a-64ef-4a65-b815-0169ee47eb81'
  ReservedCode1: '22ec8b5a-3c6c-425d-ad7d-24ae2dbb9c57'
  ReservedCode2: '22ec8b5a-3c6c-425d-ad7d-24ae2dbb9c57'
---

# 招聘邮件模板

> 变量格式：`{{变量名}}`，发送前全部替换为实际值。

## 公共变量

| 变量 | 说明 | 示例 |
|------|------|------|
| `{{candidate_name}}` | 候选人姓名 | 张先生 |
| `{{position}}` | 应聘岗位 | 招聘主管 |
| `{{company_name}}` | 公司名称 | 从用户输入或MEMORY.md读取 |
| `{{hr_name}}` | 发件HR姓名 | 石星超 |
| `{{hr_phone}}` | HR联系电话 | 0575-XXXXXXXX |
| `{{hr_email}}` | HR联系邮箱 | hr@example.com |

---

## 模板一：面试邀请函

**邮件主题**：`{{company_name}}` — `{{position}}` 面试邀请

**邮件正文**：

```
{{candidate_name}}，您好：

感谢您对{{company_name}}的关注与认可。

经初步评估，您的背景与{{position}}岗位契合度较高，诚邀您参加面试，具体安排如下：

面试类型：{{interview_type}}
面试时间：{{interview_date}} {{interview_time}}
面试地点：{{interview_location}}
面试官：{{interviewer}}

请于{{deadline_date}}前回复本邮件确认是否能够参加。如时间不便，请提供您的可行时段，我们将另行协调。

面试当日请携带：
1. 个人简历纸质版1份
2. 身份证原件

期待与您交流！

{{hr_name}}
{{company_name}} 人力资源部
{{hr_phone}} | {{hr_email}}
```

### 面试邀请专有变量

| 变量 | 说明 | 示例 |
|------|------|------|
| `{{interview_type}}` | 面试类型 | 初试 / 复试 / 终面 |
| `{{interview_date}}` | 面试日期 | 2026年5月28日 |
| `{{interview_time}}` | 面试时间 | 14:00 |
| `{{interview_location}}` | 面试地点 | 浙江省嵊州市XXX路XX号XX楼3层 |
| `{{interviewer}}` | 面试官姓名/职务 | 李总监 |
| `{{deadline_date}}` | 回复截止日期 | 5月27日 |

---

## 模板二：录用通知书

**邮件主题**：`{{company_name}}` — `{{position}}` 录用通知

**邮件正文**：

```
{{candidate_name}}，您好：

经过面试评估，我们非常高兴地通知您：{{company_name}}决定录用您为{{position}}。

入职相关信息如下：

入职日期：{{onboard_date}}
工作地点：{{work_location}}
薪资待遇：{{salary}}
报到时间：上午9:00
报到联系人：{{contact_person}}（{{contact_phone}}）

报到当日请携带以下材料：
1. 身份证原件及复印件
2. 学历/学位证书原件及复印件
3. 前家单位离职证明原件
4. 近期一寸免冠照片2张
5. 银行卡复印件（用于工资发放）

请于{{deadline_date}}前回复本邮件确认接受录用。如有疑问，欢迎随时联系。

欢迎加入{{company_name}}！

{{hr_name}}
{{company_name}} 人力资源部
{{hr_phone}} | {{hr_email}}
```

### 录用通知专有变量

| 变量 | 说明 | 示例 |
|------|------|------|
| `{{onboard_date}}` | 入职日期 | 2026年6月1日 |
| `{{work_location}}` | 工作地点 | 浙江省嵊州市XXX路XX号 |
| `{{salary}}` | 薪资待遇 | 月薪12,000元（税前） |
| `{{contact_person}}` | 报到联系人 | 王女士 |
| `{{contact_phone}}` | 联系人电话 | 0575-XXXXXXXX |
| `{{deadline_date}}` | 回复截止日期 | 5月30日 |

---

## 模板三：婉拒信

**邮件主题**：`{{company_name}}` — `{{position}}` 面试结果通知

**邮件正文**：

```
{{candidate_name}}，您好：

感谢您参加{{company_name}}{{position}}岗位的面试。

经过综合评估，我们遗憾地通知您：本次招聘中，您的履历与该岗位的当前需求未能完全匹配。

这一决定并非对您能力的否定，而是基于岗位匹配度的综合考量。您的简历已存入我们的人才库，未来如有合适机会，我们将优先与您联系。

再次感谢您的时间和关注，祝您求职顺利、职业发展越来越好！

{{hr_name}}
{{company_name}} 人力资源部
{{hr_phone}} | {{hr_email}}
```

### 婉拒信专有变量

无专有变量，仅需公共变量。