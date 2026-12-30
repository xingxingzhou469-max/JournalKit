# JournalKit

**A journal-specific submission kit for academic authors** · v1.0.0 · Xingxing Zhou

[中文使用说明](README_CN.md) · [Quick start](docs/quickstart.md) · [JFSR example](examples/jfsr/README.md) · [Changelog](CHANGELOG.md)

Choose a journal, check its instructions, and study what recent papers actually report. JournalKit connects each writing recommendation to a rule, an observed sample or an explicit judgment. Open questions stay visible.

**For the research group** — Download and extract the full ZIP. Open `开始使用.html` locally to explore the example and copy a prompt. Reading the included [sample manuscript](examples/jfsr/latex/build/manuscript.pdf) requires no installation.

## Try the offline check

From the package root in Python 3.9 or later, run

```sh
python3 skills/journal-kit/scripts/journal.py check examples/jfsr --kit
```

The case contains 109 candidate DOIs, 100 included records and four open verification items. The two samples cover 12 papers each. The empirical design and regression values in the LaTeX demo are fictional. The example is a historical teaching snapshot.

## Use the skill in a project

Copy the entire [journal-kit](skills/journal-kit/) folder into `.agents/skills/` for [Codex](https://developers.openai.com/codex/skills/) or `.claude/skills/` for [Claude Code](https://code.claude.com/docs/en/skills). Alternatively, run one command below, replacing the quoted path with an existing project. This installer does not change global settings or overwrite another version.

```sh
python3 install.py codex --project "/path/to/project"
python3 install.py claude --project "/path/to/project"
```

Start a new session in the target project. Try `$journal-kit` in Codex or `/journal-kit` in Claude Code. Ask for a specific article type, timeframe and journal. The agent handles source interpretation and drafting. The scripts collect metadata, compute statistics, reconcile evidence records and test a trusted LaTeX build. The full workflow requires web access, a capable agent, and optional TeX and Poppler tools. Only `collect` in the supplied Python tools accesses the network. The AI client and any external websites have their own data practices.

## Reproduce and review

- [Methods and schemas](skills/journal-kit/references/data.md) · [Deliverables](skills/journal-kit/references/delivery.md)
- [Compile the sample](examples/jfsr/latex/BUILD.md) · [FAQ](docs/FAQ.md)
- Offline tests run via `python3 -m unittest discover -s tests -v`. Tests use temporary copies.
- [Software citation](CITATION.cff) · [Internal use and attribution](NOTICE.md)

This release is shared for internal evaluation. No manuscript submission, external sharing, journal endorsement or prediction of acceptance is implied.

## Maintainer note

The checked-in offline case reader is generated from the example Markdown files. After changing those files, run `node tools/render-guide.mjs` with Node.js 22 and `marked` 17 available. Readers of the distributed package do not need Node.js.
