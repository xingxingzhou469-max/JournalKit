# JFSR 英文示范工程

Xingxing Zhou · 课题组教学示例。研究设计和表中数字均为虚构占位，未收集数据、未估计模型，不能作为研究结果引用。投稿前须替换示范内容，并按现行期刊指南核实排版与声明要求。

## 默认编译

在工程副本中使用 TeX Live 或同类发行版。所需工具和常用宏包包括 `pdflatex`、`bibtex`、`natbib`、`geometry`、`hyperref`、`lmodern`、`booktabs`、`amsmath`、`xurl`。在本目录运行以下命令。

```sh
make
```

输出为 `build/manuscript.pdf` 和 `build/title_page.pdf`。构建中间文件放临时目录。`make clean` 删除这两个构建结果和手动编译产生的常见中间文件。也可以逐条执行以下命令。

```sh
pdflatex manuscript.tex
bibtex manuscript
pdflatex manuscript.tex
pdflatex manuscript.tex
pdflatex title_page.tex
```

## 可选出版社类文件模式

从 [Springer Nature 作者支持页](https://www.springernature.com/la/authors/campaigns/latex-author-support) 获取期刊适用版本。将 `sn-jnl.cls` 和 `sn-basic.bst` 放在本目录，把 `manuscript.tex` 顶部的 `\publisherfalse` 改为 `\publishertrue`，然后使用上述相同命令或 `make`。切换后清除手动编译的旧中间文件再构建。正文和参考文献共用。`title_page.tex` 独立使用 `article`。本包不分发上述第三方文件，兼容性取决于所取得版本及其依赖。该模式不代表出版社认可或当前投稿格式。切回默认模式则改回 `\publisherfalse`。`make` 每次都会重建并覆盖两个 PDF。

V1 测试用的是已存档的 Springer Nature 模板 v3.1（2024-12）中的文件。此处仅记录测试版本，不随包再分发。若新版本的校验值不同，请重新编译和目检。

| 文件 | 本次测试所用的 SHA-256 |
|---|---|
| sn-jnl.cls | 36d0c3273a59d48dc6a9c7b080dfa1ec50dc10229d8751568d1f2e490ffa5ecc |
| sn-basic.bst | 4b368414cc5593169907933b417aacfdb0ce905866a39bdf55d21aad65e9d46c |

## 文件与匿名检查

`manuscript.tex` 为匿名示范正文，`tables_snippet.tex` 由正文引用，`references.bib` 含两条真实参考文献，`title_page.tex` 仅含虚构作者与机构占位。`build/` 是默认模式的预览。匿名正文源文件的最小打包清单是 `manuscript.tex`、`tables_snippet.tex`、`references.bib`，以及投稿系统明确要求时的相关编译文件。出版社模式还需按其许可及系统要求处理类文件和样式文件。作者信息页单独处理，不要混入匿名包。提交前检查正文、引用、图表、补充材料和 PDF 元数据，清除真实身份和自引线索，并检查系统的实际要求。默认预览中无真实作者信息。这不保证替换内容后仍匿名。
