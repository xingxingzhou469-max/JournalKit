# 第一次使用 JournalKit

## 第一步　看样例

解压全部文件。在浏览器打开根目录的 `开始使用.html`，或直接查看[主稿 PDF](../examples/jfsr/latex/build/manuscript.pdf)。论文模板是一份带公式、回归表示例和真实参考文献的英文研究设计。先复制再改写，保留示例原件。

## 第二步　选一种用法

**免安装试用**　在支持项目文件的 AI 助手中打开解压后的目录。直接发送下面这段。

> 请读取 skills/journal-kit/SKILL.md。只读核验 examples/jfsr 的数据和指南。不要联网，不要改文件。哪些信息可以拿来安排初稿，哪些还需要投稿前确认？

**放进论文项目**　在解压后的根目录打开终端。目标路径替换成自己现有的论文项目文件夹。以下命令任选一条。

```sh
python3 install.py codex --project "/path/to/my-paper"
python3 install.py claude --project "/path/to/my-paper"
```

Windows 示例为 `py -3 install.py codex --project "D:\Research\My Paper"`。也可以把 `skills/journal-kit` 整个文件夹手动复制到下表的位置。安装器只写入指定项目。碰到同名不同版本会退出，先在别处做副本再决定怎样升级。

| 客户端 | 目标项目内的入口 | 调用 |
|---|---|---|
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/journal-kit/SKILL.md` | `$journal-kit` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/journal-kit/SKILL.md` | `/journal-kit` |

在目标项目重新打开会话，确认能看到技能。示例只放在发行包内，安装不会复制样例或将其写进论文目录。项目内的技能目录可能被 Git 跟踪，请在公开提交前检查文件清单。

## 第三步　指定期刊和稿型

在目标项目中先输入对应的调用前缀，再输入下面一段。将括号内的内容替换成自己的研究背景。

> 目标期刊为［全称和 ISSN］，稿型为［原创研究］，处于［初投］阶段。请研究近三年已发表的同类文章，分开列出官网要求、样本观察、写作建议和待核事项。给我一份能追溯到 DOI 的指南、表格示例、可编辑的 LaTeX 工程、投稿信和检查清单。只使用公开数据。不能核实的要求请保留核对入口。生成到新目录，不上传论文。

若仅需核查摘要，在提示词里改为「只查最新版指南对摘要的要求，给出出处与日期」。不用启动整套调研。

## 可选　离线验证

从解压后的根目录运行，Windows 将 `python3` 替换为 `py -3`。

```sh
python3 skills/journal-kit/scripts/journal.py check examples/jfsr --kit
```

预期为纳入 100 篇、排除 9 篇、正文 109955 词、4 项待核实。如有不同请保留原始输出，先不要运行会重写统计文件的 `report`。想测试复编时，请按[构建说明](../examples/jfsr/latex/BUILD.md)准备 TeX 和 Poppler，再运行

```sh
python3 skills/journal-kit/scripts/texcheck.py examples/jfsr/latex --render preview
```

预览目录需要是新目录。脚本不会上传文件。请逐页看图，并人工检查姓名、单位、批注、链接及附录。
