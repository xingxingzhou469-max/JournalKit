"""Create a screening queue from Crossref. The only network command in JournalKit."""
import html
import json
import re
import time
import unicodedata
from datetime import date
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from core import count, doi, dump, issn, require, text, window, write_new

SELECT = "DOI,title,ISSN,published-online,author,references-count,page"


def fetch(url):
    request = Request(url, headers={"User-Agent": "JournalKit/1.0 (journal metadata review)"})
    with urlopen(request, timeout=40) as response:
        return json.load(response)


def normalize(item, code, start, end):
    require(code in item["ISSN"], "返回记录不属于请求的 ISSN")
    parts = item["published-online"]["date-parts"][0]
    require(len(parts) == 3, f"{item['DOI']} 缺完整在线日期，请先人工核实")
    online = date(*parts).isoformat()
    require(start <= online <= end, f"在线日期越界 {online}")
    page = re.fullmatch(r"(\d+)[–-](\d+)", item.get("page", ""))
    size = int(page[2]) - int(page[1]) + 1 if page else None
    return {"doi": doi(item["DOI"]), "title": html.unescape(text(item["title"][0], "title")),
            "published_online": online, "author_count": len(item.get("author", [])) or None,
            "reference_count": item.get("references-count"), "page_count": size if size and size > 0 else None,
            "decision": "pending", "theme": "", "reason": ""}


def collect(target, journal, code, start, end, max_pages, fetcher=fetch):
    require(not target.exists(), f"已有语料，未覆盖 {target}")
    code = issn(code)
    period = window(start, end)
    require(1 <= max_pages <= 1000, "max-pages 范围为 1–1000")
    api = f"https://api.crossref.org/journals/{code}/works?"
    params = {"filter": f"from-online-pub-date:{start},until-online-pub-date:{end},type:journal-article",
              "rows": 200, "select": SELECT}
    base = api + urlencode(params, safe=",:")
    records = {}
    duplicates = 0
    cursor = "*"
    total = None
    for page in range(max_pages):
        if page:
            time.sleep(1)
        payload = fetcher(base + "&" + urlencode({"cursor": cursor}, safe="*"))
        require(payload.get("status") == "ok", "Crossref 返回错误")
        message = payload["message"]
        if total is None:
            total = count(message["total-results"], "total-results", 1)
        require(message["total-results"] == total, "分页期间记录总数变化，请缩短日期范围后重取")
        items = message["items"]
        for item in items:
            row = normalize(item, code, start, end)
            key = row["doi"]
            if key in records:
                require(records[key] == row, f"同一 DOI 的字段冲突 {key}")
                duplicates += 1
            records[key] = row
        if len(items) < params["rows"] or len(records) == total:
            break
        cursor = text(message.get("next-cursor"), "next-cursor")
    require(len(records) == total, f"仅取到 {len(records)}/{total} 个唯一 DOI，未写入。请调整 --max-pages 或分段查询")
    data = {"journal": text(journal, "journal"), "issn": code, "window": period,
            "sources": [{"name": "Crossref", "url": base, "checked": date.today().isoformat()}],
            "candidate_count": total, "duplicates_skipped": duplicates,
            "papers": sorted(records.values(), key=lambda v: (v["published_online"], v["doi"]))}
    write_new(target, dump(data))
    print(f"Crossref · {total} 个候选 DOI，去除重复行 {duplicates}。请先筛选 {target}")


def compare(data, responses):
    """Report discrepancies using local OpenAlex exports, without sending keys or manuscript data."""
    def normalized(value):
        value = unicodedata.normalize("NFKC", html.unescape(value)).casefold()
        return "".join(c for c in value if c.isalnum())

    candidates = {doi(p["doi"]): p["title"] for p in data["papers"]}
    require(len(candidates) == len(data["papers"]), "候选集 DOI 重复，请先复核")
    other = {}
    missing = 0
    received = 0
    for response in responses:
        for item in response["results"]:
            received += 1
            if item.get("doi"):
                key = doi(item["doi"])
                require(key not in other, f"OpenAlex DOI 重复，请检查分页 {key}")
                other[key] = item.get("title")
            else:
                missing += 1
    for response in responses:
        total = response.get("meta", {}).get("count")
        if total is not None:
            require(received == total, f"OpenAlex 实收 {received} 条，元数据共 {total} 条，请检查分页")
    shared = candidates.keys() & other.keys()
    matched, unavailable, conflicts = 0, [], []
    for key in sorted(shared):
        if not other[key]:
            unavailable.append(key)
        elif normalized(candidates[key]) == normalized(other[key]):
            matched += 1
        else:
            conflicts.append(key)
    return {"matched": len(shared), "titles_matched": matched, "titles_unavailable": unavailable,
            "title_conflicts": conflicts, "only_candidates": sorted(candidates.keys()-other.keys()),
            "only_openalex": sorted(other.keys()-candidates.keys()), "rows_without_doi": missing}
