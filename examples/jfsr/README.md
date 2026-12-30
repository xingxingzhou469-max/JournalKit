# JFSR · 从选题到投稿

**Journal of Financial Services Research**　研究论文 · 课题组教学示例 · Xingxing Zhou

如果你手上有一篇研究银行融资成本的论文，可以从下面的例子判断下一步该补什么材料。案例使用真实书目，示范稿中的研究设计和数字为虚构。公开投稿指南在本次核对时未列完整细则，正式提交前要确认[待核事项](EVIDENCE.md)。

| 你现在想做什么 | 从这里开始 |
|---|---|
| 看一份编译后的论文和表格 | [主稿 PDF](latex/build/manuscript.pdf) · [作者页 PDF](latex/build/title_page.pdf) |
| 判断问题是否在期刊范围 | [期刊与选题](JOURNAL_GUIDE.md) · [统计结果](STATISTICS.md) |
| 组织摘要、引言和结论 | [写作示例](LANGUAGE_STYLE_GUIDE.md) |
| 决定把什么放进表格或附录 | [图表指南](TABLES_FIGURES_GUIDE.md) · [表格源码](latex/tables_snippet.tex) |
| 用自己的工作替换示范 | [英文稿件源码](latex/manuscript.tex) · [构建说明](latex/BUILD.md) |
| 准备投稿和返修 | [检查清单](SUBMISSION_CHECKLIST.md) · [投稿信](templates/cover_letter_template.md) · [逐条回复信](templates/response_to_referees_template.md) |

## 这份案例如何复核

[候选和筛选理由](data/recent_papers.json)覆盖 2022-01-01 至 2026-12-09 首次在线的记录。2026-12-30 重新请求 Crossref 与 OpenAlex，两个来源各返回 <!--jk:candidates-->109<!--/jk--> 个唯一 DOI，集合一致。对共同记录的题名做字符规范化并忽略大小写、标点和空格后，全部相符。按原筛选记录排除 <!--jk:excluded-->9<!--/jk--> 篇，保留 <!--jk:included-->100<!--/jk--> 篇。[汇总 CSV](data/recent_papers_summary.csv)只含纳入集。年度、主主题与长度按篇统计，不代表全刊历史分布。

[语言和图表记录](data/measurements.json)来自 2026-12-09 的两个开放样本。V1 复算了每篇记录的汇总值，没有再抓取全部原始全文或重新分词。原文版本、清洗规则和取样会影响数值。若需要发表统计研究，应回到原文复核。

从发行包根目录执行 `python3 skills/journal-kit/scripts/journal.py check examples/jfsr --kit`。检查会比对衍生表、带标记的数字与文件清单，不能代替逐篇审读。
