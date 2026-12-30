#!/usr/bin/env python3
"""Rebuild trusted LaTeX inputs from a fresh, flat archive. No upload."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from core import require

BASE = ["manuscript.tex", "references.bib", "tables_snippet.tex"]
FLAGS = ["pdflatex", "-no-shell-escape", "-halt-on-error", "-interaction=nonstopmode", "-file-line-error"]


def run(root, *args):
    env = dict(os.environ, openin_any="p", openout_any="p", LC_ALL="C")
    for key in ("BIBINPUTS", "BSTINPUTS", "TEXINPUTS", "TEXMFOUTPUT"):
        env.pop(key, None)
    proc = subprocess.run(args, cwd=root, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, timeout=120)
    message = proc.stdout.decode(errors="replace")
    require(not proc.returncode, f"{args[0]} 执行失败\n{message[-1000:]}")
    return message


def inspect(root, stem, render, blind):
    pdf = stem + ".pdf"
    log = (root / (stem + ".log")).read_text(errors="replace", encoding="utf-8")
    bad = [line for line in log.splitlines() if re.search(
        r"Overfull \\[hv]box|undefined (references|citations)|(?:Citation|Reference).*undefined|Missing character:", line, re.I)]
    require(not bad, f"{stem} 排版错误 {bad[:5]}")
    info = run(root, "pdfinfo", pdf)
    if blind:
        require(not re.search(r"^Author:[ \t]*\S", info, re.M), "匿名正文 PDF 存在作者元数据")
    fonts = run(root, "pdffonts", pdf).splitlines()[2:]
    require(fonts and all("Type 3" not in line and line.split()[-5] == "yes" for line in fonts),
            f"{stem} 存在未嵌入或 Type 3 字体")
    body = run(root, "pdftotext", pdf, "-")
    require("??" not in body, f"{stem} 含 ??")
    if render:
        run(root, "pdftoppm", "-png", "-r", "150", pdf, str(render.resolve() / stem))
    pages = re.search(r"^Pages:\s+(\d+)", info, re.M)[1]
    print(f"{stem} · {pages} 页 · 编译、引用及字体检查通过")


def validate(source, extras, render, blind):
    names = BASE + extras
    require(len(set(names)) == len(names), "重复列出的文件")
    for name in names:
        require(re.fullmatch(r"[a-zA-Z0-9_-]+\.(?:cls|bst|bib|tex|sty|pdf|png|jpg|jpeg|eps)", name, re.I)
                and not re.search(r"title[_-]?page|author|cover[_-]?letter|response|^manuscript\.pdf", name, re.I),
                f"只接受扁平的正文字源与图片，已拒绝 {name}")
        require((source/name).is_file() and not (source/name).is_symlink(), f"缺少普通文件 {name}")
    require((source/"title_page.tex").is_file() and not (source/"title_page.tex").is_symlink(),
            "缺少独立 title_page.tex")
    if render:
        render.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory() as work:
        base = Path(work)
        with ZipFile(base/"test.zip", "w") as z:
            for name in names:
                z.write(source/name, name)
        root = base / "unpacked"
        with ZipFile(base/"test.zip") as z:
            z.extractall(root)
        run(root, *FLAGS, "manuscript.tex")
        run(root, "bibtex", "manuscript")
        run(root, *FLAGS, "manuscript.tex")
        run(root, *FLAGS, "manuscript.tex")
        inspect(root, "manuscript", render, blind)
        (root/"title_page.tex").write_bytes((source/"title_page.tex").read_bytes())
        for _ in range(2):
            run(root, *FLAGS, "title_page.tex")
        inspect(root, "title_page", render, False)
    print("独立复编通过。作者页未进测试包。请逐页目检并人工核对身份线索与投稿要求。")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("latex", type=Path)
    p.add_argument("--add", nargs="+", default=[], help="Additional flat source file names")
    p.add_argument("--render", type=Path, help="New directory for 150 dpi page previews")
    p.add_argument("--identified", action="store_true", help="Allow author metadata when required")
    opts = p.parse_args()
    try:
        validate(opts.latex, opts.add, opts.render, not opts.identified)
    except (OSError, ValueError, subprocess.TimeoutExpired) as e:
        sys.exit(f"复编未通过 · {e}")
