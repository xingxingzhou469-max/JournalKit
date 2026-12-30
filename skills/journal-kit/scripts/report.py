"""Compute the inventory, report numbers and evidence index from source rows."""
import csv
import io
from collections import Counter
from statistics import mean, median

from core import count, day, doi, dump, issn, load, require, text, url, window

FIELDS = ("doi", "published_online", "title", "theme", "author_count", "reference_count", "page_count")
VISUAL = ("tables", "figures", "appendix_tables", "appendix_figures")
TYPES = {"official": "官方规定或说明", "sample": "样本观察", "inference": "作者建议", "pending": "待核实"}


def corpus(data):
    text(data["journal"], "journal")
    issn(data["issn"])
    start, end = window(*data["window"])
    require(data["sources"], "需提供来源")
    for src in data["sources"]:
        text(src["name"], "source name")
        url(src["url"])
        day(src["checked"])
    seen, papers = set(), {}
    for row in data["papers"]:
        key = doi(row["doi"])
        require(key not in seen, f"重复 DOI {key}")
        seen.add(key)
        require(start <= day(row["published_online"]) <= end, f"在线日期越界 {key}")
        text(row["title"], f"title {key}")
        if row["decision"] == "exclude":
            text(row["reason"], f"排除理由 {key}")
            continue
        require(row["decision"] == "include", f"待筛选或错误的 decision {key}")
        text(row["theme"], f"theme {key}")
        for field in ("author_count", "reference_count", "page_count"):
            if row[field] is not None:
                count(row[field], f"{key} {field}", 0 if field == "reference_count" else 1)
        papers[key] = dict(row, doi=key)
    require(len(seen) == count(data["candidate_count"], "candidate_count", 1), "候选数不一致")
    require(papers, "没有纳入论文")
    return papers


def profile(numbers):
    values = [x for x in numbers if x is not None]
    if not values:
        return {"n": 0, "sum": None, "mean": None, "median": None, "min": None, "max": None}
    return {"n": len(values), "sum": sum(values), "mean": round(mean(values), 2),
            "median": median(values), "min": min(values), "max": max(values)}


def summary(data, papers, samples):
    stats = {"candidates": data["candidate_count"], "included": len(papers),
             "excluded": data["candidate_count"] - len(papers)}
    stats["years"] = dict(sorted(Counter(p["published_online"][:4] for p in papers.values()).items()))
    stats["themes"] = dict(Counter(p["theme"] for p in papers.values()).most_common())
    for field in ("author_count", "reference_count", "page_count"):
        stats[field] = profile(p[field] for p in papers.values())
    for group, metrics in [("style", ("body_words",)), ("visual", VISUAL)]:
        rows = samples[group]
        text(samples[group + "_method"], group + "_method")
        seen = set()
        for row in rows:
            key = doi(row["doi"])
            require(key in papers, f"抽样 DOI 不在纳入集 {key}")
            require(key not in seen, f"{group} 重复抽样 {key}")
            seen.add(key)
            url(row["url"])
            text(row["version"], "version")
            for field in metrics:
                count(row[field], f"{key} {field}", int(field == "body_words"))
        for field in metrics:
            stats[field] = profile(row[field] for row in rows)
    stats["style_scope"] = "正文样本描述" if len(samples["style"]) >= 3 else "正文不足，仅限题名或摘要"
    return stats


def safe_cell(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "@", "+", "-")):
        return "'" + value
    return value


def flat(papers):
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(FIELDS)
    for p in papers.values():
        writer.writerow([safe_cell(p[field]) for field in FIELDS])
    return "\ufeff" + buf.getvalue()


def cell(value):
    return " ".join(str(value).split()).replace("|", "&#124;")


def evidence(rows):
    lines = ["# 证据与待核事项", "", "按记录的核对日期使用。正式提交前请再次查看原网页。", "",
             "| 类别 | 事项 | 依据或下一步 | 核对日期 |", "|---|---|---|---|"]
    require(isinstance(rows, list) and rows, "证据清单为空")
    for row in rows:
        require(row["type"] in TYPES, f"未知类别 {row['type']}")
        kind = TYPES[row["type"]]
        claim = cell(text(row["claim"], "claim"))
        detail = cell(text(row["detail"], "detail"))
        link = url(row["url"])
        checked = day(row["checked"])
        if row["type"] == "pending":
            detail += " · " + cell(text(row["action"], "action"))
        lines.append(f"| {kind} | {claim} | {detail} · [来源](<{link}>) | {checked} |")
    return "\n".join(lines) + "\n"


def statistics_md(data, samples, stats):
    title = cell(data["journal"])
    lines = [f"# {title} · 样本统计", "", f"ISSN {data['issn']} · 首次在线日期 {' 至 '.join(data['window'])}。",
             "", "下表由逐篇记录计算。各项 N 仅含可计算的观测，空值不作零处理。", "",
             f"候选 {stats['candidates']} 篇，排除 {stats['excluded']} 篇，纳入 **{stats['included']} 篇**。", "",
             "## 年度分布", "", " · ".join(f"{k} 年 {v} 篇" for k, v in stats["years"].items()),
             "", "## 研究主题", "", "| 每篇仅计一个主主题 | 篇数 |", "|---|---:|"]
    lines.extend(f"| {cell(k)} | {v} |" for k, v in stats["themes"].items())
    lines += ["", "## 每篇论文的指标", "", "| 指标 | N | 合计 | 均值 | 中位数 | 最少 | 最多 |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    labels = ("作者人数", "参考文献条数", "页数", "正文词数", "正文表", "正文图", "附录表", "附录图")
    for key, label in zip(("author_count", "reference_count", "page_count", "body_words", *VISUAL), labels):
        item = stats[key]
        values = ["—" if x is None else f"{x:,}" for x in item.values()]
        lines.append("| " + " | ".join([label, *values]) + " |")
    lines += ["", "## 样本边界", "", f"- 语言 · {stats['style_scope']}。{cell(samples['style_method'])}",
              f"- 图表 · {cell(samples['visual_method'])}", "", "## 数据来源", ""]
    lines.extend(f"- [{cell(s['name'])}](<{s['url']}>) · {s['checked']}" for s in data["sources"])
    return "\n".join(lines) + "\n"


def reports(root):
    data = load(root / "data/recent_papers.json")
    papers = corpus(data)
    samples = load(root / "data/measurements.json")
    rules = load(root / "data/evidence.json")
    stats = summary(data, papers, samples)
    outputs = {"data/recent_papers_summary.csv": flat(papers), "data/statistics.json": dump(stats),
               "STATISTICS.md": statistics_md(data, samples, stats), "EVIDENCE.md": evidence(rules)}
    return stats, outputs, sum(r["type"] == "pending" for r in rules)
