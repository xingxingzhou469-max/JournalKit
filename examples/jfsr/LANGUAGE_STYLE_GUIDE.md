# 给金融实证论文写一段有边界的摘要

## 样本能说明什么

[语言记录](data/measurements.json)列出 <!--jk:body_words.n-->12<!--/jk--> 篇开放论文，每篇都有原文入口和词数。正文合计 <!--jk:body_words.sum-->109,955<!--/jk--> 词，中位数 <!--jk:body_words.median-->9,524.5<!--/jk--> 词。篇幅分布用于安排初稿工作量，不能替代现行字数上限。样本是便利抽样，正文词数与全文词数也不能混用。

## 从一句空泛判断到可核查的问题

**初稿**　“Our innovative method proves that higher funding costs reduce lending.”

**只有银行季度面板时**　“We examine whether increases in banks’ deposit costs are associated with slower growth in small business lending.”

**如果另有企业与银行配对数据**　“We compare credit extended by different lenders to the same firm in the same quarter.” 只有确实实施了这一比较，才能写进已完成的研究。它仍无法排除随时间变化的银企关系冲击。

## 摘要可以先写成下面五句话

1. **研究问题**　When banks pay more for deposits, which small businesses face tighter credit?
2. **数据边界**　We study [population] in [market] over [period], using [unit of observation].
3. **关键比较**　We compare [affected observations] with [comparison group], holding [conditions] fixed.
4. **量级与不确定性**　A [unit] change in [exposure] is associated with a [quantity and unit] change in [outcome] (95% confidence interval [lower, upper]).
5. **外推限制**　Because the comparison requires multiple lenders, the estimates may not extend to firms with a single banking relationship.

第四句的系数、区间和单位都应回到结果表核对。没有估计值时，用研究设计说明代替结果句。[示范稿](latex/build/manuscript.pdf)展示的是这个情形。

## 三个常见的改稿位置

| 位置 | 容易写成 | 可替换的表达 |
|---|---|---|
| 引言 | We fill a major gap. | Prior work measures [X]. We ask whether [Y] changes when [Z]. |
| 结果 | The effect is highly significant. | Column [x] reports [estimate] in [units], relative to a baseline of [value]. |
| 讨论 | Regulators should adopt the policy. | The evidence bears on [decision], but the data do not capture [cost or excluded population]. |

以上句型均为教学示范。选择语言应当服从证据强度，不能把句型频率当成审稿标准。
