# 数据与证据

下文的 `S` 指本技能目录，`K` 指新建的目标期刊目录。命令中的路径替换为实际值。Windows 可将 `python3` 换成 `py -3`。工具只依赖 Python 3.9+ 标准库。

## 1　获取候选

```sh
python3 "S/scripts/journal.py" collect "K" --journal "Journal of Financial Services Research" --issn 0920-8550 --start 2022-01-01 --end 2026-12-09
```

换成目标刊的参数。仅此命令访问网络，请求 [Crossref 期刊端点](https://www.crossref.org/documentation/retrieve-metadata/rest-api/tips-for-using-the-crossref-rest-api/)，使用首次在线日期闭区间和 journal-article 类型。须先独立核实刊名和 ISSN 相符。每页 200 条，默认最多 25 页。到上限、计数异常或字段冲突时不写入残缺结果，可缩小窗口或调整 `--max-pages`。同 DOI 同内容在采集阶段合并，已保存文件中出现重复则拒绝。

将 [OpenAlex](https://developers.openalex.org/) 的 works 结果按页保存在工作目录，核对期刊 ISSN、日期和返回总数，按 DOI 比较。不同 API 的日期定义和缺失范围可能不同。此命令比较本地传入的全部页。如有 meta.count，检查总条数。对共有 DOI 的题名做 Unicode 规范化，忽略大小写、空格与标点后比对。titles_unavailable 表示缺题名，不能声称已核对这些题名。一次传入同一查询的各页，跨年份分次执行。

```sh
python3 "S/scripts/journal.py" compare "K" page1.json page2.json
```

对单边命中、缺 DOI 与冲突记录逐篇看出版社页面。仅用 Crossref 时明确漏收风险。不要把缺失在线日、无 DOI 的文献伪造为正式记录，另附排除清单。记录按日期而非卷期计数的局限。正式研究遇到来源冲突时保留两方证据及取舍理由。

## 2　筛选并记录

`collect` 生成三个可编辑的 JSON。无网时可直接按相同结构填写有来源的记录，禁止用示例充作核实结果。

- `data/recent_papers.json`　根字段为 `journal`、`issn`、`window`（起止 ISO 日期数组）、`sources`（每条含 `name, url, checked`）、`candidate_count` 和 `papers`。每个候选保留 DOI、原题名、`published_online`。把 `decision` 从 `pending` 改成 `include` 并填一个主主题 `theme`，或改成 `exclude` 并填写 `reason`。逐一检查勘误、社论、综述、特刊导言和目标稿型。纳入集的 `author_count, reference_count, page_count` 填整数或 null。无明确页码区间时页数用 null，区分参考文献元数据为零与未知。DOI 不分大小写，接受 doi.org URL 和 doi: 前缀。
- `data/measurements.json`　`style_method` 和 `visual_method` 分别记录清洗、抽样、统计规则与限制。`style` 和 `visual` 是可独立抽样的数组，必须来自纳入集。每条都需要 `doi, url, version`。前者另填正文词数 `body_words`，后者填非负整数 `tables, figures, appendix_tables, appendix_figures`。缺样本的组用空数组，方法字段写明原因，不能将未核对填为零。
- `data/evidence.json`　非空数组。每项填 `type, claim, detail, url, checked`。类别选 `official`、`sample`、`inference` 或 `pending`。日期用 YYYY-MM-DD。`pending` 的 detail 写障碍，再填 `action` 和可核对的官方入口。区分具体稿型、费用性质、规则适用日期。URL 不得含访问凭据。

## 3　英文全文计数（可选）

只在本机临时目录放置已获授权的纯文本。先去页眉、断字、表格、参考文献、摘要与附录，人工对照原文，保留清洗口径。索引为 JSON 数组，每项含 `doi, version, url, file`，文件路径相对于索引目录，如 `texts/01.txt`。

```sh
python3 "S/scripts/analyze_style.py" index.json measured.json
```

检查后把结果中的两个字段更新到 `measurements.json`，保留图表记录。此脚本按英文字符串与句末标点近似统计，不能用于中文分词或自动识别语态。定量呈现拼写、被动式、贡献表达时须另存逐篇计数、判别规则和人工抽检结果。不要分享论文全文、密钥或需授权的原始文件。

## 4　重算与只读检查

```sh
python3 "S/scripts/journal.py" report "K"
python3 "S/scripts/journal.py" check "K"
python3 "S/scripts/journal.py" check "K" --kit
```

`report` 重写四个派生文件。`data/recent_papers_summary.csv` 只列纳入论文，`data/statistics.json` 保存指标，`STATISTICS.md` 和 `EVIDENCE.md` 供作者阅读。不要手改派生文件。`check` 只读重算，并逐项比对文件。`--kit` 另查完整交付物与手册标记数字。引用统计时，优先直接链接统计页；必须重复显示的数字使用 `<!--jk:body_words.sum-->109,955<!--/jk-->` 一类标记，路径对应 statistics.json。标记外的正文、实时来源、样本真伪和因果推断仍需人工复核。

验收旧稿时先 `check`，保留差异再更正源记录。离线通过只表示结构和指定数字一致，待核事项仍按原状态保留。
