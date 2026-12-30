#!/usr/bin/env python3
"""Measure cleaned English body texts locally. Standard library, no uploads."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
from statistics import median, quantiles
import sys

from core import doi, dump, load, require, text, url, write_new

TOKEN = re.compile(r"[A-Za-z]+(?:[-'’][A-Za-z]+)*")
METHOD = ("本地英文正文。按含连字符或撇号的英文字串计词，按句末标点近似分句；"
          "排除参考文献、表格和前置材料由操作者完成。缩写、数学符号与 PDF 断行可能造成偏差。")


def measure(body):
    words = [w.lower() for w in TOKEN.findall(body)]
    require(words, "未找到英文词，请核对文本语言与编码")
    lengths = [len(TOKEN.findall(s)) for s in re.split(r"(?<=[.?!])\s+", body) if TOKEN.search(s)]
    q = quantiles(lengths, n=4, method="inclusive") if len(lengths) > 1 else [lengths[0]] * 3
    counter = Counter(words)
    return {"body_words": len(words), "sentence_estimate": len(lengths),
            "median_sentence_words": median(lengths), "q1_q3": [q[0], q[2]],
            "term_counts": {k: counter[k] for k in ("we", "our", "may", "suggest", "novel", "groundbreaking")}}


def analyze(index):
    rows = []
    seen = set()
    for item in load(index):
        key = doi(item["doi"])
        require(key not in seen, f"重复 DOI {key}")
        seen.add(key)
        f = (index.parent / item["file"]).resolve()
        require(f.is_relative_to(index.parent.resolve()) and f.suffix.lower() == ".txt",
                "只读取索引目录下的 .txt 文件")
        content = f.read_bytes()
        rows.append({"doi": key, "version": text(item["version"], "version"),
                     "url": url(item["url"]), "sha256": sha256(content).hexdigest(),
                     **measure(content.decode("utf-8-sig"))})
    require(rows, "没有样本")
    return {"style": rows, "style_method": METHOD}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("index", type=Path)
    p.add_argument("out", type=Path, help="New JSON file for the two style fields only")
    a = p.parse_args()
    try:
        write_new(a.out, dump(analyze(a.index)))
        print("已生成语言记录，请复核后只更新 measurements.json 中的 style 和 style_method。")
    except (OSError, TypeError, KeyError, ValueError) as e:
        sys.exit(f"语言统计未通过 · {e}")
