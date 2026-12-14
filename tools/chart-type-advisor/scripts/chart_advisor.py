#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
chart_advisor.py — 图表类型与风格选型决策引擎（确定性执行）

知识底座：
  1. 图表选择方法论 —— 选择原则、数据形态对应、麦肯锡标签法、常见误区
  2. 《图表类型完整清单》—— 基于麦肯锡 360 页图表范例提取的 60+ 图表类型与 20+ 标签/辅助功能

实现：
  1. 对数据画像（维度/指标/类别数/时间/分析目的/输出载体）打分，输出主推荐 + 备选 + 排除项
  2. 每条打分命中都回传「规则编号 + 理由」，保证自动选择结果可解释
  3. 支持 --chart/--style 由用户强制指定，此时走 USER 模式：
     用户选择具有优先权，仅在「数据不可行」时给出硬性告警（不擅自替换）

用法：
  python chart_advisor.py --json '{"n_measures":1,...}'
  python chart_advisor.py --file profile.json
  python chart_advisor.py --file profile.json --chart pie        # 用户指定
  python chart_advisor.py --file profile.json --style '{"palette":"双色对比"}'
  python chart_advisor.py --file profile.json --format markdown
  python chart_advisor.py --self-test

输出：结构化 JSON + 人类可读《图表选型卡》
"""
from __future__ import annotations

import argparse
import json
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:  # pragma: no cover
    pass

# ---------------------------------------------------------------------------
# 1. 图表目录（63 种主图表；标签/辅助功能见 ENHANCEMENTS）
#    tier: basic=基础图表（优先） / advanced=高级图表
# ---------------------------------------------------------------------------
CATALOG = {
    # ===== 基础图表 =====
    "column": dict(name="柱形图", tier="basic", family="比较",
                   best_for="单一绝对值的类别比较（类别 ≤ 8）",
                   excel_impl="常规内置图表 → 柱形图",
                   caveats="类别 > 8 时柱体密集失效"),
    "bar": dict(name="条形图", tier="basic", family="比较",
                best_for="类别名称较长或类别数较多的大小比较、排名",
                excel_impl="常规内置图表 → 条形图（长标签用「条形之间」/「左对齐」）",
                caveats="类别 > 15 时截断为 Top N + 其他"),
    "line": dict(name="折线图", tier="basic", family="趋势",
                 best_for="时间趋势（期数 ≥ 4）",
                 excel_impl="常规内置图表 → 折线图（尾点标签替代图例）",
                 caveats="不适合类别比较；类别比较用条形图"),
    "pie": dict(name="饼图（就近标签）", tier="basic", family="构成",
                best_for="构成占比，类别 ≤ 5 且各部分为正值",
                excel_impl="饼图 → 美化 → 内外标签/就近标签",
                caveats="必须就近标签取代图例；类别 > 5 不可行"),
    "stacked100_bar": dict(name="百分比堆积条形图 + 增长箭头", tier="basic", family="构成",
                           best_for="构成占比、两组百分比对比（麦肯锡标签法）",
                           excel_impl="常规百分比堆积图 + 增长箭头",
                           caveats="中间系列缺基准对齐，必要时用悬空堆积图（温度计样式）"),
    "combo_dual_axis": dict(name="双轴柱线组合图", tier="basic", family="比较",
                            best_for="1 绝对值 + 1 相对值（可用但非最优）",
                            excel_impl="常规组合图 / 柱线图",
                            caveats="双轴易量级误读，须标注两侧单位"),
    "scatter": dict(name="散点图", tier="basic", family="关系",
                    best_for="两个数值变量的相关性 / 分布",
                    excel_impl="常规内置图表 → 散点图（可加参考线做四象限）",
                    caveats="需标注相关系数或趋势线"),
    "bubble": dict(name="气泡图", tier="basic", family="关系",
                   best_for="三个数值变量（x / y / 规模）",
                   excel_impl="常规内置图表 → 气泡图",
                   caveats="气泡面积必须与数值成正比"),
    "smooth_area": dict(name="平滑面积图", tier="basic", family="趋势",
                        best_for="时间序列趋势，曲线优美",
                        excel_impl="平滑面积图（可垂直版、盈亏版）",
                        caveats="多系列时遮挡严重"),

    # ===== 比较类 · 高级 =====
    "bar_label": dict(name="条签图", tier="advanced", family="比较",
                      best_for="1 绝对值 + 1 相对指标（标签列显示第二指标）",
                      excel_impl="条签图（可叠加饼图 / 参考线 / 对侧显示）",
                      caveats="标签列占位需预留"),
    "bar_bubble": dict(name="条泡图", tier="advanced", family="比较",
                       best_for="绝对值 + 变化率同时比较",
                       excel_impl="条泡图（2 条 1 泡：去年/今年/增长率）",
                       caveats="气泡面积须与数值成正比"),
    "column_bubble": dict(name="柱泡图", tier="advanced", family="比较",
                          best_for="纵向绝对值 + 气泡显示第二指标",
                          excel_impl="柱泡图",
                          caveats="类别多时气泡拥挤"),
    "column_label": dict(name="柱签图", tier="advanced", family="比较",
                         best_for="柱形图底部标签行显示第二指标",
                         excel_impl="柱签图（变体：柱饼图）",
                         caveats="标签行需额外空间"),
    "column_pie": dict(name="柱饼图", tier="advanced", family="比较",
                       best_for="绝对量 + 占比，柱上方叠加小饼图",
                       excel_impl="条签图 + 叠加饼图",
                       caveats="叠加饼图不随数据自动刷新"),
    "column_line": dict(name="柱线图 / 柱钉图", tier="advanced", family="比较",
                        best_for="柱形图 + 折线/大头针叠加",
                        excel_impl="柱线图（变体：柱钉图）",
                        caveats="需明确主次轴"),
    "dumbbell": dict(name="滑珠图 / 哑铃图", tier="advanced", family="比较",
                     best_for="两个时点或两类别的差距、区间范围",
                     excel_impl="滑珠图（32 种变种：垂直/杠铃/箭头/格子）",
                     caveats="类别过多需排序或分页"),
    "butterfly": dict(name="蝴蝶图", tier="advanced", family="比较",
                      best_for="左右对称对比（男女、成本vs收入、满意vs不满意）",
                      excel_impl="蝴蝶图（轴标签居中 / Net 系列自动显示差额）",
                      caveats="仅适用于两个方向对称的数据"),
    "bubble_matrix": dict(name="矩阵气泡图", tier="advanced", family="比较",
                          best_for="m×n 二维数据表（万能安全图表）",
                          excel_impl="矩阵气泡图（分行着色）",
                          caveats="单维度少类别时属过度设计"),
    "panel": dict(name="面板图", tier="advanced", family="趋势",
                  best_for="多类别 × 多时间点，分类别小图比较趋势",
                  excel_impl="面板图（面积/折线/柱形图三种）",
                  caveats="类别过多时小图过小"),
    "stacked_panel_bar": dict(name="堆积面板图-条形图", tier="advanced", family="构成",
                              best_for="多类别 × 多系列构成，横向+纵向+100% 三重比较",
                              excel_impl="堆积面板图（可带标签行/平均线）",
                              caveats="系列过多时可读性下降"),
    "thermometer": dict(name="堆积面板图-条形图（100% 温度计样式）", tier="advanced", family="构成",
                        best_for="上限 100% 的百分比指标（完成率 / 渗透率 / 达成率）",
                        excel_impl="堆积面板图 → 条形图 → 温度计样式",
                        caveats="仅适用单一百分比系列"),
    "slope": dict(name="斜率图", tier="advanced", family="变化",
                  best_for="两时点多类别的变化方向与幅度",
                  excel_impl="斜率图（标签重叠用「标签避重」）",
                  caveats="缺「合计=100%」整体感；不适合构成数据"),
    "slope_bar": dict(name="斜率条形图 / 双排序条形图", tier="advanced", family="变化",
                      best_for="排名变化 + 增长率",
                      excel_impl="斜率条形图（双排序 + 排名变化 + 增长率）",
                      caveats="仅两期"),
    "cluster_stack": dict(name="簇堆图", tier="advanced", family="比较",
                          best_for="大类间簇状比较 + 大类内堆积构成",
                          excel_impl="簇堆图（就近标签替代图例）",
                          caveats="层次多时需控制系列数"),
    "variance": dict(name="偏差图", tier="advanced", family="变化",
                     best_for="两期多项目差异（柱形图 + 差异额 + 差异率 三合一）",
                     excel_impl="偏差图（第1系列灰色，突出第2系列）",
                     caveats="仅支持两期"),
    "bullet": dict(name="子弹图", tier="advanced", family="比较",
                   best_for="实际 vs 目标 vs 优良差区间",
                   excel_impl="子弹图",
                   caveats="需预先定义目标值与区间阈值"),
    "runway": dict(name="跑道图", tier="advanced", family="比较",
                   best_for="多类别排名比较（麦肯锡 1 题 4 做）",
                   excel_impl="跑道图",
                   caveats="信息密度低，慎用于正式汇报"),
    "total_part_bar": dict(name="总分条形图", tier="advanced", family="构成",
                           best_for="1 个总量 + 多个分量的关系",
                           excel_impl="总分条形图",
                           caveats="分量过多时标签拥挤"),
    "nested_square": dict(name="嵌套方块图", tier="advanced", family="比较",
                          best_for="包含关系且差异悬殊的数据",
                          excel_impl="嵌套方块图（可转并列形式）",
                          caveats="差异不悬殊时嵌套无意义"),
    "nested_bubble": dict(name="嵌套气泡图", tier="advanced", family="比较",
                          best_for="包含关系且差异悬殊（气泡版）",
                          excel_impl="嵌套气泡图",
                          caveats="同嵌套方块图"),
    "quadrant_square": dict(name="四象限方块图", tier="advanced", family="关系",
                            best_for="2×2 矩阵关系的 4 个数值",
                            excel_impl="四象限方块图（可加单选做动态版）",
                            caveats="仅 2×2，数据必须可归四象限"),
    "hill": dict(name="山峰图 / 信息图表", tier="advanced", family="比较",
                 best_for="多类别单指标比较，视觉美观（媒体传播）",
                 excel_impl="山峰图",
                 caveats="精度低，不用于精确读数场景"),
    "lollipop": dict(name="棒棒糖图", tier="advanced", family="比较",
                     best_for="增长率 + 规模两个指标同时比较",
                     excel_impl="棒棒糖图（从大头针/气泡图变形）",
                     caveats="类别多时杆体密集"),
    "horizontal_bubble": dict(name="水平气泡图 / 簇状气泡图", tier="advanced", family="比较",
                              best_for="多类别数值 + 差异箭头标示",
                              excel_impl="水平气泡图（带弧线箭头变体）",
                              caveats="气泡面积须与数值成正比"),

    # ===== 趋势与变化 · 高级 =====
    "ribbon": dict(name="阴影柱形图 / 阴影连接图", tier="advanced", family="趋势",
                   best_for="多类别 × 多时间点的比例+排名+趋势（高频核心图表）",
                   excel_impl="阴影柱形图（环比箭头+标签、自动排名、部分系列阴影）",
                   caveats="系列过多时阴影杂乱"),
    "spike": dict(name="尖刀图 / 尖刀柱形图", tier="advanced", family="变化",
                  best_for="两时点多类别的尖锐对比（窄间距）",
                  excel_impl="面板图 → 面积图/柱形图（窄间距 + 增长箭头）",
                  caveats="仅两期"),
    "tadpole": dict(name="蝌蚪柱形图", tier="advanced", family="变化",
                    best_for="两时点多类别：高度表大小，泳迹表变化",
                    excel_impl="面板图 → 蝌蚪柱形图",
                    caveats="仅两期"),
    "profit_loss": dict(name="盈亏图", tier="advanced", family="趋势",
                        best_for="有正有负的时间序列，正负分色填充",
                        excel_impl="盈亏图 / 渐变填充",
                        caveats="需明确零基线"),
    "area_vertical": dict(name="垂直面积图", tier="advanced", family="趋势",
                          best_for="类别数据的纵向比较（手机竖屏阅读）",
                          excel_impl="盈亏图 → 垂直版面积图",
                          caveats="时间序列不建议用"),

    # ===== 构成与占比 · 高级 =====
    "marimekko": dict(name="马赛克图", tier="advanced", family="构成",
                      best_for="两个维度的构成占比（宽度一维度、高度另一维度）",
                      excel_impl="马赛克图（变体：水平马赛克图）",
                      caveats="非构成数据不可用；宽度已编码时勿再叠加无关变量"),
    "marimekko_h": dict(name="水平马赛克图", tier="advanced", family="构成",
                        best_for="两维度构成占比的水平呈现（麦肯锡风格）",
                        excel_impl="水平马赛克图（变体：砖墙图）",
                        caveats="同马赛克图"),
    "vary_width_column": dict(name="不等宽柱形图", tier="advanced", family="构成",
                              best_for="3 个指标：宽度+高度+面积各一",
                              excel_impl="不等宽柱形图（可叠加气泡/颜色）",
                              caveats="三重编码，读者需引导"),
    "bar_mekko": dict(name="不等宽条形图（Bar Mekko）", tier="advanced", family="构成",
                      best_for="类别 + 2 指标，宽度反映权重",
                      excel_impl="不等宽柱形图 → 不等宽条形图",
                      caveats="同不等宽柱形图"),
    "pyramid": dict(name="金字塔图", tier="advanced", family="构成",
                    best_for="层级悬殊的占比（财富分布、人口年龄）",
                    excel_impl="金字塔图（变体：倒金字塔）",
                    caveats="层级不悬殊时无优势"),
    "waterfall": dict(name="瀑布图（垂直）", tier="advanced", family="分解",
                      best_for="总量分解为多个增减项",
                      excel_impl="垂直瀑布图（可带标签行）",
                      caveats="项数过多时标签拥挤"),
    "waterfall_h": dict(name="水平瀑布图 / 单元格瀑布图", tier="advanced", family="分解",
                        best_for="水平方向的因素影响分解与计算过程",
                        excel_impl="单元格瀑布图（值+% 标注、嵌入表格、条形间连线）",
                        caveats="需要起点与终点值"),
    "waterfall_stacked": dict(name="堆积瀑布图", tier="advanced", family="分解",
                              best_for="多类别的累加演变过程",
                              excel_impl="堆积瀑布图（水平版 / 有正有负 / 右侧 CAGR 标签）",
                              caveats="解读门槛高于普通瀑布图"),
    "waffle": dict(name="华夫图", tier="advanced", family="构成",
                   best_for="单个百分比的直观呈现（10×10 格）",
                   excel_impl="华夫图（人形/圆形/动态/俄罗斯方块变体）",
                   caveats="仅适用单一百分比，不适合多类别构成"),
    "waffle_multi": dict(name="多类别华夫图 / 俄罗斯方块图", tier="advanced", family="构成",
                         best_for="多个类别的占比可视化",
                         excel_impl="多类别华夫图",
                         caveats="类别 > 5 时辨识困难"),
    "square_pie": dict(name="方块百分比图", tier="advanced", family="构成",
                       best_for="单个百分比的比例与比较",
                       excel_impl="方块百分比",
                       caveats="仅单一百分比"),
    "arrow_donut": dict(name="弧线圆环图", tier="advanced", family="构成",
                        best_for="单个占比，信息图表风格",
                        excel_impl="弧线圆环图",
                        caveats="精度低"),
    "gear_donut": dict(name="齿轮圆环图", tier="advanced", family="构成",
                       best_for="单个占比，时尚信息图表",
                       excel_impl="齿轮圆环图（变体：气泡圆环图）",
                       caveats="偏装饰性，慎用于正式汇报"),
    "info_pie": dict(name="信息饼图", tier="advanced", family="构成",
                     best_for="单个占比，信息图表风格",
                     excel_impl="信息饼图",
                     caveats="偏装饰性"),
    "bubble_pie": dict(name="气泡百分比图", tier="advanced", family="构成",
                       best_for="单个占比的比例与比较（底边对齐的水平气泡图）",
                       excel_impl="气泡百分比图 / 水平气泡图",
                       caveats="仅单一百分比"),
    "treemap": dict(name="树状图", tier="advanced", family="构成",
                    best_for="构成占比（可控性差，一般不优先）",
                    excel_impl="插入 → 树状图",
                    caveats="不能自由控制排序与格式化"),
    "rose": dict(name="玫瑰图 / 南丁格尔图", tier="advanced", family="比较",
                 best_for="多类别数据的极坐标比较",
                 excel_impl="玫瑰图（可加单选做动态版）",
                 caveats="角度+半径双编码易误读，慎用于精确比较"),
    "sankey": dict(name="桑基图", tier="advanced", family="流向",
                   best_for="流向数据（从 A 到 B 的流量与演变）",
                   excel_impl="桑基图",
                   caveats="仅适用于有明确流向/转化关系的数据"),

    # ===== 时间与里程碑 =====
    "timeline": dict(name="时间线", tier="advanced", family="时间",
                     best_for="时间节点 + 事件文字（里程碑）",
                     excel_impl="时间线（小红旗/里程碑变体）",
                     caveats="非数值比较场景"),
    "timeline_v": dict(name="纵向时间线", tier="advanced", family="时间",
                       best_for="纵向展示时间线（等距 vs 时间距离）",
                       excel_impl="纵向时间线（Shift 出图等距显示）",
                       caveats="事件过多时需分页"),
    "timeline_bubble": dict(name="气泡时间线", tier="advanced", family="时间",
                            best_for="时间 + 事件 + 规模（气泡大小）",
                            excel_impl="时间线 → 气泡时间线（标签自动两侧排列）",
                            caveats="需有规模变量"),
    "gantt": dict(name="甘特图", tier="advanced", family="时间",
                  best_for="项目任务 + 开始/结束时间，进度管理",
                  excel_impl="甘特图",
                  caveats="需任务起止时间字段"),

    # ===== 动态交互 =====
    "bar_race": dict(name="动态条形图 / 条形图竞赛", tier="advanced", family="动态",
                     best_for="多年类别比较的排名变化动画",
                     excel_impl="动态条形图",
                     caveats="仅网页/PPT 可用，Excel 静态与打印不可行"),
    "line_race": dict(name="动态折线图 / 折线图竞赛", tier="advanced", family="动态",
                      best_for="多年时间序列的趋势变化动画（更具全局观）",
                      excel_impl="动态折线图",
                      caveats="同动态条形图"),
    "gapminder": dict(name="运动气泡图（GapMinder）", tier="advanced", family="动态",
                      best_for="多年 3 个指标的联动变化动画",
                      excel_impl="运动气泡图",
                      caveats="需 3 个数值变量 + 多年数据"),

    # ===== 表格可视化 =====
    "data_bar": dict(name="数据条", tier="advanced", family="表格",
                     best_for="表格内数值大小比较（Shift+数据条 = 补齐 100%）",
                     excel_impl="数据条（变体：堆积数据条、带圈的√、参考线）",
                     caveats="仅适用表格内嵌场景"),
    "mini_pie": dict(name="小饼图 / 单元格饼图", tier="advanced", family="表格",
                     best_for="表格内占比直观呈现",
                     excel_impl="小饼图（可批量改配色）",
                     caveats="仅适用表格内嵌场景"),
    "cell_bubble": dict(name="单元格气泡图", tier="advanced", family="表格",
                        best_for="表格内用气泡大小表示数值",
                        excel_impl="单元格气泡图（可与数据条组合）",
                        caveats="仅适用表格内嵌场景"),
    "updown": dict(name="升降符", tier="advanced", family="表格",
                   best_for="表格内正负变化的升降标注",
                   excel_impl="升降符",
                   caveats="仅适用表格内嵌场景"),

    # ===== 关系 =====
    "scatter_quadrant": dict(name="散点图 + 四象限", tier="advanced", family="关系",
                             best_for="2 个连续变量 + 分类的象限/矩阵分析",
                             excel_impl="散点图 + 四象限",
                             caveats="需定义象限分隔基准"),
    # ===== 族⑦ 非图表（答案是「一个数」或「一群人」时，不画图才是正解）=====
    "kpi_card": dict(name="KPI 大数字卡", tier="nonchart", family="非图表",
                     best_for="单个汇总数字（完全体 = 大数字 + 小单位 + 副标签 + 变化率角标 + 迷你趋势）",
                     excel_impl="Dashboard Sheet → 大数字 + 灰副标签 + 同比角标 + sparkline",
                     caveats="单页 > 8 张会变成「数字墙」，焦点消失"),
    "table_list": dict(name="表格 / 名单", tier="nonchart", family="非图表",
                       best_for="个体名单（一行一人）、行动导向数据——图发现模式，表格驱动行动",
                       excel_impl="条件格式 + 排序 + 限高滚动；红字标风险、pill 标状态、进度条标程度",
                       caveats="> 20 行必须排序 + 限高滚动；名单不要画图"),
    "profile_card": dict(name="档案卡（KV）", tier="nonchart", family="非图表",
                         best_for="单实体多属性（员工画像），无比较任务",
                         excel_impl="KV 标签 + 风险 pill + 三年绩效迷你折线",
                         caveats="单实体多维度禁止用雷达图强行等量纲化"),
    "alert_cards": dict(name="预警卡片组", tier="nonchart", family="非图表",
                        best_for="按语义分组的行动项（风险预警中心）",
                        excel_impl="分组卡片 + 语义色（红下滑 / 橙流失 / 蓝倒挂 / 紫结构）",
                        caveats="分组 > 5 组优先级感消失，读者无法决定先处理哪类"),
}

# ---------------------------------------------------------------------------
# 2. 硬性可行性约束（命中即排除；仅在"原本有正向得分"或"用户点名"时展示）
# ---------------------------------------------------------------------------
# 真图表 = 需要「视觉映射」的图种；族⑦「非图表」不在其列（它们是正确选项，不是妥协）
_TRUE_CHARTS = [c for c, m in CATALOG.items() if m.get("family") != "非图表"]

# 「精确读数」场景下不可用的低精度编码（角度 / 面积 / 颜色深浅 / 面积嵌套）
_LOW_PRECISION = ["pie", "rose", "treemap", "waffle", "waffle_multi", "square_pie",
                  "bubble_pie", "gear_donut", "info_pie", "arrow_donut", "marimekko",
                  "marimekko_h", "hill", "bubble_matrix", "nested_bubble"]

HARD_CONSTRAINTS = [
    dict(charts=["pie"], rule_id="HC-01",
         why="饼图要求「构成占比」（合计 100%）+ 类别 ≤ 5 + 全为正值",
         ok=lambda p: p.get("intent") == "composition" and p.get("n_categories", 99) <= 5
         and all(v > 0 for v in p.get("values", [1]))),
    dict(charts=["line"], rule_id="HC-02",
         why="折线图要求 X 轴为时间或有序连续轴，且期数 ≥ 3",
         ok=lambda p: bool(p.get("time_series")) and int(p.get("n_periods", 0) or 0) >= 3),
    dict(charts=["butterfly"], rule_id="HC-03",
         why="蝴蝶图要求左右对称的双向数据（男女/成本收入/满意不满意）",
         ok=lambda p: p.get("intent") == "survey_bipolar" or bool(p.get("bipolar")) or bool(p.get("symmetric"))),
    dict(charts=["variance"], rule_id="HC-04",
         why="偏差图要求恰好两个时期 / 两组对照",
         ok=lambda p: int(p.get("n_periods", 0) or 0) == 2),
    dict(charts=["slope", "spike", "tadpole", "slope_bar"], rule_id="HC-05",
         why="斜率图/尖刀图/蝌蚪图/斜率条形图要求恰好两个时点，且不适合构成数据",
         ok=lambda p: int(p.get("n_periods", 0) or 0) == 2 and p.get("intent") != "composition"),
    dict(charts=["bubble_matrix"], rule_id="HC-06",
         why="矩阵气泡图要求 m×n 二维表（行 ≥ 2 且列 ≥ 2）",
         ok=lambda p: int(p.get("rows", 0) or 0) >= 2 and int(p.get("cols", 0) or 0) >= 2),
    dict(charts=["thermometer"], rule_id="HC-07",
         why="温度计样式要求上限 100% 的百分比指标",
         ok=lambda p: "capped_pct" in (p.get("measure_types") or [])),
    dict(charts=["waterfall", "waterfall_h"], rule_id="HC-08",
         why="瀑布图要求存在起点值与终点值（可逐项桥接）",
         ok=lambda p: p.get("intent") == "contribution_bridge" or bool(p.get("has_start_end"))),
    dict(charts=["bullet"], rule_id="HC-09",
         why="子弹图要求已定义目标值",
         ok=lambda p: bool(p.get("has_target"))),
    dict(charts=["scatter", "scatter_quadrant", "bubble"], rule_id="HC-10",
         why="散点/气泡图要求至少 2 个数值型变量",
         ok=lambda p: int(p.get("n_numeric_vars", 0) or 0) >= 2),
    dict(charts=["pareto"], rule_id="HC-11",
         why="帕累托图要求单一指标在多类别（≥4）上可降序排列",
         ok=lambda p: int(p.get("n_categories", 0) or 0) >= 4),
    dict(charts=["sankey"], rule_id="HC-12",
         why="桑基图要求存在明确的流向/转化关系",
         ok=lambda p: bool(p.get("flow"))),
    dict(charts=["timeline", "timeline_v", "timeline_bubble"], rule_id="HC-13",
         why="时间线要求时间节点 + 事件文字（里程碑型数据）",
         ok=lambda p: bool(p.get("milestones")) or p.get("intent") == "milestone"),
    dict(charts=["waffle", "square_pie", "arrow_donut", "gear_donut", "info_pie", "bubble_pie"],
         rule_id="HC-14",
         why="单百分比图要求指标为「单个百分比值」而非多类别构成",
         ok=lambda p: bool(p.get("single_pct")) or (
             p.get("n_measures") == 1 and "capped_pct" in (p.get("measure_types") or [])
             and int(p.get("n_categories", 0) or 0) <= 1)),
    dict(charts=["marimekko", "marimekko_h", "vary_width_column", "bar_mekko"], rule_id="HC-15",
         why="马赛克图/不等宽柱形图要求「两个维度」的构成占比（宽度+高度各一维度）",
         ok=lambda p: bool(p.get("two_dim_composition")) and p.get("n_measures", 1) >= 2),
    dict(charts=["nested_square", "nested_bubble", "pyramid"], rule_id="HC-16",
         why="嵌套图/金字塔图要求数据存在包含关系且量级悬殊",
         ok=lambda p: bool(p.get("nesting"))),
    dict(charts=["quadrant_square"], rule_id="HC-17",
         why="四象限方块图要求恰好 2×2 的矩阵关系",
         ok=lambda p: int(p.get("rows", 0) or 0) == 2 and int(p.get("cols", 0) or 0) == 2),
    dict(charts=["bar_race", "line_race", "gapminder"], rule_id="HC-18",
         why="动态竞赛图要求多年数据（期数 ≥ 5）且载体支持动画（web / ppt）",
         ok=lambda p: int(p.get("n_periods", 0) or 0) >= 5 and p.get("medium") in ("web", "ppt")),
    dict(charts=["panel", "ribbon", "stacked_panel_bar"], rule_id="HC-19",
         why="面板图/阴影柱形图要求多类别 × 多时间点（类别 ≥ 3 且期数 ≥ 3）",
         ok=lambda p: int(p.get("n_categories", 0) or 0) >= 3 and int(p.get("n_periods", 0) or 0) >= 3),
    dict(charts=["profit_loss", "area_vertical"], rule_id="HC-20",
         why="盈亏图要求数据有正有负",
         ok=lambda p: bool(p.get("positive_negative"))),
    dict(charts=["gantt"], rule_id="HC-21",
         why="甘特图要求任务有明确的开始与结束时间",
         ok=lambda p: bool(p.get("has_start_end")) and bool(p.get("milestones"))),
    dict(charts=["data_bar", "mini_pie", "cell_bubble", "updown"], rule_id="HC-22",
         why="表格可视化要求输出载体是表格（Excel 单元格内）",
         ok=lambda p: bool(p.get("in_table")) or p.get("medium") == "excel" and bool(p.get("in_table"))),
    dict(charts=["rose"], rule_id="HC-23",
         why="玫瑰图要求多类别（≥5）单指标，且接受极坐标呈现",
         ok=lambda p: int(p.get("n_categories", 0) or 0) >= 5),
    dict(charts=["cluster_stack"], rule_id="HC-24",
         why="簇堆图要求多类别 × 多系列，且需同时簇状与堆积呈现",
         ok=lambda p: int(p.get("n_categories", 0) or 0) >= 2 and int(p.get("n_measures", 1) or 1) >= 3),
    dict(charts=["smooth_area"], rule_id="HC-25",
         why="平滑面积图要求时间序列（期数 ≥ 3）",
         ok=lambda p: bool(p.get("time_series")) and int(p.get("n_periods", 0) or 0) >= 3),
    dict(charts=["bar_label", "column_label", "column_pie", "column_bubble", "lollipop"], rule_id="HC-26",
         why="条签/柱签/柱饼/柱泡/棒棒糖图要求 1 个绝对值 + 1 个相对值（共 2 个指标）",
         ok=lambda p: int(p.get("n_measures", 1) or 1) == 2 or p.get("intent") == "abs_plus_rel"),
    dict(charts=["total_part_bar"], rule_id="HC-27",
         why="总分条形图要求「1 个总量 + 多个分量」结构",
         ok=lambda p: bool(p.get("has_total_and_parts"))),
    dict(charts=["waffle_multi"], rule_id="HC-28",
         why="多类别华夫图要求多类别（≥3）占比数据",
         ok=lambda p: int(p.get("n_categories", 0) or 0) >= 3),
    # -------- 以下三条来自《HR 驾驶舱选型指南》：名单原则 / 感知精度 / 时序边界 --------
    dict(charts=_TRUE_CHARTS, rule_id="HC-29",
         why="个体名单（一行一人）禁止画图：问题的答案是「一群人」而不是「模式」——"
             "138 人的风险池画成柱状图后你不知道该找谁谈话。改用表格 / 名单 + 风险着色 + 可点击",
         ok=lambda p: not p.get("is_roster")),
    dict(charts=_LOW_PRECISION, rule_id="HC-30",
         why="要求精确读数时不可用低精度编码（角度/面积/颜色深浅的判读精度远低于长度与位置）。"
             "感知精度层级：位置 > 长度 > 角度 > 面积 > 颜色。改条形图/柱状图，或明确配 tooltip + 数据标签补偿",
         ok=lambda p: p.get("precision") != "exact"),
    dict(charts=["area_vertical", "ribbon", "panel", "stacked_panel_bar", "gantt"], rule_id="HC-31",
         why="面积/面板/甘特类图要求真时间轴——非时序类目强行连线会伪造出「不存在的连续性」",
         ok=lambda p: bool(p.get("time_series"))),
]


# ---------------------------------------------------------------------------
# 3. 打分规则
# ---------------------------------------------------------------------------
def _mt(p, t):
    return t in (p.get("measure_types") or [])


RULES = [
    # ---------- 基础数据形态（R-01 ~ R-19） ----------
    dict(id="R-01", desc="单一绝对值 + 类别 ≤ 8 + 比较目的 → 基础柱形图优先"
                         "（有目标值 / 面板时序 / 里程碑 / 二维构成时让位给专用图表）",
         when=lambda p: p.get("n_measures") == 1 and _mt(p, "absolute")
         and p.get("n_categories", 0) <= 8 and p.get("intent") in ("compare", "rank", None)
         and not p.get("has_target") and not p.get("panel_multi_series")
         and not p.get("milestones") and not p.get("two_dim_composition"),
         score={"column": 30, "bar": 24}),
    dict(id="R-02", desc="类别名称长或类别数 > 5 → 条形图优于柱形图",
         when=lambda p: (p.get("n_categories", 0) or 0) > 5 or bool(p.get("long_labels")),
         score={"bar": 12, "column": -8}),
    dict(id="R-03", desc="类别数 > 8 → 柱形图密集失效，转条形图/矩阵气泡图",
         when=lambda p: (p.get("n_categories", 0) or 0) > 8,
         score={"column": -25, "bar": 6, "bubble_matrix": 8}),
    dict(id="R-04", desc="构成占比（合计 100%）→ 百分比堆积条形图 + 增长箭头为最优选"
                         "（二维构成时让位给马赛克图）",
         when=lambda p: p.get("intent") == "composition" and not p.get("two_dim_composition"),
         score={"stacked100_bar": 30, "pie": 12, "treemap": 4, "waffle_multi": 6}),
    dict(id="R-05", desc="构成占比且类别 > 5 → 饼图检索效率骤降，扣分",
         when=lambda p: p.get("intent") == "composition" and (p.get("n_categories", 0) or 0) > 5,
         score={"pie": -20, "stacked100_bar": 6}),
    dict(id="R-06", desc="两组百分比对比 → 百分比堆积图 + 麦肯锡标签法（禁止双饼图）",
         when=lambda p: p.get("intent") == "compare_two_groups_pct",
         score={"stacked100_bar": 32, "waterfall": 12, "slope": 8, "pie": -25}),
    dict(id="R-07", desc="上限 100% 的百分比指标（完成率/渗透率）→ 温度计样式安全图表",
         when=lambda p: _mt(p, "capped_pct"),
         score={"thermometer": 30, "bar": 8, "waffle": 6}),
    dict(id="R-08", desc="时间序列且期数 ≥ 4 → 折线图",
         when=lambda p: p.get("time_series") and (p.get("n_periods", 0) or 0) >= 4,
         score={"line": 35, "smooth_area": 22, "column": -10}),
    dict(id="R-09", desc="恰好两期多项目差异 → 偏差图三合一（最优）",
         when=lambda p: (p.get("n_periods", 0) or 0) == 2 and (p.get("n_categories", 0) or 0) >= 3
         and p.get("intent") in ("two_period_diff", "compare", None),
         score={"variance": 30, "slope": 14, "dumbbell": 12, "spike": 10, "tadpole": 10}),
    dict(id="R-10", desc="两期趋势变化（非构成）→ 斜率图 / 滑珠图",
         when=lambda p: (p.get("n_periods", 0) or 0) == 2 and p.get("intent") == "trend",
         score={"slope": 26, "dumbbell": 18, "spike": 8}),
    dict(id="R-11", desc="二分发散 / 左右对称调查数据 → 蝴蝶图",
         when=lambda p: p.get("intent") == "survey_bipolar" or p.get("bipolar") or p.get("symmetric"),
         score={"butterfly": 35, "stacked100_bar": 8, "dumbbell": 6}),
    dict(id="R-12", desc="两个同类指标在多类别上的差距 → 滑珠图（强烈推荐）",
         when=lambda p: p.get("intent") == "two_metric_gap" or (
             p.get("n_measures") == 2 and all(t == "absolute" for t in (p.get("measure_types") or []))),
         score={"dumbbell": 34, "column": 4, "horizontal_bubble": 10}),
    dict(id="R-13", desc="1 绝对值 + 1 相对值 → 条泡图/条签图/柱泡图/棒棒糖图",
         when=lambda p: p.get("intent") == "abs_plus_rel" or (
             p.get("n_measures") == 2 and _mt(p, "absolute") and (_mt(p, "share") or _mt(p, "capped_pct"))),
         score={"bar_bubble": 26, "bar_label": 24, "column_bubble": 20, "column_label": 18,
                "lollipop": 18, "column_pie": 16, "combo_dual_axis": 10, "column_line": 12}),
    dict(id="R-14", desc="m×n 二维数据表（行≥3 且 列≥3）→ 矩阵气泡图（万能图表）",
         when=lambda p: (p.get("rows", 0) or 0) >= 3 and (p.get("cols", 0) or 0) >= 3,
         score={"bubble_matrix": 34, "quadrant_square": 4}),
    dict(id="R-15", desc="相关性 / 分布分析 → 散点图（可加参考线做象限图）",
         when=lambda p: p.get("intent") in ("correlation", "distribution"),
         score={"scatter": 30, "bubble": 16, "scatter_quadrant": 12}),
    dict(id="R-16", desc="二八分析 → 帕累托图",
         when=lambda p: p.get("intent") == "pareto",
         score={"pareto": 32, "bar": 10}),
    dict(id="R-17", desc="构成拆解 / 盈亏桥接 → 瀑布图（水平版更适合因素分解）",
         when=lambda p: p.get("intent") == "contribution_bridge" or p.get("has_start_end"),
         score={"waterfall": 26, "waterfall_h": 30, "waterfall_stacked": 16}),
    dict(id="R-18", desc="实际 vs 目标（已定义目标值）→ 子弹图",
         when=lambda p: p.get("has_target"),
         score={"bullet": 26, "bar": 6}),
    dict(id="R-19", desc="三个数值变量（x/y/规模）→ 气泡图",
         when=lambda p: int(p.get("n_numeric_vars", 0) or 0) >= 3,
         score={"bubble": 24, "gapminder": 8}),

    # ---------- 扩展数据形态（R-20 ~ R-40） ----------
    dict(id="R-20", desc="单个百分比值 → 华夫图 / 方块百分比图（信息图表风格）",
         when=lambda p: bool(p.get("single_pct")),
         score={"waffle": 30, "square_pie": 26, "bubble_pie": 18, "arrow_donut": 14,
                "gear_donut": 12, "info_pie": 12}),
    dict(id="R-21", desc="两个维度的构成占比 → 马赛克图 / 不等宽柱形图",
         when=lambda p: bool(p.get("two_dim_composition")),
         score={"marimekko": 32, "marimekko_h": 26, "vary_width_column": 20, "bar_mekko": 16}),
    dict(id="R-22", desc="多类别 × 多时间序列 → 面板图 / 阴影柱形图（高频核心）",
         when=lambda p: bool(p.get("panel_multi_series")) or (
             (p.get("n_categories", 0) or 0) >= 3 and (p.get("n_periods", 0) or 0) >= 3),
         score={"panel": 30, "ribbon": 32, "stacked_panel_bar": 20}),
    dict(id="R-23", desc="排名变化 + 增长率 → 斜率条形图 / 阴影柱形图",
         when=lambda p: p.get("intent") == "rank_change" or bool(p.get("rank_change")),
         score={"slope_bar": 30, "ribbon": 24, "dumbbell": 8}),
    dict(id="R-24", desc="包含关系 + 量级悬殊 → 嵌套方块图 / 嵌套气泡图 / 金字塔图",
         when=lambda p: bool(p.get("nesting")),
         score={"nested_square": 30, "nested_bubble": 26, "pyramid": 18}),
    dict(id="R-25", desc="流向 / 转化数据 → 桑基图",
         when=lambda p: bool(p.get("flow")),
         score={"sankey": 40}),
    dict(id="R-26", desc="时间节点 + 事件（里程碑）→ 时间线 / 纵向时间线",
         when=lambda p: bool(p.get("milestones")) or p.get("intent") == "milestone",
         score={"timeline": 30, "timeline_v": 24, "timeline_bubble": 14}),
    dict(id="R-27", desc="项目任务 + 起止时间 → 甘特图",
         when=lambda p: bool(p.get("milestones")) and bool(p.get("has_start_end")),
         score={"gantt": 34, "timeline": 6}),
    dict(id="R-28", desc="多年动态变化（期数 ≥ 5 且载体支持动画）→ 动态竞赛图",
         when=lambda p: bool(p.get("animated")) and (p.get("n_periods", 0) or 0) >= 5,
         score={"bar_race": 30, "line_race": 26, "gapminder": 16}),
    dict(id="R-29", desc="矩阵 / 象限分析 → 散点图+四象限 / 四象限方块图",
         when=lambda p: bool(p.get("quadrant")) or p.get("intent") == "quadrant",
         score={"scatter_quadrant": 30, "quadrant_square": 22, "scatter": 10}),
    dict(id="R-30", desc="有正有负的盈亏数据 → 盈亏图 / 垂直面积图",
         when=lambda p: bool(p.get("positive_negative")),
         score={"profit_loss": 32, "area_vertical": 16}),
    dict(id="R-31", desc="多类别需同时簇状 + 堆积 → 簇堆图",
         when=lambda p: bool(p.get("cluster_stack")),
         score={"cluster_stack": 32, "stacked100_bar": 6}),
    dict(id="R-32", desc="表格内嵌可视化需求 → 数据条 / 小饼图 / 升降符",
         when=lambda p: bool(p.get("in_table")),
         score={"data_bar": 30, "mini_pie": 20, "cell_bubble": 16, "updown": 14}),
    dict(id="R-33", desc="极坐标比较 → 玫瑰图",
         when=lambda p: bool(p.get("polar")),
         score={"rose": 28, "bar": 4}),
    dict(id="R-34", desc="1 个总量 + 多个分量 → 总分条形图",
         when=lambda p: bool(p.get("has_total_and_parts")),
         score={"total_part_bar": 30, "waterfall_h": 12}),
    dict(id="R-35", desc="两期多类别且需「既有大小又有变化」→ 蝌蚪柱形图 / 尖刀图",
         when=lambda p: (p.get("n_periods", 0) or 0) == 2 and (p.get("n_categories", 0) or 0) >= 4
         and p.get("intent") in ("two_period_diff", "trend"),
         score={"tadpole": 16, "spike": 18, "variance": 6}),
    dict(id="R-36", desc="媒体传播 / 大众受众 + 单指标多类别 → 山峰图（视觉优先）",
         when=lambda p: p.get("audience") == "public" and (p.get("n_measures") or 1) == 1
         and (p.get("n_categories", 0) or 0) >= 4,
         score={"hill": 18, "lollipop": 10, "bar": 4}),
    dict(id="R-37", desc="多类别排名（非时间序列）→ 跑道图",
         when=lambda p: p.get("intent") == "rank" and not p.get("time_series"),
         score={"runway": 10, "bar": 6}),
    dict(id="R-38", desc="需同时看构成与排名变化 → 堆积瀑布图",
         when=lambda p: p.get("intent") in ("contribution_bridge",) and bool(p.get("panel_multi_series")),
         score={"waterfall_stacked": 20, "ribbon": 10}),
    dict(id="R-39", desc="多类别单指标且需气泡呈现差异 → 水平气泡图",
         when=lambda p: (p.get("n_measures") or 1) == 1 and (p.get("n_categories", 0) or 0) >= 4
         and p.get("intent") in ("compare", "rank", "two_metric_gap"),
         score={"horizontal_bubble": 10, "lollipop": 8}),
    dict(id="R-40", desc="同一 m×n 表格且需看构成 → 矩阵气泡图叠加颜色/饼图",
         when=lambda p: (p.get("rows", 0) or 0) >= 3 and (p.get("cols", 0) or 0) >= 3
         and bool(p.get("two_dim_composition")),
         score={"bubble_matrix": 10, "marimekko": 10}),
    # ---------- 族⑦ 非图表 与 感知精度（R-41 ~ R-46，来自《HR 驾驶舱选型指南》）----------
    dict(id="R-41", desc="个体名单（一行一人）→ 表格 / 名单：图用来发现模式，表格用来驱动行动",
         when=lambda p: bool(p.get("is_roster")),
         score={"table_list": 60, "bar": -30, "column": -30}),
    dict(id="R-42", desc="单个汇总数字 → KPI 大数字卡（可加同比角标 + 迷你趋势线）",
         when=lambda p: bool(p.get("single_value")),
         score={"kpi_card": 55, "thermometer": 16, "waffle": 8}),
    dict(id="R-43", desc="单实体多属性（员工画像）→ 档案卡 KV + 迷你折线（禁止雷达图）",
         when=lambda p: bool(p.get("single_entity")),
         score={"profile_card": 50, "kpi_card": 12}),
    dict(id="R-44", desc="按语义分组的行动项（预警中心）→ 预警卡片组",
         when=lambda p: bool(p.get("action_items")),
         score={"alert_cards": 50, "table_list": 12}),
    dict(id="R-45", desc="有序类目（职级/学历/年龄档）→ 保序呈现：条形/柱状按等级序排列，禁止按值降序",
         when=lambda p: bool(p.get("ordered_categories")),
         score={"bar": 10, "column": 8}),
    dict(id="R-46", desc="需精确读数（比较数值大小）→ 长度/位置编码优先，低精度图出局（见 HC-30）",
         when=lambda p: p.get("precision") == "exact",
         score={"bar": 14, "column": 12}),
]

# 上下文修正规则（载体 / 受众 / 刷新需求）
CONTEXT_RULES = [
    dict(id="C-01", desc="对外分发（尤其 WPS 环境）→ 高级图表可能显示异常，扣分并回归基础图表",
         when=lambda p: p.get("medium") in ("external", "wechat", "print"),
         score={t: -14 for t in CATALOG if CATALOG[t]["tier"] == "advanced"}),
    dict(id="C-02", desc="受众为高层/大众 → 优先熟悉的基础图表",
         when=lambda p: p.get("audience") in ("exec", "public"),
         score={"column": 6, "bar": 8, "line": 6, "pie": 4}),
    dict(id="C-03", desc="专业同行受众 → 允许使用高级图表提升信息密度",
         when=lambda p: p.get("audience") == "peer",
         score={"bubble_matrix": 6, "dumbbell": 4, "slope": 4, "panel": 4, "ribbon": 4}),
    dict(id="C-04", desc="数据需持续自动刷新 → 排除不能自动刷新的叠加饼图",
         when=lambda p: p.get("refresh"),
         score={"bar_pie": -18, "column_pie": -18}),
    dict(id="C-05", desc="未配备图表增强插件 → 高级图表需改用原生/网页实现，降级提示",
         when=lambda p: p.get("excel_impl") is False,
         score={t: -6 for t in CATALOG if CATALOG[t]["tier"] == "advanced"}),
    dict(id="C-06", desc="未识别到有效意图 → 回落到万能/安全图表（矩阵气泡图 or 温度计样式）",
         when=lambda p: p.get("intent") in (None, "unknown", ""),
         score={"bubble_matrix": 10, "bar": 6}),
    dict(id="C-07", desc="静态载体（Excel/打印/公众号）→ 动画类图表一律降权",
         when=lambda p: p.get("medium") in ("excel", "print", "wechat", "external"),
         score={"bar_race": -40, "line_race": -40, "gapminder": -40}),
    dict(id="C-08", desc="正式汇报/高管受众 → 装饰性信息图表（齿轮圆环、信息饼图、山峰图）降权",
         when=lambda p: p.get("audience") == "exec" or p.get("medium") in ("external", "print"),
         score={"gear_donut": -12, "info_pie": -12, "hill": -10, "arrow_donut": -6}),
    dict(id="C-09", desc="媒体/公众号传播 → 视觉优先的信息图表加分",
         when=lambda p: p.get("medium") in ("wechat",) or p.get("audience") == "public",
         score={"waffle": 8, "square_pie": 6, "hill": 8, "info_pie": 6, "lollipop": 6}),
]

# ---------------------------------------------------------------------------
# 4. 视觉风格决策
# ---------------------------------------------------------------------------
STYLE_RULES = {
    "palette": [
        dict(id="S-P1", desc="单一指标类别比较 → 单色梯度（深浅表量级），避免彩虹色",
             when=lambda p: (p.get("n_measures") or 1) == 1 and p.get("intent") in ("compare", "rank", None),
             value="单色梯度（主色 1 档 + 灰度弱化其余）"),
        dict(id="S-P2", desc="两期 / 两指标对比 → 双色对比（本期高饱和 vs 对比期灰/浅）",
             when=lambda p: (p.get("n_periods", 0) or 0) == 2 or (p.get("n_measures") or 1) == 2,
             value="双色对比（本期=主色，对比期=中性灰/浅色）"),
        dict(id="S-P3", desc="构成占比 → 分类色（≤6 类，按量级降序分配明度）",
             when=lambda p: p.get("intent") in ("composition", "compare_two_groups_pct")
             or bool(p.get("two_dim_composition")),
             value="分类色（≤6 色，重点项强调色，其余中性色）"),
        dict(id="S-P4", desc="二分发散 / 差异 → 发散色（正红负绿 or 正蓝负橙）",
             when=lambda p: p.get("intent") in ("survey_bipolar", "two_period_diff")
             or p.get("bipolar") or bool(p.get("positive_negative")),
             value="发散色（正向/负向双极 + 中间项中性灰）"),
        dict(id="S-P5", desc="金融/行情语境 → 遵循 A 股惯例：涨=红，跌=绿",
             when=lambda p: p.get("domain") in ("finance", "stock", "market"),
             value="语义色（涨红 #C0392B / 跌绿 #27AE60）"),
        dict(id="S-P6", desc="流向 / 阶段类图表 → 分阶段渐变色（体现流转方向）",
             when=lambda p: bool(p.get("flow")) or bool(p.get("milestones")),
             value="分阶段渐变色（按流向/时间顺序由浅至深）"),
    ],
    "label": [
        dict(id="S-L1", desc="类别 ≤ 6 → 直接标签就近标注，取代图例",
             when=lambda p: (p.get("n_categories", 0) or 0) <= 6,
             value="直接标签（就近标注类别名，删除图例）"),
        dict(id="S-L2", desc="两期 / 差异分析 → 麦肯锡增长箭头（箭头+椭圆增长率标签）",
             when=lambda p: (p.get("n_periods", 0) or 0) == 2
             or p.get("intent") in ("two_period_diff", "compare_two_groups_pct"),
             value="麦肯锡标签法·增长箭头（数据驱动，禁止手绘形状）"),
        dict(id="S-L3", desc="构成占比 → 值+% 双标注，并用「100%=」替代 Y 轴",
             when=lambda p: p.get("intent") in ("composition", "compare_two_groups_pct"),
             value="值+% 双标注 + 「100%=」替代 Y 轴刻度"),
        dict(id="S-L4", desc="类别 > 6 → 保留图例 + 仅标注极值与目标线",
             when=lambda p: (p.get("n_categories", 0) or 0) > 6,
             value="图例保留 + 仅标注最大值/最小值/目标值"),
        dict(id="S-L5", desc="时间序列多系列 → 尾点标签取代图例",
             when=lambda p: p.get("time_series") and (p.get("n_periods", 0) or 0) >= 4,
             value="尾点标签（线尾直接标注系列名，删除图例）"),
    ],
    "grid": [
        dict(id="S-G1", desc="对外汇报 / 高管受众 → 极简（去网格线、淡化坐标轴）",
             when=lambda p: p.get("audience") in ("exec", "public") or p.get("medium") in ("ppt", "external"),
             value="极简（去除网格线，仅保留基线，坐标轴淡化）"),
        dict(id="S-G2", desc="专业分析 / 网页交互 → 商务（横向网格线 + 悬浮提示）",
             when=lambda p: p.get("audience") == "peer" or p.get("medium") in ("web", "excel"),
             value="商务（横向淡网格 + 数据悬浮提示）"),
    ],
    "medium_fit": {
        "excel": "Excel 原生图表（对外分发优先）/ 通用图表插件",
        "ppt": "大字号（≥18pt）+ 强对比色，标题写结论句而非指标名",
        "web": "交互式 HTML（悬浮提示 + 图例筛选 + 下载 PNG）；动态竞赛图仅此处可行",
        "wechat": "纯内联 SVG / table 绘制，禁止外部图片与 CDN 依赖",
        "external": "仅基础图表 + 嵌入字体，避免插件依赖",
        "print": "灰度友好 + 300dpi 导出，避免仅靠颜色区分",
    },
}

# 分析力增强工具箱（麦肯锡标签法 + 标签/辅助功能，来自完整清单第六~八节）
ENHANCEMENT_RULES = [
    ("两期 / 差异分析", lambda p: (p.get("n_periods", 0) or 0) == 2
     or p.get("intent") in ("two_period_diff", "compare_two_groups_pct"),
     "麦肯锡标签法·增长箭头（簇状/堆积各有按钮，数据驱动可自动刷新）"),
    ("两期且需标示倍数", lambda p: (p.get("n_periods", 0) or 0) == 2 and (p.get("n_categories", 0) or 0) <= 4,
     "簇状增长箭头 / 簇状字符箭头（标示差异与倍数关系）"),
    ("构成占比", lambda p: p.get("intent") in ("composition", "compare_two_groups_pct"),
     "值+% 双标注 + 「100%=」替代 Y 轴 + 合计标签（Σ键）"),
    ("类别 ≤ 6", lambda p: 0 < (p.get("n_categories", 0) or 0) <= 6,
     "直接标签就近标注取代图例"),
    ("类别比较且类别 ≥ 3", lambda p: p.get("intent") in ("compare", "rank")
     and (p.get("n_categories", 0) or 0) >= 3,
     "参考线 / 平均线（分为高于/低于平均两类）"),
    ("已定义目标值", lambda p: bool(p.get("has_target")),
     "子弹图目标线 + 优良差评价区间（不达标自动红点提示）"),
    ("时间序列多系列", lambda p: p.get("time_series") and (p.get("n_periods", 0) or 0) >= 4,
     "尾点标签取代图例 + 标签避重"),
    ("类别名称长", lambda p: bool(p.get("long_labels")),
     "「条形之间」或「左对齐」处理轴标签，避免拥挤"),
    ("柱形图且类别标签长", lambda p: bool(p.get("long_labels")) and (p.get("n_categories", 0) or 0) > 6,
     "台阶式标签 / 斜拉索标签 / x 轴刻度线错落"),
    ("含负数值", lambda p: bool(p.get("positive_negative")),
     "对侧显示（负数自动换到轴另一侧）"),
    ("饼图/圆环图", lambda p: p.get("intent") == "composition" and (p.get("n_categories", 0) or 0) <= 5,
     "内外标签 / 水平标签排列，避免引线"),
    ("逐年/逐期变化", lambda p: (p.get("n_periods", 0) or 0) >= 3,
     "环比箭头（逐期变化率自动标注）"),
    ("表格内嵌", lambda p: bool(p.get("in_table")),
     "数据条 / 小饼图 / 升降符 / 单元格气泡图（表格可视化）"),
    ("构成+排名双需求", lambda p: bool(p.get("panel_multi_series")),
     "自动排名 + 部分系列阴影 + CAGR 标签列"),
    ("需双重信息映射", lambda p: bool(p.get("two_dim_composition")) or (p.get("rows", 0) or 0) >= 3,
     "叠加颜色（颜色映射第二维度）+ 叠加饼图"),
]

# ---------------------------------------------------------------------------
# 5. 决策主流程
# ---------------------------------------------------------------------------
def evaluate(profile: dict) -> dict:
    p = dict(profile or {})
    p.setdefault("n_measures", 1)
    p.setdefault("measure_types", ["absolute"])
    p.setdefault("n_categories", 0)
    p.setdefault("medium", "excel")
    p.setdefault("audience", "peer")
    p.setdefault("intent", None)

    scores = {c: 0.0 for c in CATALOG}
    hits = {c: [] for c in CATALOG}

    for group in (RULES, CONTEXT_RULES):
        for r in group:
            try:
                fired = bool(r["when"](p))
            except Exception:
                fired = False
            if not fired:
                continue
            for chart, w in r["score"].items():
                if chart in scores:
                    scores[chart] += w
                    hits[chart].append({"rule": r["id"], "desc": r["desc"], "weight": w})

    # 硬约束：不可行图表移出候选
    pre_scores = dict(scores)
    _hc_blocked = {}   # chart -> 命中的硬约束
    for hc in HARD_CONSTRAINTS:
        try:
            ok = bool(hc["ok"](p))
        except Exception:
            ok = True
        if ok:
            continue
        for c in hc["charts"]:
            _hc_blocked.setdefault(c, hc)
            scores.pop(c, None)

    # 「数据不支持（已排除）」段刻意保持极简，避免清单刷屏：
    #   USER 模式 → 只报用户点名的那个图；AUTO 模式 → 报「数据本来最想要」的至多 2 个。
    # 排序依据是「单条规则给出的最高权重」而不是净得分——饼图在 8 类构成下净分为负
    # （R-04 +12 被 R-05 -20 抵消），但它恰恰是用户最可能期待、也最需要被告知不可行的图。
    def _max_weight(c):
        return max((h["weight"] for h in (hits.get(c) or [])), default=0)

    if p.get("user_chart") in _hc_blocked:
        _report = [p["user_chart"]]
    else:
        _report = [c for c in sorted(_hc_blocked, key=lambda c: (-_max_weight(c), -pre_scores.get(c, 0), c))
                   if _max_weight(c) >= 10][:2]
    infeasible = [{"chart": c, "rule": _hc_blocked[c]["rule_id"], "why": _hc_blocked[c]["why"]}
                  for c in _report]

    # 排序键：得分 → 图表层级（基础优先，符合第四节铁律）→ 单条规则最高权重（专用信号强）→ 名称
    # 纯按名称做同分裁决会得出"子弹图输给条形图"这类任意结果，必须给可解释的次序
    _TIER_ORDER = {"basic": 0, "nonchart": 1, "advanced": 2}

    def _rank_key(item):
        c, s = item
        _w = max((h["weight"] for h in (hits.get(c) or [])), default=0)
        return (-s, _TIER_ORDER.get(CATALOG[c].get("tier"), 3), -_w, c)

    ranked = sorted(scores.items(), key=_rank_key)
    total_positive = sum(v for v in scores.values() if v > 0) or 1.0

    def pack(chart, score):
        meta = CATALOG[chart]
        conf = round(min(0.97, max(0.25, score / max(total_positive, abs(score) or 1) * 1.6)), 2)
        return {
            "chart": chart,
            "name": meta["name"],
            "tier": meta["tier"],
            "family": meta["family"],
            "score": round(score, 1),
            "confidence": conf,
            "best_for": meta["best_for"],
            "reasons": hits.get(chart, []),
            "caveats": meta["caveats"],
            "why_not": meta["caveats"],
            "excel_impl": meta["excel_impl"],
            "source": "user" if chart == p.get("user_chart") else "auto",
        }

    candidates = [pack(c, s) for c, s in ranked if s > 0]
    if not candidates:  # 极端情况：无正向命中 → 万能/安全图表兜底
        fallback = "bubble_matrix" if (p.get("rows", 0) or 0) >= 2 and (p.get("cols", 0) or 0) >= 2 else "bar"
        candidates = [pack(fallback, 0.0)]

    primary = candidates[0]
    alternatives = candidates[1:4]

    # ---- 模式判定与用户优先权 ----
    user_chart = p.get("user_chart")
    user_style = p.get("user_style") or {}
    mode = "USER" if user_chart else ("HYBRID" if user_style else "AUTO")
    user_override = None

    if user_chart:
        if user_chart not in CATALOG:
            user_override = dict(status="unknown_chart",
                                 note=f"「{user_chart}」不在图表目录中；已按用户意图执行，但需人工确认实现方式")
            primary = dict(primary)
            primary["name"] = f"{user_chart}（用户指定，目录外）"
        else:
            blocked = next((x for x in infeasible if x["chart"] == user_chart), None)
            auto_pick = primary["chart"]
            if blocked:
                user_override = dict(status="infeasible", rule=blocked["rule"], why=blocked["why"],
                                     note="数据不支持该图表，必须调整图表类型或先转换数据（硬性阻断，已如实告知，未擅自替换）")
            elif user_chart != auto_pick:
                user_override = dict(status="accepted_with_note",
                                     auto_pick=auto_pick, auto_pick_name=CATALOG[auto_pick]["name"],
                                     note=f"已按用户指定执行「{CATALOG[user_chart]['name']}」；自动推荐为「{CATALOG[auto_pick]['name']}」，仅供参考")
            else:
                user_override = dict(status="aligned", note="用户指定与自动推荐一致")
            primary = pack(user_chart, pre_scores.get(user_chart, 0.0))
            alternatives = [c for c in candidates if c["chart"] != user_chart][:2]
    elif mode == "HYBRID":
        user_override = dict(status="style_only",
                             note="用户仅指定风格，图表类型由自动推荐产出（混合模式：类型=AUTO，风格=USER）")

    # ---- 风格决策 ----
    # 备选的「为什么不选它」：按场景动态生成，而不是照抄静态注意项
    # （静态注意项会出现"只有 5 类却说类别>15 时截断"这种驴唇不对马嘴的理由）
    _pk = [h for h in (hits.get(primary["chart"]) or []) if h["weight"] > 0]
    for _a in alternatives:
        _ck = {h["rule"] for h in (hits.get(_a["chart"]) or [])}
        _diff = sorted([h for h in _pk if h["rule"] not in _ck], key=lambda h: -h["weight"])
        _parts = []
        if _diff:
            _d = _diff[0]["desc"].split("（")[0].strip().rstrip("→").strip()
            if len(_d) > 22:
                _d = _d[:22] + "…"
            _parts.append("没拿到主选的关键分「%s」(+%g)" % (_d, _diff[0]["weight"]))
        _cv = CATALOG[_a["chart"]]["caveats"]
        if ("类别" in _cv or "类目" in _cv) and int(p.get("n_categories") or 0) <= 5:
            _cv = ""   # 类目数本来就少时，类别数类注意项不成立
        if _cv:
            _parts.append(_cv)
        _a["why_not"] = "；".join(_parts) or (
            "与主选同源规则、形态相近，本场景下主选更贴切" if (hits.get(_a["chart"]) or [])
            else "本场景无正向规则命中，仅作形态备选")

    style = {}
    # 顶层先定风格模式（Glance / Lupi / Basics，见 style-playbook.md 第 0 节）：
    # 风格 = 读者意图的函数。放在最前面，配色/标签/网格规则受它约束。
    if p.get("audience") == "exec" or p.get("medium") in ("ppt", "wechat", "external") \
            or (p.get("medium") == "web" and p.get("refresh")):
        _mode, _mode_why = "Glance", "读者要几秒看懂（高管/汇报/快速滑动场景）"
    elif p.get("medium") == "print":
        _mode, _mode_why = "Lupi", "纸质/长文场景，留白 + 细节 + 旁注更耐读"
    else:
        _mode, _mode_why = "Basics", "同行自读，熟悉的图表轮廓最高效"
    style["mode"] = {"rule": "S-MODE", "value": _mode, "why": _mode_why}

    for key in ("palette", "label", "grid"):
        picked = None
        for r in STYLE_RULES[key]:
            try:
                if r["when"](p):
                    picked = {"rule": r["id"], "value": r["value"], "why": r["desc"]}
                    break
            except Exception:
                continue
        if picked is None:
            default = {"palette": "单色梯度（主色 + 灰度）",
                       "label": "直接标签（就近标注，删除图例）",
                       "grid": "商务（横向淡网格）"}[key]
            picked = {"rule": "S-DEFAULT", "value": default, "why": "未命中特定规则，采用默认风格"}
        if key in user_style:
            picked = {"rule": "USER-OVERRIDE", "value": user_style[key],
                      "why": "用户指定风格，优先级最高",
                      "auto_value": picked["value"]}
        style[key] = picked
    style["medium_fit"] = STYLE_RULES["medium_fit"].get(p.get("medium"), "按载体常规处理")

    # ---- 分析力增强建议 ----
    enhancements = []
    for _, cond, text in ENHANCEMENT_RULES:
        try:
            if cond(p):
                enhancements.append(text)
        except Exception:
            continue

    # ---- 实现通道 ----
    if p.get("medium") == "wechat":
        impl = "纯内联 SVG / table 绘制（禁止外部图片与 CDN），配色走既定公众号配色体系"
    elif p.get("medium") == "web":
        impl = "生成交互式 HTML（悬浮提示 + 图例筛选 + 下载 PNG）"
    elif p.get("medium") == "ppt":
        impl = "PPT 内嵌图表，字号 ≥18pt，标题写结论句"
    else:
        impl = primary["excel_impl"]

    # ---- 风险提示 ----
    warnings = []
    if p.get("medium") in ("external", "wechat", "print") and primary["tier"] == "advanced":
        warnings.append("外发环境（尤其 WPS）可能无法正确渲染插件类高级图表，建议改用基础图表或确认对方已安装 功能对等的图表插件")
    if primary["chart"] in ("column_pie", "bar_pie") and p.get("refresh"):
        warnings.append("叠加小饼图不随数据自动刷新，数据更新后需重新映射")
    if primary["chart"] == "stacked100_bar":
        warnings.append("百分比堆积图中间系列缺少对齐基准，必要时改用悬空堆积图（温度计样式）")
    if primary["chart"] in ("bar_race", "line_race", "gapminder") and p.get("medium") not in ("web", "ppt"):
        warnings.append("动态竞赛图需要动画载体，Excel 静态 / 打印 / 公众号场景不可行，改用面板图或斜率图等静态替代")
    if primary["chart"] in ("waffle", "square_pie", "gear_donut", "info_pie", "arrow_donut") and (
            p.get("audience") == "exec" or p.get("medium") in ("external", "print")):
        warnings.append("装饰性信息图表精度低，正式汇报/对外场景建议改用精确的百分比堆积条形图或温度计样式")
    if primary["chart"] == "rose":
        warnings.append("玫瑰图角度+半径双重编码易误读，精确比较场景建议改用条形图")

    # ---- 通用风险提示（不依赖特定图表，覆盖基础图表的常见场景）----
    # 上面 6 条是「特定图表专属」规则，条形图/柱形图等基础场景一条都不命中，
    # 导致选型卡的「风险提示」段长期为空。以下规则按数据形态/载体/置信度触发。
    _n_cat = int(p.get("n_categories") or 0)
    if _n_cat >= 12 and p.get("medium") != "web" and primary.get("family") != "非图表":
        warnings.append(
            "类别数 %d 已超出单图舒适区，标签易重叠：建议截断为 Top N + 「其他」，"
            "或改用横向条形图并缩小字号" % _n_cat)
    # 注意：USER 模式下主选是用户点名的，置信度低不代表画像不足，
    # 而是「数据不支持这个选择」——两种成因要说不同的话，不能共用一条。
    _ovr = user_override or {}
    if _ovr.get("status") == "infeasible":
        _alt = alternatives[0] if alternatives else None
        _fix = ("，首选修正方案「%s」（%s）" % (_alt["name"], _alt["excel_impl"])
                if _alt else "")
        warnings.append(
            "已按用户指定执行，但数据不支持该图表（成因见用户覆盖记录的 HC 编号，"
            "不是画像信息不足）：正式交付前建议按修正路径换图%s" % _fix)
    elif float(primary.get("confidence") or 0) < 0.5:
        warnings.append(
            "主选置信度 < 0.5，数据画像信息不足（多为分析目的或指标口径不明确）："
            "先向用户确认分析目的再定稿，不要直接给结论")
    if p.get("has_target") and primary["chart"] != "bullet":
        warnings.append(
            "已定义目标值但主选非子弹图：目标线口径需人工确认"
            "（是否所有类别共用同一目标值、目标值来源与统计周期），并在图上标注目标线含义")
    if isinstance(p.get("measure_types"), list) and len(p["measure_types"]) >= 2:
        warnings.append(
            "多指标同图（含双轴）时两侧必须标注单位与量级，否则读者会跨量级直接比大小"
            "——这是双轴图最常见的误读来源")
    if p.get("time_series") and int(p.get("n_periods") or 0) > 24:
        warnings.append(
            "期数过多会导致 X 轴标签拥挤：建议按月/季度聚合，或改用面板图分面展示")
    if primary.get("tier") == "advanced" and p.get("medium") in ("excel", "ppt"):
        warnings.append(
            "主选为插件类高级图表，需图表增强插件支持；未安装环境下打开可能显示异常或降级为静态图"
            "——内部自用可接受，对外分发请先转基础图表或导出为图片")

    # ---- 反模式告警（《HR 驾驶舱选型指南》12 条，命中即提示）----
    if p.get("is_roster") and _ovr.get("status") == "infeasible":
        warnings.append(
            "这是一份个体名单：图只能发现「模式」，名单要靠表格驱动「行动」——"
            "表格 + 风险着色 + 可点击才是正确形态，操作对象不会因为画成图而变清楚")
    if primary["chart"] in ("stacked100_bar", "cluster_stack", "stacked_panel_bar") \
            and int(p.get("n_segments") or 0) > 4:
        warnings.append(
            "堆叠段超过 4 段后，第 3 段起基线不再对齐、段间比较变成猜谜：建议保留 Top3 + 「其他」合并")
    if primary["chart"] in ("scatter", "scatter_quadrant") and not p.get("series_color"):
        warnings.append(
            "散点若不带系列色，500 个同色点只能看密度，看不出「C 档也拿 30 万」这类分层异常："
            "把分类变量映射为颜色；若某个轴是离散值（绩效只有 4 档）再加 ±10% 抖动摊开重叠点")
    if primary["chart"] in _LOW_PRECISION:
        warnings.append(
            "该图属低精度编码（角度 / 面积 / 颜色深浅），读不了精确值：必须配 tooltip 或数据标签补偿（规则 R4），"
            "或另附表格兜底——低精度图不是不能用，而是要确认任务容得下这个精度损失")
    if p.get("ordered_categories") and primary["chart"] in ("bar", "column", "runway", "total_part_bar"):
        warnings.append(
            "类目本身有序（职级 / 学历 / 年龄档）：不要按值降序排列——保序才能看出「级配形态」"
            "（职级金字塔正是靠保序才有宽底尖顶的轮廓），降序只看到大小、看不到形态")
    if p.get("intent") in ("compare", "rank", "trend") and not p.get("has_target") \
            and not p.get("has_threshold") and not p.get("ordered_categories") \
            and primary["tier"] != "nonchart":
        warnings.append(
            "没有参考线的「高低」没有意义：建议加一条目标线或警戒线"
            "（离职率 15% 警戒虚线、人均学时 40 小时达标线），让读者知道该看哪里")
    if p.get("bins_unequal"):
        warnings.append(
            "直方分箱不等宽必须注明：箱宽不同时柱高直接比会得出「宽箱人最多」的错误结论"
            "——等宽优先，否则标注箱界")

    return {
        "mode": mode,
        "profile": p,
        "primary": primary,
        "alternatives": alternatives,
        "infeasible": infeasible,
        "style": style,
        "enhancements": enhancements,
        "implementation": impl,
        "warnings": warnings,
        "user_override": user_override,
    }


# ---------------------------------------------------------------------------
# 6. 输出渲染
# ---------------------------------------------------------------------------
def to_markdown(r: dict) -> str:
    L = []
    badge = {"AUTO": "🤖 AI 自动选择",
             "USER": "🙋 用户指定（优先权生效）",
             "HYBRID": "🔀 混合模式（类型=AI 推荐 · 风格=用户指定）"}.get(r["mode"], r["mode"])
    L.append(f"## 图表选型卡 · {badge}\n")
    pr = r["primary"]
    src = "用户指定" if pr.get("source") == "user" else "AI 推荐"
    L.append(f"**主选：{pr['name']}**（{'基础图表' if pr['tier'] == 'basic' else ('非图表（正确形态，不是妥协）' if pr['tier'] == 'nonchart' else '高级图表')} · {pr.get('family', '')}类 · 来源：{src} · 置信度 {pr['confidence']} · 得分 {pr['score']}）")
    L.append(f"- 适用：{pr['best_for']}")
    L.append("- 推荐理由：")
    if pr.get("source") == "user" and not pr["reasons"]:
        L.append("  - 来源为用户指定，未经自动评分（用户选择具有优先权）")
    for h in pr["reasons"][:6]:
        sign = "+" if h["weight"] > 0 else ""
        L.append(f"  - `{h['rule']}` {h['desc']}（{sign}{h['weight']}）")
    if not pr["reasons"]:
        L.append("  - 未命中明确规则，按万能/安全图表兜底")
    L.append(f"- 注意：{pr['caveats']}")
    L.append(f"- 实现通道：{r['implementation']}\n")

    if r["alternatives"]:
        L.append("**备选方案：**")
        _ps = r["primary"]["score"]
        for a in r["alternatives"]:
            _gap = round(_ps - a["score"], 1)
            L.append(f"- {a['name']}（得分 {a['score']}，落后主选 {_gap}）— 适用：{a['best_for']}"
                     f"｜**为什么不选它**：{a.get('why_not') or a.get('caveats')}")
        L.append("")

    if r["infeasible"]:
        L.append("**数据不支持（已排除）：**")
        for x in r["infeasible"]:
            L.append(f"- {CATALOG.get(x['chart'], {}).get('name', x['chart'])} — `{x['rule']}` {x['why']}")
        L.append("")

    ov = r["user_override"]
    if ov:
        L.append(f"**用户覆盖记录（{ov['status']}）：** {ov['note']}\n")

    s = r["style"]
    L.append("**视觉风格：**")
    if s.get("mode"):
        L.append(f"- 风格模式：**{s['mode']['value']}** `{s['mode']['rule']}`（{s['mode']['why']}）")
    for k, title in (("palette", "配色"), ("label", "标签"), ("grid", "网格")):
        item = s[k]
        extra = f"（自动推荐原为：{item['auto_value']}）" if "auto_value" in item else ""
        L.append(f"- {title}：{item['value']} `{item['rule']}`{extra}")
    L.append(f"- 载体适配：{s['medium_fit']}\n")

    if r["enhancements"]:
        L.append("**分析力增强（麦肯锡标签法 / 标签辅助功能）：**")
        for e in r["enhancements"]:
            L.append(f"- {e}")
        L.append("")

    if r["warnings"]:
        L.append("**风险提示：**")
        for w in r["warnings"]:
            L.append(f"- ⚠️ {w}")
    return "\n".join(L)


# ---------------------------------------------------------------------------
# 7. 自测
# ---------------------------------------------------------------------------
SELF_TESTS = [
    ("单指标 5 类别比较",
     dict(n_measures=1, measure_types=["absolute"], n_categories=5, intent="compare", medium="excel"),
     "column"),
    ("12 个子公司营收排名",
     dict(n_measures=1, measure_types=["absolute"], n_categories=12, long_labels=True, intent="rank",
          medium="ppt", audience="exec"),
     "bar"),
    ("预算构成占比（4 类）",
     dict(n_measures=1, measure_types=["share"], n_categories=4, intent="composition",
          values=[40, 30, 20, 10], medium="excel"),
     "stacked100_bar"),
    ("两年各项目费用对比",
     dict(n_measures=1, measure_types=["absolute"], n_categories=8, n_periods=2, time_series=True,
          intent="two_period_diff", medium="excel"),
     "variance"),
    ("员工满意度二分发散调查",
     dict(n_measures=1, measure_types=["share"], n_categories=5, intent="survey_bipolar", bipolar=True,
          medium="excel"),
     "butterfly"),
    ("招聘达成率（上限100%）",
     dict(n_measures=1, measure_types=["capped_pct"], n_categories=10, intent="compare", medium="excel"),
     "thermometer"),
    ("m×n 二维表（8行×5列）",
     dict(rows=8, cols=5, n_measures=1, measure_types=["absolute"], intent="unknown", medium="excel"),
     "bubble_matrix"),
    ("单个百分比（如离职率 12%）",
     dict(n_measures=1, measure_types=["capped_pct"], n_categories=1, single_pct=True, medium="ppt",
          audience="exec"),
     "waffle"),
    ("两个维度构成占比（区域×行业）",
     dict(n_measures=2, measure_types=["share", "absolute"], n_categories=6, two_dim_composition=True,
          intent="composition", medium="excel"),
     "marimekko"),
    ("多类别×多时间序列（8类×6年）",
     dict(n_measures=1, measure_types=["absolute"], n_categories=8, n_periods=6, time_series=True,
          panel_multi_series=True, medium="excel"),
     "ribbon"),
    ("人员流向（招聘/离职/调动）",
     dict(flow=True, n_measures=1, medium="web"),
     "sankey"),
    ("项目里程碑排期",
     dict(milestones=True, medium="ppt", audience="exec"),
     "timeline"),
    ("10 年月度营收趋势",
     dict(n_measures=1, measure_types=["absolute"], time_series=True, n_periods=10, intent="trend",
          medium="excel"),
     "line"),
    ("实际 vs 目标 KPI",
     dict(n_measures=1, measure_types=["absolute"], n_categories=6, has_target=True, intent="compare",
          medium="excel"),
     "bullet"),
    # ---------- 族⑦ 非图表 与 感知精度（来自《HR 驾驶舱选型指南》）----------
    ("个体名单（138 人绩效下滑名单）",
     dict(n_measures=1, measure_types=["absolute"], n_categories=138, is_roster=True, medium="excel"),
     "table_list"),
    ("单个汇总数字（员工总数 500）",
     dict(n_measures=1, measure_types=["absolute"], single_value=True, medium="ppt", audience="exec"),
     "kpi_card"),
    ("单实体多属性（员工画像）",
     dict(n_measures=6, single_entity=True, medium="web"),
     "profile_card"),
    ("按语义分组的预警行动项",
     dict(n_measures=1, action_items=True, medium="web"),
     "alert_cards"),
    ("12 级职级分布（有序类目，保序）",
     dict(n_measures=1, measure_types=["absolute"], n_categories=12, ordered_categories=True,
          intent="rank", medium="excel"),
     "bar"),
    ("6 类构成 + 要求精确读数（低精度图出局）",
     dict(n_measures=1, measure_types=["share"], n_categories=6, intent="composition",
          precision="exact", medium="excel"),
     "stacked100_bar"),
]


def self_test() -> int:
    ok = 0
    for name, profile, expect in SELF_TESTS:
        r = evaluate(profile)
        got = r["primary"]["chart"]
        flag = "✅" if got == expect else "❌"
        ok += got == expect
        print(f"{flag} {name}: 期望={expect} 实际={got}（{r['primary']['name']}, 得分{r['primary']['score']}）")
    print(f"\n{ok}/{len(SELF_TESTS)} 通过")
    return 0 if ok == len(SELF_TESTS) else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="图表类型与风格选型决策引擎")
    ap.add_argument("--json", help="数据画像 JSON 字符串")
    ap.add_argument("--file", help="数据画像 JSON 文件路径")
    ap.add_argument("--chart", help="用户指定图表类型（USER 模式，优先权最高）")
    ap.add_argument("--style", help="用户指定风格 JSON，如 {\"palette\":\"双色对比\"}")
    ap.add_argument("--format", choices=["json", "markdown", "both"], default="both")
    ap.add_argument("--list", action="store_true", help="列出全部图表类型与数据画像字段")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()

    if a.list:
        print("=== 图表目录（%d 种）===" % len(CATALOG))
        for k, v in CATALOG.items():
            print(f"{k:22s} [{v['tier']:8s}] {v['family']:4s} {v['name']} — {v['best_for']}")
        return 0

    if a.self_test:
        return self_test()

    if a.json:
        profile = json.loads(a.json)
    elif a.file:
        with open(a.file, "r", encoding="utf-8") as f:
            profile = json.load(f)
    else:
        ap.error("需要 --json / --file / --self-test / --list 之一")

    if a.chart:
        profile["user_chart"] = a.chart
    if a.style:
        profile["user_style"] = json.loads(a.style)

    result = evaluate(profile)
    if a.format in ("json", "both"):
        print(json.dumps(result, ensure_ascii=False, indent=2))
    if a.format in ("markdown", "both"):
        print("\n" + "=" * 60 + "\n")
        print(to_markdown(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
