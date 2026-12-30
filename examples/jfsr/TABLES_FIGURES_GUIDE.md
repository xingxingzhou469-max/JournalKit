# 哪些证据放在表里，哪些画成图

[逐篇记录](data/measurements.json)中，<!--jk:tables.n-->12<!--/jk--> 篇论文的正文共有 <!--jk:tables.sum-->105<!--/jk--> 张编号表和 <!--jk:figures.sum-->16<!--/jk--> 幅编号图，附录另有 <!--jk:appendix_tables.sum-->21<!--/jk--> 张表和 <!--jk:appendix_figures.sum-->8<!--/jk--> 幅图。样本按年份各取四篇开放实证论文。同一编号中的多个面板只计一次。这个密度不能当作数量要求。

## 以银行存款成本为例

| 待回答的问题 | 合适的呈现 | 必须能从图表本身读出的信息 |
|---|---|---|
| 哪些银行进入估计样本？ | 描述统计表 | 每列单位、有效观测数、筛选口径、分位数和时间窗。 |
| 加入固定效应后，系数变化多少？ | 分列回归表 | 因变量、控制项、标准误处理、固定效应、样本量，及各列是否同一批样本。 |
| 变化是否早于事件发生？ | 事件时间图 | 参照期、零线、置信区间、时间粒度及两端是否合并。 |
| 结果依赖哪项选择？ | 稳健性或附录表 | 每列只解释变更的环节。样本变动单列说明。 |

[可编辑表格](latex/tables_snippet.tex)用负系数示范如何读单位。若自变量和因变量都以百分点计，虚构的 −0.08 表示自变量增加 1 个百分点时，对应的增速低 0.08 个百分点，即 8 个基点。这不等于信贷余额下降 8%。

## 图形示例

已有事件研究估计结果时，可将实际时间、点估计、置信区间边界传入下方函数。先核对排序、参照期和置信水平。示例不生成研究数据。

```python
def event_plot(periods, estimates, lower, upper, ax):
    series = list(zip(periods, estimates, lower, upper))
    if not series or not len(series) == len(periods) == len(estimates) == len(lower) == len(upper):
        raise ValueError("Expected four aligned, nonempty series")
    if not all(low <= y <= high for _, y, low, high in series):
        raise ValueError("Check interval bounds")
    ax.axhline(0, color="0.45", linewidth=0.8)
    ax.axvline(-0.5, color="0.55", linestyle="--", linewidth=0.8)
    ax.vlines(periods, lower, upper, color="0.25")
    ax.scatter(periods, estimates, color="black", s=18)
    ax.set(xlabel="Quarters relative to the event", ylabel="Loan growth (percentage points)")
    return ax
```

竖线假设事件从第 0 季度开始。输出后按最终栏宽检查标记、图例和线条，另看黑白版本。[当前图像规格待核实](EVIDENCE.md)。
