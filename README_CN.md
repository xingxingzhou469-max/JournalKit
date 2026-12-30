# JournalKit · 期刊调研与投稿模板

**Xingxing Zhou**　｜　V1.0.0　｜　课题组试用版

解压后双击 **开始使用.html**。不用安装软件就能看案例、读清单、复制提示词。仅在需要生成自己期刊的材料时，把技能接入支持读文件与运行命令的 AI 助手。

## 从一篇论文出发

以「存款成本上升会影响小企业信贷吗」为例。打开[示范主稿](examples/jfsr/latex/build/manuscript.pdf)，先看摘要如何区分信贷供给和借款需求，再看表 1 如何把百分点换算成基点。模拟数字仅用于排版。

| 你现在需要什么 | 从这里开始 |
|---|---|
| 第一次使用 | [三步上手](docs/quickstart.md) · [安装与常见问题](docs/FAQ.md) |
| 给目标刊做调研 | [技能入口](skills/journal-kit/SKILL.md) · [取数与筛选方法](skills/journal-kit/references/data.md) |
| 看一套完整交付物 | [JFSR 案例目录](examples/jfsr/README.md) · [代表论文](examples/jfsr/JOURNAL_GUIDE.md) · [逐篇数据](examples/jfsr/data/recent_papers_summary.csv) |
| 开始写初稿 | [摘要与引言](examples/jfsr/LANGUAGE_STYLE_GUIDE.md) · [图表与单位](examples/jfsr/TABLES_FIGURES_GUIDE.md) · [LaTeX 源码](examples/jfsr/latex/manuscript.tex) |
| 准备投稿 | [当前证据](examples/jfsr/EVIDENCE.md) · [检查单](examples/jfsr/SUBMISSION_CHECKLIST.md) · [投稿信](examples/jfsr/templates/cover_letter_template.md) · [返修回复](examples/jfsr/templates/response_to_referees_template.md) |

## 复制给 AI 助手

在 Codex 或 Claude Code 中打开解压后的整个目录，直接发送下面这段即可试用。

> 请读取 skills/journal-kit/SKILL.md 和它需要的相对路径文件。只在本地检查 examples/jfsr 的统计一致性。告诉我哪些数字能复算，哪些投稿要求需要我向期刊确认。不要修改文件，不要联网。

如需复用，在论文项目中安装完整文件夹，见[快速开始](docs/quickstart.md)。数据脚本用 Python 3.9 及以上标准库，无需配置 API Key。新期刊调研需要访问公开来源，全文可能受限。AI 客户端可能将会话内容传给服务端，请遵守课题组的资料使用约定。

## 结果怎么读

- **官方说明**　有适用稿型、核对日期和一手链接。提交当天复核。
- **样本观察**　可以回到论文或逐篇记录。样本中位数不能当字数上限。
- **作者建议**　说明依据和适用前提，不代替期刊意见。
- **待核实**　明确障碍、核对入口和下一步。不要自行猜测缺失规则。

V1 覆盖目标刊调研、模板和检查。没有自动投稿功能，也不预测录用概率。示例不含原始论文全文、真实未发表手稿或出版社类文件。

[版本记录](CHANGELOG.md) · [署名与使用范围](NOTICE.md) · [引用信息](CITATION.cff)
