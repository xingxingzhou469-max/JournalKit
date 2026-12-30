#!/usr/bin/env python3
"""JournalKit 1.0 · collect, reconcile, report and audit a journal corpus."""
import argparse
import re
import sys
from pathlib import Path
from urllib.error import URLError

from collect import collect, compare
from core import dump, load, require, write_new
from report import reports

KIT = ["README.md", "JOURNAL_GUIDE.md", "LANGUAGE_STYLE_GUIDE.md", "TABLES_FIGURES_GUIDE.md",
       "SUBMISSION_CHECKLIST.md", "templates/cover_letter_template.md",
       "templates/response_to_referees_template.md", "latex/manuscript.tex", "latex/title_page.tex",
       "latex/tables_snippet.tex", "latex/references.bib", "latex/Makefile",
       "latex/build/manuscript.pdf", "latex/build/title_page.pdf"]


def annotate(path, stats):
    """Validate explicit numerical annotations in authored prose."""
    body = path.read_text(encoding="utf-8")
    keys = re.findall(r"<!--jk:([^>]+?)-->", body)
    marks = re.findall(r"<!--jk:([a-z0-9_.]+)-->([0-9.,]+|—)<!--/jk-->", body)
    require(len(marks) == len(keys) == body.count("<!--jk:") == body.count("<!--/jk-->"),
            f"{path.name} 统计标记不完整")
    for key, printed in marks:
        value = stats
        for part in key.split("."):
            value = value[part]
        expected = ["—"] if value is None else [str(value), f"{value:,}"]
        require(printed in expected, f"{path.name} {key} 记录为 {printed}，应为 {value}")


def audit(root, save=False, kit=False):
    stats, outputs, pending = reports(root)
    for name, content in outputs.items():
        path = root / name
        require(not path.is_symlink(), f"不处理符号链接 {name}")
        if save:
            with path.open("w", encoding="utf-8", newline="") as stream:
                stream.write(content)
        else:
            require(path.is_file() and path.read_text(encoding="utf-8") == content,
                    f"{name} 缺失或与原始记录不一致，请检查源数据后运行 report")
    if kit:
        for name in KIT:
            p = root / name
            require(p.is_file() and p.stat().st_size > 0, f"套件缺失或为空 {name}")
            if name.endswith(".md"):
                annotate(p, stats)
            if name.endswith(".pdf"):
                require(p.read_bytes().startswith(b"%PDF-"), f"无效 PDF {name}")
    print(f"{'报告已生成' if save else '离线一致性通过'} · 纳入 {stats['included']} / {stats['candidates']}，"
          f"排除 {stats['excluded']} · 正文样本 {stats['body_words']['n']}，合计 {stats['body_words']['sum']} 词"
          f" · 图表样本 {stats['tables']['n']} · 待核事项 {pending}")
    if pending:
        print("请查阅 EVIDENCE.md，待核事项不得视为已确认。")
    if stats["body_words"]["n"] < 3:
        print("正文样本不足 3 篇，仅限描述题名或摘要。")
    if kit:
        print("已查文件、派生数据与标记数字。未验证网页时效、无标记文字、排版与匿名性。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="action", required=True)
    for action, help_text in [("collect", "联网获取 Crossref 候选集"), ("compare", "与本地 OpenAlex JSON 对照"),
                              ("report", "重算四份统计与证据文件"), ("check", "离线检查，不改写文件")]:
        cmd = cmds.add_parser(action, help=help_text)
        cmd.add_argument("root", type=Path, help="套件目录")
        if action == "collect":
            for name in ("journal", "issn", "start", "end"):
                cmd.add_argument("--" + name, required=True)
            cmd.add_argument("--max-pages", type=int, default=25)
        if action == "compare":
            cmd.add_argument("exports", nargs="+", type=Path)
        if action == "check":
            cmd.add_argument("--kit", action="store_true", help="另查套件结构及正文标记数字")
    a = parser.parse_args()
    target = a.root / "data/recent_papers.json"
    if a.action == "collect":
        collect(target, a.journal, a.issn, a.start, a.end, a.max_pages)
        for filename, default in [
                ("measurements.json", {"style_method": "", "style": [], "visual_method": "", "visual": []}),
                ("evidence.json", [])]:
            out = target.parent / filename
            if not out.exists():
                write_new(out, dump(default))
    elif a.action == "compare":
        result = compare(load(target), [load(f) for f in a.exports])
        print(dump(result))
        if any(result[k] for k in ("only_candidates", "only_openalex", "rows_without_doi", "title_conflicts")):
            sys.exit("存在差异，请核查两个来源的题名、日期口径、分页和无 DOI 记录。")
    else:
        audit(a.root, save=a.action == "report", kit=getattr(a, "kit", False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, URLError, ValueError, TypeError, KeyError, IndexError, AttributeError) as exc:
        sys.exit(f"JournalKit · 未通过。请检查路径、来源与数据字段。{exc}")
