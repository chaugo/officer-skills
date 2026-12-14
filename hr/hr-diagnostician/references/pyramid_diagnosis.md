---
AIGC:
  ContentProducer: '001191110102MAD55U9H0F10002'
  ContentPropagator: '001191110102MAD55U9H0F10002'
  Label: '1'
  ProduceID: 'f3c3977f-9e69-439c-854d-dd8e6c0510c7'
  PropagateID: 'f3c3977f-9e69-439c-854d-dd8e6c0510c7'
  ReservedCode1: '46c28ef7-1ec8-49ef-bddd-2a0b6cb302b3'
  ReservedCode2: '46c28ef7-1ec8-49ef-bddd-2a0b6cb302b3'
---

# 职类金字塔结构诊断参考

> 当花名册包含「职类」字段时，必须在员工治理维度中输出职类金字塔结构分析。此为强制检查项。

## 一、分析步骤

```python
# 步骤1：按职类字段原始定义统计
high = len(df[df['职类'].str.contains('高层', na=False)])
mid  = len(df[df['职类'].str.contains('中层', na=False)])
base = len(df[df['职类'].str.contains('基层', na=False)])

# 步骤2：计算金字塔比（归一化，以高层=1）
ratio = f"1:{mid/max(high,1):.1f}:{base/max(high,1):.1f}"

# 步骤3：健康标杆对照
# 制造业/实体企业：高:中:基 = 1:2~3:5~8
# 互联网/科技企业：高:中:基 = 1:3~5:8~15
```

## 二、诊断规则表

| 检查项 | 计算公式 | 绿色(健康) | 黄色(关注) | 红色(高风险) |
|--------|----------|------------|------------|--------------|
| 中层厚度 | mid/high | >=2.0 | 1.5-2.0 | <1.5 |
| 基层宽度 | base/high | >=5.0 | 3.0-5.0 | <3.0 |
| 高层占比 | high/total | <=15% | 15-20% | >20% |
| 中基层比 | base/mid | >=2.5 | 1.5-2.5 | <1.5 |

## 三、异常模式识别

| 异常模式 | 特征 | 风险描述 | 典型案例 |
|----------|------|----------|----------|
| 圆柱型 | 高≈中≈基 | 层级扁平化过度，晋升通道拥挤 | 高:中:基=1:1:2 |
| 倒金字塔 | 高>中 或 高>基 | 头重脚轻，决策与执行断裂 | 高:中:基=1:0.5:0.8 |
| 沙漏型 | 中<高且中<基 | 中层断裂，承上启下失效 | 高:中:基=1:0.5:3 |
| 尖顶型 | 高层过多 | 天花板效应，人力成本高 | 高层>25% |

## 四、诊断函数

```python
def diagnose_pyramid(high, mid, base, total, industry='manufacturing'):
    """职类金字塔结构诊断
    
    参数:
        industry: 'manufacturing'(制造业), 'tech'(互联网), 'sme'(中小型<500人)
    """
    # 行业健康基准
    BENCHMARKS = {
        'manufacturing': {'mid_high': (2, 3), 'base_high': (5, 8), 'high_total_max': 0.15},
        'tech':          {'mid_high': (3, 5), 'base_high': (8, 15), 'high_total_max': 0.12},
        'sme':           {'mid_high': (1.5, 2), 'base_high': (3, 4), 'high_total_max': 0.20},
    }
    
    bm = BENCHMARKS.get(industry, BENCHMARKS['manufacturing'])
    issues = []
    
    mid_high_ratio = mid / max(high, 1)
    base_high_ratio = base / max(high, 1)
    high_pct = high / max(total, 1)
    
    if mid_high_ratio < 1.5:
        issues.append({
            'level': '高',
            'title': '中层偏薄/金字塔倒挂',
            'detail': f'中层仅为高层的{mid_high_ratio:.1f}倍（健康值{bm["mid_high"][0]}-{bm["mid_high"][1]}倍），'
                     '高管直接管辖基层，决策下沉与执行衔接存在断裂风险'
        })
    
    if base_high_ratio < 3:
        issues.append({
            'level': '高',
            'title': '基层偏窄/头重脚轻',
            'detail': f'基层仅为高层的{base_high_ratio:.1f}倍（健康值{bm["base_high"][0]}-{bm["base_high"][1]}倍），'
                     '金字塔底座不足，管理者与被管理者比例失衡'
        })
    
    if high_pct > bm['high_total_max'] + 0.05:
        issues.append({
            'level': '高',
            'title': '高层占比偏高',
            'detail': f'高层占{high_pct*100:.1f}%（健康值<={bm["high_total_max"]*100:.0f}%），'
                     '存在天花板效应和人力成本偏高问题'
        })
    
    return {
        'ratio': f'1:{mid_high_ratio:.1f}:{base_high_ratio:.1f}',
        'metrics': {'mid_high': mid_high_ratio, 'base_high': base_high_ratio, 'high_pct': high_pct},
        'issues': issues,
        'healthy': len(issues) == 0
    }
```

## 五、必须输出内容

1. 金字塔比对照表（实际 vs 健康参考）
2. 归一化比例（高:中:基 = 1:X:Y）
3. 各项诊断结论（含风险等级）
4. 金字塔结构可视化（水平条形图 + 实际vs标杆对比）
5. 各公司职类拆解（若有多家子公司）

## 六、触发条件

```
IF 花名册包含「职类」字段:
  → 必须在员工治理维度输出职类金字塔结构分析（强制）
  → 必须包含：比例计算 + 健康对标 + 诊断结论 + 可视化
  → 如有子公司，必须逐公司拆解金字塔比

IF 花名册不包含「职类」字段:
  → 检查是否有「职族」+「职级」可推断
  → 如无法推断，报告说明"缺少职类字段，金字塔分析跳过"
  → 绝不能自行发明职类定义
```

## 七、M序列专项分析

当用户指定分析M序列/管理序列/干部专项时：
- 金字塔分析提升到一级关注度
- 管理层级健康标杆：高:中:基 = 1:2~3:5~8
- 增加管理跨度分析（基层/中层比）
- 增加高层编制率分析（高层/总量）